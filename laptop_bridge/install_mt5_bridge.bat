@echo off
REM install_mt5_bridge.bat — ONE-CLICK installer for the StockSystem MT5 bridge.
REM Liam: double-click this file ONCE. That is all you have to do.
REM It finds Doo Prime MT5, installs what it needs, makes the bridge
REM start by itself every time you log in (hidden, no black window),
REM and starts the bridge right now. You never need to open it again.
REM Needs: the files install_mt5_bridge.bat + mt5_bridge.py in ONE folder.
setlocal
title MT5 Bridge - one-click installer
set "HERE=%~dp0"
echo.
echo  MT5 Bridge - one-click installer
echo  -------------------------------
echo.

REM --- 0. mt5_bridge.py must sit next to this file -------------------------
if not exist "%HERE%mt5_bridge.py" (
  echo  I cannot find mt5_bridge.py next to this file.
  echo  Put install_mt5_bridge.bat and mt5_bridge.py in ONE folder,
  echo  for example C:\StockSystemBridge\, then double-click this again.
  pause
  exit /b 1
)

REM --- 1. Find the Doo Prime MT5 terminal -----------------------------------
set "TERM="
for %%P in (
  "C:\Program Files\Doo Prime MT5\terminal64.exe"
  "C:\Program Files (x86)\Doo Prime MT5\terminal64.exe"
  "C:\Program Files\MetaTrader 5\terminal64.exe"
  "C:\Program Files (x86)\MetaTrader 5\terminal64.exe"
) do if exist %%P if not defined TERM set "TERM=%%~P"

if not defined TERM (
  echo  I cannot find MT5 on this laptop.
  echo  Open Doo Prime MT5 once, then double-click this again.
  pause
  exit /b 1
)
echo  Found MT5: %TERM%

REM --- 2. Python + MetaTrader5 + requests ------------------------------------
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  echo  Python is not on this laptop.
  echo  Install Python from python.org, tick "Add python.exe to PATH",
  echo  then double-click this again.
  pause
  exit /b 1
)
echo  Found Python.
%PY% -c "import MetaTrader5, requests" >nul 2>nul
if errorlevel 1 (
  echo  Installing what the bridge needs, please wait...
  %PY% -m pip install --quiet MetaTrader5 requests
  %PY% -c "import MetaTrader5, requests" >nul 2>nul
  if errorlevel 1 (
    echo  That install did not work. Check your internet, then
    echo  double-click this again.
    pause
    exit /b 1
  )
)
echo  Bridge needs are installed.

REM pythonw.exe (no black window) lives next to python.exe - take the
REM first python on PATH whose folder really has a pythonw.exe
REM (the WindowsApps shim folder has none).
set "PYW="
for /f "delims=" %%P in ('where python') do if not defined PYW if exist "%%~dpPpythonw.exe" set "PYW=%%~dpPpythonw.exe"
if not defined PYW set "PYW=pythonw.exe"

REM --- 3. GitHub token, if there is one --------------------------------------
REM The dashboard can only see MT5 if the bridge can send its data to
REM GitHub, and GitHub needs a token for that. Use one if it is already
REM saved on this laptop, or if a file called github_token.txt sits
REM next to this installer. If there is none, the bridge still runs
REM on this laptop - the note at the end says what to do then.
set "HAVETOKEN=0"
if defined GITHUB_TOKEN set "HAVETOKEN=1"
if "%HAVETOKEN%"=="0" if exist "%HERE%github_token.txt" (
  set /p GITHUB_TOKEN=<"%HERE%github_token.txt"
  if defined GITHUB_TOKEN (
    setx GITHUB_TOKEN "%GITHUB_TOKEN%" >nul 2>nul
    set "HAVETOKEN=1"
  )
)
if "%HAVETOKEN%"=="1" (
  echo  GitHub token found - the dashboard will be able to see MT5.
) else (
  echo  No GitHub token saved on this laptop yet - see the note at the end.
)

REM --- 4. Make the bridge start by itself on every login ----------------------
REM A Run entry in the registry: it shows up in Task Manager ^> Startup
REM apps, and can be turned off there. pythonw.exe = hidden, no black
REM window, no .bat. Written as a .reg file so the quotes survive.
set "PYW_ESC=%PYW:\=\\%"
set "HERE_ESC=%HERE:\=\\%"
set "TERM_ESC=%TERM:\=\\%"
set "RUNVAL=\"%PYW_ESC%\" \"%HERE_ESC%mt5_bridge.py\" --terminal \"%TERM_ESC%\" --interval 30"
set "REGFILE=%TEMP%\mt5_bridge_autostart.reg"
> "%REGFILE%" echo Windows Registry Editor Version 5.00
>>"%REGFILE%" echo.
>>"%REGFILE%" echo [HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run]
>>"%REGFILE%" echo "StockSystemMT5Bridge"="%RUNVAL%"
reg import "%REGFILE%" >nul 2>nul
set "REGERR=%ERRORLEVEL%"
del "%REGFILE%" >nul 2>nul
if "%REGERR%"=="1" (
  echo  I could not set the auto-start. Try right-clicking this file
  echo  and choosing "Run as administrator", then double-click again.
  pause
  exit /b 1
)
echo  Auto-start set - the bridge will start every time you log in.

REM --- 5. Start MT5 now if it is not running ----------------------------------
tasklist /FI "IMAGENAME eq terminal64.exe" 2>nul | find /I "terminal64.exe" >nul
if errorlevel 1 (
  echo  Starting MT5, please wait...
  start "" "%TERM%"
  timeout /t 20 /nobreak >nul
) else (
  echo  MT5 is already running.
)

REM --- 6. Start the bridge right now, in the background -----------------------
echo  Starting the bridge now...
start "" /d "%HERE%" "%PYW%" "%HERE%mt5_bridge.py" --terminal "%TERM%" --interval 30
timeout /t 10 /nobreak >nul
if exist "%HERE%data\mt5_bridge_heartbeat.json" (
  echo  Bridge is running - it has written its first heartbeat.
) else (
  echo  Bridge started - give it a minute, then check the dashboard.
)

REM --- 7. Done -----------------------------------------------------------------
echo.
if "%HAVETOKEN%"=="0" (
  echo  One more thing: the dashboard can only show MT5 OPEN if the
  echo  bridge can send its data to GitHub, and that needs a GitHub
  echo  token saved once on this laptop. If the dashboard still says
  echo  NOT DETECTED after you reboot Streamlit, tell Marlowe and
  echo  he will walk you through that one-time token step.
  echo.
)
echo  Done - MT5 bridge will start every time you log in.
echo  You never need to open this again.
echo  Reboot Streamlit to see MT5 OPEN.
echo.
pause
exit /b 0
