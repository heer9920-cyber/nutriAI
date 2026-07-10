@echo off
title NutriAI — Diet Recommendation System
color 0A
cls

echo.
echo  ===========================================================
echo      NutriAI - Healthy Diet Recommendation System
echo  ===========================================================
echo.

:: Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python is not installed or not in PATH.
    echo  Please install Python from https://python.org
    pause
    exit /b 1
)

echo  [1/3] Installing Python dependencies...
echo.
pip install -r backend\requirements.txt --quiet
if errorlevel 1 (
    echo  [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo  [OK] Dependencies installed.
echo.

echo  [2/3] Starting Flask backend server...
echo        (This will load ML models - may take 30-60 seconds)
echo.
start "NutriAI Backend" cmd /k "python backend\app.py"

echo  [3/3] Waiting for server to initialise...
timeout /t 5 /nobreak > nul
echo.

echo  Opening NutriAI in your browser...
start "" "http://localhost:5000"

echo.
echo  ===========================================================
echo   NutriAI Web Application: http://localhost:5000
echo.
echo   To stop: Close the "NutriAI Backend" terminal window.
echo  ===========================================================
echo.
pause
