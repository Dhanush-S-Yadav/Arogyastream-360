$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot/.."
wsl -d Ubuntu --exec env LAKE=data/krishna /var/tmp/as360-75202f/.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
