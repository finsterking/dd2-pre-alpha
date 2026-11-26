@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0modloader\Launch-Set-Mods.ps1"
if errorlevel 1 pause
