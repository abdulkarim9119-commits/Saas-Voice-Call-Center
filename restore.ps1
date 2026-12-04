param([Parameter(Mandatory=$true)][string]$Directory, [string]$Archive = 'vocalis-backup.tar.gz')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if ($Archive -ne [IO.Path]::GetFileName($Archive)) { throw 'Pass a filename for Archive.' }
$folder = (Resolve-Path -LiteralPath $Directory).Path
$running = docker compose ps --status running --services
if ($LASTEXITCODE -ne 0) { throw 'Could not check service state.' }
if ($running -contains 'web' -or $running -contains 'worker') { throw 'Stop web and worker before restoring.' }
docker compose run --rm --no-deps --volume "${folder}:/transfer:ro" web python -m vocalis.backup restore "/transfer/$Archive"
if ($LASTEXITCODE -ne 0) { throw 'Restore failed. Restore requires a new empty data volume.' }
