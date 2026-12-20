$ErrorActionPreference = 'Stop'
function Get-DiskMvid([byte[]]$Bytes) {
    # Read PE metadata without loading or executing the assembly.
    $stream = [IO.MemoryStream]::new($Bytes, $false)
    $pe = [System.Reflection.PortableExecutable.PEReader]::new($stream)
    try {
        $md = [System.Reflection.Metadata.PEReaderExtensions]::GetMetadataReader($pe)
        foreach ($handle in $md.TypeDefinitions) {
            $type = $md.GetTypeDefinition($handle)
            if ($md.GetString($type.Name) -ieq 'FastPass50K') {
                Assert-Fleet ($md.GetString($type.Namespace) -notmatch '(?:^|\.)FastPass(?:\.|$)')
            }
        }
        return $md.GetGuid($md.GetModuleDefinition().Mvid).ToString()
    } finally { $pe.Dispose(); $stream.Dispose() }
}

function Test-FleetBinaries($Config) {
    $p = $Config.Pins
    $custom = [IO.Path]::Combine($p.ntRoot, 'bin', 'Custom')
    $dir = Join-Path $custom Strategies
    $dll = Join-Path $custom NinjaTrader.Custom.dll
    Assert-LocalPath $dir
    Assert-LocalPath $dll
    $bytes = Read-FleetBytes $dll 268435456
    Assert-Fleet ((Get-FleetDigest $bytes) -ceq $p.dllSha256 -and (Get-DiskMvid $bytes) -ceq $p.diskMvid)
    $dllTime = [IO.File]::GetLastWriteTimeUtc($dll)
    $symbols = [Text.Encoding]::UTF8.GetString($bytes)
    # Funded bots include the bare FastPass50K directory name in their exclusion lists.
    $legacy = 'NinjaTrader\.NinjaScript\.Strategies\.FastPass|FastPass50K v'
    Assert-Fleet ($symbols -notmatch $legacy)
    $builds = @{}
    foreach ($offset in 0,1) {
        $u = [Text.Encoding]::Unicode.GetString($bytes, $offset, $bytes.Length - $offset)
        Assert-Fleet ($u -notmatch $legacy)
        foreach ($m in [regex]::Matches($u, '(Fast(?:Eval|Funded)50K(?:_MFFU)?) (v[0-9]+), module ')) {
            $name = $m.Groups[1].Value
            Assert-Fleet ($p.sources.ContainsKey($name) -and $p.sources[$name].build -ceq $m.Groups[2].Value)
            $builds[$name] = $true
        }
    }
    $found = @{}
    foreach ($f in Get-ChildItem -LiteralPath $dir -Recurse -Force) {
        Assert-Fleet (!$f.LinkType -and !($f.Attributes -band [IO.FileAttributes]::ReparsePoint))
        if ($f.PSIsContainer -or $f.Extension -ine '.cs') { continue }
        $text = Read-FleetText $f.FullName 16777216
        Assert-Fleet ($f.Name -notmatch 'FastPass' -and $text -notmatch '\b(?:class\s+|Strategies\.)FastPass')
        if ($f.Name -notmatch 'FastEval|FastFunded' -and $text -notmatch '\bclass\s+Fast(?:Eval|Funded)50K') { continue }
        $bot = $f.BaseName
        Assert-Fleet ($p.sources.ContainsKey($bot) -and $f.Name -ceq "$bot.cs" -and $f.DirectoryName.Equals($dir))
        $pin = $p.sources[$bot]
        $ns = 'NinjaTrader.NinjaScript.Strategies.' + $FleetBots[$bot]
        $pattern = [regex]::Escape($ns) + '\b'
        Assert-Fleet ($text -cmatch ("\bnamespace\s+" + $pattern) -and
            $text -cmatch ("\bclass\s+" + $bot + '\b') -and $text.Contains("$bot $($pin.build), module ") -and
            $symbols -cmatch $pattern -and $builds[$bot] -and $dllTime -gt $f.LastWriteTimeUtc -and
            (Get-FleetDigest ($FleetEncoding.GetBytes($text))) -ceq $pin.sha256)
        $found.Add($bot, $true)
    }
    Assert-Fleet ($found.Count -eq $p.sources.Count)
    foreach ($bot in $p.sources.Keys) {
        $s = $p.sources[$bot]
        @{bot=$bot; build=$s.build; sha256=$s.sha256}
    }
}

try {
    . "$PSScriptRoot/fleet_common.ps1"
    Assert-Fleet (!$args.Count)
    $cfg = Get-FleetConfig
    $r = $cfg.Registry
    $p = $cfg.Pins
    $sources = @(Test-FleetBinaries $cfg)
    $inventory = Read-FleetInventory $cfg
    $roster = foreach ($alias in $r.accounts.Keys) {
        $a = $r.accounts[$alias]
        $profile = $p.profiles[$alias]
        Assert-FleetMatrix $alias $r.firm $r.feed $a.bot $profile.maxMicros
        Assert-Fleet (!$inventory[$alias].Files['manual'])
        @{alias=$alias; binding=$a.binding; bot=$a.bot; profileSha256=(Get-FleetProfileHash $r $alias $profile)}
    }
    $response = @{protocol='fleet.v2'; op='verify'; host=$r.host; firm=$r.firm; feed=$r.feed; revision=$r.revision
        roster=@($roster); sources=$sources; dllSha256=$p.dllSha256; diskMvid=$p.diskMvid; inventoryOk=$true}
    Write-FleetWire (ConvertTo-Json $response -Depth 6 -Compress)
    exit 0
} catch { exit 1 }
