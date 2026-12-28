"""Study destructive operations only in a new sandbox."""

from pipeline import session, root, read
from delta.tables import DeltaTable
from pyspark.sql import functions as F
import uuid

s = session()
target = str((root / "labs" / uuid.uuid4().hex).resolve())
df = read(s, "silver").filter("kind='icu'").select("id", "hospital", "value")
df.repartition(8).write.format("delta").partitionBy("hospital").save(target)
t = DeltaTable.forPath(s, target)
n = t.toDF().count()
t.update("id='icu-0'", {"value": "value+1"})
t.delete("id='icu-0'")
assert t.toDF().count() == n - 1
df.filter("id='icu-0'").withColumn("origin", F.lit("replay")).write.format(
    "delta"
).option("mergeSchema", "true").mode("append").save(target)
t = DeltaTable.forPath(s, target)
t.optimize().executeCompaction()
assert "origin" in t.toDF().columns and t.toDF().count() == n
assert (
    "origin" not in s.read.format("delta").option("versionAsOf", 0).load(target).columns
)
t.history().select("version", "operation").show()
print("PASS partition, update, delete, evolution, compaction, time travel")
