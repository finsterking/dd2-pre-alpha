@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" tatewaki_naito
exit /b %errorlevel%
