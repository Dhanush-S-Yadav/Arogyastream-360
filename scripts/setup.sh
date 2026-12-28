set -eu
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
bash scripts/jars.sh
bash scripts/kafka-jars.sh
