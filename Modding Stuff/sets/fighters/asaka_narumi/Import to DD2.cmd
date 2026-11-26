@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" asaka_narumi
exit /b %errorlevel%
