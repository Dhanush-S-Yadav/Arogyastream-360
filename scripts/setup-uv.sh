set -eu
# Run in a new checkout under Ubuntu WSL.
mkdir -p .tools
curl -fsSL https://github.com/astral-sh/uv/releases/download/0.8.22/uv-x86_64-unknown-linux-gnu.tar.gz | tar xz -C .tools
uv=.tools/uv-x86_64-unknown-linux-gnu/uv
"$uv" venv --python 3.11 .venv
"$uv" pip install --python .venv/bin/python -r requirements.lock
bash scripts/jars.sh
bash scripts/kafka-jars.sh
