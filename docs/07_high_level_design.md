# high level design

The batch path owns deterministic reporting and historical versions. The live path owns bounded event state. For a production reconciliation contract, persist source offsets and compare site counts over closed intervals before replacing historical aggregates.

```mermaid
flowchart LR
Bronze --> Validation --> Silver --> Gold
Validation --> Quarantine
```
