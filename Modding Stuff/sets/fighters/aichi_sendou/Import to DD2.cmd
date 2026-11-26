@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" aichi_sendou
exit /b %errorlevel%
