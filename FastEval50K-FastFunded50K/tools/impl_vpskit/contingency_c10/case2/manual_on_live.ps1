# Owner request while the strategy is running. See HANDOFF_LIVE.md.
param($Bot)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3

# Shared discovery rules for both standalone helpers. Never send paths or exception text to the console.
function Refuse($reason) {
    $script:failure = $reason
    throw 'refused'
}

function Read-LinesShared($path) {
    # Allow the running strategy to replace the record during discovery.
    $share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        $stream = $reader = $null
        try {
            $stream = [IO.FileStream]::new($path, [IO.FileMode]::Open, [IO.FileAccess]::Read, $share)
            $reader = [IO.StreamReader]::new($stream)
            $lines = [Collections.Generic.List[string]]::new()
            while ($null -ne ($line = $reader.ReadLine())) { $lines.Add($line) }
            return ,$lines
        } catch [IO.IOException] {
            if ($attempt -eq 3) { throw }
            Start-Sleep -Milliseconds 100
        } finally {
            if ($null -ne $reader) { $reader.Dispose() }
            if ($null -ne $stream) { $stream.Dispose() }
        }
    }
}

function Get-LiveBase {
    $docs = [Environment]::GetFolderPath('MyDocuments')
    if ($docs -notmatch '\A(?:[a-z]:\\|/(?!/))') { Refuse 'local Documents unavailable' }
    $dir = [IO.DirectoryInfo]::new([IO.Path]::Combine($docs, 'NinjaTrader 8', $Bot))
    # Walk from the root down, including Documents and any redirected ancestors.
    $parents = @()
    for ($p = $dir; $null -ne $p; $p = $p.Parent) { $parents = @($p) + $parents }
    foreach ($p in $parents) {
        if ([IO.File]::GetAttributes($p.FullName) -band [IO.FileAttributes]::ReparsePoint) {
            Refuse 'linked directory'
        }
    }

    $stem = $null
    $seen = @{}
    foreach ($file in $dir.GetFileSystemInfos()) {
        if (($file.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $file.LinkType) {
            Refuse 'linked entry'
        }
        if ($file.Name -notmatch '\A(.*)\.(txt\.heartbeat|manual\.gate|txt|lock|log|manual)\z') { continue }
        $name = $Matches[1]
        $ext = $Matches[2]
        if ($file -isnot [IO.FileInfo] -or $name -cnotmatch '\A[\p{L}\p{Nd}_]+\z' -or
            $name -match '\A(?:Sim101|Playback101|\d+)\z' -or $ext -cne $ext.ToLowerInvariant()) {
            Refuse 'invalid or excluded account file'
        }
        if ($seen.ContainsKey($ext) -or ($null -ne $stem -and !$stem.Equals($name))) {
            Refuse 'ambiguous or mismatched account files'
        }
        $stem = $name
        $seen[$ext] = $true
    }
    if (!$seen['txt']) { Refuse 'single account record required' }
    if ($seen['manual']) { Refuse 'switch already present, verify current run' }

    $base = [IO.Path]::Combine($dir.FullName, $stem)
    $record = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($line in (Read-LinesShared "$base.txt")) {
        if ($line -cnotmatch '\A([^=]+)=([^=]*)\z' -or $record.ContainsKey($Matches[1])) {
            Refuse 'malformed or duplicate record field'
        }
        $record[$Matches[1]] = $Matches[2]
    }
    # PreparePaths in both bots maps each non-letter/non-digit UTF-16 char to '_'.
    if (!$record.ContainsKey('format') -or !$record.ContainsKey('account') -or
        !$record['format'].Equals('9') -or [string]::IsNullOrWhiteSpace($record['account']) -or
        !$stem.Equals([regex]::Replace($record['account'], '[^\p{L}\p{Nd}]', '_'))) {
        Refuse 'format or account mismatch'
    }
    return $base
}

$failure = 'cannot verify local strategy files'
try {
    if ($Bot -isnot [string] -or $Bot -cnotin 'FastEval50K','FastFunded50K' -or $args.Count) {
        Refuse 'use -Bot FastEval50K or -Bot FastFunded50K'
    }
    $path = (Get-LiveBase) + '.manual'
    if (![IO.Path]::IsPathRooted($path) -or [IO.Path]::GetExtension($path) -cne '.manual') {
        Refuse 'invalid switch path'
    }
    $failure = 'gate busy or unavailable'
    $gate = [IO.FileStream]::new("$path.gate", [IO.FileMode]::OpenOrCreate,
        [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    try {
        $failure = 'switch creation uncertain, inspect in place'
        $start = [DateTime]::UtcNow
        $request = [IO.FileStream]::new($path, [IO.FileMode]::CreateNew,
            [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $request.Flush($true) }
        finally { $request.Dispose() }
    } finally { $gate.Dispose() }
    Write-Output ("LIVE request created UTC {0:o} to {1:o} - verify acknowledgment" -f $start, [DateTime]::UtcNow)
    exit 0
} catch {
    Write-Output "LIVE request REFUSED - $failure"
    exit 1
}
