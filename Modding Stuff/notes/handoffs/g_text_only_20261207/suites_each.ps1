# re-run modules one process each, with each module's own VGSIM_EXTRA_MODS default (G test mode, plain pool)
param([string[]]$Mods)
$Mods = @($Mods | ForEach-Object { $_ -split "," } | Where-Object { $_ })   # -File passes "a,b,c" as one string
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$py = "C:\Python314\python.exe"
$log = Join-Path $ms "output\g_text_only_20261207\suites_each.log"
$env:VGSIM_G_TEST = "1"
Remove-Item Env:VGSIM_POOL -ErrorAction SilentlyContinue
Remove-Item Env:VGSIM_EXTRA_MODS -ErrorAction SilentlyContinue
Set-Location (Join-Path $ms "tools")
"suites_each start $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
foreach ($m in $Mods) {
    "=== $m" | Out-File -FilePath $log -Append -Encoding utf8
    & $py -E -X utf8 (Join-Path $ms "tools\capped.py") --mb 3072 -- $py -E -X utf8 -W ignore -m unittest "vgsim.tests.$m" *>> $log
}
"SUITES_EACH END" | Out-File -FilePath $log -Append -Encoding utf8
Get-Content $log | Select-String -Pattern "^=== |^(FAIL|ERROR):|^Ran |^OK|^FAILED|SUITES_EACH END"
