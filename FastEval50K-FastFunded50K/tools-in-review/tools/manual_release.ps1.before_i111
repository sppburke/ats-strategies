$ErrorActionPreference = 'Stop'
function N($t) { throw "$t; nothing removed" }
$e = '__SINCE__'
if (-not ($e -match '^(\d+):([0-9a-f]{64})$')) { N 'expected <log lines>:<log sha256> from the accepted stopped state read (A8) not given' }
$cnt = [int]$Matches[1]; $dig = $Matches[2]
function Snap($p) { $fs = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite'); try { $ms = New-Object IO.MemoryStream; $fs.CopyTo($ms) } finally { $fs.Close() }; , $ms.ToArray() }
function Hex($b) { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($b) | ForEach-Object { $_.ToString('x2') }) }
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastPass50K'
$all = @(Get-ChildItem -LiteralPath $d)
$m = @($all | Where-Object { $_.Name -match '^DEMO\d+\.manual$' })
$recs = @($all | Where-Object { $_.Name -match '^DEMO\d+\.txt$' })
if ($m.Count -ne 1 -or $recs.Count -ne 1) { N ("ambiguous DEMO file set: switches " + $m.Count + ", records " + $recs.Count) }
$stem = [IO.Path]::GetFileNameWithoutExtension($m[0].Name)
if ([IO.Path]::GetFileNameWithoutExtension($recs[0].Name) -cne $stem) { N 'switch and record belong to different accounts' }
foreach ($s in 'txt.heartbeat', 'lock', 'log') {
 $f = @($all | Where-Object { $_.Name -cmatch ('^DEMO\d+\.' + [regex]::Escape($s) + '$') })
 if ($f.Count -ne 1 -or $f[0].Name -cne ($stem + '.' + $s)) { N "ambiguous or mismatched $s" }
}
if (-not (Test-Path -LiteralPath ($m[0].FullName + '.gate') -PathType Leaf)) { N 'gate file missing' }
$hb = Join-Path $d ($stem + '.txt.heartbeat'); $lk = Join-Path $d ($stem + '.lock'); $lg = Join-Path $d ($stem + '.log')
$owner = [IO.FileStream]::new($lk, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
try {
 $b0 = Snap $lg; $l0 = @([Text.Encoding]::UTF8.GetString($b0) -split "\r\n|\r|\n"); if ($l0.Count -and $l0[-1] -eq '') { $l0 = @($l0 | Select-Object -SkipLast 1) }
 if ($l0.Count -ne $cnt -or (Hex $b0) -ne $dig -or $l0[-1] -notmatch '^\S+ \S+ watchdog stopped, ') { N 'log differs from the accepted stop (line count, digest or last line)' }
 $t0 = (Get-Item -LiteralPath $hb).LastWriteTimeUtc
 Start-Sleep -Seconds 20
 if ((Get-Item -LiteralPath $hb).LastWriteTimeUtc -ne $t0) { N 'heartbeat changed' }
 if ((Hex (Snap $lg)) -ne $dig) { N 'log changed during the still check' }
 Remove-Item -LiteralPath $m[0].FullName
 "removed: DEMO.manual while holding the instance lock | heartbeat still since " + $t0.ToString('o') + " | gate kept: " + (Test-Path -LiteralPath ($m[0].FullName + '.gate')) + " | lock kept: " + (Test-Path -LiteralPath $lk)
} finally { $owner.Dispose() }
