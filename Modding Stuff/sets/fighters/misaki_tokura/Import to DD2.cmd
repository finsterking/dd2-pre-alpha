@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" misaki_tokura
exit /b %errorlevel%
