# monitoring

GET /metrics exposes cumulative API request counts and elapsed seconds, run counts, failure counts, last quality and stream metrics. The dashboard fetch time is a browser timestamp. latest is an event timestamp. For a run failure, inspect data/audit.ndjson and compare files with rejected. The monitored Compose profiles need the api service. Consumer group lag and per-executor JVM telemetry require additional exporters.
