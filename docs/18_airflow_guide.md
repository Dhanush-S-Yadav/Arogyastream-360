# airflow guide

Install Airflow in its own Python 3.11 environment using the CI constraints URL. Export PROJECT_ROOT=$PWD, PROJECT_PYTHON=$PWD/.venv/bin/python, AIRFLOW_HOME=$PWD/data/airflow, AIRFLOW__CORE__DAGS_FOLDER=$PWD/airflow/dags and AIRFLOW__CORE__LOAD_EXAMPLES=False. Run airflow db migrate, python tests/dags.py and airflow dags test arogya_quality 2025-01-01 using the Airflow environment. The daily batch chains stages. Maintenance, backfill and recovery are manual. Put a dated file in data/archive/YYYY-MM-DD.ndjson for a matching logical date. Schedule writers serially.

```mermaid
flowchart LR
Sensor --> Bronze --> Silver --> Gold --> Checks
```
