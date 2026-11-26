@echo off
setlocal
call "%~dp0..\..\..\tools\mod_pipeline\import_fighter.cmd" kenji_mitsusada
exit /b %errorlevel%
