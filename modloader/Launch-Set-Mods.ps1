param([switch]$ApplyOnly, [string[]]$Skin)   # -Skin 66=reverse,67=default: save these outfits, apply the skins, exit

$ErrorActionPreference = 'Stop'
$gameRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$gameExe = Join-Path $gameRoot 'VGDD2.exe'
$presetsRoot = Join-Path $PSScriptRoot 'presets'
$manifestPath = Join-Path $PSScriptRoot 'preset_manifest.json'
$selectionPath = Join-Path $PSScriptRoot 'set_mods.json'
$cachePath = Join-Path $PSScriptRoot 'cache'
$pendingPath = Join-Path $PSScriptRoot 'cache.pending'
$backupRoot = Join-Path $PSScriptRoot 'backups'
$groups = @('dzbt09', 'vintage_bt10', 'vintage_td10_td11', 'vintage_bt11', 'vintage_bt12', 'vintage_eb07_eb08_td12', 'vintage_bt13', 'vintage_bt14', 'vintage_eb06_eb09', 'vintage_bt15', 'vintage_bt16', 'vintage_bt17', 'vintage_eb10', 'vintage_eb11', 'vintage_eb12', 'vintage_fc02', 'vintage_g_td01_td03', 'vintage_g_td04', 'vintage_g_td05', 'dzbt10', 'vintage_g_bt01', 'vintage_g_eb01', 'vintage_g_bt02', 'vintage_mt01', 'dzbt11', 'collabs', 'dz_tb_buddyfight', 'dzlbt02', 'dzbt12', 'customs', 'pr', 'updated_fighters', 'own_cpu_ai', 'fighters', 'dd2_rp_fighters', 'ex_fighters')
$labels = @('DZ-BT09 Super Brave Detonation', 'BT10 King of Knights', 'TD10 Purgatory Revenger + TD11 Star-vader Invasion', 'BT11 Seal Dragons Unleashed', 'BT12 Black Rings', 'TD12 Brave Kaiser + EB07 Mystical Magus + EB08 Banquet of Divas', 'BT13 Catastrophic Outbreak + TD13', 'BT14 Brilliant Strike', 'EB06 Dazzling Divas + EB09 Divine Dragon Progression', 'BT15 Infinite Rebirth + TD14 Seeker of Hope', 'BT16 Legion of Dragons & Blades + TD16 Divine Judgment of the Bluish Flames', 'BT17 Blazing Perdition + TD17 Will of the Locked Dragon', 'EB10 Divas Duet', 'EB11 Requiem at Dusk', 'EB12 Waltz of the Goddess', 'FC02 Fighters Collection 2014', 'G-TD01 Interdimensional Dragon + G-TD02 Shiny Star + G-TD03 Flower Maiden (G units)', 'G-TD04 Blue Cavalry of the Divine Marine Spirits (Aqua Force)', 'G-TD05 Fateful Star Messiah (Link Joker)', 'DZ-BT10 Dragonsoul Resonance', 'G-BT01 Generation Stride', 'G-EB01 Cosmic Roar (Dimension Police)', 'G-BT02 Soaring Ascent of Gale & Blossom', 'MT01 Rise to Royalty (Royal Paladin)', 'DZ-BT11 Symphony of Might & Bloom', 'Collabs: Mushiking + Quintuplets + Love and Berry', 'DZ-TB01 + DZ-TB03 Buddyfight (collab)', 'DZ-LBT02 Lyrical Monasterio', 'DZ-BT12 Chasm of Lost Souls', 'TD08 + TD09 + Bomb fan cards', 'Promo cards + Frieren collab', 'CPU opponents (F7 decks + own AI)', 'Own AI per CPU deck', 'Dear Days 1 fighters + Misaki + Reverse Kai', 'Friends'' fighters', 'Vanguard EX + ZERO fighters')

