$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot/.."
wsl --exec bash scripts/demo.sh
if ($LASTEXITCODE -ne 0) { throw "WSL demo failed" }
