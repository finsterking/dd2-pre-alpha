# DZ-BT12 test build 0.1.0 installed (2026-10-28, user: "Build Dragon Empire test")

Mod `mods/dzbt12` (priority 25, group between dzbt10 and customs): 27 cards = Dragon Empire 26 (Re01 skipped:
= game D-PR/903) + promo D-PR/1002 Festival Cannon Dragon, Dinofest (id 11401, EN-only; user asked mid-build).
49 ability rows, 135 textures. Specs: sets/dzbt12/cards/dragon_empire + cards/promo. Built with:
  make_mod.py <specs> --id dzbt12 --name "DZ-BT12 Chasm of Lost Souls" --set DZ-BT12 --version 0.1.0 --priority 25
then mod.json += "name_parts" {204 Brawler, 205 Big Bang Knuckle, 206 Gargrex} + notes; merge_shared.py (2 choice rows,
labels 1100-1103; dlc.tbb 27 rows (1, id, 4)); build_presets.py -> 128 presets (7 groups); loader rebuilt.

## Loader change: name parts from data
dd2_modloader.cpp: load_mod_name_fragments() reads modloader/cache/runtime/name_parts.tsv ("key<TAB>needle", UTF-8,
keys >= 204 and < 0x4000) in donor mode; published count = max(204, highest key + 1); needles appended after
kDonorNameFragments; log line "... + N mod name part(s), keys through K". build_presets.py writes the tsv from the
enabled card mods' mod.json "name_parts" (en strings). Loader d2dd44ce (old 1e6dbf5e).

## Other changes
- make_specs.py writes "clan" (printed clan or 0) into every spec: otherwise the base card's clan stuck (004 got
  Kagero 8). Clans: 8 Narukami (12), 2 Nubatama (9).
- Launch-Set-Mods.ps1 groups + default state include dzbt12; set_mods.json dzbt12 = true; live cache = all-on preset.
- Gotcha: a shell whose cwd is inside modloader/presets locks the folder (rename "Device or resource busy").

## Verified (not in game)
Live cache registry + abilities pinned in donor_bt10_111_presets.h, both engines pinned, manifest 128/128, non-dzbt12
presets identical to before except the 3 choice tables (+2 rows). Backup: output/backups/before_dzbt12_test_20261028_104117
(shared resources, 64 presets, manifest, headers, set_mods, launcher, dinput8.dll, loader source, cache).

## Test list (guesses first)
073 Land Subvert (kind 34 zone 1), 001 Mujinlord (GB3 keyword 31 + Dominate), 004/076 (kind 338), D-PR/1002 #0
(no opposing rear-guard in this column = zone 0x30012 count <= 0), 002 D-Legion with 021 as the mate, name-part
cards (Brawler / Gargrex / Big Bang Knuckle filters), 020 crest + choices. JP ability texts are missing.

## User test 2026-10-28
- "the brawlers seem to working great" (deck 2MS9F: 002 Big Bang Knuckle incl. D-Legion with 021, 004 Wildfist, 021, 023 Kohmei, 069 Arc, 074 Fighting Dracokid, 003 Belligeacro, 046-style Brawler name filters, D-PR/1002 Dinofest in the deck). Name parts 204/205 confirmed in play.
- Not reported yet: Gargrex line (042/066/070/075/076), Shiranui 020, Mujinlord 001 (GB3 guess), 073 (guess), 077 set order, 022/043/044/045/065/067/068/071/072.

## 0.1.1 (2026-10-28, user: Mujinlord "had 2 and it only did 1, didnt drive check")
- Mujinlord Dominate re-encoded (steps 0-4): costs + dominate + drive 1 (188), drive checks (93 on 0x6c0000) + retire helper, +5000 tiers for exactly 1 / exactly 2 / 3+ face-up Mujinlords in your G zone (kind 7 on 0x470002 + filter 1 = 11101; compare 4 = less than) -> choose up to 1/2/3 of any player's rear-guards (0x30015, mode 1 + chooser 256). Cap 3.
- Dinofest JP name/art; mod 0.1.1 rebuilt, 128 presets + loader via Modding Stuff/tools/install_presets.ps1 -Staging DIR (new: swap presets, live cache from set_mods.json, loader rebuild, pin check). Verified manifest 128/128, engines + live cache pinned.
- Gotcha: apply_abilities.py must run on freshly generated specs (make_specs.py --force first): a second apply on a spec with a joined reminder (Mujinlord) shifts the ability indices.
- Engines: the author builds without /Brepro, so the fighters DLL cannot be reproduced byte for byte; same source/flags otherwise.

## 0.2.0 installed (2026-10-28 ~14:16)
Dragon Empire 26 + Dark States 19 (026 left out: Arma Arms) + token T01 (copies 0, token table row 2) + Dinofest; 47 cards, 87 rows; name parts 204-208; choice labels 1100-1113. 128 presets + loader via install_presets.ps1; verified manifest 128/128, live cache pinned, token 11310 in the live token table. Backup: output/backups/before_dzbt12_0_2_0_20261028_135232. make_specs.py now gives tokens (code /T<n>) copies 0. Brandt Gate encoded after this build (not in it).
