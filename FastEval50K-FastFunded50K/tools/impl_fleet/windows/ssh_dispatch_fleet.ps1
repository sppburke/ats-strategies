# Dedicated ForceCommand. No parameters, no interpolation into a command line.
$ErrorActionPreference = 'Stop'
try {
    $cmd = [string]$env:SSH_ORIGINAL_COMMAND
    if ($args.Count) { exit 126 }
    if ($cmd -cmatch '\Averify\z') {
        $scriptName = 'verify_live_install_fleet.ps1'
        $params = @()
    } elseif ($cmd -cmatch '\Astate ((?:lucid|boxcar|mffu|fundednext)_[ef][1-9][0-9]?)(?: (0|[1-9][0-9]{0,7}))?\z') {
        $scriptName = 'live_state_read_fleet.ps1'
        $aliasName = $Matches[1]
        $params = @('-Alias', $aliasName, '-Since', [string][int]$Matches[2])
    } else { exit 126 }

    . "$PSScriptRoot/fleet_common.ps1"
    $config = Get-FleetConfig
    if ($params.Count -and !$config.Registry.accounts.ContainsKey($aliasName)) { exit 126 }
    $pwsh = Join-Path $PSHOME $(if ($IsWindows) { 'pwsh.exe' } else { 'pwsh' })
    $child = Join-Path $PSScriptRoot $scriptName
    Assert-LocalPath $child
    $env:SSH_ORIGINAL_COMMAND = $null
    $result = & $pwsh -NoProfile -NonInteractive -File $child @params 2>$null
    if ($LASTEXITCODE -ne 0 -or $result -isnot [string]) { exit 1 }
    Write-FleetWire $result
    exit 0
} catch { exit 125 }
