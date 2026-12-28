# dimensional model

PostgreSQL facts has one row per appointment, admission, discharge, lab result, pharmacy transaction, bill, bed event or ICU reading. The fact_* views separate those grains. Shared dimensions use generated surrogate keys and unique natural key plus revision. Date and time views derive keys from ts. The demonstration rebuilds keys on refresh and links facts to current patients. For historical attribution join by valid interval and persist stable keys across loads.

```mermaid
flowchart LR
PatientDim --> Facts
SiteDim --> Facts
BedDim --> Facts
MedicationDim --> Facts
DoctorDim --> Facts
```
