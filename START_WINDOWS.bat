@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv
  if errorlevel 1 goto failed
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe webapp.py
exit /b %errorlevel%
:failed
echo Setup failed. Verify Python is installed and pip can access package downloads. Open demo.html for the offline snapshot.
pause
