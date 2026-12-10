# 🥔 POTATO OS — Python Desktop Assistant

POTATO OS is a Python-first desktop companion for Windows. It has a custom potato-themed desktop window and in-app taskbar, local login, Gemini chat, continuous voice capture, an allowlisted PC controls panel, a selected-folder file manager, and smart reminders.

## What is included

- **Python desktop UI:** PySide6 home screen, custom desktop cards, navigation and taskbar.
- **Gemini-only AI:** text chat and audio transcription use the Google Gemini API. There is no OpenRouter, DeepSeek or other AI-provider integration. The default model is `gemini-3.5-flash-lite`.
- **Voice chat:** microphone audio is captured locally, speech segments are transcribed by Gemini, and replies are spoken by the local Windows speech engine.
- **PC Controls:** launch the fixed allowlist (Notepad, Calculator, Explorer, Paint, Task Manager, Chrome and Edge), open fixed Windows Settings pages, and lock the PC. Every PC action asks for confirmation.
- **AI File Manager:** select a workspace folder, browse it, create folders and text files, preview supported text, open files with their normal Windows app, and ask Gemini about a selected text file.
- **Local login:** accounts are stored in SQLite. Passwords use salted PBKDF2-HMAC-SHA256 hashes and failed attempts trigger a temporary lockout.
- **Secure key storage:** the Gemini API key is saved through the operating-system credential vault using Python keyring. The key is not part of the code, SQLite preferences, or GitHub repository.
- **Smart reminders:** reminders are saved locally and displayed through Windows system-tray notifications while POTATO OS is running.
- **Diagnostics and tests:** scripts for dependency checks and unit tests for login, command parsing, safety policy, database persistence, file scope and Gemini client validation.
- **EXE build:** PyInstaller creates a Windows executable. GitHub Actions runs tests and builds an EXE artifact.

## Windows setup

Recommended: Windows 10/11 and Python 3.13 (64-bit).

1. Clone or download this repository as source code.
2. Run `INSTALL_DEPENDENCIES.bat`.
3. Run `RUN_POTATO_OS.bat`.
4. On first launch, create a local username and password.
5. Open **Settings**, paste your Gemini API key, keep the default model or enter another supported Gemini model ID, then choose **Save key and model**.
6. Use **Test Gemini connection** to verify the key.

The installer script creates a project-local `.venv`. It does not change your system Python installation.

## Build the Windows EXE

Run `BUILD_WINDOWS_EXE.bat`. It performs a Python syntax check, runs pytest, and builds the executable.

Expected output: `dist\POTATO-OS.exe`.

A Windows build also runs automatically on pushes to `main`. The generated EXE is available in the GitHub Actions run's Artifacts section.

## Voice setup

Connect a microphone and allow microphone access in Windows Settings. Select the correct default input device in Windows. Start Voice Chat and speak naturally; pause briefly when you finish a sentence. Audio is sent to Gemini for transcription and the reply is spoken locally. If the microphone device is unavailable, normal text chat remains available.

## Computer-control safety

POTATO OS is a desktop assistant, not a replacement for Windows. Its PC actions use a fixed allowlist. It does not execute arbitrary CMD, PowerShell, Python, shell scripts, AI-generated commands, or commands typed by a user. It does not bypass Windows permissions. PC actions are shown for confirmation before execution.

The file manager only operates inside the folder you explicitly choose. It does not delete files or recursively execute them. Gemini receives the contents of a selected text file only when you explicitly choose **Ask Gemini about file**.

## Login and privacy

Local login protects the POTATO OS profile on this computer; it does not replace your Windows account password or encrypt your entire Windows profile. Password hashes and conversation records are stored in the local app database. The Gemini API key is stored separately in the operating-system credential vault. Never commit API keys, local databases, screenshots containing secrets, or your `.venv`.

This version has local username/password login. Google OAuth login is not configured.

## Project structure

- `brain/` — Gemini API client, prompts, assistant logic and context building.
- `core/` — application configuration, paths, logging and runtime.
- `data/` — SQLite database, repositories, settings and backup helpers.
- `hands/` — safe PC actions, Windows settings, file manager and notifications.
- `memory/` — local chat history and preferences.
- `models/` — typed models and command parsing.
- `perception/` — non-sensitive system status.
- `persona/` — Potato personality and language rules.
- `safety/` — action allowlist, confirmations, sanitization and audit.
- `services/` — login, credentials, reminders and monitoring.
- `voice/` — microphone capture, WAV validation and local speech output.
- `ui/` — PySide6 desktop, login and feature panels.
- `tests/` — automated tests.

## Run checks manually

```powershell
.\.venv\Scripts\python.exe scripts\doctor.py
.\.venv\Scripts\python.exe scripts\check_source.py
.\.venv\Scripts\python.exe -m pytest
```
