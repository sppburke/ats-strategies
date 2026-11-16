# InstallAutoStart.ps1
# Creates a scheduled task that starts the backup script when NT8 launches
# Must be run as Administrator

param(
    [switch]$Uninstall
)

$taskName = "NT8StrategyBackup"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backupScript = "$scriptDir\NT8StrategyBackup.ps1"

if ($Uninstall) {
    Write-Host "Removing NT8 Strategy Backup scheduled task..."
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "Done. Backup auto-start has been removed."
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

# Check for admin
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator." -ForegroundColor Red
    Write-Host "Right-click InstallAutoStart.bat and select 'Run as administrator'."
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Verify backup script exists
if (-not (Test-Path $backupScript)) {
    Write-Host "ERROR: NT8StrategyBackup.ps1 not found in same folder as this script." -ForegroundColor Red
    Write-Host "Expected location: $backupScript"
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Remove existing task if present
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

# Create the task action (run backup script hidden)
$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-WindowStyle Hidden -ExecutionPolicy Bypass -File `"$backupScript`" -Silent"

# Trigger: when NinjaTrader starts
$trigger = New-ScheduledTaskTrigger -AtLogOn

# Create a CIM trigger that fires when NinjaTrader.exe starts
$class = Get-CimClass MSFT_TaskEventTrigger root/Microsoft/Windows/TaskScheduler
$trigger = $class | New-CimInstance -ClientOnly
$trigger.Enabled = $true
$trigger.Subscription = @"
<QueryList>
  <Query Id="0" Path="Security">
    <Select Path="Security">
      *[System[EventID=4688]] and *[EventData[Data[@Name='NewProcessName'] and (Data='*\NinjaTrader.exe')]]
    </Select>
  </Query>
</QueryList>
"@

# Settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 0) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -MultipleInstances IgnoreNew

# Register the task
try {
    Register-ScheduledTask `
        -TaskName $taskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Description "Automatically backs up NinjaTrader 8 database and workspaces" `
        -RunLevel Highest | Out-Null

    Write-Host ""
    Write-Host "SUCCESS! NT8 Strategy Backup has been installed." -ForegroundColor Green
    Write-Host ""
    Write-Host "What happens now:"
    Write-Host "  - When NinjaTrader starts, the backup runs automatically in the background"
    Write-Host "  - It checks for changes every 15 minutes"
    Write-Host "  - Backups are saved to: Documents\NinjaTrader 8 Backups\"
    Write-Host "  - Up to 50 backups are kept (oldest deleted automatically)"
    Write-Host ""
    Write-Host "To uninstall: Run this script with -Uninstall flag"
    Write-Host "  powershell -File InstallAutoStart.ps1 -Uninstall"
}
catch {
    Write-Host "ERROR: Failed to create scheduled task: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "FALLBACK: You can start the backup manually instead."
    Write-Host "Just double-click StartBackup.bat before you open NinjaTrader."
}

Write-Host ""
Write-Host "Press any key to close..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
