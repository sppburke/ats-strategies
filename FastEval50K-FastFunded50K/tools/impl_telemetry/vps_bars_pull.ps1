<#
.SYNOPSIS
    Write recent MNQ one-minute database files to stdout as one JSON object. Strictly read-only.

.DESCRIPTION
    Runs on Windows PowerShell 5.1 and PowerShell 7, normally through bars_pull.sh over SSH.
    Copies each file to memory through a ReadWrite and Delete share and closes it before opening
    the next. NinjaTrader can write, rename or replace its files at any moment. Only the contract
    folder and the dated file name are sent, never a path. The newest days win at either limit.

    Output  {"files":{"MNQ 03-27/20261221.Last.ncd":"<base64>"}}
            A file that could not be read is left out and counted in a second key, "unread".

    Exit 0  JSON written
    Exit 1  unexpected failure, nothing written
    Exit 2  invalid argument, nothing written

.NOTES
    bars_pull.sh drops this block, comment lines and indentation, because cmd.exe limits a command
    line to 8191 characters. Keep each comment on its own line and avoid here-strings.
#>
param(
    [string]$SinceDate = [DateTime]::Now.AddDays(-14).ToString('yyyyMMdd', [Globalization.CultureInfo]::InvariantCulture),
    [string]$NtDir = "$env:USERPROFILE\Documents\NinjaTrader 8",
    [int]$MaxFiles = 60,
    [long]$MaxTotalBytes = 8MB
)
$ErrorActionPreference = 'Stop'
try {
    if ($SinceDate -cnotmatch '^\d{8}$' -or $MaxFiles -lt 1 -or $MaxTotalBytes -lt 1) { exit 2 }

    $files = @(Get-ChildItem -LiteralPath (Join-Path $NtDir 'db\minute') -Directory -Force |
        Where-Object { $_.Name -cmatch '^MNQ (03|06|09|12)-\d\d$' } |
        ForEach-Object { Get-ChildItem -LiteralPath $_.FullName -File -Force } |
        Where-Object { $_.Name -cmatch '^\d{8}\.Last\.ncd$' -and $_.Name.Substring(0, 8) -ge $SinceDate -and $_.Length -ge 28 -and $_.Length -le 512KB } |
        Sort-Object Name -Descending | Select-Object -First $MaxFiles)

    $share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    $total = 0
    $unread = 0
    $parts = @(foreach ($file in $files) {
        $bytes = $null
        $stream = $null
        try {
            $stream = [IO.FileStream]::new($file.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, $share)
            if ($stream.Length -le 512KB) { $bytes = [IO.BinaryReader]::new($stream).ReadBytes([int]$stream.Length) }
        }
        catch { $bytes = $null }
        finally { if ($stream) { $stream.Dispose() } }
        if ($null -eq $bytes) { $unread++; continue }
        $total += $bytes.Length
        if ($total -gt $MaxTotalBytes) { break }
        '"' + $file.Directory.Name + '/' + $file.Name + '":"' + [Convert]::ToBase64String($bytes) + '"'
    })

    $json = '{"files":{' + ($parts -join ',') + '}'
    if ($unread) { $json += ',"unread":' + $unread }
    [IO.MemoryStream]::new([Text.Encoding]::UTF8.GetBytes($json + '}')).CopyTo([Console]::OpenStandardOutput())
    exit 0
}
catch { exit 1 }
