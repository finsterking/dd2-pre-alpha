# Installs presets built by build_presets.py (staging folder) into the project game copy (never the Steam game):
# swaps modloader\presets, copies preset_manifest.json + native\donor_bt10_111_presets.h, sets the live cache to the
# preset that set_mods.json selects, rebuilds the loader and installs it as dinput8.dll, then checks the pins.
# Run from any folder OUTSIDE modloader\presets (a shell inside it locks the folder).
param([Parameter(Mandatory = $true)][string]$Staging)
$ErrorActionPreference = 'Stop'
$game = 'I:\Dear Days 2 Modded'
$ml = Join-Path $game 'modloader'
if (Get-Process VGDD2 -ErrorAction SilentlyContinue) { throw 'Close the game first.' }
$count = (Get-ChildItem $Staging -Directory).Count
if ($count -lt 2) { throw "no presets in $Staging" }

if (Test-Path "$ml\presets.new") { Remove-Item "$ml\presets.new" -Recurse -Force -Confirm:$false }
New-Item -ItemType Directory "$ml\presets.new" | Out-Null
Get-ChildItem $Staging -Directory | ForEach-Object { Copy-Item $_.FullName "$ml\presets.new\$($_.Name)" -Recurse }
Rename-Item "$ml\presets" 'presets.old_tmp'
Rename-Item "$ml\presets.new" 'presets'
# the old presets are deleted last, in a separate process: Remove-Item -Recurse managed ~1 file/s here (2026-10-29,
# 3800 files = an hour); .NET Directory.Delete is far faster and nothing below needs the old folder
Copy-Item "$Staging\preset_manifest.json" "$ml\preset_manifest.json" -Force
Copy-Item "$Staging\donor_bt10_111_presets.h" "$ml\native\donor_bt10_111_presets.h" -Force
# a full set of presets: nothing is left over from quick_install.py
if (Test-Path "$ml\stale_presets.json") { Remove-Item "$ml\stale_presets.json" -Force -Confirm:$false }

# live cache = the preset of the current selection. Group order = build_presets.groups(): every mod except shared,
# by mod.json priority (was a fixed 7-mod list until 2026-10-29, which broke with the vintage BT11 / TD mods)
$groups = @(Get-ChildItem "$game\mods" -Directory | Where-Object { $_.Name -ne 'shared' -and (Test-Path "$($_.FullName)\mod.json") } |
    ForEach-Object { [pscustomobject]@{ Name = $_.Name; Priority = [int]((Get-Content "$($_.FullName)\mod.json" -Raw | ConvertFrom-Json).priority) } } |
    Sort-Object Priority, Name | ForEach-Object { $_.Name })
$sel = Get-Content "$ml\set_mods.json" -Raw | ConvertFrom-Json
$on = @($groups | Where-Object { $sel.PSObject.Properties[$_] -and $sel.$_ })
$name = if ($on.Count) { $on -join '__' } else { 'all_off' }
if ($name.Length -gt 200) { $name = $name.Replace('vintage_', 'v_') }   # as build_presets.preset_name
if ($name.Length -gt 255) {   # as build_presets.preset_name: "mix_" + 16 hex of the name's SHA-1 (UTF-8)
    $sha = [Security.Cryptography.SHA1]::Create()
    $name = 'mix_' + (-join ($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($name)) | ForEach-Object { $_.ToString('x2') })).Substring(0, 16)
}
[System.IO.Directory]::Delete("$ml\cache", $true)
Copy-Item "$ml\presets\$name\cache" "$ml\cache" -Recurse

$out = Join-Path $env:TEMP 'dd2_loader_build'
& "$ml\native\build_standalone.ps1" -OutputDirectory $out | Select-String 'sha256='
Copy-Item "$out\dinput8_standalone.dll" "$game\dinput8.dll" -Force

$header = Get-Content "$ml\native\donor_bt10_111_presets.h" -Raw
foreach ($f in 'card_registry.bin', 'ability_rows.bin') {
    $h = (Get-FileHash "$ml\cache\runtime\$f").Hash.ToLower()
    if ($header -notmatch $h) { throw "live cache $f is not pinned" }
}
Start-Process powershell -ArgumentList '-NoProfile', '-Command', "[System.IO.Directory]::Delete('$ml\presets.old_tmp', `$true)" -WindowStyle Hidden
"installed $count presets; live cache = $name; loader " + (Get-FileHash "$game\dinput8.dll").Hash.Substring(0, 16)
