Set-Location "I:\Dear Days 2 Modded\Modding Stuff\tools"
$env:VGSIM_POOL='author'; $env:VGSIM_STRICT='1'
& C:\Python314\python.exe -E -X utf8 lane.py run light --who ai-coach -- C:\Python314\python.exe -E -X utf8 "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\runs\train\board_coach_1211\probe.py" 728,724 5
