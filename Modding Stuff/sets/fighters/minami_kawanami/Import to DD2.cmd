@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" minami_kawanami
exit /b %errorlevel%
