@echo off
cd /d "%~dp0"
echo Installing/verifying PyQt6 and PyInstaller...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo Building standalone Windows executable (MochiDesktopPet.exe)...
pyinstaller --noconfirm --clean --onefile --windowed --add-data "sounds;sounds" --name MochiDesktopPet mochi_pet.py

if exist "dist\MochiDesktopPet.exe" (
    echo.
    echo SUCCESS: dist\MochiDesktopPet.exe is ready!
) else (
    echo.
    echo BUILD FAILED: Check the PyInstaller output above.
)
pause
