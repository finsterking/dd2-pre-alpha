# 2026-12-11 adopt-1355: 1.8.54(-T) on DZ-BT13.5.5 (vt146 Tristen + Kaleb / vt147 testers). From the 1.8.53 script by text replace (make_scripts_1_8_54.py).
# Kaleb's own zip (user 2026-12-10 "yes"): the testers' 1.8.54 add-on + Kaleb's two sets / decks / engine pieces, labelled 1.8.54-K.
# Kaleb installs it as testers do (the author's DZ-BT13.5.5 mod first, then this add-on). Installs NOTHING; testers' files untouched.
# Out: I:\Dear Days 2 Author Package\Kaleb Pack\Testers Install\VGDD2-Vintage-Addon-1.8.54-K(.zip) (VGDD2_ADDON_OUT keeps it out of
# the Tester Pack folder; VGDD2_ADDON_ENGINE ships engine_kaleb_tester without touching engine_vt147).
$ErrorActionPreference = 'Continue'   # PS 5.1 turns redirected native stderr into errors; every step checks its exit code instead
$ms ='I:\Dear Days 2 Modded\Modding Stuff'
$A = "$ms\output\addon"
$TP = 'I:\Dear Days 2 Author Package\Tester Pack'
$TI = "$TP\Testers Install"
$KO = 'I:\Dear Days 2 Author Package\Kaleb Pack'
$K = "$KO\Testers Install\VGDD2-Vintage-Addon-1.8.54-K"
$env:PATH = "C:\Python314;C:\Python314\Scripts;C:\Program Files\Git\cmd;$env:PATH"
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'Close the game first.'; exit 1 }
function Hash($p) { (Get-FileHash $p -Algorithm SHA256).Hash }
$shipped = Hash "$TI\VGDD2-Vintage-Addon-1.8.54\data\addon\engine\dinput8.dll"
$zipT = (Get-Item "$TI\VGDD2-Vintage-Addon-1.8.54.zip").LastWriteTime

# 1. drift check: today's sources WITHOUT Kaleb = the testers' shipped engine, byte for byte
& "$ms\tools\kaleb\build_tristen_engine.ps1" -Profile tester -Out engine_kaleb_tester_drift -NoKaleb
if ((Hash "$A\engine_kaleb_tester_drift\dinput8.dll") -ne $shipped) { Write-Host "STOPPED: tester sources drifted from the shipped 1.8.54 engine"; exit 1 }
Write-Host "drift check OK: tester build without Kaleb = shipped $shipped"
# 2. the tester engine WITH Kaleb (same kaleb checks as Tristen's: 24)
& "$ms\tools\kaleb\build_tristen_engine.ps1" -Profile tester -Out engine_kaleb_tester
$st = "$A\engine_kaleb_tester\selftest_tester.log"
if (-not (Select-String -Path $st -Pattern 'self test: 0 failed' -Quiet)) { Write-Host "STOPPED: engine_kaleb_tester self test not clean"; exit 1 }
$kc = (Select-String -Path $st -Pattern 'ok   kaleb').Count; $kt = (Select-String -Path "$A\engine_vt146\selftest_vt146.log" -Pattern 'ok   kaleb').Count
if ($kc -ne $kt) { Write-Host "STOPPED: kaleb checks tester $kc != tristen $kt"; exit 1 }
Write-Host "engine_kaleb_tester: self test 0 failed, kaleb checks $kc (tristen $kt)"

