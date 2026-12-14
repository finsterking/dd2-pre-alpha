# 2026-12-07 G Super-rows session: rebuild the six sets touched by stage_gear.py + stage_heritage_purge.py into output/test_mods
# (vgsim only; the pack session installs). One build at a time, 6 GB cap each. Log: output/g_text_only_20261207/build6.log
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$py = "C:\Python314\python.exe"
$log = Join-Path $ms "output\g_text_only_20261207\build6.log"
"build6 start $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
$jobs = @(
    @("g_td09_true_zodiac_time_beasts", "0.1.6"),
    @("g_bt12_dragon_kings_awakening", "0.1.17"),
    @("g_bt13_ultimate_stride", "0.1.18"),
    @("g_bt14_divine_dragon_apocrypha", "0.1.21"),
    @("g_bt09_divine_dragon_caper", "0.1.27"),
    @("g_chb01_try3_next", "0.1.15")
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
"BUILD6 END failed=$failed $(Get-Date -Format s)" | Tee-Object -FilePath $log -Append
