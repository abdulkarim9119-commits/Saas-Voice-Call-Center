$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker info --format '{{.ServerVersion}}'
if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop and rerun setup.' }
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Compose configuration is invalid.' }
docker compose up --build -d --wait web worker
if ($LASTEXITCODE -ne 0) { throw 'Setup failed. If the host port is occupied, set $env:VOCALIS_PORT=3001 and retry.' }
docker compose port web 8000
Write-Host 'Provision an account using docker compose exec web python -m vocalis.admin "Demo" "demo@example.test"'
Write-Host 'Seed optional synthetic history using .\seed-demo.ps1 -Organization "Demo"'
