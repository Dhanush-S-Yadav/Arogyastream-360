import csv, json, random, argparse, os
from pathlib import Path
from datetime import datetime, timedelta
from faker import Faker

KINDS = "hospital doctor patient appointment admission ehr lab pharmacy billing bed_event icu".split()
SIZES = dict(
    network=[20, 200, 1000, 18600, 18600, 18600, 37200, 18600, 18600, 18600, 93000],
    small=[2, 8, 40, 120, 80, 200, 200, 120, 80, 40, 2000],
    medium=[5, 100, 1000, 3000, 2000, 5000, 5000, 3000, 2000, 1000, 50000],
    large=[
        20,
        2000,
        100000,
        300000,
        200000,
        500000,
        500000,
        300000,
        200000,
        100000,
        5000000,
    ],
)
FIELDS = "id kind hospital patient admission doctor department bed device medication ts updated value label version".split()


def generate(profile="small", seed=42, dirty=True, root="data/raw"):
    path = Path(root)
    path.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    fake = Faker("en_IN")
    fake.seed_instance(seed)
    sizes = dict(zip(KINDS, SIZES[profile]))
    h, d, p, _, a = SIZES[profile][:5]
    sizes.update(
        department=h * 2,
        bed=h * 50,
        device=h * 50,
        capacity=h,
        medication=10,
        claim=a,
        discharge=a,
        transfer=a // 10,
    )
    start = datetime(2025, 1, 1)
    network = profile == "network"
    if network:
        directory = json.loads((Path(__file__).parent/"frontend/sites.json").read_text())
        # Each branch cycles through 15–45 admissions per day over January.
        schedules = [
            [(day, slot) for day in range(31)
             for slot in range(15 + (day * 7 + branch * 11) % 31)]
            for branch in range(h)
        ]
        assert all(len(schedule) == a // h for schedule in schedules)

    def record(k, i):
        j = i % a
        site = i % h
        b = j % (h * 50)
        t = start + timedelta(days=j // (h * 50), minutes=j // h % 50)
        if network:
            day, slot = schedules[site][j // h]
            t = start + timedelta(days=day, minutes=60 + slot*(3 + (site*5)%8) + site*3)
        offset = dict(
            appointment=-60,
            discharge=720,
            transfer=400,
            billing=730,
            claim=740,
            icu=1 + i // a * 5,
            lab=60 + i // a * 30,
            pharmacy=300,
            ehr=30,
            bed_event=0,
        )
        if network:
            stay = 240 + (site*37 + j//h*13)%240
            offset.update(discharge=stay, billing=stay+10, claim=stay+20,
                          transfer=180, pharmacy=150, lab=30+site*4+i//a*30+(day*3+slot)%25)
        when = (
            t + timedelta(minutes=offset.get(k, 0))
            if k in offset or k == "admission"
            else start - timedelta(days=10)
        )
        fact = k in offset or k == "admission"
        value = {
            "capacity": 50,
            "hospital": 50,
            "billing": rng.randrange(1000, 40000),
            "icu": rng.randrange(60, 100),
            "lab": offset["lab"],
            "pharmacy": rng.randint(1, 5),
        }.get(k, 1)
        label = fake.name() if k == "patient" else f"{k} {i}"
        if k == "hospital":
            label = ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Chennai"][
                i % 5
            ] + f" {i + 1}"
            if network:
                label = directory[i]["name"] + " — " + directory[i]["city"]
        return dict(
            zip(
                FIELDS,
                [
                    f"{k}-{i}",
                    k,
                    f"hospital-{site}",
                    f"patient-{j % p}" if fact else None,
                    f"admission-{j}" if fact and k != "appointment" else None,
                    f"doctor-{j % d}" if fact else None,
                    f"department-{j % (2 * h)}",
                    f"bed-{b}" if fact else None,
                    f"device-{b}" if k == "icu" else None,
                    f"medication-{i % 10}" if k == "pharmacy" else None,
                    when.isoformat(),
                    when.isoformat(),
                    value,
                    label,
                    1,
                ],
            )
        )

    for k, n in sizes.items():
        with (path / (k + ".ndjson")).open("w") as out:
            for i in range(n):
                row = record(k, i)
                if k == "ehr":
                    row = {"resourceType": "Observation", "entry": [{"resource": row}]}
                print(json.dumps(row), file=out)
    anomalies = []
    with (path / "faults.ndjson").open("w") as out:
        if dirty:
            for i, (reason, change) in enumerate(
                dict(
                    duplicate={},
                    missing={"patient": None},
                    bad_time={"ts": "yesterday"},
                    foreign={"patient": "patient-999999"},
                    hospital={"hospital": "unknown"},
                    type={"value": "x"},
                    range={"value": -1},
                    schema={"version": 9},
                    sequence={"ts": "2020-01-01"},
                    drift={"extra": 1},
                    replay={},
                    device={"device": None},
                    date={"ts": "01/01/2025"},
                ).items()
            ):
                r = record("icu", 0)
                if change:
                    r["id"] = f"fault-{i}"
                r.update(change)
                print(json.dumps(r), file=out)
                anomalies.append([reason, r["id"]])
            print("{broken", file=out)
            anomalies.append(["corrupt", None])
    (path.parent / "manifest.json").write_text(
        json.dumps(
            dict(profile=profile, seed=seed, sizes=sizes, faults=anomalies), indent=2
        )
    )
    return sizes


def change(root="data/raw"):
    row = json.loads((Path(root) / "patient.ndjson").read_text().splitlines()[0])
    row.update(label="Synthetic revision", updated="2026-01-01T00:00:00", version=2)
    (Path(root) / "changes.json").write_text(json.dumps(row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=SIZES, default="small")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--cdc", action="store_true")
    args = parser.parse_args()
    landing = Path(os.getenv("LAKE", "data")) / "raw"
    if args.cdc:
        change(landing)
    else:
        print(generate(args.profile, args.seed, not args.clean, landing))
