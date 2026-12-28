# system architecture

PostgreSQL is optional for the local console. Kafka and Druid run in separate profiles. The batch mart uses an aggregate snapshot. The stream has its own Delta directory and checkpoint namespace.

```mermaid
flowchart LR
Sources --> Batch --> Bronze --> Silver --> Gold --> API --> React
Kafka --> Spark --> Delta --> CuratedKafka --> Druid --> API
Gold --> PostgreSQL --> API
```
