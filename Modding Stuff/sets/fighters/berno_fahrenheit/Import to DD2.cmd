@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" berno_fahrenheit
exit /b %errorlevel%
