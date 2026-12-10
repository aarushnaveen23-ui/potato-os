@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title POTATO OS - Python Setup
echo ========================================
echo           POTATO OS - SETUP
echo ========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher was not found.
  echo Install Python 3.13 64-bit and select the Python Launcher option.
  pause
  exit /b 1
)
py -3.13 --version
if errorlevel 1 (
  echo Python 3.13 was not found. Install Python 3.13 64-bit first.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating project virtual environment...
  py -3.13 -m venv .venv
  if errorlevel 1 goto failed
)
echo Updating pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failed
echo Installing POTATO OS packages...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo.
echo Setup completed. Next run RUN_POTATO_OS.bat
pause
exit /b 0
:failed
echo.
echo Setup failed. Check the error above and your internet connection.
pause
exit /b 1
