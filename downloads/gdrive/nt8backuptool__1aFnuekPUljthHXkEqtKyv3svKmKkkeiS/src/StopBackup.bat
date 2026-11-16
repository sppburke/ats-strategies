@echo off
:: Stops any running NT8 backup processes
:: Use this if you need to stop the backup for any reason

echo ============================================
echo   NT8 Strategy Backup - Stop All
echo ============================================
echo.

echo Stopping all NT8 backup processes...

:: Kill any PowerShell processes running the backup script
powershell -Command "Get-Process powershell -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like '*NT8StrategyBackup*' } | Stop-Process -Force"

:: Also check for hidden instances
powershell -Command "Get-WmiObject Win32_Process -Filter \"CommandLine LIKE '%%NT8StrategyBackup%%'\" | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"

echo.
echo Done. All backup processes have been stopped.
echo.
echo IMPORTANT: If NinjaTrader is running slowly or showing
echo "read-only database" errors, restart NinjaTrader after
echo running this script.
echo.
pause
