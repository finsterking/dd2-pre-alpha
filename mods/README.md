# Mods

One folder per mod. **The folder name is the mod's ID: never rename or move a folder.** The ID is built into every preset
name (the live one is `dzbt09__vintage_bt10__...__dd2_rp_fighters`), the loader's pins, `modloader/set_mods.json`,
`modloader/Launch-Set-Mods.ps1` and the tools. To organize, change the launcher's sections or this file, not the folders.

Windows Explorer shows each folder under a readable name, grouped 0-6 ("1 Standard - DZ-BT09 ...", "2 Vintage - ..."): that is a
hidden `desktop.ini` in the folder, written by `Modding Stuff/tools/mod_pipeline/mod_folder_names.ps1` (add a new mod's line there and
run it again; `-Remove` takes the names off). The real folder name, used everywhere else, is in the first column below.

Turn mods on and off with `Start-Set-Mods.cmd` (game folder). After changing a mod's data, run
`Modding Stuff/Quick Install.cmd` with the game closed.

## Standard sets
| Folder | Launcher name | What it is | Card ids |
|---|---|---|---|
| `dzbt09` | DZ-BT09 Super Brave Detonation | DZ-BT09 Super Brave Detonation (keep: never delete) | 8801-9406 (253) |
| `dzbt10` | DZ-BT10 Dragonsoul Resonance | DZ-BT10 Dragonsoul Resonance | 10501-10871 (237) |
| `dzbt11` | DZ-BT11 Symphony of Might & Bloom | DZ-BT11 Symphony of Might & Bloom (the original author's numbering) | 11501-11883 (273) |
| `dzlbt02` | DZ-LBT02 Lyrical Monasterio | DZ-LBT02 Lyrical Monasterio: Season of Wonders (the original author's) | 17001-17251 (213) |
| `dzbt12` | DZ-BT12 Chasm of Lost Souls | DZ-BT12 Chasm of Lost Souls | 18101-18610 (222) |

## Vintage sets
| Folder | Launcher name | What it is | Card ids |
|---|---|---|---|
| `vintage_bt10` | BT10 King of Knights | BT10 Triumphant Return of the King of Knights | 10001-10212 (114) |
| `vintage_td10_td11` | TD10 Purgatory Revenger + TD11 Star-vader Invasion | TD10 Purgatory Revenger + TD11 Star-vader Invasion | 13501-13617 (34) |
| `vintage_bt11` | BT11 Seal Dragons Unleashed | BT11 Seal Dragons Unleashed | 13201-13412 (114) |
| `vintage_bt12` | BT12 Black Rings | BT12 Binding Force of the Black Rings | 14201-14412 (114) |
| `vintage_eb07_eb08_td12` | TD12 Brave Kaiser + EB07 Mystical Magus + EB08 Banquet of Divas | TD12 + EB07 + EB08 | 14601-14804 (95) |
| `vintage_bt13` | BT13 Catastrophic Outbreak + TD13 | BT13 + TD13 | 14831-14987 (131) |
| `vintage_bt14` | BT14 Brilliant Strike | BT14 Brilliant Strike | 17301-17432 (114) |
| `vintage_eb06_eb09` | EB06 Dazzling Divas + EB09 Divine Dragon Progression | EB06 + EB09 | 17461-17564 (80) |
| `vintage_bt15` | BT15 Infinite Rebirth + TD14 Seeker of Hope | BT15 + TD14 Seeker of Hope | 17441-17732 (132) |

Built but not installed yet (not in the launcher; tested in vgsim only):

| Folder | What it is | Card ids |
|---|---|---|
| `vintage_bt16` | BT16 + TD16 | 17761-17976 (181) |
| `vintage_fc02` | FC02 | 18001-18050 (36) |

## Promos and customs
| Folder | Launcher name | What it is | Card ids |
|---|---|---|---|
| `customs` | TD08 + TD09 + Bomb fan cards | TD08, TD09 and the D-IB01 Bomb-marker fan cards | 10301-11010 (44) |
| `pr` | Promo cards + Frieren collab | Promo cards (D-PR), 2025 promos, Frieren collab | 13198-17201 (272) |

## Fighters and CPU opponents
| Folder | Launcher name | What it is |
|---|---|---|
| `own_cpu_ai` | (part of CPU opponents) | Each CPU deck we added plays on its own AI file (6000 + recipe, with only its own training); off = the shared AI files. No cards. Switched together with `updated_fighters` (one launcher line) |
| `updated_fighters` | CPU opponents (F7 decks + own AI) | CPU versions: switch with F7, L1 / R1 or the VERSION button (Yuki updated deck + AI; Kai / Reverse Kai on Vintage) |
| `fighters` | Dear Days 1 fighters + Misaki + Reverse Kai | Dear Days 1 characters 47-56 (Chrono, Aichi, Kai, Ren, Sophie, Samuel, Shinobu, Haruka, Yu-yu DD1, Tohya DD1), Misaki Tokura 57 and Reverse Kai 61 (vintage CPU opponent; moved here from dd2_rp_fighters 2026-11-07, number kept); needed by Friends' fighters |
| `dd2_rp_fighters` | Friends' fighters | Friends' fighters: Matt 58, Tristen 59, Hao 60, Harvey 62 |

## Always on (not in the launcher)
| Folder | What it is |
|---|---|
| `shared` | Shared tables and the engine DLL source (`native/donor_bt10_111`); every mod needs it |

## Inside a mod folder
- `mod.json`: name, version, priority (the order presets are built in), what it needs.
- `data/`: the source data (cards, abilities, texts). `compiled/`: built from `data/` by the tools.
- `assets.lpkg` + `assets.lpkg.0`: the index and the art itself (the `.0` file is the art data, not a backup).
- `resources/`: files that replace game files (tables, AI scripts). `native/`: engine DLLs.

Where each set's sources and notes live: `Modding Stuff/sets/<set>` and `Modding Stuff/notes`.
