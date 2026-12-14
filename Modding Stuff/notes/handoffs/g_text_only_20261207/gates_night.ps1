# 2026-12-07 night: the 1.8.51-T pack gates on the built add-on folder (gate 4 overlays the rebuilt test mods)
$ms = "I:\Dear Days 2 Modded\Modding Stuff"
$log = Join-Path $ms "output\g_text_only_20261207\gates_1_8_51_night.log"
& "C:\Python314\python.exe" -E -X utf8 (Join-Path $ms "output\addon\gates_1_8_51.py") "I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install\VGDD2-Vintage-Addon-1.8.51-T" *> $log
"GATES END exit $LASTEXITCODE" | Out-File -FilePath $log -Append -Encoding utf8
Get-Content $log -Tail 40
