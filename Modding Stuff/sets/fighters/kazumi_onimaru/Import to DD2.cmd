@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kazumi_onimaru
exit /b %errorlevel%
