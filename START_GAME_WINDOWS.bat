@echo off
setlocal
cd /d "%~dp0"
py -3.12 --version >nul 2>&1
if errorlevel 1 (
 echo Python 3.12 was not found. Install Python 3.12 with the Python launcher, then try again.
 echo Send a screenshot of this message if you need help.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv
 if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" main.py --ui
if errorlevel 1 goto failed
exit /b 0
:failed
echo.
echo Something failed. Keep this window open and send a screenshot of the error.
pause
exit /b 1
