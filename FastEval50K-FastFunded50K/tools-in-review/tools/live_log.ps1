$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
Get-ChildItem -LiteralPath $d -Filter 'DEMO*' | ForEach-Object { "FILE " + ($_.Name -replace 'DEMO\d+','DEMO') + " " + $_.Length + " " + $_.LastWriteTime.ToString('HH:mm:ss') }
Get-ChildItem -LiteralPath $d -Filter 'DEMO*.log' | ForEach-Object { Get-Content -LiteralPath $_.FullName -Tail 15 }
Get-ChildItem -LiteralPath $d -Filter 'DEMO*.txt' | ForEach-Object { "STATE: " + ((Get-Content -LiteralPath $_.FullName) -join ' | ') }