# 3. pack (tester profile, the testers' 1.8.54 env + Kaleb)
$envj = Get-Content "$TI\build_env_1.8.54.json" -Raw | ConvertFrom-Json
foreach ($p in $envj.env.PSObject.Properties) { Set-Item "env:$($p.Name)" $p.Value }
$env:VGDD2_ADDON_KALEB = '1'; $env:VGDD2_ADDON_LABEL = '1.8.54-K'; $env:VGDD2_ADDON_OUT = $KO
$env:VGDD2_ADDON_ENGINE = "$A\engine_kaleb_tester\dinput8.dll"
New-Item -ItemType Directory -Force $KO | Out-Null
Set-Location "$ms\tools"
python -E -X utf8 lane.py run heavy --who kaleb-k --targets addon -- powershell -NoProfile -ExecutionPolicy Bypass -File "$A\build_1_8_54.ps1" pack tester
if ($LASTEXITCODE) { Write-Host "STOPPED: pack tester (-K) rc=$LASTEXITCODE"; exit 1 }
foreach ($n in 'VGDD2_ADDON_KALEB', 'VGDD2_ADDON_LABEL', 'VGDD2_ADDON_OUT', 'VGDD2_ADDON_ENGINE') { Remove-Item "env:$n" -ErrorAction SilentlyContinue }
if ((Hash "$K\data\addon\engine\dinput8.dll") -ne (Hash "$A\engine_kaleb_tester\dinput8.dll")) { Write-Host "STOPPED: -K engine is not engine_kaleb_tester"; exit 1 }
# RP fighters are Tristen's private DLC: not in Kaleb's folder
Add-Type -AssemblyName Microsoft.VisualBasic
foreach ($d in Get-ChildItem "$KO\Testers Install" -Filter 'VGDD2-RP-Fighters-*') {
    if ($d.PSIsContainer) { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($d.FullName, 'OnlyErrorDialogs', 'SendToRecycleBin') }
    else { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($d.FullName, 'OnlyErrorDialogs', 'SendToRecycleBin') }
    Write-Host "recycled $($d.Name) (RP fighters are not Kaleb's)"
}

# 4. checks: Kaleb's cards as in Tristen's pack, the testers' gates, the card build, the pre-install check
python -E -X utf8 -c "import json,sys; f=lambda p:{c['code']:c for c in json.load(open(p,encoding='utf8'))['cards'] if 27901<=c['id']<=27960}; k=f(sys.argv[1]); t=f(sys.argv[2]); d=[c for c in sorted(set(k)|set(t)) if k.get(c)!=t.get(c)]; print('kaleb cards -K', len(k), '-T', len(t), 'differ', d[:5]); sys.exit(1 if d or len(k)!=40 else 0)" "$K\data\addon\addon.json" "$TP\Tristen's Install\VGDD2-Vintage-Addon-1.8.54-T\data\addon\addon.json"
if ($LASTEXITCODE) { Write-Host 'STOPPED: Kaleb cards differ from the -T pack'; exit 1 }
python -E -X utf8 "$A\gates_1_8_54.py" $K; if ($LASTEXITCODE) { Write-Host 'STOPPED: gates_1_8_54'; exit 1 }
python -E -X utf8 "$A\check_eot_gb_1_8_54.py" $K; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_eot_gb_1_8_54'; exit 1 }
python -E -X utf8 "$A\check_ccgb_1_8_54.py" $K; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_ccgb_1_8_54'; exit 1 }
python -E -X utf8 lane.py run heavy --who kaleb-k --targets cab_k -- python -E -X utf8 "$A\cab_1_8_54.py" tester $K
if ($LASTEXITCODE) { Write-Host 'STOPPED: check_addon_build (-K)'; exit 1 }
$work = "$A\cab_1_8_54-K\pre"; New-Item -ItemType Directory -Force $work | Out-Null
python -E -X utf8 lane.py run light --who kaleb-k --targets preinstall_k -- python -E -X utf8 "$A\preinstall_check_1_8_29.py" "$TP\_build_base_DZ-BT13.5.5" $K $work
if ($LASTEXITCODE) { Write-Host 'STOPPED: preinstall check (-K)'; exit 1 }

# 5. the testers' and Tristen's packs are untouched
if ((Hash "$TI\VGDD2-Vintage-Addon-1.8.54\data\addon\engine\dinput8.dll") -ne $shipped -or (Get-Item "$TI\VGDD2-Vintage-Addon-1.8.54.zip").LastWriteTime -ne $zipT) { Write-Host 'WARNING: the testers 1.8.54 pack changed' }
if ((Hash "$A\engine_vt146\dinput8.dll") -ne (Hash "$A\engine_vt146\dinput8.dll")) { Write-Host 'WARNING: engine_vt146 is not the current Kaleb Tristen engine (engine_kaleb_tristen)' }
$z = Get-Item "$KO\Testers Install\VGDD2-Vintage-Addon-1.8.54-K.zip"
Write-Host "KALEB ZIP READY $($z.FullName) $([int]($z.Length / 1MB)) MB $(Get-Date -Format s)"
