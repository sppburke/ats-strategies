@echo off
:: Restore NinjaTrader 8 from a backup
:: CLOSE NINJATRADER FIRST before running this!

echo ============================================
echo   NT8 Strategy Backup - Restore Tool
echo ============================================
echo.
echo IMPORTANT: Make sure NinjaTrader is CLOSED before continuing!
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0RestoreBackup.ps1"
