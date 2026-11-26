# vgsim inventory (2026-11-09 17:01)

Every code used by any loaded ability row (retail, the author's sets, our mods) and whether vgsim mirrors it.
Built by `python -E -X utf8 -m vgsim inventory`. Order: most standard CPU decks first, then most rows.

## Summary

| | mirrored | inferred | missing |
|---|---|---|---|
| Ability kinds (header +0x08) | 7 | 0 | 0 |
| Keywords (header +0x18) | 34 | 0 | 2 |
| Trigger events (triggers[].event, low half) | 313 | 10 | 161 |
| Condition kinds | 239 | 6 | 140 |
| Cost types (cost low half) | 23 | 5 | 19 |
| Effect actions | 163 | 36 | 248 |
| Selector zones, high half (what is searched) | 83 | 14 | 41 |
| Selector zones, low half (qualifier) | 57 | 4 | 100 |
| Filter types (low half; high half 2 = OR with the next pair) | 18 | 1 | 8 |
| Select number modes (low half) | 24 | 2 | 20 |
| Effect durations | 11 | 2 | 17 |

- rows all: 13453 / 15446 ability rows fully covered (87.1%)
- rows std CPU: 1223 / 1431 ability rows fully covered (85.5%)
- rows vin CPU: 328 / 330 ability rows fully covered (99.4%)
- hard-coded cards without a hand-written version: 217 of 225

## Ability kinds (header +0x08)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 2 | mirrored | AUTO |  | 8634 | 114 | 23 | BT01/002, BT01/003, BT01/007 +7020 |
| 1 | mirrored | CONT |  | 3298 | 114 | 23 | BT01/001, BT01/004, BT01/008 +2769 |
| 5 | mirrored | trigger text (over trigger) |  | 35 | 98 | 0 | D-BT01/013, D-BT01/016, D-BT01/019 +32 |
| 3 | mirrored | ACT |  | 1517 | 85 | 21 | BT01/001, BT01/003, BT01/004 +1398 |
| 0 | mirrored | hidden row (given / delayed) |  | 1413 | 75 | 11 | BT01/004, BT01/020, BT01/027 +1146 |
| 4 | mirrored | order |  | 518 | 72 | 0 | D-BT01/037, D-BT01/043, D-BT01/053 +515 |
| 8 | mirrored | stride skill (Stride Step): its cost row is paid, then the G unit strides (Game.stride) |  | 31 | 6 | 0 | D-SS03/017, D-SS03/018, D-SS04/017 +28 |

## Keywords (header +0x18)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 4 | missing |  |  | 5 | 2 | 0 | D-BT04/SP41, D-BT12/064, D-SD06/015 +2 |
| 3 | missing |  |  | 3 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT12/040 |
| 1 | mirrored | Sentinel (deck-building marker) |  | 158 | 104 | 23 | BT01/011, BT01/015, BT01/019 +155 |
| 17 | mirrored | Regalis Piece: once per fight |  | 20 | 43 | 0 | D-BT08/033, D-PR/1014, D-PR/1015 +14 |
| 10 | mirrored | {i:27}-X gate: your vanguard is a {i:27} with X in its name |  | 90 | 22 | 0 | D-BT05/007, D-BT05/008, D-BT05/009 +85 |
| 20 | mirrored | {i:34}: once per fight (fighter +0x9a2c < 1) |  | 54 | 12 | 0 | D-PR/1058, D-PR/1062, DZ-BT01/001 +51 |
| 15 | mirrored | Generation Break 1: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 1 (0x140169670) |  | 12 | 5 | 0 | D-SS03/006, D-SS03/010, D-SS04/007 +9 |
| 9 | mirrored | Friend (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); filter 8 reads it) |  | 32 | 4 | 0 | D-LBT02/004, D-LBT02/007, D-LBT02/016 +29 |
| 22 | mirrored | Ritual N: grade 1 cards in your drop >= N (0x14016a1d0) |  | 8 | 3 | 0 | D-PR/1038, D-SS10/001, D-SS10/002 +5 |
| 23 | mirrored | Generation Break value + Ritual extra (active kind 2) |  | 3 | 3 | 0 | D-SS10/005, D-SS10/011, D-SS10/017 |
| 19 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 28 | 2 | 0 | D-SS05/011, D-SS05/012, D-SS05/013 +25 |
| 2 | mirrored | overDress {i:23}: the row's selects = the units it may stack on (Game.dress_moves); gate: never |  | 16 | 2 | 0 | D-BT01/001, D-BT01/011, D-BT01/SP01 +13 |
| 16 | mirrored | Generation Break 2: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 2 (0x140169670) |  | 16 | 2 | 0 | D-SS03/001, D-SS03/005, D-SS03/017 +13 |
| 11 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 10 | 2 | 0 | D-BT06/010, D-BT06/DSR01, D-BT06/FFR10 +7 |
| 14 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 9 | 2 | 0 | D-BT07/042, D-BT07/073, D-BT07/074 +6 |
| 7 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 5 | 2 | 0 | D-BT04/003, D-BT04/SP03, D-BT12/002 +2 |
| 8 | mirrored | Powerful (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 33 | 1 | 0 | D-LBT02/002, D-LBT02/008, D-LBT02/014 +30 |
| 5 | mirrored | gate: all face-up cards in your bind zone have odd grades (0x14016a2a0) |  | 31 | 1 | 0 | D-LBT01/002, D-LBT01/019, D-LBT01/032 +28 |
| 6 | mirrored | gate: all face-up cards in your bind zone have even grades (0x140168f60) |  | 28 | 1 | 0 | D-LBT01/002, D-LBT01/015, D-LBT01/034 +25 |
| 25 | mirrored | Overcharge (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 28 | 1 | 0 | D-PR/1143, D-PR/1269, D-PR/1270 +25 |
| 12 | mirrored | XoverDress {i:29}: one unit per select, all stacked (Game.dress_moves); gate: never |  | 18 | 1 | 0 | D-BT06/002, D-BT06/003, D-BT06/021 +15 |
| 18 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 7 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 +4 |
| 21 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 6 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +3 |
| 27 | mirrored | {i:40} (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 24 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 4 | 1 | 0 | D-PR/888, DZ-BT12/047, DZ-BT12/FR13 +1 |
| 26 | mirrored | Limit Break N gate |  | 415 | 0 | 5 | BT06/001, BT06/003, BT06/004 +347 |
| 40 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 20 | 0 | 0 | D-PR/1341, D-PR/1342, D-PR/1343 +17 |
| 31 | mirrored | Generation Break 3: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 3 (0x140169670) |  | 18 | 0 | 0 | DZ-BT06/005, DZ-BT06/009, DZ-BT06/027 +15 |
| 13 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 9 | 0 | 0 | D-LBT03/007, D-LBT03/050, D-LBT03/FFR07 +6 |
| 41 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 7 | 0 | 0 | D-IB01/002, D-IB01/003, D-IB01/004 +4 |
| 32 | mirrored | once per fight (fighter +0x9a30 < 1) |  | 6 | 0 | 0 | DZ-SS11/001, DZ-SS11/002, DZ-SS11/003 +3 |
| 33 | mirrored | gate: never (a definition row) |  | 6 | 0 | 0 | DZ-SS11/001, DZ-SS11/002, DZ-SS11/003 +3 |
| 30 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 5 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +2 |
| 28 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 3 | 0 | 0 | DZ-SS02/001, DZ-SS02/008, DZ-SS02/018 |
| 29 | mirrored | Generation Break N: face-up G units in the G zone (+ 1 for a G unit vanguard) >= active value (0x140169670) |  | 2 | 0 | 0 | DZ-SS02/005, DZ-SS02/017 |
| 34 | mirrored | {i:43} (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 2 | 0 | 0 | DZ-SS11/007, DZ-SS11/FFR01 |

## Trigger events (triggers[].event, low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 53 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 7 | 0 | D-BT04/006, D-BT04/SP06 |
| 144 | inferred | retired from RC | dispatcher case 0x1402d52d6: this unit | 40 | 6 | 1 | BT01/034, BT02/034, BT02/035 +37 |
| 309 | inferred | placed on RC from hand outside the battle phase | dispatcher case 0x1402d60d7: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 13 | 6 | 0 | DZ-BT01/039, DZ-BT01/FR25, DZ-BT01/SR25 +10 |
| 117 | inferred | your vanguard is placed in the ride phase | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 5 | 0 | D-BT05/018, D-BT05/SP18, D-BT08/016 +2 |
| 92 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 4 | 0 | D-BT04/014, D-BT04/SP14 |
| 115 | missing |  | dispatcher case 0x1402d52d6: this unit | 8 | 3 | 0 | D-LBT01/022, D-LBT01/056, D-LBT01/057 +5 |
| 291 | missing |  | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 2 | 3 | 0 | D-PR/684, DZ-SS11/FFR03 |
| 18 | missing |  | dispatcher case 0x1402d52d6: this unit | 8 | 2 | 0 | D-BT04/SP36, D-SD06/001, D-SS11/SEC02 +5 |
| 322 | missing |  | dispatcher case 0x1402d65ae: [Effekseer::EffectImplemented::vf6], trigger_type_filter | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 99 | missing |  | dispatcher case 0x1402d52d6: this unit | 5 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT12/040 +2 |
| 17 | missing |  | dispatcher case 0x1402d5304: filters | 4 | 2 | 0 | D-BT04/SP41, D-SD06/015, DZ-BT07/071 +1 |
| 44 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 4 | 2 | 0 | D-BT02/006, D-BT02/SP06, D-PR/1513 +1 |
| 319 | missing |  | dispatcher case 0x1402d5dba: column, sub_140126030, sub_1402d6bd0 | cmp cx, word ptr [rax  | 3 | 2 | 0 | DZ-BT02/003, DZ-BT02/FFR03, DZ-BT02/SR03 |
| 39 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 2 | 0 | D-BT02/060, D-BT02/SP33 |
| 66 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 2 | 0 | D-BT04/010, D-BT04/SP10 |
| 56 | missing |  | dispatcher case 0x1402d583e: the source is your card | 1 | 2 | 0 | D-BT03/073 |
| 239 | inferred | your unit in the center column attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 2 | 0 | D-SS06/007 |
| 41 | inferred | this unit boosts a vanguard | dispatcher case 0x1402d52d6: this unit | 41 | 1 | 4 | BT01/055, BT02/023, BT02/051 +38 |
| 378 | missing |  | dispatcher case 0x1402d5b36: sub_1402d7250 | 8 | 1 | 0 | DZ-BT04/011, DZ-BT04/FFR11, DZ-BT04/SR23 +5 |
| 10 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-BT02/DSR02, D-SD03/001, D-SS01/SP13 +2 |
| 142 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-BT06/009, D-BT06/FFR09, D-PR/1385 +2 |
| 285 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 5 | 1 | 0 | D-LBT04/011, D-LBT04/FFR11, DZ-BT08/018 +2 |
| 387 | missing |  | dispatcher case 0x1402d52d6: this unit | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 388 | missing |  | dispatcher case 0x1402d52d6: this unit | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 428 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | DZ-BT07/007, DZ-BT07/FFR07, DZ-BT07/SEC03 +2 |
| 446 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | DZ-BT09/007, DZ-BT09/FFR07, DZ-BT09/SR15 +2 |
| 67 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 1 | 0 | D-BT04/012, D-BT04/104, D-BT04/SP12 +1 |
| 94 | inferred | end of the battle your named unit attacked (from hand) | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 1 | 0 | D-BT04/025, D-BT04/SP25, D-BT08/011 +1 |
| 430 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 1 | 0 | DZ-BT07/018, DZ-BT07/143, DZ-BT07/FFR18 +1 |
| 249 | missing |  | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT12/002, D-BT12/FFR02, D-BT12/SEC01 |
| 250 | missing |  | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT12/002, D-BT12/FFR02, D-BT12/SEC01 |
| 213 | inferred | your rear-guard is placed in front of this unit | dispatcher case 0x1402d5498: filters, column, sub_140126030 | 2 | 1 | 0 | D-BT09/012, D-BT09/FFR12 |
| 253 | missing |  | dispatcher case 0x1402d6672: no subject check | 2 | 1 | 0 | D-BT12/042, D-BT12/FR13 |
| 276 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 1 | 0 | D-BT13/032, D-BT13/FR28 |
| 292 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | D-LBT04/044, D-LBT04/FR27 |
| 392 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | DZ-BT05/051, DZ-BT05/FR16 |
| 126 | missing |  | dispatcher case 0x1402d56d3: the attacker, your opponent's card | 1 | 1 | 0 | D-SS02/021 |
| 127 | missing |  | dispatcher case 0x1402d56d3: the attacker, your opponent's card | 1 | 1 | 0 | D-SS02/021 |
| 204 | missing |  | dispatcher case 0x1402d5d0a: filters, sub_1402d6f00 | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/486 |
| 207 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/500 |
| 217 | missing |  | dispatcher case 0x1402d6672: no subject check | 1 | 1 | 0 | D-BT09/065 |
| 241 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-SS08/008 |
| 308 | missing |  | dispatcher case 0x1402d65f9: grade, filters | 1 | 1 | 0 | D-SS09/011 |
| 323 | missing |  | dispatcher case 0x1402d57b1: source check | 1 | 1 | 0 | DZ-BT02/077 |
| 447 | missing |  | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 1 | 1 | 0 | DZ-SS08/008 |
| 448 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | DZ-SS08/018 |
| 355 | missing |  | dispatcher case 0x1402d578c: source check | 8 | 0 | 0 | DZ-BT06/071, DZ-BT06/078, DZ-BT06/085 +5 |
| 408 | missing |  | dispatcher case 0x1402d5ba5: no subject check | 8 | 0 | 0 | DZ-BT05/056, DZ-BT05/FR29, DZ-BT11/040 +5 |
| 180 | missing |  | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | D-BT07/030, D-BT07/FR31, DZ-BT07/046 +4 |
| 216 | missing |  | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | D-BT09/048, D-BT09/079, D-BT09/080 +4 |
| 367 | missing |  | dispatcher case 0x1402d61b4: the source is your card, source check | movzx ecx, word ptr [ | 7 | 0 | 0 | D-PR/1071, D-PR/1072, D-PR/1250 +4 |
| 141 | missing |  | dispatcher case 0x1402d52d6: this unit | 6 | 0 | 0 | D-BT06/029, D-BT06/FR17, DZ-BT05/028 +3 |
| 298 | inferred | during your turn, your rear-guard to the drop zone | dispatcher case 0x1402d5404: your OTHER card | 6 | 0 | 1 | BT03/004, BT03/034, BT03/056 +3 |
| 60 | inferred | stands by a card's ability | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | D-BT03/095, D-PR/1441, D-PR/1442 +2 |
| 105 | missing |  | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT01/007, D-LBT01/061, D-LBT01/SP07 +2 |
| 168 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | D-LBT03/043, D-LBT03/FR16, DZ-BT11/041 +2 |
| 229 | missing |  | dispatcher case 0x1402d5971: effect source, source on VC | 5 | 0 | 0 | D-BT10/028, D-BT10/049, D-BT10/082 +2 |
| 359 | missing |  | dispatcher case 0x1402d624b: effect source, sub_1403195b0 | movzx eax, word ptr [rdx + 0x3 | 5 | 0 | 0 | D-SS11/086, DZ-BT10/021, DZ-BT10/074 +2 |
| 435 | missing |  | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 5 | 0 | 0 | DZ-BT07/030, DZ-BT07/FR01, DZ-BT07/SR04 +2 |
| 436 | missing |  | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 5 | 0 | 0 | D-PR/1400, D-PR/1401, DZ-BT07/030 +2 |
| 441 | missing |  | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 0 | 0 | D-PR/1359, DZ-BT07/074, DZ-BT07/137 +2 |
| 476 | missing |  |  | 5 | 0 | 0 | DZ-BT09/008, DZ-BT09/EXS02, DZ-BT09/FFR08 +2 |
| 582 | missing |  |  | 5 | 0 | 0 | DZ-BT09/EX10, DZ-BT09/EX11, DZ-BT09/EX12 +2 |
| 90 | missing |  | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-SS02/029, DZ-BT08/061, DZ-BT08/FR39 +1 |
| 97 | missing |  | dispatcher case 0x1402d62fa: filters, effect source, source on VC | movzx eax, word ptr [r | 4 | 0 | 0 | D-BT04/005, D-BT04/SP05, D-PR/1271 +1 |
| 209 | missing |  | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT09/057, DZ-BT02/023, DZ-BT02/FR09 +1 |
| 383 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | DZ-BT04/019, DZ-BT04/FR01, DZ-BT04/SR04 +1 |
| 389 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 4 | 0 | 0 | BT07/001, BT07/S01, BT08/020 +1 |
| 405 | missing |  | dispatcher case 0x1402d5b5d: column | 4 | 0 | 0 | DZ-BT05/059, DZ-BT05/FR32, DZ-BT10/058 +1 |
| 171 | inferred | your other unit is placed on RC from the drop zone | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | D-LBT03/022, D-LBT03/FR20, DZ-BT09/104 |
| 306 | missing |  | dispatcher case 0x1402d57c6: the source is your card, source check | 3 | 0 | 0 | DZ-BT01/035, DZ-BT01/FR17, DZ-BT01/SR18 |
| 326 | missing |  | dispatcher case 0x1402d539a: grade, filters, sub_140126030, sub_1402d8500 | 3 | 0 | 0 | D-PR/1398, D-PR/1399, DZ-BT02/113 |
| 327 | missing |  | dispatcher case 0x1402d539a: grade, filters, sub_140126030, sub_1402d8500 | 3 | 0 | 0 | D-PR/1398, D-PR/1399, DZ-BT02/113 |
| 340 | missing |  | dispatcher case 0x1402d6445: sub_1402d80c0 | 3 | 0 | 0 | DZ-BT03/036, DZ-BT03/FR32, DZ-BT03/SR32 |
| 350 | missing |  | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 3 | 0 | 0 | DZ-LBT01/022, DZ-LBT01/FR01, DZ-LBT01/SR20 |
| 364 | missing |  | dispatcher case 0x1402d5c2d: sub_1402d71b0 | 3 | 0 | 0 | DZ-SS01/020, DZ-SS01/022, DZ-SS01/024 |
| 402 | missing |  | dispatcher case 0x1402d583e: the source is your card | 3 | 0 | 0 | DZ-BT05/021, DZ-BT05/FR02, DZ-BT05/SR05 |
| 420 | missing |  | dispatcher case 0x1402d6551: sub_1402d7c20 | 3 | 0 | 0 | DZ-BT06/014, DZ-BT06/FFR10, DZ-BT06/SR28 |
| 421 | missing |  | dispatcher case 0x1402d59d1: effect source, source on VC, column | 3 | 0 | 0 | DZ-BT06/023, DZ-BT06/FR03, DZ-BT06/SR07 |
| 422 | missing |  | dispatcher case 0x1402d6643: sub_1402d6a40 | 3 | 0 | 0 | DZ-BT06/031, DZ-BT06/FR21, DZ-BT06/SR22 |
| 424 | missing |  | dispatcher case 0x1402d5a50: effect source, source on VC, column, your OTHER card | 3 | 0 | 0 | DZ-BT06/041, DZ-BT06/FR41, DZ-BT06/SR40 |
| 458 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT08/038, DZ-BT08/FR36, DZ-BT08/SR35 |
| 459 | missing |  | dispatcher case 0x1402d60f2: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 3 | 0 | 0 | DZ-BT08/066, DZ-BT08/FR48, DZ-BT12/094 |
| 466 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 3 | 0 | 0 | DZ-BT11/105, DZ-SS11/009, DZ-SS11/FFR04 |
| 475 | missing |  |  | 3 | 0 | 0 | DZ-BT09/039, DZ-BT09/FR41, DZ-BT09/SR38 |
| 478 | missing |  |  | 3 | 0 | 0 | D-IB01/003, D-IB01/004, D-IB01/T01 |
| 479 | missing |  |  | 3 | 0 | 0 | D-IB01/002, D-IB01/003, D-IB01/T01 |
| 481 | missing |  |  | 3 | 0 | 0 | DZ-BT10/021, DZ-BT10/FR03, DZ-BT10/SR06 |
| 482 | missing |  |  | 3 | 0 | 0 | DZ-BT10/002, DZ-BT10/FFR02, DZ-BT10/SR02 |
| 540 | missing |  |  | 3 | 0 | 0 | DZ-BT11/011, DZ-BT11/FFR11, DZ-BT11/SR23 |
| 552 | missing |  |  | 3 | 0 | 0 | DZ-BT11/028, DZ-BT11/FR18, DZ-BT11/SR19 |
| 560 | missing |  |  | 3 | 0 | 0 | DZ-BT09/EX08, DZ-BT11/EX03, DZ-BT11/EXS03 |
| 613 | missing |  |  | 3 | 0 | 0 | DZ-LBT02/008, DZ-LBT02/FFR08, DZ-LBT02/SR08 |
| 614 | missing |  |  | 3 | 0 | 0 | DZ-LBT02/011, DZ-LBT02/FFR11, DZ-LBT02/SR11 |
| 630 | missing |  |  | 3 | 0 | 0 | DZ-LBT02/024, DZ-LBT02/FR04, DZ-LBT02/SR22 |
| 29 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT01/001, D-BT01/SP01 |
| 139 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT06/026, D-BT06/FR10 |
| 155 | missing |  | dispatcher case 0x1402d5fdb: grade, filters, sub_140116890, sub_1401181e0, sub_140117490 | | 2 | 0 | 0 | D-BT06/037, D-BT06/FR05 |
| 156 | missing |  | dispatcher case 0x1402d5fdb: grade, filters, sub_140116890, sub_1401181e0, sub_140117490 | | 2 | 0 | 0 | D-BT06/037, D-BT06/FR05 |
| 166 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-LBT03/040, D-LBT03/FR12 |
| 169 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-LBT03/049, D-LBT03/FR30 |
| 172 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-LBT03/017, D-LBT03/FR09 |
| 174 | missing |  | dispatcher case 0x1402d5625: column, the source is your card | 2 | 0 | 0 | D-BT07/003, D-BT07/FFR03 |
| 177 | missing |  | dispatcher case 0x1402d577c: the source is your card, source check | 2 | 0 | 0 | D-BT07/080, DZ-BT11/072 |
| 215 | missing |  | dispatcher case 0x1402d637d: the source is your card | cmp word ptr [rcx + 0x33d8], ax; cm | 2 | 0 | 0 | D-BT09/017, D-BT09/FR01 |
| 219 | missing |  | dispatcher case 0x1402d5829: the source is your card | 2 | 0 | 0 | D-BT09/027, D-BT09/FR19 |
| 226 | missing |  | dispatcher case 0x1402d5d74: column | cmp cx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | D-BT10/016, D-BT10/FR01 |
| 227 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT10/017, D-BT10/FR02 |
| 228 | missing |  | dispatcher case 0x1402d58b6: the source is your card | 2 | 0 | 0 | D-BT10/034, D-BT10/FR35 |
| 232 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 2 | 0 | 0 | D-BT10/076, D-BT10/077 |
| 287 | missing |  | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | D-LBT04/031, D-LBT04/FR14 |
| 289 | missing |  | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | D-LBT04/043, D-LBT04/FR26 |
| 325 | missing |  | dispatcher case 0x1402d58cb: the source is your card, column | 2 | 0 | 0 | DZ-BT02/090, DZ-BT09/080 |
| 346 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | BT05/071, PR/0018 |
| 351 | missing |  | dispatcher case 0x1402d60bc: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 2 | 0 | 0 | DZ-LBT01/046, DZ-LBT01/FR24 |
| 352 | missing |  | dispatcher case 0x1402d60bc: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 2 | 0 | 0 | DZ-LBT01/046, DZ-LBT01/FR24 |
| 354 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | DZ-LBT01/059, DZ-LBT01/FR37 |
| 393 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | DZ-BT05/048, DZ-BT05/FR13 |
| 394 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | BT07/067, BT07/071 |
| 400 | missing |  | dispatcher case 0x1402d5829: the source is your card | 2 | 0 | 0 | DZ-BT05/053, DZ-BT05/FR22 |
| 406 | missing |  | dispatcher case 0x1402d5b81: column | 2 | 0 | 0 | DZ-BT05/058, DZ-BT05/FR31 |
| 416 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | BT08/031, BT08/033 |
| 425 | missing |  | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | DZ-BT06/054, DZ-BT06/FR18 |
| 433 | missing |  | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | DZ-BT07/088, DZ-BT07/FR38 |
| 449 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 451 | missing |  | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | DZ-BT08/053, DZ-BT08/FR23 |
| 457 | missing |  | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | DZ-BT08/045, DZ-BT08/FR07 |
| 477 | missing |  |  | 2 | 0 | 0 | DZ-BT09/059, DZ-BT09/FR37 |
| 480 | missing |  |  | 2 | 0 | 0 | DZ-BT10/062, DZ-BT10/FR40 |
| 542 | missing |  |  | 2 | 0 | 0 | DZ-BT11/047, DZ-BT11/FR13 |
| 580 | missing |  |  | 2 | 0 | 0 | DZ-BT11/043, DZ-BT11/FR05 |
| 581 | missing |  |  | 2 | 0 | 0 | DZ-BT11/066, DZ-BT11/FR48 |
| 610 | missing |  |  | 2 | 0 | 0 | DZ-LBT02/058, DZ-LBT02/FR36 |
| 45 | missing |  | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | D-BT02/086 |
| 57 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT03/076 |
| 73 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 1 | 0 | 0 | D-BT03/039 |
| 91 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-SS02/032 |
| 112 | missing |  | dispatcher case 0x1402d5585: filters, column, fighter_of, record_in_zone, your OTHER card | 1 | 0 | 0 | D-LBT02/042 |
| 113 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-LBT01/077 |
| 146 | missing |  | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 1 | 0 | 0 | D-BT06/079 |
| 189 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT08/059 |
| 205 | missing |  | dispatcher case 0x1402d58b6: the source is your card | 1 | 0 | 0 | D-PR/488 |
| 231 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-SS04/002 |
| 233 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-SS04/011 |
| 237 | missing |  | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | D-BT10/094 |
| 254 | missing |  | dispatcher case 0x1402d6155: effect source, owner | movzx eax, word ptr [rdx + 0x33d8] | 1 | 0 | 0 | D-BT11/062 |
| 263 | missing |  | dispatcher case 0x1402d5853: the source is your card, grade, filters | 1 | 0 | 0 | D-BT12/096 |
| 265 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT11/068 |
| 279 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT13/064 |
| 311 | missing |  | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | EB01/025 |
| 314 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | EB01/035 |
| 315 | missing |  | dispatcher case 0x1402d57a1: the source is your card, source check | 1 | 0 | 0 | DZ-BT01/108 |
| 343 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | BT04/076 |
| 344 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT03/123 |
| 360 | missing |  | dispatcher case 0x1402d648f: sub_1402d7e20 | 1 | 0 | 0 | D-SS11/088 |
| 366 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-PR/704 |
| 409 | missing |  | dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this  | 1 | 0 | 0 | DZ-BT05/100 |
| 410 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | DZ-SS03/007 |
| 411 | missing |  | dispatcher case 0x1402d60d7: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 1 | 0 | 0 | DZ-SS03/006 |
| 412 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | DZ-SS03/006 |
| 413 | missing |  | dispatcher case 0x1402d6507: sub_1402d8300 | 1 | 0 | 0 | DZ-SS03/010 |
| 414 | missing |  | dispatcher case 0x1402d5ae1: effect source, source on VC | 1 | 0 | 0 | DZ-SS03/T01 |
| 418 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | BT08/067 |
| 419 | missing |  | dispatcher case 0x1402d56c2: sub_1402d74b0 | 1 | 0 | 0 | BT09/042 |
| 423 | missing |  | dispatcher case 0x1402d5e1c: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT06/102 |
| 437 | missing |  | dispatcher case 0x1402d621e: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT07/098 |
| 454 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT08/089 |
| 463 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-SS11/023 |
| 470 | missing |  |  | 1 | 0 | 0 | DZ-BT09/071 |
| 471 | missing |  |  | 1 | 0 | 0 | D-IB01/002 |
| 611 | missing |  |  | 1 | 0 | 0 | DZ-LBT02/079 |
| 5 | mirrored | rode upon | dispatcher case 0x1402d52d6: this unit | 505 | 113 | 20 | BT01/003, BT01/016, BT01/027 +489 |
| 6 | mirrored | placed on GC | dispatcher case 0x1402d52d6: this unit | 411 | 104 | 23 | BT01/011, BT01/015, BT01/019 +408 |
| 2 | mirrored | placed on RC | dispatcher case 0x1402d52d6: this unit | 1370 | 92 | 22 | BT01/002, BT01/007, BT01/039 +1367 |
| 21 | mirrored | end of the battle this unit boosted | dispatcher case 0x1402d52d6: this unit | 225 | 86 | 0 | BT09/042, BT12/083, BT13/039 +222 |
| 3 | mirrored | this unit attacks | dispatcher case 0x1402d52d6: this unit | 1028 | 80 | 17 | BT01/018, BT01/020, BT01/033 +1013 |
| 11 | mirrored | end of the battle this unit attacked | dispatcher case 0x1402d52d6: this unit | 304 | 47 | 1 | BT11/005, BT11/S05, BT12/001 +301 |
| 12 | mirrored | this unit attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 541 | 38 | 6 | BT02/004, BT02/S04, BT04/010 +501 |
| 7 | mirrored | this unit boosts | dispatcher case 0x1402d52d6: this unit | 290 | 38 | 6 | BT01/027, BT01/031, BT01/032 +287 |
| 1 | mirrored | placed on VC | dispatcher case 0x1402d52d6: this unit | 282 | 30 | 19 | BT01/002, BT01/007, BT01/039 +277 |
| 4 | mirrored | placed by riding on a named card | dispatcher case 0x1402d52d6: this unit | 107 | 29 | 0 | BT12/031, BT14/021, D-BT04/SP37 +104 |
| 19 | mirrored | placed on RC from hand | dispatcher case 0x1402d52d6: this unit | 244 | 26 | 0 | D-BT01/024, D-BT01/SP24, D-BT02/022 +241 |
| 16 | mirrored | delayed: end of that battle | dispatcher case 0x1402d6672: no subject check | 236 | 24 | 1 | BT01/020, BT01/074, BT08/007 +232 |
| 173 | mirrored | this unit is rode upon (grade compare on the rider) | dispatcher case 0x1402d52d6: this unit | 83 | 24 | 0 | D-BT09/075, D-BT11/058, D-BT11/063 +80 |
| 35 | mirrored | delayed / given: end of that turn | dispatcher case 0x1402d6672: no subject check | 301 | 22 | 7 | BT01/027, BT01/032, BT01/S11 +294 |
| 70 | mirrored | beginning of your end phase | dispatcher case 0x1402d6672: no subject check | 147 | 19 | 0 | BT07/015, BT08/041, BT13/019 +144 |
| 132 | mirrored | this card is discarded during your ride phase | dispatcher case 0x1402d5e49: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 55 | 13 | 0 | D-BT10/002, D-BT10/006, D-BT10/008 +52 |
| 13 | mirrored | put into the order zone | dispatcher case 0x1402d52d6: this unit | 38 | 13 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +35 |
| 24 | mirrored | this unit's attack hits | dispatcher case 0x1402d52d6: this unit | 103 | 12 | 9 | BT01/009, BT01/017, BT01/025 +99 |
| 165 | mirrored | this unit attacks a grade N unit | dispatcher case 0x1402d52d6: this unit | 114 | 11 | 0 | BT14/081, D-BT07/006, D-BT07/FFR06 +111 |
| 164 | mirrored | this unit boosts a vanguard (grade compare on the boosted unit) | dispatcher case 0x1402d52d6: this unit | 47 | 11 | 0 | D-LBT03/023, D-LBT03/024, D-LBT03/FR22 +44 |
| 9 | mirrored | beginning of your ride phase | dispatcher case 0x1402d6672: no subject check | 37 | 11 | 0 | BT03/007, BT03/036, BT03/038 +34 |
| 22 | mirrored | this card is discarded during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 112 | 10 | 0 | D-BT01/041, D-BT01/045, D-BT02/012 +109 |
| 58 | mirrored | beginning of your main phase | dispatcher case 0x1402d6672: no subject check | 66 | 10 | 8 | BT01/009, BT01/013, BT01/028 +63 |
| 38 | mirrored | at the beginning of your battle phase (FightBtlStartStep, battle number 1, no card) | dispatcher case 0x1402d6672: no subject check | 83 | 9 | 0 | D-BT02/026, D-BT09/005, D-BT09/035 +80 |
| 14 | mirrored | this unit's attack hits a vanguard | dispatcher case 0x1402d52d6: this unit | 203 | 8 | 8 | BT02/008, BT02/S08, BT04/005 +195 |
| 25 | mirrored | your vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 44 | 8 | 0 | D-BT01/026, D-BT03/035, D-BT04/001 +41 |
| 68 | mirrored | this unit is placed on RC during your main phase | dispatcher case 0x1402d52d6: this unit | 39 | 7 | 0 | BT07/052, BT08/042, D-BT04/019 +36 |
| 284 | mirrored | this card is discarded for the ride deck's cost (FightActPhaseUseRideDeck) | dispatcher case 0x1402d52d6: this unit | 25 | 7 | 0 | D-PR/858, DZ-BT01/003, DZ-BT01/018 +22 |
| 47 | mirrored | put into the drop zone from GC | dispatcher case 0x1402d52d6: this unit | 61 | 6 | 0 | BT01/073, BT01/076, BT02/078 +58 |
| 186 | mirrored | your G unit strides (FightActStride) | dispatcher case 0x1402d52f0: your card (this one too) | 26 | 6 | 0 | D-SS03/001, D-SS03/018, D-SS04/001 +23 |
| 102 | mirrored | this unit is placed on RC by a card's ability | dispatcher case 0x1402d52d6: this unit | 19 | 6 | 0 | D-BT05/017, D-BT05/080, D-BT05/SP17 +16 |
| 159 | mirrored | your other unit is placed in this unit's column | dispatcher case 0x1402d545c: filters, column | 9 | 6 | 0 | D-LBT03/014, D-LBT03/FFR14, DZ-BT03/027 +6 |
| 101 | mirrored | this unit is rode upon by a grade 3 unit | dispatcher case 0x1402d52d6: this unit | 3 | 6 | 0 | D-BT05/047, D-BT05/SP35, D-SS10/002 |
| 160 | mirrored | end of the battle this unit boosted a rear-guard | dispatcher case 0x1402d52d6: this unit | 3 | 6 | 0 | D-LBT03/014, D-LBT03/FFR14, DZ-SS11/021 |
| 26 | mirrored | this unit intercepts | dispatcher case 0x1402d52d6: this unit | 83 | 5 | 1 | BT02/041, BT02/049, BT02/056 +80 |
| 123 | mirrored | end of the battle this unit attacked a vanguard | dispatcher case 0x1402d52d6: this unit | 73 | 5 | 0 | BT09/024, BT09/025, BT09/027 +70 |
| 252 | mirrored | this unit is placed on RC other than during the battle phase | dispatcher case 0x1402d52d6: this unit | 47 | 5 | 0 | D-BT11/029, D-BT11/FR26, D-BT12/032 +44 |
| 283 | mirrored | placed on GC from hand | dispatcher case 0x1402d52d6: this unit | 40 | 5 | 0 | BT14/011, BT14/012, BT14/013 +37 |
| 43 | mirrored | this unit boosts a rear-guard | dispatcher case 0x1402d52d6: this unit | 23 | 5 | 0 | BT10/101, BT16/053, BT16/138 +20 |
| 100 | mirrored | this vanguard is attacked | dispatcher case 0x1402d52d6: this unit | 17 | 5 | 0 | D-BT05/012, D-BT05/SP12, D-LBT04/002 +14 |
| 23 | mirrored | a trigger unit is revealed by your trigger check (FightActPhaseTriggerCheck; your card, this one too) | dispatcher case 0x1402d52f0: your card (this one too) | 16 | 5 | 0 | D-BT01/008, D-BT01/048, D-BT01/096 +13 |
| 71 | mirrored | your opponent's rear-guard is retired during your turn (FightActRetreat) | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 12 | 5 | 0 | BT16/044, BT16/045, BT16/112 +9 |
| 30 | mirrored | an attack this unit boosted hits a vanguard | dispatcher case 0x1402d52d6: this unit | 91 | 4 | 3 | BT04/007, BT04/072, BT04/078 +88 |
| 54 | mirrored | this unit is boosted by | dispatcher case 0x1402d52d6: this unit | 68 | 4 | 3 | BT01/029, BT02/009, BT02/038 +65 |
| 27 | mirrored | during your main phase, an opponent's rear-guard is put into the drop zone | dispatcher case 0x1402d5f05: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 24 | 4 | 2 | BT02/005, BT02/016, BT02/S05 +21 |
| 69 | mirrored | this unit {STAND}s by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 24 | 4 | 0 | D-BT04/026, D-BT04/097, D-BT04/103 +21 |
| 111 | mirrored | your unit is attacked | dispatcher case 0x1402d52f0: your card (this one too) | 19 | 4 | 0 | D-BT06/087, D-LBT01/063, D-PR/1229 +16 |
| 187 | mirrored | this card is discarded for the cost of Stride | dispatcher case 0x1402d52d6: this unit | 18 | 4 | 0 | D-PR/1034, D-PR/1038, D-PR/1075 +15 |
| 299 | mirrored | end of the battle this unit attacked (grade on the attacked unit) | dispatcher case 0x1402d52d6: this unit | 17 | 4 | 0 | D-PR/1062, DZ-BT01/001, DZ-BT01/FFR01 +14 |
| 84 | mirrored | your other rear-guard attacks a vanguard | dispatcher case 0x1402d5404: your OTHER card | 2 | 4 | 0 | D-BT03/050, D-BT03/SP28 |
| 301 | mirrored | this unit is retired from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 23 | 3 | 0 | DZ-BT01/002, DZ-BT01/FFR02, DZ-BT01/SR02 +20 |
| 52 | mirrored | your unit is placed on RC | dispatcher case 0x1402d52f0: your card (this one too) | 19 | 3 | 0 | D-BT03/043, D-BT03/061, D-BT03/063 +16 |
| 48 | mirrored | this unit is put into soul from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 17 | 3 | 0 | D-BT03/016, D-BT03/072, D-BT03/078 +14 |
| 81 | mirrored | placed on RC from the drop zone | dispatcher case 0x1402d52d6: this unit | 13 | 3 | 0 | BT13/037, BT13/085, D-BT04/109 +10 |
| 136 | mirrored | this unit is placed on VC by a {i:28} ability, as the vanguard (0x140315f45) | dispatcher case 0x1402d52f0: your card (this one too) | 8 | 3 | 0 | D-BT09/011, D-BT09/032, D-BT09/FFR11 +5 |
| 116 | mirrored | a unit is placed in this unit's column (your card) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 3 | 0 | D-LBT02/020, D-LBT02/SP20, DZ-LBT02/010 +2 |
| 230 | mirrored | your grade N unit is placed on VC | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 3 | 0 | BT06/076, BT07/039, D-SS04/002 +2 |
| 329 | mirrored | this unit is retired during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 5 | 3 | 0 | D-SS10/011, DZ-BT07/018, DZ-BT07/143 +2 |
| 85 | mirrored | this unit is rode upon by a grade 2 unit (ride act 0x14033aee0) | dispatcher case 0x1402d52d6: this unit | 2 | 3 | 0 | D-BT05/051, D-BT05/SP40 |
| 72 | mirrored | you play an order (FightActAbilityPlayOrder; your card) | dispatcher case 0x1402d52f0: your card (this one too) | 55 | 2 | 0 | D-BT03/010, D-BT03/SP10, D-BT11/037 +52 |
| 28 | mirrored | an attack hits in the battle this unit boosted | dispatcher case 0x1402d52d6: this unit | 49 | 2 | 4 | BT01/069, BT02/044, BT02/072 +46 |
| 150 | mirrored | your vanguard attacks (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 48 | 2 | 0 | D-LBT04/054, D-LBT04/FR37, D-PR/1121 +42 |
| 163 | mirrored | this card is put into the order zone | dispatcher case 0x1402d52d6: this unit | 23 | 2 | 0 | D-LBT03/050, D-LBT03/FR37, D-PR/666 +20 |
| 251 | mirrored | this unit is placed on RC not by a unit's ability | dispatcher case 0x1402d52d6: this unit | 23 | 2 | 0 | D-BT11/003, D-BT11/006, D-BT11/012 +20 |
| 110 | mirrored | placed on RC during your battle phase | dispatcher case 0x1402d52d6: this unit | 16 | 2 | 0 | BT10/098, BT16/135, D-LBT01/042 +13 |
| 42 | mirrored | your vanguard is placed | dispatcher case 0x1402d52f0: your card (this one too) | 14 | 2 | 0 | D-BT02/075, D-BT04/038, D-BT10/070 +11 |
| 134 | mirrored | this unit boosts (grade on the boosted unit) | dispatcher case 0x1402d52d6: this unit | 11 | 2 | 0 | D-BT11/061, D-BT11/072, D-BT11/079 +8 |
| 135 | mirrored | this unit is placed on VC by a {i:28} (keyword 11) ability (vanguard_placed_events 0x140315f1a) | dispatcher case 0x1402d52d6: this unit | 11 | 2 | 0 | D-BT06/011, D-BT06/FFR11, D-BT07/011 +8 |
| 121 | mirrored | end of the battle this unit boosted a vanguard | dispatcher case 0x1402d52d6: this unit | 10 | 2 | 0 | D-BT07/017, D-BT07/033, D-BT07/082 +7 |
| 293 | mirrored | your other rear-guard in this unit's column {STAND}s by an ability | dispatcher case 0x1402d545c: filters, column | 9 | 2 | 0 | D-LBT04/053, D-LBT04/FR36, D-PR/1283 +6 |
| 222 | mirrored | your card is put into soul by your card's ability | dispatcher case 0x1402d5829: the source is your card | 8 | 2 | 0 | D-PR/518, DZ-BT02/047, DZ-BT02/FR13 +5 |
| 63 | mirrored | your other unit attacks | dispatcher case 0x1402d5404: your OTHER card | 7 | 2 | 0 | D-BT03/116, D-BT03/119, D-BT11/093 +4 |
| 183 | mirrored | this card is operated | dispatcher case 0x1402d52d6: this unit | 7 | 2 | 0 | D-BT07/042, D-BT07/073, D-BT07/074 +4 |
| 49 | mirrored | end of the battle this unit attacked a rear-guard | dispatcher case 0x1402d52d6: this unit | 6 | 2 | 0 | BT15/004, BT15/S04, D-BT03/023 +3 |
| 98 | mirrored | you play a normal order | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 2 | 0 | D-BT04/015, D-BT04/SP15, D-LBT03/002 +2 |
| 275 | mirrored | your card is put into your order zone (grade compare) | dispatcher case 0x1402d53f0: sub_1402d79a0 | 5 | 2 | 0 | D-BT12/047, D-BT12/077, D-BT12/FR22 +2 |
| 297 | mirrored | this unit {STAND}s | dispatcher case 0x1402d52d6: this unit | 5 | 2 | 0 | D-PR/1227, D-PR/1228, DZ-BT02/076 +2 |
| 357 | mirrored | end of the battle your back row rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 2 | 0 | DZ-BT06/FFR09, DZ-BT06/SEC05, DZ-BT06/SR27 +1 |
| 20 | mirrored | an order of category 2 (World) is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 2 | 0 | D-BT01/039, D-BT01/SP31 |
| 51 | mirrored | this unit is placed on the back row center RC from the drop zone | dispatcher case 0x1402d52d6: this unit | 2 | 2 | 0 | D-BT04/003, D-BT04/SP03 |
| 179 | mirrored | placed on VC by a {i:28} ability (0x140315f64) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 2 | 0 | D-BT07/027, D-BT07/FR24 |
| 50 | mirrored | your grade 3 or greater vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 2 | 0 | D-BT03/029 |
| 181 | mirrored | your unit {STAND}s by your card's effect | dispatcher case 0x1402d583e: the source is your card | 1 | 2 | 0 | D-BT07/058 |
| 154 | mirrored | this card becomes an originalDress (FightActAppendDressOwner) | dispatcher case 0x1402d52d6: this unit | 24 | 1 | 0 | D-BT06/023, D-BT06/036, D-BT06/060 +21 |
| 373 | mirrored | this unit is put into soul from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 23 | 1 | 0 | DZ-BT04/024, DZ-BT04/063, DZ-BT04/082 +20 |
| 129 | mirrored | end of the battle your vanguard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 21 | 1 | 0 | D-BT06/028, D-BT06/FR16, D-BT07/065 +18 |
| 149 | mirrored | this unit attacks without a boost | dispatcher case 0x1402d52d6: this unit | 21 | 1 | 0 | D-BT06/073, D-LBT04/009, D-LBT04/FFR09 +18 |
| 65 | mirrored | this unit attacks a vanguard (grade on it) | dispatcher case 0x1402d52d6: this unit | 18 | 1 | 0 | D-BT03/001, D-BT03/SP01, D-BT05/086 +15 |
| 266 | mirrored | beginning of your attack step | dispatcher case 0x1402d6672: no subject check | 18 | 1 | 1 | BT03/020, BT03/S12, BT04/004 +15 |
| 76 | mirrored | this unit {STAND}s by your card's ability (filter on the source) | dispatcher case 0x1402d52d6: this unit | 15 | 1 | 0 | D-BT04/050, D-BT13/054, D-BT13/FR38 +12 |
| 87 | mirrored | this unit is placed on RC by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 15 | 1 | 0 | D-BT05/057, D-BT11/020, D-BT11/FR09 +12 |
| 107 | mirrored | end of the battle this unit attacked while boosted | dispatcher case 0x1402d52d6: this unit | 15 | 1 | 0 | D-BT08/028, D-BT08/FR23, D-LBT01/012 +12 |
| 143 | mirrored | the Set order you played from hand is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 15 | 1 | 0 | D-BT06/008, D-BT06/FFR08, D-BT09/009 +12 |
| 61 | mirrored | this unit is placed on RC during your turn | dispatcher case 0x1402d52d6: this unit | 12 | 1 | 0 | D-BT03/102, DZ-BT02/022, DZ-BT02/FR04 +9 |
| 80 | mirrored | a unit in this unit's column attacks | dispatcher case 0x1402d545c: filters, column | 12 | 1 | 0 | D-BT03/024, D-BT03/SP24, D-BT07/047 +9 |
| 64 | mirrored | another of your units is placed on RC | dispatcher case 0x1402d5404: your OTHER card | 11 | 1 | 1 | BT03/041, BT03/048, BT03/055 +8 |
| 46 | mirrored | your unit attacks | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 1 | 0 | BT06/036, D-PR/243, D-SS01/005 +7 |
| 175 | mirrored | this unit is placed on RC from hand during your main phase | dispatcher case 0x1402d52d6: this unit | 10 | 1 | 0 | D-BT07/004, D-BT07/FFR04, D-BT13/067 +7 |
| 206 | mirrored | you soul blast N or more at the same time for your vanguard's cost | dispatcher case 0x1402d583e: the source is your card | 10 | 1 | 0 | D-BT07/006, D-BT07/FFR06, D-BT10/023 +7 |
| 244 | mirrored | your vanguard is attacked (grade) | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 1 | 0 | D-LBT04/054, D-LBT04/FR37, D-PR/629 +7 |
| 245 | mirrored | this unit {STAND}s by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 10 | 1 | 0 | DZ-BT01/099, DZ-BT05/007, DZ-BT05/FFR07 +7 |
| 153 | mirrored | this unit is placed on RC by {i:29} | dispatcher case 0x1402d52d6: this unit | 9 | 1 | 0 | D-BT06/021, D-BT06/FR01, D-BT10/003 +6 |
| 182 | mirrored | you operate a card (FightActOperation; your card) | dispatcher case 0x1402d52f0: your card (this one too) | 7 | 1 | 0 | D-BT07/007, D-BT07/040, D-BT07/FFR07 +4 |
| 224 | mirrored | this unit in the {i:29} state attacks | dispatcher case 0x1402d52d6: this unit | 7 | 1 | 0 | D-BT10/003, D-BT10/FFR03, D-BT10/SEC01 +4 |
| 369 | mirrored | during your battle phase, your unit stands | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 7 | 1 | 0 | D-PR/891, DZ-BT09/026, DZ-BT09/FR13 +4 |
| 193 | mirrored | during your turn, THIS card is put into the drop zone from the soul (exe case 0x1402d5cad; retail D-BT08/012) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 6 | 1 | 0 | D-BT08/012, D-BT08/013, D-BT08/027 +3 |
| 375 | mirrored | your vanguard attacks (grade on the attacked unit) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-PR/1269, D-PR/1270, DZ-BT04/003 +2 |
| 128 | mirrored | this card is bound | dispatcher case 0x1402d52d6: this unit | 4 | 1 | 0 | D-LBT01/005, D-LBT01/SP05, DZ-BT10/101 +1 |
| 194 | mirrored | a unit in this unit's column {STAND}s (your card) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 4 | 1 | 0 | D-BT08/016, D-BT08/FFR16, DZ-BT09/043 +1 |
| 331 | mirrored | this unit is put from RC into soul during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 4 | 1 | 0 | D-PR/996, DZ-BT03/003, DZ-BT03/FFR03 +1 |
| 93 | mirrored | this unit attacks a grade 3 or greater unit | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT05/087, D-BT06/008, D-BT06/FFR08 |
| 271 | mirrored | this unit in the {i:29} state {STAND}s by an ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 3 | 1 | 0 | D-BT13/001, D-BT13/FFR01, D-BT13/SEC01 |
| 277 | mirrored | this unit is placed by riding from a unit in the {i:35} state | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 |
| 278 | mirrored | this unit attacks without a boost in the {i:35} state | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 |
| 320 | mirrored | this unit is bound from RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 1 | 0 | DZ-BT02/012, DZ-BT02/FFR12, DZ-BT02/SR24 |
| 130 | mirrored | end of the battle your back row center rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 1 | 0 | D-BT08/026, D-PR/327 |
| 214 | mirrored | your unit is placed on RC by your vanguard's ability during the ride phase | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 1 | 0 | D-BT09/014, D-BT09/FFR14 |
| 225 | mirrored | a trigger unit is revealed by the drive check of the battle this unit attacked | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 2 | 1 | 0 | D-BT10/011, D-BT10/FFR11 |
| 259 | mirrored | this unit is put from RC into soul during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 1 | 0 | D-BT11/017, D-BT11/FR02 |
| 273 | mirrored | this unit is placed on RC from the deck during your turn | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | D-BT13/003, D-BT13/FFR03 |
| 274 | mirrored | your Product is operated by another card's ability (the event card is the source) | dispatcher case 0x1402d5404: your OTHER card | 2 | 1 | 0 | D-BT13/009, D-BT13/FFR09 |
| 312 | mirrored | this card is operated during your battle phase by your vanguard's ability (source filter / grade) | dispatcher case 0x1402d63c5: sub_1402d7250 | cmp word ptr [rcx + 0x33d8], ax; cmp dword pt | 2 | 1 | 0 | DZ-BT01/062, DZ-BT01/FR24 |
| 74 | mirrored | your opponent's unit is placed on RC | dispatcher case 0x1402d5386: your opponent's card | 1 | 1 | 0 | D-BT04/043 |
| 77 | mirrored | this unit is placed on a back row RC | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-BT04/055 |
| 78 | mirrored | your rear-guard {STAND}s | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 1 | 0 | D-BT04/073 |
| 133 | mirrored | this unit is placed on a front row RC from hand | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-TD01/016 |
| 184 | mirrored | your grade 3 or greater vanguard is placed by riding (the old vanguard: grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 1 | 0 | D-BT07/073 |
| 191 | mirrored | this card is put into soul by your card's ability during your turn | dispatcher case 0x1402d61b4: the source is your card, source check | movzx ecx, word ptr [ | 1 | 1 | 0 | D-BT08/064 |
| 203 | mirrored | this card is put into soul from the deck or RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/486 |
| 208 | mirrored | this card is put into the drop zone from the order zone during your turn (FightActPutDrop) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/500 |
| 243 | mirrored | your other unit is placed on RC from the bind zone | dispatcher case 0x1402d5404: your OTHER card | 1 | 1 | 0 | D-PR/629 |
| 300 | mirrored | your G unit strides (FightActStride) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 1 | 0 | D-SS09/001 |
| 302 | mirrored | your unit attacks (grade, filters) | dispatcher case 0x1402d65f9: grade, filters | 1 | 1 | 0 | D-SS09/002 |
| 330 | mirrored | forerunner (same clan rides this) | dispatcher case 0x1402d52d6: this unit | 109 | 0 | 4 | BT09/028, BT09/038, BT09/051 +106 |
| 269 | mirrored | this unit's drive check reveals | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 37 | 0 | 2 | BT01/008, BT01/S07, BT02/009 +34 |
| 288 | mirrored | returned to hand from RC | dispatcher case 0x1402d52d6: this unit | 35 | 0 | 0 | D-LBT04/035, D-LBT04/FR18, D-LBT04/MSP05 +32 |
| 341 | mirrored | your vanguard is placed during your ride phase | dispatcher case 0x1402d5e75: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 31 | 0 | 0 | D-PR/1000, D-PR/1008, D-PR/1010 +28 |
| 210 | mirrored | placed on RC from the deck | dispatcher case 0x1402d52d6: this unit | 26 | 0 | 0 | BT07/007, BT07/020, BT07/041 +23 |
| 118 | mirrored | this unit attacks while boosted (the filter reads the booster) | dispatcher case 0x1402d52d6: this unit | 19 | 0 | 0 | D-BT06/071, D-BT11/066, D-PR/084 +16 |
| 119 | mirrored | your other unit is placed on VC (exe: dispatcher sub_1402d7b10) | dispatcher case 0x1402d5404: your OTHER card | 19 | 0 | 1 | BT10/043, BT10/053, BT10/062 +16 |
| 161 | mirrored | this unit is placed on RC by your vanguard's ability (grade on the source) | dispatcher case 0x1402d52d6: this unit | 18 | 0 | 0 | D-LBT03/016, D-LBT03/038, D-LBT03/FR03 +15 |
| 429 | mirrored | this unit is placed on RC from hand not by a unit's ability | dispatcher case 0x1402d52d6: this unit | 18 | 0 | 0 | DZ-BT07/002, DZ-BT07/005, DZ-BT07/008 +15 |
| 201 | mirrored | this unit is put into soul from RC | dispatcher case 0x1402d52d6: this unit | 17 | 0 | 0 | D-BT08/040, D-BT08/FR13, D-BT09/041 +14 |
| 390 | mirrored | during your end phase, this unit from RC to the drop zone | dispatcher case 0x1402d52d6: this unit | 17 | 0 | 0 | BT07/021, BT07/024, BT07/025 +14 |
| 59 | mirrored | your vanguard is attacked | dispatcher case 0x1402d52f0: your card (this one too) | 16 | 0 | 0 | D-BT03/088, D-BT07/043, D-BT07/FR25 +13 |
| 140 | mirrored | placed on RC from the soul | dispatcher case 0x1402d52d6: this unit | 16 | 0 | 0 | BT07/039, BT07/070, BT12/095 +13 |
| 223 | mirrored | this unit is placed on RC by your card's ability (filters on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 16 | 0 | 0 | D-BT10/030, D-BT10/055, D-BT10/FR27 +13 |
| 40 | mirrored | your vanguard's attack hits | dispatcher case 0x1402d52f0: your card (this one too) | 15 | 0 | 0 | BT04/015, BT15/058, BT15/062 +12 |
| 328 | mirrored | your opponent's rear-guard is put into the drop zone by your card's effect | dispatcher case 0x1402d5652: the source is your card | 14 | 0 | 0 | BT10/007, BT10/035, BT10/S07 +11 |
| 31 | mirrored | this card is chosen by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 13 | 0 | 0 | D-BT02/009, D-BT02/SP09, D-BT13/070 +10 |
| 256 | mirrored | your other unit is placed on RC from the deck | dispatcher case 0x1402d5404: your OTHER card | 13 | 0 | 0 | BT12/052, BT12/054, BT12/056 +10 |
| 82 | mirrored | your grade 3 or greater vanguard is placed | dispatcher case 0x1402d52f0: your card (this one too) | 12 | 0 | 0 | D-BT04/110, DZ-BT05/035, DZ-BT05/FR28 +9 |
| 363 | mirrored | your other card is discarded during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 12 | 0 | 0 | DZ-SS01/005, DZ-SS01/006, DZ-SS01/007 +9 |
| 176 | mirrored | your rear-guard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 11 | 0 | 0 | BT10/019, BT13/008, BT13/018 +8 |
| 397 | mirrored | this unit is retired from RC during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 11 | 0 | 0 | DZ-BT05/029, DZ-BT05/FR18, DZ-BT05/SR19 +8 |
| 158 | mirrored | end of the battle your vanguard attacked (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 0 | 0 | D-LBT03/012, D-LBT03/FFR12, DZ-BT07/082 +7 |
| 333 | mirrored | your opponent's unit is retired from GC (exe: sub_1402d7a30) | dispatcher case 0x1402d5386: your opponent's card | 10 | 0 | 0 | DZ-BT03/005, DZ-BT03/FFR05, DZ-BT03/SEC02 +7 |
| 338 | mirrored | this unit is placed on RC from the soul by your card's effect | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 10 | 0 | 0 | D-PR/1347, DZ-BT03/031, DZ-BT03/069 +7 |
| 353 | mirrored | this card is discarded by your own card during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 10 | 0 | 0 | DZ-BT10/061, DZ-BT10/FR39, DZ-BT12/012 +7 |
| 415 | mirrored | your rear-guard is retired | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 0 | 0 | DZ-BT09/001, DZ-BT09/045, DZ-BT09/FFR01 +7 |
| 124 | mirrored | your other rear-guard is returned to hand (any effect; FightActReturnHand 0x1400f43ae) | dispatcher case 0x1402d5404: your OTHER card | 9 | 0 | 0 | D-PR/190, DZ-BT10/042, DZ-BT10/FR44 +6 |
| 337 | mirrored | this unit's drive check reveals | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 9 | 0 | 0 | BT04/009, BT04/S08, BT14/043 +6 |
| 377 | mirrored | this card is discarded during your main phase | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 9 | 0 | 0 | DZ-BT04/009, DZ-BT04/FFR09, DZ-BT04/SR17 +6 |
| 109 | mirrored | your other unit is placed on RC during your battle phase | dispatcher case 0x1402d5404: your OTHER card | 8 | 0 | 0 | D-LBT01/017, D-LBT01/052, D-LBT01/SP17 +5 |
| 321 | mirrored | your vanguard is placed during your battle phase | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 8 | 0 | 0 | DZ-BT02/031, DZ-BT02/057, DZ-BT02/FR25 +5 |
| 348 | mirrored | this card is discarded by your card's ability during your turn | dispatcher case 0x1402d61f1: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 8 | 0 | 0 | DZ-BT10/038, DZ-BT10/FR36, DZ-BT10/SR35 +5 |
| 483 | mirrored | mod engine: this unit performed Legion |  | 8 | 0 | 0 | BT16/008, BT16/018, BT16/S10 +5 |
| 908 | mirrored | mod engine 10.6.95 (legion.c, BT16): your vanguard performed Legion |  | 8 | 0 | 0 | BT16/028, BT16/032, BT16/037 +5 |
| 120 | mirrored | another of your units is placed on RC | dispatcher case 0x1402d5404: your OTHER card | 7 | 0 | 1 | BT12/029, BT12/075, BT12/089 +4 |
| 324 | mirrored | this unit is placed on an RC with a unit (filter on it) | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | DZ-BT02/087, DZ-BT09/031, DZ-BT09/033 +4 |
| 342 | mirrored | during your battle phase, this unit becomes {STAND} | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | BT04/074, BT05/006, BT05/S06 +4 |
| 391 | mirrored | a card is put into your damage zone | dispatcher case 0x1402d52f0: your card (this one too) | 7 | 0 | 0 | BT06/023, BT06/044, BT06/048 +4 |
| 403 | mirrored | this card is put into soul by your card's ability during your turn | dispatcher case 0x1402d61f1: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 7 | 0 | 0 | DZ-BT05/115, DZ-BT07/067, DZ-BT07/FR05 +4 |
| 32 | mirrored | this card is revealed for your drive check | dispatcher case 0x1402d52d6: this unit | 6 | 0 | 0 | D-BT02/097, D-BT04/106, D-BT09/050 +3 |
| 162 | mirrored | your other unit is returned to hand from RC | dispatcher case 0x1402d5404: your OTHER card | 6 | 0 | 0 | D-LBT03/016, D-LBT03/FR03, FC02/023 +3 |
| 294 | mirrored | your vanguard's attack hits a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | D-LBT04/063, EB08/002, EB08/006 +3 |
| 365 | mirrored | your unit is placed on RC by your vanguard's ability (source on VC) | dispatcher case 0x1402d5ae1: effect source, source on VC | 6 | 0 | 0 | D-PR/1400, D-PR/1401, D-PR/662 +3 |
| 399 | mirrored | this card is chosen by the original ACT of your vanguard | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 6 | 0 | 0 | DZ-BT05/053, DZ-BT05/FR22, DZ-BT11/029 +3 |
| 401 | mirrored | your unit in this unit's column becomes {STAND}, this unit too (exe case 0x1402d5418) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 6 | 0 | 0 | BT10/092, D-PR/1223, D-PR/1224 +3 |
| 455 | mirrored | your unit attacks from the back row center | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | DZ-BT08/033, DZ-BT08/041, DZ-BT08/FR27 +3 |
| 456 | mirrored | a unit is placed in this unit's column during your battle phase | dispatcher case 0x1402d545c: filters, column | 6 | 0 | 0 | DZ-BT08/045, DZ-BT08/065, DZ-BT08/FR07 +3 |
| 462 | mirrored | you soul blast N or more at the same time for your vanguard's cost (filter on it) | dispatcher case 0x1402d583e: the source is your card | 6 | 0 | 0 | DZ-BT08/005, DZ-BT08/FFR05, DZ-BT08/SR09 +3 |
| 33 | mirrored | your other unit {STAND}s by an ability (FightActStand) | dispatcher case 0x1402d5404: your OTHER card | 5 | 0 | 0 | D-BT02/007, D-BT02/SP07, D-BT08/052 +2 |
| 104 | mirrored | your drive check reveals a card (filter) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | D-LBT01/008, D-LBT01/LSR05, D-LBT01/SP08 +2 |
| 131 | mirrored | this card is discarded for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 5 | 0 | 0 | D-BT12/016, D-BT12/FR01, D-PR/245 +2 |
| 157 | mirrored | this unit is placed on RC from the drop zone by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT03/011, D-LBT03/FFR11, DZ-BT07/047 +2 |
| 192 | mirrored | this card is put into the drop zone from the soul | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | BT11/028, BT11/029, BT14/068 +2 |
| 242 | mirrored | a locked card is unlocked (mod 0x101: opponent's, their end phase) | dispatcher case 0x1402d6672: no subject check | 5 | 0 | 1 | BT13/007, BT13/081, BT13/S07 +2 |
| 282 | mirrored | this unit is placed by riding (filter / grade on the old vanguard) | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT03/085, D-LBT04/060, D-LBT04/080 +2 |
| 290 | mirrored | end of the battle this unit was attacked by a rear-guard | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT04/002, D-LBT04/059, D-LBT04/077 +2 |
| 305 | mirrored | close step of the battle your unit attacked | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | BT08/017, BT08/S12, BT10/006 +2 |
| 385 | mirrored | this card is soul blasted for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 5 | 0 | 0 | DZ-BT04/077, DZ-BT11/007, DZ-BT11/FFR07 +2 |
| 395 | mirrored | your unit is placed on RC from the soul, this unit too (exe: sub_1402d7aa0) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | BT07/004, BT07/S04, BT15/079 +2 |
| 444 | mirrored | this unit is placed on an RC with a token unit | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-PR/1126, D-PR/1127, DZ-BT10/017 +2 |
| 75 | mirrored | this card is put into the drop zone from the order zone | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT03/094, D-BT03/SP33, D-BT04/048 +1 |
| 86 | mirrored | your other unit attacks from the back row | dispatcher case 0x1402d5404: your OTHER card | 4 | 0 | 0 | D-SS02/010, D-SS02/SP10, DZ-BT10/059 +1 |
| 106 | mirrored | this card is discarded during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | D-BT11/026, D-BT11/FR19, D-LBT02/012 +1 |
| 108 | mirrored | your other rear-guard is retired during your opponent's turn | dispatcher case 0x1402d5fbc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | D-BT07/041, D-BT07/FR20, D-LBT01/016 +1 |
| 125 | mirrored | this unit {STAND}s by an ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT05/073, D-BT11/068, DZ-BT05/060 +1 |
| 151 | mirrored | your card is put into your order zone other than from the drop zone | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | D-PR/340, DZ-BT04/027, DZ-BT04/FR17 +1 |
| 196 | mirrored | this unit is placed on RC from the deck by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT08/080, DZ-BT10/019, DZ-BT10/FR01 +1 |
| 212 | mirrored | this card is put into soul from the deck | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT09/073, DZ-BT09/020, DZ-BT09/FR02 +1 |
| 268 | mirrored | this unit's attack hits a rear-guard | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 1 | BT01/004, BT01/S04, EB09/004 +1 |
| 281 | mirrored | a card is put into your soul during your main phase | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 4 | 0 | 0 | BT02/015, BT02/028, BT03/012 +1 |
| 295 | mirrored | your unit is placed on RC in this unit's column | dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this  | 4 | 0 | 1 | BT12/021, D-LBT04/074, DZ-BT02/052 +1 |
| 332 | mirrored | your opponent's rear-guard is retired | dispatcher case 0x1402d5386: your opponent's card | 4 | 0 | 0 | DZ-BT03/005, DZ-BT03/FFR05, DZ-BT03/SEC02 +1 |
| 335 | mirrored | your unit is placed on RC | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | DZ-BT03/009, DZ-BT03/FFR09, DZ-BT03/SEC04 +1 |
| 345 | mirrored | beginning of the guard step: this unit is attacked | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 1 | BT05/001, BT05/S01, BT09/009 +1 |
| 349 | mirrored | you play an order during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | D-PR/1067, DZ-LBT01/015, DZ-LBT01/FFR14 +1 |
| 362 | mirrored | your card is discarded by a card's ability during your turn | dispatcher case 0x1402d6408: the source is your card, source check | movzx ecx, word ptr [ | 4 | 0 | 0 | DZ-LBT01/001, DZ-LBT01/FFR01, DZ-LBT01/LSR01 +1 |
| 370 | mirrored | this unit attacks a vanguard while not boosted | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-SS05/006, D-SS05/FFR02, DZ-BT12/067 +1 |
| 372 | mirrored | this card is discarded from hand (discard_act, prev position hand) | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-SS05/031, DZ-BT10/033, DZ-BT10/FR27 +1 |
| 396 | mirrored | your rear-guard is retired by an effect | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | DZ-BT05/043, DZ-BT05/FR44, DZ-BT05/SR43 +1 |
| 417 | mirrored | end of the battle this unit was attacked | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +1 |
| 440 | mirrored | this card is bound from the order zone by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | DZ-BT07/090, DZ-BT07/091, DZ-BT07/FR39 +1 |
| 453 | mirrored | this unit is rode upon during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 4 | 0 | 0 | DZ-BT08/010, DZ-BT08/FFR10, DZ-BT08/SEC04 +1 |
| 590 | mirrored | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) |  | 4 | 0 | 1 | BT12/063, BT12/068, BT13/035 +1 |
| 79 | mirrored | this card is discarded during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 3 | 0 | 0 | D-BT05/019, D-BT12/017, D-BT12/FR02 |
| 89 | mirrored | this unit is retired during your opponent's turn | dispatcher case 0x1402d5f9d: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | D-PR/156, D-SS02/026, DZ-BT11/EX16 |
| 95 | mirrored | a unit in this unit's column {STAND}s by an ability | dispatcher case 0x1402d545c: filters, column | 3 | 0 | 0 | D-BT05/031, DZ-BT05/110, DZ-BT10/073 |
| 137 | mirrored | your unit is placed on RC from the drop zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | BT06/062, D-BT06/022, D-BT06/FR02 |
| 170 | mirrored | your card is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT08/070, D-LBT03/015, D-LBT03/FFR15 |
| 202 | mirrored | this unit is retired from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 3 | 0 | 0 | D-PR/1453, D-PR/1454, D-PR/406 |
| 248 | mirrored | your rear-guard attacks a vanguard from the back row | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT12/013, D-BT12/FFR13, D-BT12/SEC05 |
| 261 | mirrored | your unit is placed on RC by your card's ability | dispatcher case 0x1402d58b6: the source is your card | 3 | 0 | 0 | D-BT12/031, D-BT12/FR27, FC02/027 |
| 264 | mirrored | this card is put into soul from RC or hand | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | D-BT11/069, D-PR/1271, D-PR/1272 |
| 286 | mirrored | your other unit attacks from the back row center | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | D-LBT04/030, D-LBT04/068, D-LBT04/FR13 |
| 303 | mirrored | your vanguard's drive check reveals | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 1 | BT03/039, BT03/040, BT13/061 |
| 304 | mirrored | end of the battle your unit was attacked and not hit | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT01/013, DZ-BT01/FFR13, DZ-BT01/SR29 |
| 310 | mirrored | at the beginning of your opponent's ride phase (FightRidePhase 0x1400dd4c4, after 9) | dispatcher case 0x1402d6672: no subject check | 3 | 0 | 0 | BT16/009, BT16/S11, EB01/002 |
| 313 | mirrored | your card is put into the drop zone from the order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT01/097, DZ-BT08/089, DZ-LBT01/069 |
| 316 | mirrored | your rear-guard's attack hits a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | EB08/002, EB08/S02, TD03/001 |
| 334 | mirrored | this card is bound other than by a card with its name | dispatcher case 0x1402d5c45: effect source, cards_share_name | 3 | 0 | 0 | DZ-BT03/006, DZ-BT03/FFR06, DZ-BT03/SR10 |
| 339 | mirrored | your vanguard is attacked by your opponent's rear-guard | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT03/038, DZ-BT03/FR39, DZ-BT03/SR37 |
| 347 | mirrored | end of the battle this unit attacked while boosted (grade / filter on the booster) | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | DZ-LBT01/006, DZ-LBT01/FFR06, DZ-LBT01/SR06 |
| 358 | mirrored | this unit attacks from the back row center | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 368 | mirrored | this card is put into soul from the deck during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | D-PR/864, DZ-BT10/050, DZ-BT10/FR16 |
| 380 | mirrored | your card is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT09/025, D-BT09/FR17, DZ-BT07/136 |
| 384 | mirrored | this card is discarded by your vanguard's ability during your turn | dispatcher case 0x1402d62b9: turn / phase | movzx eax, word ptr [rdx + 0x33d8] | 3 | 0 | 0 | DZ-BT04/030, DZ-BT04/FR20, DZ-BT04/SR21 |
| 407 | mirrored | your other card is bound by your vanguard's ability (FightActBind) | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | DZ-BT05/012, DZ-BT05/FFR12, DZ-BT05/SR24 |
| 426 | mirrored | your unit is placed on VC | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT06/034, DZ-BT06/FR24, DZ-BT06/SR25 |
| 427 | mirrored | your card is put into soul by your card's ability | dispatcher case 0x1402d583e: the source is your card | 3 | 0 | 0 | DZ-BT06/008, DZ-BT06/FFR06, DZ-BT06/SR13 |
| 432 | mirrored | this unit is placed on RC | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | DZ-BT07/014, DZ-BT07/FFR14, DZ-BT07/SR30 |
| 450 | mirrored | your other rear-guard is bound during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | DZ-BT08/025, DZ-BT08/FR11, DZ-BT08/SR13 |
| 452 | mirrored | your vanguard with {i:34} attacks | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT08/009, DZ-BT08/FFR09, DZ-BT08/SR17 |
| 8 | mirrored | this unit in the {i:23} state attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT04/SP44, D-SD01/006 |
| 34 | mirrored | this unit is retired for the cost of your card's ability | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 2 | 0 | 0 | D-BT02/095, D-BT03/044 |
| 36 | mirrored | your grade 0 unit attacks | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT02/059, D-PR/1256 |
| 37 | mirrored | end of the battle your unit attacked a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT02/002, D-BT02/SP02 |
| 114 | mirrored | your other unit is placed in this unit's column | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | D-LBT01/086, D-PR/170 |
| 138 | mirrored | this unit is put into soul by your card's ability (filters on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 2 | 0 | 0 | D-BT06/026, D-BT06/FR10 |
| 145 | mirrored | your vanguard is placed by riding (the old vanguard: grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT06/032, D-BT06/FR24 |
| 148 | mirrored | you soul blast N or more at the same time for your card's cost (soul_blast_act; trigger grade = count) | dispatcher case 0x1402d583e: the source is your card | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 167 | mirrored | end of the battle this unit's attack hit a vanguard | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-LBT03/040, D-LBT03/FR12 |
| 185 | mirrored | this unit in the {i:29} state attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT07/001, D-BT07/FFR01 |
| 188 | mirrored | your rear-guard is retired by an effect | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT08/051, D-BT08/FR33 |
| 190 | mirrored | this unit is placed on RC from the soul by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/062, D-BT11/069 |
| 195 | mirrored | this unit is placed on RC from the bind zone | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/017, D-BT08/FR01 |
| 197 | mirrored | a unit is placed in this unit's column during your battle phase | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | D-BT08/018, D-BT08/FR02 |
| 198 | mirrored | this unit is placed on a back row RC from the soul | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/020, D-BT08/FR08 |
| 200 | mirrored | this unit is placed on an RC with a unit (FightActCall; filter on that unit) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/030, D-BT08/FR29 |
| 211 | mirrored | a trigger unit is soul blasted for this card's cost | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | D-BT09/004, D-BT09/FFR04 |
| 236 | mirrored | you play a normal order (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT10/091, D-BT10/093 |
| 238 | mirrored | your card is placed on RC from the order zone during the main phase (grade) | dispatcher case 0x1402d53f0: sub_1402d79a0 | 2 | 0 | 0 | D-PR/557, DZ-SS01/FFR06 |
| 240 | mirrored | your rear-guard is bound by this card's effect | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 260 | mirrored | your other unit is placed on RC from the bind zone | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-BT11/018, D-BT11/FR03 |
| 262 | mirrored | this card is put into the order zone during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | D-BT11/045, D-BT11/FR22 |
| 356 | mirrored | this card is put into soul by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 2 | 0 | 0 | DZ-LBT01/075, DZ-LBT01/082 |
| 431 | mirrored | this unit is bound from RC by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | DZ-BT07/084, DZ-BT07/FR31 |
| 434 | mirrored | a unit in this unit's column attacks (filters) | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | DZ-BT07/135, DZ-BT11/EX07 |
| 442 | mirrored | this unit is placed on a front row RC during the battle phase | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | DZ-BT07/092, DZ-BT07/FR46 |
| 443 | mirrored | your other unit is placed on RC from the soul during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | DZ-BT07/110, DZ-BT12/082 |
| 445 | mirrored | this unit leaves the RC (bind, gauge, order zone, ride deck, deck, hand, GC, damage, soul, retire) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-PR/1128, D-PR/1129 |
| 461 | mirrored | your card is put into your order zone outside the battle phase | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-PR/1515, DZ-BT08/108 |
| 906 | mirrored | mod engine: another of your units is placed on RC from the soul (otherev.c) |  | 2 | 0 | 0 | BT15/078, PR/0137 |
| 907 | mirrored | mod engine: your card is put into the drop zone from your soul (otherev.c) |  | 2 | 0 | 0 | BT14/069, BT14/072 |
| 909 | mirrored | mod engine 10.6.95 (delete.c, BT16): your opponent's vanguard is deleted |  | 2 | 0 | 0 | BT16/050, BT16/120 |
| 55 | mirrored | your grade 0 rear-guard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT03/060 |
| 62 | mirrored | your other rear-guard attacks from the back row | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-BT03/114 |
| 83 | mirrored | your other rear-guard attacks | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-BT04/117 |
| 88 | mirrored | your rear-guard is retired during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-SS02/023 |
| 96 | mirrored | this unit is retired by your vanguard's ability during your turn | dispatcher case 0x1402d62b9: turn / phase | movzx eax, word ptr [rdx + 0x33d8] | 1 | 0 | 0 | D-BT05/032 |
| 103 | mirrored | this unit is placed on RC not by an ability | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT05/080 |
| 122 | mirrored | this unit is retired from RC for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 1 | 0 | 0 | D-PR/155 |
| 147 | mirrored | your unit boosts a vanguard (FightActBoost; your card, this one too) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT06/098 |
| 152 | mirrored | this card is chosen by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 1 | 0 | 0 | D-PR/248 |
| 178 | mirrored | your vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT07/079 |
| 199 | mirrored | this unit is retired by your card's effect (filter on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 1 | 0 | 0 | D-BT08/090 |
| 220 | mirrored | your other unit is placed on RC by a card's ability | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-PR/388 |
| 221 | mirrored | end of the battle your other rear-guard in this unit's column attacked | dispatcher case 0x1402d545c: filters, column | 1 | 0 | 0 | D-PR/522 |
| 234 | mirrored | your other unit is placed on RC from the deck | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-BT10/085 |
| 235 | mirrored | your unit {STAND}s by your card's effect | dispatcher case 0x1402d58b6: the source is your card | 1 | 0 | 0 | D-BT10/086 |
| 258 | mirrored | this unit is placed on RC from the drop zone during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-BT12/092 |
| 267 | mirrored | your unit attacks a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT11/101 |
| 280 | mirrored | this card is discarded by an ability during your turn (discard_act) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-BT13/085 |
| 307 | mirrored | your unit's attack hits a vanguard, this unit too (exe: sub_1402d7aa0; retail D-SS09/010) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-SS09/010 |
| 317 | mirrored | you draw a card | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | TD04/006 |
| 318 | mirrored | end of the battle your rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-PR/864 |
| 361 | mirrored | this unit boosts your own vanguard | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-SS11/111 |
| 371 | mirrored | your vanguard is placed during the battle phase | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 1 | 0 | 0 | D-SS05/025 |
| 379 | mirrored | your vanguard is placed from the deck | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT04/118 |
| 381 | mirrored | your unit attacks from the back row center (grade) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT04/099 |
| 382 | mirrored | your opponent's rear-guard is bound during your turn | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT04/072 |
| 398 | mirrored | your other unit is attacked | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | DZ-BT05/090 |
| 404 | mirrored | your vanguard is placed during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT05/117 |
| 438 | mirrored | this unit is placed on RC from hand during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT07/100 |
| 460 | mirrored | your opponent's rear-guard {STAND}s during their battle phase | dispatcher case 0x1402d611b: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 1 | 0 | 0 | DZ-BT08/114 |
| 464 | mirrored | this unit is bound from RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-SS11/023 |
| 465 | mirrored | your unit is placed on RC from the drop zone by your card's effect | dispatcher case 0x1402d583e: the source is your card | 1 | 0 | 0 | DZ-SS11/029 |
| 591 | mirrored | mod engine: your unit is placed on VC in this unit's column |  | 1 | 0 | 1 | BT12/021 |
| 900 | mirrored | mod engine: during your turn, your opponent's card is put into the bind zone (oppbind.c) |  | 1 | 0 | 0 | BT13/050 |
| 905 | mirrored | mod engine: another of your units' attack hits a vanguard (otherev.c, 10.6.92) |  | 1 | 0 | 0 | BT14/056 |
| 910 | mirrored | mod engine: your unit is placed on GC from your hand (otherev.c, 10.6.100) |  | 1 | 0 | 0 | FC02/013 |

## Condition kinds

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 24 | inferred | your damage >= your opponent's (heal) | case 0x1402e358f: calls sub_1402ef340 | 4 | 12 | 0 | BT06/045, BT06/052, D-BT01/025 +1 |
| 80 | inferred | this ability put a card into soul | case 0x1402e4513: calls sub_1402df470; imm 0xe | 28 | 5 | 0 | BT07/016, D-BT06/005, D-BT06/FFR05 +25 |
| 115 | inferred | the selector's cards all have different card names (0x1402ecba0) | case 0x1402e3d6f: calls sub_1402ecba0 | 26 | 3 | 0 | D-LBT04/071, D-PR/333, DZ-BT01/017 +23 |
| 125 | missing |  | case 0x1402e592a: calls history_record_match | 4 | 3 | 0 | D-BT13/049, D-BT13/FR29, D-SS03/011 +1 |
| 87 | missing |  | case 0x1402e61d9: calls sub_1402f1580; imm 0x28, 0xafa | 2 | 3 | 0 | D-BT05/010, D-BT05/SP10 |
| 88 | missing |  | case 0x1402e6278: calls sub_1402f1580; imm 0x28, 0xaf9 | 2 | 3 | 0 | D-BT05/011, D-BT05/SP11 |
| 99 | missing |  | case 0x1402e3ce5: calls sub_1402ee8e0 | 11 | 2 | 0 | D-BT08/054, D-BT08/064, D-BT08/076 +8 |
| 17 | missing |  | case 0x1402e35ab: calls sub_1402ecf60 | 4 | 2 | 0 | D-BT04/SP37, D-PR/1332, D-SD06/002 +1 |
| 54 | missing |  | case 0x1402e5720: calls history_record_match | 4 | 2 | 0 | D-BT03/010, D-BT03/SP10, D-BT04/015 +1 |
| 220 | missing |  | case 0x1402e3e58 | 4 | 2 | 0 | DZ-BT01/012, DZ-BT01/FFR12, DZ-BT01/SR24 +1 |
| 227 | missing |  | case 0x1402e4899: calls sub_1402df4e0; imm 0x1f | 3 | 2 | 0 | DZ-BT02/005, DZ-BT02/FFR05, DZ-BT02/SR09 |
| 29 | missing |  | case 0x1402e4344: calls sub_1402dfc70 | 2 | 2 | 0 | D-BT01/007, D-BT01/SP07 |
| 73 | missing |  | case 0x1402e57a0 | 2 | 2 | 0 | D-BT04/015, D-BT04/SP15 |
| 78 | missing |  | case 0x1402e44ed: calls sub_1402df470; imm 0xc | 2 | 2 | 0 | D-LBT02/022, D-LBT02/SP22 |
| 164 | inferred | your center column attacked N+ times this turn | case 0x1402e7e69: calls history_query; imm 0x21 | 1 | 2 | 0 | D-SS06/007 |
| 298 | missing |  | case 0x1402e4214: calls sub_1402f0720 | 13 | 1 | 0 | DZ-BT05/022, DZ-BT05/046, DZ-BT05/FR03 +7 |
| 293 | missing |  | case 0x1402e3f45: calls sub_1402f1390 | 11 | 1 | 0 | DZ-BT04/059, DZ-BT04/060, DZ-BT04/FR37 +8 |
| 292 | missing |  | case 0x1402e3f31: calls sub_1402ede60 | 8 | 1 | 0 | DZ-BT04/038, DZ-BT04/FR36, DZ-BT04/SR35 +5 |
| 92 | missing |  | case 0x1402e7939: calls sub_14014f760; imm 0x11 | 6 | 1 | 0 | D-LBT02/010, D-LBT02/027, D-LBT02/035 +3 |
| 137 | missing |  | case 0x1402e9a2e: calls sub_1402e1e70; imm 0x23, 0x6d | 6 | 1 | 0 | D-BT07/020, D-BT07/037, D-BT07/FR09 +3 |
| 301 | missing |  | case 0x1402e4259: calls sub_1402ef9d0 | 6 | 1 | 0 | DZ-BT05/004, DZ-BT05/FFR04, DZ-BT05/SR08 +3 |
| 302 | missing |  | case 0x1402e4948: calls sub_1402df470; imm 0x2f | 6 | 1 | 0 | DZ-BT05/004, DZ-BT05/FFR04, DZ-BT05/SR08 +3 |
| 117 | missing |  | case 0x1402e3d83: calls sub_1402e1740 | 5 | 1 | 0 | D-BT07/005, D-BT07/DSR02, D-BT07/FFR05 +2 |
| 295 | missing |  | case 0x1402e3f59: calls sub_1402efe20 | 5 | 1 | 0 | DZ-BT04/059, DZ-BT04/FR37, DZ-BT05/037 +2 |
| 151 | missing |  | case 0x1402e3ded | 4 | 1 | 0 | D-BT09/047, D-BT09/FR23, D-LBT04/019 +1 |
| 166 | missing |  | case 0x1402e4814: calls sub_1402df470; imm 0x11 | 4 | 1 | 0 | DZ-BT01/132, DZ-BT02/039, DZ-BT02/FR41 +1 |
| 245 | missing |  | case 0x1402e3e7c: calls sub_140126e60 | 4 | 1 | 0 | DZ-BT03/001, DZ-BT03/FFR01, DZ-BT03/SEC01 +1 |
| 246 | missing |  | case 0x1402e3eb4: calls sub_140126e60 | 4 | 1 | 0 | DZ-BT03/001, DZ-BT03/FFR01, DZ-BT03/SEC01 +1 |
| 201 | missing |  | case 0x1402e59bb: calls history_record_match | 3 | 1 | 0 | D-BT13/049, D-BT13/FR29, DZ-BT05/079 |
| 13 | missing |  | case 0x1402e3660: calls sub_1402f1c50 | 2 | 1 | 0 | D-BT02/104, D-BT02/SP38 |
| 20 | missing |  | case 0x1402e42bf: calls sub_1402df470 | 2 | 1 | 0 | D-BT01/053, D-SS02/035 |
| 44 | missing |  | case 0x1402e38b1: calls sub_1402ebf40 | 2 | 1 | 0 | D-BT02/088, D-SS02/028 |
| 129 | missing |  | case 0x1402e463f: calls sub_1402df550; imm 0xd | 2 | 1 | 0 | D-BT08/012, D-BT08/FFR12 |
| 130 | missing |  | case 0x1402e467c: calls sub_1402df550; imm 0xc | 2 | 1 | 0 | D-BT08/013, D-BT08/FFR13 |
| 142 | missing |  | case 0x1402e3db7: calls sub_1402ed5f0 | 2 | 1 | 0 | D-BT09/014, D-BT09/FFR14 |
| 184 | missing |  | case 0x1402e3e14 | 2 | 1 | 0 | D-BT12/012, D-BT12/FFR12 |
| 203 | missing |  | case 0x1402e5eb4: calls sub_14014c250; imm 0x2c, 0x20 | 2 | 1 | 0 | D-BT13/019, D-BT13/FR03 |
| 223 | missing |  | case 0x1402e6570; imm 0x19 | 2 | 1 | 0 | DZ-BT01/062, DZ-BT01/FR24 |
| 241 | missing |  | case 0x1402eae8d: calls sub_1402e2760 | 2 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16 |
| 79 | missing |  | case 0x1402e4500: calls sub_1402df470; imm 0xd | 1 | 1 | 0 | D-LBT01/037 |
| 222 | inferred | you have a vanguard/rear-guard not of clan <count> | case 0x1402e4148: calls sub_1402ef150 | 25 | 0 | 5 | BT05/001, BT05/004, BT05/005 +22 |
| 191 | missing |  | case 0x1402e4a1f: calls sub_1402df470; imm 0x2b | 13 | 0 | 0 | D-BT13/027, D-BT13/FR19, DZ-BT02/091 +10 |
| 247 | missing |  | case 0x1402ea6ed: calls sub_1402e1e70; imm 0x24, 0x69 | 13 | 0 | 0 | DZ-BT03/008, DZ-BT03/FFR08, DZ-BT03/SR12 +10 |
| 124 | missing |  | case 0x1402e4605: calls sub_1402df980 | 12 | 0 | 0 | D-BT07/015, D-BT07/FFR15, D-BT12/061 +9 |
| 338 | inferred | this unit has not become {STAND} this turn | case 0x1402e60fe: calls per_card_history; imm 0x2f | 11 | 0 | 0 | BT11/005, BT11/S05, DZ-BT07/090 +8 |
| 231 | missing |  | case 0x1402e8b23: calls sub_1402e1ed0; imm 0x43, 0xd, 0x4b | 10 | 0 | 0 | DZ-BT02/056, DZ-BT02/FR30, DZ-BT05/032 +7 |
| 170 | missing |  | case 0x1402e404d: calls query_init, build_card_query, sub_140318150, ecompare, DataTransfe | 9 | 0 | 0 | D-BT12/021, D-BT12/FR09, DZ-BT04/025 +6 |
| 177 | missing |  | case 0x1402e7fd9: calls sub_140126e60, history_query; imm 0x1b | 9 | 0 | 0 | D-BT12/051, D-BT12/FR30, DZ-BT05/103 +6 |
| 291 | missing |  | case 0x1402e5f3e: calls fighter_of, sub_1401346b0; imm 0x1c | 8 | 0 | 0 | DZ-BT04/067, DZ-BT04/076, DZ-BT04/085 +5 |
| 294 | missing |  | case 0x1402e35bf: calls sub_1402ed190 | 8 | 0 | 0 | DZ-BT04/071, DZ-BT07/067, DZ-BT07/FR05 +5 |
| 1020 | missing |  |  | 8 | 0 | 0 | DZ-BT09/021, DZ-BT09/043, DZ-BT09/FR03 +5 |
| 56 | missing |  | case 0x1402e3938: calls sub_1402f02e0 | 7 | 0 | 0 | D-BT04/053, D-BT07/086, D-BT07/088 +4 |
| 254 | missing |  | case 0x1402e3a23: calls sub_1402ee070 | 7 | 0 | 0 | DZ-BT03/029, DZ-BT03/FR20, DZ-BT03/SR22 +4 |
| 325 | missing |  | case 0x1402eaee9: calls sub_1402e2550; imm 0x26 | 7 | 0 | 0 | D-PR/1214, D-PR/1281, D-PR/1282 +4 |
| 1008 | missing |  |  | 6 | 0 | 0 | D-IB01/001, D-IB01/004, D-IB01/005 +1 |
| 1026 | missing |  |  | 6 | 0 | 0 | DZ-BT10/031, DZ-BT10/FR25, DZ-BT10/SR25 +3 |
| 94 | missing |  | case 0x1402e3b10: calls sub_14011f900, sub_140120050, sub_140120040, sub_14011f9c0, ecompa | 5 | 0 | 0 | D-LBT01/093, D-LBT04/094, DZ-BT05/019 +2 |
| 141 | missing |  | case 0x1402e4747: calls sub_1402df470; imm 0x15 | 5 | 0 | 0 | D-BT09/069, D-PR/520, DZ-BT07/047 +2 |
| 153 | missing |  | case 0x1402e4782: calls sub_1402df470; imm 0x19 | 5 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +2 |
| 209 | missing |  | case 0x1402e536c: calls sub_140150c10; imm 0xcc8 | 5 | 0 | 0 | D-LBT04/002, D-LBT04/059, D-LBT04/077 +2 |
| 323 | missing |  | case 0x1402e5074: calls sub_14014c250; imm 0x33 | 5 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +2 |
| 257 | missing |  | case 0x1402e6517: calls sub_1402f1580; imm 0x2b | 4 | 0 | 0 | D-PR/1221, D-PR/1222, DZ-BT03/073 +1 |
| 269 | missing |  | case 0x1402e4165: calls fighter_of, vanguard_of; imm 0x1c | 4 | 0 | 0 | DZ-LBT01/004, DZ-LBT01/FFR04, DZ-LBT01/LSR03 +1 |
| 270 | missing |  | case 0x1402e371e: calls sub_1402eba50 | 4 | 0 | 0 | DZ-LBT01/007, DZ-LBT01/FFR07, DZ-LBT01/LSR05 +1 |
| 280 | missing |  | case 0x1402e3896: calls sub_1402ebc90 | 4 | 0 | 0 | D-SS11/111, DZ-BT08/FR03, DZ-BT08/SR06 +1 |
| 334 | missing |  | case 0x1402e5170: calls sub_14014c250; imm 0x34 | 4 | 0 | 0 | DZ-BT07/001, DZ-BT07/FFR01, DZ-BT07/SEC01 +1 |
| 339 | missing |  | case 0x1402e3c30: calls sub_14011f900, sub_140120050, sub_140120040, sub_14011f9c0, ecompa | 4 | 0 | 0 | DZ-BT07/019, DZ-BT07/FFR19, DZ-BT07/SEC06 +1 |
| 348 | missing |  | case 0x1402e4621: calls sub_1402df980 | 4 | 0 | 0 | DZ-BT08/012, DZ-BT08/FFR12, DZ-BT08/SEC05 +1 |
| 1100 | missing |  |  | 4 | 0 | 0 | DZ-BT11/026, DZ-BT11/076, DZ-BT11/FR12 +1 |
| 1110 | missing |  |  | 4 | 0 | 0 | D-PR/1402, D-PR/1403, DZ-BT11/EX02 +1 |
| 0 | missing |  | case 0x1402e346d | 3 | 0 | 0 | DZ-BT12/034, DZ-BT12/FR28, DZ-BT12/SR28 |
| 116 | missing |  | case 0x1402e458f: calls sub_1402df4e0; imm 0x11 | 3 | 0 | 0 | D-LBT03/003, D-LBT03/FFR03, D-LBT03/LSR03 |
| 133 | missing |  | case 0x1402e46e1: calls sub_1402df4e0; imm 0x14 | 3 | 0 | 0 | D-BT08/034, D-BT08/FR04, D-PR/1252 |
| 146 | missing |  | case 0x1402e3dd9: calls sub_1402ed3e0 | 3 | 0 | 0 | D-BT09/029, D-BT09/FR25, DZ-BT09/093 |
| 176 | missing |  | case 0x1402e484f: calls sub_1402df470; imm 0x14 | 3 | 0 | 0 | D-BT11/016, D-BT11/063, D-BT11/FR01 |
| 205 | missing |  | case 0x1402e4afb: calls sub_14014c250; imm 0x16 | 3 | 0 | 0 | D-LBT04/006, D-LBT04/FFR06, D-LBT04/MSP02 |
| 229 | missing |  | case 0x1402e55ad: calls sub_140150c10; imm 0xcc8 | 3 | 0 | 0 | DZ-BT02/027, DZ-BT02/FR17, DZ-BT02/SR18 |
| 253 | missing |  | case 0x1402e4cf7: calls sub_1402df770 | 3 | 0 | 0 | DZ-BT03/028, DZ-BT03/FR14, DZ-BT03/SR17 |
| 258 | missing |  | case 0x1402eae28: calls sub_1402e1f10; imm 0x31 | 3 | 0 | 0 | DZ-BT03/034, DZ-BT03/FR30, DZ-BT03/SR30 |
| 273 | missing |  | case 0x1402e48bb: calls sub_14014c240; imm 0x20 | 3 | 0 | 0 | DZ-LBT01/044, DZ-LBT01/FR22, DZ-LBT01/SR41 |
| 277 | missing |  | case 0x1402e41c4: calls sub_1402f1a30 | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 287 | missing |  | case 0x1402e41ec: calls sub_1402ee4a0 | 3 | 0 | 0 | BT09/076, BT09/078, BT09/083 |
| 289 | missing |  | case 0x1402e5c05: calls history_record_match; imm 0xd | 3 | 0 | 0 | DZ-BT04/012, DZ-BT04/FFR12, DZ-BT04/SR24 |
| 290 | missing |  | case 0x1402e5c8f: calls history_record_match; imm 0xd | 3 | 0 | 0 | DZ-BT04/012, DZ-BT04/FFR12, DZ-BT04/SR24 |
| 304 | missing |  | case 0x1402e3b9c: calls sub_14011f900, sub_140126e60, sub_140120050, sub_140120040, sub_14 | 3 | 0 | 0 | DZ-BT05/020, DZ-BT05/FR01, DZ-BT05/SR04 |
| 307 | missing |  | case 0x1402e495b: calls sub_1402df470; imm 0x30 | 3 | 0 | 0 | DZ-BT05/039, DZ-BT05/FR36, DZ-BT05/SR36 |
| 309 | missing |  | case 0x1402e4983: calls sub_1402df470; imm 0x32 | 3 | 0 | 0 | DZ-BT05/033, DZ-BT05/FR26, DZ-BT05/SR27 |
| 316 | missing |  | case 0x1402e5d1b: calls history_record_match | 3 | 0 | 0 | DZ-BT05/034, DZ-BT05/FR27, DZ-BT05/SR28 |
| 317 | missing |  | case 0x1402e5d9b: calls history_record_match | 3 | 0 | 0 | DZ-BT05/034, DZ-BT05/FR27, DZ-BT05/SR28 |
| 321 | missing |  | case 0x1402e426d: calls sub_1402f0510 | 3 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/008 |
| 337 | missing |  | case 0x1402e3f80: calls sub_1402eb860 | 3 | 0 | 0 | DZ-BT07/014, DZ-BT07/FFR14, DZ-BT07/SR30 |
| 1101 | missing |  |  | 3 | 0 | 0 | DZ-BT11/034, DZ-BT11/FR28, DZ-BT11/SR28 |
| 1123 | missing |  |  | 3 | 0 | 0 | DZ-BT11/035, DZ-BT11/FR33, DZ-BT11/SR32 |
| 1200 | missing |  |  | 3 | 0 | 0 | DZ-LBT02/039, DZ-LBT02/FR18, DZ-LBT02/SR36 |
| 15 | missing |  | case 0x1402e3676: calls sub_1402f1e60 | 2 | 0 | 0 | D-SD04/003, D-SS01/SP21 |
| 52 | missing |  | case 0x1402e547a: calls .?AVBlockAllocator@?$LcStackFlipAllocator@VLcThreadEventDisable@lc | 2 | 0 | 0 | D-BT03/007, D-BT03/SP07 |
| 55 | missing |  | case 0x1402e582b: calls history_record_match; imm 0xd | 2 | 0 | 0 | D-BT03/094, D-BT03/SP33 |
| 67 | missing |  | case 0x1402e4453: calls sub_14014e360 | 2 | 0 | 0 | D-BT04/025, D-BT04/SP25 |
| 68 | missing |  | case 0x1402e448c: calls sub_14014e360 | 2 | 0 | 0 | D-BT04/025, D-BT04/SP25 |
| 74 | missing |  | case 0x1402e3a00: calls sub_1400abe10, ecompare | 2 | 0 | 0 | D-BT04/008, D-BT04/SP08 |
| 105 | missing |  | case 0x1402e455b: calls sub_1402df4e0 | 2 | 0 | 0 | D-BT06/031, D-BT06/FR23 |
| 106 | missing |  | case 0x1402e3d20: calls sub_1402f2090 | 2 | 0 | 0 | D-BT06/033, D-BT06/FR29 |
| 107 | missing |  | case 0x1402e58b0: calls sub_1402e30a0; imm 0x40 | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 111 | missing |  | case 0x1402e457a: calls sub_1402df470; imm 0x10 | 2 | 0 | 0 | D-BT06/015, D-BT06/FFR15 |
| 123 | missing |  | case 0x1402e45f2: calls sub_1402df470; imm 0x12 | 2 | 0 | 0 | D-BT07/018, D-BT07/FR03 |
| 140 | missing |  | case 0x1402e4718: calls sub_14014d860 | 2 | 0 | 0 | D-BT09/007, D-BT09/FFR07 |
| 144 | missing |  | case 0x1402e475a: calls sub_1402df470; imm 0x17 | 2 | 0 | 0 | D-BT09/023, D-BT09/FR11 |
| 154 | missing |  | case 0x1402e5a4b: calls history_record_match | 2 | 0 | 0 | D-BT10/030, D-BT10/FR27 |
| 157 | missing |  | case 0x1402e3ed1: calls fighter_of, sub_140133870, sub_140112a30; imm 0x1c, 0x6f | 2 | 0 | 0 | D-BT10/020, D-BT10/FR09 |
| 158 | missing |  | case 0x1402ea142: calls sub_1402e1e70; imm 0x23, 0x69 | 2 | 0 | 0 | D-BT10/042, D-BT10/FR14 |
| 182 | missing |  | case 0x1402e5acb: calls history_record_match; imm 0xd, 0x4b | 2 | 0 | 0 | D-BT12/031, D-BT12/FR27 |
| 234 | missing |  | case 0x1402e4bf7: calls sub_14014c250 | 2 | 0 | 0 | D-PR/551, DZ-BT02/071 |
| 237 | missing |  | case 0x1402eadce: calls sub_1402e1f10; imm 0x34 | 2 | 0 | 0 | DZ-BT02/097, DZ-BT05/099 |
| 248 | missing |  | case 0x1402eac89: calls sub_1402e2550 | 2 | 0 | 0 | DZ-BT03/127, DZ-BT03/128 |
| 256 | missing |  | case 0x1402e64ef; imm 0x2b | 2 | 0 | 0 | DZ-BT03/073, DZ-BT03/FR28 |
| 268 | missing |  | case 0x1402e4e40: calls sub_14014c250; imm 0x2a | 2 | 0 | 0 | DZ-BT03/068, DZ-BT03/FR19 |
| 283 | missing |  | case 0x1402e5673: calls sub_140150c10; imm 0xcf0 | 2 | 0 | 0 | D-SS05/014, D-SS05/FFR10 |
| 285 | missing |  | case 0x1402e4fe3: calls sub_14014c250; imm 0x1b | 2 | 0 | 0 | D-LBT04/049, D-LBT04/FR32 |
| 299 | missing |  | case 0x1402e4228: calls sub_1402f0720 | 2 | 0 | 0 | DZ-BT05/046, DZ-BT05/FR07 |
| 330 | missing |  | case 0x1402e5f85: calls fighter_of, sub_1401346b0; imm 0x1c | 2 | 0 | 0 | DZ-BT07/084, DZ-BT07/FR31 |
| 331 | missing |  | case 0x1402e3a5f: calls sub_1402ed820 | 2 | 0 | 0 | DZ-BT07/085, DZ-BT07/FR32 |
| 335 | missing |  | case 0x1402e4295 | 2 | 0 | 0 | D-PR/1333, DZ-BT07/101 |
| 340 | missing |  | case 0x1402e5270: calls sub_14014c250; imm 0x35 | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 344 | missing |  | case 0x1402eace7: calls sub_1402e2550; imm 0x14 | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 363 | missing |  | case 0x1402e565d: calls sub_1402e1c10 | 2 | 0 | 0 | DZ-SS11/009, DZ-SS11/FFR04 |
| 1121 | missing |  |  | 2 | 0 | 0 | DZ-BT11/EX03, DZ-BT11/EXS03 |
| 21 | missing |  | case 0x1402e42d2: calls sub_1402df470 | 1 | 0 | 0 | D-BT01/053 |
| 38 | missing |  | case 0x1402e374a: calls sub_1402ef570 | 1 | 0 | 0 | D-BT02/100 |
| 40 | missing |  | case 0x1402e3761: calls sub_1402ef570 | 1 | 0 | 0 | D-BT02/100 |
| 51 | missing |  | case 0x1402e43c2: calls sub_1402df4e0 | 1 | 0 | 0 | D-BT06/073 |
| 75 | missing |  | case 0x1402e3637: calls sub_1402e3150 | 1 | 0 | 0 | D-BT04/092 |
| 103 | missing |  | case 0x1402e9896: calls sub_1402e1e70; imm 0x23, 0x69 | 1 | 0 | 0 | D-TD02/001 |
| 109 | missing |  | case 0x1402e6317: calls sub_1402f0f60 | 1 | 0 | 0 | D-PR/248 |
| 110 | missing |  | case 0x1402e47aa: calls sub_1402df4e0; imm 0x1a | 1 | 0 | 0 | D-PR/1000 |
| 118 | missing |  | case 0x1402e45b1: calls sub_14014e2d0 | 1 | 0 | 0 | D-BT07/082 |
| 120 | missing |  | case 0x1402e7c52: calls sub_1402e2100 | 1 | 0 | 0 | D-BT07/075 |
| 135 | missing |  | case 0x1402eafc4: calls sub_140126e60, sub_1402e2340; imm 0x26 | 1 | 0 | 0 | D-BT08/061 |
| 167 | missing |  | case 0x1402e4026: calls sub_1402ec9b0 | 1 | 0 | 0 | D-LBT04/067 |
| 185 | missing |  | case 0x1402ea383: calls sub_1402e31c0 | 1 | 0 | 0 | D-BT11/098 |
| 188 | missing |  | case 0x1402e4886: calls sub_1402df470; imm 0x1f | 1 | 0 | 0 | D-BT13/T01 |
| 243 | missing |  | case 0x1402e5b8b: calls sub_1402e30a0; imm 0x40 | 1 | 0 | 0 | DZ-BT02/086 |
| 249 | missing |  | case 0x1402ead43: calls sub_1402e1f10 | 1 | 0 | 0 | DZ-BT03/127 |
| 310 | missing |  | case 0x1402e5fcc: calls sub_14014f400; imm 0x6c, 0x12 | 1 | 0 | 0 | DZ-BT05/120 |
| 313 | missing |  | case 0x1402e4996: calls sub_14014def0, sub_14014d840 | 1 | 0 | 0 | DZ-BT05/101 |
| 322 | missing |  | case 0x1402e5061: calls sub_1402dfe70 | 1 | 0 | 0 | DZ-SS03/018 |
| 1125 | missing |  |  | 1 | 0 | 0 | DZ-BT11/EX06 |
| 5 | mirrored | a matching card is in the zone | case 0x1402e34c0: calls sub_1402f23a0 | 4930 | 113 | 23 | BT01/002, BT01/007, BT01/010 +4007 |
| 1 | mirrored | you went second | case 0x1402e3474 | 186 | 110 | 0 | D-BT01/062, D-BT01/076, D-BT01/087 +183 |
| 7 | mirrored | number of matching cards compared with count | case 0x1402e34f2: calls sub_1402f23a0, ecompare | 1457 | 108 | 7 | BT01/018, BT01/055, BT02/007 +1355 |
| 6 | mirrored | no matching card in the zone | case 0x1402e34d9: calls sub_1402f23a0 | 400 | 33 | 6 | BT01/004, BT01/008, BT01/020 +378 |
| 9 | mirrored | you persona rode this turn | case 0x1402e6b57: calls history_query | 114 | 26 | 0 | D-BT01/008, D-BT01/SP08, D-BT02/007 +111 |
| 76 | mirrored | this ability's results include a deck search (result type 0xb) | case 0x1402e44da: calls sub_1402df470; imm 0xb | 83 | 22 | 0 | BT16/002, BT16/L03, BT16/S02 +80 |
| 97 | mirrored | you did not ride this turn | case 0x1402e9778: calls sub_1402e1e70; imm 0x10 | 14 | 18 | 0 | D-BT08/033, D-PR/1014, D-PR/328 +10 |
| 45 | mirrored | this ability called a card (to RC or GC), any earlier step (result type 3) | case 0x1402e4387: calls sub_1402df470 | 96 | 17 | 0 | BT12/002, BT12/S02, D-BT03/019 +93 |
| 22 | mirrored | you played an order this turn | case 0x1402e6dcd: calls history_query | 39 | 13 | 0 | D-BT01/050, D-BT01/111, D-BT01/SP36 +33 |
| 4 | mirrored | you are in Final Rush or Final Burst (fighter status 10 / 111, 0x140127580) | case 0x1402e34a2: calls sub_140127580 | 63 | 11 | 0 | D-BT01/004, D-BT01/014, D-BT01/035 +58 |
| 72 | mirrored | the number of different card names among the selector's cards <cmp> count (0x1402ec370 / 0x140316920) | case 0x1402e39d9: calls sub_1402ec370 | 39 | 9 | 0 | D-BT05/008, D-BT05/016, D-BT05/023 +34 |
| 18 | mirrored | option k was chosen | case 0x1402e3778; imm 0xc00, 0xbf4, 0x1974 | 77 | 8 | 0 | BT02/007, BT02/S07, D-BT02/013 +74 |
| 104 | mirrored | no history CounterCharge this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9807: calls sub_1402e1e70; imm 0x25 | 51 | 8 | 0 | D-BT06/026, D-BT06/FR10, D-BT07/040 +48 |
| 242 | mirrored | this ability's results do not include chosen (result type 0x1a) | case 0x1402e4c77: calls sub_14014c250; imm 0x1a | 5 | 8 | 0 | D-PR/1416, D-SS05/001, DZ-LBT02/015 +2 |
| 53 | mirrored | your attacks this turn (history 27) <cmp> count | case 0x1402e74e1: calls history_query; imm 0x1b | 78 | 7 | 0 | BT08/005, BT08/006, BT08/007 +67 |
| 1000 | mirrored | mod engine: this turn's history records (subject = type, subject_value = flags) <cmp> count |  | 41 | 7 | 0 | D-PR/1441, D-PR/1442, D-SS03/018 +38 |
| 69 | mirrored | this ability's results do not include Retreat (result type 0x8) | case 0x1402e44c5: calls sub_1402df470 | 39 | 7 | 0 | D-BT05/005, D-BT05/10thSEC01, D-BT05/SP05 +36 |
| 34 | mirrored | history OpponentRearguardRetreat <cmp> count | case 0x1402e704f: calls history_query | 16 | 7 | 0 | D-BT01/002, D-BT01/SP02, D-BT02/013 +13 |
| 218 | mirrored | history PersonaRide this turn | case 0x1402e6bd1: calls history_query | 62 | 5 | 0 | D-PR/1283, D-PR/1284, D-PR/1385 +59 |
| 19 | mirrored | this ability's results include AppendHand (result type 0x0) | case 0x1402e42af: calls sub_1402df470 | 36 | 5 | 0 | D-BT07/004, D-BT07/FFR04, D-BT09/029 +33 |
| 86 | mirrored | the selector's unit attacked <cmp> count times this turn (history 0x1B AttackNum) | case 0x1402e6177: calls sub_1402f1580; imm 0x1b | 24 | 5 | 0 | D-BT05/022, D-BT05/025, D-BT05/027 +21 |
| 217 | mirrored | you did not play an order this turn | case 0x1402e6e4d: calls history_query | 21 | 5 | 0 | DZ-BT02/021, DZ-BT02/025, DZ-BT02/030 +18 |
| 8 | mirrored | the number of the selector's cards (+ status 177 for a Mythiarq ability) <cmp> count (0x1402f23a0) | case 0x1402e34f2: calls sub_1402f23a0, ecompare | 5 | 5 | 0 | D-BT01/007, D-BT01/044, D-BT01/097 +2 |
| 95 | mirrored | history PlayOrder this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9650: calls sub_1402e1e70 | 108 | 4 | 0 | D-BT11/002, D-BT11/003, D-BT11/006 +100 |
| 43 | mirrored | (yours - count) <cmp> your opponent's, same query | case 0x1402e37dd: calls query_init, build_card_query, sub_140126e60, sub_14011aff0, query_ | 64 | 4 | 3 | BT01/035, BT01/041, BT01/068 +57 |
| 11 | mirrored | the battle number <cmp> count | case 0x1402e3550: calls ecompare | 27 | 4 | 0 | BT09/011, BT09/026, BT09/028 +24 |
| 28 | mirrored | this ability put a card into the deck (result type 0x24) | case 0x1402e4331: calls sub_1402df470; imm 0x24 | 15 | 4 | 0 | BT15/014, BT15/S10, D-BT01/046 +12 |
| 98 | mirrored | the sum of the grades of the selector's cards <cmp> count (0x1402f1810) | case 0x1402e3cbe: calls sub_1402f1810 | 15 | 4 | 0 | D-BT10/026, D-BT10/FR19, D-BT12/081 +12 |
| 12 | mirrored | a card of the query is a unit (sub_1402f1c50: card_unit_kind_is 1) | case 0x1402e364c: calls sub_1402f1c50 | 11 | 4 | 0 | D-BT02/104, D-BT02/SP38, D-BT12/011 +8 |
| 23 | mirrored | this ability's results do not include Discard (result type 0x2) | case 0x1402e42fa: calls sub_1402df470 | 6 | 4 | 0 | D-BT01/111, D-BT01/SP37, DZ-BT01/128 +3 |
| 215 | mirrored | your vanguard was placed in the ride phase this turn | case 0x1402e9dfc: calls sub_1402e1e70; imm 0x29 | 6 | 4 | 0 | D-PR/690, D-PR/761, D-PR/763 +3 |
| 42 | mirrored | history SelfRearguardRetreat this turn | case 0x1402e7255: calls history_query | 2 | 4 | 0 | D-BT02/046, D-BT02/SP37 |
| 152 | mirrored | it is your battle phase (game+0x33d8 == you, +0x33e0 == 5) | case 0x1402e3e38 | 36 | 3 | 0 | D-BT09/047, D-BT09/FR23, D-LBT04/019 +33 |
| 77 | mirrored | the query's last card (none: this card) is a unit on RC (sub_1401190b0) | case 0x1402e3a37: calls sub_1402edc50 | 30 | 3 | 0 | D-BT12/003, D-BT12/006, D-BT12/009 +27 |
| 60 | mirrored | this ability's results do not include AppendHand (result type 0x0) | case 0x1402e440c: calls sub_1402df470 | 28 | 3 | 0 | D-BT05/002, D-BT05/051, D-BT05/SP02 +25 |
| 208 | mirrored | this ability's results include CounterBlast (result type 0x7) | case 0x1402e4b79: calls sub_14014c250 | 28 | 3 | 0 | D-SS05/008, D-SS05/FFR04, DZ-BT02/016 +25 |
| 206 | mirrored | history DriveCheck this turn (opponent's), card filter 4=2 | case 0x1402e85d1: calls sub_140126e60, sub_1402e1ed0; imm 0xe | 20 | 3 | 0 | D-SS05/005, D-SS05/006, D-SS05/007 +17 |
| 207 | mirrored | history DamageCheck this turn (opponent's), card filter 4=2 | case 0x1402e8661: calls sub_140126e60, sub_1402e1ed0; imm 0xf | 20 | 3 | 0 | D-SS05/005, D-SS05/006, D-SS05/007 +17 |
| 282 | mirrored | a card this ability revealed passes the subject pair (result 0x1C) | case 0x1402e4ebe: calls sub_14014c250; imm 0x1c | 18 | 3 | 0 | D-BT11/003, D-BT11/006, D-BT11/012 +15 |
| 33 | mirrored | this ability did not call a card (no result type 3) | case 0x1402e435f: calls sub_1402df470 | 17 | 3 | 0 | D-BT01/061, D-BT12/011, D-BT12/FFR11 +14 |
| 39 | mirrored | a card in the zone has grade <cmp> count | case 0x1402e36c6: calls sub_1402eeaf0 | 16 | 3 | 2 | BT02/042, BT05/043, BT09/071 +13 |
| 183 | mirrored | the query's last card (none: this card) is on GC (sub_1402eda40: position 7) | case 0x1402e40ba: calls sub_1402eda40 | 15 | 3 | 0 | D-BT12/003, D-BT12/006, D-BT12/009 +12 |
| 83 | mirrored | this unit is on the back row center | case 0x1402e3a4b: calls sub_1402ed820 | 13 | 3 | 0 | D-BT10/009, D-BT10/047, D-BT10/FFR09 +10 |
| 93 | mirrored | this ability's results include PutOrderZone from the hand (result type 0xf) | case 0x1402e4548: calls sub_1402df470; imm 0xf | 13 | 3 | 0 | D-BT07/069, D-BT07/073, D-PR/1010 +10 |
| 84 | mirrored | a card the selector finds (this unit) is "Friends" (status 62, 0x1402ee6c0) | case 0x1402e3a75: calls sub_1402ee6c0 | 4 | 3 | 0 | D-LBT02/048, D-LBT03/066, DZ-LBT01/055 +1 |
| 233 | mirrored | history Entry this turn (query flags 0xd), source filter 8=20 | case 0x1402e8baf: calls sub_1402e1ed0; imm 0x31, 0xd, 0x14 | 2 | 3 | 0 | DZ-BT02/058, DZ-BT02/FR32 |
| 160 | mirrored | this ability's results include Reveal (result type 0x1c) | case 0x1402e47cc: calls sub_1402df470; imm 0x1c | 188 | 2 | 1 | BT02/069, BT06/004, BT06/005 +185 |
| 27 | mirrored | your World is Abyssal Dark Night (fighter_has_world 2: player status 0x13) | case 0x1402e3624: calls sub_1402e3150 | 43 | 2 | 0 | D-BT01/005, D-BT01/039, D-BT01/040 +30 |
| 148 | mirrored | this ability's results include Ride (result type 0x18) | case 0x1402e476f: calls sub_1402df470; imm 0x18 | 39 | 2 | 0 | BT16/002, BT16/L03, BT16/S02 +36 |
| 89 | mirrored | a card of the query has critical <cmp> count (sub_1402ec570) | case 0x1402e3aa4: calls sub_1402ec570 | 30 | 2 | 0 | D-BT12/039, D-BT12/058, D-BT12/FR07 +27 |
| 14 | mirrored | no history PersonaRide this turn | case 0x1402e6c4b: calls history_query | 21 | 2 | 0 | D-BT02/020, D-BT02/SP20, D-BT03/DSR01 +18 |
| 26 | mirrored | your World is Dark Night (fighter_has_world 1: player status 0x12) | case 0x1402e35e6: calls fighter_of, fighter_has_world; imm 0x1c | 21 | 2 | 0 | D-BT01/005, D-BT01/084, D-BT01/SP05 +16 |
| 25 | mirrored | every card in your order zone is a World (0x1402e0ea0) | case 0x1402e351b: calls sub_1402e0ea0 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 126 | mirrored | history EitherRearguardPutDeckBottom this turn | case 0x1402eaf45: calls sub_1402e1ed0; imm 0x13 | 5 | 2 | 0 | D-SS03/005, D-SS03/010, DZ-BT11/026 +2 |
| 139 | mirrored | the last card the selector finds has history EntryRearguard this turn | case 0x1402e640d: calls per_card_history; imm 0x32 | 5 | 2 | 0 | D-LBT04/012, D-LBT04/FFR12, D-LBT04/LSR06 +2 |
| 48 | mirrored | this ability's results include Imprison (result type 0x5) | case 0x1402e439a: calls sub_1402df470 | 4 | 2 | 0 | D-BT03/084, DZ-BT02/008, DZ-BT02/FFR08 +1 |
| 82 | mirrored | history Singing (query flags 0x5) this turn | case 0x1402e78af: calls history_query; imm 0x11 | 4 | 2 | 0 | D-LBT01/009, D-LBT01/020, D-LBT01/SP09 +1 |
| 276 | mirrored | history EnergyBlast this turn (query flags 0x129) <cmp> count (count 0: any) | case 0x1402eaa06: calls sub_1402e1e70; imm 0x4a, 0x129 | 4 | 2 | 0 | DZ-BT08/FFR01, DZ-BT08/SEC01, DZ-BT08/SR01 +1 |
| 65 | mirrored | history Ride this turn, card filter 18=3 | case 0x1402e767b: calls sub_1402e1ed0; imm 0x10, 0x12 | 2 | 2 | 0 | D-BT05/077, D-TD03/001 |
| 224 | mirrored | history EntryRearguard this turn (query flags 0xd), source filter 2=112 | case 0x1402e898a: calls sub_1402e1ed0; imm 0x32, 0xd, 0x70 | 2 | 2 | 0 | DZ-BT01/063, DZ-BT01/FR29 |
| 235 | mirrored | the number of this ability's PutSoul results <cmp> count (sub_1402df4e0, type 0xe) | case 0x1402e4526: calls sub_1402df4e0; imm 0xe | 2 | 2 | 0 | DZ-BT02/079, DZ-BT02/083 |
| 168 | mirrored | this ability's results do not include Reveal (result type 0x1c) | case 0x1402e4827: calls sub_1402df470; imm 0x1c | 70 | 1 | 0 | D-BT11/085, D-BT12/035, D-BT12/070 +67 |
| 10 | mirrored | the highest power in the zone (0 if none) <cmp> count | case 0x1402e3529: calls sub_1402ef7a0 | 30 | 1 | 1 | BT03/020, BT03/S12, BT04/004 +27 |
| 288 | mirrored | the last card the selector finds has history Select this turn (query flags 0xd), source filter 2=150, source filter 18=3 | case 0x1402e668e: calls per_card_history; imm 0x4b, 0xd, 0x96, 0x12 | 25 | 1 | 0 | D-PR/1143, D-PR/1269, D-PR/1270 +22 |
| 100 | mirrored | the number of different grades among the selector's cards <cmp> count (0x1402ec7c0) | case 0x1402e3cf9: calls sub_1402ec7c0 | 22 | 1 | 0 | D-BT07/006, D-BT07/038, D-BT07/FFR06 +19 |
| 143 | mirrored | you are in Final Burst (fighter status 111, sub_1402e0a20) | case 0x1402e3dcb: calls sub_1402e0a20 | 16 | 1 | 0 | D-BT09/005, D-BT09/024, D-BT09/DSR01 +11 |
| 193 | mirrored | a card the selector finds is in the {i:35} state (status 145, 0x1402f0b40) | case 0x1402e40ce: calls sub_1402f0b40 | 15 | 1 | 0 | D-BT13/034, D-BT13/090, D-BT13/FR34 +8 |
| 272 | mirrored | no history RearguardAttackBattleDriveCheck this turn | case 0x1402e8eb6: calls history_query; imm 0x49 | 15 | 1 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 +12 |
| 36 | mirrored | history Alchemagic this turn | case 0x1402e7157: calls history_query | 13 | 1 | 0 | D-BT02/051, D-BT04/029, D-BT04/SP29 +10 |
| 112 | mirrored | the selector's card (none: this card) is in the {i:29} state (0x1402f0d50, card_state_29) | case 0x1402e3d47: calls sub_1402f0d50 | 13 | 1 | 0 | D-BT06/002, D-BT06/003, D-BT06/021 +8 |
| 132 | mirrored | this ability's results include Stand (result type 0x13) | case 0x1402e46b9: calls sub_1402df470; imm 0x13 | 13 | 1 | 0 | D-BT08/016, D-BT08/FFR16, D-PR/1121 +10 |
| 102 | mirrored | you rode by a card's effect this turn (any ability) | case 0x1402e7a6d: calls sub_1402e1ed0; imm 0x10 | 11 | 1 | 0 | BT03/007, BT03/036, BT03/038 +8 |
| 58 | mirrored | this ability did no Counter Blast (no result type 7, costs too) | case 0x1402e43e4: calls sub_1402df470 | 9 | 1 | 0 | D-BT03/107, D-PR/1081, D-PR/1082 +6 |
| 178 | mirrored | the number of this ability's PutOrderZone results <cmp> count (sub_1402df4e0, type 0xa) | case 0x1402e4864: calls sub_1402df4e0; imm 0xa | 9 | 1 | 0 | D-BT12/027, D-BT12/FR19, DZ-BT01/007 +6 |
| 284 | mirrored | this ability's results include SoulBlast (result type 0x25) | case 0x1402e4f65: calls sub_14014c250; imm 0x25 | 9 | 1 | 0 | D-BT02/045, D-BT02/SP36, DZ-BT02/033 +6 |
| 3 | mirrored | the selector's card (none: this card) is in the {i:23} state (same case as 2) | case 0x1402e348e: calls sub_1402f0930 | 8 | 1 | 0 | D-BT01/011, D-BT01/SP11, D-BT03/061 +5 |
| 314 | mirrored | the last card the selector finds has history ThisUnitOriginAutoAbilityStand this turn | case 0x1402e9134: calls per_card_history; imm 0x52 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 315 | mirrored | no history ThisRidePersonaRide this turn | case 0x1402eb01e: calls history_query; imm 0x53 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 119 | mirrored | history BoostNum <cmp> count | case 0x1402e7bce: calls history_query; imm 0x1c | 4 | 1 | 0 | D-BT07/014, D-BT07/FFR14 |
| 121 | mirrored | no history OperateSelfProduct this turn | case 0x1402e992e: calls sub_1402e1ed0; imm 0x15 | 4 | 1 | 0 | D-BT07/009, D-BT07/023, D-BT07/FFR09 +1 |
| 131 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0x9) | case 0x1402e6396: calls per_card_history; imm 0x32 | 4 | 1 | 0 | D-BT08/015, D-BT08/FFR15, DZ-BT11/057 +1 |
| 189 | mirrored | no history SelfRearguardStand (query flags 0x8) this turn | case 0x1402e8179: calls history_query; imm 0xc | 4 | 1 | 0 | D-BT13/024, D-BT13/FR12, D-PR/1269 +1 |
| 266 | mirrored | history EntryRearguard <cmp> count | case 0x1402e8da6: calls history_query; imm 0x32 | 4 | 1 | 0 | DZ-BT03/117, DZ-BT11/031, DZ-BT11/FR25 +1 |
| 216 | mirrored | history SoulCharge <cmp> count | case 0x1402ea4a2: calls history_query | 3 | 1 | 0 | DZ-BT02/024, DZ-BT02/FR10, DZ-BT02/SR12 |
| 219 | mirrored | history SelfDominateUnitAttackNum this turn | case 0x1402e88d2: calls sub_1402e1ed0; imm 0x40 | 3 | 1 | 0 | D-SS09/005, D-SS09/006, D-SS09/007 |
| 297 | mirrored | history PutSelfOrderZoneMusic this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea0b5: calls sub_1402e1e70; imm 0x4e | 3 | 1 | 0 | DZ-LBT01/031, DZ-LBT01/FR10, DZ-LBT01/SR29 |
| 32 | mirrored | history SoulCharge this turn | case 0x1402e6fd1: calls history_query | 2 | 1 | 0 | D-BT01/070, DZ-LBT02/081 |
| 101 | mirrored | history RidedEntryVanguard this turn, card filter 22=3 | case 0x1402e79e2: calls sub_1402e1ed0; imm 0x28, 0x16 | 2 | 1 | 0 | D-BT06/012, D-BT06/FFR12 |
| 122 | mirrored | history OperateSelfProduct this turn | case 0x1402e99af: calls sub_1402e1ed0; imm 0x15 | 2 | 1 | 0 | D-BT07/009, D-BT07/FFR09 |
| 127 | mirrored | history SelfCardPutSoulFromRearguard <cmp> count | case 0x1402e9ac6: calls history_query; imm 0x1e | 2 | 1 | 0 | D-BT08/002, D-BT08/FFR02 |
| 169 | mirrored | history OpponentRearguardRetreat this turn (query flags 0xd) | case 0x1402ea23e: calls sub_1402e1ed0; imm 0xd | 2 | 1 | 0 | D-BT12/019, D-BT12/FR04 |
| 171 | mirrored | history OpponentCardImprison this turn | case 0x1402ea2a0: calls sub_1402e1ed0; imm 0x38 | 2 | 1 | 0 | D-BT12/026, D-BT12/FR18 |
| 194 | mirrored | no card the selector finds is in the {i:35} state | case 0x1402e40e2: calls sub_1402f0b40 | 2 | 1 | 0 | D-BT13/034, D-BT13/FR34 |
| 195 | mirrored | history SelfVanguardBoostNum <cmp> count | case 0x1402e8283: calls history_query; imm 0x1d | 2 | 1 | 0 | D-BT13/034, D-BT13/FR34 |
| 212 | mirrored | history EntryVanguard <cmp> count | case 0x1402e86f1: calls history_query; imm 0x27 | 2 | 1 | 0 | D-LBT04/050, D-LBT04/FR33 |
| 240 | mirrored | history VanguardCriticalDivineSkill this turn (query flags 0x8) | case 0x1402e8c97: calls sub_1402e1ed0; imm 0x44 | 2 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16 |
| 1007 | mirrored | mod engine: this unit has not done Legion yet |  | 67 | 0 | 0 | BT16/001, BT16/002, BT16/003 +64 |
| 85 | mirrored | a card the selector finds has only clan `count` (0x1402ef150) | case 0x1402e3a89: calls sub_1402ef150 | 65 | 0 | 0 | D-BT05/006, D-BT05/SP06, D-PR/1271 +39 |
| 1006 | mirrored | mod engine: this unit is in Legion (legion.c) |  | 63 | 0 | 0 | BT16/001, BT16/002, BT16/003 +56 |
| 49 | mirrored | the selector's card's grade <cmp> the opponent's same selector card (0x1402e10a0) | case 0x1402e38db: calls query_init, build_card_query, sub_1402e10a0, DataTransferBase::vf1 | 40 | 0 | 0 | D-BT03/097, D-BT09/039, D-BT09/043 +37 |
| 1013 | mirrored | mod engine: your vanguard is in Legion |  | 36 | 0 | 0 | BT16/029, BT16/030, BT16/036 +33 |
| 159 | mirrored | this ability chose a card or paid a cost (result type 0x1a) | case 0x1402e4797: calls sub_1402df470; imm 0x1a | 33 | 0 | 0 | BT08/028, BT08/064, D-BT10/025 +30 |
| 327 | mirrored | the query's last card (none: this card) has the persona ride icon (cond_has_persona_vanguard) | case 0x1402e4281: calls cond_has_persona_vanguard | 23 | 0 | 0 | D-PR/1214, DZ-BT07/002, DZ-BT07/005 +20 |
| 1009 | mirrored | mod engine: your World is Stray Garden (status 495, action 445) |  | 23 | 0 | 0 | DZ-BT10/015, DZ-BT10/037, DZ-BT10/062 +14 |
| 1124 | mirrored | mod engine (dzbt11_e3.c): option `count` was picked in this resolution |  | 23 | 0 | 0 | D-PR/1273, D-PR/1274, D-PR/1390 +20 |
| 81 | mirrored | history AttackHitSelfVanguard this turn | case 0x1402e7831: calls history_query; imm 0xb | 22 | 0 | 0 | D-LBT01/117, DZ-BT11/019, DZ-BT11/024 +19 |
| 90 | mirrored | a card of the query has a critical status not from a trigger (sub_1402eed30: status 2, source != 3) | case 0x1402e3afc: calls sub_1402eed30 | 19 | 0 | 0 | D-LBT03/028, D-LBT03/FR35, D-PR/1371 +16 |
| 91 | mirrored | a card of the query has BASE critical <cmp> count (sub_1402ec570 flag 1) | case 0x1402e3ad0: calls sub_1402ec570 | 19 | 0 | 0 | D-LBT03/028, D-LBT03/FR35, D-PR/1371 +16 |
| 161 | mirrored | this unit is on a circle with a marker (subject 1: that marker card) | case 0x1402e3f16: calls sub_1402eef60 | 18 | 0 | 0 | D-BT10/057, D-BT10/065, D-BT10/071 +15 |
| 204 | mirrored | the number of orders you played this turn <cmp> count (sub_140135b70: fighter +0x9a10) | case 0x1402e40f8: calls fighter_of, sub_140135b70, ecompare; imm 0x1c | 17 | 0 | 0 | D-LBT04/005, D-LBT04/026, D-LBT04/FFR05 +14 |
| 281 | mirrored | no unit of the list stands (empty list: this card stands) | case 0x1402e41d8: calls sub_1402efbf0 | 15 | 0 | 1 | BT01/039, BT04/061, BT04/063 +12 |
| 1011 | mirrored | mod engine: it is your turn |  | 14 | 0 | 0 | D-PR/1515, DZ-BT10/013, DZ-BT10/042 +11 |
| 1001 | mirrored | mod engine: not condition 1000 |  | 13 | 0 | 0 | D-PR/1385, D-PR/1513, DZ-BT10/053 +10 |
| 1019 | mirrored | mod engine (dzbt10_e3.c): cards paid for this activation's cost (subject = part + 1) <cmp> count |  | 13 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT10/001 +10 |
| 196 | mirrored | your opponent's vanguard was placed by an ability this turn (history 0x27, flag 8, opponent) | case 0x1402e8307: calls sub_140126e60, history_query; imm 0x27 | 11 | 0 | 0 | D-BT13/040, D-BT13/044, D-BT13/048 +8 |
| 197 | mirrored | your opponent's vanguard was NOT placed by an ability this turn (196 negated) | case 0x1402e8399: calls sub_140126e60, history_query; imm 0x27 | 11 | 0 | 0 | D-BT13/040, D-BT13/044, D-BT13/048 +8 |
| 210 | mirrored | this ability discarded nothing (no result type 2) | case 0x1402e430f: calls sub_140126e60, sub_1402df470 | 10 | 0 | 0 | BT11/007, BT11/S07, BT16/009 +7 |
| 328 | mirrored | this ability's results include EnergyBlast (result type 0x31) | case 0x1402e50f2: calls sub_14014c250; imm 0x31 | 10 | 0 | 0 | DZ-LBT02/014, DZ-LBT02/FFR13, DZ-LBT02/SR13 +7 |
| 1025 | mirrored | mod engine (dzbt10_e4.c): this turn's history like 1000, the filters on the SOURCE card |  | 10 | 0 | 0 | DZ-BT09/EX09, DZ-BT10/019, DZ-BT10/FR01 +7 |
| 41 | mirrored | a card in the zone has NOT grade <cmp> count | case 0x1402e36f2: calls sub_1402eeaf0 | 9 | 0 | 2 | BT02/042, BT05/043, BT09/071 +6 |
| 180 | mirrored | history PutDropFromOrderZone this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea2f6: calls sub_1402e1e70; imm 0x3a | 9 | 0 | 0 | D-BT12/078, D-LBT04/021, D-LBT04/FR04 +6 |
| 230 | mirrored | this ability's results do not include Imprison (result type 0x5) | case 0x1402e43ad: calls sub_1402df470 | 9 | 0 | 0 | DZ-BT02/053, DZ-BT02/FR23, DZ-BT07/039 +6 |
| 263 | mirrored | no history RidePhaseEntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9e89: calls sub_1402e1e70; imm 0x29 | 9 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT09/010 +6 |
| 1004 | mirrored | mod engine: this card has a record of history type `subject` this turn |  | 9 | 0 | 0 | D-PR/1341, DZ-BT09/020, DZ-BT09/075 +6 |
| 1103 | mirrored | mod engine: not condition 1102 |  | 9 | 0 | 0 | D-PR/1271, D-PR/1272, DZ-BT11/021 +6 |
| 190 | mirrored | no history PutSelfOrderZoneBase this turn | case 0x1402ea421: calls sub_1402e1ed0; imm 0x1a | 8 | 0 | 0 | D-BT13/025, D-BT13/FR17, DZ-BT08/027 +5 |
| 1002 | mirrored | mod engine: it is phase `subject` (subject_value 1 your turn / 2 opponent's) |  | 8 | 0 | 0 | DZ-BT11/072, DZ-LBT02/010, DZ-LBT02/024 +5 |
| 47 | mirrored | the subject is not a boosted attacker (no battle: true) | case 0x1402e38c5: calls sub_1402ebf40 | 7 | 0 | 0 | D-BT03/064, DZ-BT10/007, DZ-BT10/FFR07 +4 |
| 250 | mirrored | your vanguard's attack has not hit this turn | case 0x1402e7351: calls history_query; imm 0xa | 7 | 0 | 0 | BT15/008, BT15/S08, DZ-BT03/023 +4 |
| 333 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd), source filter 2=112, source filter 18=3 | case 0x1402e67cc: calls per_card_history; imm 0x32, 0xd, 0x70, 0x12 | 7 | 0 | 0 | DZ-BT07/012, DZ-BT07/FFR12, DZ-BT07/SR24 +4 |
| 349 | mirrored | history OpponentRearguardBind <cmp> count | case 0x1402e70d3: calls history_query; imm 0x5d | 7 | 0 | 0 | DZ-BT08/003, DZ-BT08/FFR03, DZ-BT08/SR03 +4 |
| 1102 | mirrored | mod engine (dzbt11_e1.c): this card's latest record of type `subject` matches the flags |  | 7 | 0 | 0 | DZ-BT11/021, DZ-BT11/FR03, DZ-BT11/SR06 +4 |
| 46 | mirrored | your vanguard's attack hit this turn | case 0x1402e72d3: calls history_query; imm 0xa | 6 | 0 | 0 | D-BT03/062, DZ-BT12/043, DZ-BT12/FR05 +3 |
| 138 | mirrored | no history SelfUnitStand (query flags 0x8) this turn | case 0x1402e7c63: calls history_query; imm 0xd | 6 | 0 | 0 | D-PR/1121, D-PR/1261, D-PR/425 +3 |
| 147 | mirrored | history SelfCardPutSoulFromOrderZone this turn | case 0x1402e7cef: calls history_query; imm 0x18 | 6 | 0 | 0 | D-BT10/046, D-BT10/FR22, D-BT13/047 +3 |
| 192 | mirrored | history EntryRearguardFromDrop this turn | case 0x1402e8205: calls history_query; imm 0x33 | 6 | 0 | 0 | D-BT13/033, D-BT13/FR33, D-PR/1057 +3 |
| 251 | mirrored | your vanguard's hits this turn <cmp> count | case 0x1402e73d1: calls history_query; imm 0xa | 6 | 0 | 0 | DZ-BT03/023, DZ-BT03/FR04, DZ-BT03/SR08 |
| 255 | mirrored | history EitherCardPutSelfOrderZone this turn <cmp> count (count 0: any) | case 0x1402ea8a5: calls sub_1402e1e70; imm 0x2c | 6 | 0 | 0 | DZ-BT03/030, DZ-BT03/FR21, DZ-BT03/SR23 +3 |
| 259 | mirrored | history OrderCardPutDrop this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea909: calls sub_1402e1e70; imm 0x3b | 6 | 0 | 0 | DZ-BT03/039, DZ-BT03/FR40, DZ-BT03/SR38 +3 |
| 262 | mirrored | history EitherCardPutSoul this turn (query flags 0x9) <cmp> count (count 0: any) | case 0x1402ea996: calls sub_1402e1e70; imm 0x47 | 6 | 0 | 0 | DZ-BT03/064, DZ-BT03/FR15, DZ-BT07/111 +3 |
| 278 | mirrored | the last card the selector finds has history OrderZoneCardSelect this turn (query flags 0x9), source filter = the row subject | case 0x1402e65f0: calls per_card_history; imm 0x4c | 6 | 0 | 0 | D-SS11/006, D-SS11/086, D-SS11/FFR02 +3 |
| 1065 | mirrored | mod engine 10.6.95 (delete.c): your opponent has a deleted vanguard |  | 6 | 0 | 0 | BT16/009, BT16/046, BT16/048 +3 |
| 31 | mirrored | the last card the selector finds has history Stand this turn (query flags 0x10) | case 0x1402e6087: calls per_card_history; imm 0x2f, 0x10 | 5 | 0 | 0 | DZ-BT05/095, DZ-BT11/001, DZ-BT11/FFR01 +2 |
| 59 | mirrored | this ability retired a unit (result type 8, costs too) | case 0x1402e43f9: calls sub_1402df470 | 5 | 0 | 2 | BT04/007, BT04/072, D-BT04/108 +2 |
| 308 | mirrored | this ability's results do not include EnergyBlast (result type 0x31) | case 0x1402e496e: calls sub_1402df470; imm 0x31 | 5 | 0 | 0 | DZ-BT05/102, DZ-BT07/013, DZ-BT07/FFR13 +2 |
| 1064 | mirrored | mod engine: different card names among the zone's cards <cmp> count (diffnames.c, 10.6.93) |  | 5 | 0 | 0 | BT15/033, BT15/070, BT15/072 +1 |
| 2 | mirrored | the selector's card (none: this card) is in the {i:23} state (0x1402f0930, card_state_23) | case 0x1402e348e: calls sub_1402f0930 | 4 | 0 | 0 | D-BT02/002, D-BT02/SP02, D-BT03/001 +1 |
| 134 | mirrored | this ability did not put a card into the deck (no result type 0x24) | case 0x1402e4703: calls sub_1402df470; imm 0x24 | 4 | 0 | 0 | D-BT08/037, D-BT08/FR07, D-BT11/036 +1 |
| 155 | mirrored | history PutOrderZone this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9f99: calls sub_1402e1e70; imm 0x2b | 4 | 0 | 0 | D-BT10/009, D-BT10/FFR09, DZ-BT10/052 +1 |
| 202 | mirrored | a trigger unit is among this ability's SoulCharge results (inline 0x14014c250, pair (4, 2)) | case 0x1402e4a45: calls sub_14014c250; imm 0x23 | 4 | 0 | 0 | D-BT13/082, DZ-BT03/079, DZ-BT03/FR44 +1 |
| 236 | mirrored | history SelfCardEntryRearguardFromSoul this turn | case 0x1402e8c41: calls sub_1402e1ed0; imm 0x1f | 4 | 0 | 0 | DZ-BT02/081, DZ-BT03/024, DZ-BT03/FR10 +1 |
| 239 | mirrored | history ReturnHandRearguard this turn | case 0x1402e8824: calls sub_1402e1ed0; imm 0x37 | 4 | 0 | 0 | DZ-BT02/118, DZ-LBT01/025, DZ-LBT01/FR04 +1 |
| 252 | mirrored | history PutSoul (query flags 0x9) <cmp> count | case 0x1402ea785: calls history_query; imm 0x46 | 4 | 0 | 0 | DZ-BT03/025, DZ-BT03/FR11, DZ-BT03/SR14 +1 |
| 271 | mirrored | no history Ride (query flags 0x8) this turn | case 0x1402e8e2a: calls history_query; imm 0x10 | 4 | 0 | 0 | DZ-LBT01/008, DZ-LBT01/FFR08, DZ-LBT01/MSP02 +1 |
| 300 | mirrored | this unit is the boosted attacker and its booster is <<clan count>> | case 0x1402e423e: calls sub_1402ec180 | 4 | 0 | 0 | BT06/005, BT06/034, BT06/S05 +1 |
| 305 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd), source filter 2=121 | case 0x1402e8a1b: calls per_card_history; imm 0x32, 0xd, 0x79 | 4 | 0 | 0 | DZ-BT05/011, DZ-BT05/FFR11, DZ-BT05/SEC04 +1 |
| 320 | mirrored | no history BattlePhaseCallFromSoul this turn | case 0x1402e9223: calls history_query; imm 0x56 | 4 | 0 | 0 | DZ-BT08/022, DZ-BT08/FR04, DZ-BT08/SR07 +1 |
| 345 | mirrored | the last card the selector finds has history Stand this turn (query flags 0x1d) | case 0x1402e6a1f: calls per_card_history; imm 0x2f, 0x1d | 4 | 0 | 0 | DZ-BT11/035, DZ-BT11/FR33, DZ-BT11/SR32 +1 |
| 1022 | mirrored | mod engine: it is your end phase |  | 4 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +1 |
| 1050 | mirrored | mod engine: a declaration starts (declare.c) |  | 4 | 0 | 0 | EB07/004, EB07/014, FC02/005 +1 |
| 1051 | mirrored | mod engine: the deck is back in order |  | 4 | 0 | 0 | EB07/004, EB07/014, FC02/005 +1 |
| 1052 | mirrored | mod engine: the revealed card has the declared name |  | 4 | 0 | 0 | EB07/004, EB07/014, FC02/005 +1 |
| 128 | mirrored | history SelfCardEntryRearguardFromSoul <cmp> count | case 0x1402e9b7a: calls history_query; imm 0x1f | 3 | 0 | 0 | D-BT08/004, D-BT08/066, D-BT08/FFR04 |
| 162 | mirrored | you have a locked rear-guard (the owner's only) | case 0x1402e3f94: calls query_init, query_add_zone, query_count, DataTransferBase::vf1 (+7 | 3 | 0 | 0 | D-SS04/005, D-SS04/006, DZ-BT06/088 |
| 198 | mirrored | history OpponentRearguardRetreat (query flags 0x9) this turn | case 0x1402e842d: calls history_query | 3 | 0 | 0 | D-BT13/063, DZ-BT11/044, DZ-BT11/FR06 |
| 221 | mirrored | you played a blitz order this battle (record type 2 in the battle history game+0x6b0+0xd28) | case 0x1402e53f1: calls sub_140150c10; imm 0xcc8 | 3 | 0 | 0 | DZ-BT01/013, DZ-BT01/FFR13, DZ-BT01/SR29 |
| 225 | mirrored | history OpponentRearguardRetreat this turn (query flags 0x9) | case 0x1402ea1dc: calls sub_1402e1ed0 | 3 | 0 | 0 | D-PR/1275, D-PR/1276, DZ-BT01/084 |
| 260 | mirrored | history EntryVanguard this turn, card filter = the row subject, card filter 18=3 <cmp> count (count 0: any) | case 0x1402e9d3c: calls sub_1402e1e70; imm 0x27, 0x12 | 3 | 0 | 0 | DZ-BT03/036, DZ-BT03/FR32, DZ-BT03/SR32 |
| 264 | mirrored | a trigger unit is among this ability's Discard results (inline 0x14014c250, pair (4, 2)) | case 0x1402e4d8e: calls sub_14014c250 | 3 | 0 | 0 | DZ-BT03/084, DZ-BT03/102, DZ-BT10/106 |
| 275 | mirrored | history Entry <cmp> count | case 0x1402e8d22: calls history_query; imm 0x31 | 3 | 0 | 0 | DZ-LBT01/081, DZ-LBT02/046, DZ-LBT02/FR24 |
| 306 | mirrored | history BindSelfAbilityOpponentCard this turn | case 0x1402e9038: calls history_query; imm 0x51 | 3 | 0 | 0 | DZ-BT05/086, DZ-BT10/052, DZ-BT10/FR22 |
| 318 | mirrored | history VanguardAttack <cmp> count | case 0x1402e919f: calls history_query; imm 0x20 | 3 | 0 | 0 | DZ-BT05/119, DZ-BT06/052, DZ-BT06/FR16 |
| 329 | mirrored | history SelfCardPutAutoMODGauge this turn | case 0x1402e9322: calls sub_1402e1ed0; imm 0x59 | 3 | 0 | 0 | DZ-BT07/040, DZ-BT07/FR19, DZ-BT07/SR20 |
| 342 | mirrored | history PutSelfOrderZoneTiding this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea60a: calls sub_1402e1e70; imm 0x5b | 3 | 0 | 0 | DZ-BT07/048, DZ-BT07/FR35, DZ-BT07/SR34 |
| 350 | mirrored | history BackUnitAttackNum this turn | case 0x1402e7deb: calls history_query; imm 0x5e | 3 | 0 | 0 | DZ-BT08/037, DZ-BT08/FR35, DZ-BT08/SR34 |
| 351 | mirrored | history ReturnHandRearguard (query flags 0xd) this turn | case 0x1402e6a96: calls history_query; imm 0x37, 0xd, 0x12 | 3 | 0 | 0 | DZ-BT08/039, DZ-BT08/FR41, DZ-BT08/SR39 |
| 353 | mirrored | history AttackNum <cmp> count | case 0x1402e9486: calls history_query; imm 0x1b, 0x12 | 3 | 0 | 0 | DZ-BT08/041, DZ-BT08/FR43, DZ-BT08/SR41 |
| 1010 | mirrored | mod engine: your World is not Stray Garden |  | 3 | 0 | 0 | DZ-BT10/037, DZ-BT10/FR35, DZ-BT10/SR34 |
| 1060 | mirrored | mod engine: this unit's critical <cmp> count (eb09.c) |  | 3 | 0 | 0 | EB09/003, EB09/S03, PR/0163 |
| 1062 | mirrored | mod engine: the unlocked unit can still be reached (unlocktarget.c) |  | 3 | 0 | 1 | BT13/007, BT13/081, BT13/S07 |
| 1066 | mirrored | mod engine 10.6.95 (legion.c): you performed Legion this turn |  | 3 | 0 | 0 | BT16/024, BT16/052, FC02/028 |
| 63 | mirrored | this ability's results include PutOrderZone (result type 0xa) | case 0x1402e4440: calls sub_1402df470; imm 0xa | 2 | 0 | 0 | D-SS02/022, DZ-BT05/093 |
| 96 | mirrored | history SoulBlast this turn (query flags 0xd), card filter = the row subject <cmp> count (count 0: any) | case 0x1402e96df: calls sub_1402e1e70; imm 0x22, 0xd | 2 | 0 | 0 | D-LBT02/003, D-LBT02/SP03 |
| 108 | mirrored | no history OpponentRearguardRetreat <cmp> count | case 0x1402e7aca: calls history_query | 2 | 0 | 0 | D-BT10/039, D-BT10/FR07 |
| 113 | mirrored | the last card the selector finds has history MainPhaseEntryRearguard this turn | case 0x1402e632b: calls per_card_history; imm 0x35 | 2 | 0 | 0 | D-LBT03/004, D-LBT03/FFR04 |
| 145 | mirrored | no history PutSelfTriggerZoneTriggerUnit this turn | case 0x1402e9c2e: calls sub_1402e1ed0; imm 0x17 | 2 | 0 | 0 | D-BT09/028, D-BT09/FR20 |
| 149 | mirrored | history EntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9caf: calls sub_1402e1e70; imm 0x27 | 2 | 0 | 0 | D-BT09/033, D-BT09/FR33 |
| 150 | mirrored | no history SelfVanguardAttacked this turn | case 0x1402e9f18: calls sub_1402e1ed0 | 2 | 0 | 0 | D-BT09/037, D-BT09/FR05 |
| 156 | mirrored | history EitherRearguardRetreat this turn | case 0x1402e7d6d: calls history_query | 2 | 0 | 0 | D-BT10/018, D-BT10/FR03 |
| 163 | mirrored | the number of this ability's Retreat results <cmp> count (sub_1402df4e0, type 0x8) | case 0x1402e47df: calls sub_1402df4e0 | 2 | 0 | 0 | D-BT10/001, D-BT10/FFR01 |
| 165 | mirrored | this ability's results include Unlock (result type 0x1e) | case 0x1402e4801: calls sub_1402df470; imm 0x1e | 2 | 0 | 0 | D-SS04/017, DZ-BT06/FFR19 |
| 172 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0x8) | case 0x1402e6478: calls per_card_history; imm 0x32 | 2 | 0 | 0 | D-BT12/033, D-BT12/FR33 |
| 174 | mirrored | history Removal this turn, source filter 2=66 | case 0x1402e7eed: calls sub_1402e1ed0; imm 0x39, 0x42 | 2 | 0 | 0 | D-BT12/044, D-BT12/FR15 |
| 175 | mirrored | history OpponentRearguardRetreat this turn (query flags 0x89) | case 0x1402e7f78: calls sub_1402e1ed0; imm 0x89 | 2 | 0 | 0 | D-BT12/046, D-BT12/FR21 |
| 181 | mirrored | history SelfUnitStand (query flags 0x8) this turn | case 0x1402e80ef: calls history_query; imm 0xd | 2 | 0 | 0 | D-BT12/094, DZ-BT02/093 |
| 200 | mirrored | this ability's results include a card revealed from the hand (result type 0x1d) | case 0x1402e4a32: calls sub_1402df470; imm 0x1d | 2 | 0 | 0 | D-BT13/043, D-BT13/FR15 |
| 213 | mirrored | history VanguardAttack this turn | case 0x1402e87a5: calls sub_1402e1ed0; imm 0x20 | 2 | 0 | 0 | D-LBT04/052, D-LBT04/FR35 |
| 232 | mirrored | the last card the selector finds has history EntryRearguardFromDeck this turn | case 0x1402e6585: calls per_card_history; imm 0x34 | 2 | 0 | 0 | DZ-BT02/056, DZ-BT02/FR30 |
| 238 | mirrored | history EntryRearguard this turn (query flags 0xd) | case 0x1402e8928: calls sub_1402e1ed0; imm 0x32, 0xd | 2 | 0 | 0 | DZ-BT02/102, DZ-BT02/109 |
| 274 | mirrored | this ability's results include Discard (result type 0x2) | case 0x1402e42e7: calls sub_1402df470 | 2 | 0 | 0 | DZ-LBT01/054, DZ-LBT01/FR32 |
| 279 | mirrored | history OrderZoneCardSelect this turn (query flags 0x9), source filter = the row subject <cmp> count (count 0: any) | case 0x1402eaa83: calls sub_1402e1e70; imm 0x4c | 2 | 0 | 0 | D-SS11/007, D-SS11/FFR03 |
| 296 | mirrored | no history PutSelfOrderZoneArena this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea026: calls sub_1402e1e70; imm 0x4f | 2 | 0 | 0 | D-PR/1073, D-PR/1074 |
| 336 | mirrored | this ability's results do not include SoulBlast (result type 0x25) | case 0x1402e51f0: calls sub_14014c250; imm 0x25 | 2 | 0 | 0 | DZ-BT07/071, DZ-BT07/FR08 |
| 352 | mirrored | history PutSelfDamageZone this turn | case 0x1402e9430: calls sub_1402e1ed0; imm 0x5f | 2 | 0 | 0 | DZ-BT08/109, DZ-BT12/099 |
| 356 | mirrored | no history RideFromRideDeck this turn | case 0x1402e9546: calls history_query; imm 0x60 | 2 | 0 | 0 | DZ-BT12/019, DZ-SS10/019 |
| 1003 | mirrored | mod engine: not condition 1002 |  | 2 | 0 | 0 | DZ-BT09/045, DZ-BT09/FR09 |
| 1061 | mirrored | mod engine: your vanguard is {REST} |  | 2 | 0 | 0 | EB09/002, EB09/S02 |
| 1063 | mirrored | mod engine: slot `count` of this player not used in this battle (oncebattle.c, 10.6.91) |  | 2 | 0 | 0 | BT14/004, BT14/S04 |
| 35 | mirrored | this ability's results include PutDrop (result type 0x4) | case 0x1402e4374: calls sub_1402df470 | 1 | 0 | 0 | D-BT02/053 |
| 37 | mirrored | no history CallFromNotHand this turn | case 0x1402e71d5: calls history_query | 1 | 0 | 0 | D-BT02/108 |
| 50 | mirrored | no history SelfRearguardStand (query flags 0x10) this turn | case 0x1402e7455: calls history_query; imm 0xc, 0x10 | 1 | 0 | 0 | D-BT03/110 |
| 62 | mirrored | history AttackHitSelfVanguard this turn, source filter 2=8 | case 0x1402e7565: calls sub_1402e1ed0; imm 0xb | 1 | 0 | 0 | D-SS02/017 |
| 64 | mirrored | history DriveCheck this turn, card filter 22=3 | case 0x1402e75f0: calls sub_1402e1ed0; imm 0xe, 0x16 | 1 | 0 | 0 | D-SS02/026 |
| 66 | mirrored | history SelfRearguardRetreat this turn (query flags 0xd) | case 0x1402e7706: calls sub_1402e1ed0; imm 0xd | 1 | 0 | 0 | D-BT05/079 |
| 71 | mirrored | history SelfRearguardRetreat (query flags 0x29) <cmp> count | case 0x1402e7768: calls history_query; imm 0x29 | 1 | 0 | 0 | D-BT04/102 |
| 114 | mirrored | history SelfRearguardPutDeckBottom this turn | case 0x1402e7b50: calls history_query; imm 0x12 | 1 | 0 | 0 | D-LBT03/080 |
| 179 | mirrored | history SelfCardPutSoulFromRearguard (query flags 0xd) this turn | case 0x1402e8065: calls history_query; imm 0x1e, 0xd | 1 | 0 | 0 | D-BT12/066 |
| 186 | mirrored | history RidedEntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea394: calls sub_1402e1e70; imm 0x28 | 1 | 0 | 0 | D-BT11/060 |
| 199 | mirrored | history EntryRearguard (query flags 0x9) this turn | case 0x1402e84b7: calls history_query; imm 0x32 | 1 | 0 | 0 | D-BT13/094 |
| 214 | mirrored | no history ReturnHandRearguard this turn | case 0x1402e887a: calls sub_1402e1ed0; imm 0x37 | 1 | 0 | 0 | D-LBT04/070 |
| 226 | mirrored | history RearguardPutNotRC this turn (query flags 0xa) | case 0x1402e8ac1: calls sub_1402e1ed0; imm 0x42, 0xa | 1 | 0 | 0 | DZ-BT01/142 |
| 244 | mirrored | history NotPayStrideCost this turn | case 0x1402ea697: calls sub_1402e1ed0; imm 0x48 | 1 | 0 | 0 | D-SS10/T01 |
| 261 | mirrored | this ability's results include CounterCharge (result type 0x2e) | case 0x1402e4d10: calls sub_14014c250; imm 0x2e | 1 | 0 | 0 | BT04/078 |
| 265 | mirrored | history PutSoul (query flags 0x49) <cmp> count | case 0x1402ea815: calls history_query; imm 0x46, 0x49 | 1 | 0 | 0 | DZ-BT03/095 |
| 267 | mirrored | history EntryRearguard (query flags 0x9) <cmp> count | case 0x1402e8541: calls history_query; imm 0x32 | 1 | 0 | 0 | DZ-BT03/125 |
| 303 | mirrored | history EntryGoldPaladinRearguard <cmp> count | case 0x1402e8fb4: calls history_query; imm 0x50 | 1 | 0 | 0 | BT06/077 |
| 311 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd) | case 0x1402e6755: calls per_card_history; imm 0x32, 0xd | 1 | 0 | 0 | DZ-BT05/095 |
| 312 | mirrored | history CallFromNotHand this turn | case 0x1402e90b6: calls history_query | 1 | 0 | 0 | DZ-BT05/098 |
| 319 | mirrored | history EndPhaseSelfCardPutSoul <cmp> count | case 0x1402eab17: calls history_query; imm 0x55 | 1 | 0 | 0 | DZ-SS02/T01 |
| 324 | mirrored | history SelfCardPutDropFromRearguard this turn | case 0x1402e92a3: calls sub_1402e1ed0; imm 0x57 | 1 | 0 | 0 | BT08/032 |
| 326 | mirrored | history DriveCheck this turn | case 0x1402e68a5: calls history_query; imm 0xe | 1 | 0 | 0 | DZ-BT06/095 |
| 332 | mirrored | no history DriveCheck this turn | case 0x1402e6961: calls history_query; imm 0xe | 1 | 0 | 0 | DZ-BT07/126 |
| 341 | mirrored | history EnergyCharge <cmp> count | case 0x1402ea556: calls history_query; imm 0x5a | 1 | 0 | 0 | DZ-BT07/113 |
| 343 | mirrored | no history RidedEntryVanguard this turn, card filter 22=2 | case 0x1402e93a1: calls sub_1402e1ed0; imm 0x28, 0x16 | 1 | 0 | 0 | D-PR/1214 |
| 358 | mirrored | history OpponentRearguardLeaveRC (query flags 0x9) this turn | case 0x1402eab9b: calls history_query; imm 0x61 | 1 | 0 | 0 | DZ-SS11/001 |
| 359 | mirrored | history SoulBlast this turn <cmp> count (count 0: any) | case 0x1402eac25: calls sub_1402e1e70; imm 0x22 | 1 | 0 | 0 | DZ-SS11/002 |
| 360 | mirrored | history BindSelfOrderFromDrop (query flags 0xd) this turn | case 0x1402e95c6: calls history_query; imm 0x62, 0xd | 1 | 0 | 0 | DZ-SS11/028 |
| 362 | mirrored | history RearguardAttackBattleDriveCheck this turn | case 0x1402e8f36: calls history_query; imm 0x49 | 1 | 0 | 0 | DZ-SS11/031 |
| 1053 | mirrored | mod engine: the revealed card has not the declared name |  | 1 | 0 | 0 | EB07/004 |

## Cost types (cost low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 22 | inferred | SB 1+ |  | 3 | 5 | 0 | D-BT05/018, D-BT05/SP18, DZ-SS11/FFR16 |
| 19 | inferred | retire 1+ token units |  | 3 | 4 | 0 | D-BT05/012, D-BT05/SP12, D-BT05/T01 |
| 26 | missing |  |  | 4 | 2 | 0 | D-BT07/042, D-BT07/FR21, EB02/016 +1 |
| 43 | missing |  |  | 4 | 1 | 0 | DZ-BT04/016, DZ-BT04/FFR16, DZ-BT04/SEC05 +1 |
| 29 | inferred | retire a named RG and a token |  | 3 | 1 | 0 | BT06/013, D-BT08/011, D-BT08/FFR11 |
| 40 | inferred | reveal N cards of different grades |  | 2 | 1 | 0 | D-BT13/083, D-BT13/087 |
| 44 | missing |  |  | 2 | 1 | 0 | D-PR/1151, DZ-BT05/080 |
| 39 | inferred | put the named units into the soul |  | 9 | 0 | 3 | BT01/012, BT01/014, BT02/002 +6 |
| 25 | missing |  |  | 6 | 0 | 0 | D-BT06/079, D-BT13/045, D-BT13/FR21 +3 |
| 32 | missing |  |  | 6 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +3 |
| 21 | missing |  |  | 5 | 0 | 0 | D-BT05/076, D-LBT01/045, DZ-BT10/066 +2 |
| 37 | missing |  |  | 5 | 0 | 0 | D-BT12/007, D-BT12/008, D-BT12/FFR07 +2 |
| 17 | missing |  |  | 4 | 0 | 0 | D-BT03/005, D-BT03/SP05, D-SS11/SEC11 +1 |
| 42 | missing |  |  | 4 | 0 | 0 | DZ-BT01/107, DZ-BT09/026, DZ-BT09/FR13 +1 |
| 46 | missing |  |  | 3 | 0 | 0 | DZ-BT05/041, DZ-BT05/FR42, DZ-BT05/SR41 |
| 16 | missing |  |  | 2 | 0 | 0 | D-BT04/051, D-BT13/T01 |
| 30 | missing |  |  | 2 | 0 | 0 | D-PR/389, D-SS11/FFR01 |
| 8 | missing |  |  | 1 | 0 | 0 | D-SS01/036 |
| 14 | missing |  |  | 1 | 0 | 0 | D-BT01/067 |
| 23 | missing |  |  | 1 | 0 | 0 | D-PR/092 |
| 38 | missing |  |  | 1 | 0 | 0 | BT01/005 |
| 41 | missing |  |  | 1 | 0 | 0 | D-LBT04/079 |
| 45 | missing |  |  | 1 | 0 | 0 | DZ-BT05/093 |
| 47 | missing |  |  | 1 | 0 | 0 | DZ-SS08/T01 |
| 1 | mirrored | CB |  | 2732 | 113 | 23 | BT01/001, BT01/002, BT01/004 +2632 |
| 2 | mirrored | SB |  | 1597 | 104 | 13 | BT01/009, BT01/013, BT01/020 +1559 |
| 4 | mirrored | this into soul |  | 686 | 98 | 16 | BT01/078, BT02/001, BT02/023 +676 |
| 3 | mirrored | discard |  | 626 | 57 | 23 | BT01/011, BT01/015, BT01/019 +614 |
| 36 | mirrored | EB |  | 763 | 42 | 0 | D-IB01/009, D-PR/1012, D-PR/1016 +751 |
| 7 | mirrored | retire |  | 424 | 42 | 8 | BT01/016, BT02/013, BT02/024 +411 |
| 18 | mirrored | pay one of the following options (entries with entry condition 18 = option index; pay kind 0x1a, no act) |  | 61 | 19 | 0 | D-BT03/050, D-BT03/SP28, D-PR/1171 +51 |
| 9 | mirrored | bind |  | 241 | 17 | 1 | BT08/017, BT08/S12, BT12/004 +231 |
| 11 | mirrored | put on the bottom of the deck |  | 211 | 16 | 2 | BT05/034, BT07/007, BT07/S07 +208 |
| 33 | mirrored | FightActRemoval: remove the chosen cards from the game (pay kind 0x16) |  | 88 | 16 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +85 |
| 5 | mirrored | reveal (this card / a matching card from hand) |  | 76 | 12 | 0 | BT15/052, BT15/059, BT15/086 +73 |
| 6 | mirrored | {REST} this unit |  | 127 | 11 | 3 | BT01/003, BT01/043, BT01/049 +118 |
| 12 | mirrored | put into the drop zone (top N of the deck / this card) |  | 62 | 11 | 1 | BT02/003, BT02/051, BT02/S03 +59 |
| 27 | mirrored | discard cards with a total grade >= N (the Stride Step cost; action 206 cards count as grade N) |  | 24 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +21 |
| 28 | mirrored | turn N face-down cards of the zone face up (G zone: 'turn a card from G zone face up') |  | 8 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +5 |
| 31 | mirrored | put N chosen cards into the ride deck face up |  | 39 | 3 | 0 | D-BT09/097, D-BT12/003, D-BT12/006 +36 |
| 35 | mirrored | bind face down (cost act 0x17): this card or the zone's cards |  | 14 | 2 | 0 | D-BT10/017, D-BT10/018, D-BT10/059 +11 |
| 24 | mirrored | Soul-Blast N cards with different grades (cost act 2) |  | 13 | 1 | 0 | D-BT07/005, D-BT07/DSR02, D-BT07/FFR05 +10 |
| 34 | mirrored | lock N of your rear-guards |  | 31 | 0 | 0 | BT12/003, BT12/007, BT12/008 +28 |
| 15 | mirrored | put a card from hand into the damage zone |  | 17 | 0 | 0 | BT06/002, BT06/011, BT06/025 +14 |
| 48 | mirrored | retire one or more, up to N (cost act 7) |  | 11 | 0 | 0 | DZ-BT08/017, DZ-BT08/FFR17, DZ-BT08/SR37 +8 |
| 10 | mirrored | put on the top of the deck |  | 7 | 0 | 1 | BT05/022, BT05/026, BT05/041 +4 |
| 20 | mirrored | this card / unit on top of the deck |  | 6 | 0 | 3 | BT01/010, BT01/S08, BT03/009 +3 |

## Effect actions

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 23 | inferred | drive +N | effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | 280 | 46 | 0 | BT11/003, BT11/S03, D-BT01/008 +257 |
| 208 | inferred | activate persona ride | effect dispatcher 0x1402f5140 case 0x1402f5b69: builds FightActAbilityPersonaRide | 36 | 20 | 0 | D-BT08/033, D-BT10/036, D-BT10/FR41 +33 |
| 14 | inferred | rear-guards cannot be chosen by the opponent | effect dispatcher case 0x1402f60dc: status 8 CannotChoice (action -> status table 0x140802 | 72 | 19 | 0 | D-BT01/020, D-BT01/034, D-BT01/DSR01 +69 |
| 29 | inferred | call as {REST} to separate RCs | effect dispatcher 0x1402f5140 case 0x1402f51ce: builds FightActCall | 57 | 15 | 1 | BT05/022, BT05/026, BT05/041 +54 |
| 31 | inferred | heal | effect dispatcher 0x1402f5140 case 0x1402f54d7: builds FightActHeal | 19 | 14 | 0 | BT06/009, BT06/021, BT06/S09 +16 |
| 280 | inferred | rear-guards cannot be moved by the opponent | effect dispatcher case 0x1402f6049: status 149 CannotPutNonRCircleOpponentCardAbility (act | 4 | 10 | 0 | D-PR/1015, D-SS11/045, DZ-BT09/065 +1 |
| 135 | inferred | gets the power of the chosen unit | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 8 | 0 | D-BT05/013, D-BT05/SP13, D-BT12/015 +6 |
| 43 | missing |  | effect dispatcher case 0x1402f60dc: status 21 AttackRearguardDriveCheck (action -> status  | 3 | 8 | 0 | D-BT01/022, D-BT01/SP22, D-PR/1061 |
| 21 | inferred | can attack from the back row | effect dispatcher case 0x1402f60dc: status 14 AttackFromBackCircle (action -> status table | 53 | 7 | 0 | D-BT02/009, D-BT02/SP09, D-BT03/DSR01 +50 |
| 200 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5b34: builds FightActGetCrest | 8 | 6 | 0 | D-PR/1370, D-SS03/003, D-SS04/003 +5 |
| 154 | missing |  | effect dispatcher case 0x1402f60dc: status 74 ChangeRDCostSB (action -> status table 0x140 | 5 | 6 | 0 | D-LBT01/082, D-LBT01/SP41, D-SS06/002 +2 |
| 178 | inferred | can be played from drop | effect dispatcher case 0x1402f60dc: status 88 CanPlayFromDrop (action -> status table 0x14 | 44 | 5 | 0 | D-BT11/038, D-BT11/FR07, D-LBT03/025 +41 |
| 179 | inferred | to the deck bottom instead of the drop | effect dispatcher case 0x1402f60dc: status 89 EndPlayPutDeckBottom (action -> status table | 23 | 5 | 0 | D-LBT03/025, D-LBT03/FR25, DZ-BT02/021 +20 |
| 105 | inferred | return to the deck | effect dispatcher 0x1402f5140 case 0x1402f5516: builds FightActReturnDeck | 88 | 4 | 9 | BT01/020, BT01/025, BT01/027 +85 |
| 287 | inferred | you cannot persona ride this turn | effect dispatcher case 0x1402f60dc: status 156 CannotPersonaRide (action -> status table 0 | 7 | 4 | 0 | D-PR/690, D-PR/761, D-PR/763 +4 |
| 40 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5545: builds FightActReturnDeck | 4 | 4 | 0 | D-BT01/008, D-BT01/SP08, D-BT12/030 +1 |
| 114 | inferred | +N power for each card paid | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 4 | 0 | D-BT05/012, D-BT05/SP12, D-BT05/T01 |
| 321 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 4 | 0 | D-PR/1124, D-PR/1125, DZ-BT03/043 |
| 71 | inferred | cannot intercept | effect dispatcher case 0x1402f60dc: status 39 CannotIntercept (action -> status table 0x14 | 61 | 3 | 2 | BT02/006, BT02/S06, BT06/007 +58 |
| 56 | inferred | CONT: power per matching rear-guard | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 15 | 3 | 0 | BT04/020, BT04/S11, BT10/003 +12 |
| 160 | inferred | persona ride also powers the back row | effect dispatcher case 0x1402f60dc: status 80 PersonaRideIncPowerBC (action -> status tabl | 11 | 3 | 0 | D-BT07/030, D-BT07/FR31, D-BT08/026 +8 |
| 143 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f582a: builds FightActSing | 8 | 3 | 0 | D-LBT01/003, D-LBT01/LSR03, D-LBT01/SP03 +2 |
| 149 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5857: builds FightActPutOrderZone | 4 | 3 | 0 | D-LBT01/038, D-LBT01/084, D-LBT01/SP37 +1 |
| 312 | missing |  | effect dispatcher case 0x1402f60dc: status 168 CanNextStrideWithoutPayingCost (action -> s | 1 | 3 | 0 | D-SS10/001 |
| 128 | inferred | turn a damage card face up | effect dispatcher 0x1402f5140 case 0x1402f568f: builds FightActFaceChange | 79 | 2 | 7 | BT01/005, BT01/028, BT01/059 +76 |
| 221 | inferred | put a Dragontree marker | effect dispatcher 0x1402f5140 case 0x1402f5cb1: builds FightActPutMarker | 43 | 2 | 0 | D-BT09/003, D-BT09/006, D-BT09/009 +40 |
| 26 | inferred | deal N damage to the chosen vanguard | effect dispatcher 0x1402f5140 case 0x1402f5463: per target card+0x28 += the per-x amount ( | 20 | 2 | 0 | BT15/002, BT15/S02, D-BT04/002 +17 |
| 58 | inferred | battles every front row unit | effect dispatcher case 0x1402f60dc: status 28 AllBattleFrontUnit (action -> status table 0 | 16 | 2 | 1 | BT06/006, BT06/S06, BT09/008 +13 |
| 115 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5677: builds FightActAbilityEquipment | 14 | 2 | 0 | D-BT04/016, D-BT04/SP16, D-BT07/018 +11 |
| 80 | inferred | CONT: power per opponent's open RC | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 13 | 2 | 0 | BT14/008, BT14/S08, D-BT03/002 +10 |
| 34 | inferred | player status 18 DarkNight (the 1-World half of the World CONT; the count split is from the text) | effect dispatcher case 0x1402f60dc: status 18 DarkNight (action -> status table 0x14080292 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 35 | inferred | player status 19 AbyssalDarkNight (2+ Worlds; the count split is from the text) | effect dispatcher case 0x1402f60dc: status 19 AbyssalDarkNight (action -> status table 0x1 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 57 | missing |  | effect dispatcher case 0x1402f60dc: status 27 MoveHorizontal (action -> status table 0x140 | 6 | 2 | 0 | D-BT02/023, D-BT02/SP23, D-BT06/055 +3 |
| 193 | missing |  | effect dispatcher case 0x1402f60dc: status 95 TreatNormalUnit (action -> status table 0x14 | 6 | 2 | 0 | D-BT07/042, D-BT07/FR21, D-PR/500 +3 |
| 237 | missing |  | effect dispatcher case 0x1402f60dc: status 120 TriggerPower (action -> status table 0x1408 | 6 | 2 | 0 | D-BT10/011, D-BT10/FFR11, DZ-BT04/002 +3 |
| 308 | missing |  | effect dispatcher case 0x1402f60dc: status 166 LostThisAbility (action -> status table 0x1 | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 82 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 2 | 0 | D-BT04/003, D-BT04/SP03, D-BT12/002 +2 |
| 192 | missing |  | effect dispatcher case 0x1402f60dc: status 94 TreatHaveSpecifyValueUnit (action -> status  | 3 | 2 | 0 | D-BT07/042, D-BT07/FR21, D-PR/500 |
| 53 | missing |  | effect dispatcher case 0x1402f60dc: status 25 NextAlchemagicDecreaseCB (action -> status t | 2 | 2 | 0 | D-BT02/010, D-BT02/SP10 |
| 113 | missing |  | effect dispatcher case 0x1402f60dc: status 57 PlayEquipmentOrderNum (action -> status tabl | 2 | 2 | 0 | D-BT04/018, D-BT04/SP18 |
| 129 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 2 | 0 | D-LBT01/022, D-LBT01/SP22 |
| 207 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5b48: builds FightActUnstride | 2 | 2 | 0 | D-SS03/017, DZ-BT06/FFR15 |
| 234 | missing |  | effect dispatcher case 0x1402f60dc: status 118 NextPlayOrderNotPayCost (action -> status t | 2 | 2 | 0 | D-BT10/008, D-BT10/FFR08 |
| 337 | missing |  | effect dispatcher case 0x1402f60dc: status 184 ChangeRDCostEB (action -> status table 0x14 | 1 | 2 | 0 | D-PR/757 |
| 136 | inferred | call the matching revealed cards to GC at {REST} | effect dispatcher 0x1402f5140 case 0x1402f56a6: builds FightActCallGuardian | 59 | 1 | 0 | BT14/011, BT14/012, BT14/013 +56 |
| 242 | inferred | lock | effect dispatcher 0x1402f5140 case 0x1402f5d36: builds FightActLock | 42 | 1 | 1 | BT12/005, BT12/006, BT12/031 +39 |
| 366 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f60b0: builds FightActPutGauge | 8 | 1 | 0 | DZ-BT05/004, DZ-BT05/051, DZ-BT05/FFR04 +5 |
| 391 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f6145: builds FightActAbilityActivate | 8 | 1 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 +5 |
| 102 | missing |  | effect dispatcher case 0x1402f60dc: status 55 LoseDamageNum (action -> status table 0x1408 | 7 | 1 | 0 | D-BT03/003, D-BT03/SP03, D-BT11/004 +4 |
| 134 | missing |  | effect dispatcher case 0x1402f60dc: status 64 NotDecDriveAbility (action -> status table 0 | 7 | 1 | 0 | D-BT05/001, D-BT05/10thSP01, D-BT05/SEC01 +4 |
| 30 | missing |  | effect dispatcher case 0x1402f60dc: status 16 AlchemagicAnotherName (action -> status tabl | 6 | 1 | 0 | D-BT01/009, D-BT01/SP09, D-SS02/009 +3 |
| 104 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 1 | 0 | D-BT03/033, D-BT09/022, D-BT09/FR10 +3 |
| 290 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5f43: builds FightActDominate | 6 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +3 |
| 291 | missing |  | effect dispatcher case 0x1402f5f5a | 6 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +3 |
| 348 | missing |  | effect dispatcher case 0x1402f6098 | 6 | 1 | 0 | D-PR/1156, DZ-BT04/008, DZ-BT04/087 +3 |
| 145 | missing |  | effect dispatcher case 0x1402f60dc: status 68 EnableWhiteWingAndBlackWing (action -> statu | 5 | 1 | 0 | D-LBT01/005, D-LBT01/SP05, DZ-LBT02/036 +2 |
| 360 | missing |  | effect dispatcher case 0x1402f60dc: status 199 Malwyrm (action -> status table 0x140802920 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 62 | missing |  | effect dispatcher case 0x1402f60dc: status 32 CannotMoveOtherRearguard (action -> status t | 4 | 1 | 0 | D-BT02/117, D-BT02/119, D-BT04/055 +1 |
| 303 | missing |  | effect dispatcher case 0x1402f60dc: status 164 AlchemagicAnotherNameFromBindZone (action - | 4 | 1 | 0 | DZ-BT02/013, DZ-BT02/FFR13, DZ-BT02/SEC03 +1 |
| 347 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 1 | 0 | DZ-BT04/016, DZ-BT04/FFR16, DZ-BT04/SEC05 +1 |
| 349 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 1 | 0 | DZ-BT04/008, DZ-BT04/FFR08, DZ-BT04/SEC02 +1 |
| 350 | missing |  | effect dispatcher case 0x1402f6049: status 194 ThisUnitAbilityOverwriteUnitHandInsteadOfPu | 4 | 1 | 0 | DZ-BT04/010, DZ-BT04/FFR10, DZ-BT04/SEC03 +1 |
| 399 | missing |  | effect dispatcher case 0x1402f6049: status 225 CannotPutOrderZoneWithAbilityAltisaria (act | 4 | 1 | 0 | DZ-BT07/095, DZ-BT07/096, DZ-BT07/FR48 +1 |
| 297 | missing |  | effect dispatcher case 0x1402f60dc: status 161 NotGuardianGCallEachDiffGradeLowerLimit (ac | 3 | 1 | 0 | DZ-BT01/050, DZ-BT01/FR44, DZ-BT01/SR42 |
| 32 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT01/010, D-BT01/SP10 |
| 33 | missing |  | effect dispatcher case 0x1402f60dc: status 17 NextAlchemagicNotPaySB (action -> status tab | 2 | 1 | 0 | D-BT01/023, D-BT01/SP23 |
| 147 | missing |  | effect dispatcher case 0x1402f60dc: status 70 CannotGCallTriggerUnit (action -> status tab | 2 | 1 | 0 | D-LBT01/034, D-LBT01/SP40 |
| 155 | missing |  | effect dispatcher case 0x1402f60dc: status 75 CannotAttacked_R_GradeLE (action -> status t | 2 | 1 | 0 | D-LBT01/082, D-LBT01/SP41 |
| 158 | missing |  | effect dispatcher case 0x1402f60dc: status 78 AttackVanguardFromBCGradeGE (action -> statu | 2 | 1 | 0 | D-LBT02/018, D-LBT02/SP18 |
| 209 | inferred | power + the retired token's power | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT08/011, D-BT08/FFR11 |
| 215 | missing |  | effect dispatcher case 0x1402f60dc: status 108 EachAnotherNameSASelfSoulKind (action -> st | 2 | 1 | 0 | D-BT08/014, D-BT08/FFR14 |
| 253 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT11/003, D-BT11/FFR03 |
| 260 | missing |  | effect dispatcher case 0x1402f60dc: status 131 SelfCardAbilityCostRevealG3FromSelfHandNum  | 2 | 1 | 0 | D-BT12/028, D-BT12/FR24 |
| 267 | missing |  | effect dispatcher case 0x1402f60dc: status 136 SelfSoulDesireDevilTreatSpecifyNameAllCard  | 2 | 1 | 0 | D-BT11/041, D-BT11/FR14 |
| 311 | missing |  | effect dispatcher case 0x1402f60dc: status 167 CannotStride (action -> status table 0x1408 | 2 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16 |
| 409 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f60c8: builds FightActPutGauge | 2 | 1 | 0 | DZ-SS08/001, DZ-SS08/018 |
| 117 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-BT05/086 |
| 126 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 1 | 0 | D-LBT01/073 |
| 153 | missing |  | effect dispatcher case 0x1402f60dc: status 73 PutSoulEvenUnitRetreatRorG (action -> status | 1 | 1 | 0 | D-LBT01/118 |
| 161 | missing |  | effect dispatcher case 0x1402f60dc: status 81 ChangePersonaRideDrawCard (action -> status  | 1 | 1 | 0 | D-PR/352 |
| 162 | missing |  | effect dispatcher case 0x1402f60dc: status 82 ChangePersonaRidePower (action -> status tab | 1 | 1 | 0 | D-PR/352 |
| 245 | missing |  | effect dispatcher case 0x1402f60dc: status 123 NotActivatePersonaRideOtherCardAbility (act | 1 | 1 | 0 | D-SS07/008 |
| 293 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-SS09/007 |
| 309 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | DZ-BT02/077 |
| 52 | inferred | cannot attack (Lord) | effect dispatcher case 0x1402f60dc: status 24 CannotAttack (action -> status table 0x14080 | 248 | 0 | 5 | BT09/002, BT09/003, BT09/004 +245 |
| 137 | inferred | top of deck into damage | effect dispatcher 0x1402f5140 case 0x1402f56bd: builds FightActPutDamageZone | 66 | 0 | 1 | BT07/048, BT07/055, BT07/068 +63 |
| 247 | inferred | unlock | effect dispatcher 0x1402f5140 case 0x1402f5e73: builds FightActUnlock | 18 | 0 | 0 | BT14/003, BT14/S03, D-SS04/017 +15 |
| 354 | missing |  | effect dispatcher case 0x1402f6049: status 196 InterceptNotActivateAutoAbility (action ->  | 18 | 0 | 0 | DZ-BT04/020, DZ-BT04/023, DZ-BT04/028 +15 |
| 169 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f58be: builds FightActScout | 14 | 0 | 0 | D-BT06/081, D-BT06/087, D-BT09/027 +11 |
| 222 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5cc5: builds FightActPutGauge | 13 | 0 | 0 | D-BT09/013, D-BT09/FFR13, D-PR/1225 +4 |
| 223 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5cd9: builds FightActPutGauge | 13 | 0 | 0 | D-BT09/013, D-BT09/FFR13, D-PR/1225 +4 |
| 138 | inferred | exchange the positions of two rear-guards | effect dispatcher case 0x1402f56eb | 9 | 0 | 0 | BT13/039, BT16/142, D-BT06/009 +6 |
| 288 | inferred | CONT: power per same-clan card in soul | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 1 | BT03/002, BT03/S01, BT07/005 +6 |
| 389 | missing |  | effect dispatcher case 0x1402f60dc: status 215 CannotCallNotThisCardAbility (action -> sta | 9 | 0 | 0 | DZ-BT06/044, DZ-BT06/FR49, DZ-BT06/SR43 +6 |
| 454 | missing |  |  | 9 | 0 | 0 | DZ-BT10/023, DZ-BT10/038, DZ-BT10/FR09 +6 |
| 212 | missing |  | effect dispatcher case 0x1402f60dc: status 106 CanPlayFromSoul (action -> status table 0x1 | 8 | 0 | 0 | D-BT08/041, D-BT08/FR14, D-PR/1120 +5 |
| 334 | inferred | CONT: power per your open RC | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 8 | 0 | 0 | BT14/008, BT14/S08, DZ-BT05/065 +5 |
| 123 | missing |  | effect dispatcher case 0x1402f60dc: status 9 PlayOrder (action -> status table 0x140802920 | 7 | 0 | 0 | D-LBT01/006, D-LBT01/060, D-LBT01/SP06 +4 |
| 254 | missing |  | effect dispatcher case 0x1402f60dc: status 128 AllBattleVCAndSelectRCUnit (action -> statu | 7 | 0 | 0 | D-BT11/002, D-BT11/FFR02, D-BT11/SEC01 +4 |
| 257 | inferred | power per matching card in your bind zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7 | 0 | 1 | BT12/004, BT12/S04, D-BT12/061 +4 |
| 279 | missing |  | effect dispatcher case 0x1402f60dc: status 148 CannotPlayOrderOtherTrickAndTreatOrRegalisP | 7 | 0 | 0 | D-LBT04/005, D-LBT04/FFR05, D-LBT04/LSR03 +4 |
| 282 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7 | 0 | 0 | D-LBT04/009, D-LBT04/FFR09, D-LBT04/LSR05 +4 |
| 283 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7 | 0 | 0 | D-LBT04/010, D-LBT04/FFR10, DZ-LBT01/027 +4 |
| 36 | missing |  | effect dispatcher case 0x1402f60dc: status 20 AllBattleVerticalUnit (action -> status tabl | 6 | 0 | 0 | D-BT01/082, D-BT02/004, D-BT02/SP04 +3 |
| 67 | missing |  | effect dispatcher case 0x1402f60dc: status 36 CanAttackOpponentBackCircle (action -> statu | 6 | 0 | 0 | D-BT02/067, D-BT03/085, DZ-BT09/EX12 +3 |
| 95 | missing |  | effect dispatcher case 0x1402f60dc: status 53 ActivateTrigger (action -> status table 0x14 | 6 | 0 | 0 | D-BT03/005, D-BT03/SP05, D-BT12/008 +3 |
| 185 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5b05: builds FightActDeclaration | 6 | 0 | 0 | D-LBT03/006, D-LBT03/090, D-LBT03/FFR06 +3 |
| 235 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5d01: builds FightActDeclaration | 6 | 0 | 0 | D-BT10/010, D-BT10/087, D-BT10/FFR10 +3 |
| 317 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | DZ-BT03/017, DZ-BT03/038, DZ-BT03/FFR17 +3 |
| 394 | missing |  | effect dispatcher case 0x1402f60dc: status 66 CannotPlayBlitz (action -> status table 0x14 | 6 | 0 | 0 | D-BT09/080, DZ-BT06/011, DZ-BT06/FFR08 +3 |
| 73 | inferred | your opponent cannot call to GC from hand this battle | effect dispatcher case 0x1402f60dc: status 41 CannotCallGuardian (action -> status table 0 | 5 | 0 | 0 | BT08/067, BT11/007, BT11/S07 +2 |
| 224 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +2 |
| 226 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5ced: builds FightActAbilityOverTrigger, FightAc | 5 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +2 |
| 250 | missing |  | effect dispatcher case 0x1402f60dc: status 126 CannotTriggerPowerSelfBindZoneEitherSameTri | 5 | 0 | 0 | D-BT12/004, D-BT12/005, D-BT12/FFR04 +2 |
| 252 | missing |  | effect dispatcher case 0x1402f60dc: status 127 SelfVanguardAbilityCostPutSoulNum (action - | 5 | 0 | 0 | D-BT12/023, D-BT12/FR11, DZ-BT11/025 +2 |
| 277 | missing |  | effect dispatcher case 0x1402f6049: status 146 CannotNormalCallNotExistsDragontreeMarkersR | 5 | 0 | 0 | D-BT13/057, D-BT13/065, D-BT13/073 +2 |
| 324 | missing |  | effect dispatcher case 0x1402f60dc: status 176 CannotMoveGuardianCircleFromRearguardCircle | 5 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT04/069 +2 |
| 379 | missing |  | effect dispatcher case 0x1402f60dc: status 208 Hollow (action -> status table 0x140802920) | 5 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +2 |
| 148 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f583e: deck-return builder 0x1402ffb40 (not top,  | 4 | 0 | 0 | D-LBT01/036, D-LBT01/090, D-LBT01/SP31 +1 |
| 150 | missing |  | effect dispatcher case 0x1402f60dc: status 71 NotGotAttackedRearguard (action -> status ta | 4 | 0 | 0 | D-BT06/034, D-BT06/FR30, D-LBT01/041 +1 |
| 198 | missing |  | effect dispatcher case 0x1402f60dc: status 100 CannotGetContAbility (action -> status tabl | 4 | 0 | 0 | D-BT07/002, D-BT07/FFR02, DZ-BT03/067 +1 |
| 239 | missing |  | effect dispatcher case 0x1402f60dc: status 122 OriginStartupAbilityCostReducedByCB (action | 4 | 0 | 0 | D-BT10/060, D-LBT04/066, DZ-BT08/059 +1 |
| 281 | inferred | CONT: no grade 0 to GC during this unit's battle | effect dispatcher case 0x1402f60dc: status 150 CannotNormalCallGuardianGradeEqual (action  | 4 | 0 | 0 | BT02/017, EB05/006, EB09/001 +1 |
| 316 | missing |  | effect dispatcher case 0x1402f60dc: status 173 CannotPlayOrderNotCodexOrder (action -> sta | 4 | 0 | 0 | DZ-BT03/016, DZ-BT03/FFR16, DZ-BT03/SECV02 +1 |
| 328 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | DZ-LBT01/002, DZ-LBT01/FFR02, DZ-LBT01/MSP01 +1 |
| 329 | missing |  | effect dispatcher case 0x1402f60dc: status 179 HaveCannonballAbilityCostReducedBySB (actio | 4 | 0 | 0 | DZ-LBT01/004, DZ-LBT01/FFR04, DZ-LBT01/LSR03 +1 |
| 336 | missing |  | effect dispatcher case 0x1402f60dc: status 183 NotAttackDiscardFromHand (action -> status  | 4 | 0 | 0 | DZ-LBT01/001, DZ-LBT01/FFR01, DZ-LBT01/LSR01 +1 |
| 407 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | DZ-BT07/019, DZ-BT07/FFR19, DZ-BT07/SEC06 +1 |
| 414 | missing |  | effect dispatcher case 0x1402f60dc: status 231 RevolFormG3RidedUnitPutSoulInsteadBind (act | 4 | 0 | 0 | DZ-BT08/010, DZ-BT08/FFR10, DZ-BT08/SEC04 +1 |
| 430 | missing |  |  | 4 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +1 |
| 458 | missing |  |  | 4 | 0 | 0 | DZ-BT10/016, DZ-BT10/FFR16, DZ-BT10/SEC06 +1 |
| 490 | missing |  |  | 4 | 0 | 0 | DZ-BT11/007, DZ-BT11/FFR07, DZ-BT11/SEC04 +1 |
| 570 | missing |  |  | 4 | 0 | 0 | DZ-LBT02/006, DZ-LBT02/FFR06, DZ-LBT02/LSR05 +1 |
| 98 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT04/094, D-LBT04/046, D-LBT04/FR29 |
| 112 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT04/060, D-PR/505, DZ-SS01/FFR09 |
| 171 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 3 | 0 | 0 | D-BT06/004, D-BT06/074, D-BT06/FFR04 |
| 189 | missing |  | effect dispatcher case 0x1402f6049: status 92 CannotNormalCallFromHand (action -> status t | 3 | 0 | 0 | D-BT07/026, D-BT07/FR23, DZ-BT11/094 |
| 211 | missing |  | effect dispatcher case 0x1402f60dc: status 105 SelfVanguardAbilityCostRetreatNum (action - | 3 | 0 | 0 | D-PR/1453, D-PR/1454, D-PR/406 |
| 228 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT09/T01, DZ-BT10/T01, DZ-SS08/T01 |
| 238 | missing |  | effect dispatcher case 0x1402f60dc: status 121 Alchemagic (action -> status table 0x140802 | 3 | 0 | 0 | D-BT10/013, D-BT10/FFR13, D-BT10/SEC04 |
| 285 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f60f7: builds FightActAppendAdditional | 3 | 0 | 0 | D-BT13/008, D-BT13/FFR08, D-BT13/SEC02 |
| 306 | missing |  | effect dispatcher case 0x1402f60dc: status 165 SelfMagazineSelectFromDeckThisCard (action  | 3 | 0 | 0 | DZ-BT02/018, DZ-BT02/FFR18, DZ-BT02/SR38 |
| 307 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT02/023, DZ-BT02/FR09, DZ-BT02/SR11 |
| 314 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f6080: builds FightActPutGauge | 3 | 0 | 0 | DZ-BT03/078, DZ-BT03/FR38, DZ-BT12/086 |
| 320 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT03/038, DZ-BT03/FR39, DZ-BT03/SR37 |
| 330 | missing |  | effect dispatcher case 0x1402f60dc: status 180 AttackFromCenterBackCircle (action -> statu | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 338 | missing |  | effect dispatcher case 0x1402f60dc: status 185 RetreatFromGuardianCircleBind (action -> st | 3 | 0 | 0 | DZ-SS01/021, DZ-SS01/023, DZ-SS01/025 |
| 341 | missing |  | effect dispatcher case 0x1402f60dc: status 187 EnableGBreak (action -> status table 0x1408 | 3 | 0 | 0 | D-PR/1075, D-PR/1076, D-PR/676 |
| 352 | missing |  | effect dispatcher case 0x1402f60dc: status 195 OriginOperateAbilityCostReducedByCB (action | 3 | 0 | 0 | DZ-BT04/009, DZ-BT04/FFR09, DZ-BT04/SR17 |
| 355 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT04/031, DZ-BT04/FR25, DZ-BT04/SR25 |
| 356 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT04/027, DZ-BT04/FR17, DZ-BT04/SR18 |
| 375 | missing |  | effect dispatcher case 0x1402f60dc: status 206 OriginAutoAbilityCostCB (action -> status t | 3 | 0 | 0 | DZ-BT05/007, DZ-BT05/FFR07, DZ-BT05/SR15 |
| 386 | missing |  | effect dispatcher case 0x1402f60dc: status 212 CannotActivateStartupAbilitySpecifyCard (ac | 3 | 0 | 0 | DZ-BT08/FR03, DZ-BT08/SR06, DZ-DD2/005 |
| 387 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/FFR02, DZ-BT08/SR02, DZ-DD2/004 |
| 388 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f611e: builds FightActAppendAdditional | 3 | 0 | 1 | BT08/100, BT09/097, BT09/100 |
| 390 | missing |  | effect dispatcher case 0x1402f60dc: status 216 TreatTokenUnit (action -> status table 0x14 | 3 | 0 | 0 | DZ-BT06/044, DZ-BT06/FR49, DZ-BT06/SR43 |
| 393 | missing |  | effect dispatcher case 0x1402f60dc: status 219 CannotMoveOtherAreaOpponentCardAbility (act | 3 | 0 | 0 | DZ-BT06/026, DZ-BT06/FR11, DZ-BT06/SR14 |
| 410 | missing |  | effect dispatcher case 0x1402f6049: status 229 NotAffectedOpponentCard (action -> status t | 3 | 0 | 0 | D-PR/1225, D-PR/1226, DZ-SS08/T01 |
| 412 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/027, DZ-BT08/FR17, DZ-BT08/SR18 |
| 415 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/017, DZ-BT08/FFR17, DZ-BT08/SR37 |
| 450 | missing |  |  | 3 | 0 | 0 | DZ-BT10/028, DZ-BT10/FR18, DZ-BT10/SR19 |
| 560 | missing |  |  | 3 | 0 | 0 | DZ-LBT02/033, DZ-LBT02/FR12, DZ-LBT02/SR30 |
| 0 | missing |  |  | 2 | 0 | 0 | DZ-BT12/061, DZ-BT12/FR41 |
| 51 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT02/053, PR/0092 |
| 76 | missing |  | effect dispatcher case 0x1402f60dc: status 43 CannotHitGradeLE (action -> status table 0x1 | 2 | 0 | 0 | D-BT02/017, D-BT02/SP17 |
| 78 | missing |  | effect dispatcher case 0x1402f60dc: status 45 CannotCallNotCenterBack (action -> status ta | 2 | 0 | 0 | D-BT04/SP49, D-SS01/048 |
| 87 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT03/001, D-BT03/SP01 |
| 101 | missing |  | effect dispatcher case 0x1402f60dc: status 54 CannotGCallAttackedBattleSelectListSameGrade | 2 | 0 | 0 | D-BT03/024, D-BT03/SP24 |
| 106 | missing |  | effect dispatcher case 0x1402f60dc: status 56 ChangeRDCostThisUnitPutSoul (action -> statu | 2 | 0 | 0 | D-BT03/013, D-BT03/SP13 |
| 120 | missing |  | effect dispatcher case 0x1402f60dc: status 60 CostNumPutDropFromOrderZone (action -> statu | 2 | 0 | 0 | D-BT04/048, D-BT04/SP43 |
| 121 | missing |  | effect dispatcher case 0x1402f60dc: status 61 CanAtkSameVerticalOpponentBC (action -> stat | 2 | 0 | 0 | BT01/023, D-BT04/065 |
| 122 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | D-LBT01/039, D-LBT01/SP28 |
| 124 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-LBT01/014, D-LBT01/SP14 |
| 133 | missing |  | effect dispatcher case 0x1402f60dc: status 63 CannotRideAbility (action -> status table 0x | 2 | 0 | 0 | D-SS02/002, D-SS02/SP02 |
| 151 | missing |  | effect dispatcher case 0x1402f60dc: status 72 AllBattleSelectCircleUnit (action -> status  | 2 | 0 | 0 | D-LBT01/021, D-LBT01/SP21 |
| 159 | missing |  | effect dispatcher case 0x1402f60dc: status 79 CannotAttacked (action -> status table 0x140 | 2 | 0 | 0 | D-LBT02/051, DZ-BT12/097 |
| 163 | missing |  | effect dispatcher case 0x1402f60dc: status 83 SelfVanguardCostDiscardNum (action -> status | 2 | 0 | 0 | D-PR/245, D-SS11/FFR04 |
| 172 | missing |  | effect dispatcher case 0x1402f60dc: status 85 SCNumSelfCardAbility (action -> status table | 2 | 0 | 0 | D-BT06/006, D-BT06/FFR06 |
| 173 | missing |  | effect dispatcher case 0x1402f60dc: status 86 CannotCallPrisonAbility (action -> status ta | 2 | 0 | 0 | D-BT06/045, D-BT06/FR19 |
| 177 | missing |  | effect dispatcher case 0x1402f60dc: status 87 ChangeCannonballAbility (action -> status ta | 2 | 0 | 0 | D-LBT03/050, D-LBT03/FR37 |
| 184 | missing |  | effect dispatcher case 0x1402f60dc: status 91 OriginStartupAbilityCostCB (action -> status | 2 | 0 | 0 | D-LBT03/022, D-LBT03/FR20 |
| 194 | missing |  | effect dispatcher case 0x1402f60dc: status 96 HitNotOpponentGuardianTotalGradeGE (action - | 2 | 0 | 0 | D-BT07/010, D-BT07/FFR10 |
| 196 | missing |  | effect dispatcher case 0x1402f60dc: status 98 CannotEquipmentVanguard (action -> status ta | 2 | 0 | 0 | D-BT07/018, D-BT07/FR03 |
| 214 | missing |  | effect dispatcher case 0x1402f60dc: status 107 CannotCallFromDrop (action -> status table  | 2 | 0 | 0 | D-PR/504, DZ-SS01/FFR12 |
| 216 | missing |  | effect dispatcher case 0x1402f60dc: status 109 GetNameStealthBindZoneGF (action -> status  | 2 | 0 | 0 | D-PR/389, D-SS11/FFR01 |
| 219 | missing |  | effect dispatcher case 0x1402f60dc: status 112 NotPayRDCostG3 (action -> status table 0x14 | 2 | 0 | 0 | D-BT09/092, D-LBT04/067 |
| 227 | missing |  | effect dispatcher case 0x1402f60dc: status 113 CallPlantThisUnitPutPlantGauge (action -> s | 2 | 0 | 0 | D-BT09/T01, DZ-BT10/T01 |
| 229 | missing |  | effect dispatcher case 0x1402f60dc: status 114 CostRetreatDiscardPlantGauge (action -> sta | 2 | 0 | 0 | D-BT09/T01, DZ-BT10/T01 |
| 249 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-SS04/018, DZ-BT06/FFR18 |
| 251 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT12/021, D-BT12/FR09 |
| 255 | missing |  | effect dispatcher case 0x1402f60dc: status 129 OpponentRThisUnitAttackHitBindNotRetreat (a | 2 | 0 | 0 | D-BT11/038, D-BT11/FR07 |
| 256 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT12/041, D-BT12/FR12 |
| 262 | missing |  | effect dispatcher case 0x1402f60dc: status 133 TreatGrade (action -> status table 0x140802 | 2 | 0 | 0 | D-BT12/001, D-BT12/FFR01 |
| 265 | missing |  | effect dispatcher case 0x1402f60dc: status 134 HitNotOpponentGuardianTotalShieldGE (action | 2 | 0 | 0 | D-BT11/044, D-BT11/FR21 |
| 266 | missing |  | effect dispatcher case 0x1402f60dc: status 135 SelfBaromagnesOpponentPutDeckBottomNotPutSo | 2 | 0 | 0 | D-BT12/022, D-BT12/FR10 |
| 269 | inferred | CONT: power per same-clan rear-guard | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 3 | BT01/001, BT01/S01 |
| 273 | missing |  | effect dispatcher case 0x1402f60dc: status 144 CannotPutSoulSelfVanguardAbility (action -> | 2 | 0 | 0 | D-BT13/021, D-BT13/FR09 |
| 276 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 2 | 0 | 0 | D-BT13/041, D-BT13/FR13 |
| 278 | missing |  | effect dispatcher case 0x1402f60dc: status 147 SelfCardAbilityDiscardOrderCardFromHandOrde | 2 | 0 | 0 | D-BT13/035, D-BT13/FR35 |
| 284 | missing |  | effect dispatcher case 0x1402f60dc: status 152 OriginStartupAbilitySelectDropCardNum (acti | 2 | 0 | 0 | D-LBT04/023, D-LBT04/FR06 |
| 322 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f51e5: builds FightActDraw | 2 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18 |
| 323 | missing |  | effect dispatcher case 0x1402f60dc: status 175 CannotGetAutoAbility (action -> status tabl | 2 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18 |
| 331 | missing |  | effect dispatcher case 0x1402f60dc: status 170 CannotPlaySentinel (action -> status table  | 2 | 0 | 0 | DZ-LBT01/050, DZ-LBT01/FR28 |
| 332 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-LBT01/060, DZ-LBT01/FR38 |
| 335 | missing |  | effect dispatcher case 0x1402f60dc: status 182 ThisUnitDriveCheckCardPutDeckBottom (action | 2 | 0 | 0 | D-SS11/030, D-SS11/FFR10 |
| 339 | missing |  | effect dispatcher case 0x1402f60dc: status 186 CannotPlayOrderNotSpecifyCard (action -> st | 2 | 0 | 0 | D-PR/659, DZ-SS11/FFR18 |
| 345 | missing |  | effect dispatcher case 0x1402f60dc: status 191 SelfUnitCardSelectFromDeckThisCard (action  | 2 | 0 | 0 | D-PR/531, DZ-SS11/FFR15 |
| 346 | missing |  | effect dispatcher case 0x1402f60dc: status 192 DeckFromRCPutDropInsteadAppendHand (action  | 2 | 0 | 0 | D-PR/531, DZ-SS11/FFR15 |
| 351 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT04/069, DZ-BT04/073 |
| 357 | missing |  | effect dispatcher case 0x1402f60dc: status 197 RetreatFromGuardianCircleBindFaceDown (acti | 2 | 0 | 0 | DZ-BT04/048, DZ-BT04/FR14 |
| 358 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT04/062, DZ-BT04/FR40 |
| 361 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | BT06/004, BT06/S04 |
| 364 | missing |  | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 2 | 0 | 0 | BT06/018, BT06/S12 |
| 374 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT05/065, DZ-BT05/FR46 |
| 381 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | BT08/016, BT08/S11 |
| 402 | missing |  | effect dispatcher case 0x1402f60dc: status 226 NextPlayOrderDecreaseCB (action -> status t | 2 | 0 | 0 | DZ-BT07/078, DZ-BT07/FR22 |
| 404 | missing |  | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 405 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 417 | missing |  | effect dispatcher case 0x1402f60dc: status 233 CanPlayOrderNotPayCost (action -> status ta | 2 | 0 | 0 | DZ-BT12/019, DZ-SS10/019 |
| 422 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-SS11/008, DZ-SS11/FFR02 |
| 444 | missing |  |  | 2 | 0 | 0 | D-IB01/T01 |
| 492 | missing |  |  | 2 | 0 | 0 | DZ-BT11/EX02, DZ-BT11/EXS02 |
| 500 | missing |  |  | 2 | 0 | 0 | DZ-BT11/EX01, DZ-BT11/EXS01 |
| 503 | missing |  |  | 2 | 0 | 0 | DZ-BT11/EX03, DZ-BT11/EXS03 |
| 511 | missing |  |  | 2 | 0 | 0 | DZ-BT09/EX25, DZ-BT09/EXS06 |
| 561 | missing |  |  | 2 | 0 | 0 | DZ-LBT02/062, DZ-LBT02/FR40 |
| 42 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f559b: builds FightActReturnDeck | 1 | 0 | 0 | D-BT03/100 |
| 44 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT01/095 |
| 48 | missing |  | effect dispatcher case 0x1402f60dc: status 23 AlchemagicSameName (action -> status table 0 | 1 | 0 | 0 | D-BT02/109 |
| 59 | missing |  | effect dispatcher case 0x1402f60dc: status 29 CannotRideFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 60 | missing |  | effect dispatcher case 0x1402f60dc: status 30 CannotCallFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 61 | missing |  | effect dispatcher case 0x1402f60dc: status 31 CannotMoveFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 64 | missing |  | effect dispatcher case 0x1402f60dc: status 34 DriveCheckTriggerPower (action -> status tab | 1 | 0 | 0 | D-BT02/103 |
| 68 | missing |  | effect dispatcher case 0x1402f60dc: status 37 SelfCardCostRetreatNum (action -> status tab | 1 | 0 | 0 | D-BT02/047 |
| 85 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 1 | 0 | 0 | D-BT03/089 |
| 89 | missing |  | effect dispatcher case 0x1402f60dc: status 48 CannotAttackFromFront (action -> status tabl | 1 | 0 | 0 | D-BT03/112 |
| 90 | missing |  | effect dispatcher case 0x1402f60dc: status 49 LostIntercept (action -> status table 0x1408 | 1 | 0 | 0 | D-BT03/074 |
| 91 | missing |  | effect dispatcher case 0x1402f60dc: status 50 LostBoost (action -> status table 0x14080292 | 1 | 0 | 0 | D-BT03/074 |
| 97 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 1 | 0 | 0 | D-BT04/089 |
| 100 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f565b: builds FightActAbilityPlayOrder | 1 | 0 | 0 | D-BT03/108 |
| 119 | missing |  | effect dispatcher case 0x1402f6049: status 59 CannotNormalCall (action -> status table 0x1 | 1 | 0 | 0 | D-BT04/092 |
| 170 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT06/070 |
| 181 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT03/057 |
| 183 | missing |  | effect dispatcher case 0x1402f60dc: status 90 RDCostGrade3LuticiaSBLuticia (action -> stat | 1 | 0 | 0 | D-LBT03/068 |
| 186 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT07/076 |
| 205 | missing |  | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS03/T03 |
| 217 | missing |  | effect dispatcher case 0x1402f60dc: status 110 TreatNormalUnitSelfTriggerUnitInRearguardOr | 1 | 0 | 0 | D-PR/394 |
| 220 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT09/097 |
| 230 | missing |  | effect dispatcher case 0x1402f60dc: status 115 PutDeckOrBindOA_TrinkstarAH_OtherPD (action | 1 | 0 | 0 | D-PR/506 |
| 241 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5ea8: builds FightActPutLock | 1 | 0 | 0 | D-SS04/006 |
| 248 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5e87: builds FightActPutOrderZone | 1 | 0 | 0 | D-PR/553 |
| 259 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT12/091 |
| 261 | missing |  | effect dispatcher case 0x1402f60dc: status 132 SelfCardAbilityCostRevealG3FromSelfHandGrad | 1 | 0 | 0 | D-BT12/085 |
| 272 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5f0d: builds FightActPutRideDeck | 1 | 0 | 0 | D-BT13/T01 |
| 286 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5f21: 0x1403001a0 for the opponent (sub_140126e6 | 1 | 0 | 1 | BT03/001 |
| 294 | missing |  | effect dispatcher case 0x1402f60dc: status 159 PlayBlitzOrderNum (action -> status table 0 | 1 | 0 | 0 | DZ-BT01/131 |
| 295 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS09/010 |
| 299 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f606c: builds FightActCallGuardian | 1 | 0 | 0 | EB01/025 |
| 301 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT01/107 |
| 302 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | EB01/005 |
| 326 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT03/094 |
| 333 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-LBT01/080 |
| 340 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/664 |
| 342 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/797 |
| 365 | missing |  | effect dispatcher case 0x1402f60dc: status 201 CanHaveRegressGauge (action -> status table | 1 | 0 | 0 | DZ-BT05/T02 |
| 368 | missing |  | effect dispatcher case 0x1402f6049: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT07/108 |
| 373 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT05/069 |
| 377 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT05/085 |
| 383 | missing |  | effect dispatcher case 0x1402f60dc: status 210 NoDamage (action -> status table 0x14080292 | 1 | 0 | 0 | BT08/067 |
| 384 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | BT09/015 |
| 385 | missing |  | effect dispatcher case 0x1402f60dc: status 211 AllBattle (action -> status table 0x1408029 | 1 | 0 | 0 | PR/0092 |
| 392 | missing |  | effect dispatcher case 0x1402f6049: status 218 CannotNormalCallNotExistsTokenUnitRC (actio | 1 | 0 | 0 | DZ-BT06/099 |
| 395 | missing |  | effect dispatcher case 0x1402f60dc: status 221 CanPlayBlitzOrderUpToTimes (action -> statu | 1 | 0 | 0 | DZ-BT07/T04 |
| 396 | missing |  | effect dispatcher case 0x1402f60dc: status 222 RDCostPayCannotDisCardThisCard (action -> s | 1 | 0 | 0 | DZ-BT07/T04 |
| 397 | missing |  | effect dispatcher case 0x1402f60dc: status 223 SelfAbilitySelectCardInHandCannotSelectAndD | 1 | 0 | 0 | DZ-BT07/T04 |
| 403 | missing |  | effect dispatcher case 0x1402f6049: status 227 SelfVRidedThisTurnSelfVAppendTriggerAndStra | 1 | 0 | 0 | DZ-BT07/123 |
| 406 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT07/108 |
| 408 | missing |  | effect dispatcher case 0x1402f60dc: status 228 EndPlayBind (action -> status table 0x14080 | 1 | 0 | 0 | D-PR/1120 |
| 416 | missing |  | effect dispatcher case 0x1402f60dc: status 232 CanPlayIgnoreGrade (action -> status table  | 1 | 0 | 0 | DZ-SS09/019 |
| 420 | missing |  | effect dispatcher case 0x1402f60dc: status 234 LostAllAbility (action -> status table 0x14 | 1 | 0 | 0 | DZ-SS11/001 |
| 421 | missing |  | effect dispatcher case 0x1402f60dc: status 235 CannotGetAbility (action -> status table 0x | 1 | 0 | 0 | DZ-SS11/001 |
| 443 | missing |  |  | 1 | 0 | 0 | D-IB01/004 |
| 491 | missing |  |  | 1 | 0 | 0 | DZ-BT11/EX35 |
| 501 | missing |  |  | 1 | 0 | 0 | DZ-BT09/EX33 |
| 1 | mirrored | power | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5235 | 113 | 23 | BT01/004, BT01/005, BT01/008 +4670 |
| 5 | mirrored | draw | effect dispatcher 0x1402f5140 case 0x1402f51e5: builds FightActDraw | 1542 | 113 | 9 | BT01/017, BT01/025, BT01/043 +1520 |
| 2 | mirrored | shield | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 773 | 110 | 1 | BT02/041, BT02/049, BT02/056 +767 |
| 4 | mirrored | call to RC | effect dispatcher 0x1402f5140 case 0x1402f51b7: builds FightActCall | 1817 | 105 | 21 | BT01/001, BT01/003, BT01/016 +1749 |
| 13 | mirrored | cannot be hit until end of battle | effect dispatcher case 0x1402f60dc: status 7 CannotHit (action -> status table 0x140802920 | 157 | 104 | 23 | BT01/011, BT01/015, BT01/019 +154 |
| 27 | mirrored | discard | effect dispatcher 0x1402f5140 case 0x1402f54af: builds FightActDiscard | 363 | 100 | 1 | BT01/035, BT01/069, BT01/070 +360 |
| 12 | mirrored | shuffle | effect dispatcher 0x1402f5140 case 0x1402f52af: builds FightActShuffle | 1556 | 75 | 21 | BT01/001, BT01/003, BT01/010 +1508 |
| 17 | mirrored | {STAND} | effect dispatcher 0x1402f5140 case 0x1402f5413: builds FightActStand | 635 | 67 | 4 | BT01/004, BT01/008, BT01/028 +608 |
| 9 | mirrored | look at the top N | effect dispatcher 0x1402f5140 case 0x1402f5256: builds FightActLook | 1024 | 66 | 5 | BT01/007, BT01/S06, BT02/021 +1013 |
| 3 | mirrored | critical | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 382 | 66 | 6 | BT01/005, BT01/010, BT01/S08 +375 |
| 10 | mirrored | put into hand | effect dispatcher 0x1402f5140 case 0x1402f5281: builds FightActAppendHand | 614 | 62 | 0 | BT05/019, BT06/002, BT06/011 +611 |
| 22 | mirrored | put into soul | effect dispatcher 0x1402f5140 case 0x1402f543b: builds FightActPutSoul | 690 | 58 | 2 | BT01/073, BT01/076, BT02/078 +658 |
| 6 | mirrored | FightActCounterCharge: the targets (chosen face-down damage cards) turn face up | effect dispatcher 0x1402f5140 case 0x1402f5208: builds FightActCounterCharge | 278 | 57 | 0 | D-BT01/018, D-BT01/020, D-BT01/048 +275 |
| 11 | mirrored | reveal and put into hand | effect dispatcher 0x1402f5140 case 0x1402f5298: builds FightActAppendHand | 697 | 51 | 14 | BT01/010, BT01/016, BT01/034 +683 |
| 7 | mirrored | Soul Charge | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 494 | 50 | 9 | BT01/009, BT01/013, BT01/028 +482 |
| 18 | mirrored | give a CONT (hidden row) | effect dispatcher case 0x1402f60dc: status 11 AppendContAbility (action -> status table 0x | 277 | 49 | 1 | BT06/006, BT06/015, BT06/S06 +265 |
| 15 | mirrored | retire | effect dispatcher 0x1402f5140 case 0x1402f53ff: builds FightActRetreat | 635 | 48 | 14 | BT01/002, BT01/009, BT01/013 +604 |
| 41 | mirrored | bottom of deck | effect dispatcher 0x1402f5140 case 0x1402f5570: builds FightActReturnDeck | 428 | 35 | 3 | BT01/007, BT01/S06, BT03/007 +415 |
| 8 | mirrored | reveal | effect dispatcher 0x1402f5140 case 0x1402f5242: builds FightActReveal | 358 | 34 | 4 | BT02/027, BT02/042, BT02/069 +354 |
| 25 | mirrored | delayed: end of that battle | effect dispatcher case 0x1402f60dc: status 15 AppendThatBattleEndAutoAbility (action -> st | 238 | 24 | 1 | BT01/020, BT01/074, BT08/007 +235 |
| 88 | mirrored | give an AUTO/ACT (hidden row) | effect dispatcher case 0x1402f60dc: status 47 AppendAutoAbility (action -> status table 0x | 447 | 23 | 2 | BT01/004, BT01/S04, BT04/006 +435 |
| 19 | mirrored | status 13 GetBoost: the targets get Boost (CONT or until the duration ends) | effect dispatcher case 0x1402f60dc: status 13 GetBoost (action -> status table 0x140802920 | 244 | 23 | 0 | BT12/003, BT12/007, BT12/008 +239 |
| 65 | mirrored | delayed: end of that turn | effect dispatcher case 0x1402f60dc: status 35 AppendThatTurnEndAutoAbility (action -> stat | 293 | 20 | 7 | BT01/027, BT01/032, BT01/S11 +286 |
| 28 | mirrored | return to hand | effect dispatcher 0x1402f5140 case 0x1402f54c3: builds FightActReturnHand | 254 | 14 | 3 | BT02/020, BT02/034, BT02/035 +242 |
| 39 | mirrored | top of deck | effect dispatcher 0x1402f5140 case 0x1402f54eb: builds FightActReturnDeck | 149 | 13 | 1 | BT01/007, BT01/S06, BT03/013 +141 |
| 132 | mirrored | ride (stand) | effect dispatcher 0x1402f5140 case 0x1402f5f2c: builds FightActRide | 145 | 13 | 5 | BT01/012, BT01/014, BT01/037 +139 |
| 37 | mirrored | status 1 Power: multiplied by `amount` (double) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 12 | 0 | D-BT01/019, D-BT01/SP19 |
| 38 | mirrored | status 2 Critical: multiplied by `amount` (double) | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 2 | 12 | 0 | D-BT01/019, D-BT01/SP19 |
| 70 | mirrored | status 38 GetIntercept: the targets get Intercept | effect dispatcher case 0x1402f60dc: status 38 GetIntercept (action -> status table 0x14080 | 103 | 11 | 0 | BT12/003, BT12/007, BT12/008 +100 |
| 46 | mirrored | player status 22 GuardianCallLowerLimit: calls from hand to GC only N or more at the same time | effect dispatcher case 0x1402f60dc: status 22 GuardianCallLowerLimit (action -> status tab | 66 | 11 | 0 | D-BT01/074, D-BT02/051, D-BT02/072 +63 |
| 84 | mirrored | FightActPutOrderZone: the targets into your order zone (events 13/20/151/380/163/170/275/143/262/461) | effect dispatcher 0x1402f5140 case 0x1402f5626: builds FightActPutOrderZone | 120 | 10 | 0 | D-BT03/005, D-BT03/083, D-BT03/090 +115 |
| 49 | mirrored | bind the top N of the deck | effect dispatcher 0x1402f5140 case 0x1402f55c6: builds FightActBind | 153 | 9 | 1 | BT08/008, BT08/S08, BT12/029 +150 |
| 74 | mirrored | player status CannotCallGuardianGradeGE: no guardians of grade >= amount from hand | effect dispatcher case 0x1402f60dc: status 42 CannotCallGuardianGradeGE (action -> status  | 12 | 9 | 0 | BT09/002, BT09/S02, BT16/003 +9 |
| 167 | mirrored | ride as rest | effect dispatcher 0x1402f5140 case 0x1402f58a7: builds FightActRide | 60 | 8 | 0 | BT13/029, D-BT06/011, D-BT06/FFR11 +57 |
| 289 | mirrored | Energy Charge | effect dispatcher 0x1402f5140 case 0x1402f5ebc: builds FightActEnergyCharge | 106 | 7 | 0 | D-PR/1000, D-PR/1008, D-PR/1010 +103 |
| 174 | mirrored | remember the targets for a later select on zone 0x3F (engine 10.6.94: every unit an unlock noted) | effect dispatcher case 0x1402f59f3 | 101 | 7 | 1 | BT08/028, BT08/064, BT13/007 +97 |
| 99 | mirrored | status 12 Grade: this card gets grade `amount` (CONT in the zones its ability names, or until the duration) | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 39 | 6 | 0 | D-BT04/100, D-BT04/105, D-BT08/078 +36 |
| 236 | mirrored | status 119 TreatSpecifyCard: also regarded as card `amount` (names, filters 1 / 3, persona ride) | effect dispatcher case 0x1402f60dc: status 119 TreatSpecifyCard (action -> status table 0x | 80 | 5 | 0 | D-BT10/011, D-BT10/FFR11, D-BT12/010 +77 |
| 77 | mirrored | player status 44 CannotRide: you cannot ride cards passing the (replace, replace_value) pair | effect dispatcher case 0x1402f60dc: status 44 CannotRide (action -> status table 0x1408029 | 54 | 5 | 0 | D-BT04/SP49, D-BT07/026, D-BT07/FR23 +51 |
| 191 | mirrored | status CannotPlay: this card cannot be played (card rule) | effect dispatcher case 0x1402f60dc: status 93 CannotPlay (action -> status table 0x1408029 | 7 | 5 | 0 | D-BT07/042, D-BT07/FR21, DZ-BT06/020 +4 |
| 20 | mirrored | put into the drop zone | effect dispatcher 0x1402f5140 case 0x1402f5427: builds FightActRetreat, FightActPutDrop | 41 | 4 | 0 | BT02/026, BT06/071, BT11/003 +37 |
| 130 | mirrored | CONT status 62 GetFriend: the targets are "Friends" (read by condition 84) | effect dispatcher case 0x1402f60dc: status 62 GetFriend (action -> status table 0x14080292 | 32 | 4 | 0 | D-LBT02/004, D-LBT02/007, D-LBT02/016 +29 |
| 144 | mirrored | player status CannotGCallSentinel: no Sentinels to GC | effect dispatcher case 0x1402f60dc: status 67 CannotGCallSentinel (action -> status table  | 14 | 4 | 0 | D-BT11/067, D-LBT01/003, D-LBT01/LSR03 +11 |
| 156 | mirrored | player status 76 NotPayRideDeckCost: the card (filter replace / replace_value) rides from the ride deck without the discard | effect dispatcher case 0x1402f60dc: status 76 NotPayRideDeckCost (action -> status table 0 | 11 | 4 | 0 | D-BT10/062, D-LBT02/033, D-LBT02/038 +8 |
| 188 | mirrored | status 6 Drive: the drive becomes N | effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | 46 | 3 | 0 | D-BT07/017, D-BT07/027, D-BT07/FR02 +43 |
| 164 | mirrored | FightActRemoval: remove the targets from the game | effect dispatcher 0x1402f5140 case 0x1402f5878: builds FightActRemoval | 27 | 3 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +23 |
| 142 | mirrored | FightActFaceChange: the target cards turn over (face up <-> face down) | effect dispatcher 0x1402f5140 case 0x1402f5813: builds FightActFaceChange | 14 | 3 | 0 | BT09/076, BT09/078, BT09/083 +11 |
| 206 | mirrored | status StrideCostDiscardGrade: this card may be discarded as grade N for the Stride cost (stride_grade) | effect dispatcher case 0x1402f60dc: status 104 StrideCostDiscardGrade (action -> status ta | 8 | 3 | 0 | D-SS03/009, D-SS04/009, D-SS09/009 +5 |
| 92 | mirrored | status 51 PersonaRideFromHand_NR_AN: a normal ride from hand onto it by another name (replace filter) is a persona ride | effect dispatcher case 0x1402f60dc: status 51 PersonaRideFromHand_NR_AN (action -> status  | 5 | 3 | 0 | D-BT03/056, D-BT05/010, D-BT05/011 +2 |
| 131 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 3 | 0 | D-LBT02/037, D-LBT03/088 |
| 24 | mirrored | FightActImprison: the opponent's targets into your Prison (only with a Prison in your order zone; result 5) | effect dispatcher 0x1402f5140 case 0x1402f544f: builds FightActImprison | 63 | 2 | 0 | D-BT01/006, D-BT01/017, D-BT01/038 +60 |
| 93 | mirrored | status 52 DriveCheck: this rear-guard performs drive checks when it attacks | effect dispatcher case 0x1402f60dc: status 52 DriveCheck (action -> status table 0x1408029 | 48 | 2 | 0 | D-BT03/007, D-BT03/SP07, D-BT07/001 +45 |
| 118 | mirrored | status 58 CannotOpponentRetreat: cannot be retired by the opponent's card effects | effect dispatcher case 0x1402f60dc: status 58 CannotOpponentRetreat (action -> status tabl | 31 | 2 | 0 | D-BT04/087, D-PR/1073, D-PR/1074 +24 |
| 190 | mirrored | FightActOperation: operate the targets (events 182 / 183 / 312; a Product also 274 + history 21) | effect dispatcher 0x1402f5140 case 0x1402f5b20: builds FightActOperation | 31 | 2 | 0 | D-BT07/007, D-BT07/009, D-BT07/023 +24 |
| 72 | mirrored | status 40 GetTripleDrive: the unit gets "Triple Drive!!!" (base drive 3) | effect dispatcher case 0x1402f60dc: status 40 GetTripleDrive (action -> status table 0x140 | 21 | 2 | 0 | D-BT02/016, D-BT02/SP16, D-BT13/001 +18 |
| 240 | mirrored | status 1 Power: + amount2 per `amount` grades of select 0's last card (per_x case 0x1402f7a5a) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 19 | 2 | 0 | D-BT10/061, D-BT10/066, D-BT10/080 +16 |
| 165 | mirrored | FightActBoost: the target units with Boost boost the attacking unit (rested, boost events, result 0x26) | effect dispatcher 0x1402f5140 case 0x1402f588c: builds FightActBoost | 16 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +13 |
| 204 | mirrored | status Power: + amount2 per `amount` cards (you: gzone; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 12 | 2 | 0 | D-SS03/018, D-SS03/T03, D-SS04/T01 +9 |
| 94 | mirrored | {REST} | effect dispatcher 0x1402f5140 case 0x1402f5647: builds FightActRest | 11 | 2 | 0 | BT04/034, BT11/022, BT15/018 +8 |
| 233 | mirrored | player status 117 TotalCanOrderPlay: you can play up to `amount` orders this turn | effect dispatcher case 0x1402f60dc: status 117 TotalCanOrderPlay (action -> status table 0 | 11 | 2 | 0 | D-BT10/008, D-BT10/FFR08, D-LBT04/005 +8 |
| 16 | mirrored | player status 10 FinalRush: you are in Final Rush for the duration | effect dispatcher case 0x1402f60dc: status 10 FinalRush (action -> status table 0x14080292 | 10 | 2 | 0 | D-BT02/DSR01, D-BT04/004, D-BT04/SP04 +7 |
| 81 | mirrored | FightActAppendDressOwner: the targets become this unit's originalDress (event 154) | effect dispatcher 0x1402f5140 case 0x1402f560b: builds FightActAppendDressOwner | 10 | 2 | 0 | D-BT04/001, D-BT04/DSR01, D-BT04/SP01 +7 |
| 298 | mirrored | status CannotRetreat: cannot be retired by card effects | effect dispatcher case 0x1402f60dc: status 162 CannotRetreat (action -> status table 0x140 | 5 | 2 | 0 | DZ-BT01/051, DZ-BT01/FR05, DZ-BT08/044 +2 |
| 107 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 2 | 0 | BT16/063, D-BT05/050, D-LBT03/041 +1 |
| 108 | mirrored | status Power: + amount2 per World (category 2) in your order zone (per_x zone 0x2A, criterion 0xC) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 2 | 0 | D-BT06/027, D-BT06/FR15, D-SS02/005 +1 |
| 69 | mirrored | status Power: + amount2 per `amount` cards (you: prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 2 | 0 | D-BT02/093, D-BT04/007, D-BT04/SP07 |
| 166 | mirrored | status 84 RidedTreatSpecifyCard: regarded as card `amount` when rode upon (persona ride) | effect dispatcher case 0x1402f60dc: status 84 RidedTreatSpecifyCard (action -> status tabl | 3 | 2 | 0 | D-TD01/001, D-TD02/001, D-TD03/001 |
| 83 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 2 | 0 | D-BT03/070 |
| 54 | mirrored | status 26 CanInterceptFromBackCircle: this unit can intercept from the back row | effect dispatcher case 0x1402f60dc: status 26 CanInterceptFromBackCircle (action -> status | 64 | 1 | 0 | D-BT02/112, D-BT04/013, D-BT04/022 +61 |
| 146 | mirrored | cannot {STAND} during the next stand phase | effect dispatcher case 0x1402f60dc: status 69 CannotStandInStandPhase (action -> status ta | 35 | 1 | 1 | BT01/039, BT01/079, BT02/076 +31 |
| 231 | mirrored | status 116 CanRideOnlySpecifyNameGrade3: only ridden from a grade 3 card with name part `amount` | effect dispatcher case 0x1402f60dc: status 116 CanRideOnlySpecifyNameGrade3 (action -> sta | 34 | 1 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +31 |
| 187 | mirrored | status 2 Critical: the critical becomes N (increase or decrease to N) | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 21 | 1 | 0 | D-BT07/017, D-BT07/FR02, DZ-BT01/029 +18 |
| 195 | mirrored | unit status 97 OriginAutoAbilityCostReducedByCB: its printed AUTO abilities cost CB `amount` less | effect dispatcher case 0x1402f60dc: status 97 OriginAutoAbilityCostReducedByCB (action ->  | 16 | 1 | 0 | D-BT07/049, D-BT07/FR34, D-BT09/020 +13 |
| 203 | mirrored | status 103 ChangeBasePower: the original power becomes N | effect dispatcher case 0x1402f60dc: status 103 ChangeBasePower (action -> status table 0x1 | 16 | 1 | 0 | BT16/008, BT16/009, BT16/113 +13 |
| 168 | mirrored | status 1 Power: the power increases or decreases to N | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 15 | 1 | 0 | D-BT06/046, D-BT06/FR20, D-BT07/005 +12 |
| 45 | mirrored | status Power: + amount2 per `amount` cards in your soul (per_x query zone 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 10 | 1 | 0 | D-BT01/037, D-BT04/040, D-BT07/019 +7 |
| 304 | mirrored | status Power: + amount2 per face-up order card in your bind zone (jumps into 86's code) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 10 | 1 | 0 | DZ-BT02/013, DZ-BT02/014, DZ-BT02/FFR13 +7 |
| 47 | mirrored | status Power: + amount2 per `amount` originalDress of this card (per_x 0x1402f777d, sub_140116a90) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 1 | 0 | D-BT01/001, D-BT01/SP01, D-BT04/001 +6 |
| 264 | mirrored | FightActUnattach: the attached unit moves to the chosen open RC as {STAND} (unattach_update 0x1400e2ff0) | effect dispatcher 0x1402f5140 case 0x1402f5ef6: builds FightActUnattach | 8 | 1 | 0 | D-BT11/007, D-BT11/FFR07, D-BT11/SECV1 +5 |
| 263 | mirrored | FightActAttach (attach_effect 0x1402f9ff0): the target rear-guards attach to this vanguard (rules 6.9) | effect dispatcher case 0x1402f5edf | 7 | 1 | 0 | D-BT11/007, D-BT11/FFR07, D-BT11/SECV1 +4 |
| 275 | mirrored | status 145 UnisonDress: the {i:35} state for the duration (3 = until end of this fight) | effect dispatcher case 0x1402f60dc: status 145 UnisonDress (action -> status table 0x14080 | 7 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 +4 |
| 400 | mirrored | status Power: + amount2 per Sound System (category 0x17) in your order zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 1 | 0 | DZ-BT07/016, DZ-BT07/143, DZ-BT07/DSR01 +3 |
| 218 | mirrored | player status 111 FinalBurst: you are in Final Burst for the duration | effect dispatcher case 0x1402f60dc: status 111 FinalBurst (action -> status table 0x140802 | 5 | 1 | 0 | D-BT09/005, D-BT09/DSR01, D-BT09/FFR05 +2 |
| 140 | mirrored | player status CannotGCallNormalUnit: no normal units to GC from hand | effect dispatcher case 0x1402f60dc: status 65 CannotGCallNormalUnit (action -> status tabl | 4 | 1 | 0 | D-BT06/030, D-BT06/FR22, D-SS02/006 +1 |
| 343 | mirrored | status 189 CannotCallSelfVanguardNameNoSub: cannot be ridden; called to RC / GC only with a vanguard that has name part `amount` | effect dispatcher case 0x1402f60dc: status 189 CannotCallSelfVanguardNameNoSub (action ->  | 4 | 1 | 0 | D-PR/888, DZ-BT12/047, DZ-BT12/FR13 +1 |
| 55 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 1 | 0 | BT16/013, D-BT02/114, D-LBT02/046 |
| 86 | mirrored | status Power: + amount2 per face-up order card in your bind zone (per_x zone 0xA, criterion 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT03/109, D-BT05/085 |
| 152 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-LBT01/118 |
| 418 | mirrored | status Power: + amount2 per Set order in your order zone (per_x zone 0xC, criterion 11 = 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-BT05/071 |
| 382 | mirrored | CONT: this card is also a <<clan amount>> | effect dispatcher case 0x1402f60dc: status 209 TreatAlsoSpecifyClan (action -> status tabl | 93 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +32 |
| 441 | mirrored | mod engine: Legion mate (legion.c) |  | 70 | 0 | 0 | BT16/001, BT16/002, BT16/003 +64 |
| 442 | mirrored | mod engine: record the Legion |  | 70 | 0 | 0 | BT16/001, BT16/002, BT16/003 +64 |
| 363 | mirrored | status 154 AppendStartupAbility: the unit gets hidden row `amount` (an ACT) while the CONT holds | effect dispatcher case 0x1402f60dc: status 154 AppendStartupAbility (action -> status tabl | 40 | 0 | 0 | BT06/059, BT07/102, D-PR/1136 +37 |
| 176 | mirrored | FightActMoveGuardian: the target rear-guards move to (GC) and guard the attacked unit | effect dispatcher 0x1402f5140 case 0x1402f5ada: builds FightActMoveGuardian | 32 | 0 | 0 | D-BT06/015, D-BT06/FFR15, D-BT07/043 +29 |
| 318 | mirrored | status 174 TreatOnlySpecifyClan: this card is only from clan `amount` while the CONT holds (Game.only_clan) | effect dispatcher case 0x1402f60dc: status 174 TreatOnlySpecifyClan (action -> status tabl | 32 | 0 | 0 | D-PR/1271, D-PR/1272, D-PR/1285 +29 |
| 197 | mirrored | status LostContAbility: the unit's CONT abilities do not apply (from an effect) | effect dispatcher case 0x1402f60dc: status 99 LostContAbility (action -> status table 0x14 | 30 | 0 | 0 | BT16/008, BT16/009, BT16/113 +27 |
| 300 | mirrored | status LostAutoAbility: the unit's AUTO abilities do not trigger | effect dispatcher case 0x1402f60dc: status 163 LostAutoAbility (action -> status table 0x1 | 29 | 0 | 0 | BT16/008, BT16/009, BT16/113 +26 |
| 243 | mirrored | bind face down | effect dispatcher 0x1402f5140 case 0x1402f5d1f: builds FightActBind | 26 | 0 | 0 | BT05/019, BT13/002, BT13/053 +21 |
| 246 | mirrored | status 124 TreatOnlySpecifyCard: this card's name is only card `amount`'s (card rule, Game.names) | effect dispatcher case 0x1402f60dc: status 124 TreatOnlySpecifyCard (action -> status tabl | 23 | 0 | 0 | D-PR/1061, D-PR/1065, D-PR/1221 +20 |
| 502 | mirrored | mod engine (dzbt11_e3.c): remember the options picked in this ability's choice (condition 1124) |  | 23 | 0 | 0 | D-PR/1273, D-PR/1274, D-PR/1390 +20 |
| 75 | mirrored | move to the chosen open RC | effect dispatcher 0x1402f5140 case 0x1402f55f4: builds FightActMove | 19 | 0 | 0 | BT14/037, BT14/090, D-BT02/057 +16 |
| 157 | mirrored | player status 77 NextDecreasePayCB: the next Counter-Blast costs `amount` less | effect dispatcher case 0x1402f60dc: status 77 NextDecreasePayCB (action -> status table 0x | 19 | 0 | 0 | D-LBT02/002, D-LBT02/LSR02, D-LBT02/SP02 +16 |
| 182 | mirrored | FightActExchange: the target and this unit (or the two targets) exchange circles | effect dispatcher 0x1402f5140 case 0x1402f5aee: builds FightActExchange | 16 | 0 | 0 | BT08/007, BT08/035, BT08/037 +11 |
| 270 | mirrored | CONT: Restraint (cannot attack) | effect dispatcher case 0x1402f60dc: status 138 Restraint (action -> status table 0x1408029 | 13 | 0 | 2 | BT01/029, BT03/021, BT06/062 +10 |
| 50 | mirrored | status Power: + amount2 per `amount` cards (you: drop; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 12 | 0 | 0 | D-BT02/055, D-BT13/089, D-LBT04/005 +9 |
| 271 | mirrored | loses Restraint | effect dispatcher case 0x1402f60dc: status 139 LostRestraint (action -> status table 0x140 | 12 | 0 | 2 | BT01/029, BT03/021, BT06/062 +7 |
| 292 | mirrored | player status CannotNormalRide: no ride in the ride phase | effect dispatcher case 0x1402f60dc: status 158 CannotNormalRide (action -> status table 0x | 12 | 0 | 0 | BT03/007, BT03/036, BT03/038 +9 |
| 510 | mirrored | mod engine status 514 (dzbt11_e4.c): the originalDress go to the drop instead (bits: 1 not to the drop, 2 deck / bind) |  | 12 | 0 | 0 | DZ-BT11/001, DZ-BT11/003, DZ-BT11/FFR01 +5 |
| 141 | mirrored | player status 220 CannotPlayBlitzFromHand: no blitz orders from hand (guard step) | effect dispatcher case 0x1402f60dc: status 220 CannotPlayBlitzFromHand (action -> status t | 10 | 0 | 0 | D-SS02/006, D-SS02/SP06, DZ-BT01/037 +7 |
| 202 | mirrored | player status CannotRideGradeGE: no ride of grade >= amount cards passing the (replace) pair | effect dispatcher case 0x1402f60dc: status 102 CannotRideGradeGE (action -> status table 0 | 10 | 0 | 0 | D-SS03/T03, D-SS04/T01, D-SS09/T01 +7 |
| 225 | mirrored | status Power: + amount2 per `amount` of your markers on RC (per_x 0x1402f7ebc, sub_1401269e0) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +6 |
| 313 | mirrored | loses Twin Drive!! | effect dispatcher case 0x1402f60dc: status 169 LostTwinDrive (action -> status table 0x140 | 9 | 0 | 1 | BT01/004, BT01/S04, BT04/008 +6 |
| 319 | mirrored | the top card face down into the damage zone | effect dispatcher 0x1402f5140 case 0x1402f56d4: builds FightActPutDamageZone | 9 | 0 | 0 | BT06/001, BT06/S01, BT11/049 +6 |
| 367 | mirrored | status Power: + amount2 per card in your soul (per_x query zone 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 0 | BT07/034, BT07/080, BT07/083 +6 |
| 244 | mirrored | status Power: + amount2 per `amount` cards (you: bind; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 8 | 0 | 0 | D-BT10/001, D-BT10/FFR01, DZ-BT04/005 +5 |
| 440 | mirrored | mod engine: nullify 'cannot be hit' |  | 7 | 0 | 0 | DZ-BT09/008, DZ-BT09/EXS02, DZ-BT09/FFR08 +4 |
| 63 | mirrored | status CannotBoost: this unit cannot boost | effect dispatcher case 0x1402f60dc: status 33 CannotBoost (action -> status table 0x140802 | 6 | 0 | 0 | BT09/040, BT09/098, D-BT02/119 +3 |
| 66 | mirrored | FightActAbilityOverDress by an effect: the target card overDresses / XoverDresses (Arms: not mirrored) | effect dispatcher 0x1402f5140 case 0x1402f55dd: builds FightActAbilityOverDress | 6 | 0 | 0 | D-BT02/002, D-BT02/SP02, DZ-BT07/001 +3 |
| 96 | mirrored | status Power: + amount2 per `amount` cards (you: damage; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | D-BT04/084, D-BT06/004, D-BT06/072 +3 |
| 110 | mirrored | status Power: + amount2 per Set order in your order zone (zone 0x2A, criterion 11 = 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | D-BT13/073, D-PR/1010, DZ-BT03/021 +3 |
| 201 | mirrored | player status CanStride: you can perform Stride (rule 18.6.2) | effect dispatcher case 0x1402f60dc: status 101 CanStride (action -> status table 0x1408029 | 6 | 0 | 0 | D-SS03/T03, D-SS04/T01, D-SS09/T01 +3 |
| 79 | mirrored | status CannotAttackVanguard | effect dispatcher case 0x1402f60dc: status 46 CannotAttackVanguard (action -> status table | 5 | 0 | 0 | D-BT07/052, D-LBT03/033, D-LBT03/FR02 +2 |
| 232 | mirrored | status Power: + amount2 per `amount` cards (you: bind; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 0 | 0 | D-BT10/005, D-BT10/FFR05, D-BT10/SEC03 +2 |
| 268 | mirrored | CONT: your units cannot boost this unit | effect dispatcher case 0x1402f60dc: status 137 SelfUnitCannotBoostThisUnit (action -> stat | 5 | 0 | 3 | BT01/001, BT01/S01, DZ-BT09/EX18 +2 |
| 445 | mirrored | mod engine: player status 495 Stray Garden (the World, CONT on your player card) |  | 5 | 0 | 0 | DZ-BT10/013, DZ-BT10/DSR01, DZ-BT10/FFR13 +2 |
| 905 | mirrored | mod engine 10.6.95 (delete.c): the targets are deleted until their owner's turn ends + event 909 |  | 5 | 0 | 0 | BT16/008, BT16/009, BT16/113 +2 |
| 296 | mirrored | status Power: + amount2 per `amount` cards with name part 0x72 in your soul (per_x 0x1402f71ca) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | EB01/001, EB04/001, EB04/S01 +1 |
| 344 | mirrored | player status CannotPlayOrder | effect dispatcher case 0x1402f60dc: status 190 CannotPlayOrder (action -> status table 0x1 | 4 | 0 | 0 | D-SS05/032, DZ-BT11/009, DZ-BT11/FFR09 +1 |
| 362 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | BT06/004, BT06/015, BT06/S04 +1 |
| 512 | mirrored | mod engine (dzbt11_e4.c): the targets' AUTO abilities do not activate this turn |  | 4 | 0 | 0 | DZ-BT11/001, DZ-BT11/FFR01, DZ-BT11/SEC01 +1 |
| 520 | mirrored | mod engine: declare the chosen card's name |  | 4 | 0 | 0 | EB07/004, EB07/014, FC02/005 +1 |
| 258 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT12/089, DZ-BT06/070, DZ-BT06/FR48 |
| 305 | mirrored | status Power: + amount2 per `amount` cards (you: damage; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT02/016, DZ-BT02/FFR16, DZ-BT02/SR36 |
| 310 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-PR/1130, D-PR/1131, DZ-BT02/095 |
| 315 | mirrored | CONT: power per your other unit with this card's name on VC / RC (exe status Power; retail BT04/079) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 1 | BT04/079, BT04/080, BT11/102 |
| 359 | mirrored | CONT: cannot attack a rear-guard | effect dispatcher case 0x1402f60dc: status 198 CannotAttackReaguard (action -> status tabl | 3 | 0 | 0 | TD06/002, TD06/006, TD06/011 |
| 376 | mirrored | status 207 CannotMoveOtherCircle: the unit cannot be moved to another circle | effect dispatcher case 0x1402f60dc: status 207 CannotMoveOtherCircle (action -> status tab | 3 | 0 | 0 | D-BT09/T01, DZ-BT10/T01, DZ-SS08/T01 |
| 401 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT07/038, DZ-BT07/FR17, DZ-BT07/SR18 |
| 103 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT05/021, D-PR/1257 |
| 175 | mirrored | status Power: + amount2 per `amount` cards (you: soul; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/356, D-SS11/FFR06 |
| 180 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-LBT03/047, D-LBT03/FR26 |
| 199 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT07/015, D-BT07/FFR15 |
| 210 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT08/053, D-BT08/FR35 |
| 213 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT08/043, D-BT08/FR19 |
| 274 | mirrored | status Power: + amount2 per Set order in your order zone (as 110) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT13/026, D-BT13/FR18 |
| 325 | mirrored | status 177 SelfUnitNumSelfMythiarqAbility: counted as `amount` units for a Mythiarq card's count | effect dispatcher case 0x1402f60dc: status 177 SelfUnitNumSelfMythiarqAbility (action -> s | 2 | 0 | 0 | DZ-BT03/080, DZ-BT03/FR45 |
| 380 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | BT08/002, BT08/S02 |
| 530 | mirrored | mod engine: repeat from step `amount` (bt12_e1.c) |  | 2 | 0 | 0 | BT12/002, BT12/S02 |
| 904 | mirrored | mod engine: this player used slot `amount` in this battle (oncebattle.c, 10.6.91) |  | 2 | 0 | 0 | BT14/004, BT14/S04 |
| 109 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT05/054 |
| 111 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS02/033 |
| 116 | mirrored | status Power: + amount2 per `amount` cards (you: vc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT04/069 |
| 125 | mirrored | status Power: + amount2 per `amount` cards (you: order_zone; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT01/062 |
| 127 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT01/095 |
| 139 | mirrored | status Power: + amount2 per `amount` cards (you: vc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS02/012 |
| 353 | mirrored | status Power: + amount2 per `amount` cards (the opponent: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT04/111 |
| 378 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | PR/0067 |
| 413 | mirrored | status Power: + amount2 per Set order in your order zone (as 110) | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT08/084 |
| 419 | mirrored | status Power: + amount2 per category-0xF order in your order zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/522 |
| 900 | mirrored | mod engine: opponent's locked cards stay locked (nounlock.c, 560 until 10.6.89) |  | 1 | 0 | 0 | BT15/000 |
| 901 | mirrored | mod engine: you win the game (winaction.c) |  | 1 | 0 | 0 | BT15/000 |
| 902 | mirrored | mod engine: put on RC, not called (facedown.c) |  | 1 | 0 | 0 | BT15/031 |
| 903 | mirrored | mod engine: the unit being attacked changes (redirect.c) |  | 1 | 0 | 0 | BT15/032 |

## Selector zones, high half (what is searched)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x26 | inferred | you (player-level grant) |  | 474 | 77 | 0 | BT02/017, BT03/007, BT03/036 +453 |
| 0xc | inferred | all your units (effect target) |  | 393 | 54 | 1 | BT01/028, BT02/006, BT02/S06 +379 |
| 0xe | inferred | all your rear-guards (effect target) |  | 296 | 43 | 4 | BT01/009, BT01/036, BT03/013 +282 |
| 0xd | inferred | all your vanguards (effect target) |  | 31 | 21 | 0 | D-BT01/016, D-BT01/SP16, D-BT02/027 +27 |
| 0x6b | inferred | the unit(s) this ability called |  | 82 | 6 | 2 | BT05/012, BT05/028, BT05/033 +74 |
| 0x79 | inferred | that (boosted) unit, delayed |  | 16 | 6 | 0 | BT10/101, D-LBT02/024, D-LBT02/SP24 +13 |
| 0x3b | inferred | the unit this ability rode (action 132 / 167) |  | 49 | 5 | 0 | BT16/002, BT16/L03, BT16/S02 +46 |
| 0x7c | inferred | the card the previous effect moved |  | 19 | 5 | 0 | BT06/036, DZ-BT02/021, DZ-BT02/025 +16 |
| 0x2b | inferred | the boosted unit |  | 116 | 3 | 8 | BT01/027, BT01/031, BT01/032 +112 |
| 0x50 | missing |  |  | 42 | 2 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +36 |
| 0x55 | inferred | the chosen unit and this unit |  | 25 | 2 | 0 | D-BT10/005, D-BT10/016, D-BT10/FFR05 +22 |
| 0x12 | missing |  |  | 8 | 2 | 0 | D-BT04/SP36, D-SD06/001, D-SS11/SEC02 +5 |
| 0x27 | missing |  |  | 6 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT04/SP41 +3 |
| 0x81 | missing |  |  | 3 | 2 | 0 | DZ-BT01/018, DZ-BT01/FFR18, DZ-BT01/SR38 |
| 0x3a | missing |  |  | 1 | 2 | 0 | D-PR/350 |
| 0x8a | missing |  |  | 11 | 1 | 1 | BT08/100, BT09/097, BT09/100 +8 |
| 0x7b | missing |  |  | 9 | 1 | 0 | BT07/001, BT07/S01, BT09/091 +6 |
| 0x56 | missing |  |  | 7 | 1 | 0 | D-BT03/048, D-BT10/036, D-BT10/FR41 +4 |
| 0x58 | missing |  |  | 6 | 1 | 0 | D-PR/530, DZ-LBT01/002, DZ-LBT01/FFR02 +3 |
| 0x6c | missing |  |  | 5 | 1 | 0 | D-SS09/018, DZ-BT12/001, DZ-BT12/FFR01 +2 |
| 0x6f | missing |  |  | 4 | 1 | 0 | DZ-BT02/013, DZ-BT02/FFR13, DZ-BT02/SEC03 +1 |
| 0x37 | missing |  |  | 3 | 1 | 0 | D-BT05/046, DZ-BT05/044, DZ-BT05/FR05 |
| 0x8f | missing |  |  | 2 | 1 | 0 | DZ-BT07/080, DZ-BT07/FR23 |
| 0x70 | missing |  |  | 1 | 1 | 0 | DZ-BT02/112 |
| 0x61 | inferred | the cards soul blasted for this ability's cost |  | 26 | 0 | 0 | D-LBT04/029, D-LBT04/FR12, D-PR/1124 +23 |
| 0x86 | inferred | that unit, chosen by the ability that made this one |  | 20 | 0 | 0 | BT02/039, BT02/080, BT07/001 +17 |
| 0x7f | inferred | the cards this ability chose (its selects) |  | 18 | 0 | 0 | D-BT11/059, D-LBT04/034, D-LBT04/FR17 +15 |
| 0x46 | missing |  |  | 9 | 0 | 0 | D-BT12/005, D-BT12/FFR05, D-BT12/SEC02 +6 |
| 0x51 | missing |  |  | 8 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +5 |
| 0x88 | missing |  |  | 8 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +2 |
| 0x32 | missing |  |  | 7 | 0 | 0 | D-BT03/068, DZ-BT08/070, DZ-BT09/EX10 +4 |
| 0x87 | missing |  |  | 7 | 0 | 0 | BT07/016, BT09/001, BT09/010 +4 |
| 0x4f | missing |  |  | 6 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +3 |
| 0x92 | missing |  |  | 6 | 0 | 0 | DZ-BT08/007, DZ-BT08/FFR07, DZ-BT08/SR15 |
| 0x4c | missing |  |  | 5 | 0 | 0 | D-BT09/004, D-BT09/FFR04, D-BT10/005 +2 |
| 0x8e | missing |  |  | 4 | 0 | 0 | DZ-BT06/017, DZ-BT06/FFR12, DZ-BT06/SEC06 +1 |
| 0xf0 | missing |  |  | 4 | 0 | 0 | DZ-BT09/036, DZ-BT09/FR33, DZ-BT09/SR32 +1 |
| 0x18 | missing |  |  | 3 | 0 | 0 | D-BT01/DSR02, D-SD01/001, D-SS01/SP01 |
| 0x84 | missing |  |  | 3 | 0 | 0 | DZ-BT05/024, DZ-BT05/FR09, DZ-BT05/SR11 |
| 0x8b | missing |  |  | 3 | 0 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 |
| 0x2d | missing |  |  | 2 | 0 | 0 | D-BT03/001, D-BT03/SP01 |
| 0x3c | missing |  |  | 2 | 0 | 0 | D-BT06/025, D-BT06/FR09 |
| 0x43 | missing |  |  | 2 | 0 | 0 | D-LBT03/015, D-LBT03/FFR15 |
| 0x64 | missing |  |  | 2 | 0 | 0 | D-BT13/016, D-BT13/FFR16 |
| 0x65 | missing |  |  | 2 | 0 | 0 | D-BT13/016, D-BT13/FFR16 |
| 0x66 | missing |  |  | 2 | 0 | 0 | D-BT13/020, D-BT13/FR04 |
| 0x7a | missing |  |  | 2 | 0 | 0 | DZ-BT06/056, DZ-BT06/FR25 |
| 0x4d | inferred | units on this circle (marker) |  | 1 | 0 | 0 | D-BT09/T03 |
| 0x4e | missing |  |  | 1 | 0 | 0 | D-PR/510 |
| 0x6d | missing |  |  | 1 | 0 | 0 | D-SS09/T01 |
| 0x6e | missing |  |  | 1 | 0 | 0 | DZ-BT01/108 |
| 0x82 | missing |  |  | 1 | 0 | 0 | D-PR/1038 |
| 0x85 | missing |  |  | 1 | 0 | 0 | D-BT12/086 |
| 0x8c | missing |  |  | 1 | 0 | 0 | DZ-BT06/086 |
| 0x95 | missing |  |  | 1 | 0 | 0 | DZ-SS11/004 |
| 0x1b | mirrored | select 0 of the step |  | 6535 | 114 | 23 | BT01/001, BT01/002, BT01/003 +5429 |
| 0x21 | mirrored | this unit |  | 7124 | 113 | 23 | BT01/001, BT01/003, BT01/004 +5449 |
| 0x2 | mirrored | vanguard |  | 4468 | 113 | 21 | BT01/002, BT01/007, BT01/012 +3721 |
| 0x4 | mirrored | hand |  | 1293 | 111 | 23 | BT01/011, BT01/015, BT01/018 +1242 |
| 0x25 | mirrored | your units being attacked |  | 162 | 104 | 23 | BT01/011, BT01/015, BT01/019 +159 |
| 0x1 | mirrored | units (VC + RC) |  | 1136 | 100 | 10 | BT02/007, BT02/037, BT02/038 +1075 |
| 0x3 | mirrored | rear-guards |  | 2065 | 94 | 21 | BT01/002, BT01/008, BT01/012 +1910 |
| 0x23 | mirrored | this card |  | 1700 | 80 | 18 | BT01/003, BT01/010, BT01/016 +1464 |
| 0x19 | mirrored | top N of the deck |  | 1251 | 73 | 9 | BT01/007, BT01/078, BT01/S06 +1231 |
| 0x6 | mirrored | drop |  | 1022 | 69 | 1 | BT02/011, BT02/012, BT02/013 +989 |
| 0x7 | mirrored | damage zone |  | 580 | 68 | 7 | BT01/005, BT01/028, BT01/059 +567 |
| 0x1a | mirrored | looked-at cards |  | 1017 | 66 | 5 | BT01/007, BT01/S06, BT02/021 +1006 |
| 0x8 | mirrored | soul |  | 894 | 51 | 12 | BT01/005, BT01/010, BT01/S08 +800 |
| 0x5 | mirrored | deck |  | 632 | 48 | 18 | BT01/001, BT01/003, BT01/010 +598 |
| 0x1e | mirrored | the cards this ability revealed |  | 222 | 33 | 3 | BT02/027, BT02/042, BT04/022 +218 |
| 0x1f | mirrored | units this ability called |  | 244 | 30 | 0 | BT12/008, BT12/S08, BT13/017 +231 |
| 0x0 | mirrored | no cards (a choice select) |  | 165 | 24 | 0 | BT09/011, BT09/026, BT09/028 +158 |
| 0x1c | mirrored | select 1 |  | 132 | 22 | 0 | BT14/019, BT15/003, BT15/081 +129 |
| 0x28 | mirrored | a token / marker to create |  | 204 | 20 | 0 | D-BT01/005, D-BT01/SP05, D-BT02/094 +189 |
| 0x38 | mirrored | exe zone union deck+drop (zone_high_resolve) |  | 97 | 17 | 0 | D-BT04/090, D-BT07/068, D-BT09/001 +93 |
| 0x49 | mirrored | order zone (counted) |  | 335 | 14 | 0 | D-BT01/018, D-BT01/041, D-BT01/SP18 +290 |
| 0x1d | mirrored | select 2 |  | 49 | 14 | 0 | BT15/081, D-BT05/007, D-BT05/SP07 +46 |
| 0x2e | mirrored | the event card |  | 141 | 11 | 2 | BT02/009, BT02/S09, BT07/001 +137 |
| 0x33 | mirrored | exe zone union hand+drop (zone_high_resolve) |  | 43 | 11 | 0 | D-BT04/016, D-BT04/SP16, D-BT07/018 +40 |
| 0x15 | mirrored | exe zone union deck+hand (zone_high_resolve) |  | 19 | 10 | 0 | D-BT05/009, D-BT05/SP09, D-BT07/069 +16 |
| 0x9 | mirrored | bind zone |  | 199 | 7 | 0 | BT13/010, BT13/025, D-BT01/109 +186 |
| 0x20 | mirrored | the attacking unit |  | 93 | 7 | 1 | BT05/001, BT05/S01, BT06/036 +88 |
| 0xb | mirrored | exe zone union ride_deck (zone_high_resolve) |  | 167 | 6 | 0 | D-BT03/078, D-BT03/SP29, D-BT09/016 +164 |
| 0x47 | mirrored | exe zone union gzone (zone_high_resolve) |  | 86 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/006 +65 |
| 0x3f | mirrored | the cards action 174 remembered (D-SS09/001) |  | 74 | 6 | 1 | BT13/007, BT13/081, BT13/S07 +71 |
| 0x48 | mirrored | exe zone union crest (zone_high_resolve) |  | 47 | 6 | 0 | D-PR/1034, D-PR/1038, D-PR/1075 +39 |
| 0x35 | mirrored | this ability's result-list cards of type 0x23 (target_collect 0x1400b2790) |  | 13 | 6 | 0 | D-BT05/041, D-BT05/SP28, D-BT09/070 +10 |
| 0x30 | mirrored | drop zone or soul |  | 96 | 5 | 0 | BT15/013, BT15/S09, D-BT05/003 +75 |
| 0x5d | mirrored | bound for this cost |  | 18 | 5 | 0 | D-BT11/001, D-BT11/005, D-BT11/008 +15 |
| 0xa | mirrored | order zone |  | 52 | 3 | 0 | D-BT03/005, D-BT03/SP05, D-BT07/024 +39 |
| 0x11 | mirrored | exe zone union prison (zone_high_resolve) |  | 68 | 2 | 0 | D-BT01/006, D-BT01/017, D-BT01/083 +62 |
| 0x36 | mirrored | exe zone union VC (zone_high_resolve) |  | 24 | 2 | 0 | D-BT04/016, D-BT04/SP16, D-BT06/022 +17 |
| 0x3e | mirrored | this ability's result-list cards of type 0x26 (target_collect 0x1400b2790) |  | 16 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +13 |
| 0x14 | mirrored | exe zone union RC+soul (zone_high_resolve) |  | 10 | 2 | 0 | D-BT04/013, D-BT04/SP13, D-LBT01/037 +7 |
| 0x5a | mirrored | exe zone union deck+hand+drop (zone_high_resolve) |  | 8 | 2 | 0 | D-BT11/008, D-BT11/FFR08, D-PR/541 +5 |
| 0x2f | mirrored | exe zone union hand+soul (zone_high_resolve) |  | 6 | 2 | 0 | D-BT04/002, D-BT04/010, D-BT04/DSR02 +3 |
| 0x73 | mirrored | drop (query zone 7) |  | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 0x34 | mirrored | exe zone union hand+RC+soul (zone_high_resolve) |  | 2 | 2 | 0 | D-BT04/007, D-BT04/SP07 |
| 0x7e | mirrored | exe zone union gauge (zone_high_resolve) |  | 41 | 1 | 0 | D-PR/1156, DZ-BT04/007, DZ-BT04/008 +28 |
| 0x54 | mirrored | exe zone union hand+soul+drop (zone_high_resolve) |  | 34 | 1 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +31 |
| 0x4b | mirrored | cards this ability bound |  | 21 | 1 | 0 | BT05/019, BT13/002, BT13/010 +18 |
| 0x83 | mirrored | exe zone union gauge (zone_high_resolve) |  | 21 | 1 | 0 | DZ-BT05/004, DZ-BT05/026, DZ-BT05/FFR04 +12 |
| 0x62 | mirrored | the units attached to this unit (rules 6.9) |  | 14 | 1 | 0 | D-BT11/007, D-BT11/FFR07, D-BT11/SECV1 +11 |
| 0x10 | mirrored | this unit's originalDress (query zone 34) |  | 10 | 1 | 0 | D-BT10/003, D-BT10/FFR03, D-BT10/SEC01 +7 |
| 0x42 | mirrored | this card's outerDress (query zone 40) |  | 10 | 1 | 0 | D-BT06/036, D-BT06/060, D-BT06/FR04 +7 |
| 0x4a | mirrored | the cards on the RCs a select mode 0x15 chose (target_collect: sub_14014cc40) |  | 10 | 1 | 0 | D-BT08/001, D-BT08/035, D-BT08/061 +7 |
| 0x57 | mirrored | this ability's result-list cards of type 0x13 (target_collect 0x1400b2790) |  | 10 | 1 | 0 | D-BT12/020, D-BT12/FR08, DZ-BT01/041 +7 |
| 0x7d | mirrored | exe zone union RC+hand (zone_high_resolve) |  | 7 | 1 | 0 | D-PR/1172, DZ-BT04/115, DZ-BT09/EX15 +4 |
| 0x78 | mirrored | the units attached to your vanguard (target_collect case 0x78: vanguard_of) |  | 6 | 1 | 0 | D-PR/775, DZ-BT12/029, DZ-BT12/053 +3 |
| 0x91 | mirrored | exe zone union gauge (zone_high_resolve) |  | 4 | 1 | 0 | DZ-SS08/001, DZ-SS08/006, DZ-SS08/007 +1 |
| 0x31 | mirrored | this ability's result-list cards of type 0x3 (target_collect 0x1400b2790) |  | 3 | 1 | 0 | D-BT11/008, D-BT11/FFR08, DZ-SS02/001 |
| 0x59 | mirrored | exe zone union deck+soul+drop (zone_high_resolve) |  | 2 | 1 | 0 | D-PR/539, D-PR/645 |
| 0x29 | mirrored | VC + RC |  | 70 | 0 | 10 | BT01/004, BT01/008, BT01/020 +67 |
| 0x5f | mirrored | guardians (GC) |  | 18 | 0 | 0 | BT14/004, BT14/S04, D-BT11/065 +15 |
| 0x44 | mirrored | this ability's result-list cards of type 0x10 (target_collect 0x1400b2790) |  | 17 | 0 | 0 | D-BT07/043, D-BT07/FR25, D-BT09/087 +14 |
| 0x3d | mirrored | exe zone union scout (zone_high_resolve) |  | 15 | 0 | 0 | D-BT06/087, D-BT13/025, D-BT13/FR17 +9 |
| 0x76 | mirrored | your vanguard and its heart (target_collect: vanguard_of + sub_140116ea0) |  | 12 | 0 | 0 | D-PR/1034, D-PR/1038, D-PR/1075 +9 |
| 0x53 | mirrored | exe zone union ride_deck (zone_high_resolve) |  | 11 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +8 |
| 0x67 | mirrored | exe zone union drop+damage (zone_high_resolve) |  | 11 | 0 | 0 | D-BT13/027, D-BT13/FR19, DZ-BT05/033 +8 |
| 0x93 | mirrored | exe zone union drop+order_zone+scout+prison (zone_high_resolve) |  | 11 | 0 | 0 | D-BT03/018, D-BT03/038, D-BT03/SP18 +8 |
| 0x63 | mirrored | all of a player's vanguards and rear-guards |  | 9 | 0 | 1 | BT01/039, BT04/061, BT04/063 +6 |
| 0x68 | mirrored | this card's outerDress (query zone 40) |  | 9 | 0 | 0 | D-BT13/061, DZ-BT11/003, DZ-BT11/FFR03 +2 |
| 0x2c | mirrored | the attacking unit (target_collect: battle_attacker) |  | 8 | 0 | 0 | D-BT03/081, DZ-BT03/066, DZ-BT03/FR17 +5 |
| 0x52 | mirrored | the chosen cards and this card (query zone 33 + the chosen cards) |  | 7 | 0 | 0 | D-BT09/067, D-BT10/082, DZ-BT02/119 +4 |
| 0x5e | mirrored | exe zone union RC+drop (zone_high_resolve) |  | 7 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT10/010 +4 |
| 0x69 | mirrored | (GC) and the front row RCs (query zone 4) |  | 7 | 0 | 0 | D-LBT04/002, D-LBT04/FFR02, D-LBT04/LSR02 +4 |
| 0x72 | mirrored | the event card and this unit (query zone 32 + the event card) |  | 4 | 0 | 0 | DZ-BT02/031, DZ-BT02/FR25, DZ-BT02/SR25 +1 |
| 0x75 | mirrored | exe zone union drop+damage (zone_high_resolve) |  | 4 | 0 | 0 | DZ-BT02/091, DZ-BT09/024, DZ-BT09/FR11 +1 |
| 0x89 | mirrored | cards bound by this card's effects |  | 4 | 0 | 1 | BT08/008, BT08/S08 |
| 0x94 | mirrored | exe zone union drop+bind (zone_high_resolve) |  | 4 | 0 | 0 | D-PR/1455, D-PR/1456, DZ-BT11/082 +1 |
| 0x39 | mirrored | exe zone union soul+damage (zone_high_resolve) |  | 3 | 0 | 0 | D-LBT02/002, D-LBT02/LSR02, D-LBT02/SP02 |
| 0x45 | mirrored | exe zone union soul (zone_high_resolve) |  | 3 | 0 | 0 | D-BT07/065, PR/0092 |
| 0x71 | mirrored | exe zone union deck+soul (zone_high_resolve) |  | 3 | 0 | 0 | DZ-BT02/016, DZ-BT02/FFR16, DZ-BT02/SR36 |
| 0xf | mirrored | exe zone union bind (zone_high_resolve) |  | 2 | 0 | 0 | D-BT02/053, D-PR/510 |
| 0x16 | mirrored | exe zone union drop+bind (zone_high_resolve) |  | 2 | 0 | 0 | D-BT02/113, D-BT04/115 |
| 0x77 | mirrored | exe zone union RC+bind (zone_high_resolve) |  | 2 | 0 | 0 | D-PR/685, DZ-SS11/FFR05 |
| 0x5c | mirrored | this ability's result-list cards of type 0x1e (target_collect 0x1400b2790) |  | 1 | 0 | 0 | D-SS04/T01 |
| 0x60 | mirrored | exe zone union VC+soul (zone_high_resolve) |  | 1 | 0 | 0 | D-BT11/060 |

## Selector zones, low half (qualifier)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x50 | inferred | with the persona ride icon |  | 2 | 13 | 0 | D-BT08/033, D-PR/1014 |
| 0x76 | missing |  |  | 1 | 7 | 0 | D-SS05/003 |
| 0x34 | inferred | same grade as the sum paid for the cost |  | 3 | 5 | 0 | D-BT05/018, D-BT05/SP18, DZ-SS11/FFR16 |
| 0x1c | missing |  |  | 8 | 4 | 0 | D-BT01/008, D-BT01/SP08, D-BT03/048 +5 |
| 0x75 | missing |  |  | 3 | 4 | 0 | D-SS05/004, D-SS05/008, D-SS05/FFR04 |
| 0x26 | missing |  |  | 3 | 3 | 0 | D-BT03/057, D-BT05/011, D-BT05/SP11 |
| 0x33 | missing |  |  | 2 | 3 | 0 | D-BT05/016, D-BT05/SP16 |
| 0x28 | missing |  |  | 10 | 2 | 0 | D-BT03/046, D-PR/1248, DZ-BT09/010 +7 |
| 0x29 | missing |  |  | 10 | 2 | 0 | D-BT03/010, D-BT03/SP10, D-BT05/063 +7 |
| 0x35 | missing |  |  | 7 | 2 | 0 | D-LBT02/001, D-LBT02/LSR01, D-LBT02/SP01 +4 |
| 0x80 | missing |  |  | 5 | 2 | 0 | DZ-BT01/051, DZ-BT01/FR05, DZ-BT12/012 +2 |
| 0x63 | missing |  |  | 4 | 2 | 0 | D-PR/1235, D-PR/1236, D-SS08/008 +1 |
| 0x79 | missing |  |  | 3 | 2 | 0 | DZ-BT01/017, DZ-BT01/FFR17, DZ-BT01/SR37 |
| 0x4c | missing |  |  | 2 | 2 | 0 | D-SS03/018, DZ-BT06/FFR16 |
| 0x6b | missing |  |  | 2 | 2 | 0 | D-BT12/015, D-BT12/FFR15 |
| 0x7f | missing |  |  | 14 | 1 | 0 | BT08/028, BT08/064, DZ-BT02/010 +11 |
| 0x47 | missing |  |  | 8 | 1 | 0 | D-BT07/011, D-BT07/FFR11, D-BT10/001 +5 |
| 0x4e | missing |  |  | 6 | 1 | 0 | D-BT08/057, DZ-BT02/033, DZ-BT02/104 +3 |
| 0x81 | missing |  |  | 6 | 1 | 0 | DZ-BT02/035, DZ-BT02/FR33, DZ-BT02/SR32 +3 |
| 0x19 | missing |  |  | 5 | 1 | 0 | D-BT09/022, D-BT09/FR10, DZ-BT02/081 +2 |
| 0x21 | missing |  |  | 5 | 1 | 0 | D-BT02/023, D-BT02/SP23, D-BT13/001 +2 |
| 0x8d | missing |  |  | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 0x7e | missing |  |  | 4 | 1 | 0 | DZ-BT01/104, DZ-BT04/009, DZ-BT04/FFR09 +1 |
| 0x30 | missing |  |  | 3 | 1 | 0 | D-BT05/046, DZ-BT05/044, DZ-BT05/FR05 |
| 0x6a | missing |  |  | 3 | 1 | 0 | D-BT12/010, D-BT12/FFR10, D-BT12/SEC04 |
| 0x57 | missing |  |  | 2 | 1 | 0 | D-BT09/008, D-BT09/FFR08 |
| 0x5f | missing |  |  | 2 | 1 | 0 | D-BT10/031, D-BT10/FR28 |
| 0x70 | missing |  |  | 2 | 1 | 0 | D-BT11/028, D-BT11/FR25 |
| 0x91 | missing |  |  | 2 | 1 | 0 | DZ-BT02/055, DZ-BT02/FR29 |
| 0x17 | missing |  |  | 1 | 1 | 0 | D-BT02/050 |
| 0x2f | missing |  |  | 1 | 1 | 0 | D-BT04/098 |
| 0x67 | missing |  |  | 1 | 1 | 0 | DZ-BT01/138 |
| 0x95 | inferred | not the same clan as this card (Lord) |  | 198 | 0 | 5 | BT09/002, BT09/003, BT09/004 +195 |
| 0x8c | missing |  |  | 18 | 0 | 0 | DZ-BT04/020, DZ-BT04/023, DZ-BT04/028 +15 |
| 0x72 | missing |  |  | 8 | 0 | 0 | D-BT13/039, D-BT13/042, D-BT13/046 +5 |
| 0xa0 | missing |  |  | 8 | 0 | 0 | DZ-BT08/049, DZ-BT08/069, DZ-BT08/077 +5 |
| 0x82 | missing |  |  | 7 | 0 | 0 | BT08/003, BT08/S03, DZ-BT02/061 +4 |
| 0xd | missing |  |  | 6 | 0 | 0 | D-BT01/119, DZ-BT06/069, DZ-BT06/FR47 +3 |
| 0x2d | missing |  |  | 6 | 0 | 0 | D-BT06/033, D-BT06/FR29, D-BT12/034 +3 |
| 0x4d | missing |  |  | 6 | 0 | 0 | D-BT08/005, D-BT08/FFR05, DZ-BT03/009 +3 |
| 0x5e | missing |  |  | 6 | 0 | 0 | D-BT10/010, D-BT10/087, D-BT10/FFR10 +3 |
| 0x62 | missing |  |  | 6 | 0 | 0 | D-PR/628, DZ-BT06/005, DZ-BT06/FFR04 +3 |
| 0x3a | missing |  |  | 5 | 0 | 0 | D-BT06/061, D-BT07/033, D-BT07/034 +2 |
| 0x3b | missing |  |  | 5 | 0 | 0 | D-BT06/044, D-BT06/FR18, DZ-BT09/094 +2 |
| 0x41 | missing |  |  | 5 | 0 | 0 | D-LBT03/013, D-LBT03/061, D-LBT03/FFR13 +2 |
| 0x45 | missing |  |  | 5 | 0 | 0 | D-LBT03/006, D-LBT03/FFR06, D-LBT03/LSR05 +2 |
| 0x49 | missing |  |  | 5 | 0 | 0 | D-BT07/051, D-BT07/054, D-BT12/037 +2 |
| 0xf9 | missing |  |  | 5 | 0 | 0 | DZ-BT09/EX10, DZ-BT09/EX11, DZ-BT09/EX12 +2 |
| 0x7d | missing |  |  | 4 | 0 | 0 | DZ-BT01/096, DZ-BT05/094, DZ-BT12/050 +1 |
| 0x85 | missing |  |  | 4 | 0 | 0 | D-PR/1000, DZ-BT03/067, DZ-BT03/FR18 +1 |
| 0x8f | missing |  |  | 4 | 0 | 0 | D-BT08/037, D-BT08/FR07, D-BT11/036 +1 |
| 0x94 | missing |  |  | 4 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +1 |
| 0x9a | missing |  |  | 4 | 0 | 0 | DZ-BT06/017, DZ-BT06/FFR12, DZ-BT06/SEC06 +1 |
| 0xfa | missing |  |  | 4 | 0 | 0 | DZ-BT11/005, DZ-BT11/FFR05, DZ-BT11/SEC03 +1 |
| 0x13 | missing |  |  | 3 | 0 | 0 | DZ-BT12/029, DZ-BT12/FR18, DZ-BT12/SR20 |
| 0x2b | missing |  |  | 3 | 0 | 0 | BT09/040, D-BT04/100, D-BT08/088 |
| 0x31 | missing |  |  | 3 | 0 | 0 | D-LBT01/015, D-LBT01/046, D-LBT01/SP15 |
| 0x68 | missing |  |  | 3 | 0 | 0 | D-BT12/005, D-BT12/FFR05, D-BT12/SEC02 |
| 0x6e | missing |  |  | 3 | 0 | 0 | D-BT11/081, D-BT12/056, D-BT12/FR39 |
| 0x77 | inferred | sum of grades (select mode 34) |  | 3 | 0 | 0 | D-BT13/011, D-BT13/FFR11, D-BT13/SEC03 |
| 0x87 | missing |  |  | 3 | 0 | 0 | DZ-LBT01/022, DZ-LBT01/FR01, DZ-LBT01/SR20 |
| 0x89 | missing |  |  | 3 | 0 | 0 | D-PR/1075, D-PR/1076, D-PR/676 |
| 0x8e | missing |  |  | 3 | 0 | 0 | DZ-BT05/018, DZ-BT05/FFR18, DZ-BT05/SR38 |
| 0x9c | missing |  |  | 3 | 0 | 0 | DZ-BT07/032, DZ-BT07/FR03, DZ-BT07/SR06 |
| 0x9d | missing |  |  | 3 | 0 | 0 | DZ-BT07/010, DZ-BT07/FFR10, DZ-BT07/SR22 |
| 0xa2 | missing |  |  | 3 | 0 | 0 | DZ-BT08/041, DZ-BT08/FR43, DZ-BT08/SR41 |
| 0xf3 | missing |  |  | 3 | 0 | 0 | DZ-BT10/024, DZ-BT10/FR10, DZ-BT10/SR12 |
| 0x3c | missing |  |  | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 0x3e | missing |  |  | 2 | 0 | 0 | D-BT06/015, D-BT06/FFR15 |
| 0x43 | missing |  |  | 2 | 0 | 0 | D-LBT03/008, D-LBT03/FFR08 |
| 0x51 | missing |  |  | 2 | 0 | 0 | D-BT08/024, D-BT08/FR16 |
| 0x52 | missing |  |  | 2 | 0 | 0 | D-BT08/029, D-BT08/FR24 |
| 0x54 | missing |  |  | 2 | 0 | 0 | D-BT08/046, D-BT08/FR25 |
| 0x59 | missing |  |  | 2 | 0 | 0 | D-BT09/026, D-BT09/FR18 |
| 0x5a | missing |  |  | 2 | 0 | 0 | D-PR/437, D-SS11/FFR09 |
| 0x60 | missing |  |  | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 0x61 | missing |  |  | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 0x73 | missing |  |  | 2 | 0 | 0 | D-BT13/055, D-BT13/FR39 |
| 0x7a | missing |  |  | 2 | 0 | 0 | EB01/003, EB01/017 |
| 0x88 | missing |  |  | 2 | 0 | 0 | D-PR/652, DZ-SS01/FFR01 |
| 0x99 | missing |  |  | 2 | 0 | 0 | DZ-BT06/062, DZ-BT06/FR35 |
| 0x9e | missing |  |  | 2 | 0 | 0 | DZ-BT07/075, DZ-BT07/FR16 |
| 0x9f | missing |  |  | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 0xa1 | missing |  |  | 2 | 0 | 0 | DZ-BT08/044, DZ-BT08/FR06 |
| 0xa4 | missing |  |  | 2 | 0 | 0 | DZ-BT11/101, DZ-SS11/025 |
| 0xfd | missing |  |  | 2 | 0 | 0 | BT15/007, BT15/S07 |
| 0x1d | missing |  |  | 1 | 0 | 0 | D-BT01/106 |
| 0x23 | missing |  |  | 1 | 0 | 0 | D-BT02/101 |
| 0x24 | missing |  |  | 1 | 0 | 0 | D-BT02/086 |
| 0x25 | missing |  |  | 1 | 0 | 0 | D-BT02/086 |
| 0x27 | missing |  |  | 1 | 0 | 0 | D-BT03/120 |
| 0x44 | missing |  |  | 1 | 0 | 0 | D-LBT03/090 |
| 0x4b | missing |  |  | 1 | 0 | 0 | D-BT07/065 |
| 0x4f | missing |  |  | 1 | 0 | 0 | D-BT08/063 |
| 0x56 | missing |  |  | 1 | 0 | 0 | D-PR/392 |
| 0x6f | missing |  |  | 1 | 0 | 0 | D-BT12/062 |
| 0x71 | missing |  |  | 1 | 0 | 0 | D-BT11/098 |
| 0x74 | missing |  |  | 1 | 0 | 0 | D-BT13/091 |
| 0x83 | missing |  |  | 1 | 0 | 0 | DZ-BT02/073 |
| 0x86 | missing |  |  | 1 | 0 | 0 | PR/0098 |
| 0x8a | missing |  |  | 1 | 0 | 0 | D-PR/633 |
| 0x8b | missing |  |  | 1 | 0 | 0 | DZ-BT03/087 |
| 0x92 | missing |  |  | 1 | 0 | 0 | DZ-SS02/008 |
| 0xa3 | missing |  |  | 1 | 0 | 0 | DZ-SS11/028 |
| 0x0 | mirrored | no qualifier |  | 13193 | 114 | 23 | BT01/001, BT01/002, BT01/003 +8053 |
| 0x1 | mirrored | yours |  | 8043 | 114 | 23 | BT01/002, BT01/003, BT01/005 +5981 |
| 0x11 | mirrored | opponent's + grade compare |  | 673 | 103 | 8 | BT01/002, BT01/S02, BT02/032 +656 |
| 0x9 | mirrored | grade compare |  | 2048 | 90 | 15 | BT01/001, BT01/012, BT01/016 +1764 |
| 0xe | mirrored | opponent's |  | 950 | 73 | 12 | BT01/002, BT01/009, BT01/013 +886 |
| 0x3 | mirrored | face down |  | 457 | 60 | 5 | BT01/005, BT01/028, BT01/059 +441 |
| 0x7 | mirrored | front row |  | 300 | 49 | 2 | BT10/008, BT10/S08, BT11/008 +285 |
| 0x6 | mirrored | other than this card |  | 324 | 28 | 6 | BT01/004, BT01/008, BT01/020 +317 |
| 0x1b | mirrored | grade <row compare> your vanguard's grade (criterion 1) |  | 147 | 19 | 0 | D-BT01/055, D-BT02/025, D-BT02/SP25 +144 |
| 0x55 | mirrored | the same name as this card |  | 205 | 13 | 4 | BT05/001, BT05/005, BT05/009 +185 |
| 0x2 | mirrored | face up |  | 146 | 13 | 0 | BT06/001, BT06/S01, BT09/005 +140 |
| 0xa | mirrored | same column |  | 107 | 12 | 0 | BT04/008, BT04/S07, BT05/020 +102 |
| 0xf | mirrored | opponent's front row |  | 109 | 11 | 3 | BT08/008, BT08/S08, BT10/005 +98 |
| 0x5 | mirrored | {STAND} (q+0x5fe) |  | 18 | 11 | 0 | D-BT03/003, D-BT03/SP03, D-BT04/083 +15 |
| 0x6c | mirrored | no Regalis Piece (keyword 17) |  | 51 | 8 | 0 | D-BT11/001, D-BT11/FFR01, D-PR/1126 +48 |
| 0xb | mirrored | your other units in this unit's column |  | 126 | 7 | 0 | BT05/006, BT05/S06, BT08/007 +122 |
| 0x5d | mirrored | not the same name as this card |  | 90 | 7 | 1 | BT03/003, BT03/015, BT03/029 +87 |
| 0x18 | mirrored | opponent's (the opponent chooses) |  | 43 | 7 | 1 | BT01/035, BT01/069, BT01/070 +40 |
| 0xf1 | mirrored | mod engine: the zones only if your vanguard has a clan icon (vgdd2_engine.c zonehigh_hook) |  | 23 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +17 |
| 0x2c | mirrored | your unit(s) in the current battle (global battle list) |  | 75 | 5 | 0 | BT14/004, BT14/063, BT14/S04 +71 |
| 0x96 | mirrored | face down (q+0x603; the ride deck) + the row's grade compare |  | 64 | 5 | 0 | D-PR/1134, D-PR/1135, D-PR/1152 +61 |
| 0x2e | mirrored | the same name as your vanguard |  | 22 | 5 | 0 | D-BT04/083, D-BT07/004, D-BT07/013 +19 |
| 0x36 | mirrored | front row, other than this card (q+0x604 + q+0x61d) |  | 10 | 5 | 0 | D-LBT02/051, D-LBT03/060, D-SS05/008 +7 |
| 0x8 | mirrored | back row |  | 75 | 4 | 0 | D-BT02/119, D-BT03/102, D-BT03/111 +68 |
| 0x32 | mirrored | other "Friends" (q+0x61d + q+0x614 status 0x3e GetFriend) |  | 23 | 4 | 0 | D-LBT02/004, D-LBT02/016, D-LBT02/020 +20 |
| 0x5b | mirrored | a card that was in the ride deck (q+0x62e) |  | 31 | 3 | 0 | D-BT09/097, D-BT12/003, D-BT12/006 +28 |
| 0x4a | mirrored | no Sentinel + grade compare |  | 18 | 3 | 0 | D-BT07/055, D-PR/1362, DZ-BT01/003 +15 |
| 0x78 | mirrored | both players' front row (zone_low kind 120) |  | 10 | 3 | 0 | D-PR/1062, DZ-BT01/001, DZ-BT01/FFR01 +7 |
| 0x22 | mirrored | in the column of the card chosen in select 0 |  | 22 | 2 | 0 | D-BT02/098, D-BT09/005, D-BT09/DSR01 +19 |
| 0x38 | mirrored | back row + grade compare |  | 16 | 2 | 0 | D-BT06/014, D-BT06/FFR14, D-BT07/084 +13 |
| 0x37 | mirrored | back row center |  | 15 | 2 | 0 | D-LBT02/003, D-LBT02/SP03, D-LBT03/026 +12 |
| 0x39 | mirrored | back row {STAND} (q+0x605 + q+0x5fe) |  | 13 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +10 |
| 0x1f | mirrored | the same name as the LAST card chosen in select 0 |  | 41 | 1 | 0 | BT07/017, BT07/S12, BT09/010 +37 |
| 0x12 | mirrored | the opponent's, in this unit's column (q+0x61f) |  | 21 | 1 | 0 | D-BT02/061, D-BT03/074, D-BT04/052 +18 |
| 0x15 | mirrored | both players' (zone_low kind 21: player word 2) |  | 21 | 1 | 0 | DZ-BT04/059, DZ-BT04/060, DZ-BT04/FR37 +15 |
| 0x90 | mirrored | face up with the same name as this card (q+0x602 + q+0x62c) |  | 21 | 1 | 0 | DZ-BT02/012, DZ-BT02/FFR12, DZ-BT02/SR24 +15 |
| 0x10 | mirrored | opponent's back row |  | 20 | 1 | 1 | BT12/005, BT12/S05, D-BT04/096 +17 |
| 0x6d | mirrored | the opponent's, face up |  | 17 | 1 | 0 | BT07/026, BT07/049, D-BT11/017 +14 |
| 0x40 | mirrored | in the {i:29} state (card_state_29) |  | 10 | 1 | 0 | D-BT06/001, D-BT06/FFR01, D-BT07/DSR01 +7 |
| 0x46 | mirrored | a different name from your vanguard |  | 3 | 1 | 0 | D-BT07/004, D-BT07/FFR04, D-PR/1214 |
| 0x3d | mirrored | no Sentinel |  | 60 | 0 | 0 | D-BT11/065, D-PR/1034, D-PR/1268 +57 |
| 0x53 | mirrored | only one clan (q+0x62b) |  | 34 | 0 | 0 | D-BT08/046, D-BT08/FR25, D-BT11/030 +29 |
| 0x58 | mirrored | without keyword 17 + grade compare (q+0x62d) |  | 25 | 0 | 0 | D-BT09/017, D-BT09/FR01, D-BT11/080 +22 |
| 0x42 | mirrored | a different card name from your vanguard (query_add_same_name mode 3) + the grade criterion |  | 23 | 0 | 0 | D-LBT03/046, D-LBT03/FR24, DZ-BT05/003 +20 |
| 0x93 | mirrored | the opponent's unit(s) in the current battle (global battle list) |  | 18 | 0 | 0 | BT08/046, BT08/050, BT13/008 +15 |
| 0x9b | mirrored | with the persona ride icon (q+0x62a) and face down (q+0x603: the ride deck) |  | 18 | 0 | 0 | DZ-BT07/002, DZ-BT07/005, DZ-BT07/008 +15 |
| 0x64 | mirrored | your locked cards on the field (q+0x633, 0x1400b7d49) |  | 17 | 0 | 0 | BT14/003, BT14/S03, BT15/003 +14 |
| 0x1e | mirrored | in the {i:23} state (card_state_23) |  | 13 | 0 | 0 | D-BT01/001, D-BT01/056, D-BT01/SP01 +10 |
| 0x5c | mirrored | a different name from this card (q+0x62f) + the grade criterion |  | 13 | 0 | 0 | D-BT09/033, D-BT09/FR33, D-LBT04/019 +7 |
| 0x65 | mirrored | opponent's locked cards (exe 0x1400b7d59) |  | 12 | 0 | 1 | BT12/005, BT12/033, BT12/065 +7 |
| 0x4 | mirrored | {REST} |  | 11 | 0 | 0 | BT11/093, BT11/096, BT11/098 +8 |
| 0x3f | mirrored | in the chosen column, the other player's (zone_low kind 63: q+0x61f + sub_140126e60) |  | 9 | 0 | 0 | D-BT06/002, D-BT06/FFR02, D-BT10/040 +6 |
| 0x7b | mirrored | front-left |  | 6 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT09/026 +3 |
| 0x7c | mirrored | front-right |  | 6 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT09/026 +3 |
| 0x66 | mirrored | any player's locked cards (exe 0x1400b7d71) |  | 4 | 0 | 0 | D-SS04/017, D-SS04/018, DZ-BT06/FFR18 +1 |
| 0x2a | mirrored | grade <= your vanguard's + 1 |  | 1 | 0 | 0 | D-BT04/068 |
| 0xf6 | mirrored | mod engine: the same name as the FIRST card chosen in select 0, two or more chosen (namesel.c) |  | 1 | 0 | 0 | BT14/019 |

## Filter types (low half; high half 2 = OR with the next pair)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 6 | inferred | order category V (criterion 0xC: an order whose live card +8 is V; type -> category table from the cards) |  | 560 | 22 | 0 | D-BT01/084, D-BT01/SP32, D-BT02/039 +463 |
| 12 | missing |  |  | 1 | 2 | 0 | D-LBT02/056 |
| 32 | missing |  |  | 11 | 1 | 0 | D-PR/1273, D-PR/1274, D-SS05/011 +8 |
| 100 | missing |  |  | 8 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +1 |
| 170 | missing |  |  | 6 | 0 | 0 | DZ-LBT02/017, DZ-LBT02/FFR16, DZ-LBT02/SR16 |
| 122 | missing |  |  | 4 | 0 | 0 | DZ-BT11/013, DZ-BT11/FFR13, DZ-BT11/SEC05 +1 |
| 140 | missing |  |  | 3 | 0 | 0 | DZ-BT10/027, DZ-BT10/FR17, DZ-BT10/SR18 |
| 105 | missing |  |  | 1 | 0 | 0 | DZ-BT09/083 |
| 114 | missing |  |  | 1 | 0 | 0 | DZ-BT11/105 |
| 1 | mirrored | same name as card id |  | 1860 | 96 | 17 | BT01/003, BT01/005, BT01/010 +1454 |
| 2 | mirrored | name part |  | 3923 | 87 | 8 | BT05/003, BT05/014, BT05/015 +2993 |
| 10 | mirrored | unit / order card |  | 446 | 54 | 0 | BT07/004, BT07/S04, BT11/060 +434 |
| 4 | mirrored | normal / trigger / token unit |  | 325 | 27 | 0 | BT06/080, BT08/004, BT08/S04 +314 |
| 8 | mirrored | has keyword |  | 267 | 24 | 1 | BT10/045, BT10/047, BT10/050 +246 |
| 5 | mirrored | order type |  | 268 | 17 | 0 | D-BT01/018, D-BT01/041, D-BT01/050 +248 |
| 3 | mirrored | different name |  | 128 | 9 | 1 | BT06/026, BT07/059, BT08/027 +125 |
| 19 | mirrored | grade <= |  | 75 | 9 | 1 | BT06/019, BT07/004, BT07/S04 +72 |
| 17 | mirrored | trigger type |  | 67 | 6 | 0 | D-BT09/004, D-BT09/016, D-BT09/021 +59 |
| 18 | mirrored | grade >= |  | 209 | 5 | 1 | BT06/054, BT06/072, BT06/085 +197 |
| 13 | mirrored | nation |  | 17 | 5 | 0 | D-PR/328, D-PR/498, D-PR/631 +14 |
| 7 | mirrored | race V (criterion 7: master +0x30 / +0x34 / +0x38) |  | 298 | 3 | 2 | BT02/029, D-BT06/001, D-BT06/002 +226 |
| 22 | mirrored | grade == |  | 172 | 3 | 0 | BT09/089, BT09/093, BT10/043 +159 |
| 15 | mirrored | without the name part |  | 13 | 3 | 0 | BT13/003, BT13/004, BT13/S03 +10 |
| 16 | mirrored | clan (only) |  | 1577 | 1 | 23 | BT01/001, BT01/002, BT01/003 +1413 |
| 27 | mirrored | power <= |  | 3 | 0 | 0 | BT08/023, D-PR/1362, DZ-BT09/101 |
| 26 | mirrored | power >= |  | 1 | 0 | 0 | D-LBT04/067 |
| 130 | mirrored | mod engine: not the attacker or its booster |  | 1 | 0 | 0 | BT12/009 |

## Select number modes (low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 22 | inferred | put a marker on a circle |  | 43 | 2 | 0 | D-BT09/003, D-BT09/006, D-BT09/009 +40 |
| 36 | missing |  |  | 6 | 2 | 0 | D-BT13/059, D-BT13/084, D-BT13/093 +3 |
| 10 | missing |  |  | 2 | 2 | 0 | D-BT04/007, D-BT04/SP07 |
| 44 | missing |  |  | 8 | 1 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 +5 |
| 8 | missing |  |  | 4 | 1 | 0 | D-BT03/004, D-BT03/SP04, D-LBT02/008 +1 |
| 29 | missing |  |  | 2 | 1 | 0 | D-BT12/018, D-BT12/FR03 |
| 30 | missing |  |  | 2 | 1 | 0 | D-BT12/020, D-BT12/FR08 |
| 34 | inferred | call up to N with a grade sum limit |  | 9 | 0 | 0 | BT15/007, BT15/S07, D-BT13/011 +6 |
| 23 | missing |  |  | 7 | 0 | 0 | D-BT09/044, D-BT09/FR16, D-PR/1000 +4 |
| 6 | missing |  |  | 6 | 0 | 0 | D-BT02/002, D-BT02/SP02, DZ-BT07/001 +3 |
| 19 | missing |  |  | 6 | 0 | 0 | D-LBT03/006, D-LBT03/090, D-LBT03/FFR06 +3 |
| 24 | missing |  |  | 6 | 0 | 0 | D-BT10/010, D-BT10/087, D-BT10/FFR10 +3 |
| 18 | missing |  |  | 3 | 0 | 0 | D-LBT03/003, D-LBT03/FFR03, D-LBT03/LSR03 |
| 43 | missing |  |  | 3 | 0 | 1 | BT08/100, BT09/097, BT09/100 |
| 11 | missing |  |  | 2 | 0 | 0 | D-LBT01/019, D-LBT01/SP19 |
| 14 | missing |  |  | 2 | 0 | 0 | D-LBT01/015, D-LBT01/SP15 |
| 16 | missing |  |  | 2 | 0 | 0 | D-BT06/009, D-BT06/FFR09 |
| 26 | missing |  |  | 2 | 0 | 0 | D-BT10/001, D-BT10/FFR01 |
| 35 | missing |  |  | 2 | 0 | 0 | D-BT13/026, D-BT13/FR18 |
| 40 | missing |  |  | 2 | 0 | 0 | D-SS05/021, D-SS05/026 |
| 25 | missing |  |  | 1 | 0 | 0 | D-SS04/006 |
| 42 | missing |  |  | 1 | 0 | 0 | BT06/021 |
| 1 | mirrored | choose N (chooser 256: up to N) |  | 4938 | 113 | 23 | BT01/002, BT01/008, BT01/010 +4418 |
| 2 | mirrored | choose and call to a circle |  | 1798 | 106 | 21 | BT01/001, BT01/003, BT01/016 +1725 |
| 4 | mirrored | choice between options |  | 354 | 41 | 1 | BT01/007, BT01/S06, BT03/013 +343 |
| 5 | mirrored | all of them |  | 163 | 24 | 1 | BT03/007, BT03/036, BT03/038 +160 |
| 12 | mirrored | ride from a zone |  | 141 | 10 | 1 | BT06/028, BT06/035, BT06/065 +120 |
| 32 | mirrored | you may (yes/no) |  | 89 | 10 | 5 | BT02/007, BT02/055, BT02/068 +86 |
| 27 | mirrored | choose N with different card names (request kind 0xf, flag +0x289) |  | 44 | 9 | 0 | D-BT11/007, D-BT11/046, D-BT11/FFR07 +41 |
| 17 | mirrored | call (kind 0x10, flag +0x291) |  | 12 | 7 | 0 | D-BT05/007, D-BT05/SP07, D-BT06/001 +9 |
| 37 | mirrored | call (kind 0x10) |  | 1 | 7 | 0 | D-SS05/003 |
| 0 | mirrored | an overDress / XoverDress target definition (keyword 2 / 12 rows; no prompt, Game.dress_moves) |  | 34 | 3 | 0 | D-BT01/001, D-BT01/011, D-BT01/SP01 +31 |
| 31 | mirrored | call (kind 0x10) |  | 26 | 3 | 0 | D-BT11/047, D-BT11/077, D-BT11/FR24 +23 |
| 3 | mirrored | choose a column (request kind 0x13 + flag 0x281) |  | 31 | 2 | 0 | D-BT02/098, D-BT06/002, D-BT06/FFR02 +28 |
| 39 | mirrored | call (kind 0x10, flags +0x288 total grade, +0x28f, +0x284) |  | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 9 | mirrored | call (request kind 0x10) |  | 2 | 2 | 0 | D-SS02/005, D-SS02/SP05 |
| 7 | mirrored | choose one of your open RCs |  | 27 | 1 | 0 | BT14/037, BT14/090, D-BT02/057 +24 |
| 21 | mirrored | choose N RCs (request kind 0x1e + flag 0x281; zone low 0xe: the opponent's) |  | 13 | 1 | 0 | D-BT08/001, D-BT08/035, D-BT08/061 +10 |
| 33 | mirrored | N or more with different card names (XoverDress rows; `per` = the minimum) |  | 7 | 1 | 0 | D-BT13/001, D-BT13/FFR01, D-BT13/SEC01 +4 |
| 45 | mirrored | call (kind 0x10) |  | 5 | 1 | 0 | DZ-BT07/016, DZ-BT07/DSR01, DZ-BT07/FFR16 +2 |
| 38 | mirrored | call (kind 0x10) |  | 3 | 1 | 0 | DZ-BT01/015, DZ-BT01/FFR15, DZ-BT01/SR31 |
| 20 | mirrored | choose and call N with different grades (request 0x10 + flag 0x28f) |  | 11 | 0 | 0 | BT07/004, BT07/S04, D-BT08/003 +8 |
| 15 | mirrored | choose N with the same card name (request 0xf + flag 0x28c) |  | 10 | 0 | 0 | D-BT08/023, D-BT08/FR15, D-LBT01/040 +7 |
| 41 | mirrored | N at random |  | 5 | 0 | 0 | BT05/019, BT13/053, EB07/009 +2 |
| 28 | mirrored | call (kind 0x10) |  | 2 | 0 | 0 | D-BT12/008, D-BT12/FFR08 |
| 46 | mirrored | call (kind 0x10, flags +0x288 +0x289 +0x284 +0x285) |  | 1 | 0 | 0 | DZ-SS10/019 |

## Effect durations

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x80000 | inferred | during your turn (CONT) |  | 739 | 73 | 8 | BT01/001, BT01/039, BT01/S01 +711 |
| 0xd0000 | missing |  |  | 4 | 2 | 0 | D-BT04/064, D-LBT03/011, D-LBT03/FFR11 +1 |
| 0x30000 | missing |  |  | 2 | 2 | 0 | D-BT01/084, D-BT01/SP32 |
| 7 | missing |  |  | 4 | 1 | 0 | DZ-BT04/002, DZ-BT04/FFR02, DZ-BT04/SEC01 +1 |
| 0x130000 | missing |  |  | 1 | 1 | 0 | D-BT12/064 |
| 6 | inferred | during that ride phase (only ride-phase rows: ends with the turn here) |  | 11 | 0 | 0 | BT03/007, BT03/036, BT03/038 +8 |
| 0xf0000 | missing |  |  | 3 | 0 | 0 | D-BT07/049, D-BT07/FR34, D-BT12/093 |
| 0x150000 | missing |  |  | 3 | 0 | 0 | DZ-BT04/021, DZ-BT04/FR03, DZ-BT04/SR06 |
| 0x160000 | missing |  |  | 3 | 0 | 0 | DZ-BT06/029, DZ-BT06/FR14, DZ-BT06/SR17 |
| 0x170000 | missing |  |  | 3 | 0 | 0 | DZ-BT06/029, DZ-BT06/FR14, DZ-BT06/SR17 |
| 5 | missing |  |  | 2 | 0 | 0 | D-BT06/045, D-BT06/FR19 |
| 0xb0000 | missing |  |  | 2 | 0 | 0 | D-BT02/001, D-BT02/SP01 |
| 0xe0000 | missing |  |  | 2 | 0 | 0 | D-BT06/052, D-BT06/FR32 |
| 0x100000 | missing |  |  | 2 | 0 | 0 | D-BT08/092, D-BT09/093 |
| 0x120000 | missing |  |  | 2 | 0 | 0 | D-BT10/016, D-BT10/FR01 |
| 0x140000 | missing |  |  | 2 | 0 | 0 | D-BT12/001, D-BT12/FFR01 |
| 0x40000 | missing |  |  | 1 | 0 | 0 | D-BT02/063 |
| 0xc0000 | missing |  |  | 1 | 0 | 0 | D-BT03/110 |
| 0x110000 | missing |  |  | 1 | 0 | 0 | D-BT09/062 |
| 0 | mirrored | permanent (CONT) / one-shot |  | 10517 | 113 | 23 | BT01/001, BT01/002, BT01/003 +6932 |
| 1 | mirrored | until end of turn |  | 3322 | 113 | 20 | BT01/004, BT01/005, BT01/009 +2989 |
| 2 | mirrored | until end of that battle |  | 2249 | 112 | 23 | BT01/011, BT01/015, BT01/018 +2183 |
| 3 | mirrored | until end of this fight (D-BT13/014: the {i:35} state 'until end of this fight') |  | 50 | 29 | 0 | BT06/015, BT06/S11, D-BT01/016 +41 |
| 0x60000 | mirrored | during the battle this unit boosted (CONT; duration_active case 6 -> sub_14031a0a0) |  | 45 | 18 | 0 | D-BT02/090, D-BT05/033, D-BT05/SP39 +42 |
| 4 | mirrored | until end of the opponent's next turn |  | 102 | 14 | 1 | BT01/039, BT01/079, BT02/076 +94 |
| 0x10000 | mirrored | during the battle this unit attacks (CONT) |  | 30 | 8 | 0 | BT02/017, D-BT03/075, D-BT10/007 +27 |
| 0x70000 | mirrored | during the battle this unit is boosted (CONT; duration_active case 7 -> sub_14031a160) |  | 7 | 5 | 0 | D-LBT01/LSP02, D-LTD01/002, D-LTD01/SP02 +4 |
| 0x20000 | mirrored | during the battle this unit attacked (CONT; duration_active case 2 -> 0x140319fe0) |  | 42 | 4 | 0 | D-BT01/083, D-BT03/086, D-BT04/058 +39 |
| 0x50000 | mirrored | during the battle this unit boosted a vanguard (CONT; case 5) |  | 2 | 2 | 0 | D-BT02/079, D-TD01/003 |
| 0xa0000 | mirrored | during your opponent's turn, not in the end phase (CONT; duration_active case 10) |  | 5 | 1 | 0 | D-LBT01/078, D-LBT02/028, DZ-BT10/037 +2 |

## Hard-coded cards (text paragraphs > ability rows)

| card | name | vgsim |
|---|---|---|
| BT01/006 | CEO Amaterasu | missing |
| BT01/S05 | CEO Amaterasu | missing |
| D-BT02/024 | Regurgitation from the Underworld | missing |
| D-BT02/SP24 | Regurgitation from the Underworld | missing |
| D-BT04/035 | Sealed Blaze Gun, Chandra | missing |
| D-BT04/118 | Wails Melt in the Sound of Rain | missing |
| D-BT04/SP40 | Sealed Blaze Sword, Prithivih | missing |
| D-BT04/SP42 | Sealed Blaze Gun, Chandra | missing |
| D-BT08/049 | Wisdom of Beginning That Cleared The World | missing |
| D-BT08/FR28 | Wisdom of Beginning That Cleared The World | missing |
| D-BT11/009 | Lady Fencer of Bipolar Nebula | missing |
| D-BT11/010 | Epee De Justice, Thegrea | missing |
| D-BT11/013 | Mythiarq, Luruthzul | missing |
| D-BT11/015 | Hallucinatory Morpho | missing |
| D-BT11/022 | Jovial Juggler | missing |
| D-BT11/027 | Bustling Mechanic, Rodney | missing |
| D-BT11/FFR09 | Lady Fencer of Bipolar Nebula | missing |
| D-BT11/FFR10 | Epee De Justice, Thegrea | missing |
| D-BT11/FFR13 | Mythiarq, Luruthzul | missing |
| D-BT11/FFR15 | Hallucinatory Morpho | missing |
| D-BT11/FR11 | Jovial Juggler | missing |
| D-BT11/FR20 | Bustling Mechanic, Rodney | missing |
| D-BT11/SECV2 | Mythiarq, Luruthzul | missing |
| D-BT13/002 | Pealing Dragon, Bliorvis | missing |
| D-BT13/004 | Demonic Jewel True Dragon, Drajeweled Ignis | missing |
| D-BT13/005 | Soul Funeral Dragon, Noctursio | missing |
| D-BT13/007 | Macrocosmic Dragon, Marstoge | missing |
| D-BT13/010 | Sword Light Dragon, Skylizen | missing |
| D-BT13/013 | Sea Strike Dragon, Enlargulv | missing |
| D-BT13/FFR02 | Pealing Dragon, Bliorvis | missing |
| D-BT13/FFR04 | Demonic Jewel True Dragon, Drajeweled Ignis | missing |
| D-BT13/FFR05 | Soul Funeral Dragon, Noctursio | missing |
| D-BT13/FFR07 | Macrocosmic Dragon, Marstoge | missing |
| D-BT13/FFR10 | Sword Light Dragon, Skylizen | missing |
| D-BT13/FFR13 | Sea Strike Dragon, Enlargulv | missing |
| D-LBT04/001 | Enduring Beauty, Herminia | missing |
| D-LBT04/003 | Colored Bop Dragon, Walbrigia | missing |
| D-LBT04/008 | Full Moon Magic, Fortia | missing |
| D-LBT04/025 | Rose of Exaltation, Custodia | missing |
| D-LBT04/091 | Trick & Treat! | missing |
| D-LBT04/092 | Trick & Treat! | missing |
| D-LBT04/FFR01 | Enduring Beauty, Herminia | missing |
| D-LBT04/FFR03 | Colored Bop Dragon, Walbrigia | missing |
| D-LBT04/FFR08 | Full Moon Magic, Fortia | missing |
| D-LBT04/FR08 | Rose of Exaltation, Custodia | missing |
| D-LBT04/LSR01 | Enduring Beauty, Herminia | missing |
| D-LBT04/LSR04 | Full Moon Magic, Fortia | missing |
| D-PR/1083 | Megacolony Battler+ "Type.N" | missing |
| D-PR/1084 | Megacolony Battler+ "Type.N" | missing |
| D-PR/1085 | Earnescorrect Follower, Ortiimo | missing |
| D-PR/1086 | Earnescorrect Follower, Ortiimo | missing |
| D-PR/1199 | Energy Generator | missing |
| D-PR/1200 | Energy Generator | missing |
| D-PR/1210 | Energy Generator | missing |
| D-PR/1211 | Energy Generator | missing |
| D-PR/1239 | Knight of Starry Skies, Zero | missing |
| D-PR/1246 | Energy Generator | missing |
| D-PR/1253 | Crushing Dragon, Spinoassaulter | missing |
| D-PR/1279 | Trick & Treat! | missing |
| D-PR/1280 | Trick & Treat! | missing |
| D-PR/1496 | Energy Generator | missing |
| D-PR/338 | Fierce Bullet of Dust Storm, Nawfal | missing |
| D-PR/354 | Light that Shines on Solitude | missing |
| D-PR/688 | Knight of Evil Slash, Meyrig | missing |
| D-PR/799 | Flush Blush, Froselia | missing |
| D-PR/876 | Hulappoi Lilikkoi | missing |
| D-PR/903 | Blazing Warcry | missing |
| D-SD05/015 | Galaxy Central Prison, Galactolus | missing |
| D-SD06/014 | Sealed Blaze Sword, Prithivih | missing |
| D-SS05/010 | Holy Egg Festival Praxis Committee Chief, Clarissa | missing |
| D-SS05/019 | Clear Stream, Marilou | missing |
| D-SS05/FFR06 | Holy Egg Festival Praxis Committee Chief, Clarissa | missing |
| D-SS09/017 | Evil-eye Hades Emperor, Shiranui "Mukuro" | missing |
| DZ-BT01/005 | Steam Gunner, Tizkar | missing |
| DZ-BT01/008 | Bullet of Creation, Pansmermia | missing |
| DZ-BT01/011 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/014 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/016 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/045 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/052 | Dragritter, Yumna | missing |
| DZ-BT01/053 | Stealth Dragon, Kudenmusubi | missing |
| DZ-BT01/075 | Crushing Dragon, Spinoassaulter | missing |
| DZ-BT01/076 | Roaring Thunder Beast, Kitenraiz | missing |
| DZ-BT01/078 | Stealth Rogue of Sword Throwing, Kageichi | missing |
| DZ-BT01/080 | Roaring Flame Beast, Karaleor | missing |
| DZ-BT01/083 | Heated Blade, Ardart | missing |
| DZ-BT01/121 | Mercy Sylvan Horned Beast, Lattice | missing |
| DZ-BT01/FFR05 | Steam Gunner, Tizkar | missing |
| DZ-BT01/FFR08 | Bullet of Creation, Pansmermia | missing |
| DZ-BT01/FFR11 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/FFR14 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/FFR16 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/FR06 | Dragritter, Yumna | missing |
| DZ-BT01/FR07 | Stealth Dragon, Kudenmusubi | missing |
| DZ-BT01/FR35 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/SEC04 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/SR09 | Steam Gunner, Tizkar | missing |
| DZ-BT01/SR16 | Bullet of Creation, Pansmermia | missing |
| DZ-BT01/SR23 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/SR30 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/SR34 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/SR36 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT02/001 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/004 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/009 | Great Sickle of White Flash, Baldareid | missing |
| DZ-BT02/017 | Loving Pink, Francette | missing |
| DZ-BT02/054 | Nova Grapple Arena: Urban City | missing |
| DZ-BT02/069 | Shooting Star, Vyrgilla | missing |
| DZ-BT02/110 | Abyss Fishing | missing |
| DZ-BT02/FFR01 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/FFR04 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/FFR09 | Great Sickle of White Flash, Baldareid | missing |
| DZ-BT02/FFR17 | Loving Pink, Francette | missing |
| DZ-BT02/FR24 | Nova Grapple Arena: Urban City | missing |
| DZ-BT02/SEC01 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/SR01 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/SR08 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/SR17 | Great Sickle of White Flash, Baldareid | missing |
| DZ-BT02/SR37 | Loving Pink, Francette | missing |
| DZ-BT03/002 | Fiery Immolation Dragon, Kotihblaze | missing |
| DZ-BT03/013 | Poison Knight of Silence Undercover, Mordalion | missing |
| DZ-BT03/107 | Dimensional Robo, Daibattles | missing |
| DZ-BT03/FFR02 | Fiery Immolation Dragon, Kotihblaze | missing |
| DZ-BT03/FFR13 | Poison Knight of Silence Undercover, Mordalion | missing |
| DZ-BT03/SEC06 | Poison Knight of Silence Undercover, Mordalion | missing |
| DZ-BT03/SECV01 | Fiery Immolation Dragon, Kotihblaze | missing |
| DZ-BT03/SR02 | Fiery Immolation Dragon, Kotihblaze | missing |
| DZ-BT03/SR26 | Poison Knight of Silence Undercover, Mordalion | missing |
| DZ-BT04/004 | Providence Disorder, Baromagnes | missing |
| DZ-BT04/013 | Destined One of Infinity, Levidras | missing |
| DZ-BT04/014 | Onfall Anotogaster | missing |
| DZ-BT04/018 | Moderate Mint, Rochelle | missing |
| DZ-BT04/DSR01 | Destined One of Infinity, Levidras | missing |
| DZ-BT04/FFR04 | Providence Disorder, Baromagnes | missing |
| DZ-BT04/FFR13 | Destined One of Infinity, Levidras | missing |
| DZ-BT04/FFR14 | Onfall Anotogaster | missing |
| DZ-BT04/FFR18 | Moderate Mint, Rochelle | missing |
| DZ-BT04/SEC04 | Destined One of Infinity, Levidras | missing |
| DZ-BT04/SR08 | Providence Disorder, Baromagnes | missing |
| DZ-BT04/SR29 | Destined One of Infinity, Levidras | missing |
| DZ-BT04/SR30 | Onfall Anotogaster | missing |
| DZ-BT04/SR38 | Moderate Mint, Rochelle | missing |
| DZ-BT04/T02 | SYSTEM CODE: X-ceed | missing |
| DZ-BT05/005 | Destined One of Time, Liael=Odium | missing |
| DZ-BT05/010 | Fated King of Miracles, Rezael Vita | missing |
| DZ-BT05/014 | Destined King of Infinity, Levidras Empireo | missing |
| DZ-BT05/036 | Giant Sea Dragon, Boatpelagic Dragon | missing |
| DZ-BT05/055 | Nova Grapple Arena: Permafrost | missing |
| DZ-BT05/061 | Murky Barbellater | missing |
| DZ-BT05/FFR05 | Destined One of Time, Liael=Odium | missing |
| DZ-BT05/FFR10 | Fated King of Miracles, Rezael Vita | missing |
| DZ-BT05/FFR14 | Destined King of Infinity, Levidras Empireo | missing |
| DZ-BT05/FR24 | Nova Grapple Arena: Permafrost | missing |
| DZ-BT05/FR33 | Giant Sea Dragon, Boatpelagic Dragon | missing |
| DZ-BT05/FR38 | Murky Barbellater | missing |
| DZ-BT05/SEC02 | Destined One of Time, Liael=Odium | missing |
| DZ-BT05/SEC03 | Fated King of Miracles, Rezael Vita | missing |
| DZ-BT05/SEC05 | Destined King of Infinity, Levidras Empireo | missing |
| DZ-BT05/SR09 | Destined One of Time, Liael=Odium | missing |
| DZ-BT05/SR22 | Fated King of Miracles, Rezael Vita | missing |
| DZ-BT05/SR30 | Destined King of Infinity, Levidras Empireo | missing |
| DZ-BT05/SR33 | Giant Sea Dragon, Boatpelagic Dragon | missing |
| DZ-BT06/018 | Blue Storm Supreme Dragon, Glory Maelstrom | missing |
| DZ-BT06/FFR13 | Blue Storm Supreme Dragon, Glory Maelstrom | missing |
| DZ-BT06/SEC07 | Blue Storm Supreme Dragon, Glory Maelstrom | missing |
| DZ-BT06/SR03 | Pealing Dragon, Bliorvis | missing |
| DZ-BT06/SR11 | Soul Funeral Dragon, Noctursio | missing |
| DZ-BT06/SR19 | Macrocosmic Dragon, Marstoge | missing |
| DZ-BT06/SR26 | Sword Light Dragon, Skylizen | missing |
| DZ-BT06/SR34 | Sea Strike Dragon, Enlargulv | missing |
| DZ-BT06/SR36 | Blue Storm Supreme Dragon, Glory Maelstrom | missing |
| DZ-BT07/009 | The First Mythisch, "Wolfszahn" Roztnir | missing |
| DZ-BT07/033 | Sealed Blaze Sword, Dyaava | missing |
| DZ-BT07/FFR09 | The First Mythisch, "Wolfszahn" Roztnir | missing |
| DZ-BT07/FR04 | Sealed Blaze Sword, Dyaava | missing |
| DZ-BT07/SEC04 | The First Mythisch, "Wolfszahn" Roztnir | missing |
| DZ-BT07/SR07 | Sealed Blaze Sword, Dyaava | missing |
| DZ-BT07/SR17 | The First Mythisch, "Wolfszahn" Roztnir | missing |
| DZ-BT08/004 | One Who Walks From Zero, Blangdmire Nexus | missing |
| DZ-BT08/014 | Veleno Famiglia, Agrigias | missing |
| DZ-BT08/015 | Honest Rendition, Sinceriete | missing |
| DZ-BT08/067 | Dragritter, Jumahs | missing |
| DZ-BT08/FFR04 | One Who Walks From Zero, Blangdmire Nexus | missing |
| DZ-BT08/FFR14 | Veleno Famiglia, Agrigias | missing |
| DZ-BT08/FFR15 | Honest Rendition, Sinceriete | missing |
| DZ-BT08/SEC02 | One Who Walks From Zero, Blangdmire Nexus | missing |
| DZ-BT08/SR08 | One Who Walks From Zero, Blangdmire Nexus | missing |
| DZ-BT08/SR30 | Veleno Famiglia, Agrigias | missing |
| DZ-BT08/SR31 | Honest Rendition, Sinceriete | missing |
| DZ-LBT01/005 | PhosphorescenceStream, Haseritt | missing |
| DZ-LBT01/009 | #Make_A_Wish!! Kyouka | missing |
| DZ-LBT01/010 | Rive Etoile, Luticia | missing |
| DZ-LBT01/019 | Summer Sky Locus, Senon | missing |
| DZ-LBT01/053 | With a Clear Heart, Irizel | missing |
| DZ-LBT01/FFR05 | PhosphorescenceStream, Haseritt | missing |
| DZ-LBT01/FFR09 | #Make_A_Wish!! Kyouka | missing |
| DZ-LBT01/FFR10 | Rive Etoile, Luticia | missing |
| DZ-LBT01/FFR18 | Summer Sky Locus, Senon | missing |
| DZ-LBT01/FR31 | With a Clear Heart, Irizel | missing |
| DZ-LBT01/LSR04 | PhosphorescenceStream, Haseritt | missing |
| DZ-LBT01/LSR06 | #Make_A_Wish!! Kyouka | missing |
| DZ-LBT01/LSR07 | Rive Etoile, Luticia | missing |
| DZ-LBT01/SR05 | PhosphorescenceStream, Haseritt | missing |
| DZ-LBT01/SR09 | #Make_A_Wish!! Kyouka | missing |
| DZ-LBT01/SR10 | Rive Etoile, Luticia | missing |
| DZ-LBT01/SR18 | Summer Sky Locus, Senon | missing |
| DZ-LBT02/013 | Loving Pink, Francette | missing |
| DZ-SD01/001 | Roaring Thunder Dragon, Triumph Dragon | missing |
| DZ-SD01/005 | Energy Generator | missing |
| DZ-SS01/001 | Spiritual King of Brightsky, Meridzanblia | missing |
| DZ-SS01/004 | Elementaria Sanctitude | missing |
| DZ-SS01/012 | Dark Bond Abyss, Surga&Dargage | missing |
| DZ-SS01/013 | Gallant Mechanical Agility, Valtrossa&Liel | missing |
| DZ-SS01/015 | Flame Leaf Chaotic Dance, Hakusui&Remred | hand-written |
| DZ-SS01/FFR15 | Dark Bond Abyss, Surga&Dargage | missing |
| DZ-SS01/FFR16 | Gallant Mechanical Agility, Valtrossa&Liel | missing |
| DZ-SS01/FFR18 | Flame Leaf Chaotic Dance, Hakusui&Remred | hand-written |
| DZ-SS07/011 | Flare Cosmor | missing |
| DZ-SS11/012 | King of Knights, Alfred | missing |
| DZ-SS11/020 | Wrought Iron Knight, Shabaan | missing |
| DZ-SS11/024 | Cinnabarine Blade of the Forefront, Wienappro | missing |
| DZ-SS11/027 | Knight of Exigency, Ynwnyl | missing |
| DZ-SS11/FFR10 | King of Knights, Alfred | missing |
| EB05/001 | CEO Amaterasu | missing |
| EB05/S01 | CEO Amaterasu | missing |
