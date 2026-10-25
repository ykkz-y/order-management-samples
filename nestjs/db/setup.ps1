# Creates the tables (schema "nestjs" in database order_management) and sample data.
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 [-PostgresPassword <postgres password>]
#   -PostgresPassword is only needed when user orderapp / database order_management do not exist yet
#   (they are shared with the Django version).
# NOTE: existing tables in schema "nestjs" are dropped and recreated.
param(
    [string]$PostgresPassword = '',
    [string]$DbHost = 'localhost',
    [int]$Port = 5432,
    [string]$Psql = ''
)

$ErrorActionPreference = 'Stop'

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

function Invoke-Psql([string]$Title, [string]$User, [string]$Password, [string]$Database, [string]$File) {
    Write-Host "== $Title"
    $env:PGPASSWORD = $Password
    try {
        & $Psql -h $DbHost -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -q -f (Join-Path $PSScriptRoot $File)
    }
    finally {
        Remove-Item Env:PGPASSWORD
    }
    if ($LASTEXITCODE -ne 0) {
        throw "$Title failed (exit code $LASTEXITCODE)"
    }
}

$env:PGCLIENTENCODING = 'UTF8'
if ($PostgresPassword) {
    Invoke-Psql 'Create user and database' 'postgres' $PostgresPassword 'postgres' '01_create_database.sql'
}
Invoke-Psql 'Create tables' 'orderapp' 'orderapp' 'order_management' '02_create_tables.sql'
Invoke-Psql 'Load sample data' 'orderapp' 'orderapp' 'order_management' '03_seed_data.sql'
Write-Host 'Done.'
