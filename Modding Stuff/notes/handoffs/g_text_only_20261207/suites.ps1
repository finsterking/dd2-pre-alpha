# 2026-12-07 G Super-rows session: the G suites + the modules that touch extra turns / free Stride / the text-row gate
# (plain pool, G test mode, the rebuilt test mods). Log: output/g_text_only_20261207/suites.log
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$py = "C:\Python314\python.exe"
$log = Join-Path $ms "output\g_text_only_20261207\suites.log"
$env:VGSIM_G_TEST = "1"
Remove-Item Env:VGSIM_POOL -ErrorAction SilentlyContinue
$env:VGSIM_EXTRA_MODS = "vintage_g_bt01,vintage_g_bt13,vintage_g_eb03,vintage_g_cb06,vintage_g_chb03,vintage_g_td15,vintage_g_eb02,vintage_g_bt12,vintage_g_bt14,vintage_g_cb07,vintage_g_td09,vintage_g_bt09,vintage_g_chb01"
Set-Location (Join-Path $ms "tools")
$mods = @(Get-ChildItem "vgsim\tests\test_g_*.py" | ForEach-Object { "vgsim.tests." + $_.BaseName })
$mods += "vgsim.tests.test_extra_turn", "vgsim.tests.test_interp", "vgsim.tests.test_standard_gaps", "vgsim.tests.test_fc02_new", "vgsim.tests.test_text_row_gate_20261207"
& $py -E -X utf8 (Join-Path $ms "tools\capped.py") --mb 3072 -- $py -E -X utf8 -W ignore -m unittest $mods *> $log
"SUITES END exit $LASTEXITCODE" | Out-File -FilePath $log -Append -Encoding utf8
Get-Content $log | Select-String -Pattern "^(FAIL|ERROR):|^Ran |^OK|^FAILED|SUITES END"
