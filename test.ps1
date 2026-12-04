$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose --profile test run --rm --build test
if ($LASTEXITCODE -ne 0) { throw 'test failed.' }
