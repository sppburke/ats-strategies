<#
.SYNOPSIS
    Strictly READ-ONLY, non-blocking live state reader for FastEval50K and FastFunded50K.

.DESCRIPTION
    Runs on the live NinjaTrader VPS (locally or via ssh_dispatch.ps1 over restricted read-only SSH).
    - Uses shared-read file opens (ReadWrite | Delete) so NinjaTrader atomic state saves, heartbeat
      updates, and log appends are never blocked. Never opens .lock or .manual.gate.
    - Finds the single live account stem under Documents\NinjaTrader 8\<Bot>\.
    - Refuses 0 stems, more than 1 stem, and any DEMO*, Sim*, or digits-only stem/account.
    - Replaces the account stem, raw account name, and user/state directory paths with LIVE / safe
      tokens before writing any output.
    - Outputs compact key=value fields (clock, NinjaTrader process status, inventory, record fields,
      two heartbeat samples 7s apart with ages, run IDs, hashes, raw box identity counts, and masked
      log lines since -SinceLine, bounded for SSH).
#>
[CmdletBinding()]
param(
    [string]$Bot = '',
    [int]$SinceLine = 0,
    [string]$NinjaTraderDir = '',
    [int]$SampleWaitSeconds = 7,
    [int]$MaxLogLines = 2000,
    [int]$MaxLogBytes = 262144
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

trap {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output 'error=unexpected_failure'
    exit 1
}

function Get-BytesSha256Hex {
    param(
        [AllowEmptyCollection()]
        [byte[]]$Bytes
    )
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hash = $sha.ComputeHash($Bytes)
        return (-join ($hash | ForEach-Object { $_.ToString('x2') }))
    }
    finally {
        $sha.Dispose()
    }
}

function Get-Utf8Sha256Hex {
    param([string]$Text)
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
    return (Get-BytesSha256Hex -Bytes $bytes)
}

function Read-AllBytesShared {
    param([string]$LiteralPath)
    $share = [System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        $fs = $null
        $ms = $null
        try {
            $fs = [System.IO.FileStream]::new(
                $LiteralPath,
                [System.IO.FileMode]::Open,
                [System.IO.FileAccess]::Read,
                $share
            )
            $ms = [System.IO.MemoryStream]::new()
            $fs.CopyTo($ms)
            return ,$ms.ToArray()
        }
        catch [System.IO.IOException] {
            if ($attempt -ge 3) { throw }
            Start-Sleep -Milliseconds 100
        }
        finally {
            if ($null -ne $ms) { $ms.Dispose() }
            if ($null -ne $fs) { $fs.Dispose() }
        }
    }
    return ,[byte[]]@()
}

function Split-PhysicalLines {
    param(
        [AllowEmptyCollection()]
        [byte[]]$Bytes
    )
    if ($Bytes.Length -eq 0) { return ,@() }
    $text = [System.Text.Encoding]::UTF8.GetString($Bytes)
    if ($text.Length -gt 0 -and [int][char]$text[0] -eq 0xFEFF) {
        $text = $text.Substring(1)
    }
    if ($text.EndsWith("`r`n", [System.StringComparison]::Ordinal)) {
        $text = $text.Substring(0, $text.Length - 2)
    }
    elseif ($text.EndsWith("`n", [System.StringComparison]::Ordinal) -or $text.EndsWith("`r", [System.StringComparison]::Ordinal)) {
        $text = $text.Substring(0, $text.Length - 1)
    }
    if ($text.Length -eq 0) { return ,@() }
    return ,@($text -split "`r`n|`r|`n")
}

function ConvertTo-SafeStem {
    param([string]$AccountName)
    $sb = [System.Text.StringBuilder]::new()
    foreach ($ch in $AccountName.ToCharArray()) {
        if ([char]::IsLetterOrDigit($ch)) {
            [void]$sb.Append($ch)
        }
        else {
            [void]$sb.Append('_')
        }
    }
    return $sb.ToString()
}

function Get-ForbiddenReason {
    param([string]$Token)
    if ([string]::IsNullOrEmpty($Token)) { return '' }
    if ($Token -imatch '^DEMO') { return 'demo' }
    if ($Token -imatch '^Sim') { return 'sim' }
    if ($Token -cmatch '^[0-9]+$') { return 'numeric' }
    return ''
}

