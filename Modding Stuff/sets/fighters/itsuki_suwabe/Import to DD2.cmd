@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" itsuki_suwabe
exit /b %errorlevel%
