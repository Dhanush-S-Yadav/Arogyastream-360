# Acceptance evidence

| Check | Expected and observed | Result |
|---|---|---|
| Seeded generation and references | Identical ICU bytes, unique IDs and resolvable keys | PASS |
| First Delta batch | 3,288 incoming, 3,274 current, 14 rejected | PASS |
| Identical batch | Zero new files and unchanged Bronze count | PASS |
| CDC and SCD2 | One updated masked patient, one expired row, earlier version unchanged | PASS |
| Gate and recovery | Threshold 1 stopped the run, normal threshold restored publication | PASS |
| Delta lab | Five commits through OPTIMIZE, original schema preserved at version 0 | PASS |
| Kafka restart | 12 distinct, 12 after restart, 14 after new input, two nonempty window outputs | PASS |
| Airflow | Ten imported and validated, batch and quality DAG tests successful | PASS |
| Great Expectations | Non-null sites, positive counts and unique aggregate keys | PASS |
| PostgreSQL | 2,720 facts, mart reconciliation, JDBC reads 80 then 0, API site count 1,000 | PASS |
| Druid batch | 2,000 events retrieved via grouped SQL | PASS |
| Monitoring | Quality 0.9957433870477349, nine Grafana panels | PASS |
| Pytest | Seven passed including paginated REST, API validation, missing Gold and static frontend | PASS |
| UI | Production build and Chrome smoke through 13 tabs and a hospital filter | PASS |
| Static checks | Ruff, uv dependency check, Compose configuration | PASS |

See [execution excerpts](reports/execution.txt), [audit](reports/audit.ndjson), [browser](reports/browser.txt), [stream progress](reports/metrics.ndjson) and [profile](reports/profile.json). Pytest reported a Starlette/AnyIO deprecation warning. The deliberate gate failure is visible in the audit.

The first streaming fixture placed events in the future, preventing new arrivals from being accepted. The corrected test uses past timestamps and asserts the increased count. Reopening a Delta handle fixed a stale schema check after mergeSchema. NumPy 1.26.4 resolved a Pandas ABI mismatch. A flex layout issue detected in the first screenshot was fixed and Chrome was rerun.

Only the checks above are claimed. See [open verification](KNOWN_ISSUES.md) for scope and instructions.
The isolated source_test.py run passed missing-source detection, three input formats, restored ingestion and suppression of an identical renamed CSV.
The first group consumer returned zero within its three-second timeout. Explicit partition assignment, end-offset checks and payload reads verified 14 curated records, two dead letters and one replayed admission on a fresh broker.

## Live network extension
The network profile published 33,170 rows from 33,184 inputs, with 14 rejected. See reports/network.ndjson. Nine Pytest checks passed, including simulated capacity and event-count invariants. Chrome verified increasing counters on the network and at hospital 20, pause and resume, 20 historical site rows, mobile width and navigation. The dashboard simulation runs independently of the Kafka tests.

## Krishna Hospital branch reporting
The January 2025 synthetic network run processed 284,164 records, publishing 284,150 and quarantining 14. The earlier single-day run remains in reports/network.ndjson for comparison. See reports/krishna.ndjson for the new run. Chrome verified 31 selectable dates, 20 branches, report totals, Bengaluru branch filtering, billing continuity and reset. Run node daily-test.mjs from frontend against the local server. Nine Python tests passed again.