function Parse-UtcIso {
    param([string]$Value)
    if ($Value -cnotmatch '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{7}Z$') {
        return $null
    }
    $dt = [DateTime]::MinValue
    $ok = [DateTime]::TryParseExact(
        $Value,
        'yyyy-MM-ddTHH:mm:ss.fffffffZ',
        [System.Globalization.CultureInfo]::InvariantCulture,
        [System.Globalization.DateTimeStyles]::AdjustToUniversal -bor [System.Globalization.DateTimeStyles]::AssumeUniversal,
        [ref]$dt
    )
    if ($ok) { return $dt }
    return $null
}

# --- 0. Validate arguments (fail closed; never echo client input) ---
if ($Bot -cnotin @('FastEval50K', 'FastFunded50K')) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output 'error=invalid_bot'
    exit 2
}
if ($SinceLine -lt 0 -or $SinceLine -gt 99999999) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=invalid_since_line'
    exit 2
}
if ($SampleWaitSeconds -lt 0 -or $SampleWaitSeconds -gt 30) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=invalid_sample_wait'
    exit 2
}
if ($MaxLogLines -lt 1 -or $MaxLogLines -gt 10000 -or $MaxLogBytes -lt 1024 -or $MaxLogBytes -gt 1048576) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=invalid_limits'
    exit 2
}

if ([string]::IsNullOrWhiteSpace($NinjaTraderDir)) {
    $ntRoot = Join-Path ([System.Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8'
}
else {
    $ntRoot = $NinjaTraderDir
}
$stateDir = Join-Path $ntRoot $Bot

if (-not (Test-Path -LiteralPath $stateDir -PathType Container)) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=state_dir_missing'
    exit 1
}

# --- 1. Discover single live account stem (refuse 0, >1, DEMO*, Sim*, digits-only) ---
$items = @(Get-ChildItem -LiteralPath $stateDir -Force -ErrorAction Stop)
$files = @($items | Where-Object { -not $_.PSIsContainer } | Sort-Object -Property Name)
$dirs = @($items | Where-Object { $_.PSIsContainer })

$stateFileRegex = '^(?<stem>[\p{L}\p{Nd}_]+)\.(?<suffix>txt\.heartbeat|manual\.gate|txt\.[0-9a-fA-F-]{32,36}\.v8|txt\.[0-9a-fA-F-]{32,36}\.tmp|txt|log|lock|manual)$'
$distinctStems = @{}
$counts = @{
    'txt'           = 0
    'txt.heartbeat' = 0
    'log'           = 0
    'lock'          = 0
    'manual'        = 0
    'manual.gate'   = 0
    'v8'            = 0
    'tmp'           = 0
    'other'         = 0
}
$forbDemo = $false
$forbSim = $false
$forbNumeric = $false

foreach ($f in $files) {
    if ($f.Name -match $stateFileRegex) {
        $s = $Matches['stem']
        $suf = $Matches['suffix'].ToLowerInvariant()
        $key = $s.ToLowerInvariant()
        if (-not $distinctStems.ContainsKey($key)) {
            $distinctStems[$key] = $s
        }
        $reason = Get-ForbiddenReason -Token $s
        if ($reason -ceq 'demo') { $forbDemo = $true }
        elseif ($reason -ceq 'sim') { $forbSim = $true }
        elseif ($reason -ceq 'numeric') { $forbNumeric = $true }

        if ($counts.ContainsKey($suf)) { $counts[$suf]++ }
        elseif ($suf -match '^txt\.[0-9a-f-]{32,36}\.v8$') { $counts['v8']++ }
        elseif ($suf -match '^txt\.[0-9a-f-]{32,36}\.tmp$') { $counts['tmp']++ }
        else { $counts['other']++ }
    }
    else {
        $lead = ($f.Name -split '\.', 2)[0]
        $reason = Get-ForbiddenReason -Token $lead
        if ($reason -ceq 'demo') { $forbDemo = $true }
        elseif ($reason -ceq 'sim') { $forbSim = $true }
        elseif ($reason -ceq 'numeric') { $forbNumeric = $true }
        $counts['other']++
    }
}

if ($forbDemo -or $forbSim -or $forbNumeric) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=forbidden_stem'
    Write-Output "stems.count=$($distinctStems.Count)"
    Write-Output "forbidden.demo=$forbDemo"
    Write-Output "forbidden.sim=$forbSim"
    Write-Output "forbidden.numeric=$forbNumeric"
    exit 1
}

