# 🥔 POTATO OS

A friendly potato-style Windows desktop shell built with Electron.

## Features

- Custom desktop, Start menu and taskbar.
- Local username/password accounts. Passwords use salted scrypt hashes.
- AI chat through your own Gemini or OpenRouter API key.
- Continuous voice chat: speech input and spoken AI replies.
- File manager scoped to one folder that you explicitly choose.
- Approved app launcher: Chrome, Edge, Notepad, Calculator, File Explorer, Paint and Task Manager.
- Windows shortcuts for Sound, Display, Network/Wi-Fi, Bluetooth, Notifications, Personalization, Windows Update and System.
- PC lock shortcut and desktop reminders.

## Windows setup

1. Install Node.js 22 or newer.
2. Download/clone this repository.
3. Run `INSTALL_DEPENDENCIES.bat`.
4. Run `RUN_POTATO_OS.bat`.

To build Windows installer and portable EXE, run `BUILD_WINDOWS_EXE.bat`. Outputs go in `release/`. GitHub Actions also builds Windows artifacts on pushes to `main`.

## AI setup

Open Settings in POTATO OS, choose Gemini or OpenRouter, add a model ID and your own API key. The key is encrypted with Electron safeStorage on this computer. No API key is bundled.

## PC control safety

POTATO OS is a desktop shell, not a replacement for Windows. It does not provide unrestricted computer access. The assistant can launch only the fixed app allowlist, open fixed Windows Settings pages and request PC lock. Each action requires confirmation. It never executes arbitrary CMD, PowerShell, scripts or AI-generated shell commands.

The file manager is restricted to the folder you choose and has no delete action in this version. Reminders trigger while the app is running. Microphone input depends on OS permissions and Chromium speech-recognition support.

## Authentication status

This repository version includes local accounts. Google OAuth login is not configured yet.
