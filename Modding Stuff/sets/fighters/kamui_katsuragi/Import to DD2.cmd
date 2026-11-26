@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kamui_katsuragi
exit /b %errorlevel%
