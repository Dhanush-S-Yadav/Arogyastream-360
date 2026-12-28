set -eu
export SPARK_LOCAL_IP=127.0.0.1
if [ -f .venv/bin/activate ]; then . .venv/bin/activate; fi
python generate.py
python pipeline.py
python checks.py
python -m pytest -q
python -m uvicorn backend.app:app --host 127.0.0.1
