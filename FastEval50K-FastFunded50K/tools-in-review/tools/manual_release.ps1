# A10 template. Only flat_proof.py supplies the accepted A8 evidence and release code.
$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
$locks = @(Get-ChildItem -LiteralPath $d -File -Force | Where-Object { $_.Name -cmatch '^DEMO\d+\.lock$' })
if ($locks.Count -ne 1) { throw 'ambiguous instance lock' }
$owner = [IO.File]::Open($locks[0].FullName, 'Open', 'ReadWrite', 'None')
try {
    # Check the raw stopped record, heartbeat, log, gate and switch twice under the lock.
    throw 'A8 binding required'
} finally { $owner.Dispose() }
