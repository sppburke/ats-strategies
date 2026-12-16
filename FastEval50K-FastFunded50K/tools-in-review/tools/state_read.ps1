$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
"nowUtc=" + [DateTime]::UtcNow.ToString('o')
$all = @(Get-ChildItem -LiteralPath $d -Force)
$recs = @($all | Where-Object { $_.Name -match '^DEMO\d+\.txt$' })
"records=" + $recs.Count
$ns = 'txt.heartbeat', 'log', 'lock', 'manual', 'manual.gate'
foreach ($n in $ns) { "files." + $n + "=" + @($all | Where-Object { $_.Name -match ('^DEMO\d+\.' + [regex]::Escape($n) + '$') }).Count }
if ($recs.Count -eq 1) {
 $stem = [IO.Path]::GetFileNameWithoutExtension($recs[0].Name)
 foreach ($n in $ns) { "stem." + $n + "=" + (Test-Path -LiteralPath (Join-Path $d ($stem + '.' + $n)) -PathType Leaf) }
 function RawHash($p) {
  $fs = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite')
  try { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($fs) | ForEach-Object { $_.ToString('x2') }) }
  finally { $fs.Dispose() }
 }
 $hb = Join-Path $d ($stem + '.txt.heartbeat')
 for ($k = 1; $k -le 2; $k++) {
  if (Test-Path -LiteralPath $hb -PathType Leaf) {
   if ($k -eq 2) { $heartbeatHash = RawHash $hb }
   foreach ($l in ((Get-Content -LiteralPath $hb -Raw) -split "`r?`n")) { if ($l -ne '') { "hb$k." + $l } }
   if ($k -eq 2) {
    if ($heartbeatHash -cne (RawHash $hb)) { throw 'heartbeat changed during read' }
    "heartbeatHash=" + $heartbeatHash
   }
  } else { "hb$k.missing=True" }
  if ($k -eq 1) { Start-Sleep -Seconds 7 }
 }
 "nowUtc2=" + [DateTime]::UtcNow.ToString('o')
 $startHash = RawHash $recs[0].FullName
 $rl = [IO.File]::ReadAllLines($recs[0].FullName)
 if ($startHash -cne (RawHash $recs[0].FullName)) { throw 'record changed' }
 "recordHash=" + $startHash
 "recmeta.lines=" + $rl.Count
 "recmeta.accountLines=" + @($rl | Where-Object { $_ -clike 'account=*' }).Count
 foreach ($l in $rl) {
  if ($l -clike 'account=*') { "recmeta.accountMatchesStem=" + ($l -ceq ('account=' + $stem)) } else { "rec." + $l }
 }
 $log = Join-Path $d ($stem + '.log')
 if (Test-Path -LiteralPath $log -PathType Leaf) {
  $fs = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite'); $ms = New-Object IO.MemoryStream; $fs.CopyTo($ms); $fs.Close(); $b = $ms.ToArray()
  $lines = @([Text.Encoding]::UTF8.GetString($b) -split "\r\n|\r|\n"); if ($lines.Count -and $lines[-1] -eq '') { $lines = @($lines | Select-Object -SkipLast 1) }
  "log.count=" + $lines.Count
  "log.terminated=" + ($b.Length -eq 0 -or $b[$b.Length - 1] -eq 10)
  "log.sha256=" + (-join ([Security.Cryptography.SHA256]::Create().ComputeHash($b) | ForEach-Object { $_.ToString('x2') }))
  $since = '__SINCE__'
  if ($since) { $sel = @($lines | Where-Object { $_.Length -ge 16 -and $_.Substring(0, 16) -ge $since }) } else { $sel = $lines }
  $su = @($sel | Where-Object { $_ -match '^\S+ \S+ startup (\S+) ' }); $suOk = @($su | Where-Object { $_ -match ('^\S+ \S+ startup ' + [regex]::Escape($stem) + ' ') })
  $dr = @($sel | Where-Object { $_ -match '^\S+ \S+ Simulation drills enabled on ' }); $drOk = @($dr | Where-Object { $_ -match ('^\S+ \S+ Simulation drills enabled on ' + [regex]::Escape($stem) + ' at ') })
  $sw = Join-Path $d ($stem + '.manual')
  $mo = @($sel | Where-Object { $_ -match 'MANUAL ON UTC \S+ ' }); $moOk = @($mo | Where-Object { $_ -match 'MANUAL ON UTC \S+ (.+), run=\S+, HOLD' -and $Matches[1] -ieq $sw })
  "id.startup=" + $suOk.Count + "/" + $su.Count
  "id.drill=" + $drOk.Count + "/" + $dr.Count
  "id.manualOn=" + $moOk.Count + "/" + $mo.Count
  "log.since=" + $since
  "log.sent=" + $sel.Count
  foreach ($l in $sel) { "log: " + $l }
 }
}
