@echo off
title Universal AI Terminal Agent
echo ============================================
echo   Universal AI Terminal Agent Launcher
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not added to PATH.
    echo Please install Python from https://python.org
    pause
    exit /b
)

echo [1/2] Installing/updating dependencies...
pip install -r requirements.txt --quiet

echo [2/2] Starting Universal AI Agent...
echo.
python agent.py

echo.
pause
