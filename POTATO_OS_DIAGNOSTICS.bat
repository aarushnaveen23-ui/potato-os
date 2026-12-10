@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run INSTALL_DEPENDENCIES.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" scripts\doctor.py
pause
