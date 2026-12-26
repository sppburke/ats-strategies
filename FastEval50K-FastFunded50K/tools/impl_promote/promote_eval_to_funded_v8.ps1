#requires -Version 7.2
<#
.SYNOPSIS
Retire a passed FastEval50K evaluation and enroll its funded account on FastFunded50K v10.

.DESCRIPTION
Run on the Windows VPS in the 16:00-16:48 CT break, with every strategy row on the host disabled.
Nothing changes until every check passes. A later failure puts the original files back.
-DryRun runs the same checks and changes nothing.
-PinLoadedMvid is the short second step, once the funded row is running with its live settings.
Progress goes to the console. The only pipeline output is one line of JSON.
#>
[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(Mandatory)][ValidateSet('lucid', 'boxcar', 'fundednext')][string]$Firm,
    [string]$EvalAlias,
    [Parameter(Mandatory)][string]$FundedAlias,
    [string]$FundedAccount,                          # env:NAME or file:PATH, never the ID itself
    [string]$StagedV8Path,
    [string]$NtDir,                                  # defaults to ntRoot in profiles.json
    [string]$FleetDir = 'C:\ats-fleet',
    [string]$BackupRoot = 'C:\ats-backups',
    [ValidateSet('verified', 'observe')][string]$Stage = 'verified',
    [decimal]$VerifiedRoundTurn = 1.00,
    [decimal]$CashOnlyEntryPerMicro = 0.50,
    [int]$MaxMicros = 40,
    [string]$CompileScript,                          # Python GUI helper that presses F5, optional
    [int]$CompileTimeoutSeconds = 240,
    [int]$SettleSeconds = 60,
    [switch]$PinLoadedMvid,
    [switch]$DryRun,
    [switch]$SkipWindowCheck                         # dry runs and offline tests only
)
$ErrorActionPreference = 'Stop'
$given = $PSBoundParameters
$inv = [cultureinfo]::InvariantCulture
$fundedSha = '36717c41b2e26fbca647dfa76a8cf75c90bac2580b44ddfb85bfff57b56896a8'
$guid = '[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}'

$secrets = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$lines = [Collections.Generic.List[string]]::new()
$problems = [Collections.Generic.List[string]]::new()
$locks = @{}
$evalFiles = @()
$archive = $oldSource = $failure = $result = $null
$changing = $placed = $compiled = $configTouched = $done = $false

function Get-CtNow { [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow, 'Central Standard Time') }

function Test-BreakWindow([datetime]$Now) {
    $minute = $Now.Hour * 60 + $Now.Minute
    return $minute -ge 960 -and $minute -le 1008
}

function Hide([string]$Text) {
    foreach ($s in $secrets | Sort-Object Length -Descending) {
        $Text = $Text.Replace($s, '[ACCOUNT]', [StringComparison]::OrdinalIgnoreCase)
    }
    # State files are named after accounts, including ones that are not registered.
    return $Text -replace '(Fast(?:Eval|Funded)50K[\\/])[^\\/\s''"]+', '$1[FILE]'
}

function Say([string]$Text) {
    $line = '[{0:HH:mm:ss} CT] {1}' -f (Get-CtNow), (Hide $Text)
    $lines.Add($line)
    Write-Host $line
}

function Check([bool]$Ok, [string]$Problem) {
    if (!$Ok) { $problems.Add($Problem); Say "REFUSE $Problem" }
}

function Read-FundedAccount([string]$Reference) {
    if ($Reference -match '\Aenv:([A-Za-z_][A-Za-z0-9_]*)\z') { $value = [Environment]::GetEnvironmentVariable($Matches[1]) }
    elseif ($Reference -match '\Afile:(.+)\z') { $value = [IO.File]::ReadAllText($Matches[1]) }
    else { throw '-FundedAccount takes env:NAME or file:PATH, never the account ID itself' }
    $value = "$value".Trim()
    if (!$value) { throw 'the -FundedAccount source is empty' }
    [void]$secrets.Add($value)
    return $value
}

function Open-Lock([string]$Path) {
    # A running strategy holds this file exclusively, so a second open fails.
    try { return [IO.File]::Open($Path, 'Open', 'ReadWrite', 'None') } catch { return $null }
}

