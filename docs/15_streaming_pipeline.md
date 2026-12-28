# streaming pipeline

Start a broker and run python stream.py produce. Run clean, deadletter, tumbling, sliding and curated as separate positional modes. clean --live repeats every ten seconds. Default mode stops after available input. The source reads up to 500 offsets per trigger. Reject events more than 30 minutes behind broker time. Deduplication and window finalization use a 10 minute event-time watermark. Five minute sliding windows advance each minute. New windows may be empty until later events arrive.

```mermaid
flowchart LR
Producer --> Kafka --> Parse --> Deduplicate --> Delta --> Windows
Parse --> DeadLetter
Delta --> Curated
```
Run python stream.py replay to republish source rows with their original IDs and source_ts, a fresh ts and a fresh ingestion timestamp. EVENTS caps each domain and RATE controls messages per second. Run python stream.py produce --live to generate ICU events until interrupted. Spark rejects timestamps more than one minute ahead of broker time.
