# data flow

Trace an ICU reading by id in Bronze payload, follow its batch hash into Silver, then group by day, department, hospital and kind. Aggregate Gold rows intentionally discard individual subject IDs. Audit records link run IDs to validation totals. There is no automated column-level lineage service.

```mermaid
flowchart LR
SourceFile --> BatchHash --> SilverRow --> DailyAggregate --> Mart --> Dashboard
```
