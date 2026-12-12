# 🥔 POTATO OS — Gemini-Powered Windows Desktop AI

POTATO OS is a Python + PySide6 Windows desktop assistant. Its **app-owned agent brain** is implemented in this repository: Python manages conversation memory, context preparation, project and Library workflows, safe command routing, permission checks and desktop actions. **Google Gemini API provides the language reasoning and coding responses.** POTATO OS does not require Ollama or another local model runtime.

## What “own brain” means

- **POTATO's own code:** desktop UI, local conversation history, pins/recent chats, local Library index, project workspaces, command parser, PC-control allowlist, confirmation flow, file tools and agent orchestration.
- **Gemini API:** natural-language reasoning, explanations, code generation and voice transcription.
- This is not a newly trained standalone foundation model inside Python files. A ChatGPT-scale language model cannot be recreated simply by adding more source files. The app-owned brain controls how the model is used and which local tools are available.
- Gemini is a cloud API. Requests need internet access and are subject to the model, account, quota, billing and output-token limits. No genuine unlimited-token guarantee is possible.

## Main features

- ChatGPT-inspired desktop chat interface, searchable chat history, pinned chats and recent chats.
- Gemini-powered general assistant, coding/debugging help and file explanations.
- Voice chat: microphone capture, Gemini transcription/reasoning and local Windows speech output.
- Private Library: index only folders explicitly selected by the user.
- Projects: create Python, Web or empty starter workspaces and open them in POTATO File Manager.
- Local conversation database and project metadata.
- Approved Windows app shortcuts and Settings pages, with confirmation for PC actions.
- Selected-workspace File Manager, reminders and local account login.

## Gemini setup

1. Install Python 3.13 (64-bit) on Windows 10/11.
2. Download or clone this repository.
3. Run INSTALL_DEPENDENCIES.bat.
4. Run RUN_POTATO_OS.bat and create a local POTATO account.
5. Open **Settings**, paste your Gemini API key into the password field, choose a model ID available to your Google AI Studio project, and press **Test Gemini connection**.
6. Press **Save API settings**. The key is stored through the Windows Credential Vault.

**Never paste an API key into chat, GitHub, screenshots, README files or Python source.** If a key has already been shared in a chat or committed to a repository, revoke it and create a replacement.

## Local files and privacy

- POTATO does not scan the entire PC automatically.
- Add a folder to Private Library or select a workspace yourself.
- The Library index and chat database stay on the PC.
- When a message matches Library excerpts, POTATO asks before sending those excerpts to Google Gemini.
- “Ask POTATO about this file” also asks before sending the selected file's text to Gemini.
- A user-approved excerpt is transmitted to Google's Gemini service to generate that answer. Do not approve sensitive files unless you are comfortable sharing their contents with that service.

## PC controls

POTATO uses a local Python allowlist for supported app launches and Windows Settings shortcuts. Sensitive actions require confirmation. The File Manager stays inside the folder selected by the user. Arbitrary CMD/PowerShell execution, automatic whole-PC scanning, destructive file operations and silent system changes are not enabled.

## Build the Windows EXE

Run BUILD_WINDOWS_EXE.bat. It runs syntax checks, pytest and PyInstaller. GitHub Actions also runs the checks and publishes a Windows EXE artifact when the workflow succeeds.

## Project structure

- brain/ — Gemini client, app-owned agent orchestration and prompts.
- core/ — app configuration, paths and runtime.
- data/ — SQLite database, conversations and settings.
- hands/ — safe PC actions, File Manager and notifications.
- memory/ — local conversation memory.
- models/ — desktop command models and parser.
- persona/ — POTATO behavior and response guidance.
- safety/ — allowlists, confirmations, sanitization and audit.
- services/ — login, credentials, local Library and Projects.
- ui/ — PySide6 desktop interface, chat and workspace panels.
- voice/ — microphone capture and local speech output.
- tests/ — automated checks.

## Manual checks

~~~powershell
.\.venv\Scripts\python.exe scripts\doctor.py
.\.venv\Scripts\python.exe scripts\check_source.py
.\.venv\Scripts\python.exe -m pytest
~~~
