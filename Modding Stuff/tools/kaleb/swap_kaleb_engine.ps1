# Kaleb's Customs: engine-only swap on I: (a Kaleb engine fix that changes no card ids), as swap_label_engine.ps1 did on
# 2026-12-11. The current I:\Dear Days 2 Author\dinput8.dll is kept as dinput8.<Bak>.bak.dll; rollback (game closed) = copy it back.
# A later PACK install puts the pack's engine back: rebuild the -T pack with the same sources before one.
#   .\swap_kaleb_engine.ps1 -New engine_kaleb_reports_test -Bak vt146
param([Parameter(Mandatory = $true)][string]$New, [Parameter(Mandatory = $true)][string]$Bak, [string]$Profile = 'tristen')
$game = 'I:\Dear Days 2 Author'
$dir = "I:\Dear Days 2 Modded\Modding Stuff\output\addon\$New"
$dll = "$dir\dinput8.dll"
$log = "$dir\selftest_$Profile.log"
$bakf = "$game\dinput8.$Bak.bak.dll"
function Hash($p) { (Get-FileHash $p -Algorithm SHA256).Hash }
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { Write-Host 'VGDD2 is running: close the game first (nothing changed)'; exit 1 }
if (-not (Test-Path $dll)) { Write-Host "$dll missing: STOP (nothing changed)"; exit 1 }
if (-not (Select-String -Path $log -Pattern 'self test: 0 failed' -Quiet)) { Write-Host "$log is not 'self test: 0 failed': STOP (nothing changed)"; exit 1 }
$want = Hash $dll; $have = Hash "$game\dinput8.dll"
if ($have -eq $want) { Write-Host "I: already runs $New ($($want.Substring(0,8))): nothing to do"; exit 0 }
if (Test-Path $bakf) {
    if ((Hash $bakf) -ne $have) { Write-Host "$bakf exists and is not I:'s current engine: STOP (nothing changed)"; exit 1 }
} else { Copy-Item "$game\dinput8.dll" $bakf }
Copy-Item $dll "$game\dinput8.dll" -Force
$now = Hash "$game\dinput8.dll"
if ($now -ne $want) { Copy-Item $bakf "$game\dinput8.dll" -Force; Write-Host "copy came out ${now}: rolled back"; exit 1 }
Write-Host "I: dinput8.dll = $New $($now.Substring(0,8)); kept the old one ($($have.Substring(0,8))) as $bakf"
Write-Host "ENGINE SWAP DONE $(Get-Date -Format s)"
