#requires -Version 7.2
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$FleetBots = @{
    FastEval50K = 'FastEval'
    FastFunded50K = 'FastFunded'
    FastEval50K_MFFU = 'FastEvalMffu'
    FastFunded50K_MFFU = 'FastFundedMffu'
}
$FleetPrivate = Join-Path (Split-Path $PSScriptRoot) private
$FleetEncoding = [Text.UTF8Encoding]::new($false, $true)
$FleetHashPattern = '\A[0-9a-f]{64}\z'
$FleetGuidPattern = '\A[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\z'

function Assert-Fleet($Condition) {
    if (!$Condition) { throw 'INCOMPLETE' }
}

function Assert-Keys($Map, [string]$Fields) {
    $names = $Fields.Split(' ')
    Assert-Fleet ($Map -is [hashtable] -and $Map.Count -eq $names.Count)
    foreach ($name in $names) { Assert-Fleet ($Map.ContainsKey($name)) }
}

function Convert-FleetNode($Node) {
    # JsonDocument retains repeated properties including escaped spellings.
    switch ($Node.ValueKind.ToString()) {
        Object {
            $obj = [hashtable]::new([StringComparer]::Ordinal)
            foreach ($prop in $Node.EnumerateObject()) {
                Assert-Fleet (!$obj.ContainsKey($prop.Name))
                $obj.Add($prop.Name, (Convert-FleetNode $prop.Value))
            }
            return $obj
        }
        String { return $Node.GetString() }
        Number {
            if ($Node.GetRawText() -cmatch '\A-?[0-9]+\z') { return $Node.GetInt32() }
            Assert-Fleet ($Node.GetRawText() -cmatch '\A-?[0-9]+\.[0-9]{1,2}\z')
            return $Node.GetDecimal()
        }
        default { throw 'INVALID_CONFIG' }
    }
}

function ConvertFrom-FleetJson([string]$Text) {
    $doc = [Text.Json.JsonDocument]::Parse($Text, [Text.Json.JsonDocumentOptions]::new())
    try { return Convert-FleetNode $doc.RootElement }
    finally { $doc.Dispose() }
}

function Get-FleetDigest([byte[]]$Bytes) {
    return [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($Bytes)).ToLowerInvariant()
}

function Get-FleetHmac([byte[]]$Key, [byte[]]$Bytes) {
    return [Convert]::ToHexString([Security.Cryptography.HMACSHA256]::HashData($Key, $Bytes)).ToLowerInvariant()
}

function Get-FleetStem([string]$Account) {
    Assert-Fleet ($Account -and $Account.Trim().Equals($Account) -and
        $Account -notmatch '\A(?:DEMO|Sim|\d+\z)|[=\x00-\x1f]')
    $sb = [Text.StringBuilder]::new()
    foreach ($c in $Account.ToCharArray()) {
        if ([char]::IsLetterOrDigit($c)) { [void]$sb.Append($c) }
        else { [void]$sb.Append('_') }
    }
    return $sb.ToString()
}

function Assert-FleetMatrix($Alias, $Firm, $Feed, $Bot, $MaxMicros) {
    Assert-Fleet ($Alias -cmatch '\A(lucid|boxcar|mffu|fundednext)_([ef])[1-9][0-9]?\z')
    Assert-Fleet ($Firm -ceq $Matches[1])
    $expected = if ($Matches[2] -ceq 'e') { 'FastEval50K' } else { 'FastFunded50K' }
    $limit = 40
    switch -CaseSensitive ($Firm) {
        mffu {
            $expected += '_MFFU'
            $limit = 30
            Assert-Fleet ($Feed -ceq 'tradovate')
        }
        boxcar { Assert-Fleet ($Feed -ceq 'rithmic') }
        default { Assert-Fleet ($Feed -cin 'tradovate','cqg') }
    }
    Assert-Fleet ($Bot -ceq $expected -and $MaxMicros -is [int] -and $MaxMicros -in (1..$limit))
}

