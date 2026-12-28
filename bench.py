import time, json, statistics
from pipeline import session, read, root, path, C
from pyspark.sql import functions as F

s = session()
df = read(s, "silver").filter("kind='icu'").select("id", "ts", "hospital", "value")
results = []


def measure(name, query, location=None):
    durations = []
    for i in range(4):
        start = time.perf_counter()
        count = query().agg(F.count("*"), F.sum("value")).first()
        if i:
            durations.append(time.perf_counter() - start)
    seconds = statistics.median(durations)
    result = dict(
        name=name,
        records=count[0],
        checksum=count[1],
        seconds=seconds,
        rows_per_second=count[0] / seconds,
        samples=durations,
    )
    if location:
        result["bytes"] = sum(
            f.stat().st_size for f in (root / location).rglob("part-*")
        )
    results.append(result)
    print(result, flush=True)


for label, n in [("csv", 1), ("parquet", 1), ("partitioned", 1), ("fragmented", 12)]:
    loc = "bench/" + label
    fmt = "csv" if label == "csv" else "parquet"
    writer = df.repartition(n).write.mode("overwrite").format(fmt)
    if label == "partitioned":
        writer = writer.partitionBy("hospital")
    writer.save(path(loc))
    scan = s.read.schema(df.schema).format(fmt).load(path(loc))
    measure(label, lambda: scan, loc)
    if label in ("parquet", "partitioned"):
        measure(label + " filter", lambda: scan.filter("hospital='hospital-0'"))
dim = read(s, "silver").filter("kind='hospital'").select(C("id").alias("hospital"))
for hint in ("merge", "broadcast"):
    measure(hint, lambda: df.join(dim.hint(hint), "hospital"))
for partitions in (2, 8):
    s.conf.set("spark.sql.shuffle.partitions", str(partitions))
    measure("shuffle " + str(partitions), lambda: df.repartition("id"))
measure("uncached", lambda: df)
df.cache()
measure("cached", lambda: df)
(root / "benchmarks.ndjson").write_text("".join(json.dumps(r) + "\n" for r in results))
