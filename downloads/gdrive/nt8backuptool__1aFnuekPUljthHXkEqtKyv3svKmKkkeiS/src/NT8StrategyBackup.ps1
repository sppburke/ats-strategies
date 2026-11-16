# NT8 Strategy Backup Monitor v3.0
# Uses SQLite native backup command - no file locking issues
# Backs up database + workspaces every 15 minutes when changes detected

param(
    [string]$NT8Path = "$env:USERPROFILE\Documents\NinjaTrader 8",
    [string]$BackupPath = "$env:USERPROFILE\Documents\NinjaTrader 8 Backups",
    [int]$CheckIntervalMinutes = 15,
    [int]$MaxBackups = 50,
    [switch]$Silent
)

$ErrorActionPreference = "Continue"

# Key paths
$sqliteDbPath = "$NT8Path\db\NinjaTrader.sqlite"
$workspacesPath = "$NT8Path\workspaces"
$templatesPath = "$NT8Path\templates"

# Change tracking
$script:lastSqliteTimestamp = $null
$script:lastWorkspacesTimestamp = $null

# SQLite CLI path
$sqliteCli = "$BackupPath\sqlite3.exe"

function Test-NT8Running {
    $process = Get-Process -Name "NinjaTrader*" -ErrorAction SilentlyContinue
    return ($null -ne $process)
}

function Get-FolderTimestamp {
    param([string]$Path)
    if (Test-Path $Path) {
        $files = Get-ChildItem $Path -File -Recurse -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending
        if ($files) {
            return $files[0].LastWriteTime
        }
    }
    return $null
}

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] $Message"
    if (-not $Silent) {
        Write-Host $logMessage
    }
    Add-Content -Path "$BackupPath\backup.log" -Value $logMessage -ErrorAction SilentlyContinue
}

function Install-SqliteCli {
    if (Test-Path $sqliteCli) {
        return $true
    }

    Write-Log "Downloading SQLite CLI tools..."

    try {
        $zipUrl = "https://www.sqlite.org/2024/sqlite-tools-win-x64-3470200.zip"
        $zipPath = "$BackupPath\sqlite-tools.zip"
        $extractPath = "$BackupPath\sqlite-tools-temp"

        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath -UseBasicParsing

        Expand-Archive -Path $zipPath -DestinationPath $extractPath -Force

        # Find sqlite3.exe in extracted folder
        $exePath = Get-ChildItem $extractPath -Filter "sqlite3.exe" -Recurse | Select-Object -First 1
        if ($exePath) {
            Copy-Item $exePath.FullName $sqliteCli
            Write-Log "SQLite CLI installed successfully."
        } else {
            Write-Log "ERROR: sqlite3.exe not found in download."
            return $false
        }

        # Cleanup
        Remove-Item $zipPath -Force -ErrorAction SilentlyContinue
        Remove-Item $extractPath -Recurse -Force -ErrorAction SilentlyContinue
        return $true
    }
    catch {
        Write-Log "ERROR: Failed to download SQLite CLI: $_"
        return $false
    }
}

function Backup-SqliteDatabase {
    param([string]$DestPath)

    if (-not (Test-Path $sqliteDbPath)) {
        Write-Log "WARNING: NinjaTrader.sqlite not found at $sqliteDbPath"
        return $false
    }

    if (-not (Install-SqliteCli)) {
        Write-Log "ERROR: Cannot backup - SQLite CLI not available."
        return $false
    }

    try {
        $destFile = "$DestPath\NinjaTrader.sqlite"
        $backupCmd = ".backup '$destFile'"
        echo $backupCmd | & $sqliteCli $sqliteDbPath 2>&1
        
        if (Test-Path $destFile) {
            $srcSize = (Get-Item $sqliteDbPath).Length
            $dstSize = (Get-Item $destFile).Length
            if ($dstSize -ge ($srcSize * 0.9)) {
                return $true
            } else {
                Write-Log "WARNING: Backup file is significantly smaller than source. May be corrupted."
                return $false
            }
        } else {
            Write-Log "ERROR: Backup file was not created."
            return $false
        }
    }
    catch {
        Write-Log "ERROR: SQLite backup failed: $_"
        return $false
    }
}

function Backup-Files {
    $timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
    $backupFolder = "$BackupPath\$timestamp"
    $changesDetected = $false

    # Check SQLite database
    if (Test-Path $sqliteDbPath) {
        $currentTimestamp = (Get-Item $sqliteDbPath).LastWriteTime
        if ($script:lastSqliteTimestamp -eq $null -or $currentTimestamp -ne $script:lastSqliteTimestamp) {
            $changesDetected = $true
            $script:lastSqliteTimestamp = $currentTimestamp
        }
    }

    # Check workspaces folder
    if (Test-Path $workspacesPath) {
        $currentWsTimestamp = Get-FolderTimestamp $workspacesPath
        if ($script:lastWorkspacesTimestamp -eq $null -or $currentWsTimestamp -ne $script:lastWorkspacesTimestamp) {
            $changesDetected = $true
            $script:lastWorkspacesTimestamp = $currentWsTimestamp
        }
    }

    if (-not $changesDetected) {
        Write-Log "No changes detected. Skipping backup."
        return
    }

    # Create backup folder
    New-Item -ItemType Directory -Path $backupFolder -Force | Out-Null

    # Backup SQLite using native backup (no locking!)
    $dbSuccess = Backup-SqliteDatabase -DestPath $backupFolder
    if ($dbSuccess) {
        Write-Log "Database backed up successfully."
    }

    # Backup workspaces (these are just XML files, safe to copy)
    if (Test-Path $workspacesPath) {
        $wsBackup = "$backupFolder\workspaces"
        Copy-Item -Path $workspacesPath -Destination $wsBackup -Recurse -Force
        Write-Log "Workspaces backed up."
    }

    # Backup templates
    if (Test-Path $templatesPath) {
        $tmplBackup = "$backupFolder\templates"
        Copy-Item -Path $templatesPath -Destination $tmplBackup -Recurse -Force
        Write-Log "Templates backed up."
    }

    Write-Log "Backup completed: $backupFolder"

    # Cleanup old backups
    $backups = Get-ChildItem $BackupPath -Directory | Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_' } | Sort-Object Name -Descending
    if ($backups.Count -gt $MaxBackups) {
        $toDelete = $backups | Select-Object -Skip $MaxBackups
        foreach ($old in $toDelete) {
            Remove-Item $old.FullName -Recurse -Force
            Write-Log "Deleted old backup: $($old.Name)"
        }
    }
}

# ============================================
# MAIN LOOP
# ============================================

Write-Log "=========================================="
Write-Log "NT8 Strategy Backup Monitor v3.0 started"
Write-Log "NT8 Path: $NT8Path"
Write-Log "Backup Path: $BackupPath"
Write-Log "Check Interval: $CheckIntervalMinutes minutes"
Write-Log "Max Backups: $MaxBackups"
Write-Log "=========================================="

# Create backup directory
if (-not (Test-Path $BackupPath)) {
    New-Item -ItemType Directory -Path $BackupPath -Force | Out-Null
}

# Ensure SQLite CLI is available
Install-SqliteCli | Out-Null

# Initial backup
Write-Log "Performing initial backup..."
Backup-Files

# Monitor loop
while ($true) {
    Start-Sleep -Seconds ($CheckIntervalMinutes * 60)
    
    if (Test-NT8Running) {
        Write-Log "NT8 is running. Checking for changes..."
        Backup-Files
    } else {
        Write-Log "NT8 is not running. Waiting..."
    }
}
