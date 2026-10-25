# Creates the tables (schema "rails" in database order_management) and sample data.
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 [-PostgresPassword <postgres password>]
#   -PostgresPassword is only needed when user orderapp / database order_management do not exist yet
#   (they are shared with the Django version).
# NOTE: schema "rails" is dropped and recreated from db\schema.rb. Other schemas in the database are not touched.
param(
    [string]$PostgresPassword = '',
    [string]$DbHost = 'localhost',
    [int]$Port = 5432,
    [string]$Psql = '',
    [string]$Ruby = ''
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent

function Find-Tool([string]$Name, [string]$Fallback) {
    $command = Get-Command $Name -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    return Get-ChildItem $Fallback -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}

# Neither installer reliably puts these on PATH for already-open terminals.
if (-not $Psql) { $Psql = Find-Tool 'psql' 'C:\Program Files\PostgreSQL\*\bin\psql.exe' }
if (-not $Ruby) { $Ruby = Find-Tool 'ruby' 'C:\Ruby*\bin\ruby.exe' }
if (-not $Psql) { throw 'psql was not found. Pass its path with -Psql.' }
if (-not $Ruby) { throw 'ruby was not found. Pass its path with -Ruby.' }

function Invoke-Step([string]$Title, [scriptblock]$Action) {
    Write-Host "== $Title"
    & $Action
    if ($LASTEXITCODE -ne 0) {
        throw "$Title failed (exit code $LASTEXITCODE)"
    }
}

function Invoke-Psql([string]$User, [string]$Password, [string]$Database, [string]$File) {
    $env:PGPASSWORD = $Password
    try {
        & $Psql -h $DbHost -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -q -f (Join-Path $PSScriptRoot "sql\$File")
    }
    finally {
        Remove-Item Env:PGPASSWORD
    }
}

$env:PGCLIENTENCODING = 'UTF8'
if ($PostgresPassword) {
    Invoke-Step 'Create user and database' { Invoke-Psql 'postgres' $PostgresPassword 'postgres' '01_create_database.sql' }
}
Invoke-Step 'Drop schema' { Invoke-Psql 'orderapp' 'orderapp' 'order_management' '02_reset_schema.sql' }

$rails = Join-Path $root 'bin\rails'
Push-Location $root
try {
    Invoke-Step 'Create tables (db:migrate)' { & $Ruby $rails db:migrate }
    Invoke-Step 'Load sample data (db:seed)' { & $Ruby $rails db:seed }
}
finally {
    Pop-Location
}
Write-Host 'Done.'
