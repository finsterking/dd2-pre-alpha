@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" taishi_miwa
exit /b %errorlevel%
