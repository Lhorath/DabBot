@echo off
title DabBot - Russ T. Edition
color 0a

:: ======================================================
:: DABBOT LAUNCHER
:: Revision is defined in VERSION (shown after Python starts).
:: ======================================================
:: This script checks for critical files and launches
:: the main Python bot logic.
:: ======================================================

echo.
echo [1/3] Performing System Checks...
echo ------------------------------------------------------

:: 1. Verify Main Script
if not exist "bot.py" (
    color 0c
    echo [CRITICAL ERROR] 'bot.py' is missing!
    echo Please ensure you have installed the DabBot release files correctly.
    pause
    exit
)

:: 2. Verify Configuration
if not exist ".env" (
    color 0e
    echo [WARNING] '.env' file is missing.
    echo The bot will crash if it cannot find your API Keys.
    echo.
) else (
    echo   [OK] Configuration found.
)

:: 3. Verify Dependencies File (Optional Check)
if not exist "requirements.txt" (
    echo [WARNING] 'requirements.txt' is missing.
)

if exist "VERSION" (
    set /p DABBOT_REV=<VERSION
    echo   [OK] VERSION file: Revision %DABBOT_REV%
)

echo.
echo [2/3] Awakening the Artificer...
echo ------------------------------------------------------
echo.

:: ======================================================
:: LAUNCH COMMAND
:: ======================================================
python bot.py

:: ======================================================
:: EXIT HANDLING
:: ======================================================
echo.
echo ------------------------------------------------------
echo [3/3] PROCESS TERMINATED
echo.
echo If the bot crashed immediately:
echo  1. Check 'log.txt' for error details.
echo  2. Ensure you ran 'installer.py' first.
echo  3. Check if your API Quota is exceeded.
echo.
pause
