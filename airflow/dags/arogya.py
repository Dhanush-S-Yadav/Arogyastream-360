import os, logging
from datetime import datetime, timedelta, timezone
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup
from airflow.sensors.python import PythonSensor
from pathlib import Path

home = os.getenv("PROJECT_ROOT", "/project")
python = os.getenv("PROJECT_PYTHON", "/project/.venv/bin/python")


def alert(ctx):
    logging.error("Arogya failure %s %s", ctx["run_id"], ctx["task_instance"].task_id)


def ready():
    return (Path(home) / "data/manifest.json").exists()


def build(name, commands, schedule=None):
    with DAG(
        "arogya_" + name,
        start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
        schedule=schedule,
        catchup=False,
        max_active_runs=1,
        default_args=dict(
            retries=1,
            retry_delay=timedelta(seconds=10),
            execution_timeout=timedelta(minutes=30),
            on_failure_callback=alert,
        ),
    ) as dag:
        previous = PythonSensor(
            task_id="manifest", python_callable=ready, timeout=120, poke_interval=10
        )
        with TaskGroup("process"):
            for i, command in enumerate(commands):
                task = BashOperator(
                    task_id="step_" + str(i),
                    cwd=home,
                    bash_command=command.replace("@python", python) + " ",
                    append_env=True,
                    env={"RUN_DATE": "{{ ds }}", "TRY": "{{ ti.try_number }}"},
                )
                previous >> task
                previous = task
    return dag


checks = "@python checks.py"
stages = ["@python pipeline.py " + x for x in ("bronze", "silver", "gold")]
for name, commands in dict(
    batch=[*stages, checks],
    bronze_to_silver=stages[1:2],
    silver_to_gold=stages[2:],
    quality=[checks],
    mart=["@python warehouse.py"],
    druid=["@python druid_load.py"],
    maintenance=["@python pipeline.py maintenance"],
    health=[checks],
    backfill=['@python backfill.py "$RUN_DATE"'],
    recovery=['test "$TRY" -gt 1', *stages],
).items():
    globals()["dag_" + name] = build(
        name, commands, {"batch": "@daily", "health": "@hourly"}.get(name)
    )
