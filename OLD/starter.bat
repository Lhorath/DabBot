@echo off
title DabBot - Russ T. Edition (Rev 23)
color 0a

echo ======================================================
echo    STARTING DABBOT (Rev 23)
echo ======================================================
echo.

echo [1/3] Checking file integrity...
if not exist "bot.py" (
    color 0c
    echo [ERROR] bot.py is missing!
    pause
    exit
)
if not exist ".env" (
    echo [WARNING] .env file not found!
)
if not exist "persona.txt" (
    echo [WARNING] persona.txt not found!
)

echo.
echo [2/3] Launching Python...
echo ------------------------------------------------------
python bot.py
echo ------------------------------------------------------

echo.
echo [3/3] PROCESS TERMINATED.
echo Check log.txt for errors.
echo.
pause