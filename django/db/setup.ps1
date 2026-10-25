# Creates the PostgreSQL user/database, then the tables (Django migrations) and sample data.
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 -PostgresPassword <postgres password>
# NOTE: existing sample data is deleted and loaded again.
param(
    [Parameter(Mandatory = $true)]
    [string]$PostgresPassword,
    [string]$DbHost = 'localhost',
    [int]$Port = 5432,
    [string]$Psql = ''
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent

if (-not $Psql) {
    $command = Get-Command psql -ErrorAction SilentlyContinue
    if ($command) {
        $Psql = $command.Source
    }
    else {
        # The PostgreSQL installer does not add psql to PATH; use the newest installed version.
        $Psql = Get-ChildItem 'C:\Program Files\PostgreSQL\*\bin\psql.exe' -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
    }
}
if (-not $Psql) {
    throw 'psql was not found. Pass its path with -Psql.'
}

$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw 'The virtual environment was not found. Run "python -m venv .venv" and "pip install -r requirements.txt" first.'
}

function Invoke-Step([string]$Title, [scriptblock]$Action) {
    Write-Host "== $Title"
    & $Action
    if ($LASTEXITCODE -ne 0) {
        throw "$Title failed (exit code $LASTEXITCODE)"
    }
}

$env:PGPASSWORD = $PostgresPassword
$env:PGCLIENTENCODING = 'UTF8'
try {
    Invoke-Step 'Create user and database' {
        & $Psql -h $DbHost -p $Port -U postgres -d postgres -v ON_ERROR_STOP=1 -q -f (Join-Path $PSScriptRoot '01_create_database.sql')
    }
}
finally {
    Remove-Item Env:PGPASSWORD
}

$manage = Join-Path $root 'manage.py'
Invoke-Step 'Create tables (migrate)' { & $python $manage migrate --no-input }
Invoke-Step 'Load sample data' { & $python $manage seed_data }
Write-Host 'Done.'
