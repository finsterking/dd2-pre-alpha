# Kaleb's Customs 2026-12-11 (user "Rebuild now"): put the POINT COUNTERS label engine into the 1.8.53-T pack and Kaleb's -K zip.
# The engine I: runs since 10:07 (swap_label_engine.ps1) = engine_kaleb_label_test E25FA47C; it becomes engine_kaleb_tristen
# (copied, not rebuilt: builds are byte-deterministic and no engine source changed, so the pack ships exactly I:'s DLL).
# Both pack steps wait in the heavy lane until ~9 GB RAM is free. Installs NOTHING.
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$A = "$ms\output\addon"
$want = 'E25FA47C5B0BFE74BA17A11C9EE0C2A1AB31A315C89C686A34AE567897260C77'
function Hash($p) { (Get-FileHash $p -Algorithm SHA256).Hash }
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'Close the game first (nothing changed).'; exit 1 }
if ((Hash "$A\engine_kaleb_label_test\dinput8.dll") -ne $want) { Write-Host 'engine_kaleb_label_test is not E25FA47C: STOP'; exit 1 }
$keep = "$A\engine_kaleb_tristen_gorders_20261211"   # the G Order engine 0F663F0F (= I:'s dinput8.kaleb_g.bak.dll)
if (-not (Test-Path $keep)) { robocopy "$A\engine_kaleb_tristen" $keep /MIR /NFL /NDL /NP | Out-Null; Write-Host "kept engine_kaleb_tristen as $keep" }
robocopy "$A\engine_kaleb_label_test" "$A\engine_kaleb_tristen" /MIR /NFL /NDL /NP | Out-Null
if ((Hash "$A\engine_kaleb_tristen\dinput8.dll") -ne $want) { Write-Host 'engine_kaleb_tristen copy is not E25FA47C: STOP'; exit 1 }
Write-Host "engine_kaleb_tristen = label engine E25FA47C ($((Select-String -Path "$A\engine_kaleb_tristen\selftest_tristen.log" -Pattern 'ok   kaleb').Count) kaleb checks)"

Write-Host "=== 1.8.53-T pack $(Get-Date -Format s)"
powershell -NoProfile -ExecutionPolicy Bypass -File "$ms\tools\kaleb\pack_kaleb_1_8_53_T.ps1"
if ($LASTEXITCODE) { Write-Host "STOPPED at the -T pack (rc $LASTEXITCODE)"; exit 1 }
$tEng = Hash "I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install\VGDD2-Vintage-Addon-1.8.53-T\data\addon\engine\dinput8.dll"
if ($tEng -ne $want -or (Hash 'I:\Dear Days 2 Author\dinput8.dll') -ne $want) { Write-Host "STOPPED: -T pack engine $tEng / I: engine are not both E25FA47C"; exit 1 }
Write-Host '-T pack engine = I: engine = E25FA47C'

Write-Host "=== Kaleb -K zip $(Get-Date -Format s)"
powershell -NoProfile -ExecutionPolicy Bypass -File "$ms\tools\kaleb\pack_kaleb_K.ps1"
if ($LASTEXITCODE) { Write-Host "STOPPED at the -K zip (rc $LASTEXITCODE)"; exit 1 }
Write-Host "LABEL PACKS DONE $(Get-Date -Format s)"
