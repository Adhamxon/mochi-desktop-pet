# Desktop Pet Agent & Automation Skills

This directory documents reusable workflows and capabilities for maintaining and extending **Mochi Desktop Pet**.

## 1. Appearance & Icon Customization Skill
- **Trigger:** Changing character species (`mochi_original`, `bunny`, `cat`, `bear`, `fox`, `frog`), superellipse shape (`model_n`), color theme, accessories, or window/tray icons.
- **Implementation:** `make_app_icon()` generates a crisp transparent `QIcon` matching the current character appearance and applies it to `QApplication`, `MochiSettingsDialog`, and `QSystemTrayIcon`.

## 2. Drag & Right-Click Hold Chomp Skill
- **Trigger:** User drags a file/item (`left button held` + cursor movement `>= 16px` over `>= 0.14s`) or holds right-click (`>= 1.0s`).
- **Implementation:** Switches to `hungry_file` state, plays `chomp.wav` periodically, approaches the cursor smoothly, and transitions to `approval` upon release.

## 3. Multi-Language UI Localization Skill
- **Trigger:** Switching UI language between `en` (default), `uz`, and `ru`.
- **Implementation:** `TRANSLATIONS` dictionary provides strictly single-language strings across settings tabs, menus, guides, and about sections.

## 4. Windows EXE, Installer & GitHub Release Skill
- **Trigger:** Building a standalone `.exe`, preparing a Windows installer, or publishing to GitHub.
- **Implementation:** Uses `requirements.txt`, `.gitignore`, `LICENSE`, `run_mochi.bat`, `build_exe.bat`, `build_installer.bat`, and `installer.iss`.
