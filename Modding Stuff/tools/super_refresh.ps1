# Re-extract the DD2 Super mod after its updates (user 2026-12-03): keep the old pool, rebuild it, extract sets + features.
# Read-only on F:\DD2 Super mod; writes vgsim\cache\carddb_super.pkl and F:\DD2 Super Mod Data.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$py = 'C:\Python314\python.exe'
$cache = 'vgsim\cache\carddb_super.pkl'
$old = 'vgsim\cache\carddb_super_prev.pkl'
if (Test-Path $cache) { Copy-Item $cache $old -Force }   # the pool before this pull = "what is new since then" (step 4)
# keep the previous Lua AI + engine tables (step 3 wipes features\) so the new update can be diffed against them
$data = 'F:\DD2 Super Mod Data'; $prev = "$data\changelog\_previous_extract"
if (Test-Path "$data\features\cpu_ai_lua") {
    if (Test-Path $prev) { Remove-Item $prev -Recurse -Force }
    New-Item -ItemType Directory -Force "$prev\engine_dll" | Out-Null
    Copy-Item "$data\features\cpu_ai_lua" "$prev\cpu_ai_lua" -Recurse
    Copy-Item "$data\engine_dll\*.tsv", "$data\engine_dll\stats.json" "$prev\engine_dll"
}
$env:VGSIM_POOL = 'super'
Write-Host '== 1/3 rebuild the Super card pool'
& $py -X utf8 capped.py -- $py -E -X utf8 -c "import sys; sys.path.insert(0,'.'); from vgsim import carddb; db=carddb.load_db(rebuild=True); print('cards', len(db['cards']))"
if ($LASTEXITCODE) { throw 'pool build failed' }
Remove-Item Env:VGSIM_POOL
Write-Host '== 2/3 sets + faces -> F:\DD2 Super Mod Data'
& $py -X utf8 capped.py -- $py -E -X utf8 super_extract.py --faces
if ($LASTEXITCODE) { throw 'super_extract failed' }
Write-Host '== 3/3 features'
& $py -X utf8 capped.py -- $py -E -X utf8 super_extract_features.py
if ($LASTEXITCODE) { throw 'super_extract_features failed' }
Write-Host '== 4 card pool vs ours + what is new since the kept old pool'
& $py -X utf8 capped.py -- $py -E -X utf8 super_pool_compare.py $old
if ($LASTEXITCODE) { throw 'super_pool_compare failed' }
Write-Host '== 5 archive inventory vs retail / play (cached hashes), then CPU AI + CPU decks + deck pool'
& $py -X utf8 capped.py --mb 3072 -- $py -E -X utf8 super_archive_diff.py
if ($LASTEXITCODE) { throw 'super_archive_diff failed' }
& $py -X utf8 capped.py --mb 3072 -- $py -E -X utf8 super_extract_ai.py
if ($LASTEXITCODE) { throw 'super_extract_ai failed' }
Write-Host '== 6 changelog -> fixes.tsv + fixes_vs_ours (add a new patch README to READMES in super_fixes.py)'
& $py -X utf8 capped.py -- $py -E -X utf8 super_fixes.py
if ($LASTEXITCODE) { throw 'super_fixes failed' }
Write-Host '== 7 is the plain-English Lua AI write-up (cpu_ai\lua_explained) still current?'
# shortcut: the write-up was made by reading the Lua by line number; a changed AI needs a new read, not a rerun
& $py -E -X utf8 super_ai_explain.py --verify
if ($LASTEXITCODE) { Write-Warning 'Their Lua AI changed (or moved): cpu_ai\lua_explained is out of date. Ask Claude to re-read it.' }
Write-Host '== 8 engine DLL decompile (Ghidra in H:\ghidra_super, ~10 min, skipped if this DLL was already exported) + card tags'
# same DLL choice as super_extract_features.py: the newest FIX patch DLL in changelog, else the installed one
$fix = Get-ChildItem 'F:\DD2 Super Mod Data\changelog\FIX*_patch_*\dinput8_FIX*.dll' -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
$dll = if ($fix) { $fix.FullName } else { 'F:\DD2 Super mod\dinput8.dll' }
& $py -X utf8 super_re_dll.py --dll $dll --exe 'F:\DD2 Super mod\VGDD2.exe'
if ($LASTEXITCODE) { throw 'super_re_dll failed' }
& $py -E -X utf8 -m vgsim.super_tags $dll 'F:/DD2 Super Mod Data/cpu_ai/card_tags/super_tags.json'
if ($LASTEXITCODE) { throw 'super_tags failed' }
Write-Host 'engine_dll\README.md + techniques.md are hand-written: their line numbers move after a new DLL.'
Write-Host 'Done.'
