$ErrorActionPreference = 'Stop'
$placed = $false
$nt = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8'
$dir = Join-Path $nt 'bin\Custom\Strategies'
$old = Join-Path $dir 'FastPass50K.cs'
$new = Join-Path $dir 'FastEval50K.cs'
$save = Join-Path $nt 'StrategyArchive\@DATE@'
$backup = Join-Path $save 'FastPass50K.cs'
$src = 'C:\ats\FastEval50K_@DATE@.cs'
$prior = 'f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd'
function Digest($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
$lock = Join-Path $nt 'FastPass50K'
$locks = @(Get-ChildItem -LiteralPath $lock -File -Force | Where-Object { $_.Name -cmatch '^DEMO\d+\.lock$' })
if ($locks.Count -ne 1) { throw 'missing or ambiguous old lock' }
$handle = [IO.File]::Open($locks[0].FullName, 'Open', 'ReadWrite', 'None')
try {
    $stem = $locks[0].BaseName
    $files = @(Get-ChildItem -LiteralPath $lock -Force | Where-Object { $_.Name -match '^DEMO' })
    foreach ($item in $files) {
        if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            $item.Name -cnotmatch ('^' + $stem + '\.(lock|txt|txt\.heartbeat|log|manual\.gate)$')) { throw 'old authority or ambiguous inventory' }
    }
    if ((Digest (Join-Path $lock "$stem.txt")) -cne '@RECORD@' -or
        (Digest (Join-Path $lock "$stem.txt.heartbeat")) -cne '@HEART@' -or
        (Digest (Join-Path $lock "$stem.log")) -cne '@LOG@') { throw 'old state changed under lock' }
    if ($placed) {
        if ((Test-Path -LiteralPath $old) -or (Digest $backup) -cne $prior -or (Digest $new) -cne '@HASH@') { throw 'source continuity lost' }
        'old authority excluded'
        return
    }
    if ((Test-Path -LiteralPath $new) -or (Test-Path -LiteralPath $backup)) { throw 'destination exists' }
    if ((Digest $src) -cne '@HASH@') { throw 'staged source differs' }
    [IO.Directory]::CreateDirectory($save) | Out-Null
    if ((Digest $old) -cne $prior) { throw 'unexpected predecessor, expected v33' }
    [IO.File]::Move($old, $backup)
    if ((Test-Path -LiteralPath $old) -or (Digest $backup) -cne $prior) { throw 'archive mismatch' }
    "archived: $prior"
    [IO.File]::Copy($src, $new, $false)
    if ((Digest $new) -cne '@HASH@') { throw 'placed file differs' }
    "placed: @HASH@"
} finally { $handle.Dispose() }
