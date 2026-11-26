@echo off
setlocal
if "%~1"=="" goto usage
set "KEY=%~1"
set "ROOT=%~dp0..\..\.."
for %%I in ("%ROOT%") do set "ROOT=%%~fI"
set "WORK=%ROOT%\Modding Stuff"
set "FOLDER=%WORK%\sets\fighters\%KEY%"
if not exist "%FOLDER%\fighter.json" goto missing
where py >nul 2>nul
if errorlevel 1 goto nopypy
pushd "%ROOT%"
py -3 -E -X utf8 "%WORK%\tools\mod_pipeline\make_custom_fighter.py" "%KEY%"
if errorlevel 1 goto failed
py -3 -E -X utf8 "%WORK%\tools\mod_pipeline\make_cpu_plate.py"
if errorlevel 1 goto failed
py -3 -E -X utf8 "%WORK%\tools\mod_pipeline\quick_install.py" --changed fighters
if errorlevel 1 goto failed
echo.
echo Imported %KEY% into DD2 slot 57. Only one slot-57 package can be active.
pause
popd
exit /b 0
:usage
echo Usage: import_fighter.cmd CHARACTER_FOLDER
exit /b 2
:missing
echo Fighter package not found: %FOLDER%
exit /b 2
:nopypy
echo Python launcher "py" not found. Install Python 3 with launcher and Pillow.
exit /b 2
:failed
echo Import failed. Review output above. Game must be closed and Fighters mod enabled.
pause
popd
exit /b 1
