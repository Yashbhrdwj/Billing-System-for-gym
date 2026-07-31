@echo off
REM ============================================================
REM  Gym Billing System — Quick Launch (Windows)
REM  Double-click this file to start the app.
REM  Then open http://localhost:5000 in your browser.
REM ============================================================

echo.
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found.
    echo Download from https://www.python.org/downloads/
    echo During install, tick "Add python.exe to PATH"
    pause
    exit /b 1
)

echo.
echo Installing / checking dependencies...
cd /d "%~dp0.."
python -m pip install -r requirements.txt --quiet

echo.
echo Starting Gym Billing System...
echo Open in browser: http://localhost:5000
echo Login: admin / admin123
echo.
echo Press Ctrl+C in this window to stop the app.
echo.

cd app
python app.py

pause
