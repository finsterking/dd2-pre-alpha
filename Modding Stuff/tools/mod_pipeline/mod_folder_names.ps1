# Readable names for the mod folders in Windows Explorer (user, 2026-11-07: "rename the folders ... fix it so everything works").
# The real folder names stay: they are the mod IDs in preset names, set_mods.json, the launcher, the tools and the original author's
# package. Explorer shows a folder's desktop.ini LocalizedResourceName instead (the folder needs the System attribute), so mods\ reads
# "1 Standard - ...", "2 Vintage - ...", ... in that order. Run again after adding a mod (add its line below); -Remove takes them off.
param([switch]$Remove)
$ErrorActionPreference = 'Stop'
$mods = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..\mods'))
$names = [ordered]@{
    shared                 = '0 Always on - Shared tables and engine'
    dzbt09                 = '1 Standard - DZ-BT09 Super Brave Detonation'
    dzbt10                 = '1 Standard - DZ-BT10 Dragonsoul Resonance'
    dzbt11                 = '1 Standard - DZ-BT11 Symphony of Might & Bloom'
    collabs                = '1 Standard - Collabs (Mushiking, Quintuplets, Love and Berry)'
    dz_tb_buddyfight       = '1 Standard - Buddyfight (DZ-TB01, DZ-TB03)'
    dzlbt02                = '1 Standard - DZ-LBT02 Lyrical Monasterio'
    dzbt12                 = '1 Standard - DZ-BT12 Chasm of Lost Souls'
    vintage_bt10           = '2 Vintage - BT10 King of Knights'
    vintage_td10_td11      = '2 Vintage - TD10 Purgatory Revenger + TD11 Star-vader Invasion'
    vintage_bt11           = '2 Vintage - BT11 Seal Dragons Unleashed'
    vintage_bt12           = '2 Vintage - BT12 Black Rings'
    vintage_eb07_eb08_td12 = '2 Vintage - TD12 Brave Kaiser + EB07 Mystical Magus + EB08 Banquet of Divas'
    vintage_bt13           = '2 Vintage - BT13 Catastrophic Outbreak + TD13'
    vintage_bt14           = '2 Vintage - BT14 Brilliant Strike'
    vintage_eb06_eb09      = '2 Vintage - EB06 Dazzling Divas + EB09 Divine Dragon Progression'
    vintage_bt15           = '2 Vintage - BT15 Infinite Rebirth + TD14 Seeker of Hope'
    customs                = '3 Extra cards - TD08 + TD09 + Bomb fan cards'
    pr                     = '3 Extra cards - Promo cards + Frieren collab'
    fighters               = '4 Fighters - Dear Days 1 fighters + Misaki + Reverse Kai'
    dd2_rp_fighters        = "4 Fighters - Friends' fighters"
    ex_fighters            = '4 Fighters - Vanguard EX + ZERO fighters'
    updated_fighters       = '5 CPU opponents - F7 deck versions'
    own_cpu_ai             = '5 CPU opponents - Own AI per CPU deck'
    vintage_fc02           = '2 Vintage - FC02 Fighters Collection 2014'
    vintage_bt16           = '2 Vintage - BT16 Legion of Dragons and Blades + TD16 Bluish Flames'
    vintage_eb10           = '2 Vintage - EB10 Divas Duet'
    vintage_eb11           = '2 Vintage - EB11 Requiem at Dusk'
    vintage_eb12           = '2 Vintage - EB12 Waltz of the Goddess'
    vintage_bt17           = '2 Vintage - BT17 Blazing Perdition + TD17 Will of the Locked Dragon'
    vintage_g_td01_td02    = '2 Vintage - G-TD01 + G-TD02 (G trial decks)'
    vintage_g_bt01         = '2 Vintage - G-BT01 Generation Stride'
    vintage_g_td03         = '2 Vintage - G-TD03 Flower Maiden of Purity'
    vintage_g_td04         = '2 Vintage - G-TD04 Blue Cavalry of the Divine Marine Spirits'
    vintage_g_td05         = '2 Vintage - G-TD05 Fateful Star Messiah'
    vintage_g_eb01         = '2 Vintage - G-EB01 Cosmic Roar'
    vintage_g_bt02         = '2 Vintage - G-BT02 Soaring Ascent of Gale and Blossom'
}
foreach ($id in $names.Keys) {
    $folder = Join-Path $mods $id
    if (-not (Test-Path -LiteralPath (Join-Path $folder 'mod.json'))) { Write-Host "skip $id (no mod there)"; continue }
    $ini = Join-Path $folder 'desktop.ini'
    if (Test-Path -LiteralPath $ini) { (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal' }
    if ($Remove) {
        if (Test-Path -LiteralPath $ini) { Remove-Item -LiteralPath $ini -Force -Confirm:$false }
        (Get-Item -LiteralPath $folder).Attributes = (Get-Item -LiteralPath $folder).Attributes -band -bnot [IO.FileAttributes]::System
        continue
    }
    $text = "[.ShellClassInfo]`r`nLocalizedResourceName=$($names[$id])`r`nInfoTip=Mod folder $id (the real name: the launcher and the tools use it)`r`n"
    [IO.File]::WriteAllText($ini, $text, [Text.Encoding]::Unicode)
    (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System'
    $dir = Get-Item -LiteralPath $folder
    $dir.Attributes = $dir.Attributes -bor [IO.FileAttributes]::System
}
$shell = New-Object -ComObject Shell.Application
$ns = $shell.Namespace($mods)
foreach ($item in $ns.Items()) { if ($item.IsFolder) { "{0,-24} shows as  {1}" -f ([IO.Path]::GetFileName($item.Path)), $item.Name } }
