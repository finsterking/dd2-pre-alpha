param([string]$Out = 'engine_kaleb_tristen', [switch]$NoKaleb, [string]$Profile = 'tristen')   # -Profile tester: Kaleb's -K copy (2026-12-10)
# Kaleb's Customs: the TRISTEN-profile add-on engine as build_1_8_53.ps1 "engine tristen" builds it (base _build_base_DZ-BT13.5.5,
# GFIX on), with kaleb_*.c (VGDD2_ADDON_KALEB=1) or without (-NoKaleb: the drift check against I:'s installed dinput8.dll).
# Output: output/addon/<Out>; nothing installed. Self test with the pack's own selftest.exe + exe copy.
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$env:PATH = "C:\Python314;C:\Program Files\Git\cmd;$env:PATH"
$env:VGDD2_ADDON_PROFILE = $Profile
$env:VGDD2_ADDON_GFIX = '1'
$env:VGDD2_ADDON_KALEB = '1'
if ($NoKaleb) { $env:VGDD2_ADDON_KALEB = '0' }
$pkg = 'I:\Dear Days 2 Author Package\Tester Pack\_build_base_DZ-BT13.5.5'
$o = "$ms\output\addon\$Out"
$stamp = Get-Date -Format 'yyyyMMdd_HHmm'
New-Item -ItemType Directory -Force "$ms\output\kaleb\logs" | Out-Null
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'Close the game first (the self test reads the exe).'; exit 1 }
Set-Location "$ms\tools\addon"
python -E -X utf8 ..\lane.py run heavy --who kaleb-pack --targets engine -- python -E -X utf8 make_addon_engine.py $pkg $o *>&1 | Tee-Object -FilePath "$ms\output\kaleb\logs\${Profile}_engine_${Out}_$stamp.log" | Select-Object -Last 6
& "$ms\output\engines\engine_g_test\build\selftest.exe" "$o\dinput8.dll" "$ms\output\addon\selftest_exe\VGDD2.exe" "$o\selftest_$Profile.log"
Select-String -Path "$o\selftest_$Profile.log" -Pattern 'self test: [0-9]+ failed' | ForEach-Object { $_.Line }
Write-Host "kaleb checks ok: $((Select-String -Path "$o\selftest_$Profile.log" -Pattern 'ok   kaleb').Count)"
Write-Host "sha256 $Out $((Get-FileHash -Algorithm SHA256 "$o\dinput8.dll").Hash)"
Write-Host "sha256 I:      $((Get-FileHash -Algorithm SHA256 'I:\Dear Days 2 Author\dinput8.dll').Hash)"
Write-Host "sha256 vt146   $((Get-FileHash -Algorithm SHA256 "$ms\output\addon\engine_vt146\dinput8.dll").Hash)"
Write-Host "sha256 vt147   $((Get-FileHash -Algorithm SHA256 "$ms\output\addon\engine_vt147\dinput8.dll").Hash) (testers' engine)"
Write-Host "KALEB ENGINE DONE $Profile $Out $(Get-Date -Format s)"
