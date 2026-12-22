<#
.SYNOPSIS
    Write one strategy log to stdout with every private identity masked. Strictly read-only.

.DESCRIPTION
    Runs on Windows PowerShell 5.1 and PowerShell 7, normally through log_pull.sh over SSH.
    Copies <NtDir>\<Bot>\<stem>.log to memory through a ReadWrite and Delete share, closes it,
    then masks the copy. NinjaTrader can append, rename or replace its files at any moment.
    Sends whole lines only. A log above MaxBytes sends its newest whole lines.

    Exit 0  masked UTF-8 text written
    Exit 1  unexpected failure, nothing written
    Exit 2  invalid argument, nothing written
    Exit 3  no single log or no whole line, nothing written

.NOTES
    log_pull.sh drops this block, comment lines and indentation, because cmd.exe limits a command
    line to 8191 characters. Keep each comment on its own line and avoid here-strings.
#>
param(
    [string]$Bot,
    [string]$NtDir = "$env:USERPROFILE\Documents\NinjaTrader 8",
    [long]$MaxBytes = 16MB
)
$ErrorActionPreference = 'Stop'
try {
    if ($Bot -cnotin 'FastEval50K', 'FastFunded50K', 'FastEval50K_MFFU', 'FastFunded50K_MFFU' -or $MaxBytes -lt 1) { exit 2 }

    # Take the only log, or the log named after the only account record. Never guess.
    $files = @(Get-ChildItem -LiteralPath (Join-Path $NtDir $Bot) -File -Force)
    $logs = @($files | Where-Object { $_.Name -like '?*.log' -and $_.Name -notlike '*heartbeat*' })
    # The strategy writes _ for each character of the account name that is not a letter or digit.
    $stems = @($logs | ForEach-Object { [regex]::Escape($_.BaseName) -replace '_', '[^\p{L}\p{Nd}]' }) -join '|'
    if ($logs.Count -ne 1) {
        $records = @($files | Where-Object { $_.Extension -eq '.txt' })
        $logs = @($logs | Where-Object { $records.Count -eq 1 -and $_.BaseName -eq $records[0].BaseName })
    }
    if ($logs.Count -ne 1) { exit 3 }

    $share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    $stream = [IO.FileStream]::new($logs[0].FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, $share)
    try {
        $size = $stream.Length
        $start = [Math]::Max([long]0, $size - $MaxBytes)
        [void]$stream.Seek($start, [IO.SeekOrigin]::Begin)
        $bytes = [IO.BinaryReader]::new($stream).ReadBytes([int]($size - $start))
    }
    finally { $stream.Dispose() }

    # Leave out a first line cut by MaxBytes and a last line that is still being written.
    $from = 0
    if ($start) { $from = [Array]::IndexOf($bytes, [byte]10) + 1 }
    $count = [Array]::LastIndexOf($bytes, [byte]10) + 1 - $from
    if ($count -lt 1) { exit 3 }
    $text = [Text.UTF8Encoding]::new($false, $true).GetString($bytes, $from, $count)

    $part = '[^\\/:*?"<>|\r\n]+'
    $root = "(?:[a-z]:|\\\\$part)[\\/]+"
    # (?!) never matches, so an unknown user name cannot turn the last mask into an empty pattern.
    $names = @($env:USERNAME, $env:COMPUTERNAME, [IO.Path]::GetFileName($env:USERPROFILE), ($NtDir -replace '^.*[\\/]Users[\\/]+|[\\/].*$') |
        Where-Object { $_.Length -gt 2 } | ForEach-Object { [regex]::Escape($_) }) + '(?!)' -join '|'

    # Files in the state folder keep their suffix, so the watchdog and manual lines keep their grammar.
    $text = $text -replace "$root(?:$part[\\/]+)*?$Bot[\\/]+[\p{L}\p{Nd}_]+", 'NT8_STATE\LIVE'
    # Any name in an identity position is private, even one that differs from the file stem.
    $text = $text -replace '(?m)^(\S+ \S+ startup ).+?(?= MNQ )|(Simulation drills enabled on ).+?(?= at )', '$1$2LIVE'
    $text = $text -replace "(?<![\p{L}\p{Nd}])(?:$stems)[\p{L}\p{Nd}]*|(?<![a-z0-9])(?:LT[a-z0-9]{6,}|LTE\w+|Sim\d+)|(?-i:LT[A-Z0-9]{6,})|LTTWB[a-z0-9]+|DEMO\d+", 'LIVE'
    # An apostrophe inside a folder name continues the path. A closing quote or a new drive ends it.
    $text = $text -replace "$root(?:$part[\\/]+)*(?:(?![a-z]:[\\/])[^\\/:*?`"<>|\r\n,;']|'(?=\w))*", '[PATH]'
    $text = $text -replace '(?:\d{1,3}\.){3}\d{1,3}|(?<![\w:])(?:(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}|(?:[0-9a-f]{1,4}:)*[0-9a-f]{0,4}::[0-9a-f:]*)', '[IP]'
    $text = $text -replace '[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}|[0-9a-f]{64,}', '[ID]'
    # Telemetry JSON holds fixed codes only. A user name that equals one of them must not change it.
    $text = $text -replace "[\w.+-]+@[\w.-]+|(?<!\w)(?:$names)(?!\w)(?<!TELEMETRY_V1 .*)", '[USER]'

    [IO.MemoryStream]::new([Text.Encoding]::UTF8.GetBytes($text)).CopyTo([Console]::OpenStandardOutput())
    exit 0
}
catch { exit 1 }
