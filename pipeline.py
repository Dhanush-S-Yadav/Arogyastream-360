import os, json, time, hashlib, uuid, argparse, secrets
from datetime import datetime, timezone
from pathlib import Path
from delta.tables import DeltaTable
from pyspark.sql import functions as F, Window
from src.engine import session
from src.model import parse, validate, aggregate, history, C
from generate import FIELDS

root = Path(os.environ.get("LAKE", "data"))


def path(name):
    return str((root / name).resolve())


def read(s, name):
    return s.read.format("delta").load(path(name))


def save(df, name):
    df.write.format("delta").mode("overwrite").save(path(name))


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ingest(s, run):
    files = [
        p
        for p in sorted((root / "raw").glob("*"))
        if p.suffix in (".csv", ".json", ".ndjson")
    ]
    if not files:
        raise FileNotFoundError("No sources")
    seen = set()
    if DeltaTable.isDeltaTable(s, path("bronze")):
        seen = {r.batch for r in read(s, "bronze").select("batch").distinct().collect()}
    mapping = {}
    for p in files:
        key = digest(p)
        if key not in seen:
            mapping[p.name] = key
            seen.add(key)
    if not mapping:
        return 0
    frames = []
    for ext in (".csv", ".json", ".ndjson"):
        names = [path("raw/" + n) for n in mapping if n.endswith(ext)]
        if not names:
            continue
        if ext == ".csv":
            df = (
                s.read.option("header", True)
                .csv(names)
                .select(F.to_json(F.struct("*")).alias("payload"))
            )
        else:
            df = s.read.text(names, wholetext=ext == ".json").toDF("payload")
        frames.append(
            df.withColumn("file", F.element_at(F.split(F.input_file_name(), "/"), -1))
        )
    df = frames.pop()
    for f in frames:
        df = df.unionByName(f)
    lookup = F.create_map(*[F.lit(x) for pair in mapping.items() for x in pair])
    (
        df.withColumn("batch", lookup[C("file")])
        .withColumn("run", F.lit(run))
        .withColumn("ingested", F.current_timestamp())
        .withColumn("source", F.lit("landing"))
        .write.format("delta")
        .mode("append")
        .save(path("bronze"))
    )
    return len(mapping)


def silver(s, stats):
    manifest = json.loads((root / "manifest.json").read_text())
    raw = parse(read(s, "bronze")).persist()
    checked = validate(raw, list(manifest["sizes"])).persist()
    counts = {
        r.reason or "valid": r["count"]
        for r in checked.groupBy("reason").count().collect()
    }
    total = sum(counts.values())
    score = counts.get("valid", 0) / total
    stats.update(
        rules=counts,
        records=total,
        rejected=total - counts.get("valid", 0),
        score=score,
    )
    save(checked.filter("reason is not null"), "quarantine")
    if score < float(os.getenv("MIN_SCORE", "0.98")):
        raise ValueError("Quality gate")
    secret = root / "token.key"
    if not secret.exists():
        secret.write_text(secrets.token_hex(32))
    salt = secret.read_text()
    token = lambda x: F.sha2(F.concat(F.lit(salt), C(x)), 256)
    good = (
        checked.filter("reason is null")
        .select(*FIELDS, "batch")
        .withColumn(
            "id", F.when(C("kind") == "patient", token("id")).otherwise(C("id"))
        )
        .withColumn("patient", token("patient"))
        .withColumn(
            "label", F.when(C("kind") != "patient", C("label")).otherwise(F.lit("***"))
        )
    )
    save(history(good), "history")
    latest = (
        good.withColumn(
            "n",
            F.row_number().over(Window.partitionBy("id").orderBy(C("updated").desc())),
        )
        .filter("n=1")
        .drop("n")
    )
    if DeltaTable.isDeltaTable(s, path("silver")):
        (
            DeltaTable.forPath(s, path("silver"))
            .alias("t")
            .merge(latest.alias("s"), "t.id=s.id")
            .whenMatchedUpdateAll(condition="s.updated>t.updated")
            .whenNotMatchedInsertAll()
            .execute()
        )
    else:
        save(latest, "silver")
    checked.unpersist()
    raw.unpersist()


def gold(s, stats):
    rows = read(s, "silver")
    counts = {r.kind: r["count"] for r in rows.groupBy("kind").count().collect()}
    if counts != json.loads((root / "manifest.json").read_text())["sizes"]:
        raise ValueError(f"Reconciliation failed: {counts}")
    stats["published"] = sum(counts.values())
    summary = aggregate(rows)
    save(summary, "gold")
    rows.createOrReplaceTempView("events")
    occupancy = s.sql("""WITH moves AS (
        SELECT hospital,ts,sum(if(kind='admission',1,-1)) delta FROM events
        WHERE kind in ('admission','discharge') GROUP BY hospital,ts)
        SELECT hospital,ts,sum(delta) over(partition by hospital order by ts) occupied,
        value capacity FROM moves JOIN (select hospital,value from events where kind='capacity') USING(hospital)""")
    if occupancy.filter("occupied<0 or occupied>capacity").count():
        raise ValueError("capacity")
    save(occupancy, "occupancy")
    for name in ("gold", "occupancy"):
        temp = root / (name + ".tmp")
        temp.write_text(
            "\n".join(read(s, name).orderBy("hospital").toJSON().toLocalIterator())
            + "\n"
        )
        temp.replace(root / (name + ".ndjson"))


def run(s, stage="all"):
    start = time.monotonic()
    stats = dict(
        run=uuid.uuid4().hex,
        stage=stage,
        at=datetime.now(timezone.utc).isoformat(),
        status="failed",
    )
    try:
        if stage in ("all", "bronze"):
            stats["files"] = ingest(s, stats["run"])
        if stage in ("all", "silver"):
            silver(s, stats)
        if stage in ("all", "gold"):
            gold(s, stats)
        if stage == "maintenance":
            DeltaTable.forPath(s, path("silver")).optimize().executeCompaction()
        stats["status"] = "success"
        return stats
    except Exception as exc:
        stats["error"] = type(exc).__name__
        raise
    finally:
        stats["seconds"] = round(time.monotonic() - start, 3)
        root.mkdir(exist_ok=True)
        with (root / "audit.ndjson").open("a") as log:
            print(json.dumps(stats), file=log)
        print(json.dumps(stats), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stage",
        nargs="?",
        default="all",
        choices=["all", "bronze", "silver", "gold", "maintenance"],
    )
    run(session(), parser.parse_args().stage)