function Assert-FleetRegistry($Registry) {
    Assert-Keys $Registry 'schema host firm feed revision contract accounts'
    foreach ($k in 'host','firm','feed','contract') { Assert-Fleet ($Registry[$k] -is [string]) }
    Assert-Fleet ($Registry.schema -is [int] -and $Registry.schema -eq 2 -and
        $Registry.host -cmatch '\A[a-z][a-z0-9-]{0,31}\z' -and
        $Registry.revision -is [int] -and $Registry.revision -gt 0 -and
        $Registry.contract -cmatch '\AMNQ (?:(?:03|06|09|12)-|MAR|JUN|SEP|DEC)[0-9]{2}\z' -and
        $Registry.accounts -is [hashtable] -and $Registry.accounts.Count -gt 0)
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($alias in $Registry.accounts.Keys) {
        $a = $Registry.accounts[$alias]
        Assert-Keys $a 'bot account stem binding stage'
        foreach ($v in $a.Values) { Assert-Fleet ($v -is [string]) }
        Assert-Fleet ($a.stage -cin 'observe','calibrate','verified' -and
            $a.binding -cmatch '\A[0-9a-f]{32}\z' -and $a.stem.Equals((Get-FleetStem $a.account)))
        Assert-Fleet ($seen.Add("a/$($a.account)") -and $seen.Add("s/$($a.stem)") -and $seen.Add("b/$($a.binding)"))
        foreach ($id in $a.account,$a.stem) {
            Assert-Fleet ($id -notmatch '\A(?:lucid|boxcar|mffu|fundednext)_[ef][1-9][0-9]?\z')
        }
        Assert-FleetMatrix $alias $Registry.firm $Registry.feed $a.bot 1
    }
}

function Get-FleetProfileHash($Registry, $Alias, $Profile) {
    $a = $Registry.accounts[$Alias]
    $parts = @($Registry.host, $Registry.firm, $Registry.feed, $Registry.revision, $Registry.contract,
        $Alias, $a.binding, $a.bot, $a.stage, 50000, $Profile.maxMicros,
        [int]($Profile.verifiedRoundTurn * 100), [int]($Profile.cashOnlyEntryPerMicro * 100),
        200, $Profile.abandonRoom, $Profile.stage2ReopenCT)
    return Get-FleetDigest ($FleetEncoding.GetBytes($parts -join '|'))
}

function Assert-FleetProfile($Registry, $Alias, $Profile) {
    $a = $Registry.accounts[$Alias]
    Assert-Keys $Profile 'maxMicros verifiedRoundTurn cashOnlyEntryPerMicro abandonRoom stage2ReopenCT'
    Assert-FleetMatrix $Alias $Registry.firm $Registry.feed $a.bot $Profile.maxMicros
    Assert-Fleet ($Profile.abandonRoom -is [int] -and $Profile.abandonRoom -ge 60 -and
        $Profile.stage2ReopenCT -is [string])
    $turn = $Profile.verifiedRoundTurn
    $cash = $Profile.cashOnlyEntryPerMicro
    foreach ($v in $turn,$cash) { Assert-Fleet ($v -is [int] -or $v -is [decimal]) }
    if ($turn -eq -1) {
        Assert-Fleet ($a.stage -cne 'verified' -and $cash -eq -1 -and $Profile.maxMicros -eq 1)
    } else {
        Assert-Fleet ($a.stage -ceq 'verified' -and $turn -gt 0 -and $turn -le 2.90d)
        Assert-Fleet ($cash -eq -1 -or ($cash -ge 0 -and $cash -le $turn -and
            [Math]::Abs(2d * $cash - $turn) -le 0.02d))
    }
    if ($a.stage -ceq 'calibrate') {
        [void][datetime]::ParseExact($Profile.stage2ReopenCT, 'yyyy-MM-ddTHH:mm', [cultureinfo]::InvariantCulture)
    } else { Assert-Fleet ($Profile.stage2ReopenCT -ceq '') }
}

function Assert-LocalPath([string]$Path) {
    Assert-Fleet ([IO.Path]::IsPathFullyQualified($Path) -and !$Path.StartsWith('\\'))
    for ($item = Get-Item -LiteralPath $Path -Force; $null -ne $item; $item = $item.Parent) {
        Assert-Fleet (!(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.LinkType))
        if ($item -is [IO.FileInfo]) { $item = $item.Directory; Assert-Fleet (!$item.LinkType) }
    }
}

function Read-FleetBytes([string]$Path, [long]$Limit = 1048576) {
    $share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    $file = [IO.File]::Open($Path, 'Open', 'Read', $share)
    try {
        $size = $file.Length
        Assert-Fleet ($size -gt 0 -and $size -le $Limit)
        $bytes = [byte[]]::new($size)
        $n = 0
        while ($n -lt $size) {
            $got = $file.Read($bytes, $n, $size - $n)
            Assert-Fleet ($got -gt 0)
            $n += $got
        }
        Assert-Fleet ($file.Length -eq $size)
        return ,$bytes
    } finally { $file.Dispose() }
}

function Read-FleetText($Path, $Limit = 1048576) {
    return $FleetEncoding.GetString((Read-FleetBytes $Path $Limit))
}

