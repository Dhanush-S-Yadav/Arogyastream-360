# performance optimization

bench.py performs one warmup plus three samples per Spark variant and reports median wall time. Compare checksums and row counts before drawing conclusions. Storage bytes exclude transaction logs. JVM warmup, WSL file access and query order influence results. The test is too small to infer distributed performance. Use explain formatted for join operators and inspect shuffle statistics on a larger machine.
