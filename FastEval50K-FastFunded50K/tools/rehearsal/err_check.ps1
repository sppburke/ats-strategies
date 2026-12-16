$ErrorActionPreference = 'Stop'
$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\log'
$f = Get-ChildItem -LiteralPath $dir -Filter ('log.' + (Get-Date -Format 'yyyyMMdd') + '*.txt') | Sort-Object Length -Descending | Select-Object -First 1
$fs = New-Object IO.FileStream($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); $sr = New-Object IO.StreamReader($fs); $t = $sr.ReadToEnd(); $sr.Close()
$ms = [regex]::Matches($t, "(?m)^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[^\r\n]*FastPass50K[^\r\n]*$")
"log lines naming FastPass50K: $($ms.Count)"
$err = @($ms | Where-Object { $_.Value -match 'rror|xception' })
"of which error-like: $($err.Count)"
foreach ($m in ($err | Select-Object -Last 2)) { $m.Groups[1].Value + " | " + (($m.Value -replace '^.*?FastPass50K','FastPass50K') -replace 'DEMO\d+','DEMO').Substring(0, [Math]::Min(300, ($m.Value -replace '^.*?FastPass50K','FastPass50K').Length)) }
