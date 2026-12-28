# functional requirements

Generate deterministic IDs, ingest content once, quarantine invalid versions, retain patient history and expose aggregate results. For a small clean run require 80 admissions, 80 discharges and 2,000 ICU readings. The dirty fixture should have exactly 14 rejects. Reprocess with acceptance.py on a fresh small lake.