if ($distinctStems.Count -eq 0) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=no_live_stem'
    Write-Output 'stems.count=0'
    exit 1
}

if ($distinctStems.Count -gt 1) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=ambiguous_stems'
    Write-Output "stems.count=$($distinctStems.Count)"
    exit 1
}

if ($counts['txt'] -ne 1) {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=missing_record'
    Write-Output 'stems.count=1'
    Write-Output "records=$($counts['txt'])"
    exit 1
}

$stem = [string]@($distinctStems.Values)[0]
$recPath = Join-Path $stateDir ($stem + '.txt')
$hbPath = Join-Path $stateDir ($stem + '.txt.heartbeat')
$logPath = Join-Path $stateDir ($stem + '.log')
$lockPath = Join-Path $stateDir ($stem + '.lock')
$manualPath = Join-Path $stateDir ($stem + '.manual')
$gatePath = Join-Path $stateDir ($stem + '.manual.gate')

# --- 2. Read record first (to learn exact raw account name and check it before emitting) ---
$recBytes1 = Read-AllBytesShared -LiteralPath $recPath
$recSha1 = Get-BytesSha256Hex -Bytes $recBytes1
$recLines = Split-PhysicalLines -Bytes $recBytes1

$rawAccount = ''
$accountLines = 0
$recBadLines = 0
foreach ($rl in $recLines) {
    $eqCount = ([regex]::Matches($rl, '=')).Count
    if ($eqCount -ne 1) {
        $recBadLines++
        continue
    }
    if ($rl -clike 'account=*') {
        $accountLines++
        if ($accountLines -eq 1) {
            $rawAccount = $rl.Substring(8)
        }
    }
}

$acctReason = Get-ForbiddenReason -Token $rawAccount
if ($acctReason -ne '') {
    Write-Output 'protocol=live_state_read.v1'
    Write-Output "bot=$Bot"
    Write-Output 'error=forbidden_account'
    Write-Output "forbidden.demo=$($acctReason -ceq 'demo')"
    Write-Output "forbidden.sim=$($acctReason -ceq 'sim')"
    Write-Output "forbidden.numeric=$($acctReason -ceq 'numeric')"
    exit 1
}

$accountMatchesStem = $false
if ($accountLines -eq 1 -and -not [string]::IsNullOrEmpty($rawAccount)) {
    $accountMatchesStem = ((ConvertTo-SafeStem -AccountName $rawAccount) -ceq $stem)
}

