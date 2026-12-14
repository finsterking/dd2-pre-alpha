# 2026-12-08 P2 labels (Luard bug): one-card hot fixes on I: (tools/addon/fix_card.py) for the 5 cards that got "choices".
$env:PATH = "C:\Python314;C:\Python314\Scripts;" + $env:PATH   # devkitPro msys2 python is first on the system PATH
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$log = "I:\Dear Days 2 Author Package\Tester Pack\logs\p2_labels_fix5.log"
"FIX5 start $(Get-Date -Format s)" | Tee-Object -FilePath $log
Set-Location "$ms\tools"
$failed = 0
foreach ($c in "G-BT14/008", "G-BT14/S03", "G-BT12/066", "G-EB02/020", "G-EB02/S11") {
    "=== $c $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
    & C:\Python314\python.exe -E -X utf8 capped.py --mb 3000 -- C:\Python314\python.exe -E -X utf8 addon\fix_card.py $c 2>&1 | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { $failed++; "FIX FAILED: $c (exit $LASTEXITCODE)" | Tee-Object -FilePath $log -Append; break }
}
"FIX5 END failed=$failed $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
