import json, os
from pathlib import Path
from datetime import datetime, timezone


def check():
    root = Path(os.getenv("LAKE", "data"))
    audit = [json.loads(x) for x in (root / "audit.ndjson").read_text().splitlines()]
    last = next(r for r in reversed(audit) if "score" in r)
    age = (
        datetime.now(timezone.utc) - datetime.fromisoformat(last["at"])
    ).total_seconds()
    if (
        last["status"] != "success"
        or last["score"] < float(os.getenv("MIN_SCORE", "0.98"))
        or age > float(os.getenv("MAX_AGE", "86400"))
    ):
        raise ValueError("Stale or failed batch")
    expected = json.loads((root / "manifest.json").read_text())["sizes"]
    for line in (root / "gold.ndjson").read_text().splitlines():
        r = json.loads(line)
        expected[r["kind"]] -= r["records"]
    if any(expected.values()):
        raise ValueError(expected)
    print("PASS freshness, quality and counts")


if __name__ == "__main__":
    check()