# --- 3. Build sanitizer (masks paths, raw account name, and stem to LIVE) ---
$pathMaskList = [System.Collections.Generic.List[object]]::new()
$normStateDir = $stateDir.TrimEnd('\', '/')
$normNtRoot = $ntRoot.TrimEnd('\', '/')
$userHome = [System.Environment]::GetFolderPath('UserProfile')
if ($null -ne $userHome) { $userHome = $userHome.TrimEnd('\', '/') }

foreach ($pair in @(
    @($normStateDir, 'NT8_STATE'),
    @($normStateDir.Replace('\', '/'), 'NT8_STATE'),
    @($normStateDir.Replace('/', '\'), 'NT8_STATE'),
    @($normNtRoot, 'NT8_DIR'),
    @($normNtRoot.Replace('\', '/'), 'NT8_DIR'),
    @($normNtRoot.Replace('/', '\'), 'NT8_DIR')
)) {
    if (-not [string]::IsNullOrWhiteSpace($pair[0]) -and $pair[0].Length -ge 3) {
        $pathMaskList.Add($pair)
    }
}
if (-not [string]::IsNullOrWhiteSpace($userHome) -and $userHome.Length -ge 3) {
    $pathMaskList.Add(@($userHome, 'USER_HOME'))
    $pathMaskList.Add(@($userHome.Replace('\', '/'), 'USER_HOME'))
    $pathMaskList.Add(@($userHome.Replace('/', '\'), 'USER_HOME'))
}
$pathMasks = @($pathMaskList | Sort-Object -Property { $_[0].Length } -Descending)

$acctTokenSet = @{}
if (-not [string]::IsNullOrEmpty($rawAccount)) { $acctTokenSet[$rawAccount] = $true }
if (-not [string]::IsNullOrEmpty($stem)) { $acctTokenSet[$stem] = $true }
$acctTokens = @($acctTokenSet.Keys | Sort-Object -Property Length -Descending)

function ConvertTo-MaskedText {
    param([string]$InputText)
    if ([string]::IsNullOrEmpty($InputText)) { return $InputText }
    $out = $InputText
    foreach ($pm in $pathMasks) {
        $out = [regex]::Replace($out, [regex]::Escape($pm[0]), $pm[1], [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
    }
    foreach ($tok in $acctTokens) {
        $out = [regex]::Replace($out, [regex]::Escape($tok), 'LIVE', [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
    }
    $out = [regex]::Replace($out, '(?i)[A-Za-z]:\\Users\\[^\\,\s]+', 'C:\Users\OWNER')
    $out = [regex]::Replace($out, '/(?:home|Users)/[^/,\s]+', '/home/OWNER')
    $out = [regex]::Replace($out, '(?<=startup )(?!LIVE\b)\S+(?= MNQ\b)', 'OTHER_ACCT')
    $out = [regex]::Replace($out, '(?<=Simulation drills enabled on )\S+(?= at )', 'DRILL_ACCT')
    $out = [regex]::Replace($out, '(?i)\bDEMO[0-9]+\b', 'DEMO_REDACTED')
    $out = [regex]::Replace($out, '(?i)\bSim[0-9]+\b', 'SIM_REDACTED')
    return $out
}

function Read-HeartbeatSample {
    param(
        [string]$Path,
        [DateTime]$SampleUtc
    )
    $res = [ordered]@{
        missing = $true
        sha256  = ''
        age     = 'missing'
        run     = ''
        fields  = [ordered]@{}
    }
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        return $res
    }
    $bytes = Read-AllBytesShared -LiteralPath $Path
    $res.missing = $false
    $res.sha256 = Get-BytesSha256Hex -Bytes $bytes
    $lines = Split-PhysicalLines -Bytes $bytes
    foreach ($l in $lines) {
        if ($l -eq '') { continue }
        $idx = $l.IndexOf('=')
        if ($idx -gt 0) {
            $k = $l.Substring(0, $idx)
            $v = ConvertTo-MaskedText -InputText $l.Substring($idx + 1)
            $res.fields[$k] = $v
        }
    }
    if ($res.fields.Contains('run')) {
        $res.run = [string]$res.fields['run']
    }
    if ($res.fields.Contains('lastCompletedAuditUtc')) {
        $auditDt = Parse-UtcIso -Value ([string]$res.fields['lastCompletedAuditUtc'])
        if ($null -ne $auditDt) {
            $ageSec = ($SampleUtc - $auditDt).TotalSeconds
            $res.age = $ageSec.ToString('F2', [System.Globalization.CultureInfo]::InvariantCulture)
        }
        else {
            $res.age = 'invalid'
        }
    }
    else {
        $res.age = 'invalid'
    }
    return $res
}

# --- 4. Sample clock, heartbeat 1, wait, heartbeat 2, re-check record stability ---
$inv = [System.Globalization.CultureInfo]::InvariantCulture
$nowUtc1 = [DateTime]::UtcNow
$localNow1 = [DateTime]::Now
$tzId = (Get-TimeZone).Id
$hb1 = Read-HeartbeatSample -Path $hbPath -SampleUtc $nowUtc1

if ($SampleWaitSeconds -gt 0) {
    Start-Sleep -Seconds $SampleWaitSeconds
}

$nowUtc2 = [DateTime]::UtcNow
$hb2 = Read-HeartbeatSample -Path $hbPath -SampleUtc $nowUtc2

$recBytes2 = Read-AllBytesShared -LiteralPath $recPath
$recSha2 = Get-BytesSha256Hex -Bytes $recBytes2
$recChanged = ($recSha1 -cne $recSha2)

# --- 5. NinjaTrader process and installed source/DLL hashes ---
$ntProcs = @(Get-Process -Name 'NinjaTrader' -ErrorAction SilentlyContinue)
$ntRunning = ($ntProcs.Count -gt 0)

$customDir = Join-Path (Join-Path $ntRoot 'bin') 'Custom'
$sourcePath = Join-Path (Join-Path $customDir 'Strategies') ($Bot + '.cs')
$dllPath = Join-Path $customDir 'NinjaTrader.Custom.dll'

$sourceSha256 = 'missing'
if (Test-Path -LiteralPath $sourcePath -PathType Leaf) {
    $sourceSha256 = Get-BytesSha256Hex -Bytes (Read-AllBytesShared -LiteralPath $sourcePath)
}
$dllSha256 = 'missing'
if (Test-Path -LiteralPath $dllPath -PathType Leaf) {
    $dllSha256 = Get-BytesSha256Hex -Bytes (Read-AllBytesShared -LiteralPath $dllPath)
}

# --- 6. Read log (shared read), compute whole-log & prefix hashes, box-side identity checks ---
$logMissing = $true
$logByteLen = 0
$logSha256 = 'missing'
$logAllLinesSha256 = 'missing'
$logPrefixSha256 = 'none'
$logCount = 0
$logTerminated = $false
$logBeyondEof = $false
$logOutputCapped = $false
$logSentLines = [System.Collections.Generic.List[string]]::new()

$idSuOk = 0; $idSuTot = 0
$idWsOk = 0; $idWsTot = 0
$idMnOk = 0; $idMnTot = 0
$idDrTot = 0
$logLatestStartupRun = ''

if (Test-Path -LiteralPath $logPath -PathType Leaf) {
    $logMissing = $false
    $logBytes = Read-AllBytesShared -LiteralPath $logPath
    $logByteLen = $logBytes.Length
    $logSha256 = Get-BytesSha256Hex -Bytes $logBytes
    $logTerminated = ($logBytes.Length -eq 0 -or $logBytes[$logBytes.Length - 1] -eq 10)
    $allLogLines = Split-PhysicalLines -Bytes $logBytes
    $logCount = $allLogLines.Count
    $logAllLinesSha256 = Get-Utf8Sha256Hex -Text ($allLogLines -join "`n")

    if ($SinceLine -gt $logCount) {
        $logBeyondEof = $true
        $logPrefixSha256 = 'beyond_eof'
    }
    elseif ($SinceLine -gt 0) {
        $prefixSlice = $allLogLines[0..($SinceLine - 1)]
        $logPrefixSha256 = Get-Utf8Sha256Hex -Text ($prefixSlice -join "`n")
    }

    $hbEndWin = '\' + $stem + '.txt.heartbeat'
    $hbEndPosix = '/' + $stem + '.txt.heartbeat'
    $mnEndWin = '\' + $stem + '.manual'
    $mnEndPosix = '/' + $stem + '.manual'

    foreach ($rawLine in $allLogLines) {
        if ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} startup (.+?) MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), run=([0-9a-f]{32})\b') {
            $idSuTot++
            if ($Matches[1] -ceq $rawAccount) { $idSuOk++ }
            $logLatestStartupRun = $Matches[2]
        }
        elseif ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} startup (\S+) ') {
            $idSuTot++
            if ($Matches[1] -ceq $rawAccount) { $idSuOk++ }
        }
        if ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} watchdog started, heartbeat (.+), run=[0-9a-f]{32}$') {
            $idWsTot++
            $p = $Matches[1]
            if ($p -ieq $hbPath -or $p.EndsWith($hbEndWin, [System.StringComparison]::OrdinalIgnoreCase) -or $p.EndsWith($hbEndPosix, [System.StringComparison]::OrdinalIgnoreCase)) {
                $idWsOk++
            }
        }
        if ($rawLine -cmatch 'MANUAL (?:ON|OFF) UTC \S+ (.+), run=\S+, HOLD') {
            $idMnTot++
            $p = $Matches[1]
            if ($p -ieq $manualPath -or $p.EndsWith($mnEndWin, [System.StringComparison]::OrdinalIgnoreCase) -or $p.EndsWith($mnEndPosix, [System.StringComparison]::OrdinalIgnoreCase)) {
                $idMnOk++
            }
        }
        if ($rawLine -cmatch 'Simulation drills enabled on ') {
            $idDrTot++
        }
    }

    if (-not $logBeyondEof -and $SinceLine -lt $logCount) {
        $sentBytes = 0
        for ($i = $SinceLine; $i -lt $logCount; $i++) {
            if ($logSentLines.Count -ge $MaxLogLines) {
                $logOutputCapped = $true
                break
            }
            $masked = ConvertTo-MaskedText -InputText $allLogLines[$i]
            $lineBytes = [System.Text.Encoding]::UTF8.GetByteCount($masked) + 6
            if (($sentBytes + $lineBytes) -gt $MaxLogBytes) {
                $logOutputCapped = $true
                break
            }
            $sentBytes += $lineBytes
            $logSentLines.Add($masked)
        }
    }
}

# --- 7. Emit compact, LIVE-masked output ---
Write-Output 'protocol=live_state_read.v1'
Write-Output "bot=$Bot"
Write-Output ('nowUtc=' + $nowUtc1.ToString('o', $inv))
Write-Output ('nowUtc2=' + $nowUtc2.ToString('o', $inv))
Write-Output "clock.tzId=$tzId"
Write-Output ('clock.localIso=' + $localNow1.ToString('yyyy-MM-ddTHH:mm:ss.fff', $inv))
Write-Output "nt.running=$ntRunning"
Write-Output "nt.processCount=$($ntProcs.Count)"
Write-Output "source.sha256=$sourceSha256"
Write-Output "dll.sha256=$dllSha256"

Write-Output 'stems.count=1'
Write-Output "dirs.count=$($dirs.Count)"
Write-Output "records=$($counts['txt'])"
foreach ($k in @('txt', 'txt.heartbeat', 'log', 'lock', 'manual', 'manual.gate', 'v8', 'tmp', 'other')) {
    Write-Output "files.$k=$($counts[$k])"
}
Write-Output "stem.txt=$(Test-Path -LiteralPath $recPath -PathType Leaf)"
Write-Output "stem.txt.heartbeat=$(Test-Path -LiteralPath $hbPath -PathType Leaf)"
Write-Output "stem.log=$(Test-Path -LiteralPath $logPath -PathType Leaf)"
Write-Output "stem.lock=$(Test-Path -LiteralPath $lockPath -PathType Leaf)"
Write-Output "stem.manual=$(Test-Path -LiteralPath $manualPath -PathType Leaf)"
Write-Output "stem.manual.gate=$(Test-Path -LiteralPath $gatePath -PathType Leaf)"

Write-Output "rec.sha256=$recSha1"
Write-Output "rec.changed=$recChanged"
Write-Output "recmeta.lines=$($recLines.Count)"
Write-Output "recmeta.badLines=$recBadLines"
Write-Output "recmeta.accountLines=$accountLines"
Write-Output "recmeta.accountMatchesStem=$accountMatchesStem"
foreach ($rl in $recLines) {
    $eqCount = ([regex]::Matches($rl, '=')).Count
    if ($eqCount -ne 1) { continue }
    if ($rl -clike 'account=*') {
        Write-Output 'rec.account=LIVE'
    }
    else {
        Write-Output ('rec.' + (ConvertTo-MaskedText -InputText $rl))
    }
}

if ($hb1.missing) {
    Write-Output 'hb1.missing=True'
}
else {
    Write-Output "hb1.sha256=$($hb1.sha256)"
    Write-Output "hb1.ageSeconds=$($hb1.age)"
    foreach ($k in $hb1.fields.Keys) {
        Write-Output "hb1.$k=$($hb1.fields[$k])"
    }
}
if ($hb2.missing) {
    Write-Output 'hb2.missing=True'
}
else {
    Write-Output "hb2.sha256=$($hb2.sha256)"
    Write-Output "hb2.ageSeconds=$($hb2.age)"
    foreach ($k in $hb2.fields.Keys) {
        Write-Output "hb2.$k=$($hb2.fields[$k])"
    }
}
Write-Output "run.hb1=$($hb1.run)"
Write-Output "run.hb2=$($hb2.run)"
Write-Output "run.logLatestStartup=$logLatestStartupRun"

Write-Output "log.missing=$logMissing"
Write-Output "log.bytes=$logByteLen"
Write-Output "log.sha256=$logSha256"
Write-Output "log.all_lines_sha256=$logAllLinesSha256"
Write-Output "log.prefix_sha256=$logPrefixSha256"
Write-Output "log.count=$logCount"
Write-Output "log.terminated=$logTerminated"
Write-Output "log.since=$SinceLine"
Write-Output "log.since_beyond_eof=$logBeyondEof"
Write-Output "log.outputCapped=$logOutputCapped"
Write-Output "log.sent=$($logSentLines.Count)"
Write-Output "id.startup=$idSuOk/$idSuTot"
Write-Output "id.watchdog=$idWsOk/$idWsTot"
Write-Output "id.manual=$idMnOk/$idMnTot"
Write-Output "id.drill=$idDrTot"

foreach ($ml in $logSentLines) {
    Write-Output ('log: ' + $ml)
}
exit 0
