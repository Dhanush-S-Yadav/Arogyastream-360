# low level design

pipeline.ingest computes SHA-256 over bytes and compares hashes to Bronze. Each nonempty landing file contributes rows with file, run, source, ingested and batch. src.model.parse flattens the Observation envelope. validate joins reference IDs and ranks identical ID and revision pairs. Each row receives its first failure reason.

```mermaid
flowchart LR
Files --> Hash --> NewContent --> Append --> Parse --> Validate --> Merge --> Publish
```
