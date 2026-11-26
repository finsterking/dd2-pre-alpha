@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" toshiki_kai
exit /b %errorlevel%
