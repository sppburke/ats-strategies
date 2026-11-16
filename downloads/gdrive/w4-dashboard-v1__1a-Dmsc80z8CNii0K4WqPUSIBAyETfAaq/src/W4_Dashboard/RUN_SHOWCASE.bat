@echo off
setlocal
REM ============================================================
REM  RUN_SHOWCASE.bat - live strategy showcase site
REM
REM  Double-click on the VPS. It will:
REM    1. Build site\index.html from the live NT8 database
REM    2. Serve it at http://localhost:8080/  (and via Tailscale:
REM       http://<this-machine's-tailscale-IP>:8080/ )
REM    3. Rebuild every 5 minutes. Leave this window open
REM       (minimize is fine), or add to Task Scheduler "At startup".
REM ============================================================
cd /d %~dp0

call :findpython || exit /b 1

echo Building from the live NinjaTrader database ...
"%PYEXE%" showcase_build.py
if errorlevel 1 (
    echo.
    echo  Build FAILED - see the message above. Nothing is being served.
    pause
    exit /b 1
)

start "W4 Showcase server" /min cmd /c ""%PYEXE%" -m http.server 8080 --directory site"
echo.
echo  Serving at http://localhost:8080/   (close this window to stop rebuilds)
echo.

:loop
timeout /t 300 /nobreak >nul
"%PYEXE%" showcase_build.py
goto loop

REM ------------------------------------------------------------
:findpython
REM Try each candidate and VERIFY it actually runs - the Windows
REM Store "python" alias prints an ad and does nothing, so a bare
REM name is never trusted without a test run.
for %%P in ("python\python.exe" "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "python") do (
    %%P -c "print(1)" >nul 2>&1
    if not errorlevel 1 (
        set "PYEXE=%%~P"
        exit /b 0
    )
)
echo.
echo  No working Python found.
echo  Fix: copy the "python" folder from W4_Seed_Bundle_v6.zip
echo  into this folder (so python\python.exe exists), then re-run.
echo.
pause
exit /b 1
