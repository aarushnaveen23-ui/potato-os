# 🥔 POTATO OS

A friendly potato-themed Windows desktop shell built with Electron. This is a desktop application, not a replacement for the Windows kernel or a bootable operating system.

## Source package

Download `POTATO-OS-v0.1.0-source.zip` from this repository, extract it, then run `INSTALL_DEPENDENCIES.bat` and `RUN_POTATO_OS.bat` on Windows 10/11.

## Included in v0.1.0

- Custom desktop, taskbar, Start menu and app windows.
- Local username/password accounts with salted scrypt password hashes.
- Potato AI chat through OpenRouter or Gemini after you provide your own API key in Settings.
- Voice input for a small set of approved commands when speech recognition is supported.
- Allowlisted app launcher for Chrome, Edge, Notepad, Calculator and File Explorer.
- Folder-scoped file manager: browse a folder you choose, search, open items, create folders and text files.
- Local notes and reminders/desktop notifications.
- Windows installer and portable EXE build scripts, plus a GitHub Actions Windows build workflow inside the source archive.

## Important limits

- It does not replace Windows or have unrestricted control over your PC.
- AI cannot execute arbitrary PowerShell, CMD, scripts or terminal commands. PC actions are allowlisted and require confirmation.
- The file manager is restricted to the folder you explicitly choose and has no delete feature in this version.
- AI chat needs your own API key. No API key is bundled.
- Reminders trigger while POTATO OS is running.
- Google sign-in is not active yet; local account login is available. Google sign-in needs a registered OAuth Desktop client and a secure sign-in flow.
- Speech recognition depends on microphone permission and Chromium support.

## Run and build

```powershell
npm install
npm run check
npm start
```

To build Windows installer and portable EXE:

```powershell
npm run dist:win
```

Build outputs are written to `release/`. To activate the included Actions workflow, extract the archive contents into the repository root and commit/push the project files (including `.github/workflows/windows-build.yml`).

## Security

The renderer uses context isolation and does not have Node integration. The preload exposes a narrow IPC API. API keys are encrypted with Electron `safeStorage` on Windows. File paths are checked against the selected folder's real path. Do not commit API keys or other secrets.

## Manual testing still required

Automated parser tests pass, but a real Windows run is still required to verify microphone permissions, installed app availability, provider API keys, reminders and installer output.

## License

MIT. See `LICENSE` inside the source archive.
