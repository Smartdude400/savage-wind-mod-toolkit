@echo off
rem Opens Mod Studio: look at your mods and change them.
rem If the new window is missing, or with "Mod Studio.cmd" old, the older one in the browser opens.
cd /d "%~dp0"
if /i "%~1"=="old" goto old
if exist "modkit\studio\Mod Studio.exe" start "" "modkit\studio\Mod Studio.exe" %* & exit /b
:old
start "" pythonw modkit\studio\server.py
