<#
.SYNOPSIS
    Owner-controlled OpenSSH ForceCommand dispatcher for the read-only live-watch SSH user.

.DESCRIPTION
    Reads $env:SSH_ORIGINAL_COMMAND and accepts ONLY the exact requests:
      - verify
      - state FastEval50K
      - state FastFunded50K
      - state FastEval50K <non-negative integer offset>
      - state FastFunded50K <non-negative integer offset>

    Everything else (interactive sessions, extra arguments, shell metacharacters, newlines,
    different bots, negative or leading-zero offsets, sftp/scp, etc.) is refused without
    evaluating or echoing client-supplied text.

    Runs the owner-installed script by absolute path with -NoProfile -NonInteractive -File
    and owner-fixed arguments only. Never writes to the VPS or modifies strategy state.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$NinjaTraderDir,

    [Parameter(Mandatory = $true)]
    [string]$VerifyScript,

    [Parameter(Mandatory = $true)]
    [string]$StateScript,

    [string]$VerifyBot = 'FastEval50K',

    [string]$VerifyBuild = '',

    [string]$VerifySha256 = '',

    [string]$PowerShellExe = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

trap {
    Write-Output 'REFUSED: dispatcher error'
    exit 126
}

function Fail-Refused {
    param([int]$Code = 126)
    Write-Output 'REFUSED: disallowed request'
    exit $Code
}

function Fail-Config {
    Write-Output 'REFUSED: dispatcher misconfigured'
    exit 125
}

# Validate owner-fixed paths (fail closed; never echo paths)
if (-not [System.IO.Path]::IsPathRooted($NinjaTraderDir) -or
    -not [System.IO.Path]::IsPathRooted($VerifyScript) -or
    -not [System.IO.Path]::IsPathRooted($StateScript)) {
    Fail-Config
}
if ($VerifyBot -cnotin @('FastEval50K', 'FastFunded50K')) {
    Fail-Config
}

# Determine PowerShell executable for child -NoProfile -NonInteractive -File invocation
$psExe = $PowerShellExe
$useExecPolicyBypass = $false
if ([string]::IsNullOrWhiteSpace($psExe)) {
    if ($PSVersionTable.PSEdition -ceq 'Desktop') {
        $psExe = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
        $useExecPolicyBypass = $true
    }
    else {
        $candWin = Join-Path $PSHOME 'pwsh.exe'
        $candUnix = Join-Path $PSHOME 'pwsh'
        if (Test-Path -LiteralPath $candWin -PathType Leaf) {
            $psExe = $candWin
            $useExecPolicyBypass = $true
        }
        else {
            $psExe = $candUnix
            $useExecPolicyBypass = $false
        }
    }
}
else {
    if ($PSVersionTable.PSEdition -ceq 'Desktop' -or [System.IO.Path]::GetFileName($psExe) -ieq 'powershell.exe') {
        $useExecPolicyBypass = $true
    }
}
if (-not [System.IO.Path]::IsPathRooted($psExe) -or -not (Test-Path -LiteralPath $psExe -PathType Leaf)) {
    Fail-Config
}

$raw = $env:SSH_ORIGINAL_COMMAND
if ($null -eq $raw -or [string]::IsNullOrEmpty($raw)) {
    Fail-Refused
}

# Exact anchored allowlist using \A and \z (rejects trailing newlines, extra spaces, control chars)
if ($raw -cmatch '\Averify\z') {
    if (-not (Test-Path -LiteralPath $VerifyScript -PathType Leaf)) { Fail-Config }
    if ($VerifyBuild -cnotmatch '\Av[0-9]+\z' -or $VerifySha256 -cnotmatch '\A[0-9a-fA-F]{64}\z') {
        Fail-Config
    }
    $childArgs = [System.Collections.Generic.List[string]]::new()
    $childArgs.Add('-NoProfile')
    $childArgs.Add('-NonInteractive')
    if ($useExecPolicyBypass) {
        $childArgs.Add('-ExecutionPolicy')
        $childArgs.Add('Bypass')
    }
    $childArgs.Add('-File')
    $childArgs.Add($VerifyScript)
    $childArgs.Add('-Bot')
    $childArgs.Add($VerifyBot)
    $childArgs.Add('-Build')
    $childArgs.Add($VerifyBuild)
    $childArgs.Add('-ExpectedSha256')
    $childArgs.Add($VerifySha256.ToLowerInvariant())
    $childArgs.Add('-NinjaTraderDir')
    $childArgs.Add($NinjaTraderDir)

    & $psExe @childArgs
    exit $LASTEXITCODE
}

if ($raw -cmatch '\Astate (FastEval50K|FastFunded50K)(?: (0|[1-9][0-9]{0,7}))?\z') {
    if (-not (Test-Path -LiteralPath $StateScript -PathType Leaf)) { Fail-Config }
    # Re-materialize bot name as a hardcoded literal (never forward raw client text)
    if ($Matches[1] -ceq 'FastEval50K') {
        $botLiteral = 'FastEval50K'
    }
    elseif ($Matches[1] -ceq 'FastFunded50K') {
        $botLiteral = 'FastFunded50K'
    }
    else {
        Fail-Refused
    }

    $offsetVal = 0
    if ($Matches.ContainsKey(2) -and -not [string]::IsNullOrEmpty($Matches[2])) {
        if (-not [int]::TryParse($Matches[2], [System.Globalization.NumberStyles]::None, [System.Globalization.CultureInfo]::InvariantCulture, [ref]$offsetVal)) {
            Fail-Refused
        }
        if ($offsetVal -lt 0 -or $offsetVal -gt 99999999) {
            Fail-Refused
        }
    }

    $childArgs = [System.Collections.Generic.List[string]]::new()
    $childArgs.Add('-NoProfile')
    $childArgs.Add('-NonInteractive')
    if ($useExecPolicyBypass) {
        $childArgs.Add('-ExecutionPolicy')
        $childArgs.Add('Bypass')
    }
    $childArgs.Add('-File')
    $childArgs.Add($StateScript)
    $childArgs.Add('-Bot')
    $childArgs.Add($botLiteral)
    $childArgs.Add('-SinceLine')
    $childArgs.Add($offsetVal.ToString([System.Globalization.CultureInfo]::InvariantCulture))
    $childArgs.Add('-NinjaTraderDir')
    $childArgs.Add($NinjaTraderDir)

    & $psExe @childArgs
    exit $LASTEXITCODE
}

Fail-Refused
