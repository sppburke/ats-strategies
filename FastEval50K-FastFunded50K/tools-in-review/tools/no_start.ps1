# Read-only proof for a completed queue with independently inspected OFF.
$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
$locks = @(Get-ChildItem -LiteralPath $d -Force | Where-Object { $_.Name -cmatch '^DEMO\d+\.lock$' })
if ($locks.Count -ne 1) { throw 'ambiguous lock' }
$stem = $locks[0].BaseName
$handle = [IO.File]::Open($locks[0].FullName,'Open','ReadWrite','None')
try {
    foreach ($i in 1,2) {
        if ($i -eq 2) { Start-Sleep -Seconds 20 }
        foreach ($file in (Get-ChildItem -LiteralPath $d -Force -Filter 'DEMO*')) {
            if ($file.Name -cnotmatch ('^'+$stem+'\.(lock|txt|txt\.heartbeat|log|manual|manual\.gate)$') -or
                $file.PSIsContainer -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'unknown DEMO state' }
        }
        foreach ($pair in @{'log'='@LOG@'; 'txt'='@RECORD@'; 'txt.heartbeat'='@HEART@'}.GetEnumerator()) {
            $p = Join-Path $d ($stem+'.'+$pair.Key)
            if ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pair.Value) { throw 'changed evidence' }
        }
        if (!(Test-Path -LiteralPath (Join-Path $d "$stem.manual") -PathType Leaf)) { throw 'missing switch' }
    }
    'EXCLUSIVE LOCK unchanged R2'
} finally { $handle.Dispose() }
