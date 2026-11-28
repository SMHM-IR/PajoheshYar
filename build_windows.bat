@echo off
setlocal
cd /d "%~dp0"

echo [1/3] Installing application dependencies...
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto :error
py -3 -m pip install --upgrade pyinstaller
if errorlevel 1 goto :error

echo.
echo [2/3] Building the Windows application...
py -3 -m PyInstaller --noconfirm --clean --windowed --onedir --name PajoheshYar --icon "assets\icon.ico" --add-data "assets;assets" main.py
if errorlevel 1 goto :error

echo.
echo Application build completed:
echo   dist\PajoheshYar\PajoheshYar.exe

echo.
echo [3/3] Looking for Inno Setup to create the installer...
set "ISCC_PATH=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not exist "%ISCC_PATH%" set "ISCC_PATH=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if not exist "%ISCC_PATH%" set "ISCC_PATH=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC_PATH%" set "ISCC_PATH=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"

if exist "%ISCC_PATH%" (
    "%ISCC_PATH%" "installer\PajoheshYar.iss"
    if errorlevel 1 goto :error
    echo.
    echo Installer created in:
    echo   installer_output\PajoheshYar-Setup-1.0.0.exe
) else (
    echo Inno Setup was not found. The portable application is ready,
    echo but the installer was not created.
    echo Install Inno Setup 7, then run this file again:
    echo https://jrsoftware.org/isdl.php
)

echo.
echo Build process finished.
pause
exit /b 0

:error
echo.
echo Build failed. Read the error messages above.
pause
exit /b 1
