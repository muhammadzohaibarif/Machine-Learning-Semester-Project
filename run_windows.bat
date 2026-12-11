@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  python -m venv venv
  if errorlevel 1 goto failed
)
echo Installing or checking required packages...
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo.
echo Starting AI Job Matching System...
echo Open http://127.0.0.1:5000/ in your browser.
echo Keep this window open while using the website. Press CTRL+C to stop.
"venv\Scripts\python.exe" -m backend.app
goto end
:failed
echo.
echo Setup failed. Check that Python is installed and internet is available for package installation.
pause
:end
endlocal
