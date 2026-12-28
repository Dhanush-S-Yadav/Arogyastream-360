# deployment guide

Profile A runs the local batch and API. B uses managed notebooks. C runs one Kafka broker and one Spark query at a time. D uses Airflow in a separate environment. E runs Druid after Spark exits. F is an optional Compose topology for a larger host. Keep all service ports on loopback. Use docker compose --profile full down without -v to retain state.

```mermaid
flowchart LR
Windows --> WSL2 --> Spark
WSL2 --> Airflow
Windows --> Docker --> Kafka
Docker --> PostgreSQL
```