function Assert-UnderModLoader([string]$path) {
    $resolved = [IO.Path]::GetFullPath($path)
    $parent = [IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\') + '\'
    if (-not $resolved.StartsWith($parent, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path outside ModLoader: $resolved"
    }
}

function Assert-GameClosed {
    $target = [IO.Path]::GetFullPath($gameExe)
    foreach ($process in @(Get-CimInstance Win32_Process -Filter "name='VGDD2.exe'")) {
        if ($process.ExecutablePath -and
            [IO.Path]::GetFullPath($process.ExecutablePath).Equals($target, [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Close I: VGDD2 before changing card mods.'
        }
    }
}

function Start-SteamIfNeeded {
    # The game needs the Steam client signed in: start it hidden in the tray, so nobody has to open it by hand.
    $steam = Get-ItemProperty -LiteralPath 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue
    if (-not $steam -or -not $steam.SteamExe) { return }
    if (-not (Get-Process -Name 'steam' -ErrorAction SilentlyContinue)) {
        Write-Host 'Starting Steam in the background...'
        Start-Process -FilePath $steam.SteamExe -ArgumentList '-silent'
    }
    for ($i = 0; $i -lt 60; $i++) {
        $active = Get-ItemProperty -LiteralPath 'HKCU:\Software\Valve\Steam\ActiveProcess' -ErrorAction SilentlyContinue
        if ($active -and $active.ActiveUser -ne 0) { return }
        Start-Sleep -Seconds 1
    }
    Write-Host 'Steam has not signed in yet; the game may not start until it does.' -ForegroundColor Yellow
}

function Get-PresetName($state) {
    $enabled = @($groups | Where-Object { $state[$_] })
    if ($enabled.Count -eq 0) { return 'all_off' }
    $name = ($enabled -join '__')
    if ($name.Length -gt 200) { $name = $name.Replace('vintage_', 'v_') }   # as build_presets.preset_name (folder names stop at 255)
    if ($name.Length -gt 255) {   # as build_presets.preset_name: "mix_" + 16 hex of the name's SHA-1 (UTF-8)
        $sha = [Security.Cryptography.SHA1]::Create()
        $name = 'mix_' + (-join ($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($name)) | ForEach-Object { $_.ToString('x2') })).Substring(0, 16)
    }
    return $name
}

function Assert-Hash([string]$path, [string]$expected) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf) -or
        (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash -ne $expected) {
        throw "Preset file changed: $path"
    }
}

function Apply-Selection($state, $manifest) {
    Assert-GameClosed
    $name = Get-PresetName $state
    $record = $manifest.PSObject.Properties[$name].Value
    if (-not $record) {
        # only the mixes Quick Install built are kept (2026-11-07 cleanup): save the choice so Quick Install builds this one
        $state | ConvertTo-Json | Set-Content -LiteralPath $selectionPath -Encoding UTF8
        throw "This mix of mods is not built yet. Your choice is saved: run 'Modding Stuff\Quick Install.cmd' with the game closed (it builds this mix), then launch again."
    }
    $source = Join-Path (Join-Path $presetsRoot $name) 'cache'
    foreach ($path in @($source, $cachePath, $pendingPath, $backupRoot)) { Assert-UnderModLoader $path }
    if (Test-Path -LiteralPath $pendingPath) { throw "Unfinished cache copy: $pendingPath" }
    Assert-Hash (Join-Path $source 'runtime.bin') $record.runtime_sha256
    Assert-Hash (Join-Path $source 'runtime/card_registry.bin') $record.card_registry_sha256
    Assert-Hash (Join-Path $source 'runtime/ability_rows.bin') $record.ability_rows_sha256
    Copy-Item -LiteralPath $source -Destination $pendingPath -Recurse
    Assert-Hash (Join-Path $pendingPath 'runtime.bin') $record.runtime_sha256
    New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
    $stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
    $backup = Join-Path $backupRoot "cache.before_$stamp"
    Assert-UnderModLoader $backup
    $moved = $false
    $installed = $false
    $oldManifests = @{}
    $oldState = if (Test-Path -LiteralPath $selectionPath) { Get-Content -LiteralPath $selectionPath -Raw } else { $null }
    try {
        if (Test-Path -LiteralPath $cachePath) {
            Move-Item -LiteralPath $cachePath -Destination $backup
            $moved = $true
        }
        Move-Item -LiteralPath $pendingPath -Destination $cachePath
        $installed = $true
        foreach ($group in $groups) {
            $modPath = Join-Path (Join-Path (Join-Path $gameRoot 'mods') $group) 'mod.json'
            $oldManifests[$group] = Get-Content -LiteralPath $modPath -Raw -Encoding UTF8   # UTF8: PowerShell 5.1 reads a BOM-less file as ANSI and the Japanese name parts came back garbled (2026-11-13)
            $mod = $oldManifests[$group] | ConvertFrom-Json
            $mod.enabled = [bool]$state[$group]
            $mod | ConvertTo-Json -Depth 32 | Set-Content -LiteralPath $modPath -Encoding UTF8
        }
        $state | ConvertTo-Json | Set-Content -LiteralPath $selectionPath -Encoding UTF8
    } catch {
        foreach ($group in $oldManifests.Keys) {
            $modPath = Join-Path (Join-Path (Join-Path $gameRoot 'mods') $group) 'mod.json'
            $oldManifests[$group] | Set-Content -LiteralPath $modPath -Encoding UTF8
        }
        if ($null -ne $oldState) { $oldState | Set-Content -LiteralPath $selectionPath -Encoding UTF8 }
        elseif (Test-Path -LiteralPath $selectionPath) { Remove-Item -LiteralPath $selectionPath -Force }
        if ($installed -and (Test-Path -LiteralPath $cachePath)) {
            Assert-UnderModLoader $cachePath
            Remove-Item -LiteralPath $cachePath -Recurse -Force
        }
        if ($moved -and (Test-Path -LiteralPath $backup)) {
            Move-Item -LiteralPath $backup -Destination $cachePath
        }
        throw
    }
    Write-Host "Applied $name ($($record.cards) cards)."
    Write-Host "Previous cache: $backup"
}

# Fighter skins (Modding Stuff/tools/mod_pipeline/build_skins.py): mods/skins/skins.json lists the fighters and their outfits; the
# choice goes to modloader/skins.txt ("<fighter> <outfit index>", 0 = default), which the engine (v10.6.151 skins.c) reads at start.
$skinsRoot = Join-Path $gameRoot 'mods\skins'
$skinCataloguePath = Join-Path $skinsRoot 'skins.json'
$skinChoicePath = Join-Path $PSScriptRoot 'skins.txt'

function Get-SkinFighters {
    if (-not (Test-Path -LiteralPath $skinCataloguePath)) { return @() }
    return @((Get-Content -LiteralPath $skinCataloguePath -Raw | ConvertFrom-Json).fighters)
}

function Get-SkinChoices {
    # fighter number -> outfit id
    $choices = @{}
    if (-not (Test-Path -LiteralPath $skinChoicePath)) { return $choices }
    $fighters = Get-SkinFighters
    foreach ($line in Get-Content -LiteralPath $skinChoicePath) {
        if ($line -notmatch '^\s*(\d+)\s+(\d+)') { continue }
        $f = $fighters | Where-Object { "$($_.number)" -eq $Matches[1] } | Select-Object -First 1
        if ($f -and [int]$Matches[2] -lt @($f.outfits).Count) { $choices[$Matches[1]] = @($f.outfits)[[int]$Matches[2]].id }
    }
    return $choices
}

function Apply-Skins($choices) {
    Assert-GameClosed
    $lines = foreach ($f in Get-SkinFighters) {
        $outfit = if ($choices["$($f.number)"]) { $choices["$($f.number)"] } else { 'default' }
        "$($f.number) $([array]::IndexOf(@($f.outfits | ForEach-Object { $_.id }), $outfit))"
    }
    Set-Content -LiteralPath $skinChoicePath -Value $lines -Encoding ASCII
}

function Show-SkinsMenu($choices) {
    $fighters = Get-SkinFighters
    if ($fighters.Count -eq 0) { Write-Host 'No skins built yet (build_skins.py build).' -ForegroundColor Yellow; return }
    while ($true) {
        Write-Host ''
        Write-Host '  -- Skins (applied with L or A) --' -ForegroundColor Cyan
        for ($i = 0; $i -lt $fighters.Count; $i++) {
            $f = $fighters[$i]
            $outfit = if ($choices["$($f.number)"]) { $choices["$($f.number)"] } else { 'default' }
            $label = ($f.outfits | Where-Object { $_.id -eq $outfit } | Select-Object -First 1).label
            Write-Host "  $($i + 1). $($f.name): $label"
        }
        Write-Host '  B. Back'
        $pick = Read-Host 'Choose a fighter'
        if ($pick -match '^\d+$' -and [int]$pick -ge 1 -and [int]$pick -le $fighters.Count) {
            $f = $fighters[[int]$pick - 1]
            $ids = @($f.outfits | ForEach-Object { $_.id })
            $current = if ($choices["$($f.number)"]) { $choices["$($f.number)"] } else { 'default' }
            $choices["$($f.number)"] = $ids[([array]::IndexOf($ids, $current) + 1) % $ids.Count]   # next outfit
            continue
        }
        if ($pick -eq 'B') { return }
    }
}

$skinChoices = Get-SkinChoices
if ($Skin) {
    foreach ($pair in @($Skin | ForEach-Object { $_ -split ',' })) {
        $number, $outfit = @($pair -split '=' | ForEach-Object { $_.Trim() })
        $fighter = Get-SkinFighters | Where-Object { "$($_.number)" -eq $number }
        if (-not $fighter -or $outfit -notin @($fighter.outfits | ForEach-Object { $_.id })) { throw "Unknown skin: $pair" }
        $skinChoices[$number] = $outfit
    }
    Apply-Skins $skinChoices
    exit
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$state = [ordered]@{dzbt09=$true; vintage_bt10=$true; vintage_td10_td11=$true; vintage_bt11=$true; vintage_bt12=$true; vintage_eb07_eb08_td12=$true; vintage_bt13=$true; vintage_bt14=$true; vintage_eb06_eb09=$true; vintage_bt15=$true; vintage_fc02=$true; vintage_bt16=$true; vintage_eb10=$true; vintage_eb11=$true; vintage_eb12=$true; vintage_bt17=$true; vintage_g_td01_td03=$true; vintage_g_td04=$true; vintage_g_td05=$true; vintage_g_bt01=$true; vintage_g_eb01=$true; vintage_g_bt02=$true; vintage_mt01=$true; dzbt10=$true; dzbt11=$true; dzbt12=$true; collabs=$true; dz_tb_buddyfight=$true; dzlbt02=$true; customs=$true; pr=$true; updated_fighters=$true; own_cpu_ai=$true; fighters=$true; dd2_rp_fighters=$true; ex_fighters=$false}
if (Test-Path -LiteralPath $selectionPath) {
    $saved = Get-Content -LiteralPath $selectionPath -Raw | ConvertFrom-Json
    foreach ($group in $groups) {
        if ($saved.PSObject.Properties[$group]) { $state[$group] = [bool]$saved.$group }
    }
}
# Updated_Fighters and Own CPU AI are one switch, "CPU opponents" (2026-11-07): Own CPU AI follows Updated_Fighters and has no menu line
$linked = @{own_cpu_ai = 'updated_fighters'}
foreach ($follower in $linked.Keys) { $state[$follower] = $state[$linked[$follower]] }
if ($ApplyOnly) {
    Apply-Selection $state $manifest
    Apply-Skins $skinChoices
    exit
}
# The menu shows the mods in sections. Display only: $groups keeps the order preset names are built in (the mods'
# priority), and a mod added to $groups later lands in its section by its name, or under Other.
function Get-MenuSections {
    $sections = [ordered]@{
        'Standard sets'              = @($groups | Where-Object { $_ -like 'dz*bt*' })
        'Vintage sets'               = @($groups | Where-Object { $_ -like 'vintage_*' })
        'Promos and customs'         = @($groups | Where-Object { $_ -in @('pr', 'customs') })
        'Fighters and CPU opponents' = @($groups | Where-Object { $_ -in @('fighters', 'dd2_rp_fighters', 'ex_fighters', 'updated_fighters') })
    }
    $placed = @($sections.Values | ForEach-Object { $_ }) + @($linked.Keys)
    $sections['Other'] = @($groups | Where-Object { $_ -notin $placed })
    return $sections
}
$sections = Get-MenuSections
$menu = @($sections.Values | ForEach-Object { $_ })
while ($true) {
    Write-Host ''
    Write-Host 'VGDD2 Mods'
    $number = 0
    foreach ($section in $sections.Keys) {
        if ($sections[$section].Count -eq 0) { continue }
        Write-Host "  -- $section --" -ForegroundColor Cyan
        foreach ($item in $sections[$section]) {
            $number++
            $status = if ($state[$item]) { 'ON' } else { 'OFF' }
            Write-Host "  $number. $($labels[[array]::IndexOf($groups, $item)]): $status"
        }
    }
    if ($state['ex_fighters'] -and (Get-SkinFighters).Count) { Write-Host '  S. Skins (fighter outfits)' }
    Write-Host '  L. Apply and launch I: game'
    Write-Host '  A. Apply only'
    Write-Host '  0. Exit'
    $choice = Read-Host 'Choose'
    if ($choice -match '^\d+$' -and [int]$choice -ge 1 -and [int]$choice -le $menu.Count) {
        $group = $menu[[int]$choice - 1]
        $state[$group] = -not $state[$group]
        # each fighter mod's tables stand on the ones before it: fighters <- dd2_rp_fighters <- ex_fighters
        if ($group -eq 'fighters' -and -not $state[$group]) { $state['dd2_rp_fighters'] = $false; $state['ex_fighters'] = $false }
        if ($group -eq 'dd2_rp_fighters' -and -not $state[$group]) { $state['ex_fighters'] = $false }
        if ($group -eq 'dd2_rp_fighters' -and $state[$group]) { $state['fighters'] = $true }
        if ($group -eq 'ex_fighters' -and $state[$group]) { $state['fighters'] = $true; $state['dd2_rp_fighters'] = $true }
        foreach ($follower in $linked.Keys) { $state[$follower] = $state[$linked[$follower]] }
        if ($group -in @('fighters', 'dd2_rp_fighters', 'ex_fighters') -and -not $state[$group]) {
            Write-Host 'Before switching fighters off, choose original-game navigators and deck fighters in game. Saved character choices are not rewritten.' -ForegroundColor Yellow
        }
        continue
    }
    if ($choice -eq 'S') { Show-SkinsMenu $skinChoices; continue }
    if ($choice -in @('L', 'A')) {
        try {
            Apply-Selection $state $manifest
            Apply-Skins $skinChoices
            if ($choice -eq 'L') {
                Start-SteamIfNeeded
                Start-Process -FilePath $gameExe -WorkingDirectory $gameRoot
            }
            break
        } catch {
            Write-Host "Could not apply mods: $($_.Exception.Message)" -ForegroundColor Red
            continue
        }
    }
    if ($choice -eq '0') { break }
}
