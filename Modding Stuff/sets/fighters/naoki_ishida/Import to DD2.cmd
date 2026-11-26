@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" naoki_ishida
exit /b %errorlevel%
