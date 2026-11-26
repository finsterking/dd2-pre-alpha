@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" katsumi_morikawa
exit /b %errorlevel%
