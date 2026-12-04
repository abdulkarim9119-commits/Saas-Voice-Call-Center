$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose up -d --wait web worker
if ($LASTEXITCODE -ne 0) { throw 'start failed.' }
