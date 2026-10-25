# Local portal for the order management samples.
# Serves index.html and a small API on http://localhost:<Port>/ to start/stop each app and DBMS.
# Usage: powershell -ExecutionPolicy Bypass -File portal\portal.ps1 [-Port 8090] [-NoBrowser]
# Stop with Ctrl+C. Apps started from the portal keep running in their own windows.
param(
    [int]$Port = 8090,
    [switch]$NoBrowser
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$sampleRoot = Split-Path -Parent $root
$config = Get-Content (Join-Path $root 'apps.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$procs = @{}   # app key -> Process (the console window started by the portal)
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)

function Get-ListeningPorts {
    @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty LocalPort -Unique)
}

function Stop-Tree([int]$processId) {
    cmd.exe /c "taskkill /PID $processId /T /F >nul 2>&1"
}

function Get-Status {
    $listening = Get-ListeningPorts
    $apps = foreach ($a in $config.apps) {
        $tracked = $procs.ContainsKey($a.key) -and -not $procs[$a.key].HasExited
        $up = $listening -contains [int]$a.port
        [pscustomobject]@{
            key     = $a.key
            state   = $(if ($up) { 'running' } elseif ($tracked) { 'starting' } else { 'stopped' })
            managed = $tracked
        }
    }
    $dbs = foreach ($d in $config.dbs) {
        $svc = @(Get-Service -Name $d.services -ErrorAction SilentlyContinue)
        $state = 'missing'
        if ($svc.Count -gt 0) {
            $running = @($svc | Where-Object { $_.Status -eq 'Running' }).Count
            $pending = @($svc | Where-Object { $_.Status -match 'Pending' }).Count
            if ($running -eq $d.services.Count) { $state = 'running' }
            elseif ($pending -gt 0 -or $running -gt 0) { $state = 'starting' }
            else { $state = 'stopped' }
        }
        [pscustomobject]@{ key = $d.key; state = $state }
    }
    @{ apps = @($apps); dbs = @($dbs); isAdmin = $isAdmin }
}

function Start-App($app) {
    if ($procs.ContainsKey($app.key) -and -not $procs[$app.key].HasExited) { return }
    if ((Get-ListeningPorts) -contains [int]$app.port) { return }
    $dir = Join-Path $sampleRoot $app.dir
    $title = "OrderManagement - $($app.key) :$($app.port)"
    # Reload PATH from the registry so tools installed after this console was opened are found.
    $script = "`$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + " +
              "[Environment]::GetEnvironmentVariable('Path','User'); " +
              "`$Host.UI.RawUI.WindowTitle = '$title'; " + $app.command
    $procs[$app.key] = Start-Process powershell.exe -WorkingDirectory $dir -PassThru `
        -ArgumentList @('-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $script)
}

function Stop-App($app) {
    if ($procs.ContainsKey($app.key)) {
        if (-not $procs[$app.key].HasExited) { Stop-Tree $procs[$app.key].Id }
        $procs.Remove($app.key)
    }
    # Also stop an instance started outside the portal (e.g. from a terminal).
    $owners = @(Get-NetTCPConnection -State Listen -LocalPort $app.port -ErrorAction SilentlyContinue |
                Select-Object -ExpandProperty OwningProcess -Unique)
    foreach ($o in $owners) { if ($o -gt 4) { Stop-Tree $o } }
}

function Invoke-Db($db, [string]$verb) {
    $names = @($db.services)   # copy: Reverse() must not change the config
    if ($verb -eq 'Stop') { [array]::Reverse($names) }
    $list = ($names | ForEach-Object { "'" + $_ + "'" }) -join ','
    $script = "$verb-Service -Name $list"
    if ($isAdmin) {
        Invoke-Expression $script
    } else {
        # Starting/stopping services needs administrator rights: show the UAC prompt.
        Start-Process powershell.exe -Verb RunAs -WindowStyle Hidden -ArgumentList @('-NoProfile', '-Command', $script)
    }
}

function Send-Bytes($ctx, [int]$status, [byte[]]$bytes, [string]$type) {
    $res = $ctx.Response
    $res.StatusCode = $status
    $res.ContentType = $type
    $res.Headers['Cache-Control'] = 'no-store'
    $res.ContentLength64 = $bytes.Length
    $res.OutputStream.Write($bytes, 0, $bytes.Length)
    $res.Close()
}

function Send-Json($ctx, [int]$status, $obj) {
    $json = ConvertTo-Json -InputObject $obj -Depth 5 -Compress
    Send-Bytes $ctx $status ([Text.Encoding]::UTF8.GetBytes($json)) 'application/json; charset=utf-8'
}

function Invoke-Request($ctx) {
    $req = $ctx.Request
    $path = $req.Url.AbsolutePath
    if ($req.HttpMethod -eq 'GET') {
        if ($path -eq '/' -or $path -eq '/index.html') {
            Send-Bytes $ctx 200 ([IO.File]::ReadAllBytes((Join-Path $root 'index.html'))) 'text/html; charset=utf-8'
            return
        }
        if ($path -eq '/api/config') { Send-Json $ctx 200 $config; return }
        if ($path -eq '/api/status') { Send-Json $ctx 200 (Get-Status); return }
    }
    if ($req.HttpMethod -eq 'POST') {
        # Only accept requests from the portal page itself (blocks other web sites from calling the API).
        $origin = $req.Headers['Origin']
        if ($req.Headers['X-Portal'] -ne '1' -or ($origin -and $origin -ne "http://localhost:$Port")) {
            Send-Json $ctx 403 @{ error = 'forbidden' }
            return
        }
        if ($path -match '^/api/(apps|dbs)/([\w-]+)/(start|stop)$') {
            $kind, $key, $action = $Matches[1], $Matches[2], $Matches[3]
            $item = $config.$kind | Where-Object { $_.key -eq $key }
            if (-not $item) { Send-Json $ctx 404 @{ error = "unknown: $key" }; return }
            Write-Host ("{0:HH:mm:ss} {1} {2}" -f (Get-Date), $action, $key)
            if ($kind -eq 'apps') {
                if ($action -eq 'start') { Start-App $item } else { Stop-App $item }
            } else {
                Invoke-Db $item $(if ($action -eq 'start') { 'Start' } else { 'Stop' })
            }
            Send-Json $ctx 200 @{ ok = $true }
            return
        }
    }
    Send-Json $ctx 404 @{ error = 'not found' }
}

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
$listener.Start()
Write-Host "Portal: http://localhost:$Port/   (Ctrl+C to stop the portal)"
if ($isAdmin) { Write-Host 'Running as administrator: DBMS services start without a UAC prompt.' }
if (-not $NoBrowser) { Start-Process "http://localhost:$Port/" }
try {
    while ($listener.IsListening) {
        $task = $listener.GetContextAsync()
        while (-not $task.AsyncWaitHandle.WaitOne(500)) { }   # lets Ctrl+C work between waits
        $ctx = $task.GetAwaiter().GetResult()
        try {
            Invoke-Request $ctx
        } catch {
            Write-Host "error: $($_.Exception.Message)"
            try { Send-Json $ctx 500 @{ error = $_.Exception.Message } } catch { }
        }
    }
} finally {
    $listener.Stop()
    $listener.Close()
}
