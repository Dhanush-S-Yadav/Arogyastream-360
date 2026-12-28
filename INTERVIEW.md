# Interview walkthrough

For a fresher interview with a healthcare engineering team, describe this as an independent synthetic-data project. Use the sections cumulatively, pausing to demonstrate evidence. [Practice 150 questions](QUESTIONS.md).

## 30 seconds

I built ArogyaStream 360 to answer a practical question. Can we trust a hospital activity report when source systems send duplicates, corrections and delayed readings? I used PySpark and Delta Lake for batch processing and Kafka for ICU events. My small run quarantined 14 bad rows, and I verified that a restarted streaming job kept its previous results while accepting new events.

## One minute

Add the business outcome. Two simulated hospitals supplied admissions, pharmacy, lab and billing records with different grains. Counting a bill after joining it to multiple ICU readings would inflate revenue. I kept the facts separate and built site-level aggregates. I loaded a PostgreSQL mart and checked Druid against the same ICU data. Both reported 1,000 readings at each hospital. An API and React console make those checks easy to show.

## Three minutes

Open reports/manifest.json, reports/audit.ndjson and the Gold dashboard. Walk through one hospital filter.

1. The generator creates reproducible patient, admission and device relationships. It records intentionally broken rows outside the input path. I can compare the quarantine output with that independent list.
2. Bronze records original JSON, source file, ingestion time and file digest. An unchanged digest avoids a second append. That handles file replay. A second check uses each event ID and revision because a new file can contain old rows.
3. Silver parses nested observations, validates keys, checks time order and masks patient identifiers. On a correction, a window closes the prior patient interval. Delta MERGE updates the current record. The CDC run produced one additional valid revision but the current population stayed at 3,274.
4. I deliberately required 100 percent valid input. The known faults blocked the run. The audit retained the failure and the next run recovered when I restored the normal 98 percent gate. I would calibrate thresholds by source and severity before production.
5. Airflow orchestrates finite jobs. The Kafka pipeline maintains a separate checkpoint per query. Its restart test reads the same checkpoint twice before injecting new events. This distinguishes duplicate prevention from a job that simply stopped consuming.

## Five-minute architecture discussion

Use the remaining two minutes to explain one trade-off, one measured result and one failure. Draw the two branches from the README diagram.

- A watermark represents progress in observed event time. My first fixture put several records in the future. The stream appeared to recover because its old count stayed unchanged, but fresh events were then too old for its state. I moved the fixture into the past, added a future-skew bound and required an increase from 12 to 14. The Kafka output can repeat messages after retries. I would use idempotent consumers keyed by event ID.
- Repeated cached scans were faster after materialization, while broadcast was slower than the merge-join trial. I would inspect physical plans and repeat on larger data before setting a join hint. The Druid trial also took longer than PostgreSQL for these small aggregates. I chose Druid to learn time-segment indexing and analytical ingestion.
- I would next replace current patient lookups with an as-of dimension join, scale tests gradually, monitor missing device sequences and build recovery drills. I would require access review and formal governance before anyone considered real healthcare data.

## Demonstration sequence

1. Start scripts/local.ps1 and open the overview. Point out 80 admissions and 2,000 ICU readings. Filter hospital-0 and clear it before switching views.
2. Show Data quality and Pipeline runs. Locate the deliberate failure and successful retry in reports/audit.ndjson.
3. Show reports/execution.txt and explain version zero, MERGE, the restart test and Airflow task boundaries.
4. Compare reports/postgres.txt with reports/druid.txt. Use BENCHMARK_RESULTS.md for timing context.
5. Show the streaming chart, then explain it is a captured test run. For a live broker demonstration follow README profile C. Stop the API with Ctrl+C.

## Resume

Built a synthetic healthcare lakehouse with PySpark, Delta Lake, Kafka and Airflow. Validated CDC, patient revision history and checkpoint recovery. Reconciled 2,000 ICU events across PostgreSQL and Druid and exposed monitored aggregates through FastAPI and React.

## GitHub summary

Reproducible WSL healthcare engineering lab with deterministic faults, Delta history, stateful Kafka processing, PostgreSQL and Druid checks, and measured benchmarks.

## LinkedIn summary

I built ArogyaStream 360 to practice reliable healthcare data engineering on a laptop. The most useful lesson came from a streaming restart. Preserving the old count looked reassuring until I checked whether new events were accepted. I now test both halves of recovery. All data is synthetic.
