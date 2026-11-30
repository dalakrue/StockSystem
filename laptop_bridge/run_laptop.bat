@echo off
REM run_laptop.bat — MT5 Bridge launcher (laptop, Windows).
REM This is the file the Streamlit dashboard tells Liam to run,
REM but which did NOT exist in the repo. Put this file + mt5_bridge.py
REM in one folder on the laptop (e.g. C:\StockSystemBridge\).
REM Double-click it. It:
REM   1. Finds the Doo Prime / MetaTrader 5 terminal (terminal64.exe —
REM      Doo Prime MT5 is the same process as any MT5, only the install
REM      path / server differ) and starts it if it is not running.
REM   2. Waits for it to log in, then runs mt5_bridge.py, which writes
REM      data\mt5_live.json + data\mt5_bridge_heartbeat.json and
REM      uploads them to the repo (data/mt5_live.json) so the
REM      Streamlit dashboard can see MT5.
REM Requirements: Python 3.11+ with `pip install MetaTrader5 requests`,
REM Tailscale running (only needed if the app reaches the laptop
REM directly via the Doo Bridge URL; the repo snapshot route does
REM not need Tailscale), MT5 logged in to Doo Prime.
setlocal
set "HERE=%~dp0"
set "PY=python"
where python >nul 2>nul || set "PY=py -3"

set "TERM="
for %%P in (
  "C:\Program Files\Doo Prime MT5\terminal64.exe"
  "C:\Program Files (x86)\Doo Prime MT5\terminal64.exe"
  "C:\Program Files\MetaTrader 5\terminal64.exe"
  "C:\Program Files (x86)\MetaTrader 5\terminal64.exe"
) do if exist %%P if not defined TERM set "TERM=%%~P"

if not defined TERM (
  echo [bridge] No MT5 terminal found. Edit run_laptop.bat and set TERM= to
  echo [bridge] your terminal64.exe path, e.g. "C:\Program Files\Doo Prime MT5\terminal64.exe"
  pause
  exit /b 1
)
echo [bridge] Terminal: %TERM%
tasklist /FI "IMAGENAME eq terminal64.exe" | find /I "terminal64.exe" >nul
if errorlevel 1 (
  echo [bridge] Starting MT5 ...
  start "" %TERM%
  timeout /t 20 /nobreak >nul
) else (
  echo [bridge] MT5 already running.
)
echo [bridge] Starting bridge (Ctrl+C to stop) ...
%PY% "%HERE%mt5_bridge.py" --terminal "%TERM%" --interval 30
pause
