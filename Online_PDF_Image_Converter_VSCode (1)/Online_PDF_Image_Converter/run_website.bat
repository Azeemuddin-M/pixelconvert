@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Verify Python is installed and internet is available.
  pause
  exit /b 1
)
py app.py
pause
