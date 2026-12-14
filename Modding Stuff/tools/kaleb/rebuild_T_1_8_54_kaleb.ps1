# 2026-12-12 (user "Yes, rebuild it"): Tristen's 1.8.54-T rebuilt from today's sources = Kaleb's report fixes (engine pieces +
# kaleb_gstd01 0.1.11 / kaleb_gstd02 0.1.17) AND every other finished fix since 1.8.54-T (fix_card --parity 2026-12-12: 25 more
# cards: action-915 crash fixes, Yasuie, Chaverite, ...; none of them on I: yet). Same version: Tristen's own pack, rebuilt as
# 1.8.53-T was on 2026-12-11. From output/addon/build_T_1_8_54.ps1 with:
#   - the old 1.8.54-T zips kept first in output/backups/tristen_1_8_54_T_before_kaleb_fix_20261212 (the image I: was installed from)
#   - kaleb checks 47 (43 before today)
#   - Kaleb's cards compared ROWS and all with the old 1.8.54-T zip (kaleb_cards_vs_t.py): only the 4 fixed may differ
#     (the original compared addon.json entries with a 1.8.53-T folder that is gone)
#   - the pack's engine compared with I:'s (40B026F0 = engine_kaleb_reports_test since the 12:08 swap)
#   - no 1.8.52-T recycling (not ours)
# Installs NOTHING.
$ErrorActionPreference = 'Continue'
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$A = "$ms\output\addon"
$TP = 'I:\Dear Days 2 Author Package\Tester Pack'
$TT = "$TP\Tristen's Install"
$BK = "$ms\output\backups\tristen_1_8_54_T_before_kaleb_fix_20261212"
$env:PATH = "C:\Python314;C:\Python314\Scripts;C:\Program Files\Git\cmd;$env:PATH"
function Hash($p) { (Get-FileHash $p -Algorithm SHA256).Hash }
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'Close the game first (the engine self test reads the exe).'; exit 1 }
New-Item -ItemType Directory -Force $BK | Out-Null
foreach ($z in 'VGDD2-Vintage-Addon-1.8.54-T.zip', 'VGDD2-RP-Fighters-1.8.54-T.zip') {
    if (-not (Test-Path "$BK\$z")) { Copy-Item "$TT\$z" "$BK\$z" }
    if ((Hash "$BK\$z") -ne (Hash "$TT\$z")) { Write-Host "STOPPED: backup of $z differs from the original"; exit 1 }
}
Write-Host "old 1.8.54-T zips kept in $BK"
$envj = Get-Content "$TT\build_env_1.8.53-T.json" -Raw | ConvertFrom-Json
$env:VGDD2_ADDON_C3_READY = $envj.env.VGDD2_ADDON_C3_READY
$env:VGDD2_ADDON_FROM_TEST_MODS = $envj.env.VGDD2_ADDON_FROM_TEST_MODS
$env:VGDD2_ADDON_KALEB = '1'
Set-Location "$ms\tools"
python -E -X utf8 lane.py run heavy --who kaleb-T --targets addon,engine -- powershell -NoProfile -ExecutionPolicy Bypass -File "$A\build_1_8_54.ps1" engine tristen
if ($LASTEXITCODE) { Write-Host 'STOPPED at engine tristen'; exit 1 }
$st = "$A\engine_vt146\selftest_vt146.log"
$kc = (Select-String -Path $st -Pattern 'ok   kaleb').Count
if ($kc -ne 47) { Write-Host "STOPPED: vt146 has $kc kaleb checks (today's: 47)"; exit 1 }
$ev = Hash "$A\engine_vt146\dinput8.dll"; $ei = Hash 'I:\Dear Days 2 Author\dinput8.dll'
Write-Host "vt146: self test clean, kaleb checks $kc; sha256 $($ev.Substring(0,8)) (I: $($ei.Substring(0,8)) $(if ($ev -eq $ei) { 'SAME' } else { 'DIFFERENT' }))"
python -E -X utf8 lane.py run light --who kaleb-T --targets scan_1_8_54 -- python -E -X utf8 "$A\scan_old_numbers_1_8_54.py" tristen --wide
if ($LASTEXITCODE) { Write-Host 'STOPPED: scan gate found old numbers'; exit 1 }
python -E -X utf8 lane.py run heavy --who kaleb-T --targets addon -- powershell -NoProfile -ExecutionPolicy Bypass -File "$A\build_1_8_54.ps1" pack tristen
if ($LASTEXITCODE) { Write-Host "STOPPED: pack tristen rc=$LASTEXITCODE"; exit 1 }
$ad = "$TT\VGDD2-Vintage-Addon-1.8.54-T"
if ((Hash "$ad\data\addon\engine\dinput8.dll") -ne $ev) { Write-Host 'STOPPED: add-on engine is not vt146'; exit 1 }
python -E -X utf8 "$ms\tools\kaleb\kaleb_cards_vs_t.py" "$ad\data\addon\addon.json" "$BK\VGDD2-Vintage-Addon-1.8.54-T.zip" 'GS-TD01/001,GS-TD01/017,GS-TD01/020,GS-TD02/020'
if ($LASTEXITCODE) { Write-Host 'STOPPED: Kaleb cards differ from the old 1.8.54-T beyond the 4 fixed'; exit 1 }
python -E -X utf8 "$A\check_rp_faceplates.py" "$TT\VGDD2-RP-Fighters-1.8.54-T"; if ($LASTEXITCODE) { Write-Host 'STOPPED: RP faceplates'; exit 1 }
python -E -X utf8 "$A\gates_1_8_54.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: gates_1_8_54'; exit 1 }
python -E -X utf8 "$A\check_eot_gb_1_8_54.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_eot_gb_1_8_54'; exit 1 }
python -E -X utf8 "$A\check_ccgb_1_8_54.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_ccgb_1_8_54'; exit 1 }
python -E -X utf8 lane.py run heavy --who kaleb-T --targets cab_tristen -- python -E -X utf8 "$A\cab_1_8_54.py" tristen 2>&1 | Tee-Object -FilePath "$TP\logs\check_addon_build_1_8_54_T.log"
if ($LASTEXITCODE) { Write-Host 'STOPPED: check_addon_build (-T)'; exit 1 }
$work = "$A\cab_1_8_54-T\pre"; New-Item -ItemType Directory -Force $work | Out-Null
python -E -X utf8 lane.py run light --who kaleb-T --targets preinstall_tristen -- python -E -X utf8 "$A\preinstall_check_1_8_29.py" "$TP\_build_base_DZ-BT13.5.5" $ad $work 2>&1 | Tee-Object -FilePath "$TP\logs\preinstall_check_1_8_29_T.log"
if ($LASTEXITCODE) { Write-Host 'STOPPED: preinstall check (-T)'; exit 1 }
$env:VGDD2_ADDON_C3_READY = ''; $env:VGDD2_ADDON_KALEB = ''; $env:VGDD2_ADDON_FROM_TEST_MODS = ''
$z = Get-Item "$TT\VGDD2-Vintage-Addon-1.8.54-T.zip"
Write-Host "TRISTEN PACK READY $($z.FullName) $([int]($z.Length / 1MB)) MB, engine $($ev.Substring(0,8)) (I: $($ei.Substring(0,8))) $(Get-Date -Format s)"
