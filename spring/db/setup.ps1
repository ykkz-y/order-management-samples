# Creates the ORDERAPP user, tables and sample data in Oracle (requires sqlplus on PATH).
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 -SystemPassword <SYSTEM password> [-Service "localhost:1521/FREEPDB1"]
# NOTE: existing tables are dropped and recreated.
param(
    [Parameter(Mandatory = $true)]
    [string]$SystemPassword,
    [string]$Service = 'localhost:1521/FREEPDB1'
)

$ErrorActionPreference = 'Stop'
# The .sql files are UTF-8; tell sqlplus so that Japanese text is loaded correctly.
$env:NLS_LANG = 'JAPANESE_JAPAN.AL32UTF8'

function Invoke-SqlFile([string]$Connect, [string]$File) {
    Write-Host "[$($Connect.Split('/')[0])] $File"
    & sqlplus -S -L $Connect "@$(Join-Path $PSScriptRoot $File)"
    if ($LASTEXITCODE -ne 0) {
        throw "sqlplus failed: $File (exit code $LASTEXITCODE)"
    }
}

Invoke-SqlFile "system/$SystemPassword@$Service" '01_create_user.sql'
Invoke-SqlFile "orderapp/orderapp@$Service" '02_create_tables.sql'
Invoke-SqlFile "orderapp/orderapp@$Service" '03_seed_data.sql'
Write-Host 'Done.'
