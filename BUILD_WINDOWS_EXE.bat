@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run INSTALL_DEPENDENCIES.bat first.
  pause
  exit /b 1
)
echo Step 1: Python syntax check...
".venv\Scripts\python.exe" scripts\check_source.py
if errorlevel 1 goto failed
echo Step 2: Unit tests...
".venv\Scripts\python.exe" -m pytest
if errorlevel 1 goto failed
echo Step 3: Building Windows EXE...
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean POTATO_OS.spec
if errorlevel 1 goto failed
echo.
echo Build completed: dist\POTATO-OS.exe
pause
exit /b 0
:failed
echo.
echo Build failed. Fix the errors above before trying again.
pause
exit /b 1
