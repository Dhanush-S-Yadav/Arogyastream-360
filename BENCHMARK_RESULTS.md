# Measured local results

Spark 3.5.5 local[2], Delta 3.3.1, Java 17, WSL2, 2,000 ICU rows. Each Spark comparison uses one warm-up and three timed count-and-sum actions. Median milliseconds follow. Raw durations, checksums, rows per second and part-file bytes are in [benchmarks.ndjson](reports/benchmarks.ndjson).

| Workload | First variant | Second variant |
|---|---:|---:|
| CSV / Parquet |187.2|171.5|
| Filter, plain / site partitioned |213.6|188.0|
| One Parquet part / twelve parts |171.5|374.6|
| Merge join / broadcast |565.1|729.7|
| Two / eight requested shuffle partitions |477.2|454.9|
| Uncached / cached |409.4|61.8|

CSV occupied 98,890 bytes, single-file Parquet 12,699 and fragmented Parquet 39,167. The full partitioned scan took 139.9 ms. Spark may adapt the requested shuffle count. The two join variants include reading the dimension. Broadcast was slower in this run. A cached repeated scan took about 85% less elapsed time after materialization. These measurements include small-job overhead and are order dependent.

The first complete run took 25.577 seconds inside run(). A replay-only Bronze check took 1.661 seconds. A one-file CDC run with historical validation took 20.317 seconds and a later no-new-file full revalidation took 13.921 seconds. These are individual observations with different JVM and input conditions. They are unsuitable for a general speedup claim.

The PostgreSQL 16.2 TCP trial measured 0.407 ms without an index and 0.191 ms with the site/time index, averaging 50 calls per case. The hospital-level ICU count and mean took median 1.234 ms through PostgreSQL and 36.268 ms through Druid HTTP after one warmup and five timed calls each. Both returned 1,000 observations per hospital and means 80.181 and 79.794. Transport, caching and data layouts differ. This tiny trial cannot establish a winner at scale. See [PostgreSQL](reports/postgres.txt) and [Druid](reports/druid.txt).
