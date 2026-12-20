<#
.SYNOPSIS
    DRAFT — Strictly READ-ONLY installation and state-folder check for the Chicago-area Windows VPS.
    Review once before use (NOTES/FASTEVAL50K_STATE.md:153-160; NOTES/GOLIVE_1216.md R6).

.DESCRIPTION
    Verifies on the live NinjaTrader VPS (locally or via Q2 restricted read-only SSH) without
    modifying any file or opening any database/log/record:
      1. The pinned strategy source file (FastEval50K.cs or FastFunded50K.cs) exists under
         Documents\NinjaTrader 8\bin\Custom\Strategies\ and its SHA-256 matches -ExpectedSha256,
         with no legacy FastPass50K source and no duplicate bot source file.
      2. Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll exists, is at least as new as
         the source file, contains the exact UTF-16LE build text ("<Bot> <Build>, module ", e.g.
         "FastEval50K v43, module " or "FastFunded50K v4, module ", as well as v41/v3 fallbacks)
         at offset 0 or 1, contains the expected UTF-8 namespace
         ("NinjaTrader.NinjaScript.Strategies.FastEval" or "...FastFunded"), and does not contain
         the legacy FastPass namespace (matching bot/install_fe/install_fe.sh:94-114 and
         bot/install_ff/install_ff.sh:105-125).
      3. Whether Documents\NinjaTrader 8\<Bot>\ exists and what files it holds (masked names and
         counts only; never reads file contents, never prints account names, numbers, balances,
         user paths, or log lines — NOTES/FASTEVAL50K_STATE.md:186-191). Plain-numeric, DEMO*
         and Sim* account stems fail the check.

    Exit codes:
      0 = RESULT: PASS
      1 = RESULT: FAIL (one or more verification checks failed)
      2 = RESULT: FAIL (invalid or missing arguments)

.EXAMPLE
    # Target evaluation build (substitute 64-hex pin after R144 review; add -NinjaTraderDir under read-only SSH user):
    powershell -NoProfile -ExecutionPolicy Bypass -File .\verify_live_install.ps1 `
      -Bot FastEval50K -Build v43 -ExpectedSha256 <PIN_SHA256_AFTER_REVIEW>

.EXAMPLE
    # Target funded build (substitute 64-hex pin after R145 review):
    powershell -NoProfile -ExecutionPolicy Bypass -File .\verify_live_install.ps1 `
      -Bot FastFunded50K -Build v4 -ExpectedSha256 <PIN_SHA256_AFTER_REVIEW>

