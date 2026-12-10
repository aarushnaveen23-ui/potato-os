@echo off
setlocal
cd /d "%~dp0"
if not exist "node_modules\electron-builder" (echo Run INSTALL_DEPENDENCIES.bat first.&pause&exit /b 1)
call npm run verify
if errorlevel 1 (echo Checks failed.&pause&exit /b 1)
call npm run dist:win
if errorlevel 1 (echo EXE build failed.&pause&exit /b 1)
echo See the release folder.
pause
