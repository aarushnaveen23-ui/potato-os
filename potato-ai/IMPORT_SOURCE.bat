@echo off
setlocal
title Import Potato AI source into potato-os
set "APP_DIR=%~dp0"
for %%I in ("%APP_DIR%..") do set "REPO_DIR=%%~fI"
set "ZIP_FILE=%APP_DIR%Potato-AI-source.zip"

echo.
echo POTATO AI - GITHUB SOURCE IMPORT
echo --------------------------------
if not exist "%REPO_DIR%\.git" (
  echo ERROR: This folder is not inside a Git clone of potato-os.
  echo Clone https://github.com/aarushnaveen23-ui/potato-os first.
  pause
  exit /b 1
)
if not exist "%ZIP_FILE%" (
  echo ERROR: Missing "%ZIP_FILE%"
  echo Copy potato-ai-import.zip from the ChatGPT conversation into this folder
  echo and rename it to Potato-AI-source.zip.
  pause
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 (
  echo ERROR: Git for Windows is not installed or not on PATH.
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop'; $tmp=Join-Path $env:TEMP ('potato-ai-import-'+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $tmp | Out-Null; try { Expand-Archive -LiteralPath '%ZIP_FILE%' -DestinationPath $tmp -Force; $src=Join-Path $tmp 'potato-ai'; if (-not (Test-Path $src)) { throw 'The archive does not contain the expected potato-ai folder.' }; & robocopy $src '%APP_DIR%' /E /NFL /NDL /NJH /NJS /NP; if ($LASTEXITCODE -ge 8) { throw 'File copy failed.' } } finally { Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }"
if errorlevel 1 (
  echo ERROR: Could not extract the source archive.
  pause
  exit /b 1
)

git -C "%REPO_DIR%" add potato-ai
git -C "%REPO_DIR%" commit -m "Import complete Potato AI source"
if errorlevel 1 (
  echo Commit failed. Check Git status and user configuration.
  pause
  exit /b 1
)
git -C "%REPO_DIR%" push origin main
if errorlevel 1 (
  echo Push failed. Check your GitHub sign-in and try again.
  pause
  exit /b 1
)

echo.
echo Potato AI source was committed and pushed successfully.
pause
