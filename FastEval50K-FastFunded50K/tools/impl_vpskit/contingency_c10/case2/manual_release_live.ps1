# Owner only, in the same PowerShell window before and after reconciliation.
param($Bot, [switch]$CheckStop)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3

# Shared discovery rules for both standalone helpers. Never send paths or exception text to the console.
function Refuse($reason) {
    $script:failure = $reason
    throw 'refused'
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
    foreach ($ext in 'manual','manual.gate','lock','log','txt.heartbeat') {
        if (!$seen[$ext]) { Refuse 'incomplete release file set' }
    }

    $base = [IO.Path]::Combine($dir.FullName, $stem)
    $record = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($line in [IO.File]::ReadAllLines("$base.txt")) {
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
    # Reconciliation may replace the record, but must preserve the exact identity.
    $script:accountDigest = Get-Digest ([Text.Encoding]::UTF8.GetBytes($record['account']))
    if (!$CheckStop) {
        $keys = 'format account mode FundedVersion start floor status lastEod confirmedProfit confirmedDate ' +
                'modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate'
        foreach ($key in $keys.Split(' ')) {
            if (!$record.ContainsKey($key)) { Refuse 'incomplete record' }
        }
        if ($record.Count -ne 17 -or $record['recoveryRequired'] -cne '0' -or
            $record['pendingSignal'] -cne '' -or $record['pendingDate'] -cne '' -or
            $record['status'] -eq 'RECOVERY') { Refuse 'reconcile the record before release' }
    }
    return $base
}

function Get-Digest([byte[]]$bytes) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '') }
    finally { $sha.Dispose() }
}

# Both reads, and the separate stopped-state read, must describe the same stop.
function Get-StopProof($base) {
    $stream = [IO.File]::Open("$base.log", 'Open', 'Read', 'ReadWrite')
    $copy = [IO.MemoryStream]::new()
    try { $stream.CopyTo($copy); $bytes = $copy.ToArray() }
    finally { $stream.Dispose(); $copy.Dispose() }
    $utf8 = [Text.UTF8Encoding]::new($false, $true)
    $lines = $utf8.GetString($bytes) -split '\r\n|\r|\n'
    $count = $lines.Length - 1
    $stop = '\A\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} watchdog stopped, recovery required=' +
            '(?:False |True FP[LS]\d+_[0-9a-f]{32}), stateOk=(?:True|False), validated=(?:True|False), run=([0-9a-f]{32})\z'
    if (!$count -or $lines[-1] -cne '' -or $lines[-2] -cnotmatch $stop) {
        Refuse 'last log entry is not a complete stop'
    }
    $run = $Matches[1]
    $hb = "$base.txt.heartbeat"
    $stamp = [IO.File]::GetLastWriteTimeUtc($hb).Ticks
    $heartbeat = [IO.File]::ReadAllBytes($hb)
    $fields = $utf8.GetString($heartbeat) -split '\r\n|\r|\n'
    foreach ($key in 'dispatchUtc','lastCompletedAuditUtc','completed','held','run','manualHold',
                     'stateOk','validated','recoveryRequired') {
        $values = @($fields -match "^$key=")
        if ($values.Count -ne 1 -or $values[0] -cnotmatch "^$key=[^=]+$") { Refuse 'incomplete heartbeat' }
        if ($key -eq 'run' -and !$values[0].Equals("run=$run")) { Refuse 'stopped run mismatch' }
    }
    $switchStamp = [IO.File]::GetLastWriteTimeUtc("$base.manual").Ticks
    return "$Bot/$accountDigest/$count/$(Get-Digest $bytes)/$stamp/$(Get-Digest $heartbeat)/$switchStamp"
}

$failure = 'cannot verify local strategy files'
try {
    # A8 -> A10, one use in the same owner console. Never accept a fresh log at release.
    $prior = Get-Variable -Name LiveHandoffStop -Scope Global -ValueOnly -ErrorAction Ignore
    $global:LiveHandoffStop = $null
    if ($Bot -isnot [string] -or $Bot -cnotin 'FastEval50K','FastFunded50K' -or $args.Count) {
        Refuse 'use -Bot FastEval50K or -Bot FastFunded50K'
    }
    $base = Get-LiveBase
    if (!$CheckStop -and !$prior) { Refuse 'missing accepted stop, review with -CheckStop first' }
    $failure = 'instance lock busy or unavailable'
    $owner = [IO.FileStream]::new("$base.lock", [IO.FileMode]::Open,
        [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    try {
        $failure = 'gate busy or unavailable'
        $gate = [IO.FileStream]::new("$base.manual.gate", [IO.FileMode]::Open,
            [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
        try {
            $failure = 'cannot verify stop evidence'
            $proof = Get-StopProof $base
            if (!$CheckStop) {
                if ($proof -cne $prior) { Refuse 'stop evidence changed since review' }
                Start-Sleep -Seconds 20
                if (!(Get-LiveBase).Equals($base) -or (Get-StopProof $base) -cne $prior) {
                    Refuse 'files changed during still check'
                }
                $failure = 'switch removal uncertain, inspect in place'
                Remove-Item -LiteralPath "$base.manual"
            }
        } finally { $gate.Dispose() }
    } finally { $owner.Dispose() }

    if ($CheckStop) {
        $global:LiveHandoffStop = $proof
        Write-Output 'LIVE stop captured in this session - switch kept, reconcile before release'
    } else {
        Write-Output 'LIVE switch removed after 20 seconds still - lock and gate kept'
    }
    exit 0
} catch {
    Write-Output "LIVE release REFUSED - $failure"
    exit 1
}
