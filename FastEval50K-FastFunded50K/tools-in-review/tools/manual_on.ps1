# Manual handoff request for the one DEMO FastEval50K account (RECOVERY.md section 2), non-interactive: the .manual path is derived
# from the one format-9 DEMO record instead of being typed, then the block of RECOVERY.md runs unchanged (gate held exclusively,
# CreateNew of the switch, flush, close). Output passes through a DEMO-number mask on this side.
$ErrorActionPreference = 'Stop'
$d = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\FastEval50K'
$recs = @(Get-ChildItem -LiteralPath $d | Where-Object { $_.Name -match '^DEMO\d+\.txt$' })
if ($recs.Count -ne 1) { throw ("expected exactly one DEMO record, found " + $recs.Count) }
$text = Get-Content -LiteralPath $recs[0].FullName -Raw
$acct = [IO.Path]::GetFileNameWithoutExtension($recs[0].Name)
# R101 9.1: the exact format line and the record's account identity derived from the verified filename.
if ($text -cnotmatch '(?m)^format=9\r?$') { throw 'Expected format 9' }
if ($text -cnotmatch ('(?m)^account=' + [regex]::Escape($acct) + '\r?$')) { throw 'Record account mismatch' }
$path = Join-Path $d ($acct + '.manual')
if (Test-Path -LiteralPath $path) { throw 'a .manual switch already exists: leave it in place and verify the current run' }
& {
    $ErrorActionPreference = 'Stop'
    if (-not [System.IO.Path]::IsPathRooted($path) -or
        [System.IO.Path]::GetExtension($path) -cne '.manual') {
        throw 'Expected an absolute .manual path'
    }
    $gate = [System.IO.FileStream]::new(
        $path + '.gate', [System.IO.FileMode]::OpenOrCreate,
        [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    try {
        $before = [DateTime]::UtcNow
        $request = [System.IO.FileStream]::new(
            $path, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        try { $request.Flush($true) }
        finally { $request.Dispose() }
    }
    finally { $gate.Dispose() }
    Write-Output ("Request started UTC {0:o}" -f $before)
    Write-Output ("Request creation completed at {0:o} UTC for {1}" -f [DateTime]::UtcNow, $path)
}
