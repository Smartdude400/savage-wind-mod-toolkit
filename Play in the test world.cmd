@echo off
rem Starts Savage Wind directly in the test world, with the mods that are switched on and a copy of your save.
cd /d "%~dp0"
title Test world
python modkit\lib\play.py
if errorlevel 1 (echo. & pause & exit /b 1)
timeout /t 6 >nul
