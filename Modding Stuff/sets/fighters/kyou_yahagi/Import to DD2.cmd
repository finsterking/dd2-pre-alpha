@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kyou_yahagi
exit /b %errorlevel%
