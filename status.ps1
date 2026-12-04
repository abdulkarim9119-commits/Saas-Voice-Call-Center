$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose ps
if ($LASTEXITCODE -ne 0) { throw 'status failed.' }
