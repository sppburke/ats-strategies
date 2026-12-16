# Read-only: the DEMO FastPass50K files (exist / size / time), the heartbeat's key fields and the bot's own log lines since a time.
$ErrorActionPreference = 'Stop'
$since = '__SINCE__'    # 'yyyy-MM-dd HH:mm' Chicago (the bot log's clock), or empty for the last 12 lines
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastPass50K'
"now UTC " + [DateTime]::UtcNow.ToString('o')
foreach ($f in @(Get-ChildItem -LiteralPath $d | Where-Object { $_.Name -match '^DEMO\d+\.(txt|log|lock|manual|manual\.gate|txt\.heartbeat)$' } | Sort-Object Name)) {
    "file " + $f.Name + " | " + $f.Length + " B | " + $f.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
}
$hb = @(Get-ChildItem -LiteralPath $d | Where-Object { $_.Name -match '^DEMO\d+\.txt\.heartbeat$' })
if ($hb.Count -eq 1) { "heartbeat: " + ((Get-Content -LiteralPath $hb[0].FullName -Raw) -replace '\s+', ' ').Trim() }
$rec = @(Get-ChildItem -LiteralPath $d | Where-Object { $_.Name -match '^DEMO\d+\.txt$' })
if ($rec.Count -eq 1) { "record: " + ((Get-Content -LiteralPath $rec[0].FullName -Raw) -replace '\r?\n', ' | ').Trim() }
$log = @(Get-ChildItem -LiteralPath $d | Where-Object { $_.Name -match '^DEMO\d+\.log$' })
if ($log.Count -eq 1) {
    $lines = @(Get-Content -LiteralPath $log[0].FullName)
    if ($since) { $lines = @($lines | Where-Object { $_.Length -ge 16 -and $_.Substring(0, 16) -ge $since }) } else { $lines = @($lines | Select-Object -Last 12) }
    "log lines: " + $lines.Count
    foreach ($l in $lines) { "  " + $l }
}
