# Builds the one DD2 Speed Watcher (exe + attach dll) into Modding Stuff\output\distributables\DD2-Speed-Watcher.
# Runs the clock self-test first. Needs Visual Studio C++ Build Tools.
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$out = [IO.Path]::GetFullPath((Join-Path $src '..\..\output\distributables\DD2-Speed-Watcher'))
$obj = Join-Path $out 'obj'
New-Item -ItemType Directory -Force -Path $obj | Out-Null

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vsRoot = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $vsRoot) { throw 'Visual Studio C++ Build Tools missing.' }
$vcvars = Join-Path $vsRoot 'VC\Auxiliary\Build\vcvars64.bat'
$cl = 'cl.exe /nologo /std:c++20 /EHsc /O2 /MT /W4 /WX /DUNICODE /D_UNICODE'

function Invoke-Cl([string]$cmd, [string]$what) {
    & "$env:SystemRoot\System32\cmd.exe" /d /s /c "call `"$vcvars`" >nul 2>&1 && $cmd"
    if ($LASTEXITCODE -ne 0) { throw "$what failed" }
}

Invoke-Cl "$cl /Fo:`"$obj\\`" /Fe:`"$obj\clock_test.exe`" `"$src\speed_only_clock_test.cpp`" && `"$obj\clock_test.exe`"" 'clock self-test'
Invoke-Cl "$cl /LD /Fo:`"$obj\\`" /Fe:`"$out\dd2_speed_attach.dll`" `"$src\dd2_speed_attach.cpp`" /link /INCREMENTAL:NO user32.lib" 'attach dll'
Invoke-Cl "$cl /Fo:`"$obj\\`" /Fe:`"$out\DD2-Speed-Watcher.exe`" `"$src\dd2_speed_watcher.cpp`" /link /INCREMENTAL:NO user32.lib" 'watcher exe'
Remove-Item -Recurse -Force $obj
Get-ChildItem $out -Filter 'dd2_speed_attach.*' | Where-Object Extension -in '.lib', '.exp' | Remove-Item -Force
Copy-Item (Join-Path $src 'README.txt') $out -Force
Get-ChildItem $out | Select-Object Name, Length
