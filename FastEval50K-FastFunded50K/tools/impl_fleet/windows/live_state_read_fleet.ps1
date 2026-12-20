param([string]$Alias, [int]$Since=0)
$ErrorActionPreference = 'Stop'

function Read-FleetSample($Base) {
    for ($i = 0; $i -lt 3; $i++) {
        try {
            $text = Read-FleetText "$Base.txt.heartbeat" 8192
            $time = [DateTime]::UtcNow.ToString('o')
            [void](Read-FleetFields $text 'dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired')
            return @{sampleUtc=$time; text=$text}
        } catch {
            if ($i -eq 2) { throw }
            Start-Sleep -Milliseconds 100
        }
    }
}

function Invoke-FleetReplay($Pins, $Request) {
    Assert-Fleet ((Get-FleetDigest (Read-FleetBytes $Pins.python 134217728)) -ceq $Pins.pythonSha256)
    $psi = [Diagnostics.ProcessStartInfo]::new($Pins.python)
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardInputEncoding = $FleetEncoding
    foreach ($arg in '-I','-B', (Join-Path $PSScriptRoot fleet_replay.py)) { $psi.ArgumentList.Add($arg) }
    $proc = [Diagnostics.Process]::Start($psi)
    try {
        $result = $proc.StandardOutput.ReadToEndAsync()
        $errors = $proc.StandardError.ReadToEndAsync()
        $proc.StandardInput.Write((ConvertTo-Json $Request -Depth 8 -Compress))
        $proc.StandardInput.Close()
        Assert-Fleet ($proc.WaitForExit(16000) -and $proc.ExitCode -eq 0 -and !$errors.Result)
        return $result.Result.TrimEnd("`r","`n")
    } finally {
        if (!$proc.HasExited) { $proc.Kill($true) }
        $proc.Dispose()
    }
}

try {
    . "$PSScriptRoot/fleet_common.ps1"
    $cfg = Get-FleetConfig
    $r = $cfg.Registry
    $p = $cfg.Pins
    Assert-Fleet (!$args.Count -and $r.accounts.ContainsKey($Alias) -and $Since -ge 0 -and $Since -le 99999999)
    $a = $r.accounts[$Alias]
    $profile = $p.profiles[$Alias]
    $pin = $p.sources[$a.bot]
    $inventory = Read-FleetInventory $cfg
    $target = $inventory[$Alias]
    $manual = @($inventory.Values | Where-Object { $_.Files['manual'] }).Count -gt 0
    $first = Read-FleetSample $target.Base
    Start-Sleep -Seconds 7
    $second = Read-FleetSample $target.Base
    $log = Read-FleetText "$($target.Base).log" 33554432
    $source = [IO.Path]::Combine($p.ntRoot, 'bin', 'Custom', 'Strategies', "$($a.bot).cs")
    $dll = [IO.Path]::Combine($p.ntRoot, 'bin', 'Custom', 'NinjaTrader.Custom.dll')
    Assert-LocalPath $source
    Assert-LocalPath $dll
    Assert-Fleet ((Get-FleetDigest (Read-FleetBytes $source 16777216)) -ceq $pin.sha256 -and
        (Get-FleetDigest (Read-FleetBytes $dll 268435456)) -ceq $p.dllSha256)
    $request = @{
        host=$r.host; firm=$r.firm; feed=$r.feed; revision=$r.revision; contract=$r.contract
        alias=$Alias; account=$a; profile=$profile; profileSha256=(Get-FleetProfileHash $r $Alias $profile)
        build=$pin.build; sourceSha256=$pin.sha256; dllSha256=$p.dllSha256; loadedMvid=$p.loadedMvid
        processCount=@(Get-Process -Name NinjaTrader -ErrorAction SilentlyContinue).Count
        timezone=[TimeZoneInfo]::Local.Id; manual=$manual; base=$target.Base
        samples=@($first,$second); record=$target.Text; log=$log; since=$Since
        key=(Read-FleetText (Join-Path $FleetPrivate hmac.key) 128).TrimEnd("`r","`n")
    }
    $wire = Invoke-FleetReplay $p $request
    $after = Read-FleetInventory $cfg
    Assert-Fleet ($after[$Alias].Text.Equals($target.Text) -and
        (Read-FleetText "$($target.Base).log" 33554432).Equals($log))
    foreach ($name in $after.Keys) {
        Assert-Fleet ($after[$name].Files['manual'] -eq $inventory[$name].Files['manual'])
    }
    Write-FleetWire $wire
    exit 0
} catch { exit 1 }
