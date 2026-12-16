$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
if (Test-Path -LiteralPath $d) {
    $folder = Get-Item -LiteralPath $d -Force
    if (!$folder.PSIsContainer -or ($folder.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'unsafe state path' }
    if (@(Get-ChildItem -LiteralPath $d -Force | Where-Object { $_.Name -like 'DEMO*' }).Count) { throw 'DEMO evidence already exists' }
}
'DEMO files now: 0'
