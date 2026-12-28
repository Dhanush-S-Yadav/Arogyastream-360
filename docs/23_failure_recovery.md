# failure recovery

Broken JSON and schema drift enter quarantine. Replayed files contribute zero new files. Missing inputs raise FileNotFoundError. Restore the original landing directory and rerun. A failed gate retains the previous Gold snapshot. A database outage rolls back the transaction and requires a retry. Restart the producer with stable IDs to avoid double counting. Preserve Spark checkpoints and Kafka retention. The recovery DAG intentionally fails its first attempt. A late event may be rejected by arrival age or dropped by state eviction. Only scenarios listed in TEST_RESULTS were exercised.

```mermaid
flowchart LR
Failure --> Audit --> Repair --> Replay --> Reconcile --> Publish
```
