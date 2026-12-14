# The checks pack_install_1_8_53_T.ps1 runs before an I: install, on the pack pack_kaleb_1_8_53_T.ps1 built (no rebuild).
$A = 'I:\Dear Days 2 Modded\Modding Stuff\output\addon'
$TT = "I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install"
$ad = "$TT\VGDD2-Vintage-Addon-1.8.53-T"
$env:PATH = "C:\Python314;C:\Python314\Scripts;C:\Program Files\Git\cmd;$env:PATH"
Set-Location 'I:\Dear Days 2 Modded\Modding Stuff\tools'
$e1 = (Get-FileHash "$ad\data\addon\engine\dinput8.dll" -Algorithm SHA256).Hash; $e2 = (Get-FileHash "$A\engine_vt144\dinput8.dll" -Algorithm SHA256).Hash
if ($e1 -ne $e2) { Write-Host "STOPPED: the add-on engine is not the Kaleb vt144"; exit 1 }
python -E -X utf8 "$A\check_rp_faceplates.py" "$TT\VGDD2-RP-Fighters-1.8.53-T"; if ($LASTEXITCODE) { Write-Host 'STOPPED: RP faceplates'; exit 1 }
python -E -X utf8 "$A\gates_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: gates_1_8_53'; exit 1 }
python -E -X utf8 "$A\check_eot_gb_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_eot_gb_1_8_53'; exit 1 }
python -E -X utf8 "$A\check_ccgb_1_8_53.py" $ad; if ($LASTEXITCODE) { Write-Host 'STOPPED: check_ccgb_1_8_53'; exit 1 }
Write-Host "KALEB PACK CHECKS PASSED (nothing installed) $(Get-Date -Format s)"
