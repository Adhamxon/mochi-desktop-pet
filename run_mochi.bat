@echo off
cd /d "%~dp0"

where pythonw >nul 2>nul
if %errorlevel%==0 (
    pythonw -c "import PyQt6" >nul 2>nul || python -m pip install -r requirements.txt
    start "" pythonw mochi_pet.py
    exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
    python -c "import PyQt6" >nul 2>nul || python -m pip install -r requirements.txt
    start "" pythonw mochi_pet.py 2>nul || start "" python mochi_pet.py
    exit /b 0
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -c "import PyQt6" >nul 2>nul || py -3 -m pip install -r requirements.txt
    start "" pyw -3 mochi_pet.py 2>nul || start "" py -3 mochi_pet.py
    exit /b 0
)

echo Python 3 was not found in PATH. Please install Python 3.10+ from python.org and check "Add Python to PATH".
pause
