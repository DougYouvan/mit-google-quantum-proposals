@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python environment...
    py -3 -m venv .venv
    if errorlevel 1 (
        echo Python 3 was not found. Install it from python.org and rerun this file.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Opening the Miró Bézier Doodle generator...
python miro_doodle.py --interactive

if errorlevel 1 (
    echo.
    echo The program ended with an error.
    pause
)
