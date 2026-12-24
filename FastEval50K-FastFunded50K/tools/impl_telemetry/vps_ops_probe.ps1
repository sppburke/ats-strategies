# Local read-only inventory. No NT8 automation, handles to trading files, or service changes.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$WarningPreference = 'SilentlyContinue'
$sample = [ordered]@{
    ts = [DateTime]::UtcNow.ToString('o')
    sshRttMs = $null
    ntpOffsetMs = $null
    ntPid = $null
    ntSessionId = $null
    ntCpuSec = $null
    ntWorkingSetMB = $null
    ntPriorityClass = $null
    ntStartTimeUtc = $null
    logicalProcessorCount = $null
    sshdStatus = $null
    updateStatus = $null
    pendingReboot = $null
    diskFreeGB = $null
    connected = $null
    openOrders = $null
    openPositions = $null
}
try { $sample.logicalProcessorCount = [int][Environment]::ProcessorCount } catch {}
try {
    $nt = @(Get-Process -Name NinjaTrader -ErrorAction Stop)
    if ($nt.Count -eq 1) {
        $sample.ntPid = $nt[0].Id
        $sample.ntSessionId = $nt[0].SessionId
        $sample.ntWorkingSetMB = [Math]::Round($nt[0].WorkingSet64 / 1MB, 2)
        if ($null -ne $nt[0].CPU) { $sample.ntCpuSec = [Math]::Round($nt[0].CPU, 3) }
        try {
            $pri = $nt[0].PriorityClass
            if ($null -ne $pri) { $sample.ntPriorityClass = $pri.ToString() }
        } catch {}
        try {
            $st = $nt[0].StartTime
            if ($null -ne $st) { $sample.ntStartTimeUtc = $st.ToUniversalTime().ToString('o') }
        } catch {}
    }
} catch {}
try { $sample.sshdStatus = (Get-Service -Name sshd).Status.ToString() } catch {}
try { $sample.updateStatus = (Get-Service -Name wuauserv).Status.ToString() } catch {}
try {
    $drive = Get-PSDrive -Name ($env:SystemDrive.TrimEnd(':'))
    $sample.diskFreeGB = [Math]::Round($drive.Free / 1GB, 2)
} catch {}
try {
    $cbs = Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending'
    $wu = Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired'
    $session = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager'
    $ren = @($session.PendingFileRenameOperations) -match '\S' -notmatch 'EdgeUpdate'
    $armed = $null
    try {
        $task = Get-ScheduledTask -TaskPath '\Microsoft\Windows\UpdateOrchestrator\' -TaskName Reboot_AC -ErrorAction Stop
        if ($null -ne $task) {
            $armed = $false
            $start = [DateTimeOffset]::MinValue
            foreach ($trigger in $task.Triggers) {
                if ($task.State -ne 'Disabled' -and $trigger.Enabled -eq $true -and
                    [DateTimeOffset]::TryParseExact($trigger.StartBoundary, 'yyyy-MM-ddTHH:mm:ss.FFFFFFFK',
                        [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::None, [ref]$start) -and
                    $start -gt [DateTimeOffset]::UtcNow) {
                    $armed = $true
                    break
                }
            }
        }
    } catch { $armed = $null }
    $sample.pendingReboot = if ($cbs -or $wu -or [bool]$ren -or ($armed -eq $true)) {
        $true
    } elseif ($null -eq $armed) { $null } else { $false }
} catch {}
try {
    # Query the existing Windows Time sample. Never resync or initiate an NTP poll.
    $clock = (& w32tm.exe /query /status /verbose 2>$null) -join "`n"
    if ($LASTEXITCODE -eq 0 -and $clock -match '(?im)^\s*Phase Offset:\s*([+-]?\d+(?:[.,]\d+)?)s') {
        $seconds = [double]::Parse($Matches[1].Replace(',', '.'), [Globalization.CultureInfo]::InvariantCulture)
        $sample.ntpOffsetMs = [Math]::Round(1000 * $seconds, 4)
    }
} catch {}
$sample | ConvertTo-Json -Depth 2 -Compress