.EXAMPLE
    # Pinned DEMO fallback (FastEval50K v41):
    powershell -NoProfile -ExecutionPolicy Bypass -File .\verify_live_install.ps1 `
      -Bot FastEval50K -Build v41 -ExpectedSha256 0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5
#>
[CmdletBinding()]
param(
    [string]$Bot = 'FastEval50K',

    [string]$Build = '',

    [string]$ExpectedSha256 = '',

    [string]$NinjaTraderDir = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

trap {
    Write-Output 'error: verification_failed'
    Write-Output 'RESULT: FAIL'
    exit 1
}

if ($Bot -notin @('FastEval50K', 'FastFunded50K')) {
    Write-Output 'error: invalid_bot'
    Write-Output 'RESULT: FAIL'
    exit 2
}

function Format-YesNo {
    param([bool]$Value)
    if ($Value) { return 'yes' }
    return 'no'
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

function Read-AllBytesShared {
    param([string]$LiteralPath)
    $fs = $null
    $ms = $null
    try {
        $fs = [System.IO.FileStream]::new(
            $LiteralPath,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::ReadWrite
        )
        $ms = [System.IO.MemoryStream]::new()
        $fs.CopyTo($ms)
        return ,$ms.ToArray()
    }
    finally {
        if ($null -ne $ms) { $ms.Dispose() }
        if ($null -ne $fs) { $fs.Dispose() }
    }
}

function Get-SafeExtension {
    param([string]$FileName)
    $ext = [System.IO.Path]::GetExtension($FileName)
    if ($ext -cmatch '^\.[A-Za-z0-9]{1,8}$') {
        return $ext.ToLowerInvariant()
    }
    return '.other'
}

# --- 0. Validate arguments (fail closed; never echo unvalidated input) ---
if ($Build -cnotmatch '^v[0-9]+$') {
    Write-Output 'error: invalid_build_format (expected vN or vNN, e.g. v43 or v4)'
    Write-Output 'RESULT: FAIL'
    exit 2
}
if ($ExpectedSha256 -notmatch '^[0-9a-fA-F]{64}$') {
    Write-Output 'error: invalid_sha256_pin (expected 64 hex chars)'
    Write-Output 'RESULT: FAIL'
    exit 2
}
$pinSha256 = $ExpectedSha256.ToLowerInvariant()

if ($Bot -ieq 'FastEval50K') {
    $Bot = 'FastEval50K'
    $sourceFileName = 'FastEval50K.cs'
    $expectedBuildText = "FastEval50K $Build, module "
    $expectedNamespace = 'NinjaTrader.NinjaScript.Strategies.FastEval'
    $botNamePattern = 'FastEval'
    $stateFolderName = 'FastEval50K'
}
else {
    $Bot = 'FastFunded50K'
    $sourceFileName = 'FastFunded50K.cs'
    $expectedBuildText = "FastFunded50K $Build, module "
    $expectedNamespace = 'NinjaTrader.NinjaScript.Strategies.FastFunded'
    $botNamePattern = 'FastFunded'
    $stateFolderName = 'FastFunded50K'
}
$legacyNamespace = 'NinjaTrader.NinjaScript.Strategies.FastPass'

if ([string]::IsNullOrWhiteSpace($NinjaTraderDir)) {
    $ntRoot = Join-Path ([System.Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8'
}
else {
    $ntRoot = $NinjaTraderDir
}

$strategiesDir = Join-Path $ntRoot 'bin\Custom\Strategies'
$sourcePath = Join-Path $strategiesDir $sourceFileName
$dllPath = Join-Path $ntRoot 'bin\Custom\NinjaTrader.Custom.dll'
$stateDir = Join-Path $ntRoot $stateFolderName

$failures = [System.Collections.Generic.List[string]]::new()

Write-Output "bot: $Bot"
Write-Output "expected_build: $Build"
Write-Output "expected_sha256: $pinSha256"

# --- 1. Strategy source check (read-only) ---
$strategiesDirExists = $false
$sourceExists = $false
$sourceSha256 = 'none'
$sourceSha256Match = $false
$sourceWriteUtc = $null
$matchingBotSourceCount = 0
$legacyFastPassSourcePresent = $false

try {
    $strategiesDirExists = Test-Path -LiteralPath $strategiesDir -PathType Container
    if ($strategiesDirExists) {
        $csFiles = @(Get-ChildItem -LiteralPath $strategiesDir -Recurse -Force -File -Filter '*.cs' -ErrorAction Stop)
        $matchingBotSourceCount = @($csFiles | Where-Object { $_.Name -imatch $botNamePattern }).Count
        $legacyFastPassSourcePresent = (@($csFiles | Where-Object { $_.Name -imatch 'FastPass' }).Count -gt 0)
    }

    $sourceExists = Test-Path -LiteralPath $sourcePath -PathType Leaf
    if ($sourceExists) {
        $srcItem = Get-Item -LiteralPath $sourcePath -ErrorAction Stop
        $sourceWriteUtc = $srcItem.LastWriteTimeUtc
        $srcBytes = Read-AllBytesShared -LiteralPath $sourcePath
        $sourceSha256 = Get-BytesSha256Hex -Bytes $srcBytes
        $sourceSha256Match = ($sourceSha256 -ceq $pinSha256)
    }
}
catch {
    Write-Output ('error: source_check_failed (' + $_.Exception.GetType().Name + ')')
    $failures.Add('source_check_error')
}

Write-Output ('strategies_dir_exists: ' + (Format-YesNo $strategiesDirExists))
Write-Output ('source_exists: ' + (Format-YesNo $sourceExists))
Write-Output "source_sha256: $sourceSha256"
Write-Output ('source_sha256_match: ' + (Format-YesNo $sourceSha256Match))
Write-Output "matching_bot_source_count: $matchingBotSourceCount"
Write-Output ('legacy_fastpass_source_present: ' + (Format-YesNo $legacyFastPassSourcePresent))

if (-not $sourceExists) { $failures.Add('source_missing') }
if ($sourceExists -and -not $sourceSha256Match) { $failures.Add('source_sha256_mismatch') }
if ($matchingBotSourceCount -ne 1) { $failures.Add('unexpected_matching_source_count') }
if ($legacyFastPassSourcePresent) { $failures.Add('legacy_fastpass_source_present') }

# --- 2. Compiled DLL check (read-only; exact a7-max installer byte scans) ---
$dllExists = $false
$dllSha256 = 'none'
$dllNewerThanSource = $false
$dllHasBuildText = $false
$dllHasNamespace = $false
$dllHasLegacyNamespace = $false
$dllFileMvid = 'unknown'
$foundBuildTextMap = @{}

try {
    $dllExists = Test-Path -LiteralPath $dllPath -PathType Leaf
    if ($dllExists) {
        $dllItem = Get-Item -LiteralPath $dllPath -ErrorAction Stop
        if ($null -ne $sourceWriteUtc) {
            $dllNewerThanSource = ($dllItem.LastWriteTimeUtc -ge $sourceWriteUtc)
        }
        $dllBytes = Read-AllBytesShared -LiteralPath $dllPath
        $dllSha256 = Get-BytesSha256Hex -Bytes $dllBytes

        # UTF-16LE scan at byte offset 0 and 1 (matches install_fe.sh:98-101 / install_ff.sh:109-112)
        $u0 = ''
        $u1 = ''
        if ($dllBytes.Length -ge 2) {
            $len0 = $dllBytes.Length - ($dllBytes.Length % 2)
            $u0 = [System.Text.Encoding]::Unicode.GetString($dllBytes, 0, $len0)
        }
        if ($dllBytes.Length -ge 3) {
            $len1 = $dllBytes.Length - 1 - (($dllBytes.Length - 1) % 2)
            $u1 = [System.Text.Encoding]::Unicode.GetString($dllBytes, 1, $len1)
        }
        $dllHasBuildText = ($u0.Contains($expectedBuildText) -or $u1.Contains($expectedBuildText))

        # Collect only safe strategy build-text literals present in the DLL
        $btRegex = [regex]'(FastEval50K|FastFunded50K|FastPass50K) v[0-9]+, module '
        foreach ($buf in @($u0, $u1)) {
            if ($buf.Length -gt 0) {
                foreach ($m in $btRegex.Matches($buf)) {
                    $foundBuildTextMap[$m.Value] = $true
                }
            }
        }

        # UTF-8 namespace check (matches install_fe.sh:102 / install_ff.sh:113)
        $utf8Text = [System.Text.Encoding]::UTF8.GetString($dllBytes)
        $dllHasNamespace = $utf8Text.Contains($expectedNamespace)
        $dllHasLegacyNamespace = $utf8Text.Contains($legacyNamespace)

        # On-disk reflection-only ModuleVersionId (matches install_1216/mvid.ps1:6-7 on Windows PowerShell 5.1)
        # Note: NinjaTrader 8.1.9.1 in-memory loaded module ID in Output/log differs from this on-disk ID.
        try {
            $asm = [System.Reflection.Assembly]::ReflectionOnlyLoad($dllBytes)
            $dllFileMvid = $asm.ManifestModule.ModuleVersionId.ToString().ToLowerInvariant()
        }
        catch {
            $dllFileMvid = 'unknown'
        }
    }
}
catch {
    Write-Output ('error: dll_check_failed (' + $_.Exception.GetType().Name + ')')
    $failures.Add('dll_check_error')
}

$foundBuildTexts = @($foundBuildTextMap.Keys | Sort-Object)
$matchingBotBuildTexts = @($foundBuildTexts | Where-Object { $_.StartsWith("$Bot ", [System.StringComparison]::Ordinal) })

Write-Output ('dll_exists: ' + (Format-YesNo $dllExists))
Write-Output "dll_sha256: $dllSha256"
Write-Output "dll_file_mvid: $dllFileMvid"
Write-Output ('dll_newer_than_source: ' + (Format-YesNo $dllNewerThanSource))
Write-Output "dll_expected_build_text: $expectedBuildText"
Write-Output ('dll_has_build_text: ' + (Format-YesNo $dllHasBuildText))
Write-Output "dll_found_build_texts_count: $($foundBuildTexts.Count)"
if ($foundBuildTexts.Count -gt 0) {
    foreach ($bt in $foundBuildTexts) {
        Write-Output "dll_found_build_text: $bt"
    }
}
Write-Output "dll_matching_bot_build_texts_count: $($matchingBotBuildTexts.Count)"
Write-Output "dll_expected_namespace: $expectedNamespace"
Write-Output ('dll_has_namespace: ' + (Format-YesNo $dllHasNamespace))
Write-Output ('dll_has_legacy_fastpass_namespace: ' + (Format-YesNo $dllHasLegacyNamespace))

if (-not $dllExists) { $failures.Add('dll_missing') }
if ($dllExists -and -not $dllHasBuildText) { $failures.Add('dll_missing_build_text') }
if ($dllExists -and $matchingBotBuildTexts.Count -ne 1) { $failures.Add('unexpected_matching_bot_build_texts_count') }
if ($dllExists -and -not $dllHasNamespace) { $failures.Add('dll_missing_namespace') }
if ($dllExists -and $dllHasLegacyNamespace) { $failures.Add('dll_has_legacy_fastpass_namespace') }
if ($dllExists -and $sourceExists -and -not $dllNewerThanSource) { $failures.Add('dll_older_than_source') }

# --- 3. State folder check (read-only metadata only; never reads file contents; masks all account stems) ---
$stateFolderExists = $false
$stateFileCount = 0
$stateSubdirCount = 0
$plainNumericStemPresent = $false
$demoStemPresent = $false
$simStemPresent = $false
$countTxt = 0
$countHeartbeat = 0
$countLog = 0
$countLock = 0
$countManual = 0
$countManualGate = 0
$countV8 = 0
$countTmp = 0
$countOther = 0

$maskedEntries = [System.Collections.Generic.List[string]]::new()
$distinctStemSet = @{}

# Pattern covers every file written by FastEval50K v41/v43 and FastFunded50K v3/v4
# (impl_v43/FastEval50K.cs:4367-4375,4425,4463-4467,4525,4672,4719,6750; impl_ff4/FastFunded50K.cs:4481-4489,4539,4577-4581,4639,4786,4833,6866)
$stateFileRegex = '^(?<stem>[\p{L}\p{Nd}_]+)\.(?<suffix>txt\.heartbeat|manual\.gate|txt\.[0-9a-fA-F-]{32,36}\.v8|txt\.[0-9a-fA-F-]{32,36}\.tmp|txt|log|lock|manual)$'

try {
    $stateFolderExists = Test-Path -LiteralPath $stateDir -PathType Container
    if ($stateFolderExists) {
        $items = @(Get-ChildItem -LiteralPath $stateDir -Force -ErrorAction Stop)
        $files = @($items | Where-Object { -not $_.PSIsContainer } | Sort-Object -Property Name)
        $dirs = @($items | Where-Object { $_.PSIsContainer } | Sort-Object -Property Name)

        $stateFileCount = $files.Count
        $stateSubdirCount = $dirs.Count

        # First pass: collect distinct account stems from recognized strategy files (case-insensitive)
        $parsedFiles = [System.Collections.Generic.List[object]]::new()
        foreach ($f in $files) {
            if ($f.Name -match $stateFileRegex) {
                $stem = $Matches['stem']
                $suffix = $Matches['suffix'].ToLowerInvariant()
                $distinctStemSet[$stem.ToLowerInvariant()] = $true
                if ($stem -cmatch '^[0-9]+$') { $plainNumericStemPresent = $true }
                if ($stem -imatch '^DEMO') { $demoStemPresent = $true }
                if ($stem -imatch '^Sim') { $simStemPresent = $true }
                $parsedFiles.Add([pscustomobject]@{ Kind = 'state'; Stem = $stem; Suffix = $suffix; RawExt = '' })
            }
            else {
                # Apply the same exclusions to the leading token without printing the name
                $lead = ($f.Name -split '\.', 2)[0]
                if ($lead -cmatch '^[0-9]+$') { $plainNumericStemPresent = $true }
                if ($lead -imatch '^DEMO') { $demoStemPresent = $true }
                if ($lead -imatch '^Sim') { $simStemPresent = $true }
                $parsedFiles.Add([pscustomobject]@{ Kind = 'other'; Stem = ''; Suffix = ''; RawExt = (Get-SafeExtension -FileName $f.Name) })
            }
        }

        # Map each distinct stem deterministically to <ACCT_1>, <ACCT_2>, ...
        $stemMap = @{}
        $idx = 1
        foreach ($s in @($distinctStemSet.Keys | Sort-Object)) {
            $stemMap[$s] = "<ACCT_$idx>"
            $idx++
        }

        $otherIdx = 1
        foreach ($pf in $parsedFiles) {
            if ($pf.Kind -ceq 'state') {
                $label = $stemMap[$pf.Stem.ToLowerInvariant()]
                if ($pf.Suffix -ceq 'txt') {
                    $countTxt++
                    $maskedEntries.Add("$label.txt")
                }
                elseif ($pf.Suffix -ceq 'txt.heartbeat') {
                    $countHeartbeat++
                    $maskedEntries.Add("$label.txt.heartbeat")
                }
                elseif ($pf.Suffix -ceq 'log') {
                    $countLog++
                    $maskedEntries.Add("$label.log")
                }
                elseif ($pf.Suffix -ceq 'lock') {
                    $countLock++
                    $maskedEntries.Add("$label.lock")
                }
                elseif ($pf.Suffix -ceq 'manual') {
                    $countManual++
                    $maskedEntries.Add("$label.manual")
                }
                elseif ($pf.Suffix -ceq 'manual.gate') {
                    $countManualGate++
                    $maskedEntries.Add("$label.manual.gate")
                }
                elseif ($pf.Suffix -match '^txt\.[0-9a-f-]{32,36}\.v8$') {
                    $countV8++
                    $maskedEntries.Add("$label.txt.<v8-backup>.v8")
                }
                elseif ($pf.Suffix -match '^txt\.[0-9a-f-]{32,36}\.tmp$') {
                    $countTmp++
                    $maskedEntries.Add("$label.txt.<tmp>.tmp")
                }
            }
            else {
                $countOther++
                $maskedEntries.Add("<OTHER_FILE_$otherIdx>")
                $otherIdx++
            }
        }
    }
}
catch {
    Write-Output ('error: state_folder_check_failed (' + $_.Exception.GetType().Name + ')')
    $failures.Add('state_folder_check_error')
}

Write-Output ('state_folder_exists: ' + (Format-YesNo $stateFolderExists))
Write-Output "state_file_count: $stateFileCount"
Write-Output "state_subdir_count: $stateSubdirCount"
Write-Output "state_distinct_account_stems: $($distinctStemSet.Count)"
Write-Output ('state_plain_numeric_stem_present: ' + (Format-YesNo $plainNumericStemPresent))
Write-Output ('state_demo_stem_present: ' + (Format-YesNo $demoStemPresent))
Write-Output ('state_sim_stem_present: ' + (Format-YesNo $simStemPresent))
Write-Output ('state_manual_switch_present: ' + (Format-YesNo ($countManual -gt 0)))
Write-Output "state_count_txt: $countTxt"
Write-Output "state_count_heartbeat: $countHeartbeat"
Write-Output "state_count_log: $countLog"
Write-Output "state_count_lock: $countLock"
Write-Output "state_count_manual: $countManual"
Write-Output "state_count_manual_gate: $countManualGate"
Write-Output "state_count_v8_backup: $countV8"
Write-Output "state_count_tmp: $countTmp"
Write-Output "state_count_other: $countOther"

if ($stateFolderExists) {
    if ($maskedEntries.Count -gt 0) {
        foreach ($entry in @($maskedEntries | Sort-Object)) {
            Write-Output "state_file: $entry"
        }
    }
    for ($d = 1; $d -le $stateSubdirCount; $d++) {
        Write-Output "state_subdir: <SUBDIR_$d>/"
    }
}

if ($plainNumericStemPresent) { $failures.Add('plain_numeric_stem_present') }
if ($demoStemPresent) { $failures.Add('demo_stem_present') }
if ($simStemPresent) { $failures.Add('sim_stem_present') }

# --- 4. Verdict ---
Write-Output "failed_checks_count: $($failures.Count)"
if ($failures.Count -eq 0) {
    Write-Output 'RESULT: PASS'
    exit 0
}
else {
    foreach ($fail in $failures) {
        Write-Output "failed_check: $fail"
    }
    Write-Output 'RESULT: FAIL'
    exit 1
}
