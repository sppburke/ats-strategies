# Invoked by test_matrix.py in one disposable Linux home per row.
param([ValidateSet('case1','case2')] [string]$Case, [string]$Pin)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Split-Path $PSScriptRoot -Parent
$docs = [Environment]::GetFolderPath('MyDocuments')
if (!$IsLinux -or (Split-Path $env:HOME -Parent) -cne $root -or
    (Split-Path $env:HOME -Leaf) -cnotmatch '^\.matrix-[a-z0-9_]{8}$' -or
    $docs -cne "$env:HOME/Documents" -or $PWD.Path -cne $env:HOME) {
    throw 'Expected isolated test home'
}
$bot = 'FastEval50K'
$nt = "$docs/NinjaTrader 8"
$verify = "$root/$Case/verify_live_install.ps1"
$read = "$root/$Case/live_state_read.ps1"
$on = "$root/$Case/manual_on_live.ps1"
$off = "$root/$Case/manual_release_live.ps1"

# Capture every PowerShell stream. The parent validates this private pipe,
# including exit codes, before printing only the row ID and verdicts.
function Invoke-FixtureScript($path, $params) {
    $lines = @(& $path @params *>&1)
    $code = $LASTEXITCODE
    foreach ($line in $lines) {
        if ($line -isnot [string]) { throw 'Unexpected non-text output' }
    }
    return @{code=$code; lines=$lines}
}

$results = @{}
$install = @{Bot=$bot; Build='v45'; ExpectedSha256=$Pin; NinjaTraderDir=$nt}
$results.verify = Invoke-FixtureScript $verify $install
$install.NinjaTraderDir = "$env:HOME/fallback"
$results.other = Invoke-FixtureScript $verify $install
$results.read = Invoke-FixtureScript $read @{Bot=$bot; NinjaTraderDir=$nt; SampleWaitSeconds=0}
$results.request = Invoke-FixtureScript $on @{Bot=$bot}
$base = (Get-ChildItem -LiteralPath "$nt/$bot" -File -Filter '*.txt').FullName -replace '\.txt$',''
if ($results.request.code -eq 1) {
    # Independently give release a complete file set, even after refusal.
    [IO.File]::Open("$base.manual", 'CreateNew').Dispose()
    [IO.File]::Open("$base.manual.gate", 'CreateNew').Dispose()
}
foreach ($suffix in 'manual','manual.gate') {
    if ([IO.FileInfo]::new("$base.$suffix").Length -ne 0) { throw 'Bad switch or gate' }
}
$results.check = Invoke-FixtureScript $off @{Bot=$bot; CheckStop=$true}
if (![IO.File]::Exists("$base.manual")) { throw 'Lost switch before release' }
$timer = [Diagnostics.Stopwatch]::StartNew()
$results.release = Invoke-FixtureScript $off @{Bot=$bot}
if ($results.release.code -eq 0 -and $timer.Elapsed.TotalSeconds -lt 20) { throw 'Short wait' }
$results | ConvertTo-Json -Depth 4 -Compress
exit 0
