@echo off
setlocal
cd /d "%~dp0"
echo POTATO OS dependency installer
where node >nul 2>nul
if errorlevel 1 (echo Install Node.js 22 or newer first.&pause&exit /b 1)
node --version
npm --version
call npm install
if errorlevel 1 (echo Install failed.&pause&exit /b 1)
echo Done.
pause
