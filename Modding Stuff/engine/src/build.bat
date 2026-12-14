@echo off
rem Build dinput8.dll (the engine extension) with the installed Visual Studio C++ tools.
setlocal
set VCVARS=C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat
if not exist "%VCVARS%" set VCVARS=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat
if not exist "%VCVARS%" set VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvars64.bat
call "%VCVARS%" >nul || exit /b 1
cd /d "%~dp0"
cl /nologo /LD /O2 /W4 /MT /GS /Fo:build\ vgdd2_engine.c /link /DEF:dinput8.def /OUT:dinput8.dll /NOLOGO || exit /b 1
echo Built %~dp0dinput8.dll
if "%1"=="test" (
  cl /nologo /O2 /W4 /MT /Fo:build\ selftest.c /link /OUT:build\selftest.exe /NOLOGO || exit /b 1
  build\selftest.exe "%~dp0dinput8.dll" "%~dp0..\backup\VGDD2.exe.orig" "%~dp0build\selftest.log"
)
