param([string]$Xlsx, [string]$Sheet, [string]$Pdf)
$x = New-Object -ComObject Excel.Application
$x.Visible = $false
$x.DisplayAlerts = $false
try {
    $wb = $x.Workbooks.Open((Resolve-Path $Xlsx).Path, 0, $true)
    $ws = $wb.Worksheets.Item($Sheet)
    $ws.ExportAsFixedFormat(0, $Pdf)
    $wb.Close($false)
} finally {
    $x.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($x) | Out-Null
}
