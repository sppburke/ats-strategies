param([string]$Firm, [string]$Alias, [string]$Bot, [string]$Stem)
$ErrorActionPreference = 'Stop'
try {
    . "$PSScriptRoot/../windows/fleet_common.ps1"
    Assert-Fleet (!$args.Count)
    $target = Resolve-FleetOwnerTarget $Firm $Alias $Bot $Stem
    Assert-Fleet (!$target.Files['manual'])
    $path = "$($target.Base).manual"
    $gate = [IO.File]::Open("$path.gate", 'OpenOrCreate', 'ReadWrite', 'None')
    try {
        $current = Resolve-FleetOwnerTarget $Firm $Alias $Bot $Stem
        Assert-Fleet ($target.Identity -ceq $current.Identity -and !$current.Files['manual'])
        $request = [IO.File]::Open($path, 'CreateNew', 'Write', 'None')
        try { $request.Flush($true) } finally { $request.Dispose() }
    } finally { $gate.Dispose() }
    Write-Output 'HOLD requested. Verify MANUAL ON acknowledgment before takeover.'
    exit 0
} catch { Write-Output 'HOLD REFUSED'; exit 1 }