function Write-Config([string]$Path, [string]$Text) {
    # File.Replace swaps in one step and keeps the original file's ACL on Windows.
    $tmp = "$Path.promote.tmp"
    try {
        $bytes = $FleetEncoding.GetBytes($Text)
        $out = [IO.FileStream]::new($tmp, [IO.FileMode]::Create, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $out.Write($bytes, 0, $bytes.Length); $out.Flush($true) } finally { $out.Dispose() }
        [IO.File]::Replace($tmp, $Path, [NullString]::Value)
    } finally { [IO.File]::Delete($tmp) }
}

function Read-FleetProposed([string]$RegistryText, [string]$ProfilesText) {
    # Get-FleetConfig reads both files through Read-FleetText. Hand it unsaved text instead,
    # so the installed Fleet code approves the exact bytes before they reach the disk.
    function Read-FleetText($Path) {
        if ((Split-Path $Path -Leaf) -ceq 'fleet_accounts.json') { return $RegistryText }
        return $ProfilesText
    }
    return Get-FleetConfig
}

function Get-FeeNumber([decimal]$Fee) {
    # Two fixed decimals keep 1.00 readable in the file. Fleet rejects a third.
    if ($Fee -eq -1) { return -1 }
    return [decimal]::Parse($Fee.ToString('0.00', $inv), $inv)
}

