# 2026-12-08 P2 labels (Luard bug): rebuild the 3 sets whose specs got "choices" into output/test_mods (as build6.ps1 did).
$env:PATH = "C:\Python314;C:\Python314\Scripts;" + $env:PATH   # devkitPro msys2 python is first on the system PATH
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$py = "C:\Python314\python.exe"
$log = "I:\Dear Days 2 Author Package\Tester Pack\logs\p2_labels_build3.log"
"BUILD3 start $(Get-Date -Format s)" | Tee-Object -FilePath $log
$failed = 0
foreach ($j in @(@("g_bt14_divine_dragon_apocrypha", "0.1.27"), @("g_bt12_dragon_kings_awakening", "0.1.18"), @("g_eb02_the_awakening_zoo", "0.1.17"))) {
    "=== $($j[0]) $($j[1]) $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
    & $py -E -X utf8 "$ms\tools\capped.py" --mb 6144 -- $py -E -X utf8 "$ms\sets\$($j[0])\_data\build_mods.py" $j[1] 2>&1 | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { $failed++; "BUILD FAILED: $($j[0]) (exit $LASTEXITCODE)" | Tee-Object -FilePath $log -Append }
}
"BUILD3 END failed=$failed $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
