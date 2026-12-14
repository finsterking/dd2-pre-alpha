# Kaleb's Customs: build one deck into Modding Stuff/output/test_mods (run_set --only build, heavy lane). Never installs.
#   .\build_set.ps1 -Set kaleb_gstd01_wings_that_guide_home -Version 0.1.0
param([string]$Set, [string]$Version)
$ms = 'I:\Dear Days 2 Modded\Modding Stuff'
$env:PATH = "C:\Python314;C:\Program Files\Git\cmd;$env:PATH"   # devkitPro's python / git come first otherwise
$stamp = Get-Date -Format 'yyyyMMdd_HHmm'
New-Item -ItemType Directory -Force "$ms\output\kaleb\logs" | Out-Null
Set-Location "$ms\tools\mod_pipeline"
python -E -X utf8 ..\lane.py run heavy --who kaleb-pack --targets $Set -- python -E -X utf8 run_set.py $Set $Version --only build *>&1 | Tee-Object -FilePath "$ms\output\kaleb\logs\${Set}_build_$stamp.log"
Write-Host "KALEB BUILD DONE $Set $Version $(Get-Date -Format s)"
