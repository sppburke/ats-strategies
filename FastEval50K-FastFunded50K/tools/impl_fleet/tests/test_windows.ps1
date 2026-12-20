#requires -Version 7.2
param([switch]$InventoryOnly)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
. "$root/windows/fleet_common.ps1"
$testDir = Join-Path $PSScriptRoot ('lab-' + [guid]::NewGuid().ToString('N'))
$nt = Join-Path $testDir 'NinjaTrader 8'
$priv = Join-Path $testDir private
$checks = 0
function Check($value, $description) {
    if (!$value) { throw "FAIL $description" }
    $script:checks++
}
function Reject([scriptblock]$Block, $Description) {
    $failed = $false
    try { & $Block | Out-Null } catch { $failed = $true }
    Check $failed $Description
}
function Save($Path, $Body) { [IO.File]::WriteAllText($Path, $Body) }
function New-LabRegistry($Firm, $N) {
    $registry = @{schema=2; host='chi1'; firm=$Firm; feed='tradovate'; revision=1
                  contract='MNQ 03-27'; accounts=@{}}
    if ($Firm -eq 'boxcar') { $registry.feed = 'rithmic' }
    for ($i=1; $i -le $N; $i++) {
        $phase = if ($i -le 5) { 'e' } else { 'f' }
        $bot = if ($phase -eq 'e') { 'FastEval50K' } else { 'FastFunded50K' }
        if ($Firm -eq 'mffu') { $bot += '_MFFU' }
        $registry.accounts["${Firm}_$phase$i"] = @{account="SYNTH-ACCT$i"; stem="SYNTH_ACCT$i"
            binding=$i.ToString('x32'); stage='verified'; bot=$bot}
    }
    return $registry
}
function New-LabFiles($Registry, $Dir) {
    foreach ($account in $Registry.accounts.Values) {
        $folder = Join-Path $Dir $account.bot
        [void][IO.Directory]::CreateDirectory($folder)
        $base = Join-Path $folder $account.stem
        $mode = if ($account.bot.StartsWith('FastEval')) { "evaluation`nFundedVersion=10" } elseif ($account.bot -ceq 'FastFunded50K_MFFU') { "funded`nFundedVersion=21" } else { "funded`nFundedVersion=11" }
        $d = [datetime]::Now.AddHours(7).ToString('yyyy-MM-dd')
        Save "$base.txt" ("format=9`naccount=$($account.account)`nmode=$mode`nstart=50000`nfloor=-2000`nstatus=`nlastEod=$d`n" +
            "confirmedProfit=0`nconfirmedDate=$d`nmodelProfit=0`nmodelDate=$d`ndayPnl=0`ndayPnlDate=$d`n" +
            "recoveryRequired=0`npendingSignal=`npendingDate=`n")
        foreach ($suffix in 'log','txt.heartbeat','lock') { Save "$base.$suffix" '' }
    }
}
function Run-Script($Name, $Params, $Code) {
    $out = & "$testDir/$Name.ps1" @Params
    Check ($LASTEXITCODE -eq $Code) "$Name expected $Code got $LASTEXITCODE"
    return $out
}

