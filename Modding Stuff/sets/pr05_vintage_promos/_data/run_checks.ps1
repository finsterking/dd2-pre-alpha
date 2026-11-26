# PR05 vgsim checks only (no build, no fights): coverage, scenario/negatives/row checks, hunt summaries, text rules, mate audit.
$env:VGSIM_EXTRA_MODS = "vintage_pr05"
$d = "I:\Dear Days 2 Modded\Modding Stuff\sets\pr05_vintage_promos\_data"
Set-Location "I:\Dear Days 2 Modded\Modding Stuff\tools"
$out = "I:\Dear Days 2 Modded\Modding Stuff\output\vgsim\pr05_vintage_promos_vgsim"
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\vgsim_coverage.py" --out "$out\coverage.txt"
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\vgsim_checks.py"
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\vgsim_hunt_report.py" hunt
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\vgsim_hunt_report.py" hunt_legion
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\check_text_rules.py" *> "$out\check_text_rules.txt"
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 "$d\review_rows.py" *> "$out\review_rows.txt"
python -X utf8 capped.py --mb 1500 -- python -E -X utf8 -m vgsim.mate_audit *> "$out\mate_audit.txt"
Write-Host "checks done -> $out"
