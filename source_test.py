"""Exercise file ingestion in a temporary lake without changing demo data."""

import tempfile, csv, json, shutil
from pathlib import Path
import pipeline
from generate import FIELDS
from src.engine import session


def exercise():
    spark = session()
    with tempfile.TemporaryDirectory() as tmp:
        pipeline.root = Path(tmp)
        raw = pipeline.root / "raw"
        raw.mkdir()
        try:
            pipeline.run(spark, "bronze")
        except FileNotFoundError:
            print("PASS missing source failure")
        else:
            raise AssertionError("Missing input was accepted")
        rows = [
            json.loads(x)
            for x in Path("data/raw/icu.ndjson").read_text().splitlines()[:4]
        ]
        with (raw / "measurements.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows[:2])
        (raw / "single.json").write_text(json.dumps(rows[2], indent=2))
        (raw / "last.ndjson").write_text(json.dumps(rows[3]) + "\n")
        assert pipeline.run(spark, "bronze")["files"] == 3
        shutil.copyfile(raw / "measurements.csv", raw / "copy.csv")
        assert pipeline.run(spark, "bronze")["files"] == 0
        result = pipeline.parse(pipeline.read(spark, "bronze")).select("id").collect()
        assert sorted(r.id for r in result) == sorted(r["id"] for r in rows)
        print("PASS CSV, multiline JSON, NDJSON, renamed duplicate and recovery")
    spark.stop()


if __name__ == "__main__":
    exercise()
