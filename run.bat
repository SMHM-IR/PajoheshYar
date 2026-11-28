@echo off
setlocal
cd /d "%~dp0"

echo Checking Persian text dependencies...
python -c "import arabic_reshaper; from bidi.algorithm import get_display" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo Could not install dependencies. Check your internet connection and Python installation.
        pause
        exit /b 1
    )
)

echo Starting ResearchYar...
python main.py
if errorlevel 1 (
    echo.
    echo The application exited with an error.
    pause
)
endlocal
