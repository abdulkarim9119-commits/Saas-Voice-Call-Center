$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose restart web worker
if ($LASTEXITCODE -ne 0) { throw 'restart failed.' }
