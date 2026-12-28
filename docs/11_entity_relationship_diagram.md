# entity relationship diagram

One admission maps to one site, patient and bed. Patients can return. Reuse a bed on the next simulated day after discharge. Transfers are recorded events without a destination bed allocation. The observation envelope is inspired by FHIR and is not a validated FHIR resource.

```mermaid
flowchart LR
Hospital --> Bed --> Admission
Patient --> Admission --> Lab
Doctor --> Admission --> DeviceReading
```
