param([string]$Profile = 'tester', [string]$Out = 'engine_kaleb_test', [switch]$NoKaleb)
# Kaleb's Customs: a TEST build of the tester add-on engine with kaleb_*.c (output/addon/<Out>; nothing installed).
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$env:PATH = "C:\Python314;C:\Program Files\Git\cmd;$env:PATH"
$env:VGDD2_ADDON_PROFILE = $Profile
$env:VGDD2_ADDON_KALEB = '1'   # wire kaleb_*.c (make_addon_engine.kaleb_files); normal builds leave it out
if ($NoKaleb) { $env:VGDD2_ADDON_KALEB = '0' }   # -NoKaleb: a normal build, to check nothing of Kaleb's gets in
$stamp = Get-Date -Format 'yyyyMMdd_HHmm'
New-Item -ItemType Directory -Force "$ms\output\kaleb\logs" | Out-Null
Set-Location "$ms\tools\addon"
python -E -X utf8 ..\lane.py run heavy --who kaleb-pack --targets engine -- python -E -X utf8 make_addon_engine.py "I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.5.3" "$ms\output\addon\$Out" *>&1 | Tee-Object -FilePath "$ms\output\kaleb\logs\engine_${Profile}_$stamp.log"
Write-Host "KALEB ENGINE BUILD DONE $Profile $Out $(Get-Date -Format s)"