function New-ConfigText([string]$Binding, [string]$DllSha256, [string]$DiskMvid) {
    # Edit the parsed originals, so every value this script does not own keeps its exact text.
    $r = [Text.Json.Nodes.JsonNode]::Parse($registryText)
    $p = [Text.Json.Nodes.JsonNode]::Parse($profilesText)
    $enrollment = [ordered]@{ bot = 'FastFunded50K'; account = $account; stem = $stem; binding = $Binding; stage = $Stage }
    $limits = [ordered]@{ maxMicros = $size; verifiedRoundTurn = $turn; cashOnlyEntryPerMicro = $cash
        abandonRoom = 300; stage2ReopenCT = '' }
    $r['revision'] = [Text.Json.Nodes.JsonNode]::Parse([string]$newRevision)
    [void]$r['accounts'].Remove($EvalAlias)
    $r['accounts'][$FundedAlias] = [Text.Json.Nodes.JsonNode]::Parse((ConvertTo-Json $enrollment))
    [void]$p['profiles'].Remove($EvalAlias)
    $p['profiles'][$FundedAlias] = [Text.Json.Nodes.JsonNode]::Parse((ConvertTo-Json $limits))
    $p['sources']['FastFunded50K'] = [Text.Json.Nodes.JsonNode]::Parse((ConvertTo-Json ([ordered]@{ build = 'v10'; sha256 = $fundedSha })))
    # Fleet requires one pin per installed source, whether or not an account still uses it.
    if (!(Test-Path -LiteralPath $evalSource)) { [void]$p['sources'].Remove('FastEval50K') }
    $p['dllSha256'] = [Text.Json.Nodes.JsonNode]::Parse("`"$DllSha256`"")
    $p['diskMvid'] = [Text.Json.Nodes.JsonNode]::Parse("`"$DiskMvid`"")
    $options = [Text.Json.JsonSerializerOptions]::new()
    $options.WriteIndented = $true
    return @{ registry = $r.ToJsonString($options) + "`n"; profiles = $p.ToJsonString($options) + "`n" }
}

function Get-BuildPins($Config) {
    # The installed verifier decides: source hashes, one banner per build, DLL newer than every source.
    $bytes = Read-FleetBytes $dll 268435456
    $Config.Pins.dllSha256 = Get-FleetDigest $bytes
    $Config.Pins.diskMvid = Get-DiskMvid $bytes
    [void]@(Test-FleetBinaries $Config)
    return @{ dllSha256 = $Config.Pins.dllSha256; diskMvid = $Config.Pins.diskMvid }
}

function Wait-Build($Config) {
    $deadline = [DateTime]::UtcNow.AddSeconds($CompileTimeoutSeconds)
    if ($CompileScript) {
        Say 'COMPILE running the compile helper'
        & $Config.Pins.python -u $CompileScript *> $null
        Say "COMPILE helper exit code $LASTEXITCODE"
    } else { Say "COMPILE press F5 in the NinjaScript Editor now, waiting up to $CompileTimeoutSeconds seconds" }
    while ($true) {
        $pins = $null
        try { $pins = Get-BuildPins $Config } catch { Write-Debug 'build not verified yet' }
        # NinjaTrader can write the DLL more than once. Accept it after a quiet period.
        $quiet = ([DateTime]::UtcNow - [IO.File]::GetLastWriteTimeUtc($dll)).TotalSeconds
        if ($pins -and $quiet -ge $SettleSeconds) { return $pins }
        if ([DateTime]::UtcNow -ge $deadline) { throw 'no verified FastFunded50K v10 build appeared in time, check the editor for compile errors' }
        Start-Sleep -Seconds 1
    }
}

function Grant-ReadOnly {
    $ro = "$([Environment]::MachineName)\fleetwatch_ro"
    foreach ($grant in @(@($fundedDir, '(RX)'), @($fundedDir, '(OI)(R)'), @($strategies, '(OI)(CI)(RX)'), @($dll, '(R)'))) {
        & icacls.exe $grant[0] /grant "${ro}:$($grant[1])" *> $null
        if ($LASTEXITCODE -ne 0) { throw "icacls could not grant fleetwatch_ro $($grant[1]) on $($grant[0])" }
    }
}

function Restore-Original {
    # Work from what is on disk, and let no failed step strand the others. Returns the failure count.
    $failed = 0
    if ($configTouched) {
        foreach ($file in @($profilesPath, $profilesText), @($registryPath, $registryText)) {
            try { if ((Read-FleetText $file[0]) -cne $file[1]) { Write-Config $file[0] $file[1] } } catch { $failed++ }
        }
    }
    foreach ($file in $evalFiles) {
        $copy = Join-Path $archive $file.Name
        try { if ([IO.File]::Exists($copy) -and ![IO.File]::Exists($file.FullName)) { [IO.File]::Move($copy, $file.FullName) } }
        catch { $failed++ }
    }
    if ($placed -and !$compiled) {
        try {
            [IO.File]::Delete("$fundedSource.tmp")
            if ($oldSource) { [IO.File]::Copy((Join-Path $archive 'replaced_FastFunded50K.cs'), $fundedSource, $true) }
            else { [IO.File]::Delete($fundedSource) }
        } catch { $failed++ }
    }
    return $failed
}

function Invoke-Fleet([string]$Name, [string[]]$Arguments) {
    # Same call the SSH dispatcher makes.
    $pwsh = Join-Path $PSHOME $(if ($IsWindows) { 'pwsh.exe' } else { 'pwsh' })
    $wire = & $pwsh -NoProfile -NonInteractive -File (Join-Path $FleetDir "windows/$Name.ps1") @Arguments 2>$null
    if ($LASTEXITCODE -ne 0 -or $wire -isnot [string]) { return $null }
    return ConvertFrom-Json $wire
}

try {
    $Firm = $Firm.ToLowerInvariant()
    $now = Get-CtNow
    Say ("START {0} {1:yyyy-MM-dd HH:mm} CT{2}" -f $(if ($PinLoadedMvid) { "pin $FundedAlias" } else { "$EvalAlias -> $FundedAlias" }),
        $now, $(if ($DryRun) { ', dry run' }))

    # Fleet's installed code supplies every rule about identity, records and binaries.
    . (Join-Path $FleetDir 'windows/fleet_common.ps1')
    $verifier = Join-Path $FleetDir 'windows/verify_live_install_fleet.ps1'
    $ast = [Management.Automation.Language.Parser]::ParseFile($verifier, [ref]$null, [ref]$null)
    foreach ($fn in $ast.FindAll({ $args[0] -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)) {
        . ([scriptblock]::Create($fn.Extent.Text))
    }
    $registryPath = Join-Path $FleetPrivate 'fleet_accounts.json'
    $profilesPath = Join-Path $FleetPrivate 'profiles.json'
    try { $cfg = Get-FleetConfig } catch { throw 'the installed Fleet config does not validate, fix that first' }
    $registry = $cfg.Registry
    foreach ($a in $registry.accounts.Values) { [void]$secrets.Add($a.account); [void]$secrets.Add($a.stem) }
    if ($registry.firm -cne $Firm) { throw "this host is enrolled for $($registry.firm), not $Firm" }
    if ($FundedAlias -cnotmatch "\A${Firm}_f[1-9][0-9]?\z") { throw "-FundedAlias must look like ${Firm}_f1" }
    $nt = $cfg.Pins.ntRoot
    if ($NtDir -and [IO.Path]::GetFullPath($NtDir).TrimEnd('\', '/') -ine [IO.Path]::GetFullPath($nt).TrimEnd('\', '/')) {
        throw '-NtDir differs from ntRoot in profiles.json'
    }
    $strategies = [IO.Path]::Combine($nt, 'bin', 'Custom', 'Strategies')
    $dll = [IO.Path]::Combine($nt, 'bin', 'Custom', 'NinjaTrader.Custom.dll')
    $evalDir = Join-Path $nt 'FastEval50K'
    $fundedDir = Join-Path $nt 'FastFunded50K'
    $evalSource = Join-Path $strategies 'FastEval50K.cs'
    $fundedSource = Join-Path $strategies 'FastFunded50K.cs'
    $registryText = Read-FleetText $registryPath
    $profilesText = Read-FleetText $profilesPath

    if ($PinLoadedMvid) {
        # NinjaTrader's loaded assembly can have a different MVID from the DLL on disk. Only the
        # running strategy's log knows it, and Fleet rejects every read until it is pinned.
        if (!$registry.accounts.ContainsKey($FundedAlias)) { throw "$FundedAlias is not enrolled on this host" }
        $base = Join-Path $fundedDir $registry.accounts[$FundedAlias].stem
        if (!(Test-Path -LiteralPath "$base.lock")) { throw "$FundedAlias has never been enabled" }
        $locks[$FundedAlias] = Open-Lock "$base.lock"
        if ($locks[$FundedAlias]) { throw "$FundedAlias is not running, enable its row first" }
        $log = Read-FleetText "$base.log" 33554432
        $run = $log.Substring($log.LastIndexOf(' watchdog stopped, ', [StringComparison]::Ordinal) + 1)
        $banner = [regex]::Matches($run, "(?m)^\S+ \S+ FastFunded50K v10, module ($guid), Calculate=OnBarClose\r?`$")
        if ($banner.Count -ne 1 -or !$run.Contains(' watchdog started, ')) { throw "the $FundedAlias log shows no completed v10 startup" }
        $loaded = $banner[0].Groups[1].Value
        Say "LOADED_MVID=$loaded"
        $p = [Text.Json.Nodes.JsonNode]::Parse($profilesText)
        $p['loadedMvid'] = [Text.Json.Nodes.JsonNode]::Parse("`"$loaded`"")
        $options = [Text.Json.JsonSerializerOptions]::new()
        $options.WriteIndented = $true
        $text = $p.ToJsonString($options) + "`n"
        [void](Read-FleetProposed $registryText $text)
        if (!$DryRun) {
            $changing = $true
            $configTouched = $true
            Write-Config $profilesPath $text
            if (!(Invoke-Fleet verify_live_install_fleet @())) { throw 'the MVID is pinned, but Fleet verification still fails' }
            Say 'FLEET_VERIFY=OK'
            $wire = Invoke-Fleet live_state_read_fleet @('-Alias', $FundedAlias)
            if (!$wire) { throw 'the MVID is pinned, but Fleet cannot read the state. Compare the row with the live settings' }
            Say "FLEET_STATE issues=[$($wire.issues -join ',')] signedQty=$($wire.signedQty) workingOrders=$($wire.workingOrders)"
            if ($wire.issues.Count) { throw 'Fleet reads the state but reports issues' }
        }
        $result = [ordered]@{ fundedAlias = $FundedAlias; loadedMvid = $loaded; dllSha256 = $cfg.Pins.dllSha256; diskMvid = $cfg.Pins.diskMvid }
    } else {
        if ($EvalAlias -cnotmatch "\A${Firm}_e[1-9][0-9]?\z") { throw "-EvalAlias must look like ${Firm}_e1" }
        if (!$registry.accounts.ContainsKey($EvalAlias)) { throw "$EvalAlias is not enrolled on this host" }
        if ($registry.accounts.ContainsKey($FundedAlias)) { throw "$FundedAlias is already enrolled on this host" }
        $eval = $registry.accounts[$EvalAlias]
        $account = Read-FundedAccount $FundedAccount
        try { $stem = Get-FleetStem $account } catch { throw 'the funded account ID is blank, numeric, DEMO, Sim or malformed' }
        [void]$secrets.Add($stem)

        # From here, collect every problem so one run shows them all.
        if (!$SkipWindowCheck) { Check (Test-BreakWindow $now) 'outside the 16:00-16:48 CT break' }
        elseif ($IsWindows -and !$DryRun) { throw '-SkipWindowCheck needs -DryRun on Windows' }
        else { Say 'WINDOW not enforced' }
        Check ($stem -ine $eval.stem) 'the funded account is the evaluation account'

        $staged = [byte[]]::new(0)
        if ($StagedV8Path -and (Test-Path -LiteralPath $StagedV8Path -PathType Leaf)) { $staged = [IO.File]::ReadAllBytes($StagedV8Path) }
        Check ((Get-FleetDigest $staged) -ceq $fundedSha) 'the staged source is missing or is not FastFunded50K v10'
        $others = @($registry.accounts.Keys | Where-Object { $_ -cne $EvalAlias })
        if (Test-Path -LiteralPath $evalSource) {
            Check ((Get-FleetDigest ([IO.File]::ReadAllBytes($evalSource))) -ceq $cfg.Pins.sources.FastEval50K.sha256) `
                'the installed FastEval50K.cs does not match its Fleet pin'
        } else { Check (!($others -cmatch '_e')) 'FastEval50K.cs is missing but another evaluation still needs it' }
        $extra = @(Get-ChildItem -LiteralPath $strategies -Recurse -File -Force -Filter *.cs | Where-Object {
            $_.FullName -cne $evalSource -and $_.FullName -cne $fundedSource -and
            ($_.Name -match 'FastPass|FastEval|FastFunded' -or
             [IO.File]::ReadAllText($_.FullName) -match '\bclass\s+Fast(?:Pass|Eval|Funded)50K')
        })
        Check (!$extra.Count) ("$($extra.Count) extra FastPass, FastEval or FastFunded source file(s) under Strategies: " +
            (@($extra | ForEach-Object Name) -join ', '))

        $known = @($registry.accounts.Values | ForEach-Object { "$($_.bot)/$($_.stem)" })
        $strays = @(foreach ($dir in $evalDir, $fundedDir) {
            if (Test-Path -LiteralPath $dir) {
                Get-ChildItem -LiteralPath $dir -Force | Where-Object { "$(Split-Path $dir -Leaf)/$($_.Name.Split('.')[0])" -cnotin $known }
            }
        })
        Check (!$strays.Count) "$($strays.Count) unregistered file(s) in the FastEval50K and FastFunded50K state folders"
        try { [void](Read-FleetInventory $cfg) }
        catch { if (!$strays.Count) { Check $false 'a registered account has missing, extra or invalid state files' } }

        # The compile replaces the DLL for the whole host, so every row must be off, not only this one.
        foreach ($alias in $registry.accounts.Keys) {
            $a = $registry.accounts[$alias]
            $locks[$alias] = Open-Lock ([IO.Path]::Combine($nt, $a.bot, "$($a.stem).lock"))
            Check ($null -ne $locks[$alias]) "$alias still holds its lock, disable its strategy row"
        }
        $base = Join-Path $evalDir $eval.stem
        try {
            $record = Read-FleetRecord (Read-FleetText "$base.txt") $eval
            Check ($record.recoveryRequired -ceq '0') "$EvalAlias has an unreconciled trade, recoveryRequired=1"
            Check ($record.status -ceq 'PASSED') "$EvalAlias status is '$($record.status)', not PASSED"
            Check (!(Test-Path -LiteralPath "$base.manual")) "$EvalAlias has an unreleased manual HOLD"
            $log = (Read-FleetText "$base.log" 33554432).TrimEnd() -split '\r?\n'
            Check ($log[-1] -cmatch ' watchdog stopped, recovery required=False , stateOk=True, validated=(?:True|False), run=[0-9a-f]{32}\z') `
                "the $EvalAlias log does not end with a clean stop"
            $exposure = @($log -cmatch ' signed strategy ')
            $flat = ' signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree'
            Check ($exposure.Count -and $exposure[-1].EndsWith($flat)) "the $EvalAlias log does not end flat"
        } catch { Check $false "the $EvalAlias record or log cannot be read" }

        # Observe is Fleet's one-micro stage with unknown fees. Never carry live sizing into it silently.
        $sizing = 'MaxMicros', 'VerifiedRoundTurn', 'CashOnlyEntryPerMicro'
        if ($Stage -ceq 'observe' -and !($sizing | Where-Object { $given.ContainsKey($_) })) {
            $MaxMicros = 1; $VerifiedRoundTurn = -1; $CashOnlyEntryPerMicro = -1
        }
        # Newer .NET turns a typed 1.88 into 1.8799999999999998934. Undo that before checking decimals.
        $VerifiedRoundTurn = [decimal]::Round($VerifiedRoundTurn, 6)
        $CashOnlyEntryPerMicro = [decimal]::Round($CashOnlyEntryPerMicro, 6)
        $size = $MaxMicros
        $turn = Get-FeeNumber $VerifiedRoundTurn
        $cash = Get-FeeNumber $CashOnlyEntryPerMicro
        $newRevision = $registry.revision + 1
        do { $binding = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(16)).ToLowerInvariant() }
        while ($binding -cin $registry.accounts.Values.binding)
        $proposed = $null
        try {
            if ($turn -ne $VerifiedRoundTurn -or $cash -ne $CashOnlyEntryPerMicro) { throw 'more than two decimals' }
            $text = New-ConfigText $binding $cfg.Pins.dllSha256 $cfg.Pins.diskMvid
            $proposed = Read-FleetProposed $text.registry $text.profiles
        } catch {
            Check $false ("Fleet rejects the new enrollment. Check for a duplicate account, then stage $Stage with max micros " +
                "$MaxMicros, round turn $VerifiedRoundTurn, entry debit $CashOnlyEntryPerMicro")
        }
        if ($proposed) { try { $pins = Get-BuildPins $proposed; $compiled = $true } catch { Write-Debug 'v10 is not built yet' } }
        $running = @(Get-Process -Name NinjaTrader -ErrorAction Ignore).Count
        Check ($running -le 1) "$running NinjaTrader processes are running"
        Check ($compiled -or $running -or $CompileScript) 'NinjaTrader must be running to compile v10'
        if ($IsWindows) {
            $user = [Security.Principal.NTAccount]::new([Environment]::MachineName, 'fleetwatch_ro')
            try { [void]$user.Translate([Security.Principal.SecurityIdentifier]) }
            catch { Check $false 'the fleetwatch_ro user does not exist on this host' }
        }
        $stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ', $inv)
        $archive = Join-Path ([IO.Path]::GetFullPath($BackupRoot)) "eval_retired_${EvalAlias}_$stamp"
        Check (!$archive.StartsWith([IO.Path]::GetFullPath($nt), [StringComparison]::OrdinalIgnoreCase)) `
            '-BackupRoot is inside the NinjaTrader folder'
        $evalFiles = @(if (Test-Path -LiteralPath $evalDir) {
            Get-ChildItem -LiteralPath $evalDir -Force | Where-Object { $_.Name.Split('.')[0].Equals($eval.stem) }
        })
        if ($problems.Count) { throw "$($problems.Count) check(s) refused, nothing changed" }

        Say "CHECKS=OK revision $($registry.revision) -> $newRevision, stage $Stage, max micros $size, round turn $turn, entry debit $cash"
        Say ("PLAN v10 build {0}, {1} {2} files to archive, also on this host: {3}" -f
            $(if ($compiled) { 'already installed' } else { 'to install and compile' }), $evalFiles.Count, $EvalAlias,
            $(if ($others) { $others -join ', ' } else { 'none' }))
        $result = [ordered]@{ evalAlias = $EvalAlias; retiredBinding = $eval.binding; fundedAlias = $FundedAlias
            fundedBinding = $null; newHostRevision = $newRevision; dllSha256 = $null; diskMvid = $null }

        if ($DryRun) { $result.dryRun = $true }
        else {
            $changing = $true
            [void](New-Item -ItemType Directory -Path (Join-Path $archive 'config_before'))
            [IO.File]::WriteAllText((Join-Path $archive 'config_before/fleet_accounts.json'), $registryText, $FleetEncoding)
            [IO.File]::WriteAllText((Join-Path $archive 'config_before/profiles.json'), $profilesText, $FleetEncoding)

            if (!$compiled) {
                $oldSource = Test-Path -LiteralPath $fundedSource
                if ($oldSource) { [IO.File]::Copy($fundedSource, (Join-Path $archive 'replaced_FastFunded50K.cs')) }
                # The compiler reads only .cs files, so it can never see a partial copy.
                $placed = $true
                [IO.File]::WriteAllBytes("$fundedSource.tmp", $staged)
                [IO.File]::Move("$fundedSource.tmp", $fundedSource, $true)
                Say 'SOURCE=FastFunded50K v10 in place'
                $pins = Wait-Build $proposed
                $compiled = $true
            }
            Say "BUILD=OK dllSha256=$($pins.dllSha256) diskMvid=$($pins.diskMvid)"

            # Files the strategy creates later inherit read access from the new folder.
            [void][IO.Directory]::CreateDirectory($fundedDir)
            Grant-ReadOnly
            Say 'ACLS=OK fleetwatch_ro read-only'

            # The held lock stops anyone re-enabling the evaluation. Release and move it last.
            foreach ($file in $evalFiles | Sort-Object { $_.Name.EndsWith('.lock') }) {
                if ($file.Name.EndsWith('.lock')) { $locks[$EvalAlias].Dispose() }
                $before = (Get-FileHash -LiteralPath $file.FullName).Hash
                $target = Join-Path $archive $file.Name
                [IO.File]::Move($file.FullName, $target)
                if ((Get-FileHash -LiteralPath $target).Hash -cne $before) { throw 'an archived file does not match its original' }
            }
            $rest = ConvertFrom-FleetJson $text.registry
            $rest.accounts.Remove($FundedAlias)
            try { [void](Read-FleetInventory @{ Registry = $rest; Pins = @{ ntRoot = $nt } }) }
            catch { throw 'the state folders are not clean after the archive' }
            Say "ARCHIVED=$($evalFiles.Count) files to $archive"

            $text = New-ConfigText $binding $pins.dllSha256 $pins.diskMvid
            [void](Read-FleetProposed $text.registry $text.profiles)
            if (!$SkipWindowCheck -and !(Test-BreakWindow (Get-CtNow))) { throw 'outside the 16:00-16:48 CT break before config cutover' }
            $configTouched = $true
            Write-Config $profilesPath $text.profiles
            Write-Config $registryPath $text.registry
            $live = Get-FleetConfig
            [void]@(Test-FleetBinaries $live)
            if ($live.Registry.accounts.ContainsKey($EvalAlias) -or $live.Registry.revision -ne $newRevision -or
                $live.Registry.accounts[$FundedAlias].binding -cne $binding) { throw 'the saved config is not the one that was checked' }
            Say 'CONFIG=OK registry and profiles pass the installed Fleet checks'
            $result.fundedBinding = $binding
            $result.dllSha256 = $pins.dllSha256
            $result.diskMvid = $pins.diskMvid
        }
    }
    $done = $true
} catch {
    # PowerShell wraps .NET errors. Report the original message.
    $cause = $_.Exception
    if ($cause -is [Management.Automation.MethodInvocationException]) { $cause = $cause.InnerException }
    $failure = $cause.Message
} finally {
    # Also runs on Ctrl+C, so an interrupted run is undone too.
    foreach ($lock in $locks.Values) { if ($lock) { $lock.Dispose() } }
    if ($changing -and !$done) {
        $failed = Restore-Original
        if ($failed) { Say "ROLLBACK_INCOMPLETE $failed step(s) failed, restore by hand from $archive" }
        else { Say 'ROLLED_BACK original config and state files are back' }
        if ($placed -and $compiled) { Say 'NOTE v10 stays installed and compiled. Fleet verification fails until a rerun succeeds' }
    }
    if ($failure) { Say "RESULT=FAILED $failure" }
    elseif (!$done) { Say 'RESULT=FAILED interrupted' }
    elseif ($DryRun) { Say 'RESULT=DRY_RUN_OK nothing changed' }
    else { Say 'RESULT=OK' }
    if ($archive -and (Test-Path -LiteralPath $archive)) {
        [IO.File]::WriteAllLines((Join-Path $archive 'receipt.txt'), $lines)
        if ($done) { [IO.File]::WriteAllText((Join-Path $archive 'handoff.json'), (ConvertTo-Json $result) + "`n") }
    }
}
if ($failure) { exit 1 }
ConvertTo-Json $result -Compress
exit 0
