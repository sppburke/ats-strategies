@echo off
:: Manually start the NT8 backup monitor
:: The window will stay open so you can see log messages
:: Close this window to stop the backup

echo ============================================
echo   NT8 Strategy Backup - Manual Start
echo ============================================
echo.
echo Backup is running. Close this window to stop.
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0NT8StrategyBackup.ps1"
