# Creates the OrderManagement database, tables and sample data.
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 [-Server "localhost\SQLEXPRESS"]
# NOTE: existing tables are dropped and recreated.
param(
    [string]$Server = 'localhost\SQLEXPRESS'
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Data

function Invoke-SqlFile([string]$Database, [string]$File) {
    Write-Host "[$Database] $File"
    $conn = New-Object System.Data.SqlClient.SqlConnection("Server=$Server;Database=$Database;Integrated Security=True")
    $conn.Open()
    try {
        $sql = Get-Content -Raw -Encoding UTF8 -Path (Join-Path $PSScriptRoot $File)
        # Split into batches on lines that contain only "GO"
        foreach ($batch in [regex]::Split($sql, '(?im)^\s*GO\s*$')) {
            if ($batch.Trim()) {
                $cmd = $conn.CreateCommand()
                $cmd.CommandText = $batch
                [void]$cmd.ExecuteNonQuery()
            }
        }
    }
    finally {
        $conn.Dispose()
    }
}

Invoke-SqlFile 'master' '01_create_database.sql'
Invoke-SqlFile 'OrderManagement' '02_create_tables.sql'
Invoke-SqlFile 'OrderManagement' '03_seed_data.sql'
Write-Host 'Done.'
