# Builds both engine variants (core, fighters) from mods/shared/native/donor_bt10_111 with /Brepro into -OutputDirectory.
# core = with DD2_DISABLE_FIGHTERS. Prints each sha256 (reproducible: same source, same hash).
param([Parameter(Mandatory = $true)][string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
$src = 'I:\Dear Days 2 Modded\mods\shared\native\donor_bt10_111'
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$vcvars = Join-Path $vs 'VC\Auxiliary\Build\vcvars64.bat'
foreach ($variant in 'core', 'fighters') {
    $out = Join-Path $OutputDirectory $variant
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    $define = if ($variant -eq 'core') { '/DDD2_DISABLE_FIGHTERS' } else { '' }
    $command = 'call "{0}" >nul 2>&1 && cl.exe /nologo /LD /O2 /W4 /MT /GS {1} /Fo:"{2}\\" /Fe:"{2}\dinput8.dll" vgdd2_engine.c /link /DEF:dinput8.def /NOLOGO /Brepro' -f $vcvars, $define, $out
    Push-Location $src
    try {
        & $env:ComSpec /d /s /c $command 2>&1 | Select-String -Pattern 'error' | ForEach-Object { Write-Output $_.Line }
        if ($LASTEXITCODE -ne 0) { throw "engine build failed: $variant" }
    } finally { Pop-Location }
    "$variant " + (Get-FileHash (Join-Path $out 'dinput8.dll')).Hash.ToLower()
}
