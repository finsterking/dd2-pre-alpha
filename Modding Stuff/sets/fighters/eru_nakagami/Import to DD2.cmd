@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" eru_nakagami
exit /b %errorlevel%
