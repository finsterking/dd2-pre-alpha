# Kaleb's Customs 2026-12-11: engine-only swap of the POINT COUNTERS label engine onto I: (user "Yes, swap it in").
# The label is a DLL-only change (no card ids), so no pack install is needed. Keeps the G Order engine as a .bak.
# Rollback (game closed): copy dinput8.kaleb_g.bak.dll back over dinput8.dll.
# A later pack install puts the pack's engine back: rebuild the pack (pack_kaleb_1_8_53_T.ps1) + -K zip before that.
$game = 'I:\Dear Days 2 Author'
$new  = 'I:\Dear Days 2 Modded\Modding Stuff\output\addon\engine_kaleb_label_test\dinput8.dll'
$was  = '0F663F0FB6420FFB8271986983CCD2DDB22761B33C29495B3CDC8661E31418D1'   # engine_kaleb_tristen, G Orders, no label
$want = 'E25FA47C5B0BFE74BA17A11C9EE0C2A1AB31A315C89C686A34AE567897260C77'   # + label, self test 0 failed / 43 kaleb checks
$bak  = "$game\dinput8.kaleb_g.bak.dll"
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'VGDD2 is running: close the game first (nothing changed)'; exit 1 }
if ((Get-FileHash $new -Algorithm SHA256).Hash -ne $want) { Write-Host 'label engine is not E25FA47C: STOP (nothing changed)'; exit 1 }
$have = (Get-FileHash "$game\dinput8.dll" -Algorithm SHA256).Hash
if ($have -eq $want) { Write-Host 'I: already runs the label engine: nothing to do'; exit 0 }
if ($have -ne $was) { Write-Host "I: dinput8.dll is $have, not the G Order engine 0F663F0F: STOP (nothing changed)"; exit 1 }
if (-not (Test-Path $bak)) { Copy-Item "$game\dinput8.dll" $bak }
if ((Get-FileHash $bak -Algorithm SHA256).Hash -ne $was) { Write-Host "$bak is not 0F663F0F: STOP (nothing changed)"; exit 1 }
Copy-Item $new "$game\dinput8.dll" -Force
$now = (Get-FileHash "$game\dinput8.dll" -Algorithm SHA256).Hash
if ($now -ne $want) { Copy-Item $bak "$game\dinput8.dll" -Force; Write-Host "copy came out ${now}: rolled back to 0F663F0F"; exit 1 }
Write-Host "I: dinput8.dll = label engine $($now.Substring(0,8)); backup $bak = $($was.Substring(0,8))"
Write-Host "LABEL SWAP DONE $(Get-Date -Format s)"
