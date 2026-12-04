$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose stop web worker
if ($LASTEXITCODE -ne 0) { throw 'stop failed.' }
