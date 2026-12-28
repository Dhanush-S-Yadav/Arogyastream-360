"""Run against a disposable small profile."""

import os
from generate import change
from pipeline import run, read, session, root
from delta.tables import DeltaTable

s = session()
before = read(s, "bronze").count()
assert run(s, "bronze")["files"] == 0
assert before == read(s, "bronze").count()
old = DeltaTable.forPath(s, str((root / "silver").resolve())).history(1).first().version
change(root / "raw")
result = run(s)
assert result["files"] == 1 and result["rules"]["duplicate"] == 2
assert read(s, "history").filter("not current").count() == 1
assert (
    read(s, "silver").filter("kind='patient' and version='2' and label='***'").count()
    == 1
)
assert (
    s.read.format("delta")
    .option("versionAsOf", old)
    .load(str((root / "silver").resolve()))
    .filter("version='2'")
    .count()
    == 0
)
assert read(s, "quarantine").count() == 14
assert read(s, "gold").filter("kind='icu'").first()
os.environ["MIN_SCORE"] = "1"
try:
    run(s)
except ValueError as exc:
    assert str(exc) == "Quality gate"
else:
    raise AssertionError("gate failed")
os.environ.pop("MIN_SCORE")
assert run(s)["files"] == 0
print("PASS replay, CDC, MERGE, SCD2, time travel, quarantine, gate and recovery")
