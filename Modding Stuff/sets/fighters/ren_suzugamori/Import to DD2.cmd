@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" ren_suzugamori
exit /b %errorlevel%
