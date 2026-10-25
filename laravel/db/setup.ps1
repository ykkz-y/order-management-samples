# Creates the MySQL database/user, then the tables (Laravel migrations) and sample data.
# Usage: powershell -ExecutionPolicy Bypass -File db\setup.ps1 -RootPassword <MySQL root password>
# NOTE: all tables are dropped and recreated.
param(
    [Parameter(Mandatory = $true)]
    [string]$RootPassword,
    [string]$DbHost = '127.0.0.1',
    [int]$Port = 3306,
    [string]$Mysql = '',
    [string]$Php = ''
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
if (-not $Mysql) { $Mysql = Find-Tool 'mysql' 'C:\Program Files\MySQL\MySQL Server *\bin\mysql.exe' }
if (-not $Php) { $Php = Find-Tool 'php' "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\PHP.PHP*\php.exe" }
if (-not $Mysql) { throw 'mysql was not found. Pass its path with -Mysql.' }
if (-not $Php) { throw 'php was not found. Pass its path with -Php.' }
if (-not (Test-Path (Join-Path $root 'vendor'))) { throw 'vendor folder was not found. Run "composer install" first.' }

function Invoke-Step([string]$Title, [scriptblock]$Action) {
    Write-Host "== $Title"
    & $Action
    if ($LASTEXITCODE -ne 0) {
        throw "$Title failed (exit code $LASTEXITCODE)"
    }
}

$env:MYSQL_PWD = $RootPassword
try {
    Invoke-Step 'Create database and user' {
        Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot '01_create_database.sql') |
            & $Mysql --host=$DbHost --port=$Port --user=root --default-character-set=utf8mb4
    }
}
finally {
    Remove-Item Env:MYSQL_PWD
}

# OneDrive marks synced folders read-only, which makes PHP report them as not writable
# ("bootstrap\cache directory must be present and writable"). Clear the flag on Laravel's work folders.
$workDirs = @((Join-Path $root 'bootstrap\cache'), (Join-Path $root 'storage')) +
    (Get-ChildItem (Join-Path $root 'storage') -Directory -Recurse | ForEach-Object FullName)
foreach ($dir in $workDirs) {
    $item = Get-Item $dir -Force
    $item.Attributes = $item.Attributes -band (-bnot [IO.FileAttributes]::ReadOnly)
}

$artisan = Join-Path $root 'artisan'
$envFile = Join-Path $root '.env'
if (-not (Test-Path $envFile)) {
    Copy-Item (Join-Path $root '.env.example') $envFile
}
if (Select-String -Path $envFile -Pattern '^APP_KEY=\s*$' -Quiet) {
    Invoke-Step 'Generate application key' { & $Php $artisan key:generate --force }
}
Invoke-Step 'Create tables and load sample data' { & $Php $artisan migrate:fresh --seed --force }
Write-Host 'Done.'
