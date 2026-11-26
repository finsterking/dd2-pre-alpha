@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" shin_nitta_young
exit /b %errorlevel%
