param([string]$Firm, [string]$Alias, [string]$Bot, [string]$Stem, [switch]$CheckStop, [switch]$Ack)
$ErrorActionPreference = 'Stop'

function Get-StopProof($Target) {
    $base = $Target.Base
    Assert-Fleet ($Target.Files['manual'] -and $Target.Files['manual.gate'])
    $log = Read-FleetBytes "$base.log" 33554432
    $hb = Read-FleetBytes "$base.txt.heartbeat" 8192
    $fields = Read-FleetFields ($FleetEncoding.GetString($hb)) 'dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired'
    $lines = $FleetEncoding.GetString($log) -split '\r?\n'
    $ts = '\A[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3} '
    $stop = $ts + 'watchdog stopped, recovery required=(?:False |True FP[LS][0-9]+_[0-9a-f]{32}), stateOk=(?:True|False), validated=(?:True|False), run=([0-9a-f]{32})\z'
    Assert-Fleet (!$lines[-1] -and $lines[-2] -cmatch $stop)
    $run = $Matches[1]
    Assert-Fleet ($fields.run -ceq $run -and $fields.held -ceq 'True' -and $fields.manualHold -ceq 'True')
    $acks = @($lines -cmatch ($ts + 'MANUAL (?:ON|OFF) '))
    $pattern = $ts + 'MANUAL ON UTC (\S+) ' + [regex]::Escape("$base.manual") +
        ", run=$run, HOLD, no authored orders until reconciliation and restart\z"
    Assert-Fleet ($acks.Count -and $acks[-1] -cmatch $pattern)
    $when = [DateTimeOffset]::ParseExact($Matches[1], 'o', [cultureinfo]::InvariantCulture)
    $stamp = [IO.File]::GetLastWriteTimeUtc("$base.manual")
    Assert-Fleet ($when.UtcDateTime -ge $stamp -and [IO.FileInfo]::new("$base.manual").Length -eq 0)
    return @($Target.Identity, (Get-FleetDigest $log), (Get-FleetDigest $hb), $stamp.Ticks,
        [IO.File]::GetLastWriteTimeUtc("$base.txt.heartbeat").Ticks,
        [IO.File]::GetLastWriteTimeUtc("$base.log").Ticks) -join '/'
}

try {
    . "$PSScriptRoot/../windows/fleet_common.ps1"
    $prior = Get-Variable FleetHandoffStop -Scope Global -ValueOnly -ErrorAction Ignore
    $global:FleetHandoffStop = $null
    Assert-Fleet (!$args.Count -and ($CheckStop.IsPresent -xor $Ack.IsPresent))
    $target = Resolve-FleetOwnerTarget $Firm $Alias $Bot $Stem
    $base = $target.Base
    $lock = [IO.File]::Open("$base.lock", 'Open', 'ReadWrite', 'None')
    try {
        $gate = [IO.File]::Open("$base.manual.gate", 'Open', 'ReadWrite', 'None')
        try {
            $proof = Get-StopProof $target
            if (!$CheckStop) {
                Assert-Fleet ($prior -and $prior -ceq $proof -and $target.Record.recoveryRequired -ceq '0')
                Start-Sleep -Seconds 20
                $after = Resolve-FleetOwnerTarget $Firm $Alias $Bot $Stem
                Assert-Fleet ($after.Text.Equals($target.Text) -and (Get-StopProof $after) -ceq $prior)
                Remove-Item -LiteralPath "$base.manual" -ErrorAction Stop
            }
        } finally { $gate.Dispose() }
    } finally { $lock.Dispose() }
    if ($CheckStop) {
        $global:FleetHandoffStop = $proof
        Write-Output 'STOP captured. Reconcile before release in this console.'
    } else { Write-Output 'HOLD removed after 20 seconds still. Gate and lock retained.' }
    exit 0
} catch { Write-Output 'RELEASE REFUSED'; exit 1 }
