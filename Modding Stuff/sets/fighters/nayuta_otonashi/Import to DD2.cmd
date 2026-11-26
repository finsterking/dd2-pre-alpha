@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" nayuta_otonashi
exit /b %errorlevel%
