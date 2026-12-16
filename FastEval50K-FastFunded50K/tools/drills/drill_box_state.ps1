$ProgressPreference = 'SilentlyContinue'
$ErrorActionPreference = 'Stop'
$ct = [System.TimeZoneInfo]::FindSystemTimeZoneById('Central Standard Time')
function CT($t) { [System.TimeZoneInfo]::ConvertTime($t, $ct).ToString('yyyy-MM-dd HH:mm:ss') }
"now_ct=" + (CT (Get-Date))
$os = Get-CimInstance Win32_OperatingSystem
"boot_ct=" + (CT $os.LastBootUpTime)
"free_commit_gb=" + [math]::Round($os.FreeVirtualMemory / 1MB, 1)
$nt = @(Get-Process -Name NinjaTrader -ErrorAction SilentlyContinue)
"ninjatrader_running=" + $nt.Count
if ($nt.Count -gt 0) {
  "ninjatrader_pid=" + $nt[0].Id
  "ninjatrader_started_ct=" + (CT $nt[0].StartTime)
  "ninjatrader_private_gb=" + [math]::Round($nt[0].PrivateMemorySize64 / 1GB, 2)
}
$ag = @(Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'ats_agent' })
"agent_running=" + [bool]($ag.Count -gt 0)
$rn = @(Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like '*runner.py*' })
"runner_running=" + $rn.Count
"runner_stop_flag=" + (Test-Path 'C:\ats\stop_runner')
$q = @((qwinsta 2>$null) | Where-Object { $_ -match 'codexops' })
"session_active=" + [bool]($q -match 'Active')
$d = "$env:USERPROFILE\Documents\NinjaTrader 8\ATS\RangeForecast"
$lp = Join-Path $d 'labels_ES.csv'
"labels_exists=" + (Test-Path $lp)
if (Test-Path $lp) {
  $li = Get-Item $lp
  "labels_bytes=" + $li.Length
  "labels_lines=" + @(Get-Content $lp).Count
  "labels_sha256=" + (Get-FileHash $lp -Algorithm SHA256).Hash.ToLower()
}
$hp = Join-Path $d 'history_ES.csv'
if (Test-Path $hp) {
  $hi = Get-Item $hp
  "history_bytes=" + $hi.Length
  "history_lines=" + @(Get-Content $hp).Count
}
$dll = "$env:USERPROFILE\Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll"
if (Test-Path $dll) { "dll_sha256=" + (Get-FileHash $dll -Algorithm SHA256).Hash.ToLower() }
