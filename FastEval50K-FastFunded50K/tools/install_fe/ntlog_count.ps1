# R107-R112 2.2: NinjaTrader log lines since __SINCE__ (box clock), every log file of the day, counts only (no line printed).
# Timestamps are read independently of the rest of a record. Untimed lines are held until the next timestamp: they are ignored
# only when the timestamps before AND after them lie before the window; inside the window they are unparsed; when the
# surrounding timestamps straddle the window start, or a leading or trailing group cannot be placed, they are unresolved.
$ErrorActionPreference = 'Stop'
$since = '__SINCE__'
if ($since -notmatch '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d$') { "STOP: SINCE not set"; exit 1 }
$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\log'
$fs = @(Get-ChildItem -LiteralPath $dir -Filter ('log.' + $since.Substring(0, 10).Replace('-', '') + '*.txt'))
if ($fs.Count -eq 0) { "log acquired: False"; exit 1 }
$mW = 0; $mU = 0; $mB = 0; $mR = 0; $mF = 0; $mL = 0; $ok = 0
foreach ($f in $fs) {
  $s = New-Object IO.FileStream($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); $r = New-Object IO.StreamReader($s); $t = $r.ReadToEnd(); $r.Close()
  $w = 0; $u = 0; $b = 0; $rel = 0; $fp = 0; $l3 = 0; $prev = ''; $pn = 0; $pf = 0
  foreach ($l in ($t -split "`r?`n")) {
    if ($l -eq '') { continue }
    if ($l -match '^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)') {
      $ts = $Matches[1]
      if ($pn -gt 0) {
        if ($prev -ne '' -and $prev -ge $since) { $u += $pn; $rel += $pf } elseif ($ts -ge $since -or $prev -eq '') { $b += $pn; $rel += $pf }
        $pn = 0; $pf = 0
      }
      $prev = $ts
      if ($ts -ge $since) {
        $w++
        if ($l -match '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d:\d{3}\|(\d)\|\d+\|') { $lv = $Matches[1] } else { $lv = 'x'; $u++ }
        if ($lv -eq '3') { $l3++ }
        if ($l -match 'FastEval50K') { $fp++; if ($lv -ne '1' -and $lv -ne '2' -or $l -match 'rror|xception') { $rel++ } }
      }
    } else { $pn++; if ($l -match 'FastEval50K') { $pf++ } }
  }
  if ($pn -gt 0) { if ($prev -ne '' -and $prev -ge $since) { $u += $pn } else { $b += $pn }; $rel += $pf }
  $ok++
  if ($w -gt $mW) { $mW = $w }; if ($u -gt $mU) { $mU = $u }; if ($b -gt $mB) { $mB = $b }; if ($rel -gt $mR) { $mR = $rel }; if ($fp -gt $mF) { $mF = $fp }; if ($l3 -gt $mL) { $mL = $l3 }
}
"log files: " + $fs.Count + " | read: " + $ok
"window lines since " + $since + ": " + $mW
"unparsed lines in the window: " + $mU
"untimed lines at the window boundary: " + $mB
"lines naming FastEval50K: " + $mF
"relevant error lines: " + $mR
"level-3 lines from any source (information only): " + $mL
"log acquired: " + ($ok -eq $fs.Count)
