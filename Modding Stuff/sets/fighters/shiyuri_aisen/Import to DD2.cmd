@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" shiyuri_aisen
exit /b %errorlevel%