function Get-FleetConfig {
    $r = ConvertFrom-FleetJson (Read-FleetText (Join-Path $FleetPrivate fleet_accounts.json))
    Assert-FleetRegistry $r
    $p = ConvertFrom-FleetJson (Read-FleetText (Join-Path $FleetPrivate profiles.json))
    Assert-Keys $p 'ntRoot python pythonSha256 dllSha256 diskMvid loadedMvid sources profiles'
    foreach ($k in 'ntRoot','python','pythonSha256','dllSha256','diskMvid','loadedMvid') {
        Assert-Fleet ($p[$k] -is [string])
    }
    Assert-Fleet ($p.pythonSha256 -cmatch $FleetHashPattern -and $p.dllSha256 -cmatch $FleetHashPattern -and
        $p.diskMvid -cmatch $FleetGuidPattern -and $p.loadedMvid -cmatch $FleetGuidPattern -and
        $p.profiles -is [hashtable] -and $p.sources -is [hashtable] -and
        $p.profiles.Count -eq $r.accounts.Count)
    Assert-LocalPath $p.ntRoot
    Assert-LocalPath $p.python
    foreach ($bot in $p.sources.Keys) {
        Assert-Fleet ($bot -cin $FleetBots.Keys -and $bot.EndsWith('_MFFU') -eq ($r.firm -ceq 'mffu'))
        $s = $p.sources[$bot]
        Assert-Keys $s 'build sha256'
        Assert-Fleet ($s.build -cmatch '\Av[1-9][0-9]*\z' -and $s.sha256 -cmatch $FleetHashPattern)
        if ($bot -ceq 'FastEval50K') { Assert-Fleet ($s.build -ceq 'v49') }
        if ($bot -ceq 'FastFunded50K') { Assert-Fleet ($s.build -ceq 'v10') }
        if ($bot -ceq 'FastEval50K_MFFU') { Assert-Fleet ($s.build -ceq 'v3') }
        if ($bot -ceq 'FastFunded50K_MFFU') { Assert-Fleet ($s.build -ceq 'v3') }
    }
    foreach ($alias in $r.accounts.Keys) {
        Assert-Fleet ($p.sources.ContainsKey($r.accounts[$alias].bot))
        Assert-FleetProfile $r $alias $p.profiles[$alias]
    }
    return @{ Registry = $r; Pins = $p }
}

function Read-FleetFields($Text, $Names) {
    Assert-Fleet ($Text.EndsWith("`n"))
    $map = [hashtable]::new([StringComparer]::Ordinal)
    $lines = $Text -split '\r?\n'
    Assert-Fleet ($lines.Count -eq $Names.Split(' ').Count + 1)
    foreach ($line in $lines[0..($lines.Count - 2)]) {
        Assert-Fleet ($line -cmatch '\A([^=]+)=([^=]*)\z')
        $map.Add($Matches[1], $Matches[2])
    }
    Assert-Keys $map $Names
    return $map
}

function Read-FleetRecord($Text, $Account) {
    $r = Read-FleetFields $Text 'format account mode FundedVersion start floor status lastEod confirmedProfit confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate'
    Assert-Fleet ($r.format -ceq '9' -and $r.account.Equals($Account.account))
    if ($Account.bot.StartsWith('FastEval')) {
        Assert-Fleet ($r.mode -ceq 'evaluation' -and $r.FundedVersion -ceq '10' -and
            $r.status -cin '','RECOVERY','FAILED','REPLACE','PASSED')
    } else {
        $expectedVersion = if ($Account.bot -ceq 'FastFunded50K_MFFU') { '21' } else { '11' }
        Assert-Fleet ($r.mode -ceq 'funded' -and $r.FundedVersion -ceq $expectedVersion -and
            $r.status -cin '','RECOVERY','FAILED','STUCK')
    }
    $numbers = @{}
    foreach ($k in 'start','floor','confirmedProfit','modelProfit','dayPnl') {
        Assert-Fleet ($r[$k] -cmatch '\A-?[0-9]+(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?\z')
        $numbers[$k] = [double]::Parse($r[$k], [cultureinfo]::InvariantCulture)
        Assert-Fleet ([double]::IsFinite($numbers[$k]))
    }
    Assert-Fleet ($numbers.start -eq 50000 -and $numbers.floor -ge -2000 -and $numbers.floor -le 100 -and
        $numbers.confirmedProfit -gt -50000)
    [void][datetime]::ParseExact($r.lastEod, 'yyyy-MM-dd', [cultureinfo]::InvariantCulture)
    foreach ($k in 'confirmedDate','modelDate','dayPnlDate') { Assert-Fleet ($r[$k] -ceq $r.lastEod) }
    if ($r.recoveryRequired -ceq '1') {
        Assert-Fleet ($r.status -ceq 'RECOVERY' -and $r.pendingDate -ceq $r.lastEod -and
            $r.pendingSignal -cmatch '\AFP[LS][0-9]+_[0-9a-f]{32}\z')
    } else {
        Assert-Fleet ($r.recoveryRequired -ceq '0' -and !$r.pendingDate -and !$r.pendingSignal -and $r.status -cne 'RECOVERY')
    }
    return $r
}

