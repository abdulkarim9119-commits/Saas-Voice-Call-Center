param([Parameter(Mandatory=$true)][string]$Organization)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose exec -T web python -m vocalis.seed $Organization
if ($LASTEXITCODE -ne 0) { throw 'Synthetic data seeding failed.' }
