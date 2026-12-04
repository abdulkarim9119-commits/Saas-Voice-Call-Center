$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose logs --tail 100 web worker
if ($LASTEXITCODE -ne 0) { throw 'logs failed.' }
