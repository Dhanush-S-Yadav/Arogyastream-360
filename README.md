# ArogyaStream 360
**Enterprise Healthcare Data Lakehouse & Real-Time Intelligence Platform**

An independent healthcare data engineering portfolio using synthetic records. No hospital affiliation, clinical use or compliance certification. The implementation targets a laptop and runs the heavier services separately.

![Live events across the simulated hospital network](reports/live.png)

## Krishna Hospital · 20 branches and daily reports

Open **Live events** to see admissions, discharges, lab results and ICU readings from 20 city branches of the fictional Krishna Hospital. FastAPI pushes four simulated events per second using Server-Sent Events. The feed is shared by connected browsers. Pause freezes the display, and Resume jumps to the latest activity. The in-memory simulation resets when the server restarts. It is independent of Kafka and the historical Delta snapshots.

Open [Operations](http://127.0.0.1:8000/?view=operations) and choose a branch and reporting date. January 1–31, 2025 has synthetic records for every branch. The date and branch stay selected across the historical tabs. Reset filters returns to all branches on the latest day.

![Krishna Hospital daily report](reports/krishna-operations.png)

The local Windows launcher uses the network profile. For a fresh checkout, complete the environment and frontend setup below, then run the following in WSL from the repository root.

```bash
source .venv/bin/activate
export SPARK_LOCAL_IP=127.0.0.1 LAKE=data/krishna
python generate.py --profile network
python pipeline.py
python checks.py
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Use a separate shell with LAKE unset for the original two-hospital tests. The Streaming and Benchmarks pages show previously recorded trials when available. To test the network dashboard with Chrome installed, run `TEST_URL=http://127.0.0.1:8000 node live-test.mjs` in frontend.

## Start on the original Windows machine

Open PowerShell in this directory and run `.\scripts\local.ps1`. Visit http://127.0.0.1:8000 and http://127.0.0.1:8000/docs. Stop with Ctrl+C. The launcher uses the tested temporary WSL environment and existing local exports. Those files are excluded from Git. If that environment was cleaned up, use the fresh setup below. The dashboard is a historical synthetic snapshot. The streaming tab shows captured microbatch metrics.

## Fresh checkout

Use Ubuntu WSL2 x86-64 with curl, tar and Node 22 or 24 plus npm. Keep your workspace on the Linux filesystem for faster Delta operations. Run these commands from the project root.

```bash
bash scripts/setup-uv.sh
source .venv/bin/activate
export SPARK_LOCAL_IP=127.0.0.1
(cd frontend && npm ci && npm run build)
python generate.py
python pipeline.py
python checks.py
python -m pytest -q
python acceptance.py
python gx_check.py
python delta_lab.py
python bench.py
python postgres_test.py
python -m uvicorn backend.app:app --host 127.0.0.1
```

Use scripts/setup.sh instead if Python 3.11 with venv already exists. Run acceptance.py once after a fresh dirty baseline. It adds one CDC revision, deliberately blocks a run with MIN_SCORE=1 and restores the normal threshold. Preserve data/token.key with the lake. Use separate fresh checkouts for --profile medium, --profile large or --clean. Changing the generator profile in place mixes populations. Small is the verified profile. Large defines 7,202,020 primary rows plus support entities and optional faults.

## Architecture

```mermaid
flowchart LR
  Files[CSV and JSON] --> Landing
  REST --> Landing
  Landing --> Bronze --> Silver --> Gold
  Silver --> Quarantine
  Silver --> Postgres
  Gold --> Postgres --> FastAPI
  Gold --> FastAPI
  Devices --> Kafka --> SparkStreaming --> StreamDelta
  StreamDelta --> CuratedKafka
  Silver --> Export --> Druid --> FastAPI
  FastAPI --> React
  FastAPI --> Prometheus --> Grafana
  Airflow --> Bronze
```

The local PostgreSQL test seeds an operational table from admissions and exercises JDBC timestamp filters. The normal batch uses landing files. See [data flow](docs/09_data_flow.md), [model](docs/12_dimensional_model.md) and [limitations](KNOWN_ISSUES.md). The compact repository keeps entry points at root, shared Spark expressions under src and service configuration near its consumer.

## Service profiles

- **A · Local** uses the commands above. For PowerShell after installing .venv inside this checkout, scripts/demo.ps1 runs the batch then the API. A fresh run has no streaming or benchmark rows until those trials run.
- **B · Databricks** follows [the import guide](docs/17_databricks_guide.md). Use only a Free Edition account. No paid resources are needed.
- **C · Kafka** uses the extracted Apache Kafka 3.9.1 Scala 2.13 binary distribution. Set KAFKA_HOME to its absolute directory and run `bash scripts/broker-test.sh` on free ports 9092 and 9093. This starts a temporary broker and runs a bounded test before stopping it. For persistent work start `docker compose --profile stream up -d` then follow [streaming](docs/15_streaming_pipeline.md). The broker test requires a free port and isolated data. Keep checkpoints paired with the same broker history.
- **D · Airflow** follows [the isolated setup](docs/18_airflow_guide.md). Run `airflow dags test arogya_batch 2025-01-01` after import validation. Use the project interpreter for Spark and a separate constrained interpreter for Airflow.
- **E · OLAP** uses [Druid 31.0.1](docs/19_druid_guide.md). Unpack the binary distribution, export JAVA_HOME from `python -c 'import jdk4py;print(jdk4py.JAVA_HOME)'`, add its bin to PATH and run bin/start-nano-quickstart from the distribution root. Stop it after the SQL check. Keep quickstarts on an isolated development host.
- **F · Integration** is an unverified Compose option for larger hosts. Build the frontend first. Set POSTGRES_PASSWORD privately and API_DATABASE_URL for the container host postgres. Run `docker compose --profile full config -q` before `docker compose --profile full up --build`. Use a container-compatible Python environment for Airflow, not a Windows venv. The verified path uses WSL and sequential profiles.
- **Metrics** run `PROM_HOME=/path/to/prometheus GF_HOME=/path/to/grafana bash scripts/monitor-test.sh` with Prometheus 3.3.0 and Grafana 11.6.0 distributions. Test ports are 18000, 19090 and 13000. The script exits after checking a real scrape and dashboard provisioning.
- **Persistent mart** set DATABASE_URL to a private disposable PostgreSQL database before running warehouse.py. Its refresh truncates only the demo mart tables under arogya. The local postgres_test.py creates and stops its own disposable database. Never point it at production data.

## Results and interview materials

The first small run published 3,274 records and quarantined 14. The stream recovered 12 unique events and accepted two more. See [test evidence](TEST_RESULTS.md), [timings](BENCHMARK_RESULTS.md), [status](PROJECT_STATUS.md), [interview walkthrough](INTERVIEW.md), [150 questions](QUESTIONS.md) and [technical guides](docs/). Actual desktop and [mobile](reports/mobile.png) screenshots were captured from the local API. No cloud deployment or GitHub upload was performed.
