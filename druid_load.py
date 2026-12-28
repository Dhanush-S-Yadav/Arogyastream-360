import os, time, json, statistics
from pathlib import Path
import httpx

url = os.getenv("DRUID_URL", "http://127.0.0.1:8888")


def export():
    from pipeline import read, session

    s = session()
    frame = (
        read(s, "silver")
        .filter("kind='icu'")
        .select("hospital", "department", "ts", "value")
    )
    if frame.limit(5001).count() > 5000:
        raise ValueError("Use Kafka or object storage for larger exports")
    Path("data/icu.ndjson").write_text("\n".join(frame.toJSON().collect()))
    s.stop()


def submit():
    spec = json.loads(Path("druid/batch.json").read_text())
    rows = Path("data/icu.ndjson").read_text()
    spec["spec"]["ioConfig"]["inputSource"]["data"] = rows
    with httpx.Client(base_url=url, timeout=20) as client:
        task = (
            client.post("/druid/indexer/v1/task", json=spec)
            .raise_for_status()
            .json()["task"]
        )
        print(task, flush=True)
        for _ in range(90):
            status = (
                client.get("/druid/indexer/v1/task/" + task + "/status")
                .raise_for_status()
                .json()["status"]
            )
            if status["status"] == "FAILED":
                raise RuntimeError(status)
            if status["status"] == "SUCCESS":
                break
            time.sleep(2)
        else:
            raise TimeoutError(task)
        query = Path("druid/query.sql").read_text()
        timings = []
        for _ in range(60):
            t = time.perf_counter()
            result = client.post("/druid/v2/sql", json={"query": query})
            if result.is_success and sum(r["records"] for r in result.json()) == len(
                rows.splitlines()
            ):
                timings.append((time.perf_counter() - t) * 1000)
                if len(timings) == 6:
                    break
            else:
                time.sleep(2)
        else:
            raise RuntimeError(result.text)
        print("PASS Druid", result.json(), "median ms", statistics.median(timings[1:]))


if __name__ == "__main__":
    import sys

    if "submit" not in sys.argv:
        export()
    if "export" not in sys.argv:
        submit()