try {
    [void][IO.Directory]::CreateDirectory($priv)
    foreach ($folder in 'owner','windows') {
        [void][IO.Directory]::CreateDirectory("$testDir/$folder")
        Copy-Item "$root/$folder/*.*" "$testDir/$folder/"
    }
    Reject { ConvertFrom-FleetJson '{"a":1,"\u0061":2}' } 'duplicate json'
    Reject { ConvertFrom-FleetJson '{"nested":{"a":1,"a":2}}' } 'nested duplicate json'
    Check ((Get-FleetStem 'A-Ω𝔸1') -ceq 'A_Ω__1') 'UTF16 stem'
    foreach ($bad in 'DEMO12','sImAcct','123','１２３') { Reject { Get-FleetStem $bad } 'forbidden account' }
    foreach ($firm in 'lucid','mffu','fundednext','boxcar') {
        $r = New-LabRegistry $firm 1
        $alias = "${firm}_e1"
        foreach ($pair in @(@(1,0.50d),@(1,-1),@(1.88d,0.94d),@(1.90d,0.95d),@(1.90d,-1),@(2.90d,1.44d))) {
            $profile = @{maxMicros=1; verifiedRoundTurn=$pair[0]; cashOnlyEntryPerMicro=$pair[1]
                abandonRoom=300; stage2ReopenCT=''}
            Assert-FleetProfile $r $alias $profile
        }
        foreach ($pair in @(@(0,-1),@(-1,-1),@(2.91d,-1),@(1.90d,0.93d),@(1.90d,-0.01d),@(1,1.01d))) {
            $profile.verifiedRoundTurn = $pair[0]
            $profile.cashOnlyEntryPerMicro = $pair[1]
            Reject { Assert-FleetProfile $r $alias $profile } 'invalid verified commission'
        }
        foreach ($stage in 'observe','calibrate') {
            $r.accounts[$alias].stage = $stage
            if ($stage -eq 'calibrate') { $profile.stage2ReopenCT = '2026-12-20T17:00' }
            $profile.verifiedRoundTurn = -1
            $profile.cashOnlyEntryPerMicro = -1
            Assert-FleetProfile $r $alias $profile
            $profile.maxMicros = 30
            Reject { Assert-FleetProfile $r $alias $profile } 'unqualified size'
            $profile.maxMicros = 1
            $profile.cashOnlyEntryPerMicro = 0.50d
            Reject { Assert-FleetProfile $r $alias $profile } 'unqualified debit'
            $profile.verifiedRoundTurn = 1
            Reject { Assert-FleetProfile $r $alias $profile } 'unqualified verified rate'
        }
        foreach ($n in 1,5,10) {
            $r = New-LabRegistry $firm $n
            Assert-FleetRegistry $r
            $dir = Join-Path $testDir "$firm$n"
            New-LabFiles $r $dir
            $cfg = @{Registry=$r; Pins=@{ntRoot=$dir}}
            $inv = Get-FleetInventory $cfg
            Check ($inv.Count -eq $n) 'inventory size'
            foreach ($alias in $r.accounts.Keys) {
                $a = $r.accounts[$alias]
                $max = if ($firm -eq 'mffu') { 30 } else { 40 }
                Assert-FleetMatrix $alias $firm $r.feed $a.bot $max
                Reject { Assert-FleetMatrix $alias $firm $r.feed $a.bot ($max+1) } 'ceiling'
                foreach ($other in $FleetBots.Keys) {
                    if ($a.bot -cne $other) { Reject { Assert-FleetMatrix $alias $firm $r.feed $other 1 } 'bot mixup' }
                }
            }
            $base = $inv["${firm}_e1"].Base
            foreach ($extra in "$base.tmp","$base.v8","$base.other","$base.heartbeat","$base.bak.txt",
                               (Join-Path (Split-Path $base) 'UNREGISTERED.log')) {
                Save $extra ''
                Reject { Get-FleetInventory $cfg } 'extra file'
                [IO.File]::Delete($extra)
            }
            [IO.File]::Delete("$base.txt.heartbeat")
            Reject { Get-FleetInventory $cfg } 'missing heartbeat'
            Save "$base.txt.heartbeat" ''
            Save "$base.txt" ((Read-FleetText "$base.txt").Replace('SYNTH-ACCT1','SYNTH_ACCT1'))
            Reject { Get-FleetInventory $cfg } 'raw ordinal mismatch'
        }
    }
    foreach ($collision in 'SYNTH_ACCT1','synth-acct1','SYNTH-ACCT1') {
        $r = New-LabRegistry lucid 10
        $r.accounts.lucid_f6.account = $collision
        $r.accounts.lucid_f6.stem = Get-FleetStem $collision
        Reject { Assert-FleetRegistry $r } 'cross bot collision'
    }
    $r = New-LabRegistry lucid 2
    $r.accounts.lucid_e2.binding = $r.accounts.lucid_e1.binding
    Reject { Assert-FleetRegistry $r } 'binding collision'
    $r = New-LabRegistry lucid 1
    $r.accounts.lucid_e1.extra = 1
    Reject { Assert-FleetRegistry $r } 'unknown field'
    Reject { Assert-FleetMatrix lucid_e1 fundednext cqg FastEval50K 1 } 'firm mismatch'
    Reject { Assert-FleetMatrix mffu_f1 mffu cqg FastFunded50K_MFFU 1 } 'feed mismatch'
    $registries = ConvertFrom-FleetJson (Read-FleetText "$root/fleet_accounts.json.example")
    $examples = ConvertFrom-FleetJson (Read-FleetText "$root/profiles.json.example")
    foreach ($id in 'chi1','chi4') {
        $r = $registries[$id]
        $i = 0
        foreach ($alias in $r.accounts.Keys) {
            $a = $r.accounts[$alias]
            $a.account = 'SYNTH-EXAMPLE' + (++$i)
            $a.stem = Get-FleetStem $a.account
            $a.binding = $i.ToString('x32')
            Assert-FleetProfile $r $alias $examples[$id].profiles[$alias]
        }
        Assert-FleetRegistry $r
    }
    if ($InventoryOnly) { Write-Output 'PASS inventory'; exit 0 }

    foreach ($cmd in 'verify ','VERIFY','state lucid_e1 01','state MFFU_e1','state SYNTH_ACCT1',"verify`n","state lucid_e1`n") {
        $env:SSH_ORIGINAL_COMMAND = $cmd
        $out = Run-Script windows/ssh_dispatch_fleet @{} 126
        Check (!$out) 'refusal must not echo'
    }
    $env:SSH_ORIGINAL_COMMAND = 'verify'
    $null = Run-Script windows/ssh_dispatch_fleet @{} 125
    $env:SSH_ORIGINAL_COMMAND = $null
    $r = New-LabRegistry lucid 2
    $r.accounts.lucid_e1.binding = 'b'*32
    New-LabFiles $r $nt
    $base = Join-Path $nt 'FastEval50K/SYNTH_ACCT1'
    $sibling = Join-Path $nt 'FastEval50K/SYNTH_ACCT2'
    $sourceDir = Join-Path $nt 'bin/Custom/Strategies'
    [void][IO.Directory]::CreateDirectory($sourceDir)
    $src = Join-Path $sourceDir FastEval50K.cs
    $dll = Join-Path (Split-Path $sourceDir) NinjaTrader.Custom.dll
    $source = 'namespace NinjaTrader.NinjaScript.Strategies.FastEval { public class FastEval50K { public string Build = "FastEval50K v46, module "; } }'
    Save $src $source
    $funded = 'namespace NinjaTrader.NinjaScript.Strategies.FastFunded { public class FastFunded50K { public string Build = "FastFunded50K v7, module "; public string Exclude = "FastPass50K"; } }'
    Save "$sourceDir/FastFunded50K.cs" $funded
    $assembly = $source + $funded
    Add-Type -TypeDefinition $assembly -OutputAssembly $dll
    foreach ($file in [IO.Directory]::GetFiles($sourceDir, '*.cs')) {
        [IO.File]::SetLastWriteTimeUtc($file, [DateTime]::UtcNow.AddMinutes(-2))
    }
    $python = (Get-Command python3 -CommandType Application | Select-Object -First 1).Source
    if ((Get-Item $python).LinkType) { $python = (Get-Item $python).ResolveLinkTarget($true).FullName }
    $mvid = '12345678-abcd-1234-1234-1234567890ab'
    $profile = @{maxMicros=40; verifiedRoundTurn=1.88; cashOnlyEntryPerMicro=0.94; abandonRoom=300; stage2ReopenCT=''}
    $p = @{ntRoot=$nt; python=$python; pythonSha256=(Get-FleetDigest (Read-FleetBytes $python 134217728))
        dllSha256=(Get-FleetDigest (Read-FleetBytes $dll)); diskMvid=[Reflection.Assembly]::Load([IO.File]::ReadAllBytes($dll)).ManifestModule.ModuleVersionId.ToString()
        loadedMvid=$mvid; sources=@{
            FastEval50K=@{build='v46'; sha256=(Get-FleetDigest (Read-FleetBytes $src))}
            FastFunded50K=@{build='v7'; sha256=(Get-FleetDigest (Read-FleetBytes "$sourceDir/FastFunded50K.cs"))}
        }
        profiles=@{lucid_e1=$profile; lucid_e2=$profile}}
    Save "$priv/fleet_accounts.json" (ConvertTo-Json $r -Depth 6)
    Save "$priv/profiles.json" (ConvertTo-Json $p -Depth 6)
    Save "$priv/hmac.key" ('e'*64)
    $FleetPrivate = $priv
    $cfg = Get-FleetConfig
    $wire = Run-Script windows/verify_live_install_fleet @{} 0
    $v = $wire | ConvertFrom-Json
    Check ($v.inventoryOk -and $v.roster.Count -eq 2 -and $wire -notmatch 'SYNTH') 'verify response'
    Check ($v.sources.Count -eq 2) 'inactive funded bot with FastPass50K directory exclusion'
    $p.sources.FastFunded50K_MFFU = $examples.chi4.sources.FastFunded50K_MFFU
    Save "$priv/profiles.json" (ConvertTo-Json $p -Depth 6)
    Reject { Get-FleetConfig } 'cross-firm source pin'
    $p.sources.Remove('FastFunded50K_MFFU')

    # Verify a separate, funded-only MFFU host with both v1 sources compiled.
    $mr = $registries.chi4
    $mr.accounts.Remove('mffu_e1')
    $mp = $p.Clone()
    $mp.ntRoot = Join-Path $testDir 'MFFU'
    $mp.profiles = @{mffu_f1=$examples.chi4.profiles.mffu_f1}
    $mp.sources = @{}
    New-LabFiles $mr $mp.ntRoot
    $mdir = Join-Path $mp.ntRoot 'bin/Custom/Strategies'
    [void][IO.Directory]::CreateDirectory($mdir)
    $mdll = Join-Path (Split-Path $mdir) NinjaTrader.Custom.dll
    $massembly = ''
    foreach ($type in 'Eval','Funded') {
        $bot = "Fast${type}50K"
        $code = if ($type -eq 'Eval') { $source } else { $funded }
        $code = $code.Replace("Fast$type {","Fast${type}Mffu {").Replace($bot,"${bot}_MFFU") -replace 'v(46|7),','v1,'
        $massembly += $code
        $path = Join-Path $mdir "${bot}_MFFU.cs"
        Save $path $code
        [IO.File]::SetLastWriteTimeUtc($path, [DateTime]::UtcNow.AddMinutes(-2))
        $mp.sources["${bot}_MFFU"] = @{build='v1'; sha256=(Get-FleetDigest (Read-FleetBytes $path))}
    }
    Add-Type -TypeDefinition $massembly -OutputAssembly $mdll
    $mp.dllSha256 = Get-FleetDigest (Read-FleetBytes $mdll)
    $mp.diskMvid = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($mdll)).ManifestModule.ModuleVersionId.ToString()
    Save "$priv/fleet_accounts.json" (ConvertTo-Json $mr -Depth 6)
    Save "$priv/profiles.json" (ConvertTo-Json $mp -Depth 6)
    $mv = (Run-Script windows/verify_live_install_fleet @{} 0) | ConvertFrom-Json
    Check ($mv.sources.Count -eq 2 -and $mv.roster.Count -eq 1 -and $mv.roster[0].alias -ceq 'mffu_f1') 'MFFU funded only'
    Save "$priv/fleet_accounts.json" (ConvertTo-Json $r -Depth 6)
    Save "$priv/profiles.json" (ConvertTo-Json $p -Depth 6)
    # Pin each modified assembly so only the legacy signature can cause rejection.
    $goodDll = [IO.File]::ReadAllBytes($dll)
    foreach ($legacy in @(
        'namespace NinjaTrader.NinjaScript.Strategies.FastPass { public class OldBot {} }'
        'namespace FastPass { public class FastPass50K {} }'
        'public class OldBuild { public string Banner = "FastPass50K v33"; }'
    )) {
        [IO.File]::Delete($dll)
        Add-Type -TypeDefinition ($assembly + $legacy) -OutputAssembly $dll
        $badPins = $p.Clone()
        $badPins.dllSha256 = Get-FleetDigest (Read-FleetBytes $dll)
        $badPins.diskMvid = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($dll)).ManifestModule.ModuleVersionId.ToString()
        Save "$priv/profiles.json" (ConvertTo-Json $badPins -Depth 6)
        $null = Run-Script windows/verify_live_install_fleet @{} 1
    }
    [IO.File]::WriteAllBytes($dll, $goodDll)
    Save "$priv/profiles.json" (ConvertTo-Json $p -Depth 6)
    Check (($v.roster | Where-Object alias -eq lucid_e1).profileSha256 -ceq '4c0f9b70e02fbaf4eed86e06c9b3d492ee14ade9bbbb6bedf0fab7ecbf01c78a') 'Linux profile parity'
    $env:SSH_ORIGINAL_COMMAND = 'verify'
    $dispatched = Run-Script windows/ssh_dispatch_fleet @{} 0
    Check (($dispatched | ConvertFrom-Json).op -ceq 'verify') 'dispatch absolute verifier'
    $env:SSH_ORIGINAL_COMMAND = 'state lucid_e9 99999999'
    $null = Run-Script windows/ssh_dispatch_fleet @{} 126
    $env:SSH_ORIGINAL_COMMAND = $null
    Save "$src" ($source.Replace('v46','v45'))
    $null = Run-Script windows/verify_live_install_fleet @{} 1
    Save $src $source
    [IO.File]::SetLastWriteTimeUtc($src, [DateTime]::UtcNow.AddMinutes(-2))
    Save "$sourceDir/Copy.cs" $source
    $null = Run-Script windows/verify_live_install_fleet @{} 1
    [IO.File]::Delete("$sourceDir/Copy.cs")
    Save "$sourceDir/FastPass.cs" 'legacy'
    $null = Run-Script windows/verify_live_install_fleet @{} 1
    [IO.File]::Delete("$sourceDir/FastPass.cs")
    [IO.File]::SetLastWriteTimeUtc($src, [DateTime]::UtcNow.AddMinutes(1))
    $null = Run-Script windows/verify_live_install_fleet @{} 1
    [IO.File]::SetLastWriteTimeUtc($src, [DateTime]::UtcNow.AddMinutes(-2))
    $wrong = Join-Path $nt FastEval50K_MFFU
    [void][IO.Directory]::CreateDirectory($wrong)
    Save "$wrong/SYNTH_ACCT1.log" ''
    Reject { Get-FleetInventory $cfg } 'wrong bot directory'
    [IO.File]::Delete("$wrong/SYNTH_ACCT1.log")
    if (!$IsWindows) {
        [void][IO.File]::CreateSymbolicLink("$base.manual", "$base.txt")
        Reject { Get-FleetInventory $cfg } 'linked switch'
        [IO.File]::Delete("$base.manual")
    }
    Save "$base.tmp" 'stale' 
    $null = Run-Script windows/live_state_read_fleet @{Alias='lucid_e1'} 1
    [IO.File]::Delete("$base.tmp")
    # Simulate a running dispatcher with one advancing heartbeat during a real seven-second read.
    $rid = 'a'*32
    $d = [datetime]::Now.AddHours(7).ToString('yyyy-MM-dd')
    $ts = [datetime]::Now.AddSeconds(-15).ToString('yyyy-MM-dd HH:mm:ss.fff')
    $rows = @(
        'session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=1.88'
        'trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 25, MaxMicros 40, quantity Strategy, brackets PerEntryExecution'
        "FastEval50K v46, module $mvid, Calculate=OnBarClose"
        "startup SYNTH-ACCT1 MNQ 03-27, run=$rid, stateOk=True, orders and prices connected=True, flat=True, recovery required=False "
        'signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree'
        "session $d, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading"
        'live on MNQ 03-27, start 50000.00, yardstick 225.50, active contract True, mode evaluation, status trading'
        "watchdog started, heartbeat $base.txt.heartbeat, run=$rid"
    )
    Save "$base.log" (($rows | ForEach-Object { "$ts $_`n" }) -join '')
    function New-Heartbeat($Instant) {
        $utc = $Instant.ToString('o')
        return "dispatchUtc=$utc`nlastCompletedAuditUtc=$utc`ncompleted=True`nheld=False`nrun=$rid`nmanualHold=False`nstateOk=True`nvalidated=True`nrecoveryRequired=False`n"
    }
    Save "$base.txt.heartbeat" (New-Heartbeat ([datetime]::UtcNow.AddSeconds(-2)))
    $writer = [powershell]::Create()
    [void]$writer.AddScript('param($Path,$Text) Start-Sleep -Seconds 3; [IO.File]::WriteAllText($Path,$Text)').AddArgument("$base.txt.heartbeat").AddArgument((New-Heartbeat ([datetime]::UtcNow.AddSeconds(2))))
    $writerTask = $writer.BeginInvoke()
    $busy = [IO.File]::Open("$base.lock", 'Open', 'ReadWrite', 'None')
    try {
        function Get-Process { [CmdletBinding()]param($Name) return 'Synthetic NT process' }
        $wire = Run-Script windows/live_state_read_fleet @{Alias='lucid_e1'; Since=0} 0
        Check ($wire -notmatch 'SYNTH|exception|heartbeat, run' -and ($wire | ConvertFrom-Json).count -eq 8) 'dual heartbeat'
    } finally {
        $busy.Dispose()
        $writer.EndInvoke($writerTask)
        $writer.Dispose()
        Remove-Item Function:Get-Process
    }
    $target = @{Firm='lucid'; Alias='lucid_e1'; Bot='FastEval50K'; Stem='SYNTH_ACCT1'}
    $null = Run-Script owner/manual_on_fleet ($target + @{Extra=1}) 1
    $collision = New-LabRegistry lucid 2
    $collision.accounts.lucid_e2.account = 'SYNTH_ACCT1'
    $collision.accounts.lucid_e2.stem = 'SYNTH_ACCT1'
    Save "$priv/fleet_accounts.json" (ConvertTo-Json $collision -Depth 6)
    $null = Run-Script owner/manual_on_fleet $target 1
    Save "$priv/fleet_accounts.json" (ConvertTo-Json $r -Depth 6)
    $record = Read-FleetText "$base.txt"
    Save "$base.txt" 'broken target'
    $null = Run-Script owner/manual_on_fleet $target 1
    Save "$base.txt" $record
    [IO.File]::Delete("$sibling.txt.heartbeat")
    Save "$sibling.txt" 'broken sibling'
    Reject { Read-FleetInventory $cfg } 'host inventory still requires the sibling'
    $null = Run-Script windows/live_state_read_fleet @{Alias='lucid_e1'} 1
    $null = Run-Script windows/verify_live_install_fleet @{} 1
    $null = Run-Script owner/manual_on_fleet $target 0
    Check ((Test-Path "$base.manual") -and !(Test-Path "$sibling.manual")) 'isolated switch'
    $null = Run-Script owner/manual_on_fleet $target 1
    $rid = 'a'*32
    $ts = [datetime]::Now.ToString('yyyy-MM-dd HH:mm:ss.fff')
    $utc = [datetime]::UtcNow.ToString('o')
    Save "$base.txt.heartbeat" ("dispatchUtc=$utc`nlastCompletedAuditUtc=$utc`ncompleted=True`nheld=True`nrun=$rid`n" +
        "manualHold=True`nstateOk=True`nvalidated=True`nrecoveryRequired=False`n")
    $ack = "$ts MANUAL ON UTC $utc $base.manual, run=$rid, HOLD, no authored orders until reconciliation and restart`n"
    $stop = "$ts watchdog stopped, recovery required=False , stateOk=True, validated=True, run=$rid`n"
    Save "$base.log" $stop
    $null = Run-Script owner/manual_release_fleet ($target + @{CheckStop=$true}) 1
    Save "$base.log" ($ack + $stop)
    foreach ($path in "$base.lock","$base.manual.gate") {
        $busy = [IO.File]::Open($path, 'Open', 'ReadWrite', 'None')
        try { $null = Run-Script owner/manual_release_fleet ($target + @{CheckStop=$true}) 1 }
        finally { $busy.Dispose() }
    }
    $null = Run-Script owner/manual_release_fleet ($target + @{CheckStop=$true}) 0
    Save "$base.log" ($ack + $ack + $stop)
    $null = Run-Script owner/manual_release_fleet ($target + @{Ack=$true}) 1
    $null = Run-Script owner/manual_release_fleet ($target + @{CheckStop=$true}) 0
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $null = Run-Script owner/manual_release_fleet ($target + @{Ack=$true}) 0
    Check ($timer.Elapsed.TotalSeconds -ge 20 -and !(Test-Path "$base.manual") -and
        (Test-Path "$base.manual.gate") -and (Test-Path "$base.lock")) '20s release'
    Check (!(Test-Path "$sibling.txt.heartbeat") -and (Read-FleetText "$sibling.txt") -ceq 'broken sibling' -and
        !(Test-Path "$sibling.manual") -and !(Test-Path "$sibling.manual.gate")) 'degraded sibling untouched'
    Write-Output "PASS Windows Fleet suite ($checks checks)"
} finally {
    $env:SSH_ORIGINAL_COMMAND = $null
    if (Test-Path -LiteralPath $testDir) { Remove-Item -LiteralPath $testDir -Recurse -Force }
}
