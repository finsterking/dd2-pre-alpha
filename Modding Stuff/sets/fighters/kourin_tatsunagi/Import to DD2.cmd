@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kourin_tatsunagi
exit /b %errorlevel%
