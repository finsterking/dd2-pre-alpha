@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kouji_ibuki
exit /b %errorlevel%
