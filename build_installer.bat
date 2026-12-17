@echo off
cd /d "%~dp0"

if not exist "dist\MochiDesktopPet.exe" (
    echo dist\MochiDesktopPet.exe not found. Building EXE first...
    call build_exe.bat
)

if not exist "dist\MochiDesktopPet.exe" (
    echo Cannot create installer because MochiDesktopPet.exe was not built.
    pause
    exit /b 1
)

if not exist "installer_out" mkdir "installer_out"
copy /Y "dist\MochiDesktopPet.exe" "installer_out\MochiDesktopPet.exe" >nul
copy /Y "README.md" "installer_out\README.md" >nul
copy /Y "LICENSE" "installer_out\LICENSE" >nul
if not exist "installer_out\sounds" mkdir "installer_out\sounds"
xcopy /E /Y /I "sounds" "installer_out\sounds" >nul

where iscc >nul 2>nul
if %errorlevel%==0 (
    echo Inno Setup compiler found. Compiling MochiDesktopPet_Setup.exe...
    iscc installer.iss
    echo Installer build complete!
) else (
    echo Portable release package prepared in installer_out\MochiDesktopPet.exe.
    echo Tip: Install Inno Setup and run "iscc installer.iss" to generate a setup wizard .exe.
)
pause
