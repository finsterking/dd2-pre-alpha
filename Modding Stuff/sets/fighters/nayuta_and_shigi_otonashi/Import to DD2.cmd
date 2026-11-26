@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" nayuta_and_shigi_otonashi
exit /b %errorlevel%
