@echo off
:: Run InstallAutoStart.ps1 as Administrator
:: Right-click this file and select "Run as administrator"

echo ============================================
echo   NT8 Strategy Backup - Auto-Start Installer
echo ============================================
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0InstallAutoStart.ps1"
