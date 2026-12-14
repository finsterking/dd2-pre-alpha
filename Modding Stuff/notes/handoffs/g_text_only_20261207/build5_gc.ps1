# 2026-12-07 night G Super-rows session: rebuild the five sets touched by stage_gc_grant.py into output/test_mods
# (vgsim only; the pack session installs). One build at a time, 6 GB cap each. Log: output/g_text_only_20261207/build5_gc.log
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$py = "C:\Python314\python.exe"
$log = Join-Path $ms "output\g_text_only_20261207\build5_gc.log"
"build5 start $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
$jobs = @(
    @("g_bt03_sovereign_star_dragon", "0.1.10"),
    @("g_bt06_transcension_of_blade_and_blossom", "0.1.14"),
    @("g_bt10_raging_clash_of_the_blade_fangs", "0.1.18"),
    @("g_fc03_g_fighters_collection_2016", "0.1.23"),
    @("g_fc04_g_fighters_collection_2017", "0.1.9")
)
$failed = 0
foreach ($j in $jobs) {
    $set = $j[0]; $ver = $j[1]
    Write-Host "=== $set $ver" -ForegroundColor Cyan
    "=== $set $ver $(Get-Date -Format s)" | Out-File -FilePath $log -Append -Encoding utf8
    & $py -E -X utf8 (Join-Path $ms "tools\capped.py") --mb 6144 -- $py -E -X utf8 (Join-Path $ms "sets\$set\_data\build_mods.py") $ver 2>&1 |
        Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { $failed++; "BUILD FAILED: $set (exit $LASTEXITCODE)" | Tee-Object -FilePath $log -Append }
}
"BUILD5 END failed=$failed $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
