# Kaleb's Customs on Tristen's pack (user 2026-12-10 "Install on I:"): 1.8.53-T rebuilt with VGDD2_ADDON_KALEB=1.
# 1. engine_vt144 <- engine_kaleb_tristen (drift-checked: without Kaleb the same sources give I:'s dinput8.dll byte for byte);
#    the old engine_vt144 is kept as engine_vt144_nokaleb_20261210.
# 2. pack tristen (build_1_8_53.ps1, the 1.8.53-T env from build_env_1.8.53-T.json) + the checks pack_install_1_8_53_T.ps1 runs.
# Installs NOTHING: the I: install is install_i_1_8_53_T_on_13_5_3.ps1, run after the Kaleb rows in the pack are compared.
$ErrorActionPreference = 'Stop'
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$A = "$ms\output\addon"
$TT = "I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install"
$env:PATH = "C:\Python314;C:\Python314\Scripts;C:\Program Files\Git\cmd;$env:PATH"
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'Close the game first.'; exit 1 }
if (-not (Select-String -Path "$A\engine_kaleb_tristen\selftest_tristen.log" -Pattern 'self test: 0 failed' -Quiet)) { Write-Host 'engine_kaleb_tristen self test not clean: STOP'; exit 1 }
if (-not (Test-Path "$A\engine_vt144_nokaleb_20261210")) {
    robocopy "$A\engine_vt144" "$A\engine_vt144_nokaleb_20261210" /MIR /NFL /NDL /NP | Out-Null
    Write-Host "kept the old engine_vt144 as engine_vt144_nokaleb_20261210"
}
robocopy "$A\engine_kaleb_tristen" "$A\engine_vt144" /MIR /NFL /NDL /NP | Out-Null
Write-Host "engine_vt144 = engine_kaleb_tristen $((Get-FileHash -Algorithm SHA256 "$A\engine_vt144\dinput8.dll").Hash)"
$envj = Get-Content "$TT\build_env_1.8.53-T.json" -Raw | ConvertFrom-Json
$env:VGDD2_ADDON_C3_READY = $envj.env.VGDD2_ADDON_C3_READY
$env:VGDD2_ADDON_KALEB = '1'
Set-Location "$ms\tools"
python -E -X utf8 lane.py run heavy --who kaleb-pack --targets addon -- powershell -NoProfile -ExecutionPolicy Bypass -File "$A\build_1_8_53.ps1" pack tristen
if ($LASTEXITCODE) { Write-Host "STOPPED: pack tristen rc=$LASTEXITCODE"; exit 1 }
$ad = "$TT\VGDD2-Vintage-Addon-1.8.53-T"
$e1 = (Get-FileHash "$ad\data\addon\engine\dinput8.dll" -Algorithm SHA256).Hash; $e2 = (Get-FileHash "$A\engine_vt144\dinput8.dll" -Algorithm SHA256).Hash
if ($e1 -ne $e2) { Write-Host "STOPPED: the add-on engine is not the Kaleb vt144"; exit 1 }
python -E -X utf8 "$A\check_rp_faceplates.py" "$TT\VGDD2-RP-Fighters-1.8.53-T"; if ($LASTEXITCODE) { Write-Host 'STOPPED: RP faceplates'; exit 1 }
python -E -X utf8 "$A\gates_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: gates_1_8_53'; exit 1 }
python -E -X utf8 "$A\check_eot_gb_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_eot_gb_1_8_53'; exit 1 }
python -E -X utf8 "$A\check_ccgb_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_ccgb_1_8_53'; exit 1 }
Write-Host "KALEB PACK READY (nothing installed) $(Get-Date -Format s)"
