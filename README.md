# Mochi Desktop Pet (Windows)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](#license)

> **A calm, customizable, and interactive desktop companion for Windows** — featuring soft superellipse geometry, multiple animal models, smart cursor dodging, file-drag chasing, active-window reactions, multi-monitor roaming, and standalone `.exe` / installer build scripts.

---

## Visual Overview & Architecture

```text
+-----------------------------------------------------------------------+
|                         Mochi Desktop Pet                             |
+-----------------------------------------------------------------------+
|  [Appearance & Icon Engine]   ->  Superellipse body + Ears/Tail + Hat |
|                               ->  Dynamic QIcon (App, Settings, Tray) |
|  [Behavior & Input Engine]    ->  Smart Dodge + Multi-Monitor Roam    |
|                               ->  Drag Chomp (>=16px) & RMB Hold (>1s)|
|  [Context & Emotion Engine]   ->  Active Window & Typing/Scroll Moods |
|                               ->  Custom Emotion Motifs + WAV Audio   |
+-----------------------------------------------------------------------+
```

### Visual Preview (Character & UI States)

| Character & Shape Models | Interactive States & Motifs | Settings & Localization |
| :---: | :---: | :---: |
| *Mochi Original*, *Bunny*, *Kitty*, *Teddy Bear*, *Fox*, and *Froggy* with adjustable superellipse `model_n`, tint color, size, opacity, and 10+ accessories. | *Smart Dodge* away from cursor during work, *File Drag Chomp* (`hungry_file` -> `approval`), *Scroll Dizzy*, and custom emotion motifs. | Clean Win11-styled settings dialog with **English** (default), **Uzbek**, and **Russian** UI modes, plus Windows startup integration. |

*(Tip: Once you upload your repository to GitHub, you can also add screenshots under `assets/` and link them here using `![Screenshot](assets/preview.png)`.)*

---

## Key Features

- **6 Character Models & Custom Body Geometry:** Switch between **Mochi Original**, **Bunny**, **Kitty**, **Teddy Bear**, **Fox**, and **Froggy**, fine-tune superellipse curvature (`model_n`), pick preset or custom colors, adjust size/opacity, and equip accessories (`crown`, `beanie`, `santa_hat`, `party_hat`, `witch_hat`, `sunglasses`, `glasses`, `scarf`, `pumpkin`, `bee`).
- **Synchronized Window & Tray Icon:** Automatically generates a transparent icon matching your active character model, tint color, body shape, and accessory across the application window, settings dialog, and system tray.
- **Smart Dodge & Multi-Monitor Roaming:** Moves smoothly to a safe corner when your cursor enters its dodge radius during active work, roams across multiple monitors, and returns to free roaming after idle timeout.
- **File Drag Chomp & Right-Click Hold:**
  - **Left-button drag** (`>= 16px` movement over `>= 0.14s`) makes the pet open its mouth (`hungry_file`), play `chomp.wav`, and chase the dragged item until released (`approval`).
  - **Right-button hold** (`> 1.0s` outside the context menu) also triggers `hungry_file` chasing and transitions to `approval` upon release.
- **Active App & Emotion Reactions:** Detects foreground window context and typing/scrolling activity to cycle through work, watching, thinking, curious, dancing, and celebratory states with dedicated emotion motifs and sound effects.
- **Pure Single-Language UI (`en`, `uz`, `ru`):** Defaults to **English (`en`)** and switches cleanly between English, Uzbek, and Russian without mixed labels.

---

## Project Structure

```text
mochi_desktop_pet_v7/
├── mochi_pet.py          # Main PyQt6 desktop pet, renderer, behavior & settings UI
├── run_mochi.bat         # Quick launcher script for Windows
├── build_exe.bat         # Builds standalone dist/MochiDesktopPet.exe via PyInstaller
├── build_installer.bat   # Prepares release bundle & compiles Windows installer via Inno Setup
├── installer.iss         # Inno Setup script for MochiDesktopPet_Setup_v7.exe
├── requirements.txt      # Python dependencies (PyQt6, PyInstaller)
├── .gitignore            # Git ignore rules for build/cache/local config files
├── LICENSE               # MIT License
├── skills/
│   └── SKILLS.md         # Reusable feature & packaging workflows
└── sounds/               # 20 soft sound effects (.wav)
```

---

## Quick Start (Run from Source)

1. **Clone or extract the project** into a folder on Windows.
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Start Mochi Desktop Pet:**
   ```bash
   python mochi_pet.py
   ```
   Or simply double-click **`run_mochi.bat`**.

---

## Build Standalone `.exe` & Windows Installer

### 1. Standalone Executable (`MochiDesktopPet.exe`)
Double-click **`build_exe.bat`** (or run from Command Prompt):
```bat
build_exe.bat
```
This installs/verifies dependencies and bundles `mochi_pet.py` together with `sounds/` into **`dist/MochiDesktopPet.exe`**.

### 2. Windows Installer (`MochiDesktopPet_Setup_v7.exe`)
Double-click **`build_installer.bat`**:
- Builds `dist/MochiDesktopPet.exe` automatically if it does not exist yet.
- Stages release files into `installer_out/`.
- If **Inno Setup** (`iscc.exe`) is installed, it compiles **`MochiDesktopPet_Setup_v7.exe`** using `installer.iss`.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.