@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" maki_nagashiro
exit /b %errorlevel%