function Add-FleetFile($Item, $File) {
    Assert-Fleet ($File -is [IO.FileInfo] -and !($File.Attributes -band [IO.FileAttributes]::ReparsePoint) -and !$File.LinkType)
    Assert-Fleet ($File.Name -cmatch '\A([\p{L}\p{Nd}_]+)\.(txt\.heartbeat|manual\.gate|txt|log|lock|manual)\z')
    Assert-Fleet ($Item.Base.Equals([IO.Path]::Combine($File.DirectoryName, $Matches[1])))
    $Item.Files.Add($Matches[2], $true)
}

function Read-FleetItem($Item, $Account) {
    foreach ($ext in 'txt','txt.heartbeat','log','lock') { Assert-Fleet ($Item.Files[$ext]) }
    $Item.Text = Read-FleetText "$($Item.Base).txt"
    $Item.Record = Read-FleetRecord $Item.Text $Account
    return $Item
}

function Get-FleetInventory($Config) {
    $r = $Config.Registry
    $root = $Config.Pins.ntRoot
    Assert-LocalPath $root
    $expected = [hashtable]::new([StringComparer]::Ordinal)
    foreach ($alias in $r.accounts.Keys) {
        $a = $r.accounts[$alias]
        $base = [IO.Path]::Combine($root, $a.bot, $a.stem)
        $expected.Add($base, @{Base=$base; Alias=$alias; Files=@{}})
    }
    foreach ($dir in [IO.DirectoryInfo]::new($root).GetFileSystemInfos()) {
        if ($dir.Name -inotin $FleetBots.Keys) { continue }
        Assert-Fleet ($dir.Name -cin $FleetBots.Keys -and $dir -is [IO.DirectoryInfo] -and
            !($dir.Attributes -band [IO.FileAttributes]::ReparsePoint))
        Assert-LocalPath $dir.FullName
        foreach ($f in $dir.GetFileSystemInfos()) {
            $base = [IO.Path]::Combine($dir.FullName, $f.Name.Split('.')[0])
            Assert-Fleet ($expected.ContainsKey($base))
            Add-FleetFile $expected[$base] $f
        }
    }
    $rows = @{}
    foreach ($item in $expected.Values) {
        $rows[$item.Alias] = Read-FleetItem $item $r.accounts[$item.Alias]
    }
    return $rows
}

function Read-FleetInventory($Config) {
    # Retry complete snapshots, never merge a partial pass with a later one.
    for ($attempt = 0; $attempt -lt 3; $attempt++) {
        try { return Get-FleetInventory $Config }
        catch {
            if ($attempt -eq 2) { throw }
            Start-Sleep -Milliseconds 100
        }
    }
}

function Write-FleetWire([string]$Json) {
    Assert-Fleet ($FleetEncoding.GetByteCount($Json) + 2 -le 262144 -and $Json -cmatch '\A\{[^\r\n]+\}\z')
    [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
    Write-Output $Json
}

function Resolve-FleetOwnerTarget($Firm, $Alias, $Bot, $Stem) {
    Assert-Fleet (!$env:SSH_CONNECTION -and !$env:SSH_CLIENT -and !$env:SSH_ORIGINAL_COMMAND -and
        [Environment]::UserInteractive -and !(Get-Variable PSSenderInfo -ValueOnly -ErrorAction Ignore))
    $cfg = Get-FleetConfig
    $r = $cfg.Registry
    Assert-Fleet ($r.firm -ceq $Firm -and $r.accounts.ContainsKey($Alias))
    $a = $r.accounts[$Alias]
    Assert-Fleet ($a.bot.Equals($Bot) -and $a.stem.Equals($Stem))
    # Registry identities are host-wide. Only this stem's files gate an emergency handoff.
    $folder = [IO.Path]::Combine($cfg.Pins.ntRoot, $a.bot)
    Assert-LocalPath $folder
    $dir = Get-Item -LiteralPath $folder -Force
    Assert-Fleet ($dir -is [IO.DirectoryInfo] -and $dir.Name.Equals($a.bot))
    for ($attempt = 0; $attempt -lt 3; $attempt++) {
        try {
            $target = @{Base=[IO.Path]::Combine($dir.FullName, $a.stem); Alias=$Alias; Files=@{}}
            foreach ($f in $dir.GetFileSystemInfos("$($a.stem).*")) {
                Add-FleetFile $target $f
            }
            $target = Read-FleetItem $target $a
            break
        } catch {
            if ($attempt -eq 2) { throw }
            Start-Sleep -Milliseconds 100
        }
    }
    $target.Binding = $a.binding
    $target.Identity = Get-FleetDigest ($FleetEncoding.GetBytes("$Firm|$Alias|$Bot|$Stem|$($a.binding)|$($a.account)|$($target.Base)"))
    return $target
}
