# RestoreBackup.ps1
# Restores NinjaTrader 8 database and workspaces from a backup
# IMPORTANT: Close NinjaTrader BEFORE running this script

param(
    [string]$NT8Path = "$env:USERPROFILE\Documents\NinjaTrader 8",
    [string]$BackupPath = "$env:USERPROFILE\Documents\NinjaTrader 8 Backups"
)

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  NT8 Strategy Backup - Restore Tool" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check if NT8 is running
$nt8Process = Get-Process -Name "NinjaTrader*" -ErrorAction SilentlyContinue
if ($nt8Process) {
    Write-Host "WARNING: NinjaTrader is currently running!" -ForegroundColor Red
    Write-Host "You MUST close NinjaTrader before restoring a backup." -ForegroundColor Red
    Write-Host ""
    Write-Host "Steps:"
    Write-Host "  1. Close NinjaTrader completely"
    Write-Host "  2. Run this script again"
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Stop any running backup processes first
Write-Host "Stopping any running backup processes..."
Get-Process powershell -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like '*NT8StrategyBackup*' } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# Find available backups
if (-not (Test-Path $BackupPath)) {
    Write-Host "ERROR: No backup folder found at: $BackupPath" -ForegroundColor Red
    Write-Host "Have you run the backup script at least once?"
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

$backups = Get-ChildItem $BackupPath -Directory | Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_' } | Sort-Object Name -Descending

if ($backups.Count -eq 0) {
    Write-Host "ERROR: No backups found in: $BackupPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Show available backups
Write-Host "Available backups (most recent first):" -ForegroundColor Green
Write-Host ""

$showCount = [Math]::Min($backups.Count, 20)
for ($i = 0; $i -lt $showCount; $i++) {
    $backup = $backups[$i]
    $hasDb = Test-Path "$($backup.FullName)\NinjaTrader.sqlite"
    $hasWs = Test-Path "$($backup.FullName)\workspaces"
    
    $contents = @()
    if ($hasDb) { $contents += "database" }
    if ($hasWs) { $contents += "workspaces" }
    $contentsStr = $contents -join " + "
    
    # Parse the timestamp for friendly display
    $parts = $backup.Name -split '[_-]'
    $dateStr = "$($parts[0])-$($parts[1])-$($parts[2])"
    $timeStr = "$($parts[3]):$($parts[4]):$($parts[5])"
    
    Write-Host "  [$($i + 1)] $dateStr at $timeStr  ($contentsStr)" -ForegroundColor Yellow
}

if ($backups.Count -gt 20) {
    Write-Host "  ... and $($backups.Count - 20) more" -ForegroundColor Gray
}

Write-Host ""
$selection = Read-Host "Enter backup number to restore (1-$showCount), or 'q' to quit"

if ($selection -eq 'q') {
    Write-Host "Restore cancelled."
    exit
}

$index = [int]$selection - 1
if ($index -lt 0 -or $index -ge $showCount) {
    Write-Host "ERROR: Invalid selection." -ForegroundColor Red
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

$selectedBackup = $backups[$index]
Write-Host ""
Write-Host "You selected: $($selectedBackup.Name)" -ForegroundColor Cyan

# Confirm
Write-Host ""
Write-Host "This will REPLACE your current NinjaTrader files with the backup." -ForegroundColor Yellow
Write-Host "Your current files will be saved to a 'pre-restore-backup' folder just in case." -ForegroundColor Yellow
Write-Host ""
$confirm = Read-Host "Type YES to proceed"

if ($confirm -ne "YES") {
    Write-Host "Restore cancelled."
    Write-Host ""
    Write-Host "Press any key to close..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

# Create pre-restore safety backup
$safetyBackup = "$BackupPath\pre-restore-backup_$(Get-Date -Format 'yyyy-MM-dd_HH-mm-ss')"
New-Item -ItemType Directory -Path $safetyBackup -Force | Out-Null

Write-Host ""
Write-Host "Creating safety backup of current files..."

if (Test-Path "$NT8Path\db\NinjaTrader.sqlite") {
    Copy-Item "$NT8Path\db\NinjaTrader.sqlite" "$safetyBackup\NinjaTrader.sqlite" -Force
    Write-Host "  Saved current database."
}
if (Test-Path "$NT8Path\workspaces") {
    Copy-Item "$NT8Path\workspaces" "$safetyBackup\workspaces" -Recurse -Force
    Write-Host "  Saved current workspaces."
}

# Restore from backup
Write-Host ""
Write-Host "Restoring from backup..."

$backupDbPath = "$($selectedBackup.FullName)\NinjaTrader.sqlite"
if (Test-Path $backupDbPath) {
    $destDbPath = "$NT8Path\db\NinjaTrader.sqlite"
    Copy-Item $backupDbPath $destDbPath -Force
    Write-Host "  Database restored." -ForegroundColor Green
}

$backupWsPath = "$($selectedBackup.FullName)\workspaces"
if (Test-Path $backupWsPath) {
    $destWsPath = "$NT8Path\workspaces"
    # Remove existing workspaces and replace
    if (Test-Path $destWsPath) {
        Remove-Item $destWsPath -Recurse -Force
    }
    Copy-Item $backupWsPath $destWsPath -Recurse -Force
    Write-Host "  Workspaces restored." -ForegroundColor Green
}

$backupTmplPath = "$($selectedBackup.FullName)\templates"
if (Test-Path $backupTmplPath) {
    $destTmplPath = "$NT8Path\templates"
    if (Test-Path $destTmplPath) {
        Remove-Item $destTmplPath -Recurse -Force
    }
    Copy-Item $backupTmplPath $destTmplPath -Recurse -Force
    Write-Host "  Templates restored." -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  RESTORE COMPLETE!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Open NinjaTrader"
Write-Host "  2. Check that your strategies are back in the Strategies tab"
Write-Host "  3. If something went wrong, your pre-restore files are in:"
Write-Host "     $safetyBackup" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to close..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
