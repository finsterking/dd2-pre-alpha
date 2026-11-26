@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" mamoru_anjou
exit /b %errorlevel%
