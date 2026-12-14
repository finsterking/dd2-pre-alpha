# vgsim inventory (2026-12-07 19:37)

Every code used by any loaded ability row (retail, the author's sets, our mods) and whether vgsim mirrors it.
Built by `python -E -X utf8 -m vgsim inventory`. Order: most standard CPU decks first, then most rows.

## Summary

| | mirrored | inferred | missing |
|---|---|---|---|
| Ability kinds (header +0x08) | 7 | 0 | 0 |
| Keywords (header +0x18) | 59 | 0 | 7 |
| Trigger events (triggers[].event, low half) | 446 | 11 | 63 |
| Condition kinds | 353 | 7 | 64 |
| Cost types (cost low half) | 34 | 5 | 8 |
| Effect actions | 343 | 41 | 120 |
| Selector zones, high half (what is searched) | 105 | 14 | 20 |
| Selector zones, low half (qualifier) | 142 | 4 | 31 |
| Filter types (low half; high half 2 = OR with the next pair) | 47 | 1 | 9 |
| Select number modes (low half) | 32 | 2 | 12 |
| Effect durations | 15 | 4 | 11 |

- rows all: 23006 / 23842 ability rows fully covered (96.5%)
- rows std CPU: 1537 / 1540 ability rows fully covered (99.8%)
- rows vin CPU: 415 / 416 ability rows fully covered (99.8%)
- hard-coded cards without a hand-written version: 172 of 227

## Ability kinds (header +0x08)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 2 | mirrored | AUTO |  | 13025 | 117 | 28 | BT01/002, BT01/003, BT01/007 +10162 |
| 1 | mirrored | CONT |  | 4499 | 117 | 28 | BT01/001, BT01/004, BT01/008 +3816 |
| 5 | mirrored | trigger text (over trigger) |  | 36 | 101 | 0 | D-BT01/013, D-BT01/016, D-BT01/019 +33 |
| 3 | mirrored | ACT |  | 2403 | 88 | 25 | BT01/001, BT01/003, BT01/004 +2217 |
| 0 | mirrored | hidden row (given / delayed) |  | 2671 | 78 | 16 | BT01/004, BT01/020, BT01/027 +2217 |
| 4 | mirrored | order |  | 560 | 75 | 0 | D-BT01/037, D-BT01/043, D-BT01/053 +557 |
| 8 | mirrored | stride skill (Stride Step): its cost row is paid, then the G unit strides (Game.stride) |  | 648 | 6 | 0 | D-SS03/017, D-SS03/018, D-SS04/017 +644 |

## Keywords (header +0x18)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 147 | missing |  |  | 65 | 0 | 0 | G-CB01/004, G-CB01/006, G-CB01/009 +62 |
| 146 | missing |  |  | 49 | 0 | 0 | G-CB03/001, G-CB03/005, G-CB03/006 +44 |
| 148 | missing |  |  | 49 | 0 | 0 | G-TB01/003, G-TB01/004, G-TB01/009 +46 |
| 149 | missing |  |  | 19 | 0 | 0 | G-TB01/002, G-TB01/005, G-TB01/006 +15 |
| 204 | missing |  |  | 18 | 0 | 0 | G-TB01/002, G-TB01/005, G-TB01/006 +15 |
| 70 | missing |  |  | 9 | 0 | 0 | G-TB02/014, G-TB02/016, G-TB02/020 +6 |
| 205 | missing |  |  | 2 | 0 | 0 | G-TB02/005, G-TB02/S02 |
| 1 | mirrored | Sentinel (deck-building marker) |  | 369 | 107 | 27 | BT01/011, BT01/015, BT01/019 +366 |
| 17 | mirrored | Regalis Piece: once per fight |  | 17 | 46 | 0 | D-BT08/033, D-PR/1014, D-PR/1015 +11 |
| 10 | mirrored | {i:27}-X gate: your vanguard is a {i:27} with X in its name |  | 90 | 22 | 0 | D-BT05/007, D-BT05/008, D-BT05/009 +85 |
| 20 | mirrored | {i:34}: once per fight (fighter +0x9a2c < 1) |  | 54 | 12 | 0 | D-PR/1058, D-PR/1062, DZ-BT01/001 +51 |
| 15 | mirrored | Generation Break 1: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 1 (0x140169670) |  | 1043 | 5 | 0 | D-SS03/006, D-SS03/010, D-SS04/007 +1016 |
| 9 | mirrored | Friend (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); filter 8 reads it) |  | 32 | 4 | 0 | D-LBT02/004, D-LBT02/007, D-LBT02/016 +29 |
| 22 | mirrored | Ritual N: grade 1 cards in your drop >= N (0x14016a1d0) |  | 44 | 3 | 0 | D-PR/1038, D-SS10/001, D-SS10/002 +41 |
| 19 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 28 | 3 | 0 | D-SS05/011, D-SS05/012, D-SS05/013 +25 |
| 23 | mirrored | Generation Break value + Ritual extra (active kind 2) |  | 17 | 3 | 0 | D-SS10/005, D-SS10/011, D-SS10/017 +14 |
| 16 | mirrored | Generation Break 2: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 2 (0x140169670) |  | 305 | 2 | 0 | D-SS03/001, D-SS03/005, D-SS03/017 +301 |
| 2 | mirrored | overDress {i:23}: the row's selects = the units it may stack on (Game.dress_moves); gate: never |  | 16 | 2 | 0 | D-BT01/001, D-BT01/011, D-BT01/SP01 +13 |
| 11 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 10 | 2 | 0 | D-BT06/010, D-BT06/DSR01, D-BT06/FFR10 +7 |
| 14 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 9 | 2 | 0 | D-BT07/042, D-BT07/073, D-BT07/074 +6 |
| 32 | mirrored | once per fight (fighter +0x9a30 < 1) |  | 6 | 2 | 0 | DZ-SS11/001, DZ-SS11/002, DZ-SS11/003 +3 |
| 33 | mirrored | gate: never (a definition row) |  | 6 | 2 | 0 | DZ-SS11/001, DZ-SS11/002, DZ-SS11/003 +3 |
| 4 | mirrored | Left Deity Arms (a marker row; Game.arm) |  | 5 | 2 | 0 | D-BT04/SP41, D-BT12/064, D-SD06/015 +2 |
| 7 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 5 | 2 | 0 | D-BT04/003, D-BT04/SP03, D-BT12/002 +2 |
| 3 | mirrored | Right Deity Arms (a marker row; Game.arm drops the Arms with the same keyword) |  | 3 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT12/040 |
| 8 | mirrored | Powerful (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 33 | 1 | 0 | D-LBT02/002, D-LBT02/008, D-LBT02/014 +30 |
| 5 | mirrored | gate: all face-up cards in your bind zone have odd grades (0x14016a2a0) |  | 31 | 1 | 0 | D-LBT01/002, D-LBT01/019, D-LBT01/032 +28 |
| 6 | mirrored | gate: all face-up cards in your bind zone have even grades (0x140168f60) |  | 28 | 1 | 0 | D-LBT01/002, D-LBT01/015, D-LBT01/034 +25 |
| 25 | mirrored | Overcharge (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 28 | 1 | 0 | D-PR/1143, D-PR/1269, D-PR/1270 +25 |
| 21 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 22 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +19 |
| 12 | mirrored | XoverDress {i:29}: one unit per select, all stacked (Game.dress_moves); gate: never |  | 18 | 1 | 0 | D-BT06/002, D-BT06/003, D-BT06/021 +15 |
| 18 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 7 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 +4 |
| 27 | mirrored | {i:40} (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 24 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 4 | 1 | 0 | D-PR/888, DZ-BT12/047, DZ-BT12/FR13 +1 |
| 26 | mirrored | Limit Break N gate |  | 480 | 0 | 8 | BT06/001, BT06/003, BT06/004 +410 |
| 31 | mirrored | Generation Break 3: face-up G units in the G zone (+ 1 for a G unit vanguard) >= 3 (0x140169670) |  | 96 | 0 | 0 | DZ-BT06/005, DZ-BT06/009, DZ-BT06/027 +93 |
| 57 | mirrored | Brave (Super mod keyword; the hand-size gate is the row's condition; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-FC03) |  | 53 | 0 | 0 | G-BT06/003, G-BT06/011, G-BT06/012 +47 |
| 30 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 45 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +30 |
| 28 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 41 | 0 | 0 | DZ-SS02/001, DZ-SS02/008, DZ-SS02/018 +33 |
| 29 | mirrored | Generation Break N: face-up G units in the G zone (+ 1 for a G unit vanguard) >= active value (0x140169670) |  | 41 | 0 | 0 | DZ-SS02/005, DZ-SS02/017, G-BT05/036 +37 |
| 52 | mirrored | Bloom (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-BT08) |  | 38 | 0 | 0 | G-BT06/010, G-BT06/022, G-BT06/043 +31 |
| 53 | mirrored | Blaze (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-BT07, 2026-11-19) |  | 32 | 0 | 0 | G-BT07/005, G-BT07/017, G-BT07/032 +29 |
| 54 | mirrored | blazing marker row (Super mod hidden row the Blaze AUTO grants; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 32 | 0 | 0 | G-BT07/005, G-BT07/017, G-BT07/032 +29 |
| 55 | mirrored | Darkness (Super mod keyword; the gate is the row's condition 1000; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 30 | 0 | 0 | G-BT07/038, G-BT07/091, G-BT07/093 +27 |
| 56 | mirrored | Rescue (Super mod keyword; kept by import_super KEEP_KEYWORDS; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 30 | 0 | 0 | G-BT07/003, G-BT07/011, G-BT07/012 +22 |
| 58 | mirrored | Burst (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 30 | 0 | 0 | G-BT07/007, G-BT07/S05, G-CHB02/002 +21 |
| 201 | mirrored | engorged marker row (import_super STATES: granted by action 88 until end of turn; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 29 | 0 | 0 | G-BT10/007, G-BT10/015, G-BT10/016 +26 |
| 59 | mirrored | Unite marker (Super mod keyword; filter 8 = 59 'a unit with the unite ability'; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 28 | 0 | 0 | G-BT07/001, G-BT07/004, G-BT07/027 +24 |
| 62 | mirrored | Engorge (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 27 | 0 | 0 | G-BT10/007, G-BT10/015, G-BT10/016 +24 |
| 61 | mirrored | Oracle (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 26 | 0 | 0 | G-BT05/056, G-BT12/028, G-BT12/053 +18 |
| 66 | mirrored | Success (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-TCB02) |  | 26 | 0 | 0 | G-CHB02/009, G-CHB02/020, G-CHB02/036 +23 |
| 69 | mirrored | Revelation (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-BT08) |  | 26 | 0 | 0 | G-BT08/001, G-BT08/028, G-BT08/029 +23 |
| 202 | mirrored | charging marker row (import_super STATES: the end-of-battle deck-bottom rule; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 26 | 0 | 0 | G-BT09/008, G-BT09/036, G-BT09/076 +23 |
| 203 | mirrored | successful marker row (Success, granted until end of turn; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-TCB02) |  | 26 | 0 | 0 | G-CHB02/009, G-CHB02/020, G-CHB02/036 +23 |
| 63 | mirrored | Charge (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 23 | 0 | 0 | G-BT09/036, G-BT09/076, G-BT09/077 +20 |
| 64 | mirrored | Thunderstrike (Super mod keyword; the gate is the row's bind-count condition; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-FC03) |  | 23 | 0 | 0 | G-BT05/064, G-BT05/066, G-BT09/001 +20 |
| 68 | mirrored | Shadowstitch (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-TCB02) |  | 21 | 0 | 0 | G-BT10/008, G-BT10/018, G-BT10/035 +16 |
| 40 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 20 | 0 | 0 | D-PR/1341, D-PR/1342, D-PR/1343 +17 |
| 67 | mirrored | Dark Device (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-TCB02) |  | 19 | 0 | 0 | G-EB02/023, G-EB02/028, G-TCB02/006 +14 |
| 51 | mirrored | Rush marker row (filter 8 = 51 reads it; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest); G-BT06 Nova Grappler) |  | 16 | 0 | 0 | G-BT06/007, G-BT06/032, G-BT06/068 +13 |
| 65 | mirrored | Afterimage (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 15 | 0 | 0 | G-BT12/037, G-BT12/070, G-BT12/072 +11 |
| 60 | mirrored | Time Leap (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 12 | 0 | 0 | G-BT05/041, G-BT05/093, G-BT07/043 +9 |
| 50 | mirrored | Wave marker (Super mod keyword; open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 11 | 0 | 0 | G-BT09/021, G-BT09/043, G-BT09/092 +8 |
| 13 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 9 | 0 | 0 | D-LBT03/007, D-LBT03/050, D-LBT03/FFR07 +6 |
| 41 | mirrored | open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest) |  | 3 | 0 | 0 | D-IB01/002, D-IB01/003, D-IB01/004 |
| 34 | mirrored | {i:43} (open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)) |  | 2 | 0 | 0 | DZ-SS11/007, DZ-SS11/FFR01 |

## Trigger events (triggers[].event, low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 309 | inferred | placed on RC from hand outside the battle phase | dispatcher case 0x1402d60d7: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 13 | 7 | 0 | DZ-BT01/039, DZ-BT01/FR25, DZ-BT01/SR25 +10 |
| 144 | inferred | retired from RC | dispatcher case 0x1402d52d6: this unit | 63 | 6 | 1 | BT01/034, BT02/034, BT02/035 +60 |
| 117 | inferred | your vanguard is placed in the ride phase | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 5 | 0 | D-BT05/018, D-BT05/SP18, D-BT08/016 +3 |
| 239 | inferred | your unit in the center column attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 2 | 0 | D-SS06/007 |
| 41 | inferred | this unit boosts a vanguard | dispatcher case 0x1402d52d6: this unit | 61 | 1 | 4 | BT01/055, BT02/023, BT02/051 +58 |
| 94 | inferred | end of the battle your named unit attacked (from hand) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-BT04/025, D-BT04/SP25, D-BT08/011 +2 |
| 213 | inferred | your rear-guard is placed in front of this unit | dispatcher case 0x1402d5498: filters, column, sub_140126030 | 2 | 1 | 0 | D-BT09/012, D-BT09/FFR12 |
| 298 | inferred | during your turn, your rear-guard to the drop zone | dispatcher case 0x1402d5404: your OTHER card | 11 | 0 | 1 | BT03/004, BT03/034, BT03/056 +8 |
| 650 | missing |  |  | 9 | 0 | 0 | D-BT11/EX11, D-BT11/EX12, D-BT11/EX13 +6 |
| 60 | inferred | stands by a card's ability | dispatcher case 0x1402d52f0: your card (this one too) | 8 | 0 | 0 | D-BT03/095, D-BT12/EX10, D-PR/1441 +5 |
| 171 | inferred | your other unit is placed on RC from the drop zone | dispatcher case 0x1402d5404: your OTHER card | 5 | 0 | 0 | D-LBT03/022, D-LBT03/FR20, DZ-BT09/104 +2 |
| 359 | inferred | this unit is chosen by the ability of a card in your order zone during your turn (0x14031aa3d) | dispatcher case 0x1402d624b: effect source, sub_1403195b0 | movzx eax, word ptr [rdx + 0x3 | 5 | 0 | 0 | D-SS11/086, DZ-BT10/021, DZ-BT10/074 +2 |
| 226 | missing |  | dispatcher case 0x1402d5d74: column | cmp cx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | D-BT10/016, D-BT10/FR01, G-BT13/077 |
| 306 | missing |  | dispatcher case 0x1402d57c6: the source is your card, source check | 3 | 0 | 0 | DZ-BT01/035, DZ-BT01/FR17, DZ-BT01/SR18 |
| 340 | missing |  | dispatcher case 0x1402d6445: sub_1402d80c0 | 3 | 0 | 0 | DZ-BT03/036, DZ-BT03/FR32, DZ-BT03/SR32 |
| 350 | missing |  | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 3 | 0 | 0 | DZ-LBT01/022, DZ-LBT01/FR01, DZ-LBT01/SR20 |
| 364 | missing |  | dispatcher case 0x1402d5c2d: sub_1402d71b0 | 3 | 0 | 0 | DZ-SS01/020, DZ-SS01/022, DZ-SS01/024 |
| 402 | missing |  | dispatcher case 0x1402d583e: the source is your card | 3 | 0 | 0 | DZ-BT05/021, DZ-BT05/FR02, DZ-BT05/SR05 |
| 420 | missing |  | dispatcher case 0x1402d6551: sub_1402d7c20 | 3 | 0 | 0 | DZ-BT06/014, DZ-BT06/FFR10, DZ-BT06/SR28 |
| 421 | missing |  | dispatcher case 0x1402d59d1: effect source, source on VC, column | 3 | 0 | 0 | DZ-BT06/023, DZ-BT06/FR03, DZ-BT06/SR07 |
| 422 | missing |  | dispatcher case 0x1402d6643: sub_1402d6a40 | 3 | 0 | 0 | DZ-BT06/031, DZ-BT06/FR21, DZ-BT06/SR22 |
| 424 | missing |  | dispatcher case 0x1402d5a50: effect source, source on VC, column, your OTHER card | 3 | 0 | 0 | DZ-BT06/041, DZ-BT06/FR41, DZ-BT06/SR40 |
| 458 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT08/038, DZ-BT08/FR36, DZ-BT08/SR35 |
| 29 | missing |  | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT01/001, D-BT01/SP01 |
| 155 | missing |  | dispatcher case 0x1402d5fdb: grade, filters, sub_140116890, sub_1401181e0, sub_140117490 | | 2 | 0 | 0 | D-BT06/037, D-BT06/FR05 |
| 156 | missing |  | dispatcher case 0x1402d5fdb: grade, filters, sub_140116890, sub_1401181e0, sub_140117490 | | 2 | 0 | 0 | D-BT06/037, D-BT06/FR05 |
| 166 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-LBT03/040, D-LBT03/FR12 |
| 169 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-LBT03/049, D-LBT03/FR30 |
| 172 | missing |  | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-LBT03/017, D-LBT03/FR09 |
| 215 | missing |  | dispatcher case 0x1402d637d: the source is your card | cmp word ptr [rcx + 0x33d8], ax; cm | 2 | 0 | 0 | D-BT09/017, D-BT09/FR01 |
| 219 | missing |  | dispatcher case 0x1402d5829: the source is your card | 2 | 0 | 0 | D-BT09/027, D-BT09/FR19 |
| 227 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT10/017, D-BT10/FR02 |
| 228 | missing |  | dispatcher case 0x1402d58b6: the source is your card | 2 | 0 | 0 | D-BT10/034, D-BT10/FR35 |
| 232 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 2 | 0 | 0 | D-BT10/076, D-BT10/077 |
| 287 | missing |  | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | D-LBT04/031, D-LBT04/FR14 |
| 289 | missing |  | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | D-LBT04/043, D-LBT04/FR26 |
| 351 | missing |  | dispatcher case 0x1402d60bc: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 2 | 0 | 0 | DZ-LBT01/046, DZ-LBT01/FR24 |
| 352 | missing |  | dispatcher case 0x1402d60bc: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 2 | 0 | 0 | DZ-LBT01/046, DZ-LBT01/FR24 |
| 354 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | DZ-LBT01/059, DZ-LBT01/FR37 |
| 393 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | DZ-BT05/048, DZ-BT05/FR13 |
| 400 | missing |  | dispatcher case 0x1402d5829: the source is your card | 2 | 0 | 0 | DZ-BT05/053, DZ-BT05/FR22 |
| 406 | missing |  | dispatcher case 0x1402d5b81: column | 2 | 0 | 0 | DZ-BT05/058, DZ-BT05/FR31 |
| 433 | missing |  | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 2 | 0 | 0 | DZ-BT07/088, DZ-BT07/FR38 |
| 451 | missing |  | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | DZ-BT08/053, DZ-BT08/FR23 |
| 457 | missing |  | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | DZ-BT08/045, DZ-BT08/FR07 |
| 666 | missing |  |  | 2 | 0 | 0 | D-BT12/EX03, D-BT12/EX04 |
| 1967 | missing |  |  | 2 | 0 | 0 | G-CB07/012, G-CB07/S10 |
| 57 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT03/076 |
| 73 | missing |  | dispatcher case 0x1402d5386: your opponent's card | 1 | 0 | 0 | D-BT03/039 |
| 91 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-SS02/032 |
| 112 | missing |  | dispatcher case 0x1402d5585: filters, column, fighter_of, record_in_zone, your OTHER card | 1 | 0 | 0 | D-LBT02/042 |
| 113 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-LBT01/077 |
| 146 | missing |  | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 1 | 0 | 0 | D-BT06/079 |
| 189 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT08/059 |
| 205 | missing |  | dispatcher case 0x1402d58b6: the source is your card | 1 | 0 | 0 | D-PR/488 |
| 237 | missing |  | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | D-BT10/094 |
| 263 | missing |  | dispatcher case 0x1402d5853: the source is your card, grade, filters | 1 | 0 | 0 | D-BT12/096 |
| 265 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT11/068 |
| 279 | missing |  | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT13/064 |
| 315 | missing |  | dispatcher case 0x1402d57a1: the source is your card, source check | 1 | 0 | 0 | DZ-BT01/108 |
| 344 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT03/123 |
| 360 | missing |  | dispatcher case 0x1402d648f: sub_1402d7e20 | 1 | 0 | 0 | D-SS11/088 |
| 366 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-PR/704 |
| 409 | missing |  | dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this  | 1 | 0 | 0 | DZ-BT05/100 |
| 414 | missing |  | dispatcher case 0x1402d5ae1: effect source, source on VC | 1 | 0 | 0 | DZ-SS03/T01 |
| 423 | missing |  | dispatcher case 0x1402d5e1c: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT06/102 |
| 454 | missing |  | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT08/089 |
| 463 | missing |  | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-SS11/023 |
| 651 | missing |  |  | 1 | 0 | 0 | D-BT11/EX20 |
| 665 | missing |  |  | 1 | 0 | 0 | D-BT12/EX07 |
| 667 | missing |  |  | 1 | 0 | 0 | D-BT12/EX15 |
| 680 | missing |  |  | 1 | 0 | 0 | DZ-BT05/EX36 |
| 1005 | missing |  |  | 1 | 0 | 0 | G-BT14/001 |
| 1976 | missing |  |  | 1 | 0 | 0 | G-BT14/001 |
| 5 | mirrored | rode upon | dispatcher case 0x1402d52d6: this unit | 528 | 116 | 24 | BT01/003, BT01/016, BT01/027 +511 |
| 6 | mirrored | placed on GC | dispatcher case 0x1402d52d6: this unit | 619 | 107 | 25 | BT01/011, BT01/015, BT01/019 +609 |
| 2 | mirrored | placed on RC | dispatcher case 0x1402d52d6: this unit | 1777 | 95 | 27 | BT01/002, BT01/007, BT01/039 +1763 |
| 21 | mirrored | end of the battle this unit boosted | dispatcher case 0x1402d52d6: this unit | 296 | 88 | 1 | BT09/042, BT12/083, BT13/039 +293 |
| 3 | mirrored | this unit attacks | dispatcher case 0x1402d52d6: this unit | 1284 | 83 | 21 | BT01/018, BT01/020, BT01/033 +1265 |
| 11 | mirrored | end of the battle this unit attacked | dispatcher case 0x1402d52d6: this unit | 361 | 50 | 3 | BT11/005, BT11/S05, BT12/001 +356 |
| 7 | mirrored | this unit boosts | dispatcher case 0x1402d52d6: this unit | 358 | 39 | 7 | BT01/027, BT01/031, BT01/032 +355 |
| 12 | mirrored | this unit attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 1022 | 38 | 11 | BT02/004, BT02/S04, BT04/010 +954 |
| 1 | mirrored | placed on VC | dispatcher case 0x1402d52d6: this unit | 578 | 31 | 22 | BT01/002, BT01/007, BT01/039 +572 |
| 4 | mirrored | placed by riding on a named card | dispatcher case 0x1402d52d6: this unit | 122 | 29 | 0 | BT12/031, BT14/021, D-BT04/SP37 +119 |
| 19 | mirrored | placed on RC from hand | dispatcher case 0x1402d52d6: this unit | 345 | 28 | 0 | D-BT01/024, D-BT01/SP24, D-BT02/022 +342 |
| 16 | mirrored | delayed: end of that battle | dispatcher case 0x1402d6672: no subject check | 292 | 26 | 3 | BT01/020, BT01/074, BT08/007 +288 |
| 173 | mirrored | this unit is rode upon (grade compare on the rider) | dispatcher case 0x1402d52d6: this unit | 88 | 26 | 0 | D-BT09/075, D-BT11/058, D-BT11/063 +85 |
| 35 | mirrored | delayed / given: end of that turn | dispatcher case 0x1402d6672: no subject check | 517 | 25 | 8 | BT01/027, BT01/032, BT01/S11 +499 |
| 70 | mirrored | beginning of your end phase | dispatcher case 0x1402d6672: no subject check | 268 | 19 | 0 | BT07/015, BT08/041, BT13/019 +264 |
| 132 | mirrored | this card is discarded during your ride phase | dispatcher case 0x1402d5e49: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 52 | 13 | 0 | D-BT10/002, D-BT10/006, D-BT10/008 +49 |
| 13 | mirrored | put into the order zone | dispatcher case 0x1402d52d6: this unit | 39 | 13 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +36 |
| 24 | mirrored | this unit's attack hits | dispatcher case 0x1402d52d6: this unit | 136 | 12 | 10 | BT01/009, BT01/017, BT01/025 +132 |
| 165 | mirrored | this unit attacks a grade N unit | dispatcher case 0x1402d52d6: this unit | 118 | 12 | 0 | BT14/081, D-BT07/006, D-BT07/FFR06 +115 |
| 9 | mirrored | beginning of your ride phase | dispatcher case 0x1402d6672: no subject check | 76 | 11 | 1 | BT03/007, BT03/036, BT03/038 +71 |
| 164 | mirrored | this unit boosts a vanguard (grade compare on the boosted unit) | dispatcher case 0x1402d52d6: this unit | 47 | 11 | 0 | D-LBT03/023, D-LBT03/024, D-LBT03/FR22 +44 |
| 22 | mirrored | this card is discarded during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 118 | 10 | 0 | D-BT01/041, D-BT01/045, D-BT02/012 +115 |
| 58 | mirrored | beginning of your main phase | dispatcher case 0x1402d6672: no subject check | 92 | 10 | 8 | BT01/009, BT01/013, BT01/028 +89 |
| 38 | mirrored | at the beginning of your battle phase (FightBtlStartStep, battle number 1, no card) | dispatcher case 0x1402d6672: no subject check | 91 | 9 | 0 | D-BT02/026, D-BT09/005, D-BT09/035 +88 |
| 14 | mirrored | this unit's attack hits a vanguard | dispatcher case 0x1402d52d6: this unit | 467 | 8 | 10 | BT02/008, BT02/S08, BT04/005 +457 |
| 25 | mirrored | your vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 113 | 8 | 0 | BT17/036, BT17/S07, D-BT01/026 +109 |
| 68 | mirrored | this unit is placed on RC during your main phase | dispatcher case 0x1402d52d6: this unit | 52 | 7 | 0 | BT07/052, BT08/042, D-BT04/019 +49 |
| 252 | mirrored | this unit is placed on RC other than during the battle phase | dispatcher case 0x1402d52d6: this unit | 47 | 7 | 0 | D-BT11/029, D-BT11/FR26, D-BT12/032 +44 |
| 284 | mirrored | this card is discarded for the ride deck's cost (FightActPhaseUseRideDeck) | dispatcher case 0x1402d52d6: this unit | 28 | 7 | 0 | D-PR/858, DZ-BT01/003, DZ-BT01/018 +25 |
| 53 | mirrored | your card is soul charged (FightActSoulCharge 0x14033da76) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 7 | 0 | D-BT04/006, D-BT04/SP06 |
| 186 | mirrored | your G unit strides (FightActStride) | dispatcher case 0x1402d52f0: your card (this one too) | 278 | 6 | 0 | D-SS03/001, D-SS03/018, D-SS04/001 +275 |
| 47 | mirrored | put into the drop zone from GC | dispatcher case 0x1402d52d6: this unit | 254 | 6 | 2 | BT01/073, BT01/076, BT02/078 +246 |
| 159 | mirrored | your other unit is placed in this unit's column | dispatcher case 0x1402d545c: filters, column | 93 | 6 | 0 | D-LBT03/014, D-LBT03/FFR14, DZ-BT03/027 +72 |
| 102 | mirrored | this unit is placed on RC by a card's ability | dispatcher case 0x1402d52d6: this unit | 43 | 6 | 0 | D-BT05/017, D-BT05/080, D-BT05/SP17 +40 |
| 23 | mirrored | a trigger unit is revealed by your trigger check (FightActPhaseTriggerCheck; your card, this one too) | dispatcher case 0x1402d52f0: your card (this one too) | 17 | 6 | 0 | D-BT01/008, D-BT01/048, D-BT01/096 +14 |
| 160 | mirrored | end of the battle this unit boosted a rear-guard | dispatcher case 0x1402d52d6: this unit | 7 | 6 | 0 | D-LBT03/014, D-LBT03/FFR14, DZ-SS11/021 +4 |
| 101 | mirrored | this unit is rode upon by a grade 3 unit | dispatcher case 0x1402d52d6: this unit | 3 | 6 | 0 | D-BT05/047, D-BT05/SP35, D-SS10/002 |
| 283 | mirrored | placed on GC from hand | dispatcher case 0x1402d52d6: this unit | 217 | 5 | 3 | BT14/011, BT14/012, BT14/013 +214 |
| 123 | mirrored | end of the battle this unit attacked a vanguard | dispatcher case 0x1402d52d6: this unit | 165 | 5 | 1 | BT09/024, BT09/025, BT09/027 +159 |
| 26 | mirrored | this unit intercepts | dispatcher case 0x1402d52d6: this unit | 120 | 5 | 2 | BT02/041, BT02/049, BT02/056 +117 |
| 100 | mirrored | this vanguard is attacked | dispatcher case 0x1402d52d6: this unit | 35 | 5 | 0 | D-BT05/012, D-BT05/SP12, D-LBT04/002 +32 |
| 43 | mirrored | this unit boosts a rear-guard | dispatcher case 0x1402d52d6: this unit | 23 | 5 | 0 | BT10/101, BT16/053, BT16/138 +20 |
| 71 | mirrored | your opponent's rear-guard is retired during your turn (FightActRetreat) | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 15 | 5 | 0 | BT16/044, BT16/045, BT16/112 +12 |
| 30 | mirrored | an attack this unit boosted hits a vanguard | dispatcher case 0x1402d52d6: this unit | 127 | 4 | 4 | BT04/007, BT04/072, BT04/078 +124 |
| 54 | mirrored | this unit is boosted by | dispatcher case 0x1402d52d6: this unit | 79 | 4 | 3 | BT01/029, BT02/009, BT02/038 +76 |
| 299 | mirrored | end of the battle this unit attacked (grade on the attacked unit) | dispatcher case 0x1402d52d6: this unit | 43 | 4 | 0 | D-PR/1062, DZ-BT01/001, DZ-BT01/FFR01 +40 |
| 27 | mirrored | during your main phase, an opponent's rear-guard is put into the drop zone | dispatcher case 0x1402d5f05: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 30 | 4 | 2 | BT02/005, BT02/016, BT02/S05 +27 |
| 187 | mirrored | this card is discarded for the cost of Stride | dispatcher case 0x1402d52d6: this unit | 30 | 4 | 0 | D-PR/1034, D-PR/1038, D-PR/1075 +27 |
| 251 | mirrored | this unit is placed on RC not by a unit's ability | dispatcher case 0x1402d52d6: this unit | 23 | 4 | 0 | D-BT11/003, D-BT11/006, D-BT11/012 +20 |
| 69 | mirrored | this unit {STAND}s by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 22 | 4 | 0 | D-BT04/026, D-BT04/097, D-BT04/103 +19 |
| 111 | mirrored | your unit is attacked | dispatcher case 0x1402d52f0: your card (this one too) | 20 | 4 | 0 | D-BT06/087, D-LBT01/063, D-PR/1229 +17 |
| 84 | mirrored | your other rear-guard attacks a vanguard | dispatcher case 0x1402d5404: your OTHER card | 6 | 4 | 0 | D-BT03/050, D-BT03/SP28, G-BT02/070 +3 |
| 92 | mirrored | at the end of the battle this unit attacked a grade 3 or greater vanguard (close_step_events 0x1400d04cd) | dispatcher case 0x1402d52d6: this unit | 2 | 4 | 0 | D-BT04/014, D-BT04/SP14 |
| 150 | mirrored | your vanguard attacks (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 76 | 3 | 0 | D-LBT04/054, D-LBT04/FR37, D-PR/1121 +70 |
| 72 | mirrored | you play an order (FightActAbilityPlayOrder; your card) | dispatcher case 0x1402d52f0: your card (this one too) | 55 | 3 | 0 | D-BT03/010, D-BT03/SP10, D-BT11/037 +52 |
| 52 | mirrored | your unit is placed on RC | dispatcher case 0x1402d52f0: your card (this one too) | 30 | 3 | 0 | D-BT03/043, D-BT03/061, D-BT03/063 +26 |
| 301 | mirrored | this unit is retired from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 23 | 3 | 0 | DZ-BT01/002, DZ-BT01/FFR02, DZ-BT01/SR02 +20 |
| 81 | mirrored | placed on RC from the drop zone | dispatcher case 0x1402d52d6: this unit | 22 | 3 | 0 | BT13/037, BT13/085, BT17/053 +19 |
| 48 | mirrored | this unit is put into soul from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 17 | 3 | 0 | D-BT03/016, D-BT03/072, D-BT03/078 +14 |
| 329 | mirrored | this unit is retired during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 15 | 3 | 0 | D-SS10/011, DZ-BT07/018, DZ-BT07/143 +12 |
| 115 | mirrored | this Song is sung (FightActSing 0x1400f4db1) | dispatcher case 0x1402d52d6: this unit | 8 | 3 | 0 | D-LBT01/022, D-LBT01/056, D-LBT01/057 +5 |
| 136 | mirrored | this unit is placed on VC by a {i:28} ability, as the vanguard (0x140315f45) | dispatcher case 0x1402d52f0: your card (this one too) | 8 | 3 | 0 | D-BT09/011, D-BT09/032, D-BT09/FFR11 +5 |
| 230 | mirrored | your grade N unit is placed on VC | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 3 | 0 | BT06/076, BT07/039, D-SS04/002 +3 |
| 116 | mirrored | a unit is placed in this unit's column (your card) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 3 | 0 | D-LBT02/020, D-LBT02/SP20, DZ-LBT02/010 +2 |
| 85 | mirrored | this unit is rode upon by a grade 2 unit (ride act 0x14033aee0) | dispatcher case 0x1402d52d6: this unit | 2 | 3 | 0 | D-BT05/051, D-BT05/SP40 |
| 291 | mirrored | a unit is placed on RC by the ability of your grade 3 or greater vanguard, not in the battle phase (0x1403157fa) | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 2 | 3 | 0 | D-PR/684, DZ-SS11/FFR03 |
| 28 | mirrored | an attack hits in the battle this unit boosted | dispatcher case 0x1402d52d6: this unit | 57 | 2 | 4 | BT01/069, BT02/044, BT02/072 +54 |
| 163 | mirrored | this card is put into the order zone | dispatcher case 0x1402d52d6: this unit | 23 | 2 | 0 | D-LBT03/050, D-LBT03/FR37, D-PR/666 +20 |
| 42 | mirrored | your vanguard is placed | dispatcher case 0x1402d52f0: your card (this one too) | 22 | 2 | 0 | D-BT02/075, D-BT04/038, D-BT10/070 +19 |
| 121 | mirrored | end of the battle this unit boosted a vanguard | dispatcher case 0x1402d52d6: this unit | 21 | 2 | 0 | D-BT07/017, D-BT07/033, D-BT07/082 +18 |
| 110 | mirrored | placed on RC during your battle phase | dispatcher case 0x1402d52d6: this unit | 18 | 2 | 0 | BT10/098, BT16/135, D-LBT01/042 +15 |
| 222 | mirrored | your card is put into soul by your card's ability | dispatcher case 0x1402d5829: the source is your card | 14 | 2 | 0 | D-PR/518, DZ-BT02/047, DZ-BT02/FR13 +9 |
| 134 | mirrored | this unit boosts (grade on the boosted unit) | dispatcher case 0x1402d52d6: this unit | 11 | 2 | 0 | D-BT11/061, D-BT11/072, D-BT11/079 +8 |
| 135 | mirrored | this unit is placed on VC by a {i:28} (keyword 11) ability (vanguard_placed_events 0x140315f1a) | dispatcher case 0x1402d52d6: this unit | 11 | 2 | 0 | D-BT06/011, D-BT06/FFR11, D-BT07/011 +8 |
| 49 | mirrored | end of the battle this unit attacked a rear-guard | dispatcher case 0x1402d52d6: this unit | 10 | 2 | 0 | BT15/004, BT15/S04, BT17/001 +7 |
| 63 | mirrored | your other unit attacks | dispatcher case 0x1402d5404: your OTHER card | 10 | 2 | 0 | D-BT03/116, D-BT03/119, D-BT11/093 +7 |
| 293 | mirrored | your other rear-guard in this unit's column {STAND}s by an ability | dispatcher case 0x1402d545c: filters, column | 9 | 2 | 0 | D-LBT04/053, D-LBT04/FR36, D-PR/1283 +6 |
| 18 | mirrored | this unit is Armed (0x1400c2335) | dispatcher case 0x1402d52d6: this unit | 8 | 2 | 0 | D-BT04/SP36, D-SD06/001, D-SS11/SEC02 +5 |
| 98 | mirrored | you play a normal order | dispatcher case 0x1402d52f0: your card (this one too) | 8 | 2 | 0 | D-BT04/015, D-BT04/SP15, D-LBT03/002 +5 |
| 183 | mirrored | this card is operated | dispatcher case 0x1402d52d6: this unit | 7 | 2 | 0 | D-BT07/042, D-BT07/073, D-BT07/074 +4 |
| 193 | mirrored | during your turn, THIS card is put into the drop zone from the soul (exe case 0x1402d5cad; retail D-BT08/012) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 7 | 2 | 1 | D-BT08/012, D-BT08/013, D-BT08/027 +4 |
| 297 | mirrored | this unit {STAND}s | dispatcher case 0x1402d52d6: this unit | 7 | 2 | 0 | D-PR/1227, D-PR/1228, DZ-BT02/076 +4 |
| 322 | mirrored | your damage check revealed a trigger unit other than heal (FightActPhaseTriggerCheck 0x1400cb451) | dispatcher case 0x1402d65ae: [Effekseer::EffectImplemented::vf6], trigger_type_filter | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 66 | mirrored | at the end of the battle your drive check revealed a grade 3 or greater card (0x1400d022d) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 2 | 0 | D-BT04/010, D-BT04/SP10, G-CB03/004 +2 |
| 99 | mirrored | this card is Armed (FightActAbilityEquipment 0x1400c2319) | dispatcher case 0x1402d52d6: this unit | 5 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT12/040 +2 |
| 275 | mirrored | your card is put into your order zone (grade compare) | dispatcher case 0x1402d53f0: sub_1402d79a0 | 5 | 2 | 0 | D-BT12/047, D-BT12/077, D-BT12/FR22 +2 |
| 17 | mirrored | the unit armed with this card is attacked (attack step 0x1400ce49d; fired to that vanguard's Arms) | dispatcher case 0x1402d5304: filters | 4 | 2 | 0 | D-BT04/SP41, D-SD06/015, DZ-BT07/071 +1 |
| 44 | mirrored | your opponent's card is placed on RC from the Prison (0x14031561c) | dispatcher case 0x1402d5386: your opponent's card | 4 | 2 | 0 | D-BT02/006, D-BT02/SP06, D-PR/1513 +1 |
| 357 | mirrored | end of the battle your back row rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 2 | 0 | DZ-BT06/FFR09, DZ-BT06/SEC05, DZ-BT06/SR27 +1 |
| 181 | mirrored | your unit {STAND}s by your card's effect | dispatcher case 0x1402d583e: the source is your card | 3 | 2 | 0 | D-BT07/058, G-BT11/083, G-FC01/036 |
| 319 | mirrored | any player's unit is retired from a front row RC in this unit's column during your turn (FightActRetreat 0x140338c60 / c70, dispatcher case 0x1402d5dba) | dispatcher case 0x1402d5dba: column, sub_140126030, sub_1402d6bd0 | cmp cx, word ptr [rax  | 3 | 2 | 0 | DZ-BT02/003, DZ-BT02/FFR03, DZ-BT02/SR03 |
| 20 | mirrored | an order of category 2 (World) is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 2 | 0 | D-BT01/039, D-BT01/SP31 |
| 39 | mirrored | the attack of a vanguard this unit boosted hits (damage step 0x1400d1909, to each booster) | dispatcher case 0x1402d52d6: this unit | 2 | 2 | 0 | D-BT02/060, D-BT02/SP33 |
| 51 | mirrored | this unit is placed on the back row center RC from the drop zone | dispatcher case 0x1402d52d6: this unit | 2 | 2 | 0 | D-BT04/003, D-BT04/SP03 |
| 179 | mirrored | placed on VC by a {i:28} ability (0x140315f64) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 2 | 0 | D-BT07/027, D-BT07/FR24 |
| 50 | mirrored | your grade 3 or greater vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 2 | 0 | D-BT03/029 |
| 56 | mirrored | a card is soul charged by your card's effect (0x14033da87) | dispatcher case 0x1402d583e: the source is your card | 1 | 2 | 0 | D-BT03/073 |
| 64 | mirrored | another of your units is placed on RC | dispatcher case 0x1402d5404: your OTHER card | 56 | 1 | 1 | BT03/041, BT03/048, BT03/055 +53 |
| 46 | mirrored | your unit attacks | dispatcher case 0x1402d52f0: your card (this one too) | 48 | 1 | 0 | BT06/036, BT15/037, D-BT11/EX20 +45 |
| 76 | mirrored | this unit {STAND}s by your card's ability (filter on the source) | dispatcher case 0x1402d52d6: this unit | 40 | 1 | 0 | D-BT04/050, D-BT13/054, D-BT13/FR38 +37 |
| 129 | mirrored | end of the battle your vanguard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 34 | 1 | 0 | D-BT06/028, D-BT06/FR16, D-BT07/065 +31 |
| 266 | mirrored | beginning of your attack step | dispatcher case 0x1402d6672: no subject check | 29 | 1 | 1 | BT03/020, BT03/S12, BT04/004 +26 |
| 154 | mirrored | this card becomes an originalDress (FightActAppendDressOwner) | dispatcher case 0x1402d52d6: this unit | 24 | 1 | 0 | D-BT06/023, D-BT06/036, D-BT06/060 +21 |
| 373 | mirrored | this unit is put into soul from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 23 | 1 | 0 | DZ-BT04/024, DZ-BT04/063, DZ-BT04/082 +20 |
| 149 | mirrored | this unit attacks without a boost | dispatcher case 0x1402d52d6: this unit | 22 | 1 | 0 | D-BT06/073, D-LBT04/009, D-LBT04/FFR09 +19 |
| 192 | mirrored | this card is put into the drop zone from the soul | dispatcher case 0x1402d52d6: this unit | 22 | 1 | 2 | BT11/028, BT11/029, BT14/068 +19 |
| 446 | mirrored | your unit is attacked, at the beginning of the guard step (FightBtlGuardStep 0x1400d4420) | dispatcher case 0x1402d52f0: your card (this one too) | 22 | 1 | 0 | DZ-BT09/007, DZ-BT09/FFR07, DZ-BT09/SR15 +19 |
| 65 | mirrored | this unit attacks a vanguard (grade on it) | dispatcher case 0x1402d52d6: this unit | 18 | 1 | 0 | D-BT03/001, D-BT03/SP01, D-BT05/086 +15 |
| 128 | mirrored | this card is bound | dispatcher case 0x1402d52d6: this unit | 18 | 1 | 0 | D-LBT01/005, D-LBT01/SP05, DZ-BT10/101 +15 |
| 107 | mirrored | end of the battle this unit attacked while boosted | dispatcher case 0x1402d52d6: this unit | 17 | 1 | 0 | D-BT08/028, D-BT08/FR23, D-LBT01/012 +14 |
| 87 | mirrored | this unit is placed on RC by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 15 | 1 | 0 | D-BT05/057, D-BT11/020, D-BT11/FR09 +12 |
| 143 | mirrored | the Set order you played from hand is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 15 | 1 | 0 | D-BT06/008, D-BT06/FFR08, D-BT09/009 +12 |
| 80 | mirrored | a unit in this unit's column attacks | dispatcher case 0x1402d545c: filters, column | 13 | 1 | 0 | D-BT03/024, D-BT03/SP24, D-BT07/047 +10 |
| 61 | mirrored | this unit is placed on RC during your turn | dispatcher case 0x1402d52d6: this unit | 12 | 1 | 0 | D-BT03/102, DZ-BT02/022, DZ-BT02/FR04 +9 |
| 82 | mirrored | your grade 3 or greater vanguard is placed | dispatcher case 0x1402d52f0: your card (this one too) | 12 | 1 | 0 | D-BT04/110, DZ-BT05/035, DZ-BT05/FR28 +9 |
| 302 | mirrored | your unit attacks (grade, filters) | dispatcher case 0x1402d65f9: grade, filters | 12 | 1 | 0 | D-SS09/002, G-BT11/080, G-BT12/016 +9 |
| 175 | mirrored | this unit is placed on RC from hand during your main phase | dispatcher case 0x1402d52d6: this unit | 10 | 1 | 0 | D-BT07/004, D-BT07/FFR04, D-BT13/067 +7 |
| 206 | mirrored | you soul blast N or more at the same time for your vanguard's cost | dispatcher case 0x1402d583e: the source is your card | 10 | 1 | 0 | D-BT07/006, D-BT07/FFR06, D-BT10/023 +7 |
| 245 | mirrored | this unit {STAND}s by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 10 | 1 | 0 | DZ-BT01/099, DZ-BT05/007, DZ-BT05/FFR07 +7 |
| 300 | mirrored | your G unit strides (FightActStride) | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 1 | 0 | D-SS09/001, G-BT11/005, G-BT11/007 +7 |
| 428 | mirrored | your card is put on GC by you (guardian placed events 0x1403160fd: the card's owner is the act's player) | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 1 | 0 | DZ-BT07/007, DZ-BT07/FFR07, DZ-BT07/SEC03 +7 |
| 153 | mirrored | this unit is placed on RC by {i:29} | dispatcher case 0x1402d52d6: this unit | 9 | 1 | 0 | D-BT06/021, D-BT06/FR01, D-BT10/003 +6 |
| 244 | mirrored | your vanguard is attacked (grade) | dispatcher case 0x1402d52f0: your card (this one too) | 9 | 1 | 0 | D-LBT04/054, D-LBT04/FR37, D-PR/629 +6 |
| 378 | mirrored | your other unit is placed on the RC this unit is on by your vanguard's ability (FightActCall 0x1403307e6) | dispatcher case 0x1402d5b36: sub_1402d7250 | 8 | 1 | 0 | DZ-BT04/011, DZ-BT04/FFR11, DZ-BT04/SR23 +5 |
| 182 | mirrored | you operate a card (FightActOperation; your card) | dispatcher case 0x1402d52f0: your card (this one too) | 7 | 1 | 0 | D-BT07/007, D-BT07/040, D-BT07/FFR07 +4 |
| 224 | mirrored | this unit in the {i:29} state attacks | dispatcher case 0x1402d52d6: this unit | 7 | 1 | 0 | D-BT10/003, D-BT10/FFR03, D-BT10/SEC01 +4 |
| 369 | mirrored | during your battle phase, your unit stands | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 7 | 1 | 0 | D-PR/891, DZ-BT09/026, DZ-BT09/FR13 +4 |
| 10 | mirrored | at the end of the battle your drive check revealed a grade 3 (close step 0x1400d01d5: sub_14014e2d0) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-BT02/DSR02, D-SD03/001, D-SS01/SP13 +2 |
| 74 | mirrored | your opponent's unit is placed on RC | dispatcher case 0x1402d5386: your opponent's card | 5 | 1 | 0 | D-BT04/043, G-BT04/009, G-BT04/S07 +2 |
| 142 | mirrored | at the end of the battle your grade 3 unit attacked (0x1400d0346) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-BT06/009, D-BT06/FFR09, D-PR/1385 +2 |
| 194 | mirrored | a unit in this unit's column {STAND}s (your card) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 1 | 0 | BT10/092, D-BT08/016, D-BT08/FFR16 +2 |
| 282 | mirrored | this unit is placed by riding (filter / grade on the old vanguard) | dispatcher case 0x1402d52d6: this unit | 5 | 1 | 0 | D-LBT03/085, D-LBT04/060, D-LBT04/080 +2 |
| 285 | mirrored | your other unit is returned to hand from an RC by an effect (FightActReturnHand 0x1400f4415) | dispatcher case 0x1402d5404: your OTHER card | 5 | 1 | 0 | D-LBT04/011, D-LBT04/FFR11, DZ-BT08/018 +2 |
| 308 | mirrored | the attack of a unit dominated by you hits (damage step 0x1400d17a4) | dispatcher case 0x1402d65f9: grade, filters | 5 | 1 | 0 | D-SS09/011, G-BT11/020, G-BT11/078 +2 |
| 375 | mirrored | your vanguard attacks (grade on the attacked unit) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 1 | 0 | D-PR/1269, D-PR/1270, DZ-BT04/003 +2 |
| 387 | mirrored | this Malwyrm unit is placed on VC (vanguard_placed_events 0x140315c75: card_is_malwyrm) | dispatcher case 0x1402d52d6: this unit | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 388 | mirrored | this Malwyrm unit attacks (attack step 0x1400ce2c9) | dispatcher case 0x1402d52d6: this unit | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 430 | mirrored | this unit is returned to hand from an RC during your turn (FightActReturnHand 0x1400f3c75) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 5 | 1 | 0 | DZ-BT07/018, DZ-BT07/143, DZ-BT07/FFR18 +2 |
| 67 | mirrored | at the end of the battle your drive check revealed a trigger unit (0x1400d0275: sub_14014e3f0) | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 1 | 0 | D-BT04/012, D-BT04/104, D-BT04/SP12 +1 |
| 331 | mirrored | this unit is put from RC into soul during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 4 | 1 | 0 | D-PR/996, DZ-BT03/003, DZ-BT03/FFR03 +1 |
| 93 | mirrored | this unit attacks a grade 3 or greater unit | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT05/087, D-BT06/008, D-BT06/FFR08 |
| 214 | mirrored | your unit is placed on RC by your vanguard's ability during the ride phase | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 1 | 0 | D-BT09/014, D-BT09/FFR14, DZ-BT05/EX36 |
| 249 | mirrored | this unit is placed on RC by the overDress ability (FightActAbilityOverDress state 6, 0x140323008; the XoverDress act 0x1400c57b0 fires 153 instead) | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT12/002, D-BT12/FFR02, D-BT12/SEC01 |
| 250 | mirrored | this unit boosts in the overDress state (0x1400e4dd7: card_state_23) | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT12/002, D-BT12/FFR02, D-BT12/SEC01 |
| 271 | mirrored | this unit in the {i:29} state {STAND}s by an ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 3 | 1 | 0 | D-BT13/001, D-BT13/FFR01, D-BT13/SEC01 |
| 277 | mirrored | this unit is placed by riding from a unit in the {i:35} state | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 |
| 278 | mirrored | this unit attacks without a boost in the {i:35} state | dispatcher case 0x1402d52d6: this unit | 3 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 |
| 320 | mirrored | this unit is bound from RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 1 | 0 | DZ-BT02/012, DZ-BT02/FFR12, DZ-BT02/SR24 |
| 78 | mirrored | your rear-guard {STAND}s | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 1 | 0 | D-BT04/073, G-EB03/002 |
| 130 | mirrored | end of the battle your back row center rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 1 | 0 | D-BT08/026, D-PR/327 |
| 191 | mirrored | this card is put into soul by your card's ability during your turn | dispatcher case 0x1402d61b4: the source is your card, source check | movzx ecx, word ptr [ | 2 | 1 | 0 | D-BT08/064, G-BT14/087 |
| 225 | mirrored | a trigger unit is revealed by the drive check of the battle this unit attacked | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 2 | 1 | 0 | D-BT10/011, D-BT10/FFR11 |
| 253 | mirrored | you Final Rush or Final Burst (status_append 0x14032aebd / 0x14032aed9: status 10 or 111 appended) | dispatcher case 0x1402d6672: no subject check | 2 | 1 | 0 | D-BT12/042, D-BT12/FR13 |
| 259 | mirrored | this unit is put from RC into soul during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 1 | 0 | D-BT11/017, D-BT11/FR02 |
| 273 | mirrored | this unit is placed on RC from the deck during your turn | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | D-BT13/003, D-BT13/FFR03 |
| 274 | mirrored | your Product is operated by another card's ability (the event card is the source) | dispatcher case 0x1402d5404: your OTHER card | 2 | 1 | 0 | D-BT13/009, D-BT13/FFR09 |
| 276 | mirrored | this card is placed on RC from the deck during your turn (placed events 0x1403155cf) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 1 | 0 | D-BT13/032, D-BT13/FR28 |
| 292 | mirrored | this unit boosts (FightActBoost 0x1400e4eba, once per boosted unit; the grade is the boosted unit's) | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | D-LBT04/044, D-LBT04/FR27 |
| 312 | mirrored | this card is operated during your battle phase by your vanguard's ability (source filter / grade) | dispatcher case 0x1402d63c5: sub_1402d7250 | cmp word ptr [rcx + 0x33d8], ax; cmp dword pt | 2 | 1 | 0 | DZ-BT01/062, DZ-BT01/FR24 |
| 323 | mirrored | your rear-guard is retired by your opponent's card's effect (0x140338df5) | dispatcher case 0x1402d57b1: source check | 2 | 1 | 0 | DZ-BT02/077, DZ-BT12/077 |
| 392 | mirrored | this card is put as a regress gauge (FightActPutGauge 0x1400ed086: kind 4) | dispatcher case 0x1402d52d6: this unit | 2 | 1 | 0 | DZ-BT05/051, DZ-BT05/FR16 |
| 77 | mirrored | this unit is placed on a back row RC | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-BT04/055 |
| 126 | mirrored | your opponent's rear-guard is retired during the battle this unit attacked (FightActRetreat 0x140338f48) | dispatcher case 0x1402d56d3: the attacker, your opponent's card | 1 | 1 | 0 | D-SS02/021 |
| 127 | mirrored | your opponent's unit is retired from GC during the battle this unit attacked (0x140339034) | dispatcher case 0x1402d56d3: the attacker, your opponent's card | 1 | 1 | 0 | D-SS02/021 |
| 133 | mirrored | this unit is placed on a front row RC from hand | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-TD01/016 |
| 184 | mirrored | your grade 3 or greater vanguard is placed by riding (the old vanguard: grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 1 | 0 | D-BT07/073 |
| 203 | mirrored | this card is put into soul from the deck or RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/486 |
| 204 | mirrored | cards were put into your soul by one act, one of them a rear-guard, during your turn; the trigger's grade field compares how many (FightActPutSoul 0x140335e77, dispatcher case 0x1402d5d0a) | dispatcher case 0x1402d5d0a: filters, sub_1402d6f00 | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/486 |
| 207 | mirrored | this card is put into the drop zone from hand during your turn (FightActPutDrop 0x140333dc2) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/500 |
| 208 | mirrored | this card is put into the drop zone from the order zone during your turn (FightActPutDrop) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | D-PR/500 |
| 217 | mirrored | you Final Burst (status_append 0x14032aea7: status 111 appended) | dispatcher case 0x1402d6672: no subject check | 1 | 1 | 0 | D-BT09/065 |
| 241 | mirrored | this card is put into the drop zone from RC or hand during your battle phase (0x140334239) | dispatcher case 0x1402d52d6: this unit | 1 | 1 | 0 | D-SS08/008 |
| 243 | mirrored | your other unit is placed on RC from the bind zone | dispatcher case 0x1402d5404: your OTHER card | 1 | 1 | 0 | D-PR/629 |
| 447 | mirrored | your card is put as a plant gauge (0x1400ed366: kind 1) | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 1 | 1 | 0 | DZ-SS08/008 |
| 448 | mirrored | this gauge is discarded during your turn (discard_act 0x140331688: previous position 35) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 1 | 0 | DZ-SS08/018 |
| 330 | mirrored | forerunner (same clan rides this) | dispatcher case 0x1402d52d6: this unit | 333 | 0 | 5 | BT09/028, BT09/038, BT09/051 +330 |
| 311 | mirrored | at the beginning of your guard step (FightBtlGuardStep 0x1400d435d, no subject check) | dispatcher case 0x1402d6672: no subject check | 156 | 0 | 0 | EB01/025, G-BT07/002, G-BT07/011 +153 |
| 288 | mirrored | returned to hand from RC | dispatcher case 0x1402d52d6: this unit | 67 | 0 | 0 | D-LBT04/035, D-LBT04/FR18, D-LBT04/MSP05 +64 |
| 269 | mirrored | this unit's drive check reveals | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 53 | 0 | 2 | BT01/008, BT01/S07, BT02/009 +50 |
| 1963 | mirrored | mod engine (gc1.c, G guardian package): this card is discarded from hand for the cost of calling a G guardian (source = it) |  | 44 | 0 | 0 | G-BT13/015, G-BT13/017, G-BT13/018 +41 |
| 210 | mirrored | placed on RC from the deck | dispatcher case 0x1402d52d6: this unit | 42 | 0 | 0 | BT07/007, BT07/020, BT07/041 +39 |
| 341 | mirrored | your vanguard is placed during your ride phase | dispatcher case 0x1402d5e75: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 31 | 0 | 0 | D-PR/1000, D-PR/1008, D-PR/1010 +28 |
| 417 | mirrored | end of the battle this unit was attacked | dispatcher case 0x1402d52d6: this unit | 31 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +28 |
| 390 | mirrored | during your end phase, this unit from RC to the drop zone | dispatcher case 0x1402d52d6: this unit | 30 | 0 | 0 | BT07/021, BT07/024, BT07/025 +27 |
| 120 | mirrored | another of your units is placed on RC | dispatcher case 0x1402d5404: your OTHER card | 29 | 0 | 1 | BT12/029, BT12/075, BT12/089 +26 |
| 140 | mirrored | placed on RC from the soul | dispatcher case 0x1402d52d6: this unit | 29 | 0 | 0 | BT07/039, BT07/070, BT12/095 +23 |
| 483 | mirrored | mod engine: this unit performed Legion |  | 28 | 0 | 0 | BT16/008, BT16/018, BT16/S10 +25 |
| 415 | mirrored | your rear-guard is retired | dispatcher case 0x1402d52f0: your card (this one too) | 27 | 0 | 0 | DZ-BT09/001, DZ-BT09/045, DZ-BT09/FFR01 +24 |
| 946 | mirrored | mod engine (gc1.c, test build): your rear-guard's power becomes N or greater (Success; N = trigger filter 26 / grade) |  | 26 | 0 | 0 | G-CHB02/009, G-CHB02/020, G-CHB02/036 +23 |
| 118 | mirrored | this unit attacks while boosted (the filter reads the booster) | dispatcher case 0x1402d52d6: this unit | 25 | 0 | 0 | D-BT06/071, D-BT11/066, D-PR/084 +22 |
| 119 | mirrored | your other unit is placed on VC (exe: dispatcher sub_1402d7b10) | dispatcher case 0x1402d5404: your OTHER card | 23 | 0 | 1 | BT10/043, BT10/053, BT10/062 +20 |
| 256 | mirrored | your other unit is placed on RC from the deck | dispatcher case 0x1402d5404: your OTHER card | 23 | 0 | 0 | BT12/052, BT12/054, BT12/056 +20 |
| 303 | mirrored | your vanguard's drive check reveals | dispatcher case 0x1402d52f0: your card (this one too) | 23 | 0 | 1 | BT03/039, BT03/040, BT13/061 +20 |
| 908 | mirrored | mod engine 10.6.95 (legion.c, BT16): your vanguard performed Legion |  | 22 | 0 | 0 | BT16/028, BT16/032, BT16/037 +19 |
| 124 | mirrored | your other rear-guard is returned to hand (any effect; FightActReturnHand 0x1400f43ae) | dispatcher case 0x1402d5404: your OTHER card | 21 | 0 | 0 | D-PR/190, DZ-BT10/042, DZ-BT10/FR44 +18 |
| 223 | mirrored | this unit is placed on RC by your card's ability (filters on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 21 | 0 | 0 | D-BT10/030, D-BT10/055, D-BT10/FR27 +18 |
| 391 | mirrored | a card is put into your damage zone | dispatcher case 0x1402d52f0: your card (this one too) | 21 | 0 | 0 | BT06/023, BT06/044, BT06/048 +18 |
| 59 | mirrored | your vanguard is attacked | dispatcher case 0x1402d52f0: your card (this one too) | 20 | 0 | 0 | D-BT03/088, D-BT07/043, D-BT07/FR25 +17 |
| 242 | mirrored | a locked card is unlocked (mod 0x101: opponent's, their end phase) | dispatcher case 0x1402d6672: no subject check | 20 | 0 | 1 | BT13/007, BT13/081, BT13/S07 +17 |
| 40 | mirrored | your vanguard's attack hits | dispatcher case 0x1402d52f0: your card (this one too) | 19 | 0 | 0 | BT04/015, BT15/058, BT15/062 +16 |
| 37 | mirrored | end of the battle your unit attacked a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 18 | 0 | 0 | D-BT02/002, D-BT02/SP02, G-BT06/051 +15 |
| 161 | mirrored | this unit is placed on RC by your vanguard's ability (grade on the source) | dispatcher case 0x1402d52d6: this unit | 18 | 0 | 0 | D-LBT03/016, D-LBT03/038, D-LBT03/FR03 +15 |
| 201 | mirrored | this unit is put into soul from RC | dispatcher case 0x1402d52d6: this unit | 18 | 0 | 0 | D-BT08/040, D-BT08/FR13, D-BT09/041 +15 |
| 429 | mirrored | this unit is placed on RC from hand not by a unit's ability | dispatcher case 0x1402d52d6: this unit | 18 | 0 | 0 | DZ-BT07/002, DZ-BT07/005, DZ-BT07/008 +15 |
| 911 | mirrored | mod engine: your opponent's rear-guard is put on the bottom of the deck by your OTHER card's effect (gbt01.c) |  | 18 | 0 | 0 | G-BT01/099, G-BT02/026, G-BT02/062 +15 |
| 1955 | mirrored | mod engine (gc1.c, test build): this card is put into the G zone from VC (end-of-turn return; gfix E3) |  | 18 | 0 | 0 | G-BT10/027, G-BT13/001, G-BT13/002 +15 |
| 328 | mirrored | your opponent's rear-guard is put into the drop zone by your card's effect | dispatcher case 0x1402d5652: the source is your card | 17 | 0 | 0 | BT10/007, BT10/035, BT10/S07 +14 |
| 437 | mirrored | during your turn, your opponent's rear-guard is retired by your card's effect (retreat_events 0x140338eac) | dispatcher case 0x1402d621e: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 17 | 0 | 0 | DZ-BT07/098, G-BT01/031, G-BT01/033 +14 |
| 176 | mirrored | your rear-guard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 16 | 0 | 1 | BT10/019, BT13/008, BT13/018 +13 |
| 913 | mirrored | mod engine (gbt01.c, 10.6.158 test build): your rear-guard is put into your deck (bottom) by an effect of your card (G-BT03/016 Yasuie) |  | 16 | 0 | 0 | G-BT03/016, G-BT10/S17, G-CB05/018 +11 |
| 294 | mirrored | your vanguard's attack hits a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 15 | 0 | 0 | D-LBT04/063, EB08/002, EB08/006 +12 |
| 914 | mirrored | mod engine (gc1.c, test build): a card is put into your opponent's hand from their bind zone (Afterimage) |  | 15 | 0 | 0 | G-BT12/037, G-BT12/070, G-BT12/072 +11 |
| 31 | mirrored | this card is chosen by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 14 | 0 | 0 | D-BT02/009, D-BT02/SP09, D-BT13/070 +11 |
| 45 | mirrored | at the end of each turn (FightEndPhase 0x1400d9f20: 35 then 45 per player, 0x1400d9f7a) | dispatcher case 0x1402d6672: no subject check | 14 | 0 | 0 | D-BT02/086, G-BT07/019, G-BT07/056 +11 |
| 321 | mirrored | your vanguard is placed during your battle phase | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 14 | 0 | 0 | DZ-BT02/031, DZ-BT02/057, DZ-BT02/FR25 +11 |
| 915 | mirrored | mod engine (gc1.c, test build): this unit becomes engorged (action 919) |  | 14 | 0 | 0 | G-BT10/007, G-BT10/015, G-BT10/S05 +11 |
| 109 | mirrored | your other unit is placed on RC during your battle phase | dispatcher case 0x1402d5404: your OTHER card | 13 | 0 | 0 | D-LBT01/017, D-LBT01/052, D-LBT01/SP17 +10 |
| 199 | mirrored | this unit is retired by your card's effect (filter on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 13 | 0 | 0 | D-BT08/090, G-BT02/059, G-BT09/029 +10 |
| 34 | mirrored | this unit is retired for the cost of your card's ability | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 12 | 0 | 0 | D-BT02/095, D-BT03/044, G-BT04/030 +9 |
| 158 | mirrored | end of the battle your vanguard attacked (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 12 | 0 | 0 | D-LBT03/012, D-LBT03/FFR12, DZ-BT07/082 +9 |
| 363 | mirrored | your other card is discarded during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 12 | 0 | 0 | DZ-SS01/005, DZ-SS01/006, DZ-SS01/007 +9 |
| 397 | mirrored | this unit is retired from RC during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 12 | 0 | 0 | DZ-BT05/029, DZ-BT05/FR18, DZ-BT05/SR19 +9 |
| 104 | mirrored | your drive check reveals a card (filter) | dispatcher case 0x1402d52f0: your card (this one too) | 11 | 0 | 0 | D-LBT01/008, D-LBT01/LSR05, D-LBT01/SP08 +8 |
| 267 | mirrored | your unit attacks a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 11 | 0 | 0 | D-BT11/101, G-BT07/063, G-BT09/Re:01 +8 |
| 307 | mirrored | your unit's attack hits a vanguard, this unit too (exe: sub_1402d7aa0; retail D-SS09/010) | dispatcher case 0x1402d52f0: your card (this one too) | 11 | 0 | 0 | D-SS09/010, G-BT02/008, G-BT02/S07 +8 |
| 445 | mirrored | this unit leaves the RC (bind, gauge, order zone, ride deck, deck, hand, GC, damage, soul, retire) | dispatcher case 0x1402d52d6: this unit | 11 | 0 | 0 | D-PR/1128, D-PR/1129, G-BT04/052 +8 |
| 32 | mirrored | this card is revealed for your drive check | dispatcher case 0x1402d52d6: this unit | 10 | 0 | 0 | D-BT02/097, D-BT04/106, D-BT09/050 +7 |
| 231 | mirrored | this card is unlocked during your turn (FightActUnlock 0x1400eb2bc) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 10 | 0 | 0 | D-SS04/002, G-BT05/034, G-BT05/069 +7 |
| 305 | mirrored | close step of the battle your unit attacked | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 0 | 0 | BT08/017, BT08/S12, BT10/006 +7 |
| 316 | mirrored | your rear-guard's attack hits a vanguard | dispatcher case 0x1402d52f0: your card (this one too) | 10 | 0 | 0 | EB08/002, EB08/S02, G-BT10/022 +7 |
| 333 | mirrored | your opponent's unit is retired from GC (exe: sub_1402d7a30) | dispatcher case 0x1402d5386: your opponent's card | 10 | 0 | 0 | DZ-BT03/005, DZ-BT03/FFR05, DZ-BT03/SEC02 +7 |
| 338 | mirrored | this unit is placed on RC from the soul by your card's effect | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 10 | 0 | 0 | D-PR/1347, DZ-BT03/031, DZ-BT03/069 +7 |
| 345 | mirrored | beginning of the guard step: this unit is attacked | dispatcher case 0x1402d52d6: this unit | 10 | 0 | 1 | BT05/001, BT05/S01, BT09/009 +7 |
| 907 | mirrored | mod engine: your card is put into the drop zone from your soul (otherev.c) |  | 10 | 0 | 0 | BT14/069, BT14/072, G-BT04/007 +7 |
| 33 | mirrored | your other unit {STAND}s by an ability (FightActStand) | dispatcher case 0x1402d5404: your OTHER card | 9 | 0 | 0 | D-BT02/007, D-BT02/SP07, D-BT08/052 +6 |
| 337 | mirrored | this unit's drive check reveals | dispatcher case 0x1402d5667: the attacker, your card (this one too) | 9 | 0 | 0 | BT04/009, BT04/S08, BT14/043 +6 |
| 377 | mirrored | this card is discarded during your main phase | dispatcher case 0x1402d5ea7: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 9 | 0 | 0 | DZ-BT04/009, DZ-BT04/FFR09, DZ-BT04/SR17 +6 |
| 403 | mirrored | this card is put into soul by your card's ability during your turn | dispatcher case 0x1402d61f1: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 9 | 0 | 0 | DZ-BT05/115, DZ-BT07/067, DZ-BT07/FR05 +6 |
| 443 | mirrored | your other unit is placed on RC from the soul during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 9 | 0 | 0 | DZ-BT07/110, G-BT05/008, G-BT05/079 +6 |
| 342 | mirrored | during your battle phase, this unit becomes {STAND} | dispatcher case 0x1402d52d6: this unit | 8 | 0 | 0 | BT04/074, BT05/006, BT05/S06 +5 |
| 348 | mirrored | this card is discarded by your card's ability during your turn | dispatcher case 0x1402d61f1: the source is your card | movzx ecx, word ptr [rax + 0x33d8] | 8 | 0 | 0 | DZ-BT10/038, DZ-BT10/FR36, DZ-BT10/SR35 +5 |
| 355 | mirrored | this unit is retired from RC by your opponent's card's effect (0x140338dc2; sub_1402d8590) | dispatcher case 0x1402d578c: source check | 8 | 0 | 0 | DZ-BT06/071, DZ-BT06/078, DZ-BT06/085 +5 |
| 367 | mirrored | this unit is retired from RC by a card's effect during your turn (0x140338e3b) | dispatcher case 0x1402d61b4: the source is your card, source check | movzx ecx, word ptr [ | 8 | 0 | 0 | D-PR/1071, D-PR/1072, D-PR/1250 +5 |
| 408 | mirrored | your other unit is placed on the RC this unit is on (FightActCall 0x1403307f6) | dispatcher case 0x1402d5ba5: no subject check | 8 | 0 | 0 | DZ-BT05/056, DZ-BT05/FR29, DZ-BT11/040 +5 |
| 412 | mirrored | this hollowed unit is retired from RC (FightActRetreat 0x140338cfb: card_is_hollow) | dispatcher case 0x1402d52d6: this unit | 8 | 0 | 0 | DZ-SS03/006, G-BT06/019, G-CHB03/013 +5 |
| 114 | mirrored | your other unit is placed in this unit's column | dispatcher case 0x1402d545c: filters, column | 7 | 0 | 0 | D-LBT01/086, D-PR/170, G-BT06/048 +3 |
| 180 | mirrored | this unit is placed on RC from the deck or hand (RC placed events 0x1403155ff) | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | D-BT07/030, D-BT07/FR31, DZ-BT07/046 +4 |
| 216 | mirrored | this card is put into soul from the order zone / Prison / Scout (FightActPutSoul 0x140335b9c) | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | D-BT09/048, D-BT09/079, D-BT09/080 +4 |
| 220 | mirrored | your other unit is placed on RC by a card's ability | dispatcher case 0x1402d5404: your OTHER card | 7 | 0 | 0 | D-PR/388, DZ-BT12/Re04, G-CB05/047 +4 |
| 281 | mirrored | a card is put into your soul during your main phase | dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 7 | 0 | 0 | BT02/015, BT02/028, BT03/012 +4 |
| 295 | mirrored | your unit is placed on RC in this unit's column | dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this  | 7 | 0 | 1 | BT12/021, D-LBT04/074, DZ-BT02/052 +4 |
| 324 | mirrored | this unit is placed on an RC with a unit (filter on it) | dispatcher case 0x1402d52d6: this unit | 7 | 0 | 0 | DZ-BT02/087, DZ-BT09/031, DZ-BT09/033 +4 |
| 476 | mirrored | mod engine: at the beginning of your drive step |  | 7 | 0 | 0 | DZ-BT09/008, DZ-BT09/EXS02, DZ-BT09/FFR08 +4 |
| 947 | mirrored | mod engine (gc1.c, test build): this unit becomes successful (action 1949) |  | 7 | 0 | 0 | G-CHB02/036, G-EB02/030, G-TCB02/009 +4 |
| 105 | mirrored | this unit is placed on RC other than from hand (RC placed events 0x1403153d4) | dispatcher case 0x1402d52d6: this unit | 6 | 0 | 0 | D-LBT01/007, D-LBT01/061, D-LBT01/SP07 +3 |
| 108 | mirrored | your other rear-guard is retired during your opponent's turn | dispatcher case 0x1402d5fbc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 6 | 0 | 0 | D-BT07/041, D-BT07/FR20, D-LBT01/016 +3 |
| 141 | mirrored | this card is Scouted (FightActScout 0x1400f4607) | dispatcher case 0x1402d52d6: this unit | 6 | 0 | 0 | D-BT06/029, D-BT06/FR17, DZ-BT05/028 +3 |
| 162 | mirrored | your other unit is returned to hand from RC, only by an effect whose source is on your VC (0x1400f43cb) | dispatcher case 0x1402d5404: your OTHER card | 6 | 0 | 0 | D-LBT03/016, D-LBT03/FR03, FC02/023 +3 |
| 174 | mirrored | your opponent's rear-guard in this unit's column is retired by your card's effect (retreat_events 0x140338e0d) | dispatcher case 0x1402d5625: column, the source is your card | 6 | 0 | 0 | D-BT07/003, D-BT07/FFR03, G-BT01/070 +3 |
| 202 | mirrored | this unit is retired from RC by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 6 | 0 | 0 | D-PR/1453, D-PR/1454, D-PR/406 +3 |
| 310 | mirrored | at the beginning of your opponent's ride phase (FightRidePhase 0x1400dd4c4, after 9) | dispatcher case 0x1402d6672: no subject check | 6 | 0 | 0 | BT16/009, BT16/S11, EB01/002 +3 |
| 318 | mirrored | end of the battle your rear-guard attacked | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | D-PR/864, G-BT05/101, G-BT09/083 +3 |
| 346 | mirrored | your rear-guard becomes {REST} (FightActRest 0x140337739) | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | BT05/071, G-BT11/029, G-BT11/052 +3 |
| 365 | mirrored | your unit is placed on RC by your vanguard's ability (source on VC) | dispatcher case 0x1402d5ae1: effect source, source on VC | 6 | 0 | 0 | D-PR/1400, D-PR/1401, D-PR/662 +3 |
| 372 | mirrored | this card is discarded from hand (discard_act, prev position hand) | dispatcher case 0x1402d52d6: this unit | 6 | 0 | 0 | D-SS05/031, DZ-BT10/033, DZ-BT10/FR27 +3 |
| 389 | mirrored | your other rear-guard is put into the drop zone during your end phase (FightActPutDrop 0x140333df4) | dispatcher case 0x1402d5404: your OTHER card | 6 | 0 | 0 | BT07/001, BT07/S01, BT08/020 +3 |
| 395 | mirrored | your unit is placed on RC from the soul, this unit too (exe: sub_1402d7aa0) | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | BT07/004, BT07/S04, BT15/079 +3 |
| 399 | mirrored | this card is chosen by the original ACT of your vanguard | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 6 | 0 | 0 | DZ-BT05/053, DZ-BT05/FR22, DZ-BT11/029 +3 |
| 426 | mirrored | your unit is placed on VC | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | DZ-BT06/034, DZ-BT06/FR24, DZ-BT06/SR25 +3 |
| 455 | mirrored | your unit attacks from the back row center | dispatcher case 0x1402d52f0: your card (this one too) | 6 | 0 | 0 | DZ-BT08/033, DZ-BT08/041, DZ-BT08/FR27 +3 |
| 456 | mirrored | a unit is placed in this unit's column during your battle phase | dispatcher case 0x1402d545c: filters, column | 6 | 0 | 0 | DZ-BT08/045, DZ-BT08/065, DZ-BT08/FR07 +3 |
| 462 | mirrored | you soul blast N or more at the same time for your vanguard's cost (filter on it) | dispatcher case 0x1402d583e: the source is your card | 6 | 0 | 0 | DZ-BT08/005, DZ-BT08/FFR05, DZ-BT08/SR09 +3 |
| 916 | mirrored | mod engine (otherev.c E16, test build): your rear-guard is put into your soul, any cause (201 re-fired to the owner's cards; G-BT06/079 Artilleryman) |  | 6 | 0 | 0 | G-BT05/086, G-BT05/088, G-BT06/079 +2 |
| 8 | mirrored | this unit in the {i:23} state attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-BT04/SP44, D-SD01/006, G-CB06/013 +2 |
| 131 | mirrored | this card is discarded for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 5 | 0 | 0 | D-BT12/016, D-BT12/FR01, D-PR/245 +2 |
| 145 | mirrored | your vanguard is placed by riding (the old vanguard: grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | D-BT06/032, D-BT06/FR24, G-BT10/038 +2 |
| 157 | mirrored | this unit is placed on RC from the drop zone by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT03/011, D-LBT03/FFR11, DZ-BT07/047 +2 |
| 168 | mirrored | your rear-guard is placed by a vanguard's ability (placed events 0x14031575b) | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | D-LBT03/043, D-LBT03/FR16, DZ-BT11/041 +2 |
| 212 | mirrored | this card is put into soul from the deck | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-BT09/073, DZ-BT09/020, DZ-BT09/FR02 +2 |
| 229 | mirrored | a normal unit is revealed by the ability of your vanguard (FightActReveal 0x14033a519, source on VC) | dispatcher case 0x1402d5971: effect source, source on VC | 5 | 0 | 0 | D-BT10/028, D-BT10/049, D-BT10/082 +2 |
| 290 | mirrored | end of the battle this unit was attacked by a rear-guard | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-LBT04/002, D-LBT04/059, D-LBT04/077 +2 |
| 304 | mirrored | end of the battle your unit was attacked and not hit | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | DZ-BT01/013, DZ-BT01/FFR13, DZ-BT01/SR29 +2 |
| 325 | mirrored | your other unit in this unit's column becomes {STAND} by your card's ability (FightActStand 0x14033dd28) | dispatcher case 0x1402d58cb: the source is your card, column | 5 | 0 | 0 | DZ-BT02/090, DZ-BT09/080, G-BT01/089 +2 |
| 349 | mirrored | you play an order during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 5 | 0 | 0 | D-PR/1067, DZ-BT12/Re08, DZ-LBT01/015 +2 |
| 385 | mirrored | this card is soul blasted for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 5 | 0 | 0 | DZ-BT04/077, DZ-BT11/007, DZ-BT11/FFR07 +2 |
| 396 | mirrored | your rear-guard is retired by an effect | dispatcher case 0x1402d52f0: your card (this one too) | 5 | 0 | 0 | DZ-BT05/043, DZ-BT05/FR44, DZ-BT05/SR43 +2 |
| 401 | mirrored | your unit in this unit's column becomes {STAND}, this unit too (exe case 0x1402d5418) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 0 | 0 | D-PR/1223, D-PR/1224, DZ-BT05/023 +2 |
| 434 | mirrored | a unit in this unit's column attacks (filters) | dispatcher case 0x1402d545c: filters, column | 5 | 0 | 0 | DZ-BT07/135, DZ-BT11/EX07, DZ-BT12/036 +2 |
| 435 | mirrored | any player's unit is retired by your vanguard's ability (FightActRetreat 0x140338e94) | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 5 | 0 | 0 | DZ-BT07/030, DZ-BT07/FR01, DZ-BT07/SR04 +2 |
| 436 | mirrored | any player's unit becomes {STAND} by your vanguard's ability (FightActStand 0x14033dd61) | dispatcher case 0x1402d5bbb: effect source, source on VC, sub_1402d79a0 | 5 | 0 | 0 | D-PR/1400, D-PR/1401, DZ-BT07/030 +2 |
| 441 | mirrored | your unit in this unit's column becomes {STAND} by an ability (FightActStand 0x14033dd87) | dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | 5 | 0 | 0 | D-PR/1359, DZ-BT07/074, DZ-BT07/137 +2 |
| 444 | mirrored | this unit is placed on an RC with a token unit | dispatcher case 0x1402d52d6: this unit | 5 | 0 | 0 | D-PR/1126, D-PR/1127, DZ-BT10/017 +2 |
| 466 | mirrored | your opponent's unit moves to GC (FightActMoveGuardian 0x140316119) | dispatcher case 0x1402d5386: your opponent's card | 5 | 0 | 0 | DZ-BT11/105, DZ-SS11/009, DZ-SS11/FFR04 +2 |
| 560 | mirrored | mod engine (dzbt11_e3.c): your damage check revealed a card |  | 5 | 0 | 0 | DZ-BT09/EX08, DZ-BT11/EX03, DZ-BT11/EXS03 +2 |
| 582 | mirrored | mod engine: this unit was put on GC from an RC (intercept or an ability's move) |  | 5 | 0 | 0 | DZ-BT09/EX10, DZ-BT09/EX11, DZ-BT09/EX12 +2 |
| 590 | mirrored | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) |  | 5 | 0 | 1 | BT12/063, BT12/068, BT13/035 +2 |
| 591 | mirrored | mod engine: your unit is placed on VC in this unit's column |  | 5 | 0 | 1 | BT12/021, G-BT06/048, G-BT07/032 +1 |
| 944 | mirrored | mod engine (gc1.c, test build): your card is put into your drop zone from your damage zone (any cause) |  | 5 | 0 | 0 | G-BT07/026, G-BT07/052, G-BT09/045 +2 |
| 75 | mirrored | this card is put into the drop zone from the order zone | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT03/094, D-BT03/SP33, D-BT04/048 +1 |
| 86 | mirrored | your other unit attacks from the back row | dispatcher case 0x1402d5404: your OTHER card | 4 | 0 | 0 | D-SS02/010, D-SS02/SP10, DZ-BT10/059 +1 |
| 90 | mirrored | this unit boosts a grade 3 or greater unit (FightActBoost 0x1400e4ca1) | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-SS02/029, DZ-BT08/061, DZ-BT08/FR39 +1 |
| 95 | mirrored | a unit in this unit's column {STAND}s by an ability | dispatcher case 0x1402d545c: filters, column | 4 | 0 | 0 | D-BT05/031, DZ-BT05/110, DZ-BT10/073 +1 |
| 97 | mirrored | your rear-guard is put into soul by a vanguard's ability (0x14033666d; case 0x1402d62fa) | dispatcher case 0x1402d62fa: filters, effect source, source on VC | movzx eax, word ptr [r | 4 | 0 | 0 | D-BT04/005, D-BT04/SP05, D-PR/1271 +1 |
| 106 | mirrored | this card is discarded during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | D-BT11/026, D-BT11/FR19, D-LBT02/012 +1 |
| 125 | mirrored | this unit {STAND}s by an ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT05/073, D-BT11/068, DZ-BT05/060 +1 |
| 151 | mirrored | your card is put into your order zone other than from the drop zone | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | D-PR/340, DZ-BT04/027, DZ-BT04/FR17 +1 |
| 196 | mirrored | this unit is placed on RC from the deck by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT08/080, DZ-BT10/019, DZ-BT10/FR01 +1 |
| 209 | mirrored | this unit's attack hits a vanguard (damage step 0x1400d150c; grade compare on the vanguard hit) | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT09/057, DZ-BT02/023, DZ-BT02/FR09 +1 |
| 264 | mirrored | this card is put into soul from RC or hand | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | D-BT11/069, D-PR/1271, D-PR/1272 +1 |
| 268 | mirrored | this unit's attack hits a rear-guard | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 1 | BT01/004, BT01/S04, EB09/004 +1 |
| 332 | mirrored | your opponent's rear-guard is retired | dispatcher case 0x1402d5386: your opponent's card | 4 | 0 | 0 | DZ-BT03/005, DZ-BT03/FFR05, DZ-BT03/SEC02 +1 |
| 335 | mirrored | your unit is placed on RC | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | DZ-BT03/009, DZ-BT03/FFR09, DZ-BT03/SEC04 +1 |
| 347 | mirrored | end of the battle this unit attacked while boosted (grade / filter on the booster) | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | DZ-LBT01/006, DZ-LBT01/FFR06, DZ-LBT01/SR06 +1 |
| 353 | mirrored | this card is discarded by your own card during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | DZ-BT10/061, DZ-BT10/FR39, DZ-LBT01/058 +1 |
| 362 | mirrored | your card is discarded by a card's ability during your turn | dispatcher case 0x1402d6408: the source is your card, source check | movzx ecx, word ptr [ | 4 | 0 | 0 | DZ-LBT01/001, DZ-LBT01/FFR01, DZ-LBT01/LSR01 +1 |
| 383 | mirrored | your card is Armed (0x1400c234d) | dispatcher case 0x1402d52f0: your card (this one too) | 4 | 0 | 0 | DZ-BT04/019, DZ-BT04/FR01, DZ-BT04/SR04 +1 |
| 405 | mirrored | your unit is placed on RC in this unit's column by a vanguard's ability (0x14031576e, case 0x1402d5b5d) | dispatcher case 0x1402d5b5d: column | 4 | 0 | 0 | DZ-BT05/059, DZ-BT05/FR32, DZ-BT10/058 +1 |
| 425 | mirrored | your opponent's unit is placed on RC by a card's effect during your turn (dispatcher case 0x1402d5d47, gate base opponent / turn you; vgsim fires it with the effect placings, 2026-11-13: G-CMB01/039 Elro, DZ-BT06/054) | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 4 | 0 | 0 | DZ-BT06/054, DZ-BT06/FR18, G-BT11/035 +1 |
| 440 | mirrored | this card is bound from the order zone by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 4 | 0 | 0 | DZ-BT07/090, DZ-BT07/091, DZ-BT07/FR39 +1 |
| 453 | mirrored | this unit is rode upon during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 4 | 0 | 0 | DZ-BT08/010, DZ-BT08/FFR10, DZ-BT08/SEC04 +1 |
| 909 | mirrored | mod engine 10.6.95 (delete.c, BT16): your opponent's vanguard is deleted |  | 4 | 0 | 0 | BT16/050, BT16/120, G-CB06/016 +1 |
| 919 | mirrored | mod engine (gc1.c, test build): at the beginning of your opponent's main phase (58 re-fired to the other player) |  | 4 | 0 | 0 | G-BT05/033, G-CB03/010, G-CB03/S10 +1 |
| 1961 | mirrored | mod engine (gc1.c, test build): this unit {REST}s while an ability of its owner resolves (346 re-fired; gfix E5) |  | 4 | 0 | 0 | G-BT08/061, G-BT11/053, G-BT14/068 +1 |
| 79 | mirrored | this card is discarded during your battle phase | dispatcher case 0x1402d5f3f: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 3 | 0 | 0 | D-BT05/019, D-BT12/017, D-BT12/FR02 |
| 83 | mirrored | your other rear-guard attacks | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | D-BT04/117, G-TD13/004, G-TTD01/007 |
| 89 | mirrored | this unit is retired during your opponent's turn | dispatcher case 0x1402d5f9d: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | D-PR/156, D-SS02/026, DZ-BT11/EX16 |
| 137 | mirrored | your unit is placed on RC from the drop zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | BT06/062, D-BT06/022, D-BT06/FR02 |
| 139 | mirrored | your rear-guard is placed by a card's ability (rc_placed_events 0x14031580f; gate inferred) | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT06/026, D-BT06/FR10, G-TD09/014 |
| 170 | mirrored | your card is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT08/070, D-LBT03/015, D-LBT03/FFR15 |
| 177 | mirrored | this unit is retired from RC by a card's effect (0x140338dd2; either player's source) | dispatcher case 0x1402d577c: the source is your card, source check | 3 | 0 | 0 | D-BT07/080, DZ-BT11/072, DZ-BT12/109 |
| 195 | mirrored | this unit is placed on RC from the bind zone | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | D-BT08/017, D-BT08/FR01, G-TD09/011 |
| 248 | mirrored | your rear-guard attacks a vanguard from the back row | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT12/013, D-BT12/FFR13, D-BT12/SEC05 |
| 260 | mirrored | your other unit is placed on RC from the bind zone | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | D-BT11/018, D-BT11/FR03, G-BT05/041 |
| 261 | mirrored | your unit is placed on RC by your card's ability | dispatcher case 0x1402d58b6: the source is your card | 3 | 0 | 0 | D-BT12/031, D-BT12/FR27, FC02/027 |
| 286 | mirrored | your other unit attacks from the back row center | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | D-LBT04/030, D-LBT04/068, D-LBT04/FR13 |
| 313 | mirrored | your card is put into the drop zone from the order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT01/097, DZ-BT08/089, DZ-LBT01/069 |
| 326 | mirrored | your opponent's front row unit becomes {STAND} (FightActStand 0x14033dea6, dispatcher case 0x1402d539a) | dispatcher case 0x1402d539a: grade, filters, sub_140126030, sub_1402d8500 | 3 | 0 | 0 | D-PR/1398, D-PR/1399, DZ-BT02/113 |
| 327 | mirrored | your opponent's unit is placed on a front row RC (placed events 0x140315ae7) | dispatcher case 0x1402d539a: grade, filters, sub_140126030, sub_1402d8500 | 3 | 0 | 0 | D-PR/1398, D-PR/1399, DZ-BT02/113 |
| 334 | mirrored | this card is bound other than by a card with its name | dispatcher case 0x1402d5c45: effect source, cards_share_name | 3 | 0 | 0 | DZ-BT03/006, DZ-BT03/FFR06, DZ-BT03/SR10 |
| 339 | mirrored | your vanguard is attacked by your opponent's rear-guard | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT03/038, DZ-BT03/FR39, DZ-BT03/SR37 |
| 358 | mirrored | this unit attacks from the back row center | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 368 | mirrored | this card is put into soul from the deck during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | D-PR/864, DZ-BT10/050, DZ-BT10/FR16 |
| 380 | mirrored | your card is put into your order zone | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | D-BT09/025, D-BT09/FR17, DZ-BT07/136 |
| 384 | mirrored | this card is discarded by your vanguard's ability during your turn | dispatcher case 0x1402d62b9: turn / phase | movzx eax, word ptr [rdx + 0x33d8] | 3 | 0 | 0 | DZ-BT04/030, DZ-BT04/FR20, DZ-BT04/SR21 |
| 407 | mirrored | your other card is bound by your vanguard's ability (FightActBind) | dispatcher case 0x1402d5404: your OTHER card | 3 | 0 | 0 | DZ-BT05/012, DZ-BT05/FFR12, DZ-BT05/SR24 |
| 427 | mirrored | your card is put into soul by your card's ability | dispatcher case 0x1402d583e: the source is your card | 3 | 0 | 0 | DZ-BT06/008, DZ-BT06/FFR06, DZ-BT06/SR13 |
| 432 | mirrored | this unit is placed on RC | dispatcher case 0x1402d52d6: this unit | 3 | 0 | 0 | DZ-BT07/014, DZ-BT07/FFR14, DZ-BT07/SR30 |
| 450 | mirrored | your other rear-guard is bound during your turn | dispatcher case 0x1402d5ceb: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 3 | 0 | 0 | DZ-BT08/025, DZ-BT08/FR11, DZ-BT08/SR13 |
| 452 | mirrored | your vanguard with {i:34} attacks | dispatcher case 0x1402d52f0: your card (this one too) | 3 | 0 | 0 | DZ-BT08/009, DZ-BT08/FFR09, DZ-BT08/SR17 |
| 475 | mirrored | mod engine: your opponent discarded from hand by your card's ability during your ride phase |  | 3 | 0 | 0 | DZ-BT09/039, DZ-BT09/FR41, DZ-BT09/SR38 |
| 478 | mirrored | mod engine (markers.c): a unit was put on a circle with your Bomb marker |  | 3 | 0 | 0 | D-IB01/003, D-IB01/004, D-IB01/T01 |
| 479 | mirrored | mod engine: at the end of your opponent's turn, a unit is on a circle with your Bomb marker |  | 3 | 0 | 0 | D-IB01/002, D-IB01/003, D-IB01/T01 |
| 481 | mirrored | mod engine (dzbt10_e1.c): your vanguard was chosen by the ability of your card in your order zone |  | 3 | 0 | 0 | DZ-BT10/021, DZ-BT10/FR03, DZ-BT10/SR06 |
| 482 | mirrored | mod engine (dzbt10_e1.c): this unit was retired from GC by an ability (matched like 301) |  | 3 | 0 | 0 | DZ-BT10/002, DZ-BT10/FFR02, DZ-BT10/SR02 |
| 540 | mirrored | mod engine (dzbt11_e1.c): this card is bound by the ability of your vanguard |  | 3 | 0 | 0 | DZ-BT11/011, DZ-BT11/FFR11, DZ-BT11/SR23 |
| 552 | mirrored | mod engine (dzbt11_e2.c): this card was placed on RC from an order zone (shortcut: GC not fired) |  | 3 | 0 | 0 | DZ-BT11/028, DZ-BT11/FR18, DZ-BT11/SR19 |
| 613 | mirrored | mod engine (lbt02_e2.c): your card is put into soul from hand by your vanguard's ability, in your main phase |  | 3 | 0 | 0 | DZ-LBT02/008, DZ-LBT02/FFR08, DZ-LBT02/SR08 |
| 614 | mirrored | mod engine: your unit is placed on RC from soul by the ability of your vanguard |  | 3 | 0 | 0 | DZ-LBT02/011, DZ-LBT02/FFR11, DZ-LBT02/SR11 |
| 630 | mirrored | ours (README, lbt02_e4.c): never fired; the drive check resolves the first such {Drop} row of the checking player as an extra trigger effect before the trigger's own effects (Game._extra_trigger_effect) |  | 3 | 0 | 0 | DZ-LBT02/024, DZ-LBT02/FR04, DZ-LBT02/SR22 |
| 700 | mirrored | this card is put in the gauge zone by an [Arma Arms] ability (author's dzbt12_e1.c, fired by action 640) |  | 3 | 0 | 0 | DZ-BT12/026, DZ-BT12/FR11, DZ-BT12/SR14 |
| 912 | mirrored | mod engine (gpower.c, 10.6.158 test build): this unit's power is increased by an effect of your card (status-append hook; G-EB01/012, 024, 028) |  | 3 | 0 | 0 | G-EB01/012, G-EB01/024, G-EB01/028 |
| 945 | mirrored | mod engine (gc1.c, test build): this card is put into the drop zone from your damage zone |  | 3 | 0 | 0 | G-BT07/048, G-BT07/051, G-BT13/055 |
| 1951 | mirrored | mod engine (gc1.c, test build): your vanguard becomes blazing (action 18 gives it a keyword-54 row; first time this turn) |  | 3 | 0 | 0 | G-BT07/068, G-BT07/072, G-BT11/071 |
| 1962 | mirrored | mod engine (gc1.c gfix round 2, test build): your card is chosen by your opponent's card effect (359 re-fired) |  | 3 | 0 | 0 | G-BT08/041, G-BT12/018, G-BT13/043 |
| 36 | mirrored | your grade 0 unit attacks | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT02/059, D-PR/1256 |
| 122 | mirrored | this unit is retired from RC for the cost of your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 2 | 0 | 0 | D-PR/155, G-CMB01/025 |
| 138 | mirrored | this unit is put into soul by your card's ability (filters on the source) | dispatcher case 0x1402d57eb: filters, the source is your card, this unit | 2 | 0 | 0 | D-BT06/026, D-BT06/FR10 |
| 148 | mirrored | you soul blast N or more at the same time for your card's cost (soul_blast_act; trigger grade = count) | dispatcher case 0x1402d583e: the source is your card | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 167 | mirrored | end of the battle this unit's attack hit a vanguard | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-LBT03/040, D-LBT03/FR12 |
| 185 | mirrored | this unit in the {i:29} state attacks a vanguard | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT07/001, D-BT07/FFR01 |
| 188 | mirrored | your rear-guard is retired by an effect | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT08/051, D-BT08/FR33 |
| 190 | mirrored | this unit is placed on RC from the soul by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/062, D-BT11/069 |
| 197 | mirrored | a unit is placed in this unit's column during your battle phase | dispatcher case 0x1402d545c: filters, column | 2 | 0 | 0 | D-BT08/018, D-BT08/FR02 |
| 198 | mirrored | this unit is placed on a back row RC from the soul | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/020, D-BT08/FR08 |
| 200 | mirrored | this unit is placed on an RC with a unit (FightActCall; filter on that unit) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-BT08/030, D-BT08/FR29 |
| 211 | mirrored | a trigger unit is soul blasted for this card's cost | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | D-BT09/004, D-BT09/FFR04 |
| 233 | mirrored | your other card is unlocked (0x1400eafd1) | dispatcher case 0x1402d5404: your OTHER card | 2 | 0 | 0 | D-SS04/011, G-TD15/008 |
| 236 | mirrored | you play a normal order (grade compare) | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-BT10/091, D-BT10/093 |
| 238 | mirrored | your card is placed on RC from the order zone during the main phase (grade) | dispatcher case 0x1402d53f0: sub_1402d79a0 | 2 | 0 | 0 | D-PR/557, DZ-SS01/FFR06 |
| 240 | mirrored | your rear-guard is bound by this card's effect | dispatcher case 0x1402d572e: effect source | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 254 | mirrored | a card is bound by an effect of your card (gate 0x1402d6155: effect source owner; fire site inferred: every bind by an effect) | dispatcher case 0x1402d6155: effect source, owner | movzx eax, word ptr [rdx + 0x33d8] | 2 | 0 | 0 | D-BT11/062, G-BT02/025 |
| 262 | mirrored | this card is put into the order zone during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 2 | 0 | 0 | D-BT11/045, D-BT11/FR22 |
| 343 | mirrored | an attack hits a vanguard in the battle this unit boosted a vanguard (damage step 0x1400d1955, source = attacker) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | BT04/076, BT14/063 |
| 356 | mirrored | this card is put into soul by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 2 | 0 | 0 | DZ-LBT01/075, DZ-LBT01/082 |
| 370 | mirrored | this unit attacks a vanguard while not boosted | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-SS05/006, D-SS05/FFR02 |
| 394 | mirrored | this unit is put into the drop zone from RC during your opponent's turn (FightActPutDrop 0x140333e3c) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | BT07/067, BT07/071 |
| 416 | mirrored | this unit is put into the drop zone from RC during your battle phase (FightActPutDrop 0x140333e22) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | BT08/031, BT08/033 |
| 431 | mirrored | this unit is bound from RC by your vanguard's ability | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | DZ-BT07/084, DZ-BT07/FR31 |
| 442 | mirrored | this unit is placed on a front row RC during the battle phase | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | DZ-BT07/092, DZ-BT07/FR46 |
| 449 | mirrored | this gauge is discarded (0x140331698) | dispatcher case 0x1402d52d6: this unit | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 459 | mirrored | your unit is placed on RC during the battle phase (0x140315b0c, dispatcher case 0x1402d60f2) | dispatcher case 0x1402d60f2: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 2 | 0 | 0 | DZ-BT08/066, DZ-BT08/FR48 |
| 461 | mirrored | your card is put into your order zone outside the battle phase | dispatcher case 0x1402d52f0: your card (this one too) | 2 | 0 | 0 | D-PR/1515, DZ-BT08/108 |
| 477 | mirrored | mod engine: this card was Soul Blasted for the cost of your card's ability |  | 2 | 0 | 0 | DZ-BT09/059, DZ-BT09/FR37 |
| 480 | mirrored | mod engine (dzbt10_e1.c): this card was revealed from your deck and put into your hand by your card's ability |  | 2 | 0 | 0 | DZ-BT10/062, DZ-BT10/FR40 |
| 542 | mirrored | mod engine: your card is bound during your main phase |  | 2 | 0 | 0 | DZ-BT11/047, DZ-BT11/FR13 |
| 580 | mirrored | mod engine (dzbt11_e5.c): this unit is retired from a front-row RC by the ability of your vanguard |  | 2 | 0 | 0 | DZ-BT11/043, DZ-BT11/FR05 |
| 581 | mirrored | mod engine: your other unit is returned to hand from an RC in this unit's column |  | 2 | 0 | 0 | DZ-BT11/066, DZ-BT11/FR48 |
| 610 | mirrored | mod engine (lbt02_e2.c): this unit is put on GC from hand (shortcut: from the deck not fired) |  | 2 | 0 | 0 | DZ-LBT02/058, DZ-LBT02/FR36 |
| 906 | mirrored | mod engine: another of your units is placed on RC from the soul (otherev.c) |  | 2 | 0 | 0 | BT15/078, PR/0137 |
| 910 | mirrored | mod engine: your unit is placed on GC from your hand (otherev.c, 10.6.100) |  | 2 | 0 | 0 | FC02/013, G-BT10/043 |
| 917 | mirrored | mod engine (otherev.c, test build): your OTHER rear-guard is retired (put into the drop zone) for the cost of your card's ability (34 re-fired to the owner's cards; G-BT06/058 Abyss Summoner) |  | 2 | 0 | 0 | G-BT06/058, G-BT14/059 |
| 918 | mirrored | mod engine (gc1.c, test build): a rear-guard (either player's) is locked; with 0x103 = another rear-guard |  | 2 | 0 | 0 | G-BT05/035, G-TD15/008 |
| 948 | mirrored | mod engine (gc1.c, test build): this unit becomes charging (action 1949 amount 2) |  | 2 | 0 | 0 | G-BT09/036, G-BT09/081 |
| 1950 | mirrored | mod engine (gc1.c, test build): this card is put into the drop zone from your deck |  | 2 | 0 | 0 | G-BT08/089, G-CHB03/046 |
| 1953 | mirrored | mod engine (gc1.c, test build): your opponent's rear-guard is put into the drop zone by a card's effect (177 re-fired) |  | 2 | 0 | 0 | G-BT07/068, G-BT09/034 |
| 55 | mirrored | your grade 0 rear-guard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT03/060 |
| 62 | mirrored | your other rear-guard attacks from the back row | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-BT03/114 |
| 88 | mirrored | your rear-guard is retired during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-SS02/023 |
| 96 | mirrored | this unit is retired by your vanguard's ability during your turn | dispatcher case 0x1402d62b9: turn / phase | movzx eax, word ptr [rdx + 0x33d8] | 1 | 0 | 0 | D-BT05/032 |
| 103 | mirrored | this unit is placed on RC not by an ability | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-BT05/080 |
| 147 | mirrored | your unit boosts a vanguard (FightActBoost; your card, this one too) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT06/098 |
| 152 | mirrored | this card is chosen by your vanguard's ability | dispatcher case 0x1402d58ff: effect source, source on VC, this unit | 1 | 0 | 0 | D-PR/248 |
| 178 | mirrored | your vanguard attacks | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | D-BT07/079 |
| 221 | mirrored | end of the battle your other rear-guard in this unit's column attacked | dispatcher case 0x1402d545c: filters, column | 1 | 0 | 0 | D-PR/522 |
| 234 | mirrored | your other unit is placed on RC from the deck | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | D-BT10/085 |
| 235 | mirrored | your unit {STAND}s by your card's effect | dispatcher case 0x1402d58b6: the source is your card | 1 | 0 | 0 | D-BT10/086 |
| 258 | mirrored | this unit is placed on RC from the drop zone during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-BT12/092 |
| 280 | mirrored | this card is discarded by an ability during your turn (discard_act) | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | D-BT13/085 |
| 314 | mirrored | another of your units' attack hits a vanguard (damage step 0x1400d1610) | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | EB01/035 |
| 317 | mirrored | you draw a card | dispatcher case 0x1402d6672: no subject check | 1 | 0 | 0 | TD04/006 |
| 361 | mirrored | this unit boosts your own vanguard | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | D-SS11/111 |
| 371 | mirrored | your vanguard is placed during the battle phase | dispatcher case 0x1402d5f6b: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr | 1 | 0 | 0 | D-SS05/025 |
| 379 | mirrored | your vanguard is placed from the deck | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT04/118 |
| 381 | mirrored | your unit attacks from the back row center (grade) | dispatcher case 0x1402d52f0: your card (this one too) | 1 | 0 | 0 | DZ-BT04/099 |
| 382 | mirrored | your opponent's rear-guard is bound during your turn | dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT04/072 |
| 398 | mirrored | your other unit is attacked | dispatcher case 0x1402d5404: your OTHER card | 1 | 0 | 0 | DZ-BT05/090 |
| 404 | mirrored | your vanguard is placed during your turn | dispatcher case 0x1402d5ccc: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT05/117 |
| 410 | mirrored | this unit becomes hollowed (FightActAppendAdditional 0x14032b0ef: status 208 given) | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | DZ-SS03/007 |
| 411 | mirrored | this unit becomes hollowed other than during the battle phase (0x14032b127) | dispatcher case 0x1402d60d7: turn / phase | cmp dword ptr [rax + 0x33e0], 5 | 1 | 0 | 0 | DZ-SS03/006 |
| 413 | mirrored | at the end of the battle this unit boosted, and it was placed from the drop this turn (close step 0x1400d069c; sub_1402d8300: history 51 of this card) | dispatcher case 0x1402d6507: sub_1402d8300 | 1 | 0 | 0 | DZ-SS03/010 |
| 418 | mirrored | this unit boosts a unit attacking a vanguard (FightActBoost 0x1400e4eea, source = attacker) | dispatcher case 0x1402d52d6: this unit | 1 | 0 | 0 | BT08/067 |
| 419 | mirrored | the drive check of the vanguard this unit boosted reveals a card (trigger check 0x1400cb39d; grade compare) | dispatcher case 0x1402d56c2: sub_1402d74b0 | 1 | 0 | 0 | BT09/042 |
| 438 | mirrored | this unit is placed on RC from hand during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-BT07/100 |
| 460 | mirrored | your opponent's rear-guard {STAND}s during their battle phase | dispatcher case 0x1402d611b: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword  | 1 | 0 | 0 | DZ-BT08/114 |
| 464 | mirrored | this unit is bound from RC during your turn | dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | 1 | 0 | 0 | DZ-SS11/023 |
| 465 | mirrored | your unit is placed on RC from the drop zone by your card's effect | dispatcher case 0x1402d583e: the source is your card | 1 | 0 | 0 | DZ-SS11/029 |
| 470 | mirrored | mod engine: this unit became [Mental Pollution] during your turn |  | 1 | 0 | 0 | DZ-BT09/071 |
| 471 | mirrored | mod engine: a Bomb marker was removed from one of your opponent's circles |  | 1 | 0 | 0 | D-IB01/002 |
| 611 | mirrored | mod engine: your unit intercepts from another RC in this unit's column |  | 1 | 0 | 0 | DZ-LBT02/079 |
| 900 | mirrored | mod engine: during your turn, your opponent's card is put into the bind zone (oppbind.c) |  | 1 | 0 | 0 | BT13/050 |
| 905 | mirrored | mod engine: another of your units' attack hits a vanguard (otherev.c, 10.6.92) |  | 1 | 0 | 0 | BT14/056 |
| 941 | mirrored | mod engine (gc1.c, test build): a grade 3 or greater unit is placed on your opponent's VC (82 re-fired to the other player; G-zone rows hear it with circle 23: G-BT06/104 Twitterun) |  | 1 | 0 | 0 | G-BT06/104 |
| 949 | mirrored | mod engine (gc1.c, test build): your OTHER rear-guard becomes charging (action 1949 amount 2) |  | 1 | 0 | 0 | G-BT09/076 |
| 1952 | mirrored | mod engine (gc1.c, test build): any fighter's card is put into the bind zone (fired to both players) |  | 1 | 0 | 0 | G-BT07/101 |
| 1954 | mirrored | mod engine (gc1.c, test build): this card is put into the damage zone (any cause; gfix E1) |  | 1 | 0 | 0 | G-BT09/046 |
| 1960 | mirrored | mod engine (gc1.c, test build): your opponent puts a card on GC during the battle THIS unit attacked (428 re-fired) |  | 1 | 0 | 0 | G-BT09/079 |

## Condition kinds

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 24 | inferred | your damage >= your opponent's (heal) | case 0x1402e358f: calls sub_1402ef340 | 9 | 13 | 0 | BT06/045, BT06/052, D-BT01/025 +6 |
| 80 | inferred | this ability put a card into soul | case 0x1402e4513: calls sub_1402df470; imm 0xe | 32 | 5 | 0 | BT07/016, D-BT06/005, D-BT06/FFR05 +29 |
| 115 | inferred | the selector's cards all have different card names (0x1402ecba0) | case 0x1402e3d6f: calls sub_1402ecba0 | 31 | 3 | 0 | D-LBT04/071, D-PR/333, DZ-BT01/017 +28 |
| 164 | inferred | your center column attacked N+ times this turn | case 0x1402e7e69: calls history_query; imm 0x21 | 1 | 2 | 0 | D-SS06/007 |
| 338 | inferred | this unit has not become {STAND} this turn | case 0x1402e60fe: calls per_card_history; imm 0x2f | 7 | 1 | 0 | BT11/005, BT11/S05, DZ-BT07/090 +4 |
| 222 | inferred | you have a vanguard/rear-guard not of clan <count> | case 0x1402e4148: calls sub_1402ef150 | 28 | 0 | 6 | BT05/001, BT05/004, BT05/005 +25 |
| 1213 | missing |  |  | 9 | 0 | 0 | D-BT11/EX11, D-BT11/EX12, D-BT11/EX13 +6 |
| 1212 | missing |  |  | 8 | 0 | 0 | D-BT11/EX12, D-BT11/EX13, D-BT11/EX14 +5 |
| 141 | missing |  | case 0x1402e4747: calls sub_1402df470; imm 0x15 | 5 | 0 | 0 | D-BT09/069, D-PR/520, DZ-BT07/047 +2 |
| 153 | missing |  | case 0x1402e4782: calls sub_1402df470; imm 0x19 | 5 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +2 |
| 209 | missing |  | case 0x1402e536c: calls sub_140150c10; imm 0xcc8 | 5 | 0 | 0 | D-LBT04/002, D-LBT04/059, D-LBT04/077 +2 |
| 334 | missing |  | case 0x1402e5170: calls sub_14014c250; imm 0x34 | 4 | 0 | 0 | DZ-BT07/001, DZ-BT07/FFR01, DZ-BT07/SEC01 +1 |
| 339 | inferred | the number of your RCs with a (Dragontree) marker <cmp> count (0x1402e3c30; the position group 0x10 read as 'with your markers' from the card, not from sub_140120040) | case 0x1402e3c30: calls sub_14011f900, sub_140120050, sub_140120040, sub_14011f9c0, ecompa | 4 | 0 | 0 | DZ-BT07/019, DZ-BT07/FFR19, DZ-BT07/SEC06 +1 |
| 116 | missing |  | case 0x1402e458f: calls sub_1402df4e0; imm 0x11 | 3 | 0 | 0 | D-LBT03/003, D-LBT03/FFR03, D-LBT03/LSR03 |
| 205 | missing |  | case 0x1402e4afb: calls sub_14014c250; imm 0x16 | 3 | 0 | 0 | D-LBT04/006, D-LBT04/FFR06, D-LBT04/MSP02 |
| 229 | missing |  | case 0x1402e55ad: calls sub_140150c10; imm 0xcc8 | 3 | 0 | 0 | DZ-BT02/027, DZ-BT02/FR17, DZ-BT02/SR18 |
| 253 | missing |  | case 0x1402e4cf7: calls sub_1402df770 | 3 | 0 | 0 | DZ-BT03/028, DZ-BT03/FR14, DZ-BT03/SR17 |
| 258 | missing |  | case 0x1402eae28: calls sub_1402e1f10; imm 0x31 | 3 | 0 | 0 | DZ-BT03/034, DZ-BT03/FR30, DZ-BT03/SR30 |
| 273 | missing |  | case 0x1402e48bb: calls sub_14014c240; imm 0x20 | 3 | 0 | 0 | DZ-LBT01/044, DZ-LBT01/FR22, DZ-LBT01/SR41 |
| 277 | missing |  | case 0x1402e41c4: calls sub_1402f1a30 | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 289 | missing |  | case 0x1402e5c05: calls history_record_match; imm 0xd | 3 | 0 | 0 | DZ-BT04/012, DZ-BT04/FFR12, DZ-BT04/SR24 |
| 290 | missing |  | case 0x1402e5c8f: calls history_record_match; imm 0xd | 3 | 0 | 0 | DZ-BT04/012, DZ-BT04/FFR12, DZ-BT04/SR24 |
| 304 | missing |  | case 0x1402e3b9c: calls sub_14011f900, sub_140126e60, sub_140120050, sub_140120040, sub_14 | 3 | 0 | 0 | DZ-BT05/020, DZ-BT05/FR01, DZ-BT05/SR04 |
| 307 | missing |  | case 0x1402e495b: calls sub_1402df470; imm 0x30 | 3 | 0 | 0 | DZ-BT05/039, DZ-BT05/FR36, DZ-BT05/SR36 |
| 309 | missing |  | case 0x1402e4983: calls sub_1402df470; imm 0x32 | 3 | 0 | 0 | DZ-BT05/033, DZ-BT05/FR26, DZ-BT05/SR27 |
| 316 | missing |  | case 0x1402e5d1b: calls history_record_match | 3 | 0 | 0 | DZ-BT05/034, DZ-BT05/FR27, DZ-BT05/SR28 |
| 317 | missing |  | case 0x1402e5d9b: calls history_record_match | 3 | 0 | 0 | DZ-BT05/034, DZ-BT05/FR27, DZ-BT05/SR28 |
| 337 | missing |  | case 0x1402e3f80: calls sub_1402eb860 | 3 | 0 | 0 | DZ-BT07/014, DZ-BT07/FFR14, DZ-BT07/SR30 |
| 1555 | missing |  |  | 3 | 0 | 0 | G-BT14/001 |
| 52 | missing |  | case 0x1402e547a: calls .?AVBlockAllocator@?$LcStackFlipAllocator@VLcThreadEventDisable@lc | 2 | 0 | 0 | D-BT03/007, D-BT03/SP07 |
| 67 | missing |  | case 0x1402e4453: calls sub_14014e360 | 2 | 0 | 0 | D-BT04/025, D-BT04/SP25 |
| 68 | missing |  | case 0x1402e448c: calls sub_14014e360 | 2 | 0 | 0 | D-BT04/025, D-BT04/SP25 |
| 74 | missing |  | case 0x1402e3a00: calls sub_1400abe10, ecompare | 2 | 0 | 0 | D-BT04/008, D-BT04/SP08 |
| 105 | missing |  | case 0x1402e455b: calls sub_1402df4e0 | 2 | 0 | 0 | D-BT06/031, D-BT06/FR23 |
| 106 | missing |  | case 0x1402e3d20: calls sub_1402f2090 | 2 | 0 | 0 | D-BT06/033, D-BT06/FR29 |
| 107 | missing |  | case 0x1402e58b0: calls sub_1402e30a0; imm 0x40 | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 111 | missing |  | case 0x1402e457a: calls sub_1402df470; imm 0x10 | 2 | 0 | 0 | D-BT06/015, D-BT06/FFR15 |
| 123 | missing |  | case 0x1402e45f2: calls sub_1402df470; imm 0x12 | 2 | 0 | 0 | D-BT07/018, D-BT07/FR03 |
| 144 | missing |  | case 0x1402e475a: calls sub_1402df470; imm 0x17 | 2 | 0 | 0 | D-BT09/023, D-BT09/FR11 |
| 154 | missing |  | case 0x1402e5a4b: calls history_record_match | 2 | 0 | 0 | D-BT10/030, D-BT10/FR27 |
| 157 | missing |  | case 0x1402e3ed1: calls fighter_of, sub_140133870, sub_140112a30; imm 0x1c, 0x6f | 2 | 0 | 0 | D-BT10/020, D-BT10/FR09 |
| 182 | missing |  | case 0x1402e5acb: calls history_record_match; imm 0xd, 0x4b | 2 | 0 | 0 | D-BT12/031, D-BT12/FR27 |
| 234 | missing |  | case 0x1402e4bf7: calls sub_14014c250 | 2 | 0 | 0 | D-PR/551, DZ-BT02/071 |
| 237 | missing |  | case 0x1402eadce: calls sub_1402e1f10; imm 0x34 | 2 | 0 | 0 | DZ-BT02/097, DZ-BT05/099 |
| 248 | missing |  | case 0x1402eac89: calls sub_1402e2550 | 2 | 0 | 0 | DZ-BT03/127, DZ-BT03/128 |
| 268 | missing |  | case 0x1402e4e40: calls sub_14014c250; imm 0x2a | 2 | 0 | 0 | DZ-BT03/068, DZ-BT03/FR19 |
| 283 | missing |  | case 0x1402e5673: calls sub_140150c10; imm 0xcf0 | 2 | 0 | 0 | D-SS05/014, D-SS05/FFR10 |
| 285 | missing |  | case 0x1402e4fe3: calls sub_14014c250; imm 0x1b | 2 | 0 | 0 | D-LBT04/049, D-LBT04/FR32 |
| 299 | missing |  | case 0x1402e4228: calls sub_1402f0720 | 2 | 0 | 0 | DZ-BT05/046, DZ-BT05/FR07 |
| 330 | missing |  | case 0x1402e5f85: calls fighter_of, sub_1401346b0; imm 0x1c | 2 | 0 | 0 | DZ-BT07/084, DZ-BT07/FR31 |
| 331 | missing |  | case 0x1402e3a5f: calls sub_1402ed820 | 2 | 0 | 0 | DZ-BT07/085, DZ-BT07/FR32 |
| 363 | missing |  | case 0x1402e565d: calls sub_1402e1c10 | 2 | 0 | 0 | DZ-SS11/009, DZ-SS11/FFR04 |
| 1240 | missing |  |  | 2 | 0 | 0 | DZ-BT05/EX09, DZ-BT05/EX10 |
| 1556 | missing |  |  | 2 | 0 | 0 | G-BT14/001 |
| 21 | missing |  | case 0x1402e42d2: calls sub_1402df470 | 1 | 0 | 0 | D-BT01/053 |
| 38 | missing |  | case 0x1402e374a: calls sub_1402ef570 | 1 | 0 | 0 | D-BT02/100 |
| 40 | missing |  | case 0x1402e3761: calls sub_1402ef570 | 1 | 0 | 0 | D-BT02/100 |
| 75 | missing |  | case 0x1402e3637: calls sub_1402e3150 | 1 | 0 | 0 | D-BT04/092 |
| 109 | missing |  | case 0x1402e6317: calls sub_1402f0f60 | 1 | 0 | 0 | D-PR/248 |
| 110 | missing |  | case 0x1402e47aa: calls sub_1402df4e0; imm 0x1a | 1 | 0 | 0 | D-PR/1000 |
| 118 | missing |  | case 0x1402e45b1: calls sub_14014e2d0 | 1 | 0 | 0 | D-BT07/082 |
| 120 | missing |  | case 0x1402e7c52: calls sub_1402e2100 | 1 | 0 | 0 | D-BT07/075 |
| 135 | missing |  | case 0x1402eafc4: calls sub_140126e60, sub_1402e2340; imm 0x26 | 1 | 0 | 0 | D-BT08/061 |
| 167 | missing |  | case 0x1402e4026: calls sub_1402ec9b0 | 1 | 0 | 0 | D-LBT04/067 |
| 185 | missing |  | case 0x1402ea383: calls sub_1402e31c0 | 1 | 0 | 0 | D-BT11/098 |
| 243 | missing |  | case 0x1402e5b8b: calls sub_1402e30a0; imm 0x40 | 1 | 0 | 0 | DZ-BT02/086 |
| 249 | missing |  | case 0x1402ead43: calls sub_1402e1f10 | 1 | 0 | 0 | DZ-BT03/127 |
| 310 | missing |  | case 0x1402e5fcc: calls sub_14014f400; imm 0x6c, 0x12 | 1 | 0 | 0 | DZ-BT05/120 |
| 313 | missing |  | case 0x1402e4996: calls sub_14014def0, sub_14014d840 | 1 | 0 | 0 | DZ-BT05/101 |
| 1096 | missing |  |  | 1 | 0 | 0 | G-BT14/001 |
| 1225 | missing |  |  | 1 | 0 | 0 | D-BT12/EX06 |
| 5 | mirrored | a matching card is in the zone | case 0x1402e34c0: calls sub_1402f23a0 | 6325 | 116 | 28 | BT01/002, BT01/007, BT01/010 +5265 |
| 1 | mirrored | you went second | case 0x1402e3474 | 187 | 113 | 0 | D-BT01/062, D-BT01/076, D-BT01/087 +184 |
| 7 | mirrored | number of matching cards compared with count | case 0x1402e34f2: calls sub_1402f23a0, ecompare | 2315 | 111 | 10 | BT01/018, BT01/055, BT02/007 +2120 |
| 6 | mirrored | no matching card in the zone | case 0x1402e34d9: calls sub_1402f23a0 | 578 | 36 | 7 | BT01/004, BT01/008, BT01/020 +548 |
| 9 | mirrored | you persona rode this turn | case 0x1402e6b57: calls history_query | 119 | 27 | 0 | D-BT01/008, D-BT01/SP08, D-BT02/007 +116 |
| 76 | mirrored | this ability's results include a deck search (result type 0xb) | case 0x1402e44da: calls sub_1402df470; imm 0xb | 86 | 23 | 0 | BT16/002, BT16/L03, BT16/S02 +83 |
| 45 | mirrored | this ability called a card (to RC or GC), any earlier step (result type 3) | case 0x1402e4387: calls sub_1402df470 | 136 | 18 | 0 | BT12/002, BT12/S02, D-BT03/019 +133 |
| 97 | mirrored | you did not ride this turn | case 0x1402e9778: calls sub_1402e1e70; imm 0x10 | 14 | 18 | 0 | D-BT08/033, D-PR/1014, D-PR/328 +10 |
| 22 | mirrored | you played an order this turn | case 0x1402e6dcd: calls history_query | 40 | 14 | 0 | D-BT01/050, D-BT01/111, D-BT01/SP36 +34 |
| 18 | mirrored | option k was chosen | case 0x1402e3778; imm 0xc00, 0xbf4, 0x1974 | 83 | 11 | 0 | BT02/007, BT02/S07, D-BT02/013 +80 |
| 4 | mirrored | you are in Final Rush or Final Burst (fighter status 10 / 111, 0x140127580) | case 0x1402e34a2: calls sub_140127580 | 63 | 11 | 0 | D-BT01/004, D-BT01/014, D-BT01/035 +58 |
| 72 | mirrored | the number of different card names among the selector's cards <cmp> count (0x1402ec370 / 0x140316920) | case 0x1402e39d9: calls sub_1402ec370 | 94 | 9 | 0 | D-BT05/008, D-BT05/016, D-BT05/023 +73 |
| 242 | mirrored | this ability's results do not include chosen (result type 0x1a) | case 0x1402e4c77: calls sub_14014c250; imm 0x1a | 5 | 9 | 0 | D-PR/1416, D-SS05/001, DZ-LBT02/015 +2 |
| 104 | mirrored | no history CounterCharge this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9807: calls sub_1402e1e70; imm 0x25 | 53 | 8 | 0 | D-BT06/026, D-BT06/FR10, D-BT07/040 +50 |
| 53 | mirrored | your attacks this turn (history 27) <cmp> count | case 0x1402e74e1: calls history_query; imm 0x1b | 177 | 7 | 2 | BT08/005, BT08/006, BT08/007 +154 |
| 1000 | mirrored | mod engine: this turn's history records (subject = type, subject_value = flags) <cmp> count |  | 137 | 7 | 0 | D-BT12/EX19, D-PR/1441, D-PR/1442 +134 |
| 69 | mirrored | this ability's results do not include Retreat (result type 0x8) | case 0x1402e44c5: calls sub_1402df470 | 42 | 7 | 0 | D-BT05/005, D-BT05/10thSEC01, D-BT05/SP05 +39 |
| 34 | mirrored | history OpponentRearguardRetreat <cmp> count | case 0x1402e704f: calls history_query | 14 | 7 | 0 | D-BT01/002, D-BT01/SP02, D-BT02/013 +11 |
| 95 | mirrored | history PlayOrder this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9650: calls sub_1402e1e70 | 108 | 6 | 0 | D-BT11/002, D-BT11/003, D-BT11/006 +100 |
| 86 | mirrored | the selector's unit attacked <cmp> count times this turn (history 0x1B AttackNum) | case 0x1402e6177: calls sub_1402f1580; imm 0x1b | 33 | 6 | 0 | D-BT05/022, D-BT05/025, D-BT05/027 +28 |
| 1350 | mirrored | mod engine 10.6.189 (lookback.c, their 142): marker; step 0's other conditions are checked when the AUTO triggers |  | 27 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +24 |
| 218 | mirrored | history PersonaRide this turn | case 0x1402e6bd1: calls history_query | 58 | 5 | 0 | D-PR/1283, D-PR/1284, D-PR/1385 +55 |
| 19 | mirrored | this ability's results include AppendHand (result type 0x0) | case 0x1402e42af: calls sub_1402df470 | 57 | 5 | 0 | BT15/028, D-BT07/004, D-BT07/FFR04 +54 |
| 217 | mirrored | you did not play an order this turn | case 0x1402e6e4d: calls history_query | 21 | 5 | 0 | DZ-BT02/021, DZ-BT02/025, DZ-BT02/030 +18 |
| 282 | mirrored | a card this ability revealed passes the subject pair (result 0x1C) | case 0x1402e4ebe: calls sub_14014c250; imm 0x1c | 18 | 5 | 0 | D-BT11/003, D-BT11/006, D-BT11/012 +15 |
| 8 | mirrored | the number of the selector's cards (+ status 177 for a Mythiarq ability) <cmp> count (0x1402f23a0) | case 0x1402e34f2: calls sub_1402f23a0, ecompare | 5 | 5 | 0 | D-BT01/007, D-BT01/044, D-BT01/097 +2 |
| 43 | mirrored | (yours - count) <cmp> your opponent's, same query | case 0x1402e37dd: calls query_init, build_card_query, sub_140126e60, sub_14011aff0, query_ | 124 | 4 | 3 | BT01/035, BT01/041, BT01/068 +115 |
| 28 | mirrored | this ability put a card into the deck (result type 0x24) | case 0x1402e4331: calls sub_1402df470; imm 0x24 | 40 | 4 | 0 | BT15/014, BT15/S10, D-BT01/046 +37 |
| 11 | mirrored | the battle number <cmp> count | case 0x1402e3550: calls ecompare | 32 | 4 | 0 | BT09/011, BT09/026, BT09/028 +29 |
| 206 | mirrored | history DriveCheck this turn (opponent's), card filter 4=2 | case 0x1402e85d1: calls sub_140126e60, sub_1402e1ed0; imm 0xe | 20 | 4 | 0 | D-SS05/005, D-SS05/006, D-SS05/007 +17 |
| 207 | mirrored | history DamageCheck this turn (opponent's), card filter 4=2 | case 0x1402e8661: calls sub_140126e60, sub_1402e1ed0; imm 0xf | 20 | 4 | 0 | D-SS05/005, D-SS05/006, D-SS05/007 +17 |
| 98 | mirrored | the sum of the grades of the selector's cards <cmp> count (0x1402f1810) | case 0x1402e3cbe: calls sub_1402f1810 | 16 | 4 | 0 | D-BT10/026, D-BT10/FR19, D-BT12/081 +13 |
| 12 | mirrored | a card of the query is a unit (sub_1402f1c50: card_unit_kind_is 1) | case 0x1402e364c: calls sub_1402f1c50 | 12 | 4 | 0 | D-BT02/104, D-BT02/SP38, D-BT12/011 +9 |
| 23 | mirrored | this ability's results do not include Discard (result type 0x2) | case 0x1402e42fa: calls sub_1402df470 | 8 | 4 | 0 | D-BT01/111, D-BT01/SP37, DZ-BT01/128 +5 |
| 215 | mirrored | your vanguard was placed in the ride phase this turn | case 0x1402e9dfc: calls sub_1402e1e70; imm 0x29 | 6 | 4 | 0 | D-PR/690, D-PR/761, D-PR/763 +3 |
| 42 | mirrored | history SelfRearguardRetreat this turn | case 0x1402e7255: calls history_query | 3 | 4 | 0 | D-BT02/046, D-BT02/SP37, DZ-BT12/073 |
| 152 | mirrored | it is your battle phase (game+0x33d8 == you, +0x33e0 == 5) | case 0x1402e3e38 | 52 | 3 | 0 | BT16/002, BT16/L03, BT16/S02 +49 |
| 208 | mirrored | this ability's results include CounterBlast (result type 0x7) | case 0x1402e4b79: calls sub_14014c250 | 32 | 3 | 0 | D-BT11/EX11, D-BT11/EX12, D-BT11/EX13 +29 |
| 60 | mirrored | this ability's results do not include AppendHand (result type 0x0) | case 0x1402e440c: calls sub_1402df470 | 30 | 3 | 0 | D-BT05/002, D-BT05/051, D-BT05/SP02 +27 |
| 77 | mirrored | the query's last card (none: this card) is a unit on RC (sub_1401190b0) | case 0x1402e3a37: calls sub_1402edc50 | 30 | 3 | 0 | D-BT12/003, D-BT12/006, D-BT12/009 +27 |
| 89 | mirrored | a card of the query has critical <cmp> count (sub_1402ec570) | case 0x1402e3aa4: calls sub_1402ec570 | 30 | 3 | 0 | D-BT12/039, D-BT12/058, D-BT12/FR07 +27 |
| 33 | mirrored | this ability did not call a card (no result type 3) | case 0x1402e435f: calls sub_1402df470 | 21 | 3 | 0 | D-BT01/061, D-BT12/011, D-BT12/FFR11 +18 |
| 39 | mirrored | a card in the zone has grade <cmp> count | case 0x1402e36c6: calls sub_1402eeaf0 | 17 | 3 | 2 | BT02/042, BT05/043, BT09/071 +14 |
| 183 | mirrored | the query's last card (none: this card) is on GC (sub_1402eda40: position 7) | case 0x1402e40ba: calls sub_1402eda40 | 15 | 3 | 0 | D-BT12/003, D-BT12/006, D-BT12/009 +12 |
| 83 | mirrored | this unit is on the back row center | case 0x1402e3a4b: calls sub_1402ed820 | 13 | 3 | 0 | D-BT10/009, D-BT10/047, D-BT10/FFR09 +10 |
| 93 | mirrored | this ability's results include PutOrderZone from the hand (result type 0xf) | case 0x1402e4548: calls sub_1402df470; imm 0xf | 13 | 3 | 0 | D-BT07/069, D-BT07/073, D-PR/1010 +10 |
| 125 | mirrored | the event was caused by your card's ability (record type 5, flags 9; 0x1402e592a) | case 0x1402e592a: calls history_record_match | 13 | 3 | 0 | D-BT13/049, D-BT13/FR29, D-SS03/011 +10 |
| 139 | mirrored | the last card the selector finds has history EntryRearguard this turn | case 0x1402e640d: calls per_card_history; imm 0x32 | 5 | 3 | 0 | D-LBT04/012, D-LBT04/FFR12, D-LBT04/LSR06 +2 |
| 84 | mirrored | a card the selector finds (this unit) is "Friends" (status 62, 0x1402ee6c0) | case 0x1402e3a75: calls sub_1402ee6c0 | 4 | 3 | 0 | D-LBT02/048, D-LBT03/066, DZ-LBT01/055 +1 |
| 87 | mirrored | you rode from card 0xafa this turn (sub_1402f1580: history 0x28 RidedEntryVanguard + card-id pair) | case 0x1402e61d9: calls sub_1402f1580; imm 0x28, 0xafa | 2 | 3 | 0 | D-BT05/010, D-BT05/SP10 |
| 88 | mirrored | you rode from card 0xaf9 this turn (the same, 0x1402e6278) | case 0x1402e6278: calls sub_1402f1580; imm 0x28, 0xaf9 | 2 | 3 | 0 | D-BT05/011, D-BT05/SP11 |
| 233 | mirrored | history Entry this turn (query flags 0xd), source filter 8=20 | case 0x1402e8baf: calls sub_1402e1ed0; imm 0x31, 0xd, 0x14 | 2 | 3 | 0 | DZ-BT02/058, DZ-BT02/FR32 |
| 160 | mirrored | this ability's results include Reveal (result type 0x1c) | case 0x1402e47cc: calls sub_1402df470; imm 0x1c | 191 | 2 | 1 | BT02/069, BT06/004, BT06/005 +188 |
| 148 | mirrored | this ability's results include Ride (result type 0x18) | case 0x1402e476f: calls sub_1402df470; imm 0x18 | 51 | 2 | 0 | D-BT09/097, D-BT10/036, D-BT10/FR41 +48 |
| 27 | mirrored | your World is Abyssal Dark Night (fighter_has_world 2: player status 0x13) | case 0x1402e3624: calls sub_1402e3150 | 43 | 2 | 0 | D-BT01/005, D-BT01/039, D-BT01/040 +30 |
| 227 | mirrored | the number of this ability's PutSoul (0x1f) results <cmp> count (sub_1402df4e0, type 0x1f) | case 0x1402e4899: calls sub_1402df4e0; imm 0x1f | 31 | 2 | 0 | DZ-BT02/005, DZ-BT02/FFR05, DZ-BT02/SR09 +28 |
| 14 | mirrored | no history PersonaRide this turn | case 0x1402e6c4b: calls history_query | 25 | 2 | 0 | D-BT02/020, D-BT02/SP20, D-BT03/DSR01 +22 |
| 26 | mirrored | your World is Dark Night (fighter_has_world 1: player status 0x12) | case 0x1402e35e6: calls fighter_of, fighter_has_world; imm 0x1c | 21 | 2 | 0 | D-BT01/005, D-BT01/084, D-BT01/SP05 +16 |
| 328 | mirrored | this ability's results include EnergyBlast (result type 0x31) | case 0x1402e50f2: calls sub_14014c250; imm 0x31 | 14 | 2 | 0 | DZ-BT11/118, DZ-BT12/033, DZ-BT12/FR27 +11 |
| 235 | mirrored | the number of this ability's PutSoul results <cmp> count (sub_1402df4e0, type 0xe) | case 0x1402e4526: calls sub_1402df4e0; imm 0xe | 13 | 2 | 0 | DZ-BT02/079, DZ-BT02/083, G-BT13/022 +10 |
| 99 | mirrored | a card of the query (none: this card) has master byte +0x6C set (sub_1402ee8e0 -> 0x1402777d0) | case 0x1402e3ce5: calls sub_1402ee8e0 | 11 | 2 | 0 | D-BT08/054, D-BT08/064, D-BT08/076 +8 |
| 25 | mirrored | every card in your order zone is a World (0x1402e0ea0) | case 0x1402e351b: calls sub_1402e0ea0 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 126 | mirrored | history EitherRearguardPutDeckBottom this turn | case 0x1402eaf45: calls sub_1402e1ed0; imm 0x13 | 5 | 2 | 0 | D-SS03/005, D-SS03/010, DZ-BT11/026 +2 |
| 17 | mirrored | a card of the query is Armed (sub_1402ecf60: sub_140134e30 > 0) | case 0x1402e35ab: calls sub_1402ecf60 | 4 | 2 | 0 | D-BT04/SP37, D-PR/1332, D-SD06/002 +1 |
| 48 | mirrored | this ability's results include Imprison (result type 0x5) | case 0x1402e439a: calls sub_1402df470 | 4 | 2 | 0 | D-BT03/084, DZ-BT02/008, DZ-BT02/FFR08 +1 |
| 54 | mirrored | the order played was Alchemagic (the event list's record type 1, 0x1402e5720) | case 0x1402e5720: calls history_record_match | 4 | 2 | 0 | D-BT03/010, D-BT03/SP10, D-BT04/015 +1 |
| 82 | mirrored | history Singing (query flags 0x5) this turn | case 0x1402e78af: calls history_query; imm 0x11 | 4 | 2 | 0 | D-LBT01/009, D-LBT01/020, D-LBT01/SP09 +1 |
| 220 | mirrored | it is not your battle phase (0x1402e3e58) | case 0x1402e3e58 | 4 | 2 | 0 | DZ-BT01/012, DZ-BT01/FFR12, DZ-BT01/SR24 +1 |
| 276 | mirrored | history EnergyBlast this turn (query flags 0x129) <cmp> count (count 0: any) | case 0x1402eaa06: calls sub_1402e1e70; imm 0x4a, 0x129 | 4 | 2 | 0 | DZ-BT08/FFR01, DZ-BT08/SEC01, DZ-BT08/SR01 +1 |
| 29 | mirrored | a card this ability called has grade <cmp> count (sub_1402dfc70: results type 3, record +0x2c) | case 0x1402e4344: calls sub_1402dfc70 | 2 | 2 | 0 | D-BT01/007, D-BT01/SP07 |
| 65 | mirrored | history Ride this turn, card filter 18=3 | case 0x1402e767b: calls sub_1402e1ed0; imm 0x10, 0x12 | 2 | 2 | 0 | D-BT05/077, D-TD03/001 |
| 73 | mirrored | the order played was NOT Alchemagic (0x1402e57a0) | case 0x1402e57a0 | 2 | 2 | 0 | D-BT04/015, D-BT04/SP15 |
| 78 | mirrored | this ability's results include Call in the battle phase (result type 0xc) | case 0x1402e44ed: calls sub_1402df470; imm 0xc | 2 | 2 | 0 | D-LBT02/022, D-LBT02/SP22 |
| 224 | mirrored | history EntryRearguard this turn (query flags 0xd), source filter 2=112 | case 0x1402e898a: calls sub_1402e1ed0; imm 0x32, 0xd, 0x70 | 2 | 2 | 0 | DZ-BT01/063, DZ-BT01/FR29 |
| 10 | mirrored | the highest power in the zone (0 if none) <cmp> count | case 0x1402e3529: calls sub_1402ef7a0 | 94 | 1 | 1 | BT03/020, BT03/S12, BT04/004 +88 |
| 85 | mirrored | a card the selector finds has only clan `count` (0x1402ef150) | case 0x1402e3a89: calls sub_1402ef150 | 74 | 1 | 0 | D-BT05/006, D-BT05/SP06, D-PR/1271 +42 |
| 168 | mirrored | this ability's results do not include Reveal (result type 0x1c) | case 0x1402e4827: calls sub_1402df470; imm 0x1c | 64 | 1 | 0 | D-BT11/085, D-BT12/035, D-BT12/070 +61 |
| 1124 | mirrored | mod engine (dzbt11_e3.c): option `count` was picked in this resolution |  | 38 | 1 | 0 | D-PR/1273, D-PR/1274, D-PR/1390 +35 |
| 100 | mirrored | the number of different grades among the selector's cards <cmp> count (0x1402ec7c0) | case 0x1402e3cf9: calls sub_1402ec7c0 | 25 | 1 | 0 | D-BT07/006, D-BT07/038, D-BT07/FFR06 +22 |
| 288 | mirrored | the last card the selector finds has history Select this turn (query flags 0xd), source filter 2=150, source filter 18=3 | case 0x1402e668e: calls per_card_history; imm 0x4b, 0xd, 0x96, 0x12 | 25 | 1 | 0 | D-PR/1143, D-PR/1269, D-PR/1270 +22 |
| 44 | mirrored | the query's last card (none: this card) is the boosted attacker (sub_1402ebf40; 47 = not) | case 0x1402e38b1: calls sub_1402ebf40 | 23 | 1 | 0 | D-BT02/088, D-SS02/028, G-BT01/012 +20 |
| 1001 | mirrored | mod engine: not condition 1000 |  | 20 | 1 | 0 | D-PR/1385, D-PR/1513, DZ-BT10/053 +17 |
| 1025 | mirrored | mod engine (dzbt10_e4.c): this turn's history like 1000, the filters on the SOURCE card |  | 19 | 1 | 0 | D-BT10/009, D-BT10/FFR09, DZ-BT09/EX09 +16 |
| 204 | mirrored | the number of orders you played this turn <cmp> count (sub_140135b70: fighter +0x9a10) | case 0x1402e40f8: calls fighter_of, sub_140135b70, ecompare; imm 0x1c | 17 | 1 | 0 | D-LBT04/005, D-LBT04/026, D-LBT04/FFR05 +14 |
| 132 | mirrored | this ability's results include Stand (result type 0x13) | case 0x1402e46b9: calls sub_1402df470; imm 0x13 | 16 | 1 | 0 | D-BT08/016, D-BT08/FFR16, D-PR/1121 +13 |
| 143 | mirrored | you are in Final Burst (fighter status 111, sub_1402e0a20) | case 0x1402e3dcb: calls sub_1402e0a20 | 16 | 1 | 0 | D-BT09/005, D-BT09/024, D-BT09/DSR01 +11 |
| 193 | mirrored | a card the selector finds is in the {i:35} state (status 145, 0x1402f0b40) | case 0x1402e40ce: calls sub_1402f0b40 | 15 | 1 | 0 | D-BT13/034, D-BT13/090, D-BT13/FR34 +8 |
| 272 | mirrored | no history RearguardAttackBattleDriveCheck this turn | case 0x1402e8eb6: calls history_query; imm 0x49 | 15 | 1 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 +12 |
| 36 | mirrored | history Alchemagic this turn | case 0x1402e7157: calls history_query | 13 | 1 | 0 | D-BT02/051, D-BT04/029, D-BT04/SP29 +10 |
| 102 | mirrored | you rode by a card's effect this turn (any ability) | case 0x1402e7a6d: calls sub_1402e1ed0; imm 0x10 | 13 | 1 | 1 | BT03/007, BT03/036, BT03/038 +10 |
| 112 | mirrored | the selector's card (none: this card) is in the {i:29} state (0x1402f0d50, card_state_29) | case 0x1402e3d47: calls sub_1402f0d50 | 13 | 1 | 0 | D-BT06/002, D-BT06/003, D-BT06/021 +8 |
| 298 | mirrored | a card of the query (none: this card) is a Malwyrm (sub_1402f0720: card_is_malwyrm, status 199) | case 0x1402e4214: calls sub_1402f0720 | 13 | 1 | 0 | DZ-BT05/022, DZ-BT05/046, DZ-BT05/FR03 +7 |
| 1004 | mirrored | mod engine: this card has a record of history type `subject` this turn |  | 13 | 1 | 0 | D-PR/1341, DZ-BT09/020, DZ-BT09/075 +10 |
| 284 | mirrored | this ability's results include SoulBlast (result type 0x25) | case 0x1402e4f65: calls sub_14014c250; imm 0x25 | 11 | 1 | 0 | D-BT02/045, D-BT02/SP36, D-BT11/EX14 +8 |
| 293 | mirrored | your Infinity Eyes marker is in this unit's column (sub_1402f1390 -> sub_1402e2c30) | case 0x1402e3f45: calls sub_1402f1390 | 11 | 1 | 0 | DZ-BT04/059, DZ-BT04/060, DZ-BT04/FR37 +8 |
| 166 | mirrored | this ability's results include ReturnHand (result type 0x11) | case 0x1402e4814: calls sub_1402df470; imm 0x11 | 10 | 1 | 0 | DZ-BT01/132, DZ-BT02/039, DZ-BT02/FR41 +7 |
| 58 | mirrored | this ability did no Counter Blast (no result type 7, costs too) | case 0x1402e43e4: calls sub_1402df470 | 9 | 1 | 0 | D-BT03/107, D-PR/1081, D-PR/1082 +6 |
| 178 | mirrored | the number of this ability's PutOrderZone results <cmp> count (sub_1402df4e0, type 0xa) | case 0x1402e4864: calls sub_1402df4e0; imm 0xa | 9 | 1 | 0 | D-BT12/027, D-BT12/FR19, DZ-BT01/007 +6 |
| 245 | mirrored | it is your opponent's battle phase (0x1402e3e7c) | case 0x1402e3e7c: calls sub_140126e60 | 9 | 1 | 0 | DZ-BT03/001, DZ-BT03/FFR01, DZ-BT03/SEC01 +6 |
| 263 | mirrored | no history RidePhaseEntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9e89: calls sub_1402e1e70; imm 0x29 | 9 | 1 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT09/010 +6 |
| 3 | mirrored | the selector's card (none: this card) is in the {i:23} state (same case as 2) | case 0x1402e348e: calls sub_1402f0930 | 8 | 1 | 0 | D-BT01/011, D-BT01/SP11, D-BT03/061 +5 |
| 292 | mirrored | your Infinity Eyes marker is on your opponent's RC (sub_1402ede60: zone 0x50 records owned by you) | case 0x1402e3f31: calls sub_1402ede60 | 8 | 1 | 0 | DZ-BT04/038, DZ-BT04/FR36, DZ-BT04/SR35 +5 |
| 92 | mirrored | the Song with card `count`'s name was sung this turn (history 17 Singing + card pair, 0x1402e7939) | case 0x1402e7939: calls sub_14014f760; imm 0x11 | 6 | 1 | 0 | D-LBT02/010, D-LBT02/027, D-LBT02/035 +3 |
| 137 | mirrored | you soul blasted <cmp> count cards at the same time for a cost this turn of your vanguard (history 35, flags 0x6d) | case 0x1402e9a2e: calls sub_1402e1e70; imm 0x23, 0x6d | 6 | 1 | 0 | D-BT07/020, D-BT07/037, D-BT07/FR09 +3 |
| 192 | mirrored | history EntryRearguardFromDrop this turn | case 0x1402e8205: calls history_query; imm 0x33 | 6 | 1 | 0 | D-BT13/033, D-BT13/FR33, D-PR/1057 +3 |
| 219 | mirrored | history SelfDominateUnitAttackNum this turn | case 0x1402e88d2: calls sub_1402e1ed0; imm 0x40 | 6 | 1 | 0 | D-SS09/005, D-SS09/006, D-SS09/007 +3 |
| 301 | mirrored | a card of the query (none: this card) is a regress gauge (sub_1402ef9d0: gauge kind 4) | case 0x1402e4259: calls sub_1402ef9d0 | 6 | 1 | 0 | DZ-BT05/004, DZ-BT05/FFR04, DZ-BT05/SR08 +3 |
| 302 | mirrored | this ability's results include type 0x2f (sub_1402df470; vgsim writes it for every gauge put) | case 0x1402e4948: calls sub_1402df470; imm 0x2f | 6 | 1 | 0 | DZ-BT05/004, DZ-BT05/FFR04, DZ-BT05/SR08 +3 |
| 117 | mirrored | the cards this ability soul charged all have different grades (sub_1402e1740: type 0x23) | case 0x1402e3d83: calls sub_1402e1740 | 5 | 1 | 0 | D-BT07/005, D-BT07/DSR02, D-BT07/FFR05 +2 |
| 151 | mirrored | it is your main phase (turn player, phase 4; 0x1402e3ded) | case 0x1402e3ded | 5 | 1 | 0 | D-BT09/047, D-BT09/FR23, D-LBT04/019 +2 |
| 295 | mirrored | the number of your Infinity Eyes markers <cmp> count (sub_1402efe20) | case 0x1402e3f59: calls sub_1402efe20 | 5 | 1 | 0 | DZ-BT04/059, DZ-BT04/FR37, DZ-BT05/037 +2 |
| 314 | mirrored | the last card the selector finds has history ThisUnitOriginAutoAbilityStand this turn | case 0x1402e9134: calls per_card_history; imm 0x52 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 315 | mirrored | no history ThisRidePersonaRide this turn | case 0x1402eb01e: calls history_query; imm 0x53 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 119 | mirrored | history BoostNum <cmp> count | case 0x1402e7bce: calls history_query; imm 0x1c | 4 | 1 | 0 | D-BT07/014, D-BT07/FFR14 |
| 121 | mirrored | no history OperateSelfProduct this turn | case 0x1402e992e: calls sub_1402e1ed0; imm 0x15 | 4 | 1 | 0 | D-BT07/009, D-BT07/023, D-BT07/FFR09 +1 |
| 131 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0x9) | case 0x1402e6396: calls per_card_history; imm 0x32 | 4 | 1 | 0 | D-BT08/015, D-BT08/FFR15, DZ-BT11/057 +1 |
| 189 | mirrored | no history SelfRearguardStand (query flags 0x8) this turn | case 0x1402e8179: calls history_query; imm 0xc | 4 | 1 | 0 | D-BT13/024, D-BT13/FR12, D-PR/1269 +1 |
| 246 | mirrored | it is not your opponent's battle phase (0x1402e3eb4) | case 0x1402e3eb4: calls sub_140126e60 | 4 | 1 | 0 | DZ-BT03/001, DZ-BT03/FFR01, DZ-BT03/SEC01 +1 |
| 266 | mirrored | history EntryRearguard <cmp> count | case 0x1402e8da6: calls history_query; imm 0x32 | 4 | 1 | 0 | DZ-BT03/117, DZ-BT11/031, DZ-BT11/FR25 +1 |
| 201 | mirrored | the event was NOT caused by your card's ability (0x1402e59bb) | case 0x1402e59bb: calls history_record_match | 3 | 1 | 0 | D-BT13/049, D-BT13/FR29, DZ-BT05/079 |
| 216 | mirrored | history SoulCharge <cmp> count | case 0x1402ea4a2: calls history_query | 3 | 1 | 0 | DZ-BT02/024, DZ-BT02/FR10, DZ-BT02/SR12 |
| 297 | mirrored | history PutSelfOrderZoneMusic this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea0b5: calls sub_1402e1e70; imm 0x4e | 3 | 1 | 0 | DZ-LBT01/031, DZ-LBT01/FR10, DZ-LBT01/SR29 |
| 13 | mirrored | no card of the query is a unit (sub_1402f1c50 negated: card_unit_kind_is 1) | case 0x1402e3660: calls sub_1402f1c50 | 2 | 1 | 0 | D-BT02/104, D-BT02/SP38 |
| 20 | mirrored | this order is played with Alchemagic (result type 1 CostPayment; Frame.ctx alch) | case 0x1402e42bf: calls sub_1402df470 | 2 | 1 | 0 | D-BT01/053, D-SS02/035 |
| 32 | mirrored | history SoulCharge this turn | case 0x1402e6fd1: calls history_query | 2 | 1 | 0 | D-BT01/070, DZ-LBT02/081 |
| 101 | mirrored | history RidedEntryVanguard this turn, card filter 22=3 | case 0x1402e79e2: calls sub_1402e1ed0; imm 0x28, 0x16 | 2 | 1 | 0 | D-BT06/012, D-BT06/FFR12 |
| 122 | mirrored | history OperateSelfProduct this turn | case 0x1402e99af: calls sub_1402e1ed0; imm 0x15 | 2 | 1 | 0 | D-BT07/009, D-BT07/FFR09 |
| 127 | mirrored | history SelfCardPutSoulFromRearguard <cmp> count | case 0x1402e9ac6: calls history_query; imm 0x1e | 2 | 1 | 0 | D-BT08/002, D-BT08/FFR02 |
| 129 | mirrored | a card this ability put into soul has name part 13 (sub_1402df550: type 0xe, record_has_name) | case 0x1402e463f: calls sub_1402df550; imm 0xd | 2 | 1 | 0 | D-BT08/012, D-BT08/FFR12 |
| 130 | mirrored | a card this ability put into soul has name part 12 (sub_1402df550) | case 0x1402e467c: calls sub_1402df550; imm 0xc | 2 | 1 | 0 | D-BT08/013, D-BT08/FFR13 |
| 142 | mirrored | a card of the query (none: this card) is in the centre column (sub_1402ed5f0: circle 1 or 2) | case 0x1402e3db7: calls sub_1402ed5f0 | 2 | 1 | 0 | D-BT09/014, D-BT09/FFR14 |
| 169 | mirrored | history OpponentRearguardRetreat this turn (query flags 0xd) | case 0x1402ea23e: calls sub_1402e1ed0; imm 0xd | 2 | 1 | 0 | D-BT12/019, D-BT12/FR04 |
| 171 | mirrored | history OpponentCardImprison this turn | case 0x1402ea2a0: calls sub_1402e1ed0; imm 0x38 | 2 | 1 | 0 | D-BT12/026, D-BT12/FR18 |
| 184 | mirrored | it is not your main phase (0x1402e3e14) | case 0x1402e3e14 | 2 | 1 | 0 | D-BT12/012, D-BT12/FFR12 |
| 194 | mirrored | no card the selector finds is in the {i:35} state | case 0x1402e40e2: calls sub_1402f0b40 | 2 | 1 | 0 | D-BT13/034, D-BT13/FR34 |
| 195 | mirrored | history SelfVanguardBoostNum <cmp> count | case 0x1402e8283: calls history_query; imm 0x1d | 2 | 1 | 0 | D-BT13/034, D-BT13/FR34 |
| 203 | mirrored | this ability retired a card for its cost (0x1402e5eb4: store type 0x2c, flag 0x20) | case 0x1402e5eb4: calls sub_14014c250; imm 0x2c, 0x20 | 2 | 1 | 0 | D-BT13/019, D-BT13/FR03 |
| 212 | mirrored | history EntryVanguard <cmp> count | case 0x1402e86f1: calls history_query; imm 0x27 | 2 | 1 | 0 | D-LBT04/050, D-LBT04/FR33 |
| 223 | mirrored | the row's card was NOT put into your order zone this turn (sub_1402f1580: history 0x19 PutSelfOrderZone) | case 0x1402e6570; imm 0x19 | 2 | 1 | 0 | DZ-BT01/062, DZ-BT01/FR24 |
| 240 | mirrored | history VanguardCriticalDivineSkill this turn (query flags 0x8) | case 0x1402e8c97: calls sub_1402e1ed0; imm 0x44 | 2 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16 |
| 241 | mirrored | NOT: another card of yours with this card's name was retired from RC this turn (sub_1402e2760, history 6) | case 0x1402eae8d: calls sub_1402e2760 | 2 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16 |
| 79 | mirrored | this ability's results include ReturnHand from the soul (result type 0xd) | case 0x1402e4500: calls sub_1402df470; imm 0xd | 1 | 1 | 0 | D-LBT01/037 |
| 0 | mirrored | no condition (case 0x1402e346d: true) | case 0x1402e346d | 573 | 0 | 0 | G-BT05/003, G-BT05/008, G-BT05/010 +550 |
| 1007 | mirrored | mod engine: this unit has not done Legion yet |  | 153 | 0 | 1 | BT16/001, BT16/002, BT16/003 +147 |
| 1006 | mirrored | mod engine: this unit is in Legion (legion.c) |  | 125 | 0 | 1 | BT16/001, BT16/002, BT16/003 +112 |
| 1095 | mirrored | mod engine (gc1.c, test build): Generation Break >= count (the game's count: VC G unit + face-up G zone) |  | 114 | 0 | 0 | G-BT05/002, G-BT07/012, G-BT07/023 +108 |
| 1011 | mirrored | mod engine: it is your turn |  | 86 | 0 | 0 | D-PR/1515, DZ-BT10/013, DZ-BT10/042 +81 |
| 1013 | mirrored | the author's markers.c (v10.6.185): a Bomb on your opponent's GC (0 / 1) <cmp> count, cmp 0 = >= (our Legion until 2026-11-23, now 1093) |  | 68 | 0 | 1 | BT16/029, BT16/030, BT16/036 +65 |
| 159 | mirrored | this ability chose a card or paid a cost (result type 0x1a) | case 0x1402e4797: calls sub_1402df470; imm 0x1a | 51 | 0 | 0 | BT08/028, BT08/064, D-BT10/025 +48 |
| 1077 | mirrored | G test engine (gc1.c): the attack in the current battle did not hit |  | 50 | 0 | 0 | G-BT05/009, G-BT05/065, G-BT05/S07 +45 |
| 49 | mirrored | the selector's card's grade <cmp> the opponent's same selector card (0x1402e10a0) | case 0x1402e38db: calls query_init, build_card_query, sub_1402e10a0, DataTransferBase::vf1 | 40 | 0 | 0 | D-BT03/097, D-BT09/039, D-BT09/043 +37 |
| 323 | mirrored | this ability's results include AppendAdditional (inline 0x14014c250, type 0x33) | case 0x1402e5074: calls sub_14014c250; imm 0x33 | 35 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +30 |
| 59 | mirrored | this ability retired a unit (result type 8, costs too) | case 0x1402e43f9: calls sub_1402df470 | 32 | 0 | 2 | BT04/007, BT04/072, D-BT04/108 +29 |
| 327 | mirrored | the query's last card (none: this card) has the persona ride icon (cond_has_persona_vanguard) | case 0x1402e4281: calls cond_has_persona_vanguard | 23 | 0 | 0 | D-PR/1214, DZ-BT07/002, DZ-BT07/005 +20 |
| 1009 | mirrored | mod engine: your World is Stray Garden (status 495, action 445) |  | 23 | 0 | 0 | DZ-BT10/015, DZ-BT10/037, DZ-BT10/062 +14 |
| 1065 | mirrored | mod engine 10.6.95 (delete.c): your opponent has a deleted vanguard |  | 23 | 0 | 0 | BT16/009, BT16/046, BT16/048 +20 |
| 1094 | mirrored | mod engine (gc1.c g-gaps piece R, test build): this ability's results of one type <cmp> N; count = N | result type << 8 | side << 20 (0 yours, 1 the opponent's, 2 both) |  | 23 | 0 | 0 | G-BT10/002, G-BT12/001, G-BT12/009 +20 |
| 81 | mirrored | history AttackHitSelfVanguard this turn | case 0x1402e7831: calls history_query; imm 0xb | 22 | 0 | 0 | D-LBT01/117, DZ-BT11/019, DZ-BT11/024 +19 |
| 1074 | mirrored | mod engine (gc1.c): this card's previous position was a rear-guard circle (record +0x12 in 2-6) |  | 22 | 0 | 0 | G-BT05/096, G-BT05/098, G-BT05/100 +19 |
| 161 | mirrored | this unit is on a circle with a marker (subject 1: that marker card) | case 0x1402e3f16: calls sub_1402eef60 | 21 | 0 | 0 | D-BT10/057, D-BT10/065, D-BT10/071 +18 |
| 254 | mirrored | the selector's last card (none: this card) is a vanguard (0x1402ee070) | case 0x1402e3a23: calls sub_1402ee070 | 20 | 0 | 0 | DZ-BT03/029, DZ-BT03/FR20, DZ-BT03/SR22 +17 |
| 281 | mirrored | no unit of the list stands (empty list: this card stands) | case 0x1402e41d8: calls sub_1402efbf0 | 20 | 0 | 1 | BT01/039, BT04/061, BT04/063 +17 |
| 90 | mirrored | a card of the query has a critical status not from a trigger (sub_1402eed30: status 2, source != 3) | case 0x1402e3afc: calls sub_1402eed30 | 19 | 0 | 0 | D-LBT03/028, D-LBT03/FR35, D-PR/1371 +16 |
| 91 | mirrored | a card of the query has BASE critical <cmp> count (sub_1402ec570 flag 1) | case 0x1402e3ad0: calls sub_1402ec570 | 19 | 0 | 0 | D-LBT03/028, D-LBT03/FR35, D-PR/1371 +16 |
| 1069 | mirrored | mod engine: turn slot `count` of this player used this turn by this card (approxfix.c, 10.6.137) |  | 17 | 0 | 0 | BT13/048, BT15/069, BT15/071 +6 |
| 61 | mirrored | the number of this ability's ReturnDeck results <cmp> count (sub_1402df4e0, type 0x24) | case 0x1402e441e: calls sub_1402df4e0; imm 0x24 | 14 | 0 | 0 | G-BT04/082, G-BT13/043, G-BT13/045 +11 |
| 124 | mirrored | the first status this ability gave has a value <cmp> count (sub_1402df980: store record 0x27) | case 0x1402e4605: calls sub_1402df980 | 13 | 0 | 0 | D-BT07/015, D-BT07/FFR15, D-BT12/061 +10 |
| 140 | mirrored | the current battle's attack hit a vanguard (0x14014d860: battle record hit flag + is vanguard; D-BT09/007, G-BT02/008 granted row) | case 0x1402e4718: calls sub_14014d860 | 13 | 0 | 0 | D-BT09/007, D-BT09/FFR07, G-BT02/008 +10 |
| 191 | mirrored | this ability's results include AppendHand from the damage zone (result type 0x2b) | case 0x1402e4a1f: calls sub_1402df470; imm 0x2b | 13 | 0 | 0 | D-BT13/027, D-BT13/FR19, DZ-BT02/091 +10 |
| 247 | mirrored | you energy blasted <cmp> count cards at the same time for a cost this turn (history 36, flags 0x69) | case 0x1402ea6ed: calls sub_1402e1e70; imm 0x24, 0x69 | 13 | 0 | 0 | DZ-BT03/008, DZ-BT03/FFR08, DZ-BT03/SR12 +10 |
| 1002 | mirrored | mod engine: it is phase `subject` (subject_value 1 your turn / 2 opponent's) |  | 13 | 0 | 0 | DZ-BT11/072, DZ-LBT02/010, DZ-LBT02/024 +10 |
| 1066 | mirrored | mod engine 10.6.95 (legion.c): you performed Legion this turn |  | 13 | 0 | 0 | BT16/024, BT16/052, BT17/010 +10 |
| 1093 | mirrored | mod engine: your vanguard is in Legion |  | 13 | 0 | 0 | G-BT02/027, G-BT02/030, G-BT03/053 +10 |
| 162 | mirrored | you have a locked rear-guard (the owner's only) | case 0x1402e3f94: calls query_init, query_add_zone, query_count, DataTransferBase::vf1 (+7 | 12 | 0 | 0 | BT17/L06, D-SS04/005, D-SS04/006 +9 |
| 177 | mirrored | your opponent's AttackNum records this turn <cmp> count (history 0x1b on the other player, 0x1402e7fd9) | case 0x1402e7fd9: calls sub_140126e60, history_query; imm 0x1b | 12 | 0 | 0 | D-BT12/051, D-BT12/FR30, DZ-BT05/103 +9 |
| 210 | mirrored | this ability discarded nothing (no result type 2) | case 0x1402e430f: calls sub_140126e60, sub_1402df470 | 12 | 0 | 1 | BT11/007, BT11/S07, BT16/009 +9 |
| 196 | mirrored | your opponent's vanguard was placed by an ability this turn (history 0x27, flag 8, opponent) | case 0x1402e8307: calls sub_140126e60, history_query; imm 0x27 | 11 | 0 | 0 | D-BT13/040, D-BT13/044, D-BT13/048 +8 |
| 197 | mirrored | your opponent's vanguard was NOT placed by an ability this turn (196 negated) | case 0x1402e8399: calls sub_140126e60, history_query; imm 0x27 | 11 | 0 | 0 | D-BT13/040, D-BT13/044, D-BT13/048 +8 |
| 321 | mirrored | a card of the query (none: this card) is hollowed (sub_1402f0510: card_is_hollow) | case 0x1402e426d: calls sub_1402f0510 | 11 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/008 +8 |
| 133 | mirrored | the number of this ability's Bind results <cmp> count (sub_1402df4e0, type 0x14) | case 0x1402e46e1: calls sub_1402df4e0; imm 0x14 | 10 | 0 | 0 | D-BT08/034, D-BT08/FR04, D-PR/1252 +7 |
| 231 | mirrored | this turn your vanguard's ability (source name part 0x4b, fixed in the exe) revealed a card passing the subject pair (history 0x43, flags 0xd; case 0x1402e8b23) | case 0x1402e8b23: calls sub_1402e1ed0; imm 0x43, 0xd, 0x4b | 10 | 0 | 0 | DZ-BT02/056, DZ-BT02/FR30, DZ-BT05/032 +7 |
| 325 | mirrored | no card of yours with this card's name was bound this turn (sub_1402e2550, history 38, negated) | case 0x1402eaee9: calls sub_1402e2550; imm 0x26 | 10 | 0 | 0 | D-PR/1214, D-PR/1281, D-PR/1282 +7 |
| 1050 | mirrored | mod engine: a declaration starts (declare.c) |  | 10 | 0 | 0 | EB07/004, EB07/014, FC02/005 +7 |
| 1051 | mirrored | mod engine: the deck is back in order |  | 10 | 0 | 0 | EB07/004, EB07/014, FC02/005 +7 |
| 1052 | mirrored | mod engine: the revealed card has the declared name |  | 10 | 0 | 0 | EB07/004, EB07/014, FC02/005 +7 |
| 41 | mirrored | a card in the zone has NOT grade <cmp> count | case 0x1402e36f2: calls sub_1402eeaf0 | 9 | 0 | 2 | BT02/042, BT05/043, BT09/071 +6 |
| 51 | mirrored | the cards this ability returned to the deck <cmp> count (result type 6, FightActReturnDeck) | case 0x1402e43c2: calls sub_1402df4e0 | 9 | 0 | 0 | D-BT06/073, G-BT03/008, G-BT03/S06 +6 |
| 163 | mirrored | the number of this ability's Retreat results <cmp> count (sub_1402df4e0, type 0x8) | case 0x1402e47df: calls sub_1402df4e0 | 9 | 0 | 0 | D-BT10/001, D-BT10/FFR01, G-BT09/034 +6 |
| 170 | mirrored | the number of trigger types among the query's cards <cmp> count (0x1402e404d) | case 0x1402e404d: calls query_init, build_card_query, sub_140318150, ecompare, DataTransfe | 9 | 0 | 0 | D-BT12/021, D-BT12/FR09, DZ-BT04/025 +6 |
| 180 | mirrored | history PutDropFromOrderZone this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea2f6: calls sub_1402e1e70; imm 0x3a | 9 | 0 | 0 | D-BT12/078, D-LBT04/021, D-LBT04/FR04 +6 |
| 230 | mirrored | this ability's results do not include Imprison (result type 0x5) | case 0x1402e43ad: calls sub_1402df470 | 9 | 0 | 0 | DZ-BT02/053, DZ-BT02/FR23, DZ-BT07/039 +6 |
| 1019 | mirrored | mod engine (dzbt10_e3.c): cards paid for this activation's cost (subject = part + 1) <cmp> count |  | 9 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT10/001 +6 |
| 1064 | mirrored | mod engine: different card names among the zone's cards <cmp> count (diffnames.c, 10.6.93) |  | 9 | 0 | 0 | BT15/033, BT15/070, BT15/072 +5 |
| 1103 | mirrored | mod engine: not condition 1102 |  | 9 | 0 | 0 | D-PR/1271, D-PR/1272, DZ-BT11/021 +6 |
| 31 | mirrored | the last card the selector finds has history Stand this turn (query flags 0x10) | case 0x1402e6087: calls per_card_history; imm 0x2f, 0x10 | 8 | 0 | 0 | DZ-BT05/095, DZ-BT11/001, DZ-BT11/FFR01 +5 |
| 56 | mirrored | a card of the selector (none: this card) is {STAND} (0x1402f02e0) | case 0x1402e3938: calls sub_1402f02e0 | 8 | 0 | 0 | D-BT04/053, D-BT07/086, D-BT07/088 +5 |
| 138 | mirrored | no history SelfUnitStand (query flags 0x8) this turn | case 0x1402e7c63: calls history_query; imm 0xd | 8 | 0 | 0 | D-PR/1121, D-PR/1261, D-PR/425 +5 |
| 291 | mirrored | no keyword-20 ability was used this fight (fighter +0x9a2c == 0) | case 0x1402e5f3e: calls fighter_of, sub_1401346b0; imm 0x1c | 8 | 0 | 0 | DZ-BT04/067, DZ-BT04/076, DZ-BT04/085 +5 |
| 294 | mirrored | the vanguard's Arms <cmp> count (sub_1402ed190: sub_140134e30) | case 0x1402e35bf: calls sub_1402ed190 | 8 | 0 | 0 | DZ-BT04/071, DZ-BT07/067, DZ-BT07/FR05 +5 |
| 1020 | mirrored | mod engine: this unit is in [Mental Pollution] (status 494 from action 430) |  | 8 | 0 | 0 | DZ-BT09/021, DZ-BT09/043, DZ-BT09/FR03 +5 |
| 1026 | mirrored | mod engine (dzbt10_e4.c): this AUTO's trigger records: by your vanguard's ability + the pairs on the source |  | 8 | 0 | 0 | DZ-BT10/031, DZ-BT10/FR25, DZ-BT10/SR25 +5 |
| 1080 | mirrored | mod engine (gc1.c, test build): the cards this ability put into the drop zone (store type 4, any flag) <cmp> count |  | 8 | 0 | 0 | G-BT06/079, G-BT08/009, G-BT08/S07 +5 |
| 47 | mirrored | the subject is not a boosted attacker (no battle: true) | case 0x1402e38c5: calls sub_1402ebf40 | 7 | 0 | 0 | D-BT03/064, DZ-BT10/007, DZ-BT10/FFR07 +4 |
| 94 | mirrored | your open RCs <cmp> count (0x1402e3b10) | case 0x1402e3b10: calls sub_14011f900, sub_140120050, sub_140120040, sub_14011f9c0, ecompa | 7 | 0 | 0 | D-LBT01/093, D-LBT04/094, DZ-BT05/019 +4 |
| 250 | mirrored | your vanguard's attack has not hit this turn | case 0x1402e7351: calls history_query; imm 0xa | 7 | 0 | 0 | DZ-BT03/023, DZ-BT03/FR04, DZ-BT03/SR08 +4 |
| 255 | mirrored | history EitherCardPutSelfOrderZone this turn <cmp> count (count 0: any) | case 0x1402ea8a5: calls sub_1402e1e70; imm 0x2c | 7 | 0 | 0 | D-BT12/EX23, DZ-BT03/030, DZ-BT03/FR21 +4 |
| 287 | mirrored | a card of the query (none: this card) is face up (sub_1402ee4a0: card_is_face_up) | case 0x1402e41ec: calls sub_1402ee4a0 | 7 | 0 | 0 | BT09/076, BT09/078, BT09/083 +4 |
| 308 | mirrored | this ability did no Energy Blast (no result type 0x31; the author's reading, DZ-BT12.1.7 Adiest / Calliopeia) | case 0x1402e496e: calls sub_1402df470; imm 0x31 | 7 | 0 | 0 | DZ-BT05/102, DZ-BT07/013, DZ-BT07/FFR13 +4 |
| 333 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd), source filter 2=112, source filter 18=3 | case 0x1402e67cc: calls per_card_history; imm 0x32, 0xd, 0x70, 0x12 | 7 | 0 | 0 | DZ-BT07/012, DZ-BT07/FFR12, DZ-BT07/SR24 +4 |
| 349 | mirrored | history OpponentRearguardBind <cmp> count | case 0x1402e70d3: calls history_query; imm 0x5d | 7 | 0 | 0 | DZ-BT08/003, DZ-BT08/FFR03, DZ-BT08/SR03 +4 |
| 1022 | mirrored | mod engine: it is your end phase |  | 7 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +4 |
| 1078 | mirrored | G test engine (gc1.c): the units this unit's Engorge retired this turn <cmp> count |  | 7 | 0 | 0 | G-FC03/015, G-TCB01/006, G-TCB01/029 +2 |
| 1102 | mirrored | mod engine (dzbt11_e1.c): this card's latest record of type `subject` matches the flags |  | 7 | 0 | 0 | DZ-BT11/021, DZ-BT11/FR03, DZ-BT11/SR06 +4 |
| 1125 | mirrored | mod engine: the battle number of this battle phase <cmp> count; false outside the battle phase |  | 7 | 0 | 0 | DZ-BT11/EX06, G-BT07/003, G-BT07/S01 +4 |
| 46 | mirrored | your vanguard's attack hit this turn | case 0x1402e72d3: calls history_query; imm 0xa | 6 | 0 | 0 | D-BT03/062, DZ-BT12/043, DZ-BT12/FR05 +3 |
| 147 | mirrored | history SelfCardPutSoulFromOrderZone this turn | case 0x1402e7cef: calls history_query; imm 0x18 | 6 | 0 | 0 | D-BT10/046, D-BT10/FR22, D-BT13/047 +3 |
| 251 | mirrored | your vanguard's hits this turn <cmp> count | case 0x1402e73d1: calls history_query; imm 0xa | 6 | 0 | 0 | DZ-BT03/023, DZ-BT03/FR04, DZ-BT03/SR08 |
| 259 | mirrored | history OrderCardPutDrop this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea909: calls sub_1402e1e70; imm 0x3b | 6 | 0 | 0 | DZ-BT03/039, DZ-BT03/FR40, DZ-BT03/SR38 +3 |
| 262 | mirrored | history EitherCardPutSoul this turn (query flags 0x9) <cmp> count (count 0: any) | case 0x1402ea996: calls sub_1402e1e70; imm 0x47 | 6 | 0 | 0 | DZ-BT03/064, DZ-BT03/FR15, DZ-BT07/111 +3 |
| 269 | mirrored | this card is your vanguard (vanguard_of, 0x1402e4165) | case 0x1402e4165: calls fighter_of, vanguard_of; imm 0x1c | 6 | 0 | 0 | DZ-LBT01/004, DZ-LBT01/FFR04, DZ-LBT01/LSR03 +3 |
| 278 | mirrored | the last card the selector finds has history OrderZoneCardSelect this turn (query flags 0x9), source filter = the row subject | case 0x1402e65f0: calls per_card_history; imm 0x4c | 6 | 0 | 0 | D-SS11/006, D-SS11/086, D-SS11/FFR02 +3 |
| 336 | mirrored | this ability's results do not include SoulBlast (result type 0x25) | case 0x1402e51f0: calls sub_14014c250; imm 0x25 | 6 | 0 | 0 | DZ-BT07/071, DZ-BT07/FR08, DZ-BT12/062 +3 |
| 1008 | mirrored | mod engine (markers.c): Bomb markers on your opponent's RCs <cmp> count (0 = >=) |  | 6 | 0 | 0 | D-IB01/001, D-IB01/004, D-IB01/005 +1 |
| 1085 | mirrored | mod engine (gc1.c gfix round 2, test build): this ability's Unlock results (store type 0x1E) <cmp> count |  | 6 | 0 | 0 | G-BT08/006, G-BT08/S04, G-BT13/062 +3 |
| 146 | mirrored | the query's last card (none: this card) is on a back row circle (sub_1402ed3e0 -> sub_140125fc0) | case 0x1402e3dd9: calls sub_1402ed3e0 | 5 | 0 | 0 | D-BT09/029, D-BT09/FR25, DZ-BT09/093 +2 |
| 190 | mirrored | no history PutSelfOrderZoneBase this turn | case 0x1402ea421: calls sub_1402e1ed0; imm 0x1a | 5 | 0 | 0 | D-BT13/025, D-BT13/FR17, DZ-BT08/027 +2 |
| 257 | mirrored | the row's card has NO PutOrderZone record (history 0x2b) this turn (sub_1402f1580 + xor al, 1) | case 0x1402e6517: calls sub_1402f1580; imm 0x2b | 5 | 0 | 0 | D-PR/1221, D-PR/1222, DZ-BT03/073 +2 |
| 1090 | mirrored | mod engine (gc1.c gfix round 2, test build): this ability's Call results (store type 3) <cmp> count |  | 5 | 0 | 0 | G-BT10/010, G-BT10/S08, G-FC03/007 +2 |
| 2 | mirrored | the selector's card (none: this card) is in the {i:23} state (0x1402f0930, card_state_23) | case 0x1402e348e: calls sub_1402f0930 | 4 | 0 | 0 | D-BT02/002, D-BT02/SP02, D-BT03/001 +1 |
| 55 | mirrored | the event was caused by your vanguard's ability (the event list's records, flags 0xd; 0x1402e582b) | case 0x1402e582b: calls history_record_match; imm 0xd | 4 | 0 | 0 | D-BT03/094, D-BT03/SP33, G-BT10/007 +1 |
| 134 | mirrored | this ability did not put a card into the deck (no result type 0x24) | case 0x1402e4703: calls sub_1402df470; imm 0x24 | 4 | 0 | 0 | D-BT08/037, D-BT08/FR07, D-BT11/036 +1 |
| 202 | mirrored | a trigger unit is among this ability's SoulCharge results (inline 0x14014c250, pair (4, 2)) | case 0x1402e4a45: calls sub_14014c250; imm 0x23 | 4 | 0 | 0 | D-BT13/082, DZ-BT03/079, DZ-BT03/FR44 +1 |
| 236 | mirrored | history SelfCardEntryRearguardFromSoul this turn | case 0x1402e8c41: calls sub_1402e1ed0; imm 0x1f | 4 | 0 | 0 | DZ-BT02/081, DZ-BT03/024, DZ-BT03/FR10 +1 |
| 239 | mirrored | history ReturnHandRearguard this turn | case 0x1402e8824: calls sub_1402e1ed0; imm 0x37 | 4 | 0 | 0 | DZ-BT02/118, DZ-LBT01/025, DZ-LBT01/FR04 +1 |
| 252 | mirrored | history PutSoul (query flags 0x9) <cmp> count | case 0x1402ea785: calls history_query; imm 0x46 | 4 | 0 | 0 | DZ-BT03/025, DZ-BT03/FR11, DZ-BT03/SR14 +1 |
| 270 | mirrored | every card of the query has grade <cmp> count (sub_1402eba50) | case 0x1402e371e: calls sub_1402eba50 | 4 | 0 | 0 | DZ-LBT01/007, DZ-LBT01/FFR07, DZ-LBT01/LSR05 +1 |
| 271 | mirrored | no history Ride (query flags 0x8) this turn | case 0x1402e8e2a: calls history_query; imm 0x10 | 4 | 0 | 0 | DZ-LBT01/008, DZ-LBT01/FFR08, DZ-LBT01/MSP02 +1 |
| 280 | mirrored | the query's last card (none: this card) is boosting an attacker that passes the subject pair (sub_1402ebc90) | case 0x1402e3896: calls sub_1402ebc90 | 4 | 0 | 0 | D-SS11/111, DZ-BT08/FR03, DZ-BT08/SR06 +1 |
| 300 | mirrored | this unit is the boosted attacker and its booster is <<clan count>> | case 0x1402e423e: calls sub_1402ec180 | 4 | 0 | 0 | BT06/005, BT06/034, BT06/S05 +1 |
| 305 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd), source filter 2=121 | case 0x1402e8a1b: calls per_card_history; imm 0x32, 0xd, 0x79 | 4 | 0 | 0 | DZ-BT05/011, DZ-BT05/FFR11, DZ-BT05/SEC04 +1 |
| 311 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0xd) | case 0x1402e6755: calls per_card_history; imm 0x32, 0xd | 4 | 0 | 0 | DZ-BT05/095, DZ-BT12/006, DZ-BT12/FFR06 +1 |
| 320 | mirrored | no history BattlePhaseCallFromSoul this turn | case 0x1402e9223: calls history_query; imm 0x56 | 4 | 0 | 0 | DZ-BT08/022, DZ-BT08/FR04, DZ-BT08/SR07 +1 |
| 345 | mirrored | the last card the selector finds has history Stand this turn (query flags 0x1d) | case 0x1402e6a1f: calls per_card_history; imm 0x2f, 0x1d | 4 | 0 | 0 | DZ-BT11/035, DZ-BT11/FR33, DZ-BT11/SR32 +1 |
| 348 | mirrored | NOT condition 124: the first status this ability gave has a value <cmp> count (0x1402e4621) | case 0x1402e4621: calls sub_1402df980 | 4 | 0 | 0 | DZ-BT08/012, DZ-BT08/FFR12, DZ-BT08/SEC05 +1 |
| 1100 | mirrored | mod engine (dzbt11_e1.c): this turn's history like 1000, read from your OPPONENT's turn list |  | 4 | 0 | 0 | DZ-BT11/026, DZ-BT11/076, DZ-BT11/FR12 +1 |
| 1110 | mirrored | mod engine (dzbt11_e2.c): the cards still in this resolution's chosen list 0 <cmp> count (0 = >=) |  | 4 | 0 | 0 | D-PR/1402, D-PR/1403, DZ-BT11/EX02 +1 |
| 1320 | mirrored | mod engine (author's dzbt12_e3.c): highest grade of your cards revealed by this resolution <cmp> the opponent's |  | 4 | 0 | 0 | DZ-BT12/002, DZ-BT12/FFR02, DZ-BT12/SEC02 +1 |
| 1330 | mirrored | mod engine (author's dzbt12_e4.c): 1019 with the game's cost weight per paid card |  | 4 | 0 | 0 | DZ-BT12/011, DZ-BT12/FFR11, DZ-BT12/SEC05 +1 |
| 128 | mirrored | history SelfCardEntryRearguardFromSoul <cmp> count | case 0x1402e9b7a: calls history_query; imm 0x1f | 3 | 0 | 0 | D-BT08/004, D-BT08/066, D-BT08/FFR04 |
| 176 | mirrored | this ability's results do not include Bind (result type 0x14) | case 0x1402e484f: calls sub_1402df470; imm 0x14 | 3 | 0 | 0 | D-BT11/016, D-BT11/063, D-BT11/FR01 |
| 198 | mirrored | history OpponentRearguardRetreat (query flags 0x9) this turn | case 0x1402e842d: calls history_query | 3 | 0 | 0 | D-BT13/063, DZ-BT11/044, DZ-BT11/FR06 |
| 221 | mirrored | you played a blitz order this battle (record type 2 in the battle history game+0x6b0+0xd28) | case 0x1402e53f1: calls sub_140150c10; imm 0xcc8 | 3 | 0 | 0 | DZ-BT01/013, DZ-BT01/FFR13, DZ-BT01/SR29 |
| 225 | mirrored | history OpponentRearguardRetreat this turn (query flags 0x9) | case 0x1402ea1dc: calls sub_1402e1ed0 | 3 | 0 | 0 | D-PR/1275, D-PR/1276, DZ-BT01/084 |
| 256 | mirrored | the row's card has a PutOrderZone record (history 0x2b) this turn (sub_1402f1580, 257 without the xor) | case 0x1402e64ef; imm 0x2b | 3 | 0 | 0 | DZ-BT03/073, DZ-BT03/FR28, DZ-BT12/T01 |
| 260 | mirrored | history EntryVanguard this turn, card filter = the row subject, card filter 18=3 <cmp> count (count 0: any) | case 0x1402e9d3c: calls sub_1402e1e70; imm 0x27, 0x12 | 3 | 0 | 0 | DZ-BT03/036, DZ-BT03/FR32, DZ-BT03/SR32 |
| 264 | mirrored | a trigger unit is among this ability's Discard results (inline 0x14014c250, pair (4, 2)) | case 0x1402e4d8e: calls sub_14014c250 | 3 | 0 | 0 | DZ-BT03/084, DZ-BT03/102, DZ-BT10/106 |
| 274 | mirrored | this ability's results include Discard (result type 0x2) | case 0x1402e42e7: calls sub_1402df470 | 3 | 0 | 0 | DZ-LBT01/054, DZ-LBT01/FR32, G-CHB01/012 |
| 275 | mirrored | history Entry <cmp> count | case 0x1402e8d22: calls history_query; imm 0x31 | 3 | 0 | 0 | DZ-LBT01/081, DZ-LBT02/046, DZ-LBT02/FR24 |
| 306 | mirrored | history BindSelfAbilityOpponentCard this turn | case 0x1402e9038: calls history_query; imm 0x51 | 3 | 0 | 0 | DZ-BT05/086, DZ-BT10/052, DZ-BT10/FR22 |
| 318 | mirrored | history VanguardAttack <cmp> count | case 0x1402e919f: calls history_query; imm 0x20 | 3 | 0 | 0 | DZ-BT05/119, DZ-BT06/052, DZ-BT06/FR16 |
| 329 | mirrored | history SelfCardPutAutoMODGauge this turn | case 0x1402e9322: calls sub_1402e1ed0; imm 0x59 | 3 | 0 | 0 | DZ-BT07/040, DZ-BT07/FR19, DZ-BT07/SR20 |
| 332 | mirrored | no history DriveCheck this turn | case 0x1402e6961: calls history_query; imm 0xe | 3 | 0 | 0 | DZ-BT07/126, G-CB04/028, G-CHB02/050 |
| 342 | mirrored | history PutSelfOrderZoneTiding this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea60a: calls sub_1402e1e70; imm 0x5b | 3 | 0 | 0 | DZ-BT07/048, DZ-BT07/FR35, DZ-BT07/SR34 |
| 350 | mirrored | history BackUnitAttackNum this turn | case 0x1402e7deb: calls history_query; imm 0x5e | 3 | 0 | 0 | DZ-BT08/037, DZ-BT08/FR35, DZ-BT08/SR34 |
| 351 | mirrored | history ReturnHandRearguard (query flags 0xd) this turn | case 0x1402e6a96: calls history_query; imm 0x37, 0xd, 0x12 | 3 | 0 | 0 | DZ-BT08/039, DZ-BT08/FR41, DZ-BT08/SR39 |
| 353 | mirrored | history AttackNum <cmp> count | case 0x1402e9486: calls history_query; imm 0x1b, 0x12 | 3 | 0 | 0 | DZ-BT08/041, DZ-BT08/FR43, DZ-BT08/SR41 |
| 1010 | mirrored | mod engine: your World is not Stray Garden |  | 3 | 0 | 0 | DZ-BT10/037, DZ-BT10/FR35, DZ-BT10/SR34 |
| 1060 | mirrored | mod engine: this unit's critical <cmp> count (eb09.c) |  | 3 | 0 | 0 | EB09/003, EB09/S03, PR/0163 |
| 1067 | mirrored | mod engine (bt17.c): it is your battle phase |  | 3 | 0 | 0 | BT17/015, BT17/033, BT17/S05 |
| 1082 | mirrored | G test engine (gc1.c): all cards this resolution retired <cmp> count (G-FC03/010) |  | 3 | 0 | 0 | G-BT10/001, G-FC03/010, G-FC04/007 |
| 1101 | mirrored | mod engine: this ability put a card into your hand from your soul (filter pairs on it) |  | 3 | 0 | 0 | DZ-BT11/034, DZ-BT11/FR28, DZ-BT11/SR28 |
| 1123 | mirrored | mod engine: not 1122 |  | 3 | 0 | 0 | DZ-BT11/035, DZ-BT11/FR33, DZ-BT11/SR32 |
| 1200 | mirrored | mod engine (lbt02_e5.c): this ability put your damage card into your order zone |  | 3 | 0 | 0 | DZ-LBT02/039, DZ-LBT02/FR18, DZ-LBT02/SR36 |
| 15 | mirrored | a card of the query is a unit with grade <cmp> count (sub_1402f1e60) | case 0x1402e3676: calls sub_1402f1e60 | 2 | 0 | 0 | D-SD04/003, D-SS01/SP21 |
| 63 | mirrored | this ability's results include PutOrderZone (result type 0xa) | case 0x1402e4440: calls sub_1402df470; imm 0xa | 2 | 0 | 0 | D-SS02/022, DZ-BT05/093 |
| 96 | mirrored | history SoulBlast this turn (query flags 0xd), card filter = the row subject <cmp> count (count 0: any) | case 0x1402e96df: calls sub_1402e1e70; imm 0x22, 0xd | 2 | 0 | 0 | D-LBT02/003, D-LBT02/SP03 |
| 108 | mirrored | no history OpponentRearguardRetreat <cmp> count | case 0x1402e7aca: calls history_query | 2 | 0 | 0 | D-BT10/039, D-BT10/FR07 |
| 113 | mirrored | the last card the selector finds has history MainPhaseEntryRearguard this turn | case 0x1402e632b: calls per_card_history; imm 0x35 | 2 | 0 | 0 | D-LBT03/004, D-LBT03/FFR04 |
| 145 | mirrored | no history PutSelfTriggerZoneTriggerUnit this turn | case 0x1402e9c2e: calls sub_1402e1ed0; imm 0x17 | 2 | 0 | 0 | D-BT09/028, D-BT09/FR20 |
| 149 | mirrored | history EntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402e9caf: calls sub_1402e1e70; imm 0x27 | 2 | 0 | 0 | D-BT09/033, D-BT09/FR33 |
| 150 | mirrored | no history SelfVanguardAttacked this turn | case 0x1402e9f18: calls sub_1402e1ed0 | 2 | 0 | 0 | D-BT09/037, D-BT09/FR05 |
| 156 | mirrored | history EitherRearguardRetreat this turn | case 0x1402e7d6d: calls history_query | 2 | 0 | 0 | D-BT10/018, D-BT10/FR03 |
| 158 | mirrored | not: you soul blasted <cmp> count cards at the same time for a cost this turn (history 35, flags 0x69) | case 0x1402ea142: calls sub_1402e1e70; imm 0x23, 0x69 | 2 | 0 | 0 | D-BT10/042, D-BT10/FR14 |
| 165 | mirrored | this ability's results include Unlock (result type 0x1e) | case 0x1402e4801: calls sub_1402df470; imm 0x1e | 2 | 0 | 0 | D-SS04/017, DZ-BT06/FFR19 |
| 172 | mirrored | the last card the selector finds has history EntryRearguard this turn (query flags 0x8) | case 0x1402e6478: calls per_card_history; imm 0x32 | 2 | 0 | 0 | D-BT12/033, D-BT12/FR33 |
| 174 | mirrored | history Removal this turn, source filter 2=66 | case 0x1402e7eed: calls sub_1402e1ed0; imm 0x39, 0x42 | 2 | 0 | 0 | D-BT12/044, D-BT12/FR15 |
| 175 | mirrored | history OpponentRearguardRetreat this turn (query flags 0x89) | case 0x1402e7f78: calls sub_1402e1ed0; imm 0x89 | 2 | 0 | 0 | D-BT12/046, D-BT12/FR21 |
| 181 | mirrored | history SelfUnitStand (query flags 0x8) this turn | case 0x1402e80ef: calls history_query; imm 0xd | 2 | 0 | 0 | D-BT12/094, DZ-BT02/093 |
| 200 | mirrored | this ability's results include a card revealed from the hand (result type 0x1d) | case 0x1402e4a32: calls sub_1402df470; imm 0x1d | 2 | 0 | 0 | D-BT13/043, D-BT13/FR15 |
| 213 | mirrored | history VanguardAttack this turn | case 0x1402e87a5: calls sub_1402e1ed0; imm 0x20 | 2 | 0 | 0 | D-LBT04/052, D-LBT04/FR35 |
| 232 | mirrored | the last card the selector finds has history EntryRearguardFromDeck this turn | case 0x1402e6585: calls per_card_history; imm 0x34 | 2 | 0 | 0 | DZ-BT02/056, DZ-BT02/FR30 |
| 238 | mirrored | history EntryRearguard this turn (query flags 0xd) | case 0x1402e8928: calls sub_1402e1ed0; imm 0x32, 0xd | 2 | 0 | 0 | DZ-BT02/102, DZ-BT02/109 |
| 279 | mirrored | history OrderZoneCardSelect this turn (query flags 0x9), source filter = the row subject <cmp> count (count 0: any) | case 0x1402eaa83: calls sub_1402e1e70; imm 0x4c | 2 | 0 | 0 | D-SS11/007, D-SS11/FFR03 |
| 296 | mirrored | no history PutSelfOrderZoneArena this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea026: calls sub_1402e1e70; imm 0x4f | 2 | 0 | 0 | D-PR/1073, D-PR/1074 |
| 335 | mirrored | you went first (game +0x6a8 == you; condition 1 is the opposite) | case 0x1402e4295 | 2 | 0 | 0 | D-PR/1333, DZ-BT07/101 |
| 340 | mirrored | this ability's results include GetCrest (result type 0x35) | case 0x1402e5270: calls sub_14014c250; imm 0x35 | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 344 | mirrored | no card of yours with this card's name was put on the bottom of the deck this turn (sub_1402e2550, history 20, negated) | case 0x1402eace7: calls sub_1402e2550; imm 0x14 | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 352 | mirrored | history PutSelfDamageZone this turn | case 0x1402e9430: calls sub_1402e1ed0; imm 0x5f | 2 | 0 | 0 | DZ-BT08/109, DZ-BT12/099 |
| 1003 | mirrored | mod engine: not condition 1002 |  | 2 | 0 | 0 | DZ-BT09/045, DZ-BT09/FR09 |
| 1062 | mirrored | mod engine: the unlocked unit can still be reached (unlocktarget.c) |  | 2 | 0 | 0 | BT17/129, G-RC01/036 |
| 1063 | mirrored | mod engine: slot `count` of this player not used in this battle (oncebattle.c, 10.6.91) |  | 2 | 0 | 0 | BT14/004, BT14/S04 |
| 1068 | mirrored | mod engine: turn slot `count` of this player not used this turn (approxfix.c, 10.6.137) |  | 2 | 0 | 1 | EB12/005, EB12/006 |
| 1084 | mirrored | mod engine (gc1.c, test build): the cards this ability put into the damage zone (store kind 950) <cmp> count |  | 2 | 0 | 0 | G-BT07/050, G-FC01/027 |
| 1088 | mirrored | mod engine (gc1.c gfix round 2, test build): cards put into YOUR damage zone this turn <cmp> count |  | 2 | 0 | 0 | G-BT08/081, G-BT10/056 |
| 1089 | mirrored | mod engine (gc1.c gfix round 2, test build): YOUR rear-guards' attacks (event 176) this turn <cmp> count |  | 2 | 0 | 0 | G-BT09/002 |
| 1121 | mirrored | mod engine: you can heal by your vanguard's abilities |  | 2 | 0 | 0 | DZ-BT11/EX03, DZ-BT11/EXS03 |
| 1340 | mirrored | mod engine (author's dzbt12_e5.c): it is your opponent's turn |  | 2 | 0 | 0 | DZ-BT12/077, G-BT08/081 |
| 35 | mirrored | this ability's results include PutDrop (result type 0x4) | case 0x1402e4374: calls sub_1402df470 | 1 | 0 | 0 | D-BT02/053 |
| 37 | mirrored | no history CallFromNotHand this turn | case 0x1402e71d5: calls history_query | 1 | 0 | 0 | D-BT02/108 |
| 50 | mirrored | no history SelfRearguardStand (query flags 0x10) this turn | case 0x1402e7455: calls history_query; imm 0xc, 0x10 | 1 | 0 | 0 | D-BT03/110 |
| 62 | mirrored | history AttackHitSelfVanguard this turn, source filter 2=8 | case 0x1402e7565: calls sub_1402e1ed0; imm 0xb | 1 | 0 | 0 | D-SS02/017 |
| 64 | mirrored | history DriveCheck this turn, card filter 22=3 | case 0x1402e75f0: calls sub_1402e1ed0; imm 0xe, 0x16 | 1 | 0 | 0 | D-SS02/026 |
| 66 | mirrored | history SelfRearguardRetreat this turn (query flags 0xd) | case 0x1402e7706: calls sub_1402e1ed0; imm 0xd | 1 | 0 | 0 | D-BT05/079 |
| 71 | mirrored | history SelfRearguardRetreat (query flags 0x29) <cmp> count | case 0x1402e7768: calls history_query; imm 0x29 | 1 | 0 | 0 | D-BT04/102 |
| 103 | mirrored | you soul blasted <cmp> count cards at the same time for a cost this turn (history 35, flags 0x69) | case 0x1402e9896: calls sub_1402e1e70; imm 0x23, 0x69 | 1 | 0 | 0 | D-TD02/001 |
| 114 | mirrored | history SelfRearguardPutDeckBottom this turn | case 0x1402e7b50: calls history_query; imm 0x12 | 1 | 0 | 0 | D-LBT03/080 |
| 179 | mirrored | history SelfCardPutSoulFromRearguard (query flags 0xd) this turn | case 0x1402e8065: calls history_query; imm 0x1e, 0xd | 1 | 0 | 0 | D-BT12/066 |
| 186 | mirrored | history RidedEntryVanguard this turn, card filter = the row subject <cmp> count (count 0: any) | case 0x1402ea394: calls sub_1402e1e70; imm 0x28 | 1 | 0 | 0 | D-BT11/060 |
| 188 | mirrored | this ability's results include PutSoul (0x1f) (result type 0x1f) | case 0x1402e4886: calls sub_1402df470; imm 0x1f | 1 | 0 | 0 | D-BT13/T01 |
| 199 | mirrored | history EntryRearguard (query flags 0x9) this turn | case 0x1402e84b7: calls history_query; imm 0x32 | 1 | 0 | 0 | D-BT13/094 |
| 214 | mirrored | no history ReturnHandRearguard this turn | case 0x1402e887a: calls sub_1402e1ed0; imm 0x37 | 1 | 0 | 0 | D-LBT04/070 |
| 226 | mirrored | history RearguardPutNotRC this turn (query flags 0xa) | case 0x1402e8ac1: calls sub_1402e1ed0; imm 0x42, 0xa | 1 | 0 | 0 | DZ-BT01/142 |
| 244 | mirrored | history NotPayStrideCost this turn | case 0x1402ea697: calls sub_1402e1ed0; imm 0x48 | 1 | 0 | 0 | D-SS10/T01 |
| 261 | mirrored | this ability's results include CounterCharge (result type 0x2e) | case 0x1402e4d10: calls sub_14014c250; imm 0x2e | 1 | 0 | 0 | BT04/078 |
| 265 | mirrored | history PutSoul (query flags 0x49) <cmp> count | case 0x1402ea815: calls history_query; imm 0x46, 0x49 | 1 | 0 | 0 | DZ-BT03/095 |
| 267 | mirrored | history EntryRearguard (query flags 0x9) <cmp> count | case 0x1402e8541: calls history_query; imm 0x32 | 1 | 0 | 0 | DZ-BT03/125 |
| 303 | mirrored | history EntryGoldPaladinRearguard <cmp> count | case 0x1402e8fb4: calls history_query; imm 0x50 | 1 | 0 | 0 | BT06/077 |
| 312 | mirrored | history CallFromNotHand this turn | case 0x1402e90b6: calls history_query | 1 | 0 | 0 | DZ-BT05/098 |
| 319 | mirrored | history EndPhaseSelfCardPutSoul <cmp> count | case 0x1402eab17: calls history_query; imm 0x55 | 1 | 0 | 0 | DZ-SS02/T01 |
| 322 | mirrored | a card this ability called has keyword 30 Hollow (sub_1402dfe70: results type 3, card_has_keyword 0x1e) | case 0x1402e5061: calls sub_1402dfe70 | 1 | 0 | 0 | DZ-SS03/018 |
| 324 | mirrored | history SelfCardPutDropFromRearguard this turn | case 0x1402e92a3: calls sub_1402e1ed0; imm 0x57 | 1 | 0 | 0 | BT08/032 |
| 326 | mirrored | history DriveCheck this turn | case 0x1402e68a5: calls history_query; imm 0xe | 1 | 0 | 0 | DZ-BT06/095 |
| 341 | mirrored | history EnergyCharge <cmp> count | case 0x1402ea556: calls history_query; imm 0x5a | 1 | 0 | 0 | DZ-BT07/113 |
| 343 | mirrored | no history RidedEntryVanguard this turn, card filter 22=2 | case 0x1402e93a1: calls sub_1402e1ed0; imm 0x28, 0x16 | 1 | 0 | 0 | D-PR/1214 |
| 356 | mirrored | no history RideFromRideDeck this turn | case 0x1402e9546: calls history_query; imm 0x60 | 1 | 0 | 0 | DZ-SS10/019 |
| 358 | mirrored | history OpponentRearguardLeaveRC (query flags 0x9) this turn | case 0x1402eab9b: calls history_query; imm 0x61 | 1 | 0 | 0 | DZ-SS11/001 |
| 359 | mirrored | history SoulBlast this turn <cmp> count (count 0: any) | case 0x1402eac25: calls sub_1402e1e70; imm 0x22 | 1 | 0 | 0 | DZ-SS11/002 |
| 360 | mirrored | history BindSelfOrderFromDrop (query flags 0xd) this turn | case 0x1402e95c6: calls history_query; imm 0x62, 0xd | 1 | 0 | 0 | DZ-SS11/028 |
| 362 | mirrored | history RearguardAttackBattleDriveCheck this turn | case 0x1402e8f36: calls history_query; imm 0x49 | 1 | 0 | 0 | DZ-SS11/031 |
| 1053 | mirrored | mod engine: the revealed card has not the declared name |  | 1 | 0 | 0 | EB07/004 |
| 1070 | mirrored | mod engine: battle slot `count` of this player marked in THIS battle (approxfix.c, 10.6.138) |  | 1 | 0 | 0 | BT16/113 |
| 1071 | mirrored | mod engine (gc1.c, 10.6.158 test build): your opponent's rear-guards at {REST} <cmp> count |  | 1 | 0 | 0 | G-BT04/099 |
| 1072 | mirrored | mod engine (gc1.c): your units at {REST} in your front row <cmp> count |  | 1 | 0 | 0 | G-CB02/013 |
| 1075 | mirrored | mod engine (gc1.c): your card was put into the drop zone from your soul this turn (otherev.c 907 turn) |  | 1 | 0 | 0 | G-BT04/016 |
| 1076 | mirrored | mod engine (gc1.c): a face up card in your damage zone shares a name with your heart card |  | 1 | 0 | 0 | G-FC01/009 |
| 1079 | mirrored | mod engine (gc1.c, test build): this unit is NOT hollowed (card_is_hollow 0x1401185f0 negated) |  | 1 | 0 | 0 | G-BT06/090 |
| 1081 | mirrored | mod engine (gc1.c, test build): no unit was placed on your opponent's VC during the ride phase of their preceding turn (426 stamped in the ride phase / stride step) |  | 1 | 0 | 0 | G-BT06/104 |
| 1083 | mirrored | G test engine (gc1.c): action 1947's power sum for this card this turn <cmp> count (G-FC03/020) |  | 1 | 0 | 0 | G-FC03/020 |
| 1086 | mirrored | mod engine (gc1.c gfix round 2, test build): this ability's Discard results, both players (store type 2) <cmp> count |  | 1 | 0 | 0 | G-FC02/009 |
| 1087 | mirrored | mod engine (gc1.c gfix round 2, test build): two or more cards this ability put into the drop, all the same grade |  | 1 | 0 | 0 | G-CB04/016 |
| 1091 | mirrored | mod engine (gc1.c gfix round 2, test build): turn slot `count` NOT marked by this card this turn (1069 negated) |  | 1 | 0 | 0 | G-FC02/041 |
| 1092 | mirrored | mod engine (gc1.c gfix round 2, test build): the turn player's attacks this turn (RG 176 + VC 25) <cmp> count |  | 1 | 0 | 0 | G-BT09/104 |
| 1097 | mirrored | mod engine (gc1.c g-text-only, test build): this card's additional turn from action 1977 (G-BT14/005 Heritage) |  | 1 | 0 | 0 | G-BT14/005 |

## Cost types (cost low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 22 | inferred | SB 1+ |  | 3 | 5 | 0 | D-BT05/018, D-BT05/SP18, DZ-SS11/FFR16 |
| 19 | inferred | retire 1+ token units |  | 3 | 4 | 0 | D-BT05/012, D-BT05/SP12, D-BT05/T01 |
| 29 | inferred | retire a named RG and a token |  | 3 | 1 | 0 | BT06/013, D-BT08/011, D-BT08/FFR11 |
| 40 | inferred | reveal N cards of different grades |  | 2 | 1 | 0 | D-BT13/083, D-BT13/087 |
| 39 | inferred | put the named units into the soul |  | 9 | 0 | 3 | BT01/012, BT01/014, BT02/002 +6 |
| 46 | missing |  |  | 3 | 0 | 0 | DZ-BT05/041, DZ-BT05/FR42, DZ-BT05/SR41 |
| 16 | missing |  |  | 2 | 0 | 0 | D-BT04/051, D-BT13/T01 |
| 30 | missing |  |  | 2 | 0 | 0 | D-PR/389, D-SS11/FFR01 |
| 8 | missing |  |  | 1 | 0 | 0 | D-SS01/036 |
| 14 | missing |  |  | 1 | 0 | 0 | D-BT01/067 |
| 23 | missing |  |  | 1 | 0 | 0 | D-PR/092 |
| 41 | missing |  |  | 1 | 0 | 0 | D-LBT04/079 |
| 45 | missing |  |  | 1 | 0 | 0 | DZ-BT05/093 |
| 1 | mirrored | CB |  | 4210 | 116 | 28 | BT01/001, BT01/002, BT01/004 +4050 |
| 2 | mirrored | SB |  | 2285 | 107 | 17 | BT01/009, BT01/013, BT01/020 +2232 |
| 4 | mirrored | this into soul |  | 1115 | 100 | 20 | BT01/078, BT02/001, BT02/023 +1100 |
| 3 | mirrored | discard |  | 1186 | 60 | 26 | BT01/011, BT01/015, BT01/019 +1158 |
| 36 | mirrored | EB |  | 774 | 45 | 0 | D-IB01/009, D-PR/1012, D-PR/1016 +762 |
| 7 | mirrored | retire |  | 610 | 45 | 8 | BT01/016, BT02/013, BT02/024 +591 |
| 18 | mirrored | pay one of the following options (entries with entry condition 18 = option index; pay kind 0x1a, no act) |  | 75 | 21 | 0 | D-BT03/050, D-BT03/SP28, D-PR/1171 +65 |
| 33 | mirrored | FightActRemoval: remove the chosen cards from the game (pay kind 0x16) |  | 99 | 19 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +96 |
| 9 | mirrored | bind |  | 322 | 18 | 1 | BT08/017, BT08/S12, BT12/004 +307 |
| 11 | mirrored | put on the bottom of the deck |  | 419 | 16 | 4 | BT05/034, BT07/007, BT07/S07 +413 |
| 5 | mirrored | reveal (this card / a matching card from hand) |  | 160 | 12 | 0 | BT15/052, BT15/059, BT15/086 +157 |
| 6 | mirrored | {REST} this unit |  | 193 | 11 | 4 | BT01/003, BT01/043, BT01/049 +182 |
| 12 | mirrored | put into the drop zone (top N of the deck / this card) |  | 87 | 11 | 1 | BT02/003, BT02/051, BT02/S03 +84 |
| 27 | mirrored | discard cards with a total grade >= N (the Stride Step cost; action 206 cards count as grade N) |  | 631 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +628 |
| 28 | mirrored | turn N face-down cards of the zone face up (G zone: 'turn a card from G zone face up') |  | 385 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +373 |
| 31 | mirrored | put N chosen cards into the ride deck face up |  | 39 | 3 | 0 | D-BT09/097, D-BT12/003, D-BT12/006 +36 |
| 26 | mirrored | pay kind 0x13: FightActReturnHand (the chosen cards to your hand) |  | 20 | 2 | 0 | D-BT07/042, D-BT07/FR21, EB02/016 +17 |
| 35 | mirrored | bind face down (cost act 0x17): this card or the zone's cards |  | 16 | 2 | 0 | D-BT10/017, D-BT10/018, D-BT10/059 +13 |
| 24 | mirrored | Soul-Blast N cards with different grades (cost act 2) |  | 13 | 1 | 0 | D-BT07/005, D-BT07/DSR02, D-BT07/FFR05 +10 |
| 43 | mirrored | pay kind 4: FightActPutSoul (the chosen cards into your soul) |  | 4 | 1 | 0 | DZ-BT04/016, DZ-BT04/FFR16, DZ-BT04/SEC05 +1 |
| 44 | mirrored | pay kind 0x59: FightActPutGauge kind 4 (the chosen cards become regress gauges) |  | 2 | 1 | 0 | D-PR/1151, DZ-BT05/080 |
| 34 | mirrored | lock N of your rear-guards |  | 59 | 0 | 0 | BT12/003, BT12/007, BT12/008 +56 |
| 10 | mirrored | put on the top of the deck |  | 43 | 0 | 1 | BT05/022, BT05/026, BT05/041 +39 |
| 15 | mirrored | put a card from hand into the damage zone |  | 25 | 0 | 0 | BT06/002, BT06/011, BT06/025 +21 |
| 48 | mirrored | retire one or more, up to N (cost act 7) |  | 11 | 0 | 0 | DZ-BT08/017, DZ-BT08/FFR17, DZ-BT08/SR37 +8 |
| 20 | mirrored | this card / unit on top of the deck |  | 9 | 0 | 3 | BT01/010, BT01/S08, BT03/009 +6 |
| 21 | mirrored | pay kind 0x11: FightActReturnDeck with reveal (the chosen cards revealed, then to the deck) |  | 8 | 0 | 0 | D-BT05/076, D-LBT01/045, DZ-BT10/066 +5 |
| 25 | mirrored | pay kind 0x12: FightActScout (the chosen cards go to your scout zone) |  | 6 | 0 | 0 | D-BT06/079, D-BT13/045, D-BT13/FR21 +3 |
| 32 | mirrored | pay kind 0xd: one or more, up to N, of the chosen cards into the drop zone |  | 6 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +3 |
| 37 | mirrored | pay kind 0xd: the chosen cards into the drop zone |  | 5 | 0 | 0 | D-BT12/007, D-BT12/008, D-BT12/FFR07 +2 |
| 17 | mirrored | pay kind 0xd (0x140321950): the chosen cards into the drop zone, a unit on a circle is retired |  | 4 | 0 | 0 | D-BT03/005, D-BT03/SP05, D-SS11/SEC11 +1 |
| 42 | mirrored | pay kind 3 (0x140321950): discard one or more, up to N (shortcut: zero is not offered) |  | 4 | 0 | 0 | DZ-BT01/107, DZ-BT09/026, DZ-BT09/FR13 +1 |
| 38 | mirrored | pay kind 0xd: the chosen cards into the drop zone |  | 1 | 0 | 0 | BT01/005 |
| 47 | mirrored | pay kind 0x5b: FightActPutGauge kind 1 (the chosen cards become plant gauges) |  | 1 | 0 | 0 | DZ-SS08/T01 |

## Effect actions

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 23 | inferred | drive +N | effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | 380 | 48 | 0 | BT11/003, BT11/S03, D-BT01/008 +345 |
| 14 | inferred | rear-guards cannot be chosen by the opponent | effect dispatcher case 0x1402f60dc: status 8 CannotChoice (action -> status table 0x140802 | 157 | 20 | 0 | D-BT01/020, D-BT01/034, D-BT01/DSR01 +150 |
| 208 | inferred | activate persona ride | effect dispatcher 0x1402f5140 case 0x1402f5b69: builds FightActAbilityPersonaRide | 36 | 20 | 0 | D-BT08/033, D-BT10/036, D-BT10/FR41 +33 |
| 29 | inferred | call as {REST} to separate RCs | effect dispatcher 0x1402f5140 case 0x1402f51ce: builds FightActCall | 74 | 15 | 1 | BT05/022, BT05/026, BT05/041 +71 |
| 31 | inferred | heal | effect dispatcher 0x1402f5140 case 0x1402f54d7: builds FightActHeal | 55 | 15 | 0 | BT06/009, BT06/021, BT06/S09 +50 |
| 280 | inferred | rear-guards cannot be moved by the opponent | effect dispatcher case 0x1402f6049: status 149 CannotPutNonRCircleOpponentCardAbility (act | 4 | 10 | 0 | D-PR/1015, D-SS11/045, DZ-BT09/065 +1 |
| 178 | inferred | can be played from drop | effect dispatcher case 0x1402f60dc: status 88 CanPlayFromDrop (action -> status table 0x14 | 45 | 8 | 0 | D-BT11/038, D-BT11/FR07, D-LBT03/025 +42 |
| 135 | inferred | gets the power of the chosen unit | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 18 | 8 | 0 | D-BT05/013, D-BT05/SP13, D-BT12/015 +15 |
| 21 | inferred | can attack from the back row | effect dispatcher case 0x1402f60dc: status 14 AttackFromBackCircle (action -> status table | 80 | 7 | 0 | D-BT02/009, D-BT02/SP09, D-BT03/DSR01 +77 |
| 179 | inferred | to the deck bottom instead of the drop | effect dispatcher case 0x1402f60dc: status 89 EndPlayPutDeckBottom (action -> status table | 23 | 5 | 0 | D-LBT03/025, D-LBT03/FR25, DZ-BT02/021 +20 |
| 105 | inferred | return to the deck | effect dispatcher 0x1402f5140 case 0x1402f5516: builds FightActReturnDeck | 152 | 4 | 10 | BT01/020, BT01/025, BT01/027 +140 |
| 71 | inferred | cannot intercept | effect dispatcher case 0x1402f60dc: status 39 CannotIntercept (action -> status table 0x14 | 86 | 4 | 2 | BT02/006, BT02/S06, BT06/007 +83 |
| 287 | inferred | you cannot persona ride this turn | effect dispatcher case 0x1402f60dc: status 156 CannotPersonaRide (action -> status table 0 | 7 | 4 | 0 | D-PR/690, D-PR/761, D-PR/763 +4 |
| 114 | inferred | +N power for each card paid | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 4 | 0 | D-BT05/012, D-BT05/SP12, D-BT05/T01 |
| 56 | inferred | CONT: power per matching rear-guard | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 23 | 3 | 0 | BT04/020, BT04/S11, BT10/003 +20 |
| 160 | inferred | persona ride also powers the back row | effect dispatcher case 0x1402f60dc: status 80 PersonaRideIncPowerBC (action -> status tabl | 11 | 3 | 0 | D-BT07/030, D-BT07/FR31, D-BT08/026 +8 |
| 128 | inferred | turn a damage card face up | effect dispatcher 0x1402f5140 case 0x1402f568f: builds FightActFaceChange | 307 | 2 | 8 | BT01/005, BT01/028, BT01/059 +303 |
| 207 | inferred | FightActUnstride: a G unit off the VC returns to the G zone face up (G guardian use only) | effect dispatcher 0x1402f5140 case 0x1402f5b48: builds FightActUnstride | 179 | 2 | 0 | D-SS03/017, DZ-BT06/FFR15, G-BT04/002 +176 |
| 26 | inferred | deal N damage to the chosen vanguard | effect dispatcher 0x1402f5140 case 0x1402f5463: per target card+0x28 += the per-x amount ( | 60 | 2 | 0 | BT15/002, BT15/S02, BT17/003 +56 |
| 221 | inferred | put a Dragontree marker | effect dispatcher 0x1402f5140 case 0x1402f5cb1: builds FightActPutMarker | 43 | 2 | 0 | D-BT09/003, D-BT09/006, D-BT09/009 +40 |
| 58 | inferred | battles every front row unit | effect dispatcher case 0x1402f60dc: status 28 AllBattleFrontUnit (action -> status table 0 | 18 | 2 | 1 | BT06/006, BT06/S06, BT09/008 +15 |
| 80 | inferred | CONT: power per opponent's open RC | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 15 | 2 | 0 | BT14/008, BT14/S08, D-BT03/002 +12 |
| 34 | inferred | player status 18 DarkNight (the 1-World half of the World CONT; the count split is from the text) | effect dispatcher case 0x1402f60dc: status 18 DarkNight (action -> status table 0x14080292 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 35 | inferred | player status 19 AbyssalDarkNight (2+ Worlds; the count split is from the text) | effect dispatcher case 0x1402f60dc: status 19 AbyssalDarkNight (action -> status table 0x1 | 6 | 2 | 0 | D-BT01/043, D-BT01/094, D-BT02/094 +3 |
| 242 | inferred | lock | effect dispatcher 0x1402f5140 case 0x1402f5d36: builds FightActLock | 129 | 1 | 1 | BT12/005, BT12/006, BT12/031 +126 |
| 136 | inferred | call the matching revealed cards to GC at {REST} | effect dispatcher 0x1402f5140 case 0x1402f56a6: builds FightActCallGuardian | 119 | 1 | 2 | BT14/011, BT14/012, BT14/013 +114 |
| 209 | inferred | power + the retired token's power | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT08/011, D-BT08/FFR11 |
| 52 | inferred | cannot attack (Lord) | effect dispatcher case 0x1402f60dc: status 24 CannotAttack (action -> status table 0x14080 | 282 | 0 | 7 | BT09/002, BT09/003, BT09/004 +279 |
| 137 | inferred | top of deck into damage | effect dispatcher 0x1402f5140 case 0x1402f56bd: builds FightActPutDamageZone | 98 | 0 | 2 | BT07/048, BT07/055, BT07/068 +93 |
| 247 | inferred | unlock | effect dispatcher 0x1402f5140 case 0x1402f5e73: builds FightActUnlock | 46 | 0 | 0 | BT14/003, BT14/S03, D-SS04/017 +43 |
| 138 | inferred | exchange the positions of two rear-guards | effect dispatcher case 0x1402f56eb | 11 | 0 | 1 | BT13/039, BT16/142, D-BT06/009 +8 |
| 334 | inferred | CONT: power per your open RC | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 11 | 0 | 0 | BT14/008, BT14/S08, DZ-BT05/065 +8 |
| 288 | inferred | CONT: power per same-clan card in soul | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 1 | BT03/002, BT03/S01, BT07/005 +6 |
| 73 | inferred | your opponent cannot call to GC from hand this battle | effect dispatcher case 0x1402f60dc: status 41 CannotCallGuardian (action -> status table 0 | 8 | 0 | 1 | BT08/067, BT11/007, BT11/S07 +5 |
| 123 | inferred | player status 9 PlayOrder: `amount` more orders this turn, added up per activation | effect dispatcher case 0x1402f60dc: status 9 PlayOrder (action -> status table 0x140802920 | 7 | 0 | 0 | D-LBT01/006, D-LBT01/060, D-LBT01/SP06 +4 |
| 257 | inferred | power per matching card in your bind zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7 | 0 | 1 | BT12/004, BT12/S04, D-BT12/061 +4 |
| 185 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5b05: builds FightActDeclaration | 6 | 0 | 0 | D-LBT03/006, D-LBT03/090, D-LBT03/FFR06 +3 |
| 235 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5d01: builds FightActDeclaration | 6 | 0 | 0 | D-BT10/010, D-BT10/087, D-BT10/FFR10 +3 |
| 226 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5ced: builds FightActAbilityOverTrigger, FightAc | 5 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +2 |
| 402 | inferred | player status: the next play of card replace_value pays amount less CB (until end of turn) | effect dispatcher case 0x1402f60dc: status 226 NextPlayOrderDecreaseCB (action -> status t | 5 | 0 | 0 | DZ-BT07/078, DZ-BT07/FR22, DZ-BT12/013 +2 |
| 148 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f583e: deck-return builder 0x1402ffb40 (not top,  | 4 | 0 | 0 | D-LBT01/036, D-LBT01/090, D-LBT01/SP31 +1 |
| 184 | missing |  | effect dispatcher case 0x1402f60dc: status 91 OriginStartupAbilityCostCB (action -> status | 4 | 0 | 0 | D-LBT03/022, D-LBT03/FR20, G-BT02/012 +1 |
| 198 | missing |  | effect dispatcher case 0x1402f60dc: status 100 CannotGetContAbility (action -> status tabl | 4 | 0 | 0 | D-BT07/002, D-BT07/FFR02, DZ-BT03/067 +1 |
| 239 | missing |  | effect dispatcher case 0x1402f60dc: status 122 OriginStartupAbilityCostReducedByCB (action | 4 | 0 | 0 | D-BT10/060, D-LBT04/066, DZ-BT08/059 +1 |
| 329 | missing |  | effect dispatcher case 0x1402f60dc: status 179 HaveCannonballAbilityCostReducedBySB (actio | 4 | 0 | 0 | DZ-LBT01/004, DZ-LBT01/FFR04, DZ-LBT01/LSR03 +1 |
| 336 | missing |  | effect dispatcher case 0x1402f60dc: status 183 NotAttackDiscardFromHand (action -> status  | 4 | 0 | 0 | DZ-LBT01/001, DZ-LBT01/FFR01, DZ-LBT01/LSR01 +1 |
| 407 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | DZ-BT07/019, DZ-BT07/FFR19, DZ-BT07/SEC06 +1 |
| 98 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT04/094, D-LBT04/046, D-LBT04/FR29 |
| 112 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT04/060, D-PR/505, DZ-SS01/FFR09 |
| 171 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 3 | 0 | 0 | D-BT06/004, D-BT06/074, D-BT06/FFR04 |
| 238 | missing |  | effect dispatcher case 0x1402f60dc: status 121 Alchemagic (action -> status table 0x140802 | 3 | 0 | 0 | D-BT10/013, D-BT10/FFR13, D-BT10/SEC04 |
| 269 | inferred | CONT: power per same-clan rear-guard | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 3 | BT01/001, BT01/S01, G-CMB01/014 |
| 285 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f60f7: builds FightActAppendAdditional | 3 | 0 | 0 | D-BT13/008, D-BT13/FFR08, D-BT13/SEC02 |
| 302 | inferred | status 1 Power: + the original power of the cards this ability called (per_x case 0x1402f6849 like 381; G-BT04/038) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | EB01/005, G-BT04/038, G-TCB02/015 |
| 306 | missing |  | effect dispatcher case 0x1402f60dc: status 165 SelfMagazineSelectFromDeckThisCard (action  | 3 | 0 | 0 | DZ-BT02/018, DZ-BT02/FFR18, DZ-BT02/SR38 |
| 307 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT02/023, DZ-BT02/FR09, DZ-BT02/SR11 |
| 320 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT03/038, DZ-BT03/FR39, DZ-BT03/SR37 |
| 330 | inferred | status 180 AttackFromCenterBackCircle: CONT, the unit on the back centre can attack a vanguard (INFERRED from the status name + G-CB04/025 text) | effect dispatcher case 0x1402f60dc: status 180 AttackFromCenterBackCircle (action -> statu | 3 | 0 | 0 | DZ-BT03/033, DZ-BT03/FR29, DZ-BT03/SR29 |
| 338 | missing |  | effect dispatcher case 0x1402f60dc: status 185 RetreatFromGuardianCircleBind (action -> st | 3 | 0 | 0 | DZ-SS01/021, DZ-SS01/023, DZ-SS01/025 |
| 345 | missing |  | effect dispatcher case 0x1402f60dc: status 191 SelfUnitCardSelectFromDeckThisCard (action  | 3 | 0 | 0 | D-PR/531, DZ-BT12/Re09, DZ-SS11/FFR15 |
| 346 | missing |  | effect dispatcher case 0x1402f60dc: status 192 DeckFromRCPutDropInsteadAppendHand (action  | 3 | 0 | 0 | D-PR/531, DZ-BT12/Re09, DZ-SS11/FFR15 |
| 352 | missing |  | effect dispatcher case 0x1402f60dc: status 195 OriginOperateAbilityCostReducedByCB (action | 3 | 0 | 0 | DZ-BT04/009, DZ-BT04/FFR09, DZ-BT04/SR17 |
| 355 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT04/031, DZ-BT04/FR25, DZ-BT04/SR25 |
| 356 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT04/027, DZ-BT04/FR17, DZ-BT04/SR18 |
| 375 | missing |  | effect dispatcher case 0x1402f60dc: status 206 OriginAutoAbilityCostCB (action -> status t | 3 | 0 | 0 | DZ-BT05/007, DZ-BT05/FFR07, DZ-BT05/SR15 |
| 388 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f611e: builds FightActAppendAdditional | 3 | 0 | 1 | BT08/100, BT09/097, BT09/100 |
| 390 | missing |  | effect dispatcher case 0x1402f60dc: status 216 TreatTokenUnit (action -> status table 0x14 | 3 | 0 | 0 | DZ-BT06/044, DZ-BT06/FR49, DZ-BT06/SR43 |
| 393 | missing |  | effect dispatcher case 0x1402f60dc: status 219 CannotMoveOtherAreaOpponentCardAbility (act | 3 | 0 | 0 | DZ-BT06/026, DZ-BT06/FR11, DZ-BT06/SR14 |
| 412 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/027, DZ-BT08/FR17, DZ-BT08/SR18 |
| 415 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/017, DZ-BT08/FFR17, DZ-BT08/SR37 |
| 76 | missing |  | effect dispatcher case 0x1402f60dc: status 43 CannotHitGradeLE (action -> status table 0x1 | 2 | 0 | 0 | D-BT02/017, D-BT02/SP17 |
| 78 | missing |  | effect dispatcher case 0x1402f60dc: status 45 CannotCallNotCenterBack (action -> status ta | 2 | 0 | 0 | D-BT04/SP49, D-SS01/048 |
| 87 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT03/001, D-BT03/SP01 |
| 106 | missing |  | effect dispatcher case 0x1402f60dc: status 56 ChangeRDCostThisUnitPutSoul (action -> statu | 2 | 0 | 0 | D-BT03/013, D-BT03/SP13 |
| 120 | missing |  | effect dispatcher case 0x1402f60dc: status 60 CostNumPutDropFromOrderZone (action -> statu | 2 | 0 | 0 | D-BT04/048, D-BT04/SP43 |
| 122 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | D-LBT01/039, D-LBT01/SP28 |
| 124 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-LBT01/014, D-LBT01/SP14 |
| 133 | missing |  | effect dispatcher case 0x1402f60dc: status 63 CannotRideAbility (action -> status table 0x | 2 | 0 | 0 | D-SS02/002, D-SS02/SP02 |
| 151 | missing |  | effect dispatcher case 0x1402f60dc: status 72 AllBattleSelectCircleUnit (action -> status  | 2 | 0 | 0 | D-LBT01/021, D-LBT01/SP21 |
| 163 | missing |  | effect dispatcher case 0x1402f60dc: status 83 SelfVanguardCostDiscardNum (action -> status | 2 | 0 | 0 | D-PR/245, D-SS11/FFR04 |
| 172 | missing |  | effect dispatcher case 0x1402f60dc: status 85 SCNumSelfCardAbility (action -> status table | 2 | 0 | 0 | D-BT06/006, D-BT06/FFR06 |
| 173 | missing |  | effect dispatcher case 0x1402f60dc: status 86 CannotCallPrisonAbility (action -> status ta | 2 | 0 | 0 | D-BT06/045, D-BT06/FR19 |
| 177 | missing |  | effect dispatcher case 0x1402f60dc: status 87 ChangeCannonballAbility (action -> status ta | 2 | 0 | 0 | D-LBT03/050, D-LBT03/FR37 |
| 194 | missing |  | effect dispatcher case 0x1402f60dc: status 96 HitNotOpponentGuardianTotalGradeGE (action - | 2 | 0 | 0 | D-BT07/010, D-BT07/FFR10 |
| 196 | missing |  | effect dispatcher case 0x1402f60dc: status 98 CannotEquipmentVanguard (action -> status ta | 2 | 0 | 0 | D-BT07/018, D-BT07/FR03 |
| 214 | missing |  | effect dispatcher case 0x1402f60dc: status 107 CannotCallFromDrop (action -> status table  | 2 | 0 | 0 | D-PR/504, DZ-SS01/FFR12 |
| 216 | missing |  | effect dispatcher case 0x1402f60dc: status 109 GetNameStealthBindZoneGF (action -> status  | 2 | 0 | 0 | D-PR/389, D-SS11/FFR01 |
| 219 | missing |  | effect dispatcher case 0x1402f60dc: status 112 NotPayRDCostG3 (action -> status table 0x14 | 2 | 0 | 0 | D-BT09/092, D-LBT04/067 |
| 251 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT12/021, D-BT12/FR09 |
| 255 | missing |  | effect dispatcher case 0x1402f60dc: status 129 OpponentRThisUnitAttackHitBindNotRetreat (a | 2 | 0 | 0 | D-BT11/038, D-BT11/FR07 |
| 256 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT12/041, D-BT12/FR12 |
| 262 | missing |  | effect dispatcher case 0x1402f60dc: status 133 TreatGrade (action -> status table 0x140802 | 2 | 0 | 0 | D-BT12/001, D-BT12/FFR01 |
| 265 | missing |  | effect dispatcher case 0x1402f60dc: status 134 HitNotOpponentGuardianTotalShieldGE (action | 2 | 0 | 0 | D-BT11/044, D-BT11/FR21 |
| 266 | missing |  | effect dispatcher case 0x1402f60dc: status 135 SelfBaromagnesOpponentPutDeckBottomNotPutSo | 2 | 0 | 0 | D-BT12/022, D-BT12/FR10 |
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
| 351 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT04/069, DZ-BT04/073 |
| 357 | missing |  | effect dispatcher case 0x1402f60dc: status 197 RetreatFromGuardianCircleBindFaceDown (acti | 2 | 0 | 0 | DZ-BT04/048, DZ-BT04/FR14 |
| 358 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT04/062, DZ-BT04/FR40 |
| 374 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-BT05/065, DZ-BT05/FR46 |
| 408 | missing |  | effect dispatcher case 0x1402f60dc: status 228 EndPlayBind (action -> status table 0x14080 | 2 | 0 | 0 | D-PR/1120, DZ-BT12/Re02 |
| 422 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | DZ-SS11/008, DZ-SS11/FFR02 |
| 42 | inferred | FightActReturnDeck (0x1402ffb40 flags 0, 1, 0, 1, dispatcher 0x1402f559b): revealed, then to the deck bottom | effect dispatcher 0x1402f5140 case 0x1402f559b: builds FightActReturnDeck | 1 | 0 | 0 | D-BT03/100 |
| 44 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT01/095 |
| 48 | missing |  | effect dispatcher case 0x1402f60dc: status 23 AlchemagicSameName (action -> status table 0 | 1 | 0 | 0 | D-BT02/109 |
| 59 | missing |  | effect dispatcher case 0x1402f60dc: status 29 CannotRideFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 60 | missing |  | effect dispatcher case 0x1402f60dc: status 30 CannotCallFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 61 | missing |  | effect dispatcher case 0x1402f60dc: status 31 CannotMoveFront (action -> status table 0x14 | 1 | 0 | 0 | D-BT02/115 |
| 64 | missing |  | effect dispatcher case 0x1402f60dc: status 34 DriveCheckTriggerPower (action -> status tab | 1 | 0 | 0 | D-BT02/103 |
| 85 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 1 | 0 | 0 | D-BT03/089 |
| 89 | missing |  | effect dispatcher case 0x1402f60dc: status 48 CannotAttackFromFront (action -> status tabl | 1 | 0 | 0 | D-BT03/112 |
| 90 | missing |  | effect dispatcher case 0x1402f60dc: status 49 LostIntercept (action -> status table 0x1408 | 1 | 0 | 0 | D-BT03/074 |
| 91 | missing |  | effect dispatcher case 0x1402f60dc: status 50 LostBoost (action -> status table 0x14080292 | 1 | 0 | 0 | D-BT03/074 |
| 100 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f565b: builds FightActAbilityPlayOrder | 1 | 0 | 0 | D-BT03/108 |
| 170 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT06/070 |
| 181 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT03/057 |
| 183 | missing |  | effect dispatcher case 0x1402f60dc: status 90 RDCostGrade3LuticiaSBLuticia (action -> stat | 1 | 0 | 0 | D-LBT03/068 |
| 186 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT07/076 |
| 217 | missing |  | effect dispatcher case 0x1402f60dc: status 110 TreatNormalUnitSelfTriggerUnitInRearguardOr | 1 | 0 | 0 | D-PR/394 |
| 220 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT09/097 |
| 230 | missing |  | effect dispatcher case 0x1402f60dc: status 115 PutDeckOrBindOA_TrinkstarAH_OtherPD (action | 1 | 0 | 0 | D-PR/506 |
| 248 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5e87: builds FightActPutOrderZone | 1 | 0 | 0 | D-PR/553 |
| 259 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT12/091 |
| 261 | missing |  | effect dispatcher case 0x1402f60dc: status 132 SelfCardAbilityCostRevealG3FromSelfHandGrad | 1 | 0 | 0 | D-BT12/085 |
| 272 | missing |  | effect dispatcher 0x1402f5140 case 0x1402f5f0d: builds FightActPutRideDeck | 1 | 0 | 0 | D-BT13/T01 |
| 294 | missing |  | effect dispatcher case 0x1402f60dc: status 159 PlayBlitzOrderNum (action -> status table 0 | 1 | 0 | 0 | DZ-BT01/131 |
| 301 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT01/107 |
| 326 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT03/094 |
| 333 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-LBT01/080 |
| 340 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/664 |
| 342 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/797 |
| 365 | missing |  | effect dispatcher case 0x1402f60dc: status 201 CanHaveRegressGauge (action -> status table | 1 | 0 | 0 | DZ-BT05/T02 |
| 368 | missing |  | effect dispatcher case 0x1402f6049: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT07/108 |
| 373 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT05/069 |
| 377 | missing |  | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT05/085 |
| 392 | missing |  | effect dispatcher case 0x1402f6049: status 218 CannotNormalCallNotExistsTokenUnitRC (actio | 1 | 0 | 0 | DZ-BT06/099 |
| 395 | missing |  | effect dispatcher case 0x1402f60dc: status 221 CanPlayBlitzOrderUpToTimes (action -> statu | 1 | 0 | 0 | DZ-BT07/T04 |
| 396 | missing |  | effect dispatcher case 0x1402f60dc: status 222 RDCostPayCannotDisCardThisCard (action -> s | 1 | 0 | 0 | DZ-BT07/T04 |
| 397 | missing |  | effect dispatcher case 0x1402f60dc: status 223 SelfAbilitySelectCardInHandCannotSelectAndD | 1 | 0 | 0 | DZ-BT07/T04 |
| 403 | missing |  | effect dispatcher case 0x1402f6049: status 227 SelfVRidedThisTurnSelfVAppendTriggerAndStra | 1 | 0 | 0 | DZ-BT07/123 |
| 406 | missing |  | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT07/108 |
| 416 | missing |  | effect dispatcher case 0x1402f60dc: status 232 CanPlayIgnoreGrade (action -> status table  | 1 | 0 | 0 | DZ-SS09/019 |
| 420 | missing |  | effect dispatcher case 0x1402f60dc: status 234 LostAllAbility (action -> status table 0x14 | 1 | 0 | 0 | DZ-SS11/001 |
| 421 | missing |  | effect dispatcher case 0x1402f60dc: status 235 CannotGetAbility (action -> status table 0x | 1 | 0 | 0 | DZ-SS11/001 |
| 591 | missing |  |  | 1 | 0 | 0 | D-BT11/EX20 |
| 592 | missing |  |  | 1 | 0 | 0 | D-BT11/EX16 |
| 593 | missing |  |  | 1 | 0 | 0 | D-BT11/EX16 |
| 594 | missing |  |  | 1 | 0 | 0 | D-BT11/EX20 |
| 605 | missing |  |  | 1 | 0 | 0 | D-BT12/EX07 |
| 606 | missing |  |  | 1 | 0 | 0 | D-BT12/EX01 |
| 620 | missing |  |  | 1 | 0 | 0 | DZ-BT05/EX36 |
| 948 | missing |  |  | 1 | 0 | 0 | G-EB01/010 |
| 975 | missing |  |  | 1 | 0 | 0 | G-BT14/001 |
| 1 | mirrored | power | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7218 | 116 | 28 | BT01/004, BT01/005, BT01/008 +6458 |
| 5 | mirrored | draw | effect dispatcher 0x1402f5140 case 0x1402f51e5: builds FightActDraw | 2153 | 116 | 14 | BT01/017, BT01/025, BT01/043 +2117 |
| 2 | mirrored | shield | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 978 | 113 | 2 | BT02/041, BT02/049, BT02/056 +968 |
| 4 | mirrored | call to RC | effect dispatcher 0x1402f5140 case 0x1402f51b7: builds FightActCall | 2823 | 108 | 25 | BT01/001, BT01/003, BT01/016 +2642 |
| 13 | mirrored | cannot be hit until end of battle | effect dispatcher case 0x1402f60dc: status 7 CannotHit (action -> status table 0x140802920 | 338 | 107 | 25 | BT01/011, BT01/015, BT01/019 +333 |
| 27 | mirrored | discard | effect dispatcher 0x1402f5140 case 0x1402f54af: builds FightActDiscard | 514 | 103 | 4 | BT01/035, BT01/069, BT01/070 +510 |
| 12 | mirrored | shuffle | effect dispatcher 0x1402f5140 case 0x1402f52af: builds FightActShuffle | 2423 | 78 | 24 | BT01/001, BT01/003, BT01/010 +2325 |
| 9 | mirrored | look at the top N | effect dispatcher 0x1402f5140 case 0x1402f5256: builds FightActLook | 1381 | 69 | 8 | BT01/007, BT01/S06, BT02/021 +1357 |
| 17 | mirrored | {STAND} | effect dispatcher 0x1402f5140 case 0x1402f5413: builds FightActStand | 859 | 69 | 6 | BT01/004, BT01/008, BT01/028 +817 |
| 3 | mirrored | critical | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 581 | 69 | 9 | BT01/005, BT01/010, BT01/S08 +569 |
| 10 | mirrored | put into hand | effect dispatcher 0x1402f5140 case 0x1402f5281: builds FightActAppendHand | 780 | 65 | 1 | BT05/019, BT06/002, BT06/011 +774 |
| 22 | mirrored | put into soul | effect dispatcher 0x1402f5140 case 0x1402f543b: builds FightActPutSoul | 892 | 60 | 5 | BT01/073, BT01/076, BT02/078 +847 |
| 6 | mirrored | FightActCounterCharge: the targets (chosen face-down damage cards) turn face up | effect dispatcher 0x1402f5140 case 0x1402f5208: builds FightActCounterCharge | 410 | 58 | 0 | D-BT01/018, D-BT01/020, D-BT01/048 +406 |
| 11 | mirrored | reveal and put into hand | effect dispatcher 0x1402f5140 case 0x1402f5298: builds FightActAppendHand | 938 | 53 | 15 | BT01/010, BT01/016, BT01/034 +922 |
| 7 | mirrored | Soul Charge | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 746 | 51 | 13 | BT01/009, BT01/013, BT01/028 +732 |
| 18 | mirrored | give a CONT (hidden row) | effect dispatcher case 0x1402f60dc: status 11 AppendContAbility (action -> status table 0x | 534 | 50 | 1 | BT06/006, BT06/015, BT06/S06 +509 |
| 15 | mirrored | retire | effect dispatcher 0x1402f5140 case 0x1402f53ff: builds FightActRetreat | 1009 | 49 | 15 | BT01/002, BT01/009, BT01/013 +963 |
| 41 | mirrored | bottom of deck | effect dispatcher 0x1402f5140 case 0x1402f5570: builds FightActReturnDeck | 749 | 37 | 4 | BT01/007, BT01/S06, BT03/007 +730 |
| 8 | mirrored | reveal | effect dispatcher 0x1402f5140 case 0x1402f5242: builds FightActReveal | 511 | 37 | 6 | BT02/027, BT02/042, BT02/069 +505 |
| 25 | mirrored | delayed: end of that battle | effect dispatcher case 0x1402f60dc: status 15 AppendThatBattleEndAutoAbility (action -> st | 283 | 26 | 3 | BT01/020, BT01/074, BT08/007 +280 |
| 88 | mirrored | give an AUTO/ACT (hidden row) | effect dispatcher case 0x1402f60dc: status 47 AppendAutoAbility (action -> status table 0x | 1028 | 25 | 6 | BT01/004, BT01/S04, BT04/006 +966 |
| 65 | mirrored | delayed: end of that turn | effect dispatcher case 0x1402f60dc: status 35 AppendThatTurnEndAutoAbility (action -> stat | 483 | 23 | 8 | BT01/027, BT01/032, BT01/S11 +473 |
| 19 | mirrored | status 13 GetBoost: the targets get Boost (CONT or until the duration ends) | effect dispatcher case 0x1402f60dc: status 13 GetBoost (action -> status table 0x140802920 | 280 | 23 | 0 | BT12/003, BT12/007, BT12/008 +275 |
| 132 | mirrored | ride (stand) | effect dispatcher 0x1402f5140 case 0x1402f5f2c: builds FightActRide | 199 | 15 | 6 | BT01/012, BT01/014, BT01/037 +191 |
| 28 | mirrored | return to hand | effect dispatcher 0x1402f5140 case 0x1402f54c3: builds FightActReturnHand | 459 | 14 | 3 | BT02/020, BT02/034, BT02/035 +446 |
| 39 | mirrored | top of deck | effect dispatcher 0x1402f5140 case 0x1402f54eb: builds FightActReturnDeck | 201 | 14 | 1 | BT01/007, BT01/S06, BT03/013 +188 |
| 37 | mirrored | status 1 Power: multiplied by `amount` (double) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 12 | 0 | D-BT01/019, D-BT01/SP19 |
| 38 | mirrored | status 2 Critical: multiplied by `amount` (double) | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 2 | 12 | 0 | D-BT01/019, D-BT01/SP19 |
| 49 | mirrored | bind the top N of the deck | effect dispatcher 0x1402f5140 case 0x1402f55c6: builds FightActBind | 284 | 11 | 1 | BT08/008, BT08/S08, BT12/029 +274 |
| 84 | mirrored | FightActPutOrderZone: the targets into your order zone (events 13/20/151/380/163/170/275/143/262/461) | effect dispatcher 0x1402f5140 case 0x1402f5626: builds FightActPutOrderZone | 150 | 11 | 0 | D-BT03/005, D-BT03/083, D-BT03/090 +142 |
| 70 | mirrored | status 38 GetIntercept: the targets get Intercept | effect dispatcher case 0x1402f60dc: status 38 GetIntercept (action -> status table 0x14080 | 120 | 11 | 0 | BT12/003, BT12/007, BT12/008 +117 |
| 46 | mirrored | player status 22 GuardianCallLowerLimit: calls from hand to GC only N or more at the same time | effect dispatcher case 0x1402f60dc: status 22 GuardianCallLowerLimit (action -> status tab | 69 | 11 | 0 | D-BT01/074, D-BT02/051, D-BT02/072 +66 |
| 167 | mirrored | ride as rest | effect dispatcher 0x1402f5140 case 0x1402f58a7: builds FightActRide | 74 | 10 | 0 | BT13/029, D-BT06/011, D-BT06/FFR11 +71 |
| 74 | mirrored | player status CannotCallGuardianGradeGE: no guardians of grade >= amount from hand | effect dispatcher case 0x1402f60dc: status 42 CannotCallGuardianGradeGE (action -> status  | 45 | 9 | 1 | BT09/002, BT09/S02, BT16/003 +42 |
| 191 | mirrored | status CannotPlay: this card cannot be played (card rule) | effect dispatcher case 0x1402f60dc: status 93 CannotPlay (action -> status table 0x1408029 | 8 | 8 | 0 | D-BT07/042, D-BT07/FR21, DZ-BT06/020 +5 |
| 43 | mirrored | status 21 AttackRearguardDriveCheck: you also drive check in the battles your rear-guards attack | effect dispatcher case 0x1402f60dc: status 21 AttackRearguardDriveCheck (action -> status  | 3 | 8 | 0 | D-BT01/022, D-BT01/SP22, D-PR/1061 |
| 174 | mirrored | remember the targets for a later select on zone 0x3F (engine 10.6.94: every unit an unlock noted) | effect dispatcher case 0x1402f59f3 | 184 | 7 | 1 | BT08/028, BT08/064, BT13/007 +180 |
| 289 | mirrored | Energy Charge | effect dispatcher 0x1402f5140 case 0x1402f5ebc: builds FightActEnergyCharge | 108 | 7 | 0 | D-PR/1000, D-PR/1008, D-PR/1010 +105 |
| 236 | mirrored | status 119 TreatSpecifyCard: also regarded as card `amount` (names, filters 1 / 3, persona ride) | effect dispatcher case 0x1402f60dc: status 119 TreatSpecifyCard (action -> status table 0x | 85 | 7 | 0 | D-BT10/011, D-BT10/FFR11, D-BT12/010 +82 |
| 99 | mirrored | status 12 Grade: this card gets grade +`amount` (added: card_grade 0x140116e30; CONT in its zones, or until the duration) | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 64 | 6 | 0 | D-BT04/100, D-BT04/105, D-BT08/078 +60 |
| 164 | mirrored | FightActRemoval: remove the targets from the game | effect dispatcher 0x1402f5140 case 0x1402f5878: builds FightActRemoval | 41 | 6 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +37 |
| 200 | mirrored | FightActGetCrest: you get the crest card of the target's card-id filter (crest zone = zone high 0x48) | effect dispatcher 0x1402f5140 case 0x1402f5b34: builds FightActGetCrest | 16 | 6 | 0 | D-BT11/EX10, D-BT12/EX12, D-BT12/EX16 +13 |
| 154 | mirrored | status 74 ChangeRDCostSB: you may ride from the ride deck with SB `amount` instead of the discard | effect dispatcher case 0x1402f60dc: status 74 ChangeRDCostSB (action -> status table 0x140 | 5 | 6 | 0 | D-LBT01/082, D-LBT01/SP41, D-SS06/002 +2 |
| 77 | mirrored | player status 44 CannotRide: you cannot ride cards passing the (replace, replace_value) pair | effect dispatcher case 0x1402f60dc: status 44 CannotRide (action -> status table 0x1408029 | 55 | 5 | 0 | D-BT04/SP49, D-BT07/026, D-BT07/FR23 +52 |
| 20 | mirrored | put into the drop zone | effect dispatcher 0x1402f5140 case 0x1402f5427: builds FightActRetreat, FightActPutDrop | 94 | 4 | 0 | BT02/026, BT06/071, BT11/003 +90 |
| 130 | mirrored | CONT status 62 GetFriend: the targets are "Friends" (read by condition 84) | effect dispatcher case 0x1402f60dc: status 62 GetFriend (action -> status table 0x14080292 | 32 | 4 | 0 | D-LBT02/004, D-LBT02/007, D-LBT02/016 +29 |
| 144 | mirrored | player status CannotGCallSentinel: no Sentinels to GC | effect dispatcher case 0x1402f60dc: status 67 CannotGCallSentinel (action -> status table  | 20 | 4 | 0 | D-BT11/067, D-BT11/EX12, D-BT12/EX14 +17 |
| 156 | mirrored | player status 76 NotPayRideDeckCost: the card (filter replace / replace_value) rides from the ride deck without the discard | effect dispatcher case 0x1402f60dc: status 76 NotPayRideDeckCost (action -> status table 0 | 11 | 4 | 0 | D-BT10/062, D-LBT02/033, D-LBT02/038 +8 |
| 40 | mirrored | FightActReturnDeck (0x1402ffb40): the targets revealed, then to the top of the deck | effect dispatcher 0x1402f5140 case 0x1402f5545: builds FightActReturnDeck | 5 | 4 | 0 | D-BT01/008, D-BT01/SP08, D-BT12/030 +2 |
| 321 | mirrored | status 1 Power: + amount2 per `amount` grades of the TARGET (status_amount_adjust 0x140302645) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 4 | 0 | D-PR/1124, D-PR/1125, DZ-BT03/043 |
| 206 | mirrored | status StrideCostDiscardGrade: this card may be discarded as grade N for the Stride cost (stride_grade) | effect dispatcher case 0x1402f60dc: status 104 StrideCostDiscardGrade (action -> status ta | 90 | 3 | 0 | D-SS03/009, D-SS04/009, D-SS09/009 +87 |
| 188 | mirrored | status 6 Drive: the drive becomes N | effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | 49 | 3 | 0 | D-BT07/017, D-BT07/027, D-BT07/FR02 +46 |
| 118 | mirrored | status 58 CannotOpponentRetreat: cannot be retired by the opponent's card effects | effect dispatcher case 0x1402f60dc: status 58 CannotOpponentRetreat (action -> status tabl | 34 | 3 | 0 | D-BT04/087, D-PR/1073, D-PR/1074 +27 |
| 142 | mirrored | FightActFaceChange: the target cards turn over (face up <-> face down) | effect dispatcher 0x1402f5140 case 0x1402f5813: builds FightActFaceChange | 16 | 3 | 0 | BT09/076, BT09/078, BT09/083 +13 |
| 312 | mirrored | status 168 CanNextStrideWithoutPayingCost: the next stride pays no cost (Game._do_stride; history 72) | effect dispatcher case 0x1402f60dc: status 168 CanNextStrideWithoutPayingCost (action -> s | 14 | 3 | 0 | D-SS10/001, G-BT09/037, G-BT09/S13 +11 |
| 233 | mirrored | player status 117 TotalCanOrderPlay: you can play up to `amount` orders this turn | effect dispatcher case 0x1402f60dc: status 117 TotalCanOrderPlay (action -> status table 0 | 11 | 3 | 0 | D-BT10/008, D-BT10/FFR08, D-LBT04/005 +8 |
| 143 | mirrored | FightActSing: the chosen Songs are sung (history 17, event 115 for each) | effect dispatcher 0x1402f5140 case 0x1402f582a: builds FightActSing | 8 | 3 | 0 | D-LBT01/003, D-LBT01/LSR03, D-LBT01/SP03 +2 |
| 92 | mirrored | status 51 PersonaRideFromHand_NR_AN: a normal ride from hand onto it by another name (replace filter) is a persona ride | effect dispatcher case 0x1402f60dc: status 51 PersonaRideFromHand_NR_AN (action -> status  | 5 | 3 | 0 | D-BT03/056, D-BT05/010, D-BT05/011 +2 |
| 149 | mirrored | FightActPutOrderZone like 84 (sub_1402feee0 with r9b = 1; the flag is not read) | effect dispatcher 0x1402f5140 case 0x1402f5857: builds FightActPutOrderZone | 4 | 3 | 0 | D-LBT01/038, D-LBT01/084, D-LBT01/SP37 +1 |
| 131 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 3 | 0 | D-LBT02/037, D-LBT03/088 |
| 146 | mirrored | cannot {STAND} during the next stand phase | effect dispatcher case 0x1402f60dc: status 69 CannotStandInStandPhase (action -> status ta | 69 | 2 | 1 | BT01/039, BT01/079, BT02/076 +63 |
| 24 | mirrored | FightActImprison: the opponent's targets into your Prison (only with a Prison in your order zone; result 5) | effect dispatcher 0x1402f5140 case 0x1402f544f: builds FightActImprison | 63 | 2 | 0 | D-BT01/006, D-BT01/017, D-BT01/038 +60 |
| 94 | mirrored | {REST} | effect dispatcher 0x1402f5140 case 0x1402f5647: builds FightActRest | 58 | 2 | 0 | BT04/034, BT11/022, BT15/018 +53 |
| 93 | mirrored | status 52 DriveCheck: this rear-guard performs drive checks when it attacks | effect dispatcher case 0x1402f60dc: status 52 DriveCheck (action -> status table 0x1408029 | 53 | 2 | 0 | D-BT03/007, D-BT03/SP07, D-BT07/001 +50 |
| 190 | mirrored | FightActOperation: operate the targets (events 182 / 183 / 312; a Product also 274 + history 21) | effect dispatcher 0x1402f5140 case 0x1402f5b20: builds FightActOperation | 31 | 2 | 0 | D-BT07/007, D-BT07/009, D-BT07/023 +24 |
| 204 | mirrored | status Power: + amount2 per `amount` cards (you: gzone; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 31 | 2 | 0 | D-SS03/018, D-SS03/T03, D-SS04/T01 +28 |
| 246 | mirrored | status 124 TreatOnlySpecifyCard: this card's name is only card `amount`'s (card rule, Game.names) | effect dispatcher case 0x1402f60dc: status 124 TreatOnlySpecifyCard (action -> status tabl | 23 | 2 | 0 | D-PR/1061, D-PR/1065, D-PR/1221 +20 |
| 240 | mirrored | status 1 Power: + amount2 per `amount` grades of select 0's last card (per_x case 0x1402f7a5a) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 22 | 2 | 0 | D-BT10/061, D-BT10/066, D-BT10/080 +19 |
| 72 | mirrored | status 40 GetTripleDrive: the unit gets "Triple Drive!!!" (base drive 3) | effect dispatcher case 0x1402f60dc: status 40 GetTripleDrive (action -> status table 0x140 | 21 | 2 | 0 | D-BT02/016, D-BT02/SP16, D-BT13/001 +18 |
| 165 | mirrored | FightActBoost: the target units with Boost boost the attacking unit (rested, boost events, result 0x26) | effect dispatcher 0x1402f5140 case 0x1402f588c: builds FightActBoost | 16 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +13 |
| 115 | mirrored | FightActAbilityEquipment: your vanguard arms the chosen arms orders (Game.arm; events 99 / 18 / 383) | effect dispatcher 0x1402f5140 case 0x1402f5677: builds FightActAbilityEquipment | 14 | 2 | 0 | D-BT04/016, D-BT04/SP16, D-BT07/018 +11 |
| 16 | mirrored | player status 10 FinalRush: you are in Final Rush for the duration | effect dispatcher case 0x1402f60dc: status 10 FinalRush (action -> status table 0x14080292 | 11 | 2 | 0 | D-BT02/DSR01, D-BT04/004, D-BT04/SP04 +8 |
| 81 | mirrored | FightActAppendDressOwner: the targets become this unit's originalDress (event 154) | effect dispatcher 0x1402f5140 case 0x1402f560b: builds FightActAppendDressOwner | 10 | 2 | 0 | D-BT04/001, D-BT04/DSR01, D-BT04/SP01 +7 |
| 298 | mirrored | status CannotRetreat: cannot be retired by card effects | effect dispatcher case 0x1402f60dc: status 162 CannotRetreat (action -> status table 0x140 | 10 | 2 | 0 | BT17/093, DZ-BT01/051, DZ-BT01/FR05 +7 |
| 308 | mirrored | status 166 LostThisAbility: the ability that applied it cannot be used for the duration (usable check 0x1400abf8f) | effect dispatcher case 0x1402f60dc: status 166 LostThisAbility (action -> status table 0x1 | 10 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +7 |
| 193 | mirrored | status 95 TreatNormalUnit: the card counts as a unit (card_unit_kind_is 0x140117ef8). The CONT form in the deck (DZ-BT06/029, durations 0x16 / 0x17) is not mirrored | effect dispatcher case 0x1402f60dc: status 95 TreatNormalUnit (action -> status table 0x14 | 7 | 2 | 0 | D-BT07/042, D-BT07/FR21, D-PR/500 +4 |
| 57 | mirrored | status 27 MoveHorizontal (CONT on the player): rear-guards may also move / swap within the back row, to and from the back centre (move list 0x140135980, destination test 0x140136110) | effect dispatcher case 0x1402f60dc: status 27 MoveHorizontal (action -> status table 0x140 | 6 | 2 | 0 | D-BT02/023, D-BT02/SP23, D-BT06/055 +3 |
| 237 | mirrored | status 120 TriggerPower: the power increase of your trigger effects gets + amount | effect dispatcher case 0x1402f60dc: status 120 TriggerPower (action -> status table 0x1408 | 6 | 2 | 0 | D-BT10/011, D-BT10/FFR11, DZ-BT04/002 +3 |
| 82 | mirrored | status Power: + amount2 per `amount` Arms of your vanguard that passes the pair (per_x 0x1402f7806) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 2 | 0 | D-BT04/003, D-BT04/SP03, D-BT12/002 +2 |
| 107 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 2 | 0 | BT16/013, BT16/063, D-BT05/050 +2 |
| 108 | mirrored | status Power: + amount2 per World (category 2) in your order zone (per_x zone 0x2A, criterion 0xC) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 2 | 0 | D-BT06/027, D-BT06/FR15, D-SS02/005 +1 |
| 69 | mirrored | status Power: + amount2 per `amount` cards (you: prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 2 | 0 | D-BT02/093, D-BT04/007, D-BT04/SP07 |
| 166 | mirrored | status 84 RidedTreatSpecifyCard: regarded as card `amount` when rode upon (persona ride) | effect dispatcher case 0x1402f60dc: status 84 RidedTreatSpecifyCard (action -> status tabl | 3 | 2 | 0 | D-TD01/001, D-TD02/001, D-TD03/001 |
| 192 | mirrored | status 94 TreatHaveSpecifyValueUnit: the card's original power is `amount` (0x1401163a0). amount2 (the text: critical) has its own reader, not mirrored: vgsim's critical is 1 for every unit | effect dispatcher case 0x1402f60dc: status 94 TreatHaveSpecifyValueUnit (action -> status  | 3 | 2 | 0 | D-BT07/042, D-BT07/FR21, D-PR/500 |
| 53 | mirrored | status 25 NextAlchemagicDecreaseCB: an Alchemagic play pays `amount` less Counter-Blast | effect dispatcher case 0x1402f60dc: status 25 NextAlchemagicDecreaseCB (action -> status t | 2 | 2 | 0 | D-BT02/010, D-BT02/SP10 |
| 113 | mirrored | status 57 PlayEquipmentOrderNum: you may play additional Arms cards this turn (Game._order_ok) | effect dispatcher case 0x1402f60dc: status 57 PlayEquipmentOrderNum (action -> status tabl | 2 | 2 | 0 | D-BT04/018, D-BT04/SP18 |
| 129 | mirrored | status Power: + amount2 per `amount` units this ability stood (per_x 0x1402f7c66: result type 0x13) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 2 | 0 | D-LBT01/022, D-LBT01/SP22 |
| 234 | mirrored | status 118 NextPlayOrderNotPayCost: the next order pays no cost | effect dispatcher case 0x1402f60dc: status 118 NextPlayOrderNotPayCost (action -> status t | 2 | 2 | 0 | D-BT10/008, D-BT10/FFR08 |
| 83 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 2 | 0 | D-BT03/070 |
| 337 | mirrored | status 184 ChangeRDCostEB: you may ride from the ride deck with EB `amount` instead of the discard | effect dispatcher case 0x1402f60dc: status 184 ChangeRDCostEB (action -> status table 0x14 | 1 | 2 | 0 | D-PR/757 |
| 54 | mirrored | status 26 CanInterceptFromBackCircle: this unit can intercept from the back row | effect dispatcher case 0x1402f60dc: status 26 CanInterceptFromBackCircle (action -> status | 69 | 1 | 0 | D-BT02/112, D-BT04/013, D-BT04/022 +66 |
| 363 | mirrored | status 154 AppendStartupAbility: the unit gets hidden row `amount` (an ACT) while the CONT holds | effect dispatcher case 0x1402f60dc: status 154 AppendStartupAbility (action -> status tabl | 56 | 1 | 0 | BT06/059, BT07/102, D-PR/1136 +53 |
| 502 | mirrored | mod engine (dzbt11_e3.c): remember the options picked in this ability's choice (condition 1124) |  | 38 | 1 | 0 | D-PR/1273, D-PR/1274, D-PR/1390 +35 |
| 231 | mirrored | status 116 CanRideOnlySpecifyNameGrade3: only ridden from a grade 3 card with name part `amount` | effect dispatcher case 0x1402f60dc: status 116 CanRideOnlySpecifyNameGrade3 (action -> sta | 34 | 1 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +31 |
| 318 | mirrored | status 174 TreatOnlySpecifyClan: this card is only from clan `amount` while the CONT holds (Game.only_clan) | effect dispatcher case 0x1402f60dc: status 174 TreatOnlySpecifyClan (action -> status tabl | 32 | 1 | 0 | D-PR/1271, D-PR/1272, D-PR/1285 +29 |
| 203 | mirrored | status 103 ChangeBasePower: the original power becomes N | effect dispatcher case 0x1402f60dc: status 103 ChangeBasePower (action -> status table 0x1 | 24 | 1 | 0 | BT16/008, BT16/009, BT16/113 +21 |
| 187 | mirrored | status 2 Critical: the critical becomes N (increase or decrease to N) | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 22 | 1 | 0 | D-BT07/017, D-BT07/FR02, D-BT12/EX03 +19 |
| 290 | mirrored | FightActDominate: the chosen unit stands and is dominated by you (rules 7.39) | effect dispatcher 0x1402f5140 case 0x1402f5f43: builds FightActDominate | 21 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +18 |
| 291 | mirrored | attack request: the dominated unit attacks its side's other unit (Game.dominated_attack: no guard step) | effect dispatcher case 0x1402f5f5a | 21 | 1 | 0 | D-SS09/001, D-SS09/018, DZ-BT12/001 +18 |
| 45 | mirrored | status Power: + amount2 per `amount` cards in your soul (per_x query zone 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 17 | 1 | 0 | D-BT01/037, D-BT04/040, D-BT07/019 +14 |
| 168 | mirrored | status 1 Power: the power increases or decreases to N | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 16 | 1 | 0 | D-BT06/046, D-BT06/FR20, D-BT07/005 +13 |
| 195 | mirrored | unit status 97 OriginAutoAbilityCostReducedByCB: its printed AUTO abilities cost CB `amount` less | effect dispatcher case 0x1402f60dc: status 97 OriginAutoAbilityCostReducedByCB (action ->  | 16 | 1 | 0 | D-BT07/049, D-BT07/FR34, D-BT09/020 +13 |
| 50 | mirrored | status Power: + amount2 per `amount` cards (you: drop; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 12 | 1 | 0 | D-BT02/055, D-BT13/089, D-LBT04/005 +9 |
| 264 | mirrored | FightActUnattach: the attached unit moves to the chosen open RC as {STAND} (unattach_update 0x1400e2ff0) | effect dispatcher 0x1402f5140 case 0x1402f5ef6: builds FightActUnattach | 11 | 1 | 0 | BT17/009, BT17/L05, BT17/S12 +8 |
| 304 | mirrored | status Power: + amount2 per face-up order card in your bind zone (jumps into 86's code) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 10 | 1 | 0 | DZ-BT02/013, DZ-BT02/014, DZ-BT02/FFR13 +7 |
| 47 | mirrored | status Power: + amount2 per `amount` originalDress of this card (per_x 0x1402f777d, sub_140116a90) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 1 | 0 | D-BT01/001, D-BT01/SP01, D-BT04/001 +6 |
| 347 | mirrored | status Power: + amount2 per `amount` PutSoul results of this ability (per_x 0x1402f8559: type 0xe) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 8 | 1 | 0 | DZ-BT04/016, DZ-BT04/FFR16, DZ-BT04/SEC05 +5 |
| 366 | mirrored | FightActPutGauge kind 4: the targets become regress gauges | effect dispatcher 0x1402f5140 case 0x1402f60b0: builds FightActPutGauge | 8 | 1 | 0 | DZ-BT05/004, DZ-BT05/051, DZ-BT05/FFR04 +5 |
| 391 | mirrored | FightActAbilityActivate: the ACT ability select mode 44 chose is activated without paying its cost | effect dispatcher 0x1402f5140 case 0x1402f6145: builds FightActAbilityActivate | 8 | 1 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 +5 |
| 102 | mirrored | status 55 LoseDamageNum: you lose at `amount` damage (Game._check_loss) | effect dispatcher case 0x1402f60dc: status 55 LoseDamageNum (action -> status table 0x1408 | 7 | 1 | 0 | D-BT03/003, D-BT03/SP03, D-BT11/004 +4 |
| 134 | mirrored | status 64 NotDecDriveAbility: its drive cannot be decreased by card effects | effect dispatcher case 0x1402f60dc: status 64 NotDecDriveAbility (action -> status table 0 | 7 | 1 | 0 | D-BT05/001, D-BT05/10thSP01, D-BT05/SEC01 +4 |
| 263 | mirrored | FightActAttach (attach_effect 0x1402f9ff0): the target rear-guards attach to this vanguard (rules 6.9) | effect dispatcher case 0x1402f5edf | 7 | 1 | 0 | D-BT11/007, D-BT11/FFR07, D-BT11/SECV1 +4 |
| 275 | mirrored | status 145 UnisonDress: the {i:35} state for the duration (3 = until end of this fight) | effect dispatcher case 0x1402f60dc: status 145 UnisonDress (action -> status table 0x14080 | 7 | 1 | 0 | D-BT13/014, D-BT13/FFR14, D-BT13/SEC05 +4 |
| 279 | mirrored | status 148: only "Trick & Treat!" or Regalis Pieces can be played | effect dispatcher case 0x1402f60dc: status 148 CannotPlayOrderOtherTrickAndTreatOrRegalisP | 7 | 1 | 0 | D-LBT04/005, D-LBT04/FFR05, D-LBT04/LSR03 +4 |
| 30 | mirrored | status 16 AlchemagicAnotherName: you may Alchemagic a normal order with a different name from your drop (Game._alch_partners) | effect dispatcher case 0x1402f60dc: status 16 AlchemagicAnotherName (action -> status tabl | 6 | 1 | 0 | D-BT01/009, D-BT01/SP09, D-SS02/009 +3 |
| 104 | mirrored | status Power: + amount2 per `amount` cards select 0 chose (per_x 0x1402f7a1b, sub_14014cb40) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 1 | 0 | D-BT03/033, D-BT09/022, D-BT09/FR10 +3 |
| 348 | mirrored | FightActPutGauge kind 3: the targets become AutoMOD gauges (effect_put_automod_gauge) | effect dispatcher case 0x1402f6098 | 6 | 1 | 0 | D-PR/1156, DZ-BT04/008, DZ-BT04/087 +3 |
| 400 | mirrored | status Power: + amount2 per Sound System (category 0x17) in your order zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 1 | 0 | DZ-BT07/016, DZ-BT07/143, DZ-BT07/DSR01 +3 |
| 145 | mirrored | status 68 EnableWhiteWingAndBlackWing: the keyword 5 / 6 gates are both open | effect dispatcher case 0x1402f60dc: status 68 EnableWhiteWingAndBlackWing (action -> statu | 5 | 1 | 0 | D-LBT01/005, D-LBT01/SP05, DZ-LBT02/036 +2 |
| 218 | mirrored | player status 111 FinalBurst: you are in Final Burst for the duration | effect dispatcher case 0x1402f60dc: status 111 FinalBurst (action -> status table 0x140802 | 5 | 1 | 0 | D-BT09/005, D-BT09/DSR01, D-BT09/FFR05 +2 |
| 311 | mirrored | status 167 CannotStride: the player cannot stride for the duration (Game.can_stride) | effect dispatcher case 0x1402f60dc: status 167 CannotStride (action -> status table 0x1408 | 5 | 1 | 0 | DZ-BT02/050, DZ-BT02/FR16, G-CB06/025 +2 |
| 360 | mirrored | status 199 Malwyrm for the duration (read by condition 298) | effect dispatcher case 0x1402f60dc: status 199 Malwyrm (action -> status table 0x140802920 | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 62 | mirrored | status 32 CannotMoveOtherRearguard: the targets cannot move to another RC | effect dispatcher case 0x1402f60dc: status 32 CannotMoveOtherRearguard (action -> status t | 4 | 1 | 0 | D-BT02/117, D-BT02/119, D-BT04/055 +1 |
| 140 | mirrored | player status CannotGCallNormalUnit: no normal units to GC from hand | effect dispatcher case 0x1402f60dc: status 65 CannotGCallNormalUnit (action -> status tabl | 4 | 1 | 0 | D-BT06/030, D-BT06/FR22, D-SS02/006 +1 |
| 158 | mirrored | status 78 AttackVanguardFromBCGradeGE: CONT, can attack a vanguard of grade >= `amount` from the back row (the status reader is not read: from the enum name) | effect dispatcher case 0x1402f60dc: status 78 AttackVanguardFromBCGradeGE (action -> statu | 4 | 1 | 0 | D-LBT02/018, D-LBT02/SP18, G-BT09/081 +1 |
| 303 | mirrored | status 164 AlchemagicAnotherNameFromBindZone: the same from your bind zone | effect dispatcher case 0x1402f60dc: status 164 AlchemagicAnotherNameFromBindZone (action - | 4 | 1 | 0 | DZ-BT02/013, DZ-BT02/FFR13, DZ-BT02/SEC03 +1 |
| 343 | mirrored | status 189 CannotCallSelfVanguardNameNoSub: cannot be ridden; called to RC / GC only with a vanguard that has name part `amount` | effect dispatcher case 0x1402f60dc: status 189 CannotCallSelfVanguardNameNoSub (action ->  | 4 | 1 | 0 | D-PR/888, DZ-BT12/047, DZ-BT12/FR13 +1 |
| 349 | mirrored | status Power: + amount2 per `amount` of your AutoMOD gauges (per_x 0x1402f73dd, query zone 21) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 1 | 0 | DZ-BT04/008, DZ-BT04/FFR08, DZ-BT04/SEC02 +1 |
| 350 | mirrored | status 194 (CONT on the player): the unit a call of this card's ability replaces returns to hand instead of the drop (0x1403381e0) | effect dispatcher case 0x1402f6049: status 194 ThisUnitAbilityOverwriteUnitHandInsteadOfPu | 4 | 1 | 0 | DZ-BT04/010, DZ-BT04/FFR10, DZ-BT04/SEC03 +1 |
| 399 | mirrored | status 225 CannotPutOrderZoneWithAbilityAltisaria: card rule, this card cannot be played (the 'only by an Artisaria unit' half is not enforced) | effect dispatcher case 0x1402f6049: status 225 CannotPutOrderZoneWithAbilityAltisaria (act | 4 | 1 | 0 | DZ-BT07/095, DZ-BT07/096, DZ-BT07/FR48 +1 |
| 651 | mirrored | mod engine (author's dzbt12_e2.c): this resolution's ride keeps this unit's trigger power / critical |  | 4 | 1 | 0 | DZ-BT12/014, DZ-BT12/FFR14, DZ-BT12/SECV05 +1 |
| 32 | mirrored | status Power: + this card's power (per_x 0x1402f776a: sub_1401173e0) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 1 | 0 | D-BT01/010, D-BT01/SP10, G-BT04/023 |
| 147 | mirrored | status 70 CannotGCallTriggerUnit: the player cannot call trigger units from hand to GC | effect dispatcher case 0x1402f60dc: status 70 CannotGCallTriggerUnit (action -> status tab | 3 | 1 | 0 | D-LBT01/034, D-LBT01/SP40, G-BT10/083 |
| 297 | mirrored | player status 161: calls from hand to GC without a Sentinel must be `amount` or more cards of `amount` or more different grades (guard confirm 0x14016bfc1) | effect dispatcher case 0x1402f60dc: status 161 NotGuardianGCallEachDiffGradeLowerLimit (ac | 3 | 1 | 0 | DZ-BT01/050, DZ-BT01/FR44, DZ-BT01/SR42 |
| 33 | mirrored | status 17 NextAlchemagicNotPaySB: an Alchemagic play pays no Soul-Blast | effect dispatcher case 0x1402f60dc: status 17 NextAlchemagicNotPaySB (action -> status tab | 2 | 1 | 0 | D-BT01/023, D-BT01/SP23 |
| 55 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT02/114, D-LBT02/046 |
| 86 | mirrored | status Power: + amount2 per face-up order card in your bind zone (per_x zone 0xA, criterion 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT03/109, D-BT05/085 |
| 155 | mirrored | status 75 CannotAttacked_R_GradeLE: rear-guards of grade <= amount cannot attack it (status name) | effect dispatcher case 0x1402f60dc: status 75 CannotAttacked_R_GradeLE (action -> status t | 2 | 1 | 0 | D-LBT01/082, D-LBT01/SP41 |
| 215 | mirrored | status 108 (CONT on the player, pair replace / replace_value): your soul card passing the pair always counts as another name in the different-names count (0x140316a89) | effect dispatcher case 0x1402f60dc: status 108 EachAnotherNameSASelfSoulKind (action -> st | 2 | 1 | 0 | D-BT08/014, D-BT08/FFR14 |
| 253 | mirrored | status Power: + amount2 per opponent's open RC in this unit's column (per_x 0x1402f7f4d) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 1 | 0 | D-BT11/003, D-BT11/FFR03 |
| 260 | mirrored | status 131 SelfCardAbilityCostRevealG3FromSelfHandNum: card rule, revealed from hand for a cost it counts as `amount` cards (cost_weight) | effect dispatcher case 0x1402f60dc: status 131 SelfCardAbilityCostRevealG3FromSelfHandNum  | 2 | 1 | 0 | D-BT12/028, D-BT12/FR24 |
| 267 | mirrored | status 136 (CONT on this card): it also has the names of your soul cards with name part 36 (card_extra_names -> 0x1403128b0) | effect dispatcher case 0x1402f60dc: status 136 SelfSoulDesireDevilTreatSpecifyNameAllCard  | 2 | 1 | 0 | D-BT11/041, D-BT11/FR14 |
| 409 | mirrored | FightActPutGauge kind 1: the token becomes your Blast token's (card 789) plant gauge | effect dispatcher 0x1402f5140 case 0x1402f60c8: builds FightActPutGauge | 2 | 1 | 0 | DZ-SS08/001, DZ-SS08/018 |
| 680 | mirrored | mod engine (author's dzbt12_e5.c): the targets' CONT power increases + amount (end of turn) |  | 2 | 1 | 0 | DZ-BT12/064, DZ-BT12/FR44 |
| 117 | mirrored | status Power: + amount2 per `amount` of your token units (per_x 0x1402f6d10: criterion 10 = 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-BT05/086 |
| 126 | mirrored | status 5 Shield: + amount2 per `amount` cards in your order zone (per_x 0x1402f6d6c; CONT only) | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 1 | 0 | D-LBT01/073 |
| 152 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-LBT01/118 |
| 153 | mirrored | status 73 PutSoulEvenUnitRetreatRorG: your even-grade unit retired from RC / GC goes to the soul instead | effect dispatcher case 0x1402f60dc: status 73 PutSoulEvenUnitRetreatRorG (action -> status | 1 | 1 | 0 | D-LBT01/118 |
| 161 | mirrored | status 81 ChangePersonaRideDrawCard: persona ride draws `amount` | effect dispatcher case 0x1402f60dc: status 81 ChangePersonaRideDrawCard (action -> status  | 1 | 1 | 0 | D-PR/352 |
| 162 | mirrored | status 82 ChangePersonaRidePower: persona ride gives + `amount` | effect dispatcher case 0x1402f60dc: status 82 ChangePersonaRidePower (action -> status tab | 1 | 1 | 0 | D-PR/352 |
| 245 | mirrored | status 123 NotActivatePersonaRideOtherCardAbility: action 208 of a card off the VC does nothing | effect dispatcher case 0x1402f60dc: status 123 NotActivatePersonaRideOtherCardAbility (act | 1 | 1 | 0 | D-SS07/008 |
| 293 | mirrored | status Power: + amount2 per `amount` SelfDominateUnitAttackNum records this turn (per_x 0x1402f81a0, history 64; vgsim has no Dominate, so 0) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-SS09/007 |
| 309 | mirrored | status Power: + amount2 per `amount` normal units on your RC and in your drop (per_x 0x1402f723d) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | DZ-BT02/077 |
| 418 | mirrored | status Power: + amount2 per Set order in your order zone (per_x zone 0xC, criterion 11 = 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 1 | 0 | D-BT05/071 |
| 918 | mirrored | G test engine (gc1.c): stat action amount (1/2/3) x amount2 per card the effect's condition selector finds (Super 912) |  | 185 | 0 | 0 | G-BT05/005, G-BT05/030, G-BT05/057 +179 |
| 299 | mirrored | FightActCallGuardian: the targets are called to (GC) at rest and guard the attacked unit | effect dispatcher 0x1402f5140 case 0x1402f606c: builds FightActCallGuardian | 164 | 0 | 0 | EB01/025, G-BT03/006, G-BT03/077 +160 |
| 441 | mirrored | mod engine: Legion mate (legion.c) |  | 154 | 0 | 1 | BT16/001, BT16/002, BT16/003 +148 |
| 442 | mirrored | mod engine: record the Legion |  | 154 | 0 | 1 | BT16/001, BT16/002, BT16/003 +148 |
| 382 | mirrored | CONT: this card is also a <<clan amount>> | effect dispatcher case 0x1402f60dc: status 209 TreatAlsoSpecifyClan (action -> status tabl | 138 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +56 |
| 243 | mirrored | bind face down | effect dispatcher 0x1402f5140 case 0x1402f5d1f: builds FightActBind | 64 | 0 | 1 | BT05/019, BT13/002, BT13/053 +57 |
| 1949 | mirrored | mod engine (gc1.c, test build): this unit becomes successful (event 947, once per turn) |  | 46 | 0 | 0 | G-BT09/008, G-BT09/036, G-BT09/076 +41 |
| 176 | mirrored | FightActMoveGuardian: the target rear-guards move to (GC) and guard the attacked unit | effect dispatcher 0x1402f5140 case 0x1402f5ada: builds FightActMoveGuardian | 44 | 0 | 0 | D-BT06/015, D-BT06/FFR15, D-BT07/043 +41 |
| 281 | mirrored | status 0x96 CannotNormalCallGuardianGradeEqual: no guardian of grade == amount from hand (0x140132c08) | effect dispatcher case 0x1402f60dc: status 150 CannotNormalCallGuardianGradeEqual (action  | 42 | 0 | 0 | BT02/017, EB05/006, EB09/001 +39 |
| 379 | mirrored | status 208 Hollow for the duration (FightActAppendAdditional fires 410, 411 outside the battle phase) | effect dispatcher case 0x1402f60dc: status 208 Hollow (action -> status table 0x140802920) | 38 | 0 | 0 | DZ-SS03/002, DZ-SS03/005, DZ-SS03/006 +30 |
| 300 | mirrored | status LostAutoAbility: the unit's AUTO abilities do not trigger | effect dispatcher case 0x1402f60dc: status 163 LostAutoAbility (action -> status table 0x1 | 37 | 0 | 0 | BT16/008, BT16/009, BT16/113 +34 |
| 0 | mirrored | nothing: the effect dispatcher has no case 0 (an empty effect row) |  | 33 | 0 | 0 | G-BT03/077, G-BT06/018, G-BT06/S10 +30 |
| 197 | mirrored | status LostContAbility: the unit's CONT abilities do not apply (from an effect) | effect dispatcher case 0x1402f60dc: status 99 LostContAbility (action -> status table 0x14 | 32 | 0 | 0 | BT16/008, BT16/009, BT16/113 +29 |
| 919 | mirrored | G test engine (gc1.c): Engorge - count this resolution's retires for the target, event 915 |  | 30 | 0 | 0 | G-BT10/007, G-BT10/015, G-BT10/016 +26 |
| 75 | mirrored | move to the chosen open RC | effect dispatcher 0x1402f5140 case 0x1402f55f4: builds FightActMove | 28 | 0 | 0 | BT14/037, BT14/090, D-BT02/057 +25 |
| 914 | mirrored | mod engine (tleap.c, 10.6.158): remember the cards chosen in select 0 as time-leaped (filter 905) |  | 28 | 0 | 0 | G-BT05/010, G-BT05/041, G-BT05/042 +25 |
| 182 | mirrored | FightActExchange: the target and this unit (or the two targets) exchange circles | effect dispatcher 0x1402f5140 case 0x1402f5aee: builds FightActExchange | 27 | 0 | 1 | BT08/007, BT08/035, BT08/037 +22 |
| 1948 | mirrored | mod engine 10.6.200 (gunits.c): the chosen card is the G unit's heart (Stride onto Legion; a CPU keeps the rule pick) |  | 26 | 0 | 0 | G-BT01/006, G-BT01/039, G-BT01/S05 +23 |
| 157 | mirrored | player status 77 NextDecreasePayCB: the next Counter-Blast costs `amount` less | effect dispatcher case 0x1402f60dc: status 77 NextDecreasePayCB (action -> status table 0x | 24 | 0 | 0 | D-LBT02/002, D-LBT02/LSR02, D-LBT02/SP02 +21 |
| 319 | mirrored | the top card face down into the damage zone | effect dispatcher 0x1402f5140 case 0x1402f56d4: builds FightActPutDamageZone | 20 | 0 | 0 | BT06/001, BT06/S01, BT11/049 +17 |
| 905 | mirrored | mod engine 10.6.95 (delete.c): the targets are deleted until their owner's turn ends + event 909 |  | 19 | 0 | 0 | BT16/008, BT16/009, BT16/113 +16 |
| 354 | mirrored | player status 196 InterceptNotActivateAutoAbility: AUTO abilities of units that intercepted do not trigger (table_ability_can_trigger 0x1400b02b1: live card +0x5C bit 0x100) | effect dispatcher case 0x1402f6049: status 196 InterceptNotActivateAutoAbility (action ->  | 18 | 0 | 0 | DZ-BT04/020, DZ-BT04/023, DZ-BT04/028 +15 |
| 292 | mirrored | player status CannotNormalRide: no ride in the ride phase | effect dispatcher case 0x1402f60dc: status 158 CannotNormalRide (action -> status table 0x | 15 | 0 | 1 | BT03/007, BT03/036, BT03/038 +12 |
| 906 | mirrored | mod engine: the chosen locked cards stay locked (bt17.c) |  | 15 | 0 | 0 | BT17/046, BT17/048, BT17/049 +10 |
| 909 | mirrored | mod engine: this player used turn slot `amount` this turn, noted with the first target (approxfix.c, 10.6.137) |  | 15 | 0 | 1 | BT13/048, BT15/069, BT15/071 +12 |
| 169 | mirrored | FightActScout: the targets into your scout zone (zone high 0x3D; history 92) | effect dispatcher 0x1402f5140 case 0x1402f58be: builds FightActScout | 14 | 0 | 0 | D-BT06/081, D-BT06/087, D-BT09/027 +11 |
| 1972 | mirrored | G test engine (gc1.c g-gaps P2): status 623 on your player card: your Stride of a G unit matching the pair may pay the offering card's hidden row `amount` step 0 cost 0 instead of the discard (engine._alt_stride_row) |  | 14 | 0 | 0 | G-BT11/005, G-BT11/S03, G-BT12/066 +11 |
| 79 | mirrored | status CannotAttackVanguard | effect dispatcher case 0x1402f60dc: status 46 CannotAttackVanguard (action -> status table | 13 | 0 | 0 | D-BT07/052, D-LBT03/033, D-LBT03/FR02 +10 |
| 222 | mirrored | FightActPutGauge kind 1: the targets become plant gauges (no owning unit) | effect dispatcher 0x1402f5140 case 0x1402f5cc5: builds FightActPutGauge | 13 | 0 | 0 | D-BT09/013, D-BT09/FFR13, D-PR/1225 +4 |
| 223 | mirrored | FightActPutGauge kind 1: your plant gauges go onto the target unit | effect dispatcher 0x1402f5140 case 0x1402f5cd9: builds FightActPutGauge | 13 | 0 | 0 | D-BT09/013, D-BT09/FFR13, D-PR/1225 +4 |
| 270 | mirrored | CONT: Restraint (cannot attack) | effect dispatcher case 0x1402f60dc: status 138 Restraint (action -> status table 0x1408029 | 13 | 0 | 2 | BT01/029, BT03/021, BT06/062 +10 |
| 271 | mirrored | loses Restraint | effect dispatcher case 0x1402f60dc: status 139 LostRestraint (action -> status table 0x140 | 12 | 0 | 2 | BT01/029, BT03/021, BT06/062 +7 |
| 510 | mirrored | mod engine status 514 (dzbt11_e4.c): the originalDress go to the drop instead (bits: 1 not to the drop, 2 deck / bind) |  | 12 | 0 | 0 | DZ-BT11/001, DZ-BT11/003, DZ-BT11/FFR01 +5 |
| 141 | mirrored | player status 220 CannotPlayBlitzFromHand: no blitz orders from hand (guard step) | effect dispatcher case 0x1402f60dc: status 220 CannotPlayBlitzFromHand (action -> status t | 11 | 0 | 0 | D-BT12/EX14, D-SS02/006, D-SS02/SP06 +8 |
| 389 | mirrored | status 215 CannotCallNotThisCardAbility: card rule, no normal call (Game.can_call; calls by other cards' effects are not stopped) | effect dispatcher case 0x1402f60dc: status 215 CannotCallNotThisCardAbility (action -> sta | 11 | 0 | 0 | DZ-BT06/044, DZ-BT06/FR49, DZ-BT06/SR43 +8 |
| 902 | mirrored | mod engine: put on RC, not called (facedown.c) |  | 11 | 0 | 0 | BT15/031, G-BT05/007, G-BT05/S05 +8 |
| 202 | mirrored | player status CannotRideGradeGE: no ride of grade >= amount cards passing the (replace) pair | effect dispatcher case 0x1402f60dc: status 102 CannotRideGradeGE (action -> status table 0 | 10 | 0 | 0 | D-SS03/T03, D-SS04/T01, D-SS09/T01 +7 |
| 241 | mirrored | FightActPutLock: the chosen card to the chosen RC as a locked card | effect dispatcher 0x1402f5140 case 0x1402f5ea8: builds FightActPutLock | 10 | 0 | 0 | D-SS04/006, G-EB03/009, G-EB03/010 +5 |
| 254 | mirrored | unit status 128 AllBattleVCAndSelectRCUnit: attacking the vanguard also battles `amount` chosen opponent RCs | effect dispatcher case 0x1402f60dc: status 128 AllBattleVCAndSelectRCUnit (action -> statu | 10 | 0 | 0 | D-BT11/002, D-BT11/FFR02, D-BT11/SEC01 +7 |
| 520 | mirrored | mod engine: declare the chosen card's name |  | 10 | 0 | 0 | EB07/004, EB07/014, FC02/005 +7 |
| 212 | mirrored | status 106 CanPlayFromSoul (the order's own CONT row): it can be played from the soul (Game._main_moves) | effect dispatcher case 0x1402f60dc: status 106 CanPlayFromSoul (action -> status table 0x1 | 9 | 0 | 0 | D-BT08/041, D-BT08/FR14, D-PR/1120 +6 |
| 225 | mirrored | status Power: + amount2 per `amount` of your markers on RC (per_x 0x1402f7ebc, sub_1401269e0) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +6 |
| 283 | mirrored | status Power: + amount2 per `amount` of your opponent's open front row RCs (per_x 0x1402f8127) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 0 | D-LBT04/010, D-LBT04/FFR10, DZ-LBT01/027 +6 |
| 313 | mirrored | loses Twin Drive!! | effect dispatcher case 0x1402f60dc: status 169 LostTwinDrive (action -> status table 0x140 | 9 | 0 | 1 | BT01/004, BT01/S04, BT04/008 +6 |
| 367 | mirrored | status Power: + amount2 per card in your soul (per_x query zone 9) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 9 | 0 | 0 | BT07/034, BT07/080, BT07/083 +6 |
| 454 | mirrored | mod engine (dzbt10_e3.c) status 500: the EB cost of this unit's own AUTO abilities is reduced by amount |  | 9 | 0 | 0 | DZ-BT10/023, DZ-BT10/038, DZ-BT10/FR09 +6 |
| 915 | mirrored | mod engine (gc1.c, 10.6.158 test build): also regarded as select 0's first card (action 236 with its id) |  | 9 | 0 | 0 | G-BT04/042, G-BT06/021, G-BT08/042 +6 |
| 244 | mirrored | status Power: + amount2 per `amount` cards (you: bind; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 8 | 0 | 0 | D-BT10/001, D-BT10/FFR01, DZ-BT04/005 +5 |
| 440 | mirrored | mod engine: nullify 'cannot be hit' |  | 8 | 0 | 0 | DZ-BT09/008, DZ-BT09/EXS02, DZ-BT09/FFR08 +5 |
| 1968 | mirrored | mod engine (gunits.c GU_STRIDE_EFFECT, test build): the first chosen G zone card strides on your VC (no cost) |  | 8 | 0 | 0 | G-BT14/005, G-CB05/007, G-CB05/S07 +5 |
| 36 | mirrored | status 20 AllBattleVerticalUnit: CONT, its attack battles every unit of the target's column (shortcut: the column of the chosen target; the status reader is not read: from the enum name) | effect dispatcher case 0x1402f60dc: status 20 AllBattleVerticalUnit (action -> status tabl | 7 | 0 | 0 | D-BT01/082, D-BT02/004, D-BT02/SP04 +4 |
| 67 | mirrored | status 36 CanAttackOpponentBackCircle: it can attack the opponent's back row rear-guards | effect dispatcher case 0x1402f60dc: status 36 CanAttackOpponentBackCircle (action -> statu | 7 | 0 | 0 | D-BT02/067, D-BT03/085, DZ-BT09/EX12 +4 |
| 268 | mirrored | CONT: your units cannot boost this unit | effect dispatcher case 0x1402f60dc: status 137 SelfUnitCannotBoostThisUnit (action -> stat | 7 | 0 | 3 | BT01/001, BT01/S01, DZ-BT09/EX18 +4 |
| 282 | mirrored | status 1 Power: the target's power increases or decreases to this card's power (per_x case of 32, then status_amount_adjust 0x140302752 subtracts the target's power, as 168) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 7 | 0 | 0 | D-LBT04/009, D-LBT04/FFR09, D-LBT04/LSR05 +4 |
| 458 | mirrored | mod engine (dzbt10_e4.c) status 504: the targets get the trigger power / critical their vanguard gets |  | 7 | 0 | 0 | DZ-BT10/016, DZ-BT10/FFR16, DZ-BT10/SEC06 +4 |
| 1944 | mirrored | mod engine (gc1.c, test build): power + the original power of the first card chosen in select 0 (913 turned) |  | 7 | 0 | 0 | G-BT06/079, G-BT07/054, G-BT11/029 +4 |
| 63 | mirrored | status CannotBoost: this unit cannot boost | effect dispatcher case 0x1402f60dc: status 33 CannotBoost (action -> status table 0x140802 | 6 | 0 | 0 | BT09/040, BT09/098, D-BT02/119 +3 |
| 66 | mirrored | FightActAbilityOverDress by an effect: the target card overDresses / XoverDresses (Arms: not mirrored) | effect dispatcher 0x1402f5140 case 0x1402f55dd: builds FightActAbilityOverDress | 6 | 0 | 0 | D-BT02/002, D-BT02/SP02, DZ-BT07/001 +3 |
| 68 | mirrored | CONT: retired for your card's cost it counts as `amount` rear-guards (cost_weight) | effect dispatcher case 0x1402f60dc: status 37 SelfCardCostRetreatNum (action -> status tab | 6 | 0 | 0 | D-BT02/047, G-BT03/052, G-BT06/065 +3 |
| 95 | mirrored | player status 53 ActivateTrigger: each trigger check resolves its trigger effects `amount` times (read by trigger_check_update state 7 through 0x140133770, default 1) | effect dispatcher case 0x1402f60dc: status 53 ActivateTrigger (action -> status table 0x14 | 6 | 0 | 0 | D-BT03/005, D-BT03/SP05, D-BT12/008 +3 |
| 96 | mirrored | status Power: + amount2 per `amount` cards (you: damage; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | D-BT04/084, D-BT06/004, D-BT06/072 +3 |
| 110 | mirrored | status Power: + amount2 per Set order in your order zone (zone 0x2A, criterion 11 = 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | D-BT13/073, D-PR/1010, DZ-BT03/021 +3 |
| 201 | mirrored | player status CanStride: you can perform Stride (rule 18.6.2) | effect dispatcher case 0x1402f60dc: status 101 CanStride (action -> status table 0x1408029 | 6 | 0 | 0 | D-SS03/T03, D-SS04/T01, D-SS09/T01 +3 |
| 211 | mirrored | status 105 SelfVanguardAbilityCostRetreatNum: retired for your vanguard's (pair) cost it counts as `amount` (cost_weight) | effect dispatcher case 0x1402f60dc: status 105 SelfVanguardAbilityCostRetreatNum (action - | 6 | 0 | 0 | D-PR/1453, D-PR/1454, D-PR/406 +3 |
| 249 | mirrored | status Power: + amount2 per `amount` cards this ability unlocked (per_x 0x1402f7ef9: result type 0x1e) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | D-SS04/018, DZ-BT06/FFR18, G-BT03/002 +3 |
| 317 | mirrored | status Power: + amount2 per `amount` Codex orders you played this turn (per_x 0x1402f83cf: history 2, card filter 6 = 0x15) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | DZ-BT03/017, DZ-BT03/038, DZ-BT03/FFR17 +3 |
| 359 | mirrored | CONT: cannot attack a rear-guard | effect dispatcher case 0x1402f60dc: status 198 CannotAttackReaguard (action -> status tabl | 6 | 0 | 0 | G-BT02/052, G-BT02/055, G-BT12/079 +3 |
| 362 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 6 | 0 | 0 | BT06/004, BT06/015, BT06/S04 +3 |
| 394 | mirrored | status 66 CannotPlayBlitz: the player cannot play blitz orders | effect dispatcher case 0x1402f60dc: status 66 CannotPlayBlitz (action -> status table 0x14 | 6 | 0 | 0 | D-BT09/080, DZ-BT06/011, DZ-BT06/FFR08 +3 |
| 672 | mirrored | mod engine (author's dzbt12_e4.c): you cannot bind cards named like this card from a drop this turn |  | 6 | 0 | 0 | DZ-BT12/016, DZ-BT12/FFR16, DZ-BT12/SR34 |
| 900 | mirrored | mod engine: opponent's locked cards stay locked (nounlock.c, 560 until 10.6.89) |  | 6 | 0 | 0 | BT15/000, BT17/008, BT17/S11 +3 |
| 1957 | mirrored | mod engine (gc1.c, test build, gfix E3): the targets are turned face down (G zone / damage zone cards) |  | 6 | 0 | 0 | G-BT09/104, G-BT14/001, G-BT14/005 +3 |
| 189 | mirrored | status 92 CannotNormalCallFromHand: card rule, no normal call (Game.can_call) | effect dispatcher case 0x1402f6049: status 92 CannotNormalCallFromHand (action -> status t | 5 | 0 | 0 | D-BT07/026, D-BT07/FR23, DZ-BT11/094 +2 |
| 224 | mirrored | status Power: + amount2 per `amount` PutDrop results of this ability (per_x 0x1402f7e9a: type 4) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +2 |
| 232 | mirrored | status Power: + amount2 per `amount` cards (you: bind; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 5 | 0 | 0 | D-BT10/005, D-BT10/FFR05, D-BT10/SEC03 +2 |
| 250 | mirrored | status 126: the opponent's trigger effects of an icon a card in your bind zone has give no power | effect dispatcher case 0x1402f60dc: status 126 CannotTriggerPowerSelfBindZoneEitherSameTri | 5 | 0 | 0 | D-BT12/004, D-BT12/005, D-BT12/FFR04 +2 |
| 252 | mirrored | status 127 SelfVanguardAbilityCostPutSoulNum: put into soul for your vanguard's cost it counts as `amount` | effect dispatcher case 0x1402f60dc: status 127 SelfVanguardAbilityCostPutSoulNum (action - | 5 | 0 | 0 | D-BT12/023, D-BT12/FR11, DZ-BT11/025 +2 |
| 277 | mirrored | status 146 (this card's CONT): it can be normal called only to RCs with a Dragontree marker | effect dispatcher case 0x1402f6049: status 146 CannotNormalCallNotExistsDragontreeMarkersR | 5 | 0 | 0 | D-BT13/057, D-BT13/065, D-BT13/073 +2 |
| 324 | mirrored | unit status 176 CannotMoveGuardianCircleFromRearguardCircle: the unit cannot intercept | effect dispatcher case 0x1402f60dc: status 176 CannotMoveGuardianCircleFromRearguardCircle | 5 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT04/069 +2 |
| 445 | mirrored | mod engine: player status 495 Stray Garden (the World, CONT on your player card) |  | 5 | 0 | 0 | DZ-BT10/013, DZ-BT10/DSR01, DZ-BT10/FFR13 +2 |
| 907 | mirrored | mod engine: the opponent's next trigger check has no effect (bt17.c) |  | 5 | 0 | 0 | BT17/003, BT17/L03, BT17/S03 +2 |
| 150 | mirrored | status 71 NotGotAttackedRearguard: your opponent's rear-guards cannot attack it | effect dispatcher case 0x1402f60dc: status 71 NotGotAttackedRearguard (action -> status ta | 4 | 0 | 0 | D-BT06/034, D-BT06/FR30, D-LBT01/041 +1 |
| 296 | mirrored | status Power: + amount2 per `amount` cards with name part 0x72 in your soul (per_x 0x1402f71ca) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | EB01/001, EB04/001, EB04/S01 +1 |
| 315 | mirrored | CONT: power per your other unit with this card's name on VC / RC (exe status Power; retail BT04/079) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 1 | BT04/079, BT04/080, BT11/102 +1 |
| 316 | mirrored | player status 173 CannotPlayOrderNotCodexOrder: only Codex orders (category 0x15) can be played | effect dispatcher case 0x1402f60dc: status 173 CannotPlayOrderNotCodexOrder (action -> sta | 4 | 0 | 0 | DZ-BT03/016, DZ-BT03/FFR16, DZ-BT03/SECV02 +1 |
| 328 | mirrored | status Power: + amount2 per `amount` cards with name part 0x86 in your soul (per_x 0x1402f7314) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 4 | 0 | 0 | DZ-LBT01/002, DZ-LBT01/FFR02, DZ-LBT01/MSP01 +1 |
| 344 | mirrored | player status CannotPlayOrder | effect dispatcher case 0x1402f60dc: status 190 CannotPlayOrder (action -> status table 0x1 | 4 | 0 | 0 | D-SS05/032, DZ-BT11/009, DZ-BT11/FFR09 +1 |
| 376 | mirrored | status 207 CannotMoveOtherCircle: the unit cannot be moved to another circle | effect dispatcher case 0x1402f60dc: status 207 CannotMoveOtherCircle (action -> status tab | 4 | 0 | 0 | D-BT09/T01, DZ-BT10/T01, DZ-SS08/T01 +1 |
| 414 | mirrored | status 231 RevolFormG3RidedUnitPutSoulInsteadBind: card rule, the rode-upon grade 3 RevolForm vanguard is bound instead of put into soul (status name; Game._place_vg) | effect dispatcher case 0x1402f60dc: status 231 RevolFormG3RidedUnitPutSoulInsteadBind (act | 4 | 0 | 0 | DZ-BT08/010, DZ-BT08/FFR10, DZ-BT08/SEC04 +1 |
| 430 | mirrored | mod engine: status 494 [Mental Pollution] for the duration (conditions 1020 / 1021, filter 100) |  | 4 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +1 |
| 490 | mirrored | ours, status 510 (README): the AUTOs of a unit your opponent calls with your Prison's ability do not activate from that call. vgsim has no Prison call ability: card 99999 (made at 0x140137668) has no ability rows and no hard-coded class was found, so the reader in Game.call never fires |  | 4 | 0 | 0 | DZ-BT11/007, DZ-BT11/FFR07, DZ-BT11/SEC04 +1 |
| 501 | mirrored | ours, status 513 on the targets: every attack of your "Superbia" (part 230) vanguard also battles them (README) |  | 4 | 0 | 0 | BT16/006, BT16/S08, DZ-BT09/EX33 +1 |
| 512 | mirrored | mod engine (dzbt11_e4.c): the targets' AUTO abilities do not activate this turn |  | 4 | 0 | 0 | DZ-BT11/001, DZ-BT11/FFR01, DZ-BT11/SEC01 +1 |
| 570 | mirrored | mod engine (lbt02) status 538: trigger power + amount for trigger units of race amount2 (0 = any) |  | 4 | 0 | 0 | DZ-LBT02/006, DZ-LBT02/FFR06, DZ-LBT02/LSR05 +1 |
| 650 | mirrored | mod engine (author's dzbt12_e2.c): a unit this resolution's call replaces may go to the soul |  | 4 | 0 | 0 | DZ-BT12/005, DZ-BT12/FFR05, DZ-BT12/SECV01 +1 |
| 901 | mirrored | mod engine: you win the game (winaction.c) |  | 4 | 0 | 0 | BT15/000, G-BT14/SR06, G-CMB01/001 +1 |
| 1963 | mirrored | mod engine (gunits.c, test build, gfix-engine-5): place the chosen card on your (VC) as a heart of your G unit (the game's attach 263, no 141 / 142; G-BT09/020 Artiom #2) |  | 4 | 0 | 0 | G-BT04/035, G-BT09/020, G-EB02/016 +1 |
| 1973 | mirrored | G test engine (gc1.c g-gaps-5): status 624 on this hand card: it may be discarded as grade `amount` for the Stride cost of a G unit with name part replace_value (stride_grade, STRIDE_AS_GUNITS) |  | 4 | 0 | 0 | G-CB06/027, G-CB06/029, G-THD01/018 +1 |
| 101 | mirrored | your opponent cannot call cards with the same grade as select 0's cards from hand to GC (D-BT03/024) | effect dispatcher case 0x1402f60dc: status 54 CannotGCallAttackedBattleSelectListSameGrade | 3 | 0 | 0 | D-BT03/024, D-BT03/SP24, G-BT05/040 |
| 119 | mirrored | status 59 CannotNormalCall: the targets cannot be normal called to RC or GC (Game.can_call; exe query_can_be_called_site 0x14011cf65 reads it on the CALLED card's own list, so on a player card it does nothing) | effect dispatcher case 0x1402f6049: status 59 CannotNormalCall (action -> status table 0x1 | 3 | 0 | 0 | D-BT04/092, G-BT08/036, G-CB01/020 |
| 159 | mirrored | status 79 CannotAttacked: it cannot be attacked (status name; reader not disassembled) | effect dispatcher case 0x1402f60dc: status 79 CannotAttacked (action -> status table 0x140 | 3 | 0 | 0 | D-LBT02/051, DZ-BT12/097, G-BT14/001 |
| 180 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-LBT03/047, D-LBT03/FR26, G-CB06/019 |
| 205 | mirrored | status 12 Grade: the targets' grade becomes `amount` for the duration | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 3 | 0 | 0 | D-SS03/T03, G-BT14/003, G-BT14/SR04 |
| 228 | mirrored | status Power: + amount2 per `amount` gauges on this card (per_x 0x1402f7ed4: sub_140116da0(card, 0)) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT09/T01, DZ-BT10/T01, DZ-SS08/T01 |
| 258 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-BT12/089, DZ-BT06/070, DZ-BT06/FR48 |
| 305 | mirrored | status Power: + amount2 per `amount` cards (you: damage; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT02/016, DZ-BT02/FFR16, DZ-BT02/SR36 |
| 310 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | D-PR/1130, D-PR/1131, DZ-BT02/095 |
| 341 | mirrored | status 187 EnableGBreak: the targets' Generation Break rows are active regardless of face-up G units | effect dispatcher case 0x1402f60dc: status 187 EnableGBreak (action -> status table 0x1408 | 3 | 0 | 0 | D-PR/1075, D-PR/1076, D-PR/676 |
| 361 | mirrored | status 1 Power: + the original power of the cards this ability called (per_x 0x1402f8878) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | BT06/004, BT06/S04, G-FC01/003 |
| 381 | mirrored | status Power: + the original power of the cards this ability retired (per_x 0x1402f8a0c, type 8) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | BT08/016, BT08/S11, G-FC01/013 |
| 386 | mirrored | status 212 CannotActivateStartupAbilitySpecifyCard: the ACTs of card `amount` cannot be activated | effect dispatcher case 0x1402f60dc: status 212 CannotActivateStartupAbilitySpecifyCard (ac | 3 | 0 | 0 | DZ-BT08/FR03, DZ-BT08/SR06, DZ-DD2/005 |
| 387 | mirrored | status Power: + amount2 per `amount` StartUpAbilityEnergyBlast records (per_x 0x1402f8b0c: history 88, flags 0xd, source name part 0xab + grade >= 3) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT08/FFR02, DZ-BT08/SR02, DZ-DD2/004 |
| 401 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 3 | 0 | 0 | DZ-BT07/038, DZ-BT07/FR17, DZ-BT07/SR18 |
| 410 | mirrored | status 229 NotAffectedOpponentCard: the other player's effects do nothing to the unit (status_apply 0x1402f9cb5, move gates 0x140114e30, effect target list 0x14030e4fa); it can still be chosen (query flag 0x606 has no writer) | effect dispatcher case 0x1402f6049: status 229 NotAffectedOpponentCard (action -> status t | 3 | 0 | 0 | D-PR/1225, D-PR/1226, DZ-SS08/T01 |
| 450 | mirrored | ours, status 498: when this unit attacks a vanguard it also battles the unit on the chosen opponent's RC (README; amount 137 = the circle select 0 chose) |  | 3 | 0 | 0 | DZ-BT10/028, DZ-BT10/FR18, DZ-BT10/SR19 |
| 560 | mirrored | mod engine (lbt02_e3.c): the next CB cost you pay is reduced by amount (shortcut: the filter pair on the paying card is not tested) |  | 3 | 0 | 0 | DZ-LBT02/033, DZ-LBT02/FR12, DZ-LBT02/SR30 |
| 640 | mirrored | mod engine (author's dzbt12_e1.c): THIS card face up as the target unit's gauge (name amount), event 700 |  | 3 | 0 | 0 | DZ-BT12/026, DZ-BT12/FR11, DZ-BT12/SR14 |
| 670 | mirrored | mod engine (author's dzbt12_e4.c): the target's next remove cost - amount (end of turn) |  | 3 | 0 | 0 | DZ-BT12/017, DZ-BT12/FFR17, DZ-BT12/SR39 |
| 904 | mirrored | mod engine: this player used slot `amount` in this battle (oncebattle.c, 10.6.91) |  | 3 | 0 | 0 | BT14/004, BT14/S04, BT16/113 |
| 908 | mirrored | mod engine: the opponent's Legion mate leaves to the drop zone at this end phase (bt17.c) |  | 3 | 0 | 0 | BT17/009, BT17/L05, BT17/S12 |
| 1951 | mirrored | mod engine (gc1.c, test build): status 591 on that player card (CONT): Stride-cost discards count grade +3 and are bound face up (G-BT07/010 Chronofang) |  | 3 | 0 | 0 | G-BT07/010, G-BT07/S08, G-CB04/S14 |
| 1969 | mirrored | mod engine (gc1.c P3, GC1_P3 test build; was 966): CONT status 620 = its OWNER's card effects do nothing to it (it can be chosen) |  | 3 | 0 | 0 | G-TCB02/006, G-TCB02/035, G-TCB02/S03 |
| 1974 | mirrored | mod engine (gc1.c g-text-only 2026-12-07, G test): CONT status 625 on the targets, kind = amount: 4 cannot be locked, 5 cannot be put into the soul (FightActLock / FightActPutSoul records cut in state 0; Game.no_move) |  | 3 | 0 | 0 | G-CHB03/035, G-CHB03/037, G-TD15/008 |
| 51 | mirrored | status Power: + amount2 per `amount` cards this ability put into the drop zone (per_x 0x1402f7797: type 4) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT02/053, PR/0092 |
| 103 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT05/021, D-PR/1257 |
| 116 | mirrored | status Power: + amount2 per `amount` cards (you: vc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT04/069, G-EB01/021 |
| 121 | mirrored | status 61 CanAtkSameVerticalOpponentBC: it can attack the opponent's back row unit in its column (the exe's column table 0x140126260: your left = their right) | effect dispatcher case 0x1402f60dc: status 61 CanAtkSameVerticalOpponentBC (action -> stat | 2 | 0 | 0 | BT01/023, D-BT04/065 |
| 175 | mirrored | status Power: + amount2 per `amount` cards (you: soul; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/356, D-SS11/FFR06 |
| 199 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT07/015, D-BT07/FFR15 |
| 210 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT08/053, D-BT08/FR35 |
| 213 | mirrored | status Power: + amount2 per `amount` cards (you: oz_prison; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT08/043, D-BT08/FR19 |
| 227 | mirrored | status 113 CallPlantThisUnitPutPlantGauge (CONT on the player): a Plant token (card 2890) that would be called becomes a plant gauge of the status giver (FightActCall 0x14032ea51 -> FightActPutGauge kind 1) | effect dispatcher case 0x1402f60dc: status 113 CallPlantThisUnitPutPlantGauge (action -> s | 2 | 0 | 0 | D-BT09/T01, DZ-BT10/T01 |
| 229 | mirrored | status 114 CostRetreatDiscardPlantGauge (CONT on the player): your gauges that pass a retire cost's query can be paid for it (cost_req_extra 0x1402deca0, cost types 7 / 19 / 29 on zone high 3) | effect dispatcher case 0x1402f60dc: status 114 CostRetreatDiscardPlantGauge (action -> sta | 2 | 0 | 0 | D-BT09/T01, DZ-BT10/T01 |
| 274 | mirrored | status Power: + amount2 per Set order in your order zone (as 110) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-BT13/026, D-BT13/FR18 |
| 314 | mirrored | FightActPutGauge kind 2 (flags 0x288; no reader of kind 2 found yet) | effect dispatcher 0x1402f5140 case 0x1402f6080: builds FightActPutGauge | 2 | 0 | 0 | DZ-BT03/078, DZ-BT03/FR38 |
| 325 | mirrored | status 177 SelfUnitNumSelfMythiarqAbility: counted as `amount` units for a Mythiarq card's count | effect dispatcher case 0x1402f60dc: status 177 SelfUnitNumSelfMythiarqAbility (action -> s | 2 | 0 | 0 | DZ-BT03/080, DZ-BT03/FR45 |
| 364 | mirrored | status Critical: + amount2 per `amount` of your rear-guards with this card's name (per_x 0x1402f74b8) | effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | 2 | 0 | 0 | BT06/018, BT06/S12 |
| 380 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | BT08/002, BT08/S02 |
| 404 | mirrored | status 12 Grade: + amount2 per different order of category 0x19 in your soul and drop (per_x 0x1402f7630) | effect dispatcher case 0x1402f60dc: status 12 Grade (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 405 | mirrored | status Power: + amount2 per different order of category 0x19 in your soul and drop (per_x 0x1402f7630) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 2 | 0 | 0 | D-PR/1370, DZ-BT07/151 |
| 444 | mirrored | mod engine (markers.c): remove this Bomb; done by Game.call / the end phase, the Bomb is not a card here |  | 2 | 0 | 0 | D-IB01/T01 |
| 492 | mirrored | mod engine (dzbt11_e2.c): fires the game's event 163 for each target in its owner's order zone |  | 2 | 0 | 0 | DZ-BT11/EX02, DZ-BT11/EXS02 |
| 500 | mirrored | mod engine (dzbt11_e3.c): the targets attack your opponent's vanguard (Game.effect_attack: a real battle) |  | 2 | 0 | 0 | DZ-BT11/EX01, DZ-BT11/EXS01 |
| 503 | mirrored | mod engine (dzbt11_e3.c): player status 512, heals by your vanguard's abilities are skipped |  | 2 | 0 | 0 | DZ-BT11/EX03, DZ-BT11/EXS03 |
| 511 | mirrored | mod engine (dzbt11_e4.c) status 515: this soul card cannot leave the soul by a card's ability (selects skip it; shortcut: costs do not) |  | 2 | 0 | 0 | DZ-BT09/EX25, DZ-BT09/EXS06 |
| 530 | mirrored | mod engine: repeat from step `amount` (bt12_e1.c) |  | 2 | 0 | 0 | BT12/002, BT12/S02 |
| 561 | mirrored | mod engine (lbt02_e3.c): the next discard cost of the target unit's ability is reduced by amount |  | 2 | 0 | 0 | DZ-LBT02/062, DZ-LBT02/FR40 |
| 671 | mirrored | mod engine (author's dzbt12_e4.c): the target's ORIGINAL ACT's next CB - amount (end of turn) |  | 2 | 0 | 0 | DZ-BT12/063, DZ-BT12/FR43 |
| 1946 | mirrored | mod engine (gc1.c, test build): the first target into its owner's G zone face up (the game's 207 Unstride act redirected to RemoveCard / AppendCard); it counts as a G unit for Generation Break (G-BT06/104) |  | 2 | 0 | 0 | G-BT06/104, G-BT14/001 |
| 1960 | mirrored | mod engine (gc1.c, test build, gfix): Gear Groovy: note each target's first AUTO; the next action-88 grants of this resolving card this turn give those AUTOs instead (G-CB04/003 #1) |  | 2 | 0 | 0 | G-CB04/003, G-CB04/S02 |
| 1961 | mirrored | mod engine (gc1.c gfix-engine-3, G test): CONT status 594 on the targets: not put into your deck by your cards matching the replace pair (effect_put_deck 0x1402ffb40 detour; interp._deck_ok) |  | 2 | 0 | 0 | G-CB04/040, G-CHB01/033 |
| 1970 | mirrored | mod engine (gc1.c P3, GC1_P3 test build; was 967): CONT status 621 = trigger effects of its owner do nothing to it |  | 2 | 0 | 0 | G-TCB02/009, G-TCB02/S06 |
| 1975 | mirrored | mod engine (gc1.c g-text-only 2026-12-07, G test): this turn the owner's trigger [Power] / [Critical] go to every unit of theirs (status-list append 0x1401121b0 copies cause-3 kind 1 / 2 statuses; Engine._resolve_trigger) |  | 2 | 0 | 0 | G-BT14/002, G-BT14/SR01 |
| 97 | mirrored | FightActSoulCharge: amount2 per `amount` cards in your Prison (per_x 0x1402f695b) | effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | 1 | 0 | 0 | D-BT04/089 |
| 109 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-BT05/054 |
| 111 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS02/033 |
| 125 | mirrored | status Power: + amount2 per `amount` cards (you: order_zone; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT01/062 |
| 127 | mirrored | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-LBT01/095 |
| 139 | mirrored | status Power: + amount2 per `amount` cards (you: vc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS02/012 |
| 286 | mirrored | FightActRide on the opponent's VC with the target (0x1403001a0 for sub_140126e60) | effect dispatcher 0x1402f5140 case 0x1402f5f21: 0x1403001a0 for the opponent (sub_140126e6 | 1 | 0 | 1 | BT03/001 |
| 295 | mirrored | status Power: + amount2 per `amount` SelfDominateUnitAttackHitNum records (per_x 0x1402f81fe, history 65) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-SS09/010 |
| 353 | mirrored | status Power: + amount2 per `amount` cards (the opponent: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT04/111 |
| 378 | mirrored | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | PR/0067 |
| 383 | mirrored | unit status 210 NoDamage: the unit's attack deals no damage (damage step 0x1400d256e reads the attacker) | effect dispatcher case 0x1402f60dc: status 210 NoDamage (action -> status table 0x14080292 | 1 | 0 | 0 | BT08/067 |
| 384 | mirrored | status Power: + amount2 per `amount` of your rear-guards with this card's name (per_x 0x1402f74b8) | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | BT09/015 |
| 385 | mirrored | unit status 211 AllBattle: the unit's attack battles all of the opponent's units (0x14014dfba) | effect dispatcher case 0x1402f60dc: status 211 AllBattle (action -> status table 0x1408029 | 1 | 0 | 0 | PR/0092 |
| 413 | mirrored | status Power: + amount2 per Set order in your order zone (as 110) | effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | 1 | 0 | 0 | DZ-BT08/084 |
| 417 | mirrored | status 233 CanPlayOrderNotPayCost: card rule, this order pays no cost | effect dispatcher case 0x1402f60dc: status 233 CanPlayOrderNotPayCost (action -> status ta | 1 | 0 | 0 | DZ-SS10/019 |
| 419 | mirrored | status Power: + amount2 per category-0xF order in your order zone | effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | 1 | 0 | 0 | D-PR/522 |
| 443 | mirrored | mod engine (markers.c): remove up to `amount` Bomb markers from your opponent's circles (event 471) |  | 1 | 0 | 0 | D-IB01/004 |
| 491 | mirrored | ours, status 511: CONT on the player, no set orders without race `amount` (0 = 77) can be played, the granting card excepted (README). Not mirrored: set orders an effect puts into the order zone |  | 1 | 0 | 0 | DZ-BT11/EX35 |
| 641 | mirrored | mod engine (author's dzbt12_e1.c): the targets face down as THIS card's gauge (name amount) |  | 1 | 0 | 0 | DZ-BT12/086 |
| 701 | mirrored | author's status 596 (bang_e1.c, DZ-BT08/EX48): that player cannot call cards to RC (normal, ability, superior); GC calls stay (Game.rc_call_banned; pair type 0 = every card) |  | 1 | 0 | 0 | G-TCB02/002 |
| 903 | mirrored | mod engine: the unit being attacked changes (redirect.c) |  | 1 | 0 | 0 | BT15/032 |
| 910 | mirrored | mod engine: you get an additional turn (extraturn.c, retail turn queue) |  | 1 | 0 | 0 | G-TD01/001 |
| 913 | mirrored | mod engine: power - the original power of the first card chosen in select 0 (geb01.c, 10.6.158) |  | 1 | 0 | 0 | G-EB01/004 |
| 916 | mirrored | mod engine (gc1.c, 10.6.158 test build): your LB5 abilities count as LB4 while this unit is on an RC |  | 1 | 0 | 0 | G-BT04/104 |
| 917 | mirrored | mod engine (gc1.c, 10.6.158 test build): CONT, this unit cannot be retired by your card effects (retire_allowed) |  | 1 | 0 | 0 | G-BT02/051 |
| 1945 | mirrored | G test gc1.c: status 590 on a player card: all of that player's trigger effects nullified (eb09.c check) |  | 1 | 0 | 0 | G-LD02/001 |
| 1947 | mirrored | mod engine (gc1.c, test build): power + amount x your soul, summed per card per turn (condition 1083) |  | 1 | 0 | 0 | G-FC03/020 |
| 1950 | mirrored | mod engine (gc1.c, test build): power + amount x every card this resolution retired (both sides; G-BT08/036) |  | 1 | 0 | 0 | G-BT08/036 |
| 1952 | mirrored | mod engine (gc1.c, test build): until end of turn the units in this unit's column lose Resist and cannot gain it (G-BT08/104 Pichan) |  | 1 | 0 | 0 | G-BT08/104 |
| 1953 | mirrored | mod engine (gc1.c, test build): your vanguard's next ability with CB4+ and SB6+ costs [0] this turn (G-BT07/104 Hyakko) |  | 1 | 0 | 0 | G-BT07/104 |
| 1955 | mirrored | mod engine (gc1.c, test build, gfix E2): status 592 on that player card (CONT): Stride-cost discards count grade +2 (not bound; G-BT09/024 Bahariya) |  | 1 | 0 | 0 | G-BT09/024 |
| 1956 | mirrored | mod engine (gc1.c, test build, gfix E2): status 593 on that player card (CONT): Stride-cost discards count grade +3 (not bound; G-LD01/003 Diablo; the G unit's name is not checked) |  | 1 | 0 | 0 | G-LD01/003 |
| 1964 | mirrored | mod engine (gunits.c, test build, gfix-engine-5): if 963 placed a card this resolution, it is the G unit's heart and your other heart cards go into the drop zone (the game's action 20) |  | 1 | 0 | 0 | G-BT09/020 |
| 1965 | mirrored | mod engine (gunits.c, test build, gfix-engine-6): as 964, but only your heart cards named like card <amount> go, to the bottom of your deck (the game's action 41; G-BT04/035 Balih's granted ACT) |  | 1 | 0 | 0 | G-BT04/035 |
| 1971 | mirrored | G test engine (gc1.c touken 1971): status 622 on your player card: Stride-cost discards grade +2 while a Taroutachi G unit strides |  | 1 | 0 | 0 | G-TB01/015 |
| 1977 | mirrored | mod engine (gc1.c g-text-only, test build): you get an additional turn without its ride phase; this card is noted for condition 1097 (G-BT14/005 Heritage) |  | 1 | 0 | 0 | G-BT14/005 |

## Selector zones, high half (what is searched)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x26 | inferred | you (player-level grant) |  | 631 | 78 | 3 | BT02/017, BT03/007, BT03/036 +609 |
| 0xc | inferred | all your units (effect target) |  | 458 | 57 | 1 | BT01/028, BT02/006, BT02/S06 +444 |
| 0xe | inferred | all your rear-guards (effect target) |  | 334 | 43 | 4 | BT01/009, BT01/036, BT03/013 +320 |
| 0xd | inferred | all your vanguards (effect target) |  | 33 | 21 | 0 | D-BT01/016, D-BT01/SP16, D-BT02/027 +29 |
| 0x3b | inferred | the unit this ability rode (action 132 / 167) |  | 52 | 6 | 0 | BT17/042, D-BT06/010, D-BT06/DSR01 +49 |
| 0x79 | inferred | that (boosted) unit, delayed |  | 14 | 6 | 0 | BT10/101, D-LBT02/024, D-LBT02/SP24 +11 |
| 0x7c | inferred | the card the previous effect moved |  | 20 | 5 | 0 | BT06/036, DZ-BT02/021, DZ-BT02/025 +17 |
| 0x55 | inferred | the chosen unit and this unit |  | 26 | 3 | 0 | D-BT10/005, D-BT10/016, D-BT10/FFR05 +23 |
| 0x6c | inferred | the units you dominate (from the rows that use it; target_collect case 108 is not read) |  | 13 | 1 | 0 | D-SS09/018, DZ-BT12/001, DZ-BT12/FFR01 +6 |
| 0x95 | missing |  |  | 1 | 1 | 0 | DZ-SS11/004 |
| 0x61 | inferred | the cards soul blasted for this ability's cost |  | 28 | 0 | 0 | D-LBT04/029, D-LBT04/FR12, D-PR/1124 +25 |
| 0x7f | inferred | the cards this ability chose (its selects) |  | 18 | 0 | 0 | D-BT11/059, D-LBT04/034, D-LBT04/FR17 +15 |
| 0x86 | inferred | that unit, chosen by the ability that made this one |  | 18 | 0 | 0 | BT02/039, BT02/080, BT07/001 +15 |
| 0x46 | missing |  |  | 9 | 0 | 0 | D-BT12/005, D-BT12/FFR05, D-BT12/SEC02 +6 |
| 0x87 | inferred | the unit(s) the scheduling ability called (delayed rows; inferred as 0x6B) |  | 9 | 0 | 0 | BT07/016, BT09/001, BT09/010 +6 |
| 0x51 | missing |  |  | 8 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +5 |
| 0x92 | missing |  |  | 6 | 0 | 0 | DZ-BT08/007, DZ-BT08/FFR07, DZ-BT08/SR15 |
| 0x4c | missing |  |  | 5 | 0 | 0 | D-BT09/004, D-BT09/FFR04, D-BT10/005 +2 |
| 0x8e | missing |  |  | 4 | 0 | 0 | DZ-BT06/017, DZ-BT06/FFR12, DZ-BT06/SEC06 +1 |
| 0x84 | missing |  |  | 3 | 0 | 0 | DZ-BT05/024, DZ-BT05/FR09, DZ-BT05/SR11 |
| 0x8c | missing |  |  | 3 | 0 | 0 | DZ-BT06/086, G-BT07/016, G-BT07/S21 |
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
| 0x1b | mirrored | select 0 of the step |  | 10047 | 117 | 28 | BT01/001, BT01/002, BT01/003 +8141 |
| 0x21 | mirrored | this unit |  | 10318 | 116 | 28 | BT01/001, BT01/003, BT01/004 +7826 |
| 0x2 | mirrored | vanguard |  | 5759 | 116 | 26 | BT01/002, BT01/007, BT01/012 +4854 |
| 0x4 | mirrored | hand |  | 2999 | 114 | 27 | BT01/011, BT01/015, BT01/018 +2702 |
| 0x25 | mirrored | your units being attacked |  | 212 | 107 | 25 | BT01/011, BT01/015, BT01/019 +209 |
| 0x1 | mirrored | units (VC + RC) |  | 1882 | 103 | 14 | BT02/007, BT02/037, BT02/038 +1782 |
| 0x3 | mirrored | rear-guards |  | 3386 | 97 | 23 | BT01/002, BT01/008, BT01/012 +3102 |
| 0x23 | mirrored | this card |  | 2729 | 83 | 23 | BT01/003, BT01/010, BT01/016 +2264 |
| 0x19 | mirrored | top N of the deck |  | 1769 | 76 | 14 | BT01/007, BT01/078, BT01/S06 +1726 |
| 0x6 | mirrored | drop |  | 1454 | 72 | 3 | BT02/011, BT02/012, BT02/013 +1398 |
| 0x7 | mirrored | damage zone |  | 1156 | 70 | 8 | BT01/005, BT01/028, BT01/059 +1112 |
| 0x1a | mirrored | looked-at cards |  | 1375 | 69 | 8 | BT01/007, BT01/S06, BT02/021 +1351 |
| 0x8 | mirrored | soul |  | 1167 | 52 | 13 | BT01/005, BT01/010, BT01/S08 +1044 |
| 0x5 | mirrored | deck |  | 1192 | 49 | 18 | BT01/001, BT01/003, BT01/010 +1136 |
| 0x1e | mirrored | the cards this ability revealed |  | 345 | 36 | 5 | BT02/027, BT02/042, BT04/022 +339 |
| 0x1f | mirrored | units this ability called |  | 385 | 31 | 0 | BT12/008, BT12/S08, BT13/017 +371 |
| 0x0 | mirrored | no cards (a choice select) |  | 217 | 24 | 0 | BT09/011, BT09/026, BT09/028 +210 |
| 0x1c | mirrored | select 1 |  | 231 | 23 | 0 | BT15/003, BT15/081, BT15/S03 +228 |
| 0x28 | mirrored | a token / marker to create |  | 212 | 21 | 0 | D-BT01/005, D-BT01/SP05, D-BT02/094 +197 |
| 0x38 | mirrored | exe zone union deck+drop (zone_high_resolve) |  | 99 | 18 | 0 | D-BT04/090, D-BT07/068, D-BT09/001 +95 |
| 0x49 | mirrored | order zone (counted) |  | 381 | 15 | 0 | D-BT01/018, D-BT01/041, D-BT01/SP18 +320 |
| 0x1d | mirrored | select 2 |  | 53 | 14 | 0 | BT15/081, D-BT05/007, D-BT05/SP07 +50 |
| 0x2e | mirrored | the event card |  | 315 | 11 | 2 | BT02/009, BT02/S09, BT07/001 +305 |
| 0x33 | mirrored | exe zone union hand+drop (zone_high_resolve) |  | 56 | 11 | 0 | D-BT04/016, D-BT04/SP16, D-BT07/018 +53 |
| 0x15 | mirrored | exe zone union deck+hand (zone_high_resolve) |  | 20 | 10 | 0 | D-BT05/009, D-BT05/SP09, D-BT07/069 +17 |
| 0x20 | mirrored | the attacking unit |  | 137 | 9 | 1 | BT05/001, BT05/S01, BT06/036 +130 |
| 0x9 | mirrored | bind zone |  | 306 | 8 | 0 | BT13/010, BT13/025, D-BT01/109 +289 |
| 0x47 | mirrored | exe zone union gzone (zone_high_resolve) |  | 658 | 7 | 0 | D-SS03/018, D-SS04/018, D-SS09/006 +590 |
| 0x6b | mirrored | the unit(s) this ability called, while still the same card (exe case 107: history snapshot version == live card +0x60) |  | 322 | 7 | 2 | BT05/012, BT05/028, BT05/033 +296 |
| 0xb | mirrored | exe zone union ride_deck (zone_high_resolve) |  | 167 | 6 | 0 | D-BT03/078, D-BT03/SP29, D-BT09/016 +164 |
| 0x3f | mirrored | the cards action 174 remembered (D-SS09/001) |  | 124 | 6 | 1 | BT13/007, BT13/081, BT13/S07 +121 |
| 0x48 | mirrored | exe zone union crests (zone_high_resolve) |  | 51 | 6 | 0 | D-BT12/EX23, D-PR/1034, D-PR/1038 +40 |
| 0x35 | mirrored | this ability's result-list cards of type 0x23 (target_collect 0x1400b2790) |  | 22 | 6 | 0 | D-BT05/041, D-BT05/SP28, D-BT09/070 +19 |
| 0x30 | mirrored | drop zone or soul |  | 100 | 5 | 0 | BT15/013, BT15/S09, D-BT05/003 +79 |
| 0x5d | mirrored | bound for this cost |  | 18 | 5 | 0 | D-BT11/001, D-BT11/005, D-BT11/008 +15 |
| 0x2b | mirrored | the boosted unit (target_collect case 43, appended unfiltered) |  | 171 | 3 | 8 | BT01/027, BT01/031, BT01/032 +167 |
| 0xa | mirrored | order zone |  | 56 | 3 | 0 | D-BT03/005, D-BT03/SP05, D-BT07/024 +40 |
| 0x36 | mirrored | exe zone union VC (zone_high_resolve) |  | 233 | 2 | 0 | D-BT04/016, D-BT04/SP16, D-BT06/022 +222 |
| 0x11 | mirrored | exe zone union prison (zone_high_resolve) |  | 68 | 2 | 0 | D-BT01/006, D-BT01/017, D-BT01/083 +62 |
| 0x50 | mirrored | the marker circles (query zone 44: positions 28-32); read by conditions 292 / 293 / 295 (Game.eyes) |  | 42 | 2 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +36 |
| 0x3e | mirrored | this ability's result-list cards of type 0x26 (target_collect 0x1400b2790) |  | 17 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +14 |
| 0x14 | mirrored | exe zone union RC+soul (zone_high_resolve) |  | 10 | 2 | 0 | D-BT04/013, D-BT04/SP13, D-LBT01/037 +7 |
| 0x12 | mirrored | the arms orders this unit is armed with (query zone 36, 0x14011c2dd) |  | 8 | 2 | 0 | D-BT04/SP36, D-SD06/001, D-SS11/SEC02 +5 |
| 0x5a | mirrored | exe zone union deck+hand+drop (zone_high_resolve) |  | 8 | 2 | 0 | D-BT11/008, D-BT11/FFR08, D-PR/541 +5 |
| 0x27 | mirrored | the unit armed with this card (query zone 38) |  | 6 | 2 | 0 | D-BT04/018, D-BT04/SP18, D-BT04/SP41 +3 |
| 0x2f | mirrored | exe zone union hand+soul (zone_high_resolve) |  | 6 | 2 | 0 | D-BT04/002, D-BT04/010, D-BT04/DSR02 +3 |
| 0x73 | mirrored | drop (query zone 7) |  | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 0x81 | mirrored | the units this card's abilities selected this turn that are still on the field (case 129) |  | 3 | 2 | 0 | DZ-BT01/018, DZ-BT01/FFR18, DZ-BT01/SR38 |
| 0x34 | mirrored | exe zone union hand+RC+soul (zone_high_resolve) |  | 2 | 2 | 0 | D-BT04/007, D-BT04/SP07 |
| 0x3a | mirrored | your drop zone (zone_high_resolve case 0x1400b8b51: query zone 7) |  | 1 | 2 | 0 | D-PR/350 |
| 0x4b | mirrored | cards this ability bound |  | 54 | 1 | 1 | BT05/019, BT13/002, BT13/010 +49 |
| 0x7e | mirrored | exe zone union gauge (zone_high_resolve) |  | 41 | 1 | 0 | D-PR/1156, DZ-BT04/007, DZ-BT04/008 +28 |
| 0x54 | mirrored | exe zone union hand+soul+drop (zone_high_resolve) |  | 34 | 1 | 0 | D-BT10/004, D-BT10/005, D-BT10/013 +31 |
| 0x7b | mirrored | the cards this card's abilities selected this turn (target_collect case 123: history 0x4b Select) |  | 33 | 1 | 0 | BT07/001, BT07/S01, BT09/091 +28 |
| 0x83 | mirrored | exe zone union gauge (zone_high_resolve) |  | 21 | 1 | 0 | DZ-BT05/004, DZ-BT05/026, DZ-BT05/FFR04 +12 |
| 0x62 | mirrored | the units attached to this unit (rules 6.9) |  | 17 | 1 | 0 | D-BT11/007, D-BT11/FFR07, D-BT11/SECV1 +14 |
| 0x7d | mirrored | exe zone union RC+hand (zone_high_resolve) |  | 15 | 1 | 0 | D-PR/1172, DZ-BT04/115, DZ-BT09/EX15 +12 |
| 0x4a | mirrored | the cards on the RCs a select mode 0x15 chose (target_collect: sub_14014cc40) |  | 12 | 1 | 0 | D-BT08/001, D-BT08/035, D-BT08/061 +9 |
| 0x57 | mirrored | this ability's result-list cards of type 0x13 (target_collect 0x1400b2790) |  | 12 | 1 | 0 | BT15/099, D-BT12/020, D-BT12/FR08 +9 |
| 0x8a | mirrored | the ability select mode 44 chose (target_collect case 138: sub_14014cb30); action 391's target |  | 11 | 1 | 1 | BT08/100, BT09/097, BT09/100 +8 |
| 0x10 | mirrored | this unit's originalDress (query zone 34) |  | 10 | 1 | 0 | D-BT10/003, D-BT10/FFR03, D-BT10/SEC01 +7 |
| 0x42 | mirrored | this card's outerDress (query zone 40) |  | 10 | 1 | 0 | D-BT06/036, D-BT06/060, D-BT06/FR04 +7 |
| 0x56 | mirrored | the cards this ability revealed (target_collect case 86: result type 0x1c) |  | 9 | 1 | 0 | D-BT03/048, D-BT10/036, D-BT10/FR41 +6 |
| 0x58 | mirrored | the cards this ability put into soul (target_collect case 88: result type 0xe) |  | 8 | 1 | 0 | D-PR/530, DZ-LBT01/002, DZ-LBT01/FFR02 +5 |
| 0x31 | mirrored | this ability's result-list cards of type 0x3 (target_collect 0x1400b2790) |  | 7 | 1 | 0 | D-BT11/008, D-BT11/FFR08, DZ-SS02/001 +4 |
| 0x37 | mirrored | the cards this ability put into the deck (target_collect case 55: result type 0x24) |  | 6 | 1 | 0 | D-BT05/046, DZ-BT05/044, DZ-BT05/FR05 +3 |
| 0x91 | mirrored | exe zone union gauge (zone_high_resolve) |  | 6 | 1 | 0 | DZ-BT12/062, DZ-BT12/FR42, DZ-SS08/001 +3 |
| 0x6f | mirrored | the units this card's abilities stood this turn (target_collect case 111: history 0x30 StandTarget) |  | 5 | 1 | 0 | DZ-BT02/013, DZ-BT02/FFR13, DZ-BT02/SEC03 +2 |
| 0x59 | mirrored | exe zone union deck+soul+drop (zone_high_resolve) |  | 2 | 1 | 0 | D-PR/539, D-PR/645 |
| 0x8f | mirrored | your rear-guards placed this turn (case 143: history 0x32 EntryRearguard) |  | 2 | 1 | 0 | DZ-BT07/080, DZ-BT07/FR23 |
| 0x70 | mirrored | your rear-guards placed from the drop this turn (case 112: history 0x33 EntryRearguardFromDrop) |  | 1 | 1 | 0 | DZ-BT02/112 |
| 0x78 | mirrored | the units attached to your vanguard (target_collect case 0x78: vanguard_of) |  | 1 | 1 | 0 | D-PR/775 |
| 0x29 | mirrored | VC + RC |  | 74 | 0 | 11 | BT01/004, BT01/008, BT01/020 +71 |
| 0x5f | mirrored | guardians (GC) |  | 36 | 0 | 2 | BT14/004, BT14/S04, D-BT11/065 +33 |
| 0x44 | mirrored | this ability's result-list cards of type 0x10 (target_collect 0x1400b2790) |  | 21 | 0 | 0 | D-BT07/043, D-BT07/FR25, D-BT09/087 +18 |
| 0x2c | mirrored | the attacking unit (target_collect: battle_attacker) |  | 15 | 0 | 0 | D-BT03/081, DZ-BT03/066, DZ-BT03/FR17 +12 |
| 0x32 | mirrored | the units boosting in this battle (target_collect case 50: sub_14014e190, on an RC) |  | 15 | 0 | 0 | D-BT03/068, DZ-BT08/070, DZ-BT09/EX10 +12 |
| 0x3d | mirrored | exe zone union scout (zone_high_resolve) |  | 15 | 0 | 0 | D-BT06/087, D-BT13/025, D-BT13/FR17 +9 |
| 0x76 | mirrored | your vanguard and its heart (target_collect: vanguard_of + sub_140116ea0) |  | 15 | 0 | 0 | D-PR/1034, D-PR/1038, D-PR/1075 +12 |
| 0x63 | mirrored | all of a player's vanguards and rear-guards |  | 14 | 0 | 1 | BT01/039, BT04/061, BT04/063 +11 |
| 0x5e | mirrored | exe zone union RC+drop (zone_high_resolve) |  | 13 | 0 | 0 | DZ-BT03/067, DZ-BT03/FR18, DZ-BT10/010 +10 |
| 0x53 | mirrored | exe zone union ride_deck (zone_high_resolve) |  | 11 | 0 | 0 | D-BT09/016, D-BT09/DSR02, D-BT09/FFR16 +8 |
| 0x67 | mirrored | exe zone union drop+damage (zone_high_resolve) |  | 11 | 0 | 0 | D-BT13/027, D-BT13/FR19, DZ-BT05/033 +8 |
| 0x93 | mirrored | exe zone union drop+order_zone+scout+prison (zone_high_resolve) |  | 11 | 0 | 0 | D-BT03/018, D-BT03/038, D-BT03/SP18 +8 |
| 0x72 | mirrored | the event card and this unit (query zone 32 + the event card) |  | 10 | 0 | 0 | DZ-BT02/031, DZ-BT02/FR25, DZ-BT02/SR25 +7 |
| 0x68 | mirrored | this card's outerDress (query zone 40) |  | 9 | 0 | 0 | D-BT13/061, DZ-BT11/003, DZ-BT11/FFR03 +2 |
| 0x88 | mirrored | your rear-guards (query zone 22: record_in_zone 2) |  | 8 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +2 |
| 0x52 | mirrored | the chosen cards and this card (query zone 33 + the chosen cards) |  | 7 | 0 | 0 | D-BT09/067, D-BT10/082, DZ-BT02/119 +4 |
| 0x69 | mirrored | (GC) and the front row RCs (query zone 4) |  | 7 | 0 | 0 | D-LBT04/002, D-LBT04/FFR02, D-LBT04/LSR02 +4 |
| 0x4f | mirrored | a cost's cards: your Noblesserose (card 4400) rear-guards and your plant gauges (0x1402dd337) |  | 6 | 0 | 0 | D-BT09/013, D-BT09/FFR13, DZ-BT10/035 +3 |
| 0x18 | mirrored | your units (zone_high_resolve case 0x1400b8ad5: query zone 1, as zone high 1) |  | 5 | 0 | 0 | D-BT01/DSR02, D-SD01/001, D-SS01/SP01 +2 |
| 0x75 | mirrored | exe zone union drop+damage (zone_high_resolve) |  | 4 | 0 | 0 | DZ-BT02/091, DZ-BT09/024, DZ-BT09/FR11 +1 |
| 0x89 | mirrored | cards bound by this card's effects |  | 4 | 0 | 1 | BT08/008, BT08/S08 |
| 0x94 | mirrored | exe zone union drop+bind (zone_high_resolve) |  | 4 | 0 | 0 | D-PR/1455, D-PR/1456, DZ-BT11/082 +1 |
| 0xf0 | mirrored | mod engine: your undercover gauge (gauge zone, kind 2; action 314 puts it) |  | 4 | 0 | 0 | DZ-BT09/036, DZ-BT09/FR33, DZ-BT09/SR32 +1 |
| 0x39 | mirrored | exe zone union soul+damage (zone_high_resolve) |  | 3 | 0 | 0 | D-LBT02/002, D-LBT02/LSR02, D-LBT02/SP02 |
| 0x45 | mirrored | exe zone union soul (zone_high_resolve) |  | 3 | 0 | 0 | D-BT07/065, PR/0092 |
| 0x71 | mirrored | exe zone union deck+soul (zone_high_resolve) |  | 3 | 0 | 0 | DZ-BT02/016, DZ-BT02/FFR16, DZ-BT02/SR36 |
| 0x8b | mirrored | the cards this ability removed from the game (target_collect case 139: result type 0x19) |  | 3 | 0 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 |
| 0xf | mirrored | exe zone union bind (zone_high_resolve) |  | 2 | 0 | 0 | D-BT02/053, D-PR/510 |
| 0x16 | mirrored | exe zone union drop+bind (zone_high_resolve) |  | 2 | 0 | 0 | D-BT02/113, D-BT04/115 |
| 0x77 | mirrored | exe zone union RC+bind (zone_high_resolve) |  | 2 | 0 | 0 | D-PR/685, DZ-SS11/FFR05 |
| 0x13 | mirrored | exe zone union RC+GC (zone_high_resolve) |  | 1 | 0 | 0 | G-BT10/043 |
| 0x5c | mirrored | this ability's result-list cards of type 0x1e (target_collect 0x1400b2790) |  | 1 | 0 | 0 | D-SS04/T01 |
| 0x60 | mirrored | exe zone union VC+soul (zone_high_resolve) |  | 1 | 0 | 0 | D-BT11/060 |

## Selector zones, low half (qualifier)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x50 | inferred | with the persona ride icon |  | 2 | 13 | 0 | D-BT08/033, D-PR/1014 |
| 0x34 | inferred | same grade as the sum paid for the cost |  | 3 | 5 | 0 | D-BT05/018, D-BT05/SP18, DZ-SS11/FFR16 |
| 0x8c | inferred | the opponent's units that intercepted in this battle (case 140, flag 0x63c: battle record kind 6; kind 6 = intercept read from status 196's reader, not from the record's writer) |  | 18 | 0 | 0 | DZ-BT04/020, DZ-BT04/023, DZ-BT04/028 +15 |
| 0x5e | missing |  |  | 6 | 0 | 0 | D-BT10/010, D-BT10/087, D-BT10/FFR10 +3 |
| 0x45 | missing |  |  | 5 | 0 | 0 | D-LBT03/006, D-LBT03/FFR06, D-LBT03/LSR05 +2 |
| 0x8f | missing |  |  | 4 | 0 | 0 | D-BT08/037, D-BT08/FR07, D-BT11/036 +1 |
| 0x9a | missing |  |  | 4 | 0 | 0 | DZ-BT06/017, DZ-BT06/FFR12, DZ-BT06/SEC06 +1 |
| 0x31 | missing |  |  | 3 | 0 | 0 | D-LBT01/015, D-LBT01/046, D-LBT01/SP15 |
| 0x68 | missing |  |  | 3 | 0 | 0 | D-BT12/005, D-BT12/FFR05, D-BT12/SEC02 |
| 0x6e | missing |  |  | 3 | 0 | 0 | D-BT11/081, D-BT12/056, D-BT12/FR39 |
| 0x77 | inferred | sum of grades (select mode 34) |  | 3 | 0 | 0 | D-BT13/011, D-BT13/FFR11, D-BT13/SEC03 |
| 0x9c | missing |  |  | 3 | 0 | 0 | DZ-BT07/032, DZ-BT07/FR03, DZ-BT07/SR06 |
| 0xa2 | missing |  |  | 3 | 0 | 0 | DZ-BT08/041, DZ-BT08/FR43, DZ-BT08/SR41 |
| 0x3c | missing |  |  | 2 | 0 | 0 | D-BT06/005, D-BT06/FFR05 |
| 0x43 | missing |  |  | 2 | 0 | 0 | D-LBT03/008, D-LBT03/FFR08 |
| 0x51 | missing |  |  | 2 | 0 | 0 | D-BT08/024, D-BT08/FR16 |
| 0x52 | missing |  |  | 2 | 0 | 0 | D-BT08/029, D-BT08/FR24 |
| 0x54 | missing |  |  | 2 | 0 | 0 | D-BT08/046, D-BT08/FR25 |
| 0x59 | missing |  |  | 2 | 0 | 0 | D-BT09/026, D-BT09/FR18 |
| 0x5a | missing |  |  | 2 | 0 | 0 | D-PR/437, D-SS11/FFR09 |
| 0x60 | missing |  |  | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 0x61 | missing |  |  | 2 | 0 | 0 | D-PR/628, DZ-SS01/FFR03 |
| 0x73 | missing |  |  | 2 | 0 | 0 | D-BT13/055, D-BT13/FR39 |
| 0x88 | missing |  |  | 2 | 0 | 0 | D-PR/652, DZ-SS01/FFR01 |
| 0x99 | missing |  |  | 2 | 0 | 0 | DZ-BT06/062, DZ-BT06/FR35 |
| 0x9e | missing |  |  | 2 | 0 | 0 | DZ-BT07/075, DZ-BT07/FR16 |
| 0x24 | missing |  |  | 1 | 0 | 0 | D-BT02/086 |
| 0x25 | missing |  |  | 1 | 0 | 0 | D-BT02/086 |
| 0x27 | missing |  |  | 1 | 0 | 0 | D-BT03/120 |
| 0x44 | missing |  |  | 1 | 0 | 0 | D-LBT03/090 |
| 0x4b | missing |  |  | 1 | 0 | 0 | D-BT07/065 |
| 0x4f | missing |  |  | 1 | 0 | 0 | D-BT08/063 |
| 0x74 | missing |  |  | 1 | 0 | 0 | D-BT13/091 |
| 0x8a | missing |  |  | 1 | 0 | 0 | D-PR/633 |
| 0x8b | missing |  |  | 1 | 0 | 0 | DZ-BT03/087 |
| 0x0 | mirrored | no qualifier |  | 19578 | 117 | 28 | BT01/001, BT01/002, BT01/003 +11634 |
| 0x1 | mirrored | yours |  | 12337 | 117 | 28 | BT01/002, BT01/003, BT01/005 +8882 |
| 0x11 | mirrored | opponent's + grade compare |  | 802 | 106 | 9 | BT01/002, BT01/S02, BT02/032 +781 |
| 0x9 | mirrored | grade compare |  | 2321 | 93 | 17 | BT01/001, BT01/012, BT01/016 +2023 |
| 0xe | mirrored | opponent's |  | 1492 | 74 | 16 | BT01/002, BT01/009, BT01/013 +1371 |
| 0x3 | mirrored | face down |  | 1192 | 61 | 5 | BT01/005, BT01/028, BT01/059 +1162 |
| 0x7 | mirrored | front row |  | 406 | 52 | 2 | BT10/008, BT10/S08, BT11/008 +390 |
| 0x6 | mirrored | other than this card |  | 862 | 29 | 9 | BT01/004, BT01/008, BT01/020 +843 |
| 0x1b | mirrored | grade <row compare> your vanguard's grade (criterion 1) |  | 150 | 22 | 0 | D-BT01/055, D-BT02/025, D-BT02/SP25 +147 |
| 0x2 | mirrored | face up |  | 501 | 14 | 0 | BT06/001, BT06/S01, BT09/005 +487 |
| 0x55 | mirrored | the same name as this card |  | 226 | 14 | 4 | BT05/001, BT05/005, BT05/009 +206 |
| 0xa | mirrored | same column |  | 117 | 14 | 0 | BT04/008, BT04/S07, BT05/020 +112 |
| 0x5 | mirrored | {STAND} (q+0x5fe) |  | 52 | 12 | 0 | BT15/008, BT15/S08, D-BT03/003 +49 |
| 0xf | mirrored | opponent's front row |  | 148 | 11 | 3 | BT08/008, BT08/S08, BT10/005 +137 |
| 0x5d | mirrored | not the same name as this card |  | 104 | 8 | 1 | BT03/003, BT03/015, BT03/029 +101 |
| 0x6c | mirrored | no Regalis Piece (keyword 17) |  | 52 | 8 | 0 | D-BT11/001, D-BT11/FFR01, D-PR/1126 +49 |
| 0xb | mirrored | your other units in this unit's column |  | 181 | 7 | 2 | BT05/006, BT05/S06, BT08/007 +177 |
| 0x18 | mirrored | opponent's (the opponent chooses) |  | 130 | 7 | 1 | BT01/035, BT01/069, BT01/070 +123 |
| 0x76 | mirrored | your cards: grade 3 or 4 (q+0x638) (query flags, exe_zone_lows.json) |  | 1 | 7 | 0 | D-SS05/003 |
| 0xf1 | mirrored | mod engine: the zones only if your vanguard has a clan icon (vgdd2_engine.c zonehigh_hook) |  | 31 | 6 | 0 | D-SS03/018, D-SS04/018, D-SS09/018 +25 |
| 0x2c | mirrored | your unit(s) in the current battle (global battle list) |  | 228 | 5 | 0 | BT14/004, BT14/S04, D-BT04/108 +222 |
| 0x96 | mirrored | face down (q+0x603; the ride deck) + the row's grade compare |  | 63 | 5 | 0 | D-PR/1134, D-PR/1135, D-PR/1152 +60 |
| 0x2e | mirrored | the same name as your vanguard |  | 57 | 5 | 0 | D-BT04/083, D-BT07/004, D-BT07/013 +54 |
| 0x36 | mirrored | front row, other than this card (q+0x604 + q+0x61d) |  | 17 | 5 | 0 | D-LBT02/051, D-LBT03/060, D-SS05/008 +14 |
| 0x8 | mirrored | back row |  | 89 | 4 | 0 | D-BT02/119, D-BT03/102, D-BT03/111 +82 |
| 0x32 | mirrored | other "Friends" (q+0x61d + q+0x614 status 0x3e GetFriend) |  | 23 | 4 | 0 | D-LBT02/004, D-LBT02/016, D-LBT02/020 +20 |
| 0x1c | mirrored | your cards: a critical or front trigger (trigger type 1 / 3) (q+0x610) (query flags, exe_zone_lows.json) |  | 8 | 4 | 0 | D-BT01/008, D-BT01/SP08, D-BT03/048 +5 |
| 0x75 | mirrored | the opponent's cards (query flags, exe_zone_lows.json) |  | 3 | 4 | 0 | D-SS05/004, D-SS05/008, D-SS05/FFR04 |
| 0x5b | mirrored | a card that was in the ride deck (q+0x62e) |  | 31 | 3 | 0 | D-BT09/097, D-BT12/003, D-BT12/006 +28 |
| 0x4a | mirrored | no Sentinel + grade compare |  | 18 | 3 | 0 | D-BT07/055, D-PR/1362, DZ-BT01/003 +15 |
| 0x28 | mirrored | the same name as the last card paid for this ability's cost (zone_low case 40: store list +0x17f0) |  | 13 | 3 | 0 | D-BT03/046, D-PR/1248, DZ-BT09/010 +10 |
| 0x26 | mirrored | the opponent's, in the column of the last card select 0 chose (case 38) |  | 12 | 3 | 0 | D-BT03/057, D-BT05/011, D-BT05/SP11 +9 |
| 0x78 | mirrored | both players' front row (zone_low kind 120) |  | 10 | 3 | 0 | D-PR/1062, DZ-BT01/001, DZ-BT01/FFR01 +7 |
| 0x33 | mirrored | the opponent's, grade <cmp> the grade of the last card soul blasted for the cost (case 51: type 0x25) |  | 2 | 3 | 0 | D-BT05/016, D-BT05/SP16 |
| 0x22 | mirrored | in the column of the card chosen in select 0 |  | 25 | 2 | 0 | BT17/002, BT17/027, BT17/S02 +22 |
| 0x38 | mirrored | back row + grade compare |  | 16 | 2 | 0 | D-BT06/014, D-BT06/FFR14, D-BT07/084 +13 |
| 0x37 | mirrored | back row center |  | 15 | 2 | 0 | D-LBT02/003, D-LBT02/SP03, D-LBT03/026 +12 |
| 0x39 | mirrored | back row {STAND} (q+0x605 + q+0x5fe) |  | 13 | 2 | 0 | D-BT06/013, D-BT06/DSR02, D-BT06/FFR13 +10 |
| 0x29 | mirrored | the same name as the last card this ability revealed (zone_low case 41: result type 0x1c) |  | 10 | 2 | 0 | D-BT03/010, D-BT03/SP10, D-BT05/063 +7 |
| 0x35 | mirrored | your cards: called to RC this turn (live card +0x64 == the turn number, q+0x644) (q+0x616) (query flags, exe_zone_lows.json) |  | 7 | 2 | 0 | D-LBT02/001, D-LBT02/LSR01, D-LBT02/SP01 +4 |
| 0x63 | mirrored | your cards: no name shared with a card in its owner's order zone (0x14011e1ac: query zone 0x2a + cards_share_name) (q+0x632) (query flags, exe_zone_lows.json) |  | 4 | 2 | 0 | D-PR/1235, D-PR/1236, D-SS08/008 +1 |
| 0x6b | mirrored | your cards: back row (q+0x605), other than this card (q+0x61d) (query flags, exe_zone_lows.json) |  | 4 | 2 | 0 | D-BT12/015, D-BT12/FFR15, G-CB07/026 +1 |
| 0x79 | mirrored | your cards: a different name from all of your units (0x14011e533: zones 2 / 14 / 3, no shared name) (q+0x639) (query flags, exe_zone_lows.json) |  | 3 | 2 | 0 | DZ-BT01/017, DZ-BT01/FFR17, DZ-BT01/SR37 |
| 0x4c | mirrored | grade <cmp> 1 + the grade of the last card this ability put into the deck (case 76: type 0x24) |  | 2 | 2 | 0 | D-SS03/018, DZ-BT06/FFR16 |
| 0x80 | mirrored | front row, other than this card, the same name as this card (q+0x604 + q+0x61d + q+0x62c) |  | 2 | 2 | 0 | DZ-BT01/051, DZ-BT01/FR05 |
| 0x1f | mirrored | the same name as the LAST card chosen in select 0 |  | 132 | 1 | 0 | BT07/017, BT07/S12, BT09/010 +121 |
| 0x3d | mirrored | no Sentinel |  | 61 | 1 | 0 | D-BT11/065, D-PR/1034, D-PR/1268 +58 |
| 0x10 | mirrored | opponent's back row |  | 46 | 1 | 1 | BT12/005, BT12/S05, BT17/007 +43 |
| 0x12 | mirrored | the opponent's, in this unit's column (q+0x61f) |  | 46 | 1 | 0 | BT17/011, BT17/012, BT17/028 +43 |
| 0x7f | mirrored | the same name as the last card a select of this ability chose (case 127: sub_1400b26c0) |  | 40 | 1 | 0 | BT08/028, BT08/064, DZ-BT02/010 +37 |
| 0x19 | mirrored | both players' cards (query flags, exe_zone_lows.json) |  | 31 | 1 | 0 | D-BT09/022, D-BT09/FR10, DZ-BT02/081 +28 |
| 0x53 | mirrored | only one clan (q+0x62b) |  | 28 | 1 | 0 | D-BT08/046, D-BT08/FR25, D-BT11/030 +23 |
| 0x15 | mirrored | both players' (zone_low kind 21: player word 2) |  | 26 | 1 | 0 | DZ-BT04/059, DZ-BT04/060, DZ-BT04/FR37 +20 |
| 0x90 | mirrored | face up with the same name as this card (q+0x602 + q+0x62c) |  | 21 | 1 | 0 | DZ-BT02/012, DZ-BT02/FFR12, DZ-BT02/SR24 +15 |
| 0x6d | mirrored | the opponent's, face up |  | 17 | 1 | 0 | BT07/026, BT07/049, D-BT11/017 +14 |
| 0x40 | mirrored | in the {i:29} state (card_state_29) |  | 10 | 1 | 0 | D-BT06/001, D-BT06/FFR01, D-BT07/DSR01 +7 |
| 0x47 | mirrored | the opponent's cards: the grade of a card this ability revealed (0x14011d99b: result type 0x1c + card_grade) (q+0x624) (query flags, exe_zone_lows.json) |  | 9 | 1 | 0 | D-BT07/011, D-BT07/FFR11, D-BT10/001 +6 |
| 0x4e | mirrored | your cards: the same name as one of your units (0x14011dc4c: query zone 1 + cards_share_name) (q+0x628) (query flags, exe_zone_lows.json) |  | 9 | 1 | 0 | D-BT08/057, DZ-BT02/033, DZ-BT02/104 +6 |
| 0x81 | mirrored | a different name from this card and grade <cmp> your vanguard's grade (zone_low case 129) |  | 6 | 1 | 0 | DZ-BT02/035, DZ-BT02/FR33, DZ-BT02/SR32 +3 |
| 0x21 | mirrored | your cards: in front of this card (q+0x61e) (query flags, exe_zone_lows.json) |  | 5 | 1 | 0 | D-BT02/023, D-BT02/SP23, D-BT13/001 +2 |
| 0x8d | mirrored | both players' cards: back row (q+0x605) (query flags, exe_zone_lows.json) |  | 5 | 1 | 0 | DZ-BT05/001, DZ-BT05/DSR01, DZ-BT05/FFR01 +2 |
| 0x7e | mirrored | grade <cmp> the grade of the opponent's vanguard (case 126: vanguard_of + sub_1400b1de0) |  | 4 | 1 | 0 | DZ-BT01/104, DZ-BT04/009, DZ-BT04/FFR09 +1 |
| 0x30 | mirrored | your cards: not a trigger unit (trigger type 0) (q+0x611) (query flags, exe_zone_lows.json) |  | 3 | 1 | 0 | D-BT05/046, DZ-BT05/044, DZ-BT05/FR05 |
| 0x46 | mirrored | a different name from your vanguard |  | 3 | 1 | 0 | D-BT07/004, D-BT07/FFR04, D-PR/1214 |
| 0x57 | mirrored | the same name as your vanguard, or a Product order (zone_low case 87: same-name query OR criterion 0xC = 0xE) |  | 3 | 1 | 0 | D-BT09/008, D-BT09/FFR08, G-BT13/087 |
| 0x6a | mirrored | your cards: front row (q+0x604) (query flags, exe_zone_lows.json) |  | 3 | 1 | 0 | D-BT12/010, D-BT12/FFR10, D-BT12/SEC04 |
| 0x5f | mirrored | your cards: stand (q+0x5fe) (query flags, exe_zone_lows.json) |  | 2 | 1 | 0 | D-BT10/031, D-BT10/FR28 |
| 0x70 | mirrored | your cards: grade 3 or 2 (q+0x636) (query flags, exe_zone_lows.json) |  | 2 | 1 | 0 | D-BT11/028, D-BT11/FR25 |
| 0x91 | mirrored | your cards: the same name as one of your units (0x14011dc4c: query zone 1 + cards_share_name) (q+0x628), face up (q+0x602) (query flags, exe_zone_lows.json) |  | 2 | 1 | 0 | DZ-BT02/055, DZ-BT02/FR29 |
| 0x17 | mirrored | both players' cards: in front of this card (q+0x61e) (query flags, exe_zone_lows.json) |  | 1 | 1 | 0 | D-BT02/050 |
| 0x2f | mirrored | your cards: being attacked (q+0x60b) (query flags, exe_zone_lows.json) |  | 1 | 1 | 0 | D-BT04/098 |
| 0x67 | mirrored | the same name as the last card this ability called (case 103: type 3) |  | 1 | 1 | 0 | DZ-BT01/138 |
| 0x95 | mirrored | not the same clan as this card (Lord) |  | 226 | 0 | 7 | BT09/002, BT09/003, BT09/004 +223 |
| 0x65 | mirrored | opponent's locked cards (exe 0x1400b7d59) |  | 50 | 0 | 1 | BT12/005, BT12/033, BT12/065 +44 |
| 0x89 | mirrored | grade <cmp> 1 + the grade of the last card this ability chose / paid (case 137: type 0x1a) |  | 34 | 0 | 0 | D-PR/1075, D-PR/1076, D-PR/676 +31 |
| 0x64 | mirrored | your locked cards on the field (q+0x633, 0x1400b7d49) |  | 29 | 0 | 0 | BT14/003, BT14/S03, BT15/003 +26 |
| 0x58 | mirrored | without keyword 17 + grade compare (q+0x62d) |  | 28 | 0 | 0 | D-BT09/017, D-BT09/FR01, D-BT11/080 +25 |
| 0x66 | mirrored | any player's locked cards (exe 0x1400b7d71) |  | 27 | 0 | 0 | D-SS04/017, D-SS04/018, DZ-BT06/FFR18 +22 |
| 0x42 | mirrored | a different card name from your vanguard (query_add_same_name mode 3) + the grade criterion |  | 23 | 0 | 0 | D-LBT03/046, D-LBT03/FR24, DZ-BT05/003 +20 |
| 0xe4 | mirrored | G test engine (gc1.c): the opponent's {STAND} units in this unit's column (0x12 + q+0x5fe), Dark Device |  | 23 | 0 | 0 | G-EB02/002, G-EB02/005, G-EB02/023 +18 |
| 0x4 | mirrored | {REST} |  | 22 | 0 | 1 | BT11/093, BT11/096, BT11/098 +19 |
| 0x82 | mirrored | other than this card, the same name as this card (q+0x61d + q+0x62c) |  | 22 | 0 | 0 | BT08/003, BT08/S03, DZ-BT02/061 +19 |
| 0x93 | mirrored | the opponent's unit(s) in the current battle (global battle list) |  | 20 | 0 | 1 | BT08/046, BT08/050, BT13/008 +17 |
| 0x9b | mirrored | with the persona ride icon (q+0x62a) and face down (q+0x603: the ride deck) |  | 18 | 0 | 0 | DZ-BT07/002, DZ-BT07/005, DZ-BT07/008 +15 |
| 0x1e | mirrored | in the {i:23} state (card_state_23) |  | 13 | 0 | 0 | D-BT01/001, D-BT01/056, D-BT01/SP01 +10 |
| 0x3f | mirrored | in the chosen column, the other player's (zone_low kind 63: q+0x61f + sub_140126e60) |  | 13 | 0 | 0 | D-BT06/002, D-BT06/FFR02, D-BT10/040 +10 |
| 0x5c | mirrored | a different name from this card (q+0x62f) + the grade criterion |  | 13 | 0 | 0 | D-BT09/033, D-BT09/FR33, D-LBT04/019 +7 |
| 0x4d | mirrored | the same name as the card that triggered this ability (zone_low case 77: store list +0x1830) |  | 10 | 0 | 0 | D-BT08/005, D-BT08/FFR05, DZ-BT03/009 +7 |
| 0x72 | mirrored | your cards: a card that was in the ride deck (0x14011e036: sub_1401174a0 == 0x10) (q+0x62e) (query flags, exe_zone_lows.json) |  | 8 | 0 | 0 | D-BT13/039, D-BT13/042, D-BT13/046 +5 |
| 0xa0 | mirrored | your cards: not an over trigger (trigger type != 5) (q+0x612) (query flags, exe_zone_lows.json) |  | 8 | 0 | 0 | DZ-BT08/049, DZ-BT08/069, DZ-BT08/077 +5 |
| 0xf7 | mirrored | mod engine: the same name as ANY card chosen in select 0 (namesel.c 10.6.95) |  | 8 | 0 | 0 | BT14/019, G-BT10/010, G-BT10/S08 +5 |
| 0xd | mirrored | your cards: not being attacked (q+0x609) (query flags, exe_zone_lows.json) |  | 7 | 0 | 0 | D-BT01/119, DZ-BT06/069, DZ-BT06/FR47 +4 |
| 0x7b | mirrored | front-left |  | 7 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT09/026 +4 |
| 0x7c | mirrored | front-right |  | 7 | 0 | 0 | D-PR/1441, D-PR/1442, DZ-BT09/026 +4 |
| 0xe2 | mirrored | mod engine: the same name as one of your units, VC (+ Legion mate) or RC (approxfix.c, 10.6.143) |  | 7 | 0 | 0 | G-BT12/011, G-BT12/045, G-BT12/S09 +4 |
| 0x2d | mirrored | your cards: other than this card (q+0x61d) (query flags, exe_zone_lows.json) |  | 6 | 0 | 0 | D-BT06/033, D-BT06/FR29, D-BT12/034 +3 |
| 0x62 | mirrored | grade <cmp> 1 + the grade of the card that triggered this ability (case 98) |  | 6 | 0 | 0 | D-PR/628, DZ-BT06/005, DZ-BT06/FFR04 +3 |
| 0x3a | mirrored | your cards: has an originalDress (0x14011d742: sub_140116a90 = the originalDress count >= 1) (q+0x617) (query flags, exe_zone_lows.json) |  | 5 | 0 | 0 | D-BT06/061, D-BT07/033, D-BT07/034 +2 |
| 0x3b | mirrored | the opponent's cards: front row (q+0x604), in this card's column (q+0x61f) (query flags, exe_zone_lows.json) |  | 5 | 0 | 0 | D-BT06/044, D-BT06/FR18, DZ-BT09/094 +2 |
| 0x41 | mirrored | your cards: not in this card's column (0x14011d7b7: sub_140126260 says yes -> no match) (q+0x621) (query flags, exe_zone_lows.json) |  | 5 | 0 | 0 | D-LBT03/013, D-LBT03/061, D-LBT03/FFR13 +2 |
| 0x49 | mirrored | your cards: has two or more originalDress (0x14011dae7: sub_140116a90 >= 2) (q+0x625) (query flags, exe_zone_lows.json) |  | 5 | 0 | 0 | D-BT07/051, D-BT07/054, D-BT12/037 +2 |
| 0x9d | mirrored | back centre RC + the row's grade criterion (case 157 0x1400b7421, q+0x60c as 0x37) |  | 5 | 0 | 0 | DZ-BT07/010, DZ-BT07/FFR10, DZ-BT07/SR22 +2 |
| 0xf9 | mirrored | mod engine (dzbt11_e5.c): in the column of the RC this card was on before its last move |  | 5 | 0 | 0 | DZ-BT09/EX10, DZ-BT09/EX11, DZ-BT09/EX12 +2 |
| 0x1d | mirrored | in the column of the last card select 0 chose (zone_low case 29: sub_14014cb40 + q+0x61f) |  | 4 | 0 | 0 | D-BT01/106, G-BT08/066, G-TB02/008 +1 |
| 0x7d | mirrored | your cards: not an over trigger (trigger type != 5) (q+0x612), without the Sentinel keyword (q+0x618) (query flags, exe_zone_lows.json) |  | 4 | 0 | 0 | DZ-BT01/096, DZ-BT05/094, DZ-BT12/050 +1 |
| 0x85 | mirrored | your cards: not an over trigger (trigger type != 5) (q+0x612), not a heal trigger (trigger type != 4) (q+0x613) (query flags, exe_zone_lows.json) |  | 4 | 0 | 0 | D-PR/1000, DZ-BT03/067, DZ-BT03/FR18 +1 |
| 0x94 | mirrored | the opponent's cards: front row (q+0x604) (query flags, exe_zone_lows.json) |  | 4 | 0 | 0 | BT09/019, BT09/020, BT09/S11 +1 |
| 0xfa | mirrored | mod engine: with select mode 0x22, total grade <= the grades of the cost cards now in the bind zone (the 'equal' end is not enforced) |  | 4 | 0 | 0 | DZ-BT11/005, DZ-BT11/FFR05, DZ-BT11/SEC03 +1 |
| 0x2b | mirrored | your cards: in this card's column (q+0x61f), other than this card (q+0x61d) (query flags, exe_zone_lows.json) |  | 3 | 0 | 0 | BT09/040, D-BT04/100, D-BT08/088 |
| 0x86 | mirrored | the same name as the last card this ability put into the deck (zone_low case 134: type 0x24) |  | 3 | 0 | 0 | G-CB03/024B, G-CB03/024W, PR/0098 |
| 0x87 | mirrored | your cards: called to RC this turn (live card +0x64 == the turn number, q+0x644) (q+0x616), front row (q+0x604) (query flags, exe_zone_lows.json) |  | 3 | 0 | 0 | DZ-LBT01/022, DZ-LBT01/FR01, DZ-LBT01/SR20 |
| 0x8e | mirrored | your cards: without the Sentinel keyword (q+0x618), a different name from this card (0x14011e052: cards_share_name mode 3 = not equal) (q+0x62f) (query flags, exe_zone_lows.json) |  | 3 | 0 | 0 | DZ-BT05/018, DZ-BT05/FFR18, DZ-BT05/SR38 |
| 0xe3 | mirrored | mod engine 10.6.145+ (dzbt11_e5.c): with select mode 0x22, per card grade <= the select's grade (was 0xFD) |  | 3 | 0 | 0 | BT15/007, BT15/S07, G-FC03/007 |
| 0xef | mirrored | G test engine (gc1.c B12, 2026-11-19): the opponent's, grade <cmp> the grade of the last card this ability chose - 2 (0x89 with -2) |  | 3 | 0 | 0 | G-BT07/010, G-BT07/S08, G-CB04/S14 |
| 0xf3 | mirrored | mod engine: the same, back row only |  | 3 | 0 | 0 | DZ-BT10/024, DZ-BT10/FR10, DZ-BT10/SR12 |
| 0x23 | mirrored | your cards: face up (q+0x602) (query flags, exe_zone_lows.json) |  | 2 | 0 | 0 | D-BT02/101, DZ-BT12/103 |
| 0x3e | mirrored | the opponent's cards: not being attacked (q+0x609) (query flags, exe_zone_lows.json) |  | 2 | 0 | 0 | D-BT06/015, D-BT06/FFR15 |
| 0x56 | mirrored | both players' cards: in this card's column (q+0x61f) (query flags, exe_zone_lows.json) |  | 2 | 0 | 0 | D-PR/392, G-BT13/071 |
| 0x7a | mirrored | your cards: back row (q+0x605), in this card's column (q+0x61f) (query flags, exe_zone_lows.json) |  | 2 | 0 | 0 | EB01/003, EB01/017 |
| 0x9f | mirrored | your cards: has this card as a plant gauge (0x14011e97f: sub_140116da0(card, 1) + the list of sub_140116d10) (q+0x641) (query flags, exe_zone_lows.json) |  | 2 | 0 | 0 | D-PR/1225, D-PR/1226 |
| 0xa1 | mirrored | back row, other than this card, the same name as this card (q+0x605 + q+0x61d + q+0x62c) |  | 2 | 0 | 0 | DZ-BT08/044, DZ-BT08/FR06 |
| 0xa4 | mirrored | a name not equal to your vanguard's, without keyword 0x11 (case 164) |  | 2 | 0 | 0 | DZ-BT11/101, DZ-SS11/025 |
| 0xe0 | mirrored | mod engine: the same name as a unit on your VC, vanguard or Legion mate (approxfix.c) |  | 2 | 0 | 0 | BT17/044, BT17/084 |
| 0xe6 | mirrored | G test engine (gc1.c E18): grade <cmp> the grade of the last card this ability revealed (case 41 by grade) |  | 2 | 0 | 0 | G-BT06/081, G-FC03/044 |
| 0xe7 | mirrored | G test engine (gc1.c, 2026-11-19): YOUR cards, grade <cmp> the grade of the card that triggered this ability (0xE5 own side) |  | 2 | 0 | 0 | G-CHB03/012, G-TD09/014 |
| 0xed | mirrored | mod engine 10.6.189 (lockpick.c, their 143): your units and your locked cards (locked allowed, not required) |  | 2 | 0 | 0 | DZ-BT11/EX29, G-BT13/066 |
| 0xee | mirrored | G test engine (gc1.c B12, 2026-11-19): the opponent's, grade <cmp> the grade of the last card this ability chose - 1 (0x89 with -1) |  | 2 | 0 | 0 | G-BT05/095, G-CB04/035 |
| 0x1a0 | mirrored | G test engine (gc1.c gfix round 2): YOUR cards, grade <cmp> the grade of the last card this ability chose - 1 |  | 2 | 0 | 0 | G-BT09/009, G-BT09/S07 |
| 0x2a | mirrored | grade <= your vanguard's + 1 |  | 1 | 0 | 0 | D-BT04/068 |
| 0x6f | mirrored | your cards: in this card's column (q+0x61f), has an originalDress (0x14011d742: sub_140116a90 = the originalDress count >= 1) (q+0x617) (query flags, exe_zone_lows.json) |  | 1 | 0 | 0 | D-BT12/062 |
| 0x71 | mirrored | your cards: front row (q+0x604), in this card's column (q+0x61f) (query flags, exe_zone_lows.json) |  | 1 | 0 | 0 | D-BT11/098 |
| 0x83 | mirrored | the opponent's cards: back row (q+0x605) (query flags, exe_zone_lows.json) |  | 1 | 0 | 0 | DZ-BT02/073 |
| 0x92 | mirrored | the same name as a card this ability put into soul (case 146: type 0xe) |  | 1 | 0 | 0 | DZ-SS02/008 |
| 0xa3 | mirrored | your cards: front row (q+0x604) (query flags, exe_zone_lows.json) |  | 1 | 0 | 0 | DZ-SS11/028 |
| 0xe1 | mirrored | mod engine: the opponent's, not attacking, boosting or attacked (approxfix.c) |  | 1 | 0 | 0 | EB11/009 |
| 0xe5 | mirrored | G test engine (gc1.c E17): the opponent's, grade <cmp> the grade of the card that triggered this ability (case 98 without + 1, side as 0x3C) |  | 1 | 0 | 0 | G-BT06/079 |
| 0xe8 | mirrored | mod engine (author's dzbt12_e1.c): this card's gauge |  | 1 | 0 | 0 | DZ-BT12/086 |
| 0xf6 | mirrored | mod engine: the same name as the FIRST card chosen in select 0, two or more chosen (namesel.c) |  | 1 | 0 | 0 | G-BT07/039 |
| 0xfd | mirrored | mod engine: before 10.6.145 ours (dzbt11_e5.c fixed-X total grade); since 10.6.145 the author's collab_mk.c Attack select (not mirrored) |  | 1 | 0 | 0 | D-BT11/EX20 |
| 0x1a1 | mirrored | G test engine (gc1.c gfix round 2): the opponent's, grade <cmp> the grade of the last card this ability chose |  | 1 | 0 | 0 | G-CB04/016 |
| 0x1a2 | mirrored | G test engine (gc1.c gfix round 2): YOUR cards, grade <cmp> the grade of the last card this ability put into the drop |  | 1 | 0 | 0 | G-BT08/091 |
| 0x1a3 | mirrored | G test engine (gc1.c gfix round 2): the opponent's, grade <cmp> the number of cards this card's last time leap (914) remembered |  | 1 | 0 | 0 | G-FC03/006 |

## Filter types (low half; high half 2 = OR with the next pair)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 6 | inferred | order category V (criterion 0xC: an order whose live card +8 is V; type -> category table from the cards) |  | 562 | 22 | 0 | D-BT01/084, D-BT01/SP32, D-BT02/039 +465 |
| 919 | missing |  |  | 20 | 0 | 0 | G-FC04/025, G-FC04/026, G-FC04/027 +17 |
| 0 | missing |  |  | 3 | 0 | 0 | G-BT13/016, G-BT13/105, G-BT13/S10 |
| 901 | missing |  |  | 3 | 0 | 0 | BT17/009, BT17/L05, BT17/S12 |
| 175 | missing |  |  | 2 | 0 | 0 | D-BT11/EX20 |
| 185 | missing |  |  | 2 | 0 | 0 | DZ-BT05/EX35, DZ-BT05/EX35b |
| 902 | missing |  |  | 2 | 0 | 0 | BT16/045, BT16/112 |
| 186 | missing |  |  | 1 | 0 | 0 | DZ-BT05/EX36 |
| 187 | missing |  |  | 1 | 0 | 0 | DZ-BT05/EX36 |
| 900 | missing |  |  | 1 | 0 | 0 | BT17/017 |
| 1 | mirrored | same name as card id |  | 2618 | 99 | 19 | BT01/003, BT01/005, BT01/010 +2128 |
| 2 | mirrored | name part |  | 5379 | 90 | 10 | BT05/003, BT05/014, BT05/015 +4213 |
| 10 | mirrored | unit / order card |  | 510 | 56 | 0 | BT07/004, BT07/S04, BT11/060 +498 |
| 4 | mirrored | normal / trigger / token unit |  | 391 | 29 | 0 | BT06/080, BT08/004, BT08/S04 +380 |
| 8 | mirrored | has keyword |  | 724 | 24 | 1 | BT10/045, BT10/047, BT10/050 +637 |
| 5 | mirrored | order type |  | 273 | 17 | 0 | D-BT01/018, D-BT01/041, D-BT01/050 +253 |
| 3 | mirrored | different name |  | 180 | 9 | 1 | BT06/026, BT07/059, BT08/027 +177 |
| 19 | mirrored | grade <= |  | 156 | 9 | 1 | BT06/019, BT07/004, BT07/S04 +152 |
| 17 | mirrored | trigger type |  | 243 | 6 | 0 | D-BT09/004, D-BT09/016, D-BT09/021 +235 |
| 18 | mirrored | grade >= |  | 347 | 5 | 3 | BT06/054, BT06/072, BT06/085 +335 |
| 13 | mirrored | nation |  | 17 | 5 | 0 | D-PR/328, D-PR/498, D-PR/631 +14 |
| 7 | mirrored | race V (criterion 7: master +0x30 / +0x34 / +0x38) |  | 522 | 4 | 2 | BT02/029, D-BT06/001, D-BT06/002 +390 |
| 22 | mirrored | grade == |  | 339 | 4 | 1 | BT09/089, BT09/093, BT10/043 +319 |
| 15 | mirrored | without the name part |  | 20 | 3 | 0 | BT13/003, BT13/004, BT13/S03 +17 |
| 16 | mirrored | clan (only) |  | 1662 | 2 | 28 | BT01/001, BT01/002, BT01/003 +1492 |
| 12 | mirrored | as a trigger filter: the event card is a Friend (record_filter_pairs case 12, 0x1400b204c: status 0x3e); no select uses type 12 |  | 1 | 2 | 0 | D-LBT02/056 |
| 32 | mirrored | original (printed) card name = card `value`'s name (filter case 0x1400b9467) |  | 11 | 1 | 0 | D-PR/1273, D-PR/1274, D-SS05/011 +8 |
| 206 | mirrored | mod engine (author's dzbt12_e5.c): placed from your drop this turn by a same-name / part-V card |  | 2 | 1 | 0 | DZ-BT12/064, DZ-BT12/FR44 |
| 907 | mirrored | mod engine (gc1.c, 10.6.158 test build): current position in the mask (bit n = ePosition n: VC 1 BC 2 FL 3 FR 4 BL 5 BR 6) |  | 73 | 0 | 0 | G-BT05/016, G-BT05/S11, G-BT08/027 +69 |
| 913 | mirrored | mod engine (gc1.c, test build): NOT one of the cards chosen in select `value` of this ability; value | 0x100 = IS one of them (GC1_913_IS) |  | 44 | 0 | 0 | G-BT05/054, G-BT07/091, G-BT10/096 +41 |
| 26 | mirrored | power >= |  | 40 | 0 | 0 | D-LBT04/067, G-BT14/029, G-BT14/031 +37 |
| 905 | mirrored | mod engine (tleap.c, 10.6.158): a card its owner's Time Leap remembered (action 914) |  | 28 | 0 | 0 | G-BT05/010, G-BT05/041, G-BT05/042 +25 |
| 912 | mirrored | G test engine (gc1.c): value 1 = {REST}, 0 = {STAND} |  | 22 | 0 | 0 | G-BT07/028, G-BT07/098, G-BT09/015 +19 |
| 908 | mirrored | mod engine (gc1.c, 10.6.158 test build): previous position in the mask (bit n = ePosition n; 12 damage zone) |  | 20 | 0 | 0 | G-BT04/055, G-BT07/025, G-BT07/030 +17 |
| 27 | mirrored | power <= |  | 12 | 0 | 0 | BT08/023, D-PR/1362, DZ-BT09/101 +8 |
| 170 | mirrored | mod engine (lbt02_e5.c): has (1) / has no (0) printed clan icon |  | 12 | 0 | 0 | DZ-BT12/069, DZ-BT12/071, DZ-BT12/081 +6 |
| 911 | mirrored | mod engine (gc1.c, 10.6.158 test build): the card is face down |  | 12 | 0 | 0 | G-BT13/005, G-BT13/007, G-BT13/010 +9 |
| 100 | mirrored | mod engine: [Mental Pollution] (1 in it, 0 not, 2 in it or on VC) |  | 8 | 0 | 0 | DZ-BT09/001, DZ-BT09/FFR01, DZ-BT09/SEC01 +1 |
| 903 | mirrored | mod engine (gbt01.c, 10.6.152): power <= the first card chosen in select 0 |  | 7 | 0 | 0 | G-BT01/036, G-BT01/080, G-BT06/007 +4 |
| 915 | mirrored | mod engine (tleap.c B15, test build): placed by the resolving Time Leap ability (914); value 0 = from the deck |  | 7 | 0 | 0 | G-CB04/006, G-CB04/011, G-CB04/012 +4 |
| 199 | mirrored | mod engine (author's dzbt12_e3.c): owned by the query's player (1) / the other (0) |  | 6 | 0 | 0 | DZ-BT12/002, DZ-BT12/FFR02, DZ-BT12/SEC02 +3 |
| 914 | mirrored | mod engine (gc1.c, test build): put into the drop zone by a Rescue (keyword 56) row this turn |  | 6 | 0 | 0 | G-BT07/048, G-BT07/051, G-BT07/052 +3 |
| 917 | mirrored | mod engine (gc1.c gfix, test build): in the same column as the event card (last trigger record) |  | 6 | 0 | 0 | G-BT02/008, G-BT02/S07, G-BT09/083 +3 |
| 918 | mirrored | mod engine (gc1.c g-engine P4, test build): the resolving ability is your row with header keyword `value` (0 = any) |  | 5 | 0 | 0 | G-BT08/037, G-BT08/080, G-BT08/082 +2 |
| 122 | mirrored | mod engine (dzbt11_e4.c): has (1) / has not (0) Boost |  | 4 | 0 | 0 | DZ-BT11/013, DZ-BT11/FFR13, DZ-BT11/SEC05 +1 |
| 909 | mirrored | mod engine (gc1.c, 10.6.158 test build): the card has a Legion ACT (gc1_legion_ids.h) |  | 4 | 0 | 0 | G-CB02/019, G-CB04/036, G-CHB02/059 +1 |
| 140 | mirrored | mod engine (retirebatch.c): retired from RC in the same batch as the triggering card (1) / not (0) |  | 3 | 0 | 0 | DZ-BT10/027, DZ-BT10/FR17, DZ-BT10/SR18 |
| 190 | mirrored | mod engine (author's dzbt12_e1.c): linked as a gauge with this card |  | 3 | 0 | 0 | DZ-BT12/026, DZ-BT12/FR11, DZ-BT12/SR14 |
| 198 | mirrored | mod engine (author's dzbt12_e3.c): name differs from the owner's other cards in zones (bits) |  | 3 | 0 | 0 | DZ-BT12/025, DZ-BT12/FR10, DZ-BT12/SR13 |
| 200 | mirrored | mod engine (author's dzbt12_e3.c): name differs from cards put into soul from an order zone this turn |  | 3 | 0 | 0 | DZ-BT12/009, DZ-BT12/FFR09, DZ-BT12/SR17 |
| 916 | mirrored | mod engine (gc1.c gfix, test build): the card has NO row with header keyword V (filter 8 negated) |  | 3 | 0 | 0 | G-CB03/001, G-CB03/S01, G-CB05/S44 |
| 105 | mirrored | mod engine: same card name as a card in your order zone |  | 2 | 0 | 0 | D-BT12/EX31, DZ-BT09/083 |
| 904 | mirrored | mod engine (gc1.c, 10.6.158 test build): grade == the grade of select 0's first card + value (signed) |  | 2 | 0 | 0 | G-FC04/030, G-TD06/010 |
| 114 | mirrored | mod engine (dzbt11_e2.c): one of the first guardians put during this battle (1) / not (0) |  | 1 | 0 | 0 | DZ-BT11/105 |
| 130 | mirrored | mod engine: not the attacker or its booster |  | 1 | 0 | 0 | BT12/009 |
| 906 | mirrored | mod engine (gc1.c, 10.6.158 test build): previous position was a front (1) / back (2) row RC |  | 1 | 0 | 0 | G-BT02/054 |
| 910 | mirrored | mod engine (gc1.c, 10.6.158 test build): same name as a unit on its owner's VC (vanguard or Legion mate) |  | 1 | 0 | 0 | G-BT10/042 |

## Select number modes (low half)

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 22 | inferred | put a marker on a circle |  | 43 | 2 | 0 | D-BT09/003, D-BT09/006, D-BT09/009 +40 |
| 34 | inferred | call up to N with a grade sum limit |  | 10 | 0 | 0 | BT15/007, BT15/S07, D-BT13/011 +7 |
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
| 42 | missing |  |  | 1 | 0 | 0 | BT06/021 |
| 1 | mirrored | choose N (chooser 256: up to N) |  | 7709 | 116 | 28 | BT01/002, BT01/008, BT01/010 +6740 |
| 2 | mirrored | choose and call to a circle |  | 2807 | 109 | 25 | BT01/001, BT01/003, BT01/016 +2617 |
| 4 | mirrored | choice between options |  | 442 | 44 | 1 | BT01/007, BT01/S06, BT03/013 +433 |
| 5 | mirrored | all of them |  | 272 | 24 | 2 | BT03/007, BT03/036, BT03/038 +267 |
| 12 | mirrored | ride from a zone |  | 190 | 12 | 1 | BT06/028, BT06/035, BT06/065 +166 |
| 32 | mirrored | you may (yes/no) |  | 158 | 10 | 5 | BT02/007, BT02/055, BT02/068 +155 |
| 27 | mirrored | choose N with different card names (request kind 0xf, flag +0x289) |  | 51 | 9 | 0 | D-BT11/007, D-BT11/046, D-BT11/FFR07 +48 |
| 17 | mirrored | call (kind 0x10, flag +0x291) |  | 13 | 7 | 0 | D-BT05/007, D-BT05/SP07, D-BT06/001 +10 |
| 37 | mirrored | call (kind 0x10) |  | 1 | 7 | 0 | D-SS05/003 |
| 0 | mirrored | an overDress / XoverDress target definition (keyword 2 / 12 rows; no prompt, Game.dress_moves) |  | 34 | 3 | 0 | D-BT01/001, D-BT01/011, D-BT01/SP01 +31 |
| 31 | mirrored | call (kind 0x10) |  | 28 | 3 | 0 | D-BT11/047, D-BT11/077, D-BT11/FR24 +25 |
| 3 | mirrored | choose a column (request kind 0x13 + flag 0x281) |  | 36 | 2 | 0 | BT17/002, BT17/027, BT17/S02 +33 |
| 36 | mirrored | choose N per `per` grades of select 0's last card (case 35) |  | 6 | 2 | 0 | D-BT13/059, D-BT13/084, D-BT13/093 +3 |
| 39 | mirrored | call (kind 0x10, flags +0x288 total grade, +0x28f, +0x284) |  | 6 | 2 | 0 | D-PR/1058, DZ-BT01/010, DZ-BT01/DSR01 +3 |
| 9 | mirrored | call (request kind 0x10) |  | 2 | 2 | 0 | D-SS02/005, D-SS02/SP05 |
| 10 | mirrored | choose N from EACH zone of the query (request 0xf + flag 0x28b) |  | 2 | 2 | 0 | D-BT04/007, D-BT04/SP07 |
| 7 | mirrored | choose one of your open RCs |  | 36 | 1 | 0 | BT14/037, BT14/090, D-BT02/057 +33 |
| 21 | mirrored | choose N RCs (request kind 0x1e + flag 0x281; zone low 0xe: the opponent's) |  | 19 | 1 | 0 | D-BT08/001, D-BT08/035, D-BT08/061 +16 |
| 44 | mirrored | choose one of the ACT abilities of the query's card (request kind 0x22; action 391) |  | 8 | 1 | 0 | DZ-BT06/002, DZ-BT06/FFR02, DZ-BT06/SR02 +5 |
| 33 | mirrored | N or more with different card names (XoverDress rows; `per` = the minimum) |  | 7 | 1 | 0 | D-BT13/001, D-BT13/FFR01, D-BT13/SEC01 +4 |
| 45 | mirrored | call (kind 0x10) |  | 5 | 1 | 0 | DZ-BT07/016, DZ-BT07/DSR01, DZ-BT07/FFR16 +2 |
| 8 | mirrored | choose N per `per` cards in your soul (select decoder case 7: query zone 9) |  | 4 | 1 | 0 | D-BT03/004, D-BT03/SP04, D-LBT02/008 +1 |
| 38 | mirrored | call (kind 0x10) |  | 3 | 1 | 0 | DZ-BT01/015, DZ-BT01/FFR15, DZ-BT01/SR31 |
| 29 | mirrored | choose one card per filter pair (request 0xf + flag 0x291) |  | 2 | 1 | 0 | D-BT12/018, D-BT12/FR03 |
| 30 | mirrored | choose N per `per` cards in your damage zone (case 29: query zone 8) |  | 2 | 1 | 0 | D-BT12/020, D-BT12/FR08 |
| 20 | mirrored | choose and call N with different grades (request 0x10 + flag 0x28f) |  | 19 | 0 | 0 | BT07/004, BT07/S04, D-BT08/003 +16 |
| 15 | mirrored | choose N with the same card name (request 0xf + flag 0x28c) |  | 17 | 0 | 0 | D-BT08/023, D-BT08/FR15, D-BT12/EX14 +14 |
| 23 | mirrored | choose N with different grades (request 0xf + flag 0x28f) |  | 16 | 0 | 0 | D-BT09/044, D-BT09/FR16, D-BT11/EX20 +13 |
| 41 | mirrored | N at random |  | 13 | 0 | 1 | BT05/019, BT13/053, EB07/009 +10 |
| 25 | mirrored | choose a card, then the RC it goes to (request kind 0x1b; action 241) |  | 10 | 0 | 0 | D-SS04/006, G-EB03/009, G-EB03/010 +5 |
| 28 | mirrored | call (kind 0x10) |  | 2 | 0 | 0 | D-BT12/008, D-BT12/FFR08 |
| 46 | mirrored | call (kind 0x10, flags +0x288 +0x289 +0x284 +0x285) |  | 1 | 0 | 0 | DZ-SS10/019 |

## Effect durations

| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |
|---|---|---|---|---|---|---|---|
| 0x80000 | inferred | during your turn (CONT) |  | 856 | 76 | 8 | BT01/001, BT01/039, BT01/S01 +824 |
| 6 | inferred | during that ride phase (only ride-phase rows: ends with the turn here) |  | 12 | 0 | 1 | BT03/007, BT03/036, BT03/038 +9 |
| 0xc0000 | inferred | during the battle this unit attacked a vanguard (CONT; case 12, retail D-BT03/110#1 text) |  | 4 | 0 | 0 | D-BT03/110, G-EB02/005, G-EB02/S01 +1 |
| 0xf0000 | missing |  |  | 3 | 0 | 0 | D-BT07/049, D-BT07/FR34, D-BT12/093 |
| 0x150000 | missing |  |  | 3 | 0 | 0 | DZ-BT04/021, DZ-BT04/FR03, DZ-BT04/SR06 |
| 0x160000 | missing |  |  | 3 | 0 | 0 | DZ-BT06/029, DZ-BT06/FR14, DZ-BT06/SR17 |
| 0x170000 | missing |  |  | 3 | 0 | 0 | DZ-BT06/029, DZ-BT06/FR14, DZ-BT06/SR17 |
| 5 | missing |  |  | 2 | 0 | 0 | D-BT06/045, D-BT06/FR19 |
| 0xb0000 | inferred | during the battle this unit attacked a rear-guard (CONT; case 11, retail D-BT02/001#0 text) |  | 2 | 0 | 0 | D-BT02/001, D-BT02/SP01 |
| 0xe0000 | missing |  |  | 2 | 0 | 0 | D-BT06/052, D-BT06/FR32 |
| 0x100000 | missing |  |  | 2 | 0 | 0 | D-BT08/092, D-BT09/093 |
| 0x120000 | missing |  |  | 2 | 0 | 0 | D-BT10/016, D-BT10/FR01 |
| 0x140000 | missing |  |  | 2 | 0 | 0 | D-BT12/001, D-BT12/FFR01 |
| 0x40000 | missing |  |  | 1 | 0 | 0 | D-BT02/063 |
| 0x110000 | missing |  |  | 1 | 0 | 0 | D-BT09/062 |
| 0 | mirrored | permanent (CONT) / one-shot |  | 15567 | 116 | 28 | BT01/001, BT01/002, BT01/003 +10038 |
| 1 | mirrored | until end of turn |  | 5319 | 116 | 24 | BT01/004, BT01/005, BT01/009 +4668 |
| 2 | mirrored | until end of that battle |  | 3240 | 115 | 28 | BT01/011, BT01/015, BT01/018 +3142 |
| 3 | mirrored | until end of this fight (D-BT13/014: the {i:35} state 'until end of this fight') |  | 64 | 29 | 0 | BT06/015, BT06/S11, D-BT01/016 +53 |
| 0x60000 | mirrored | during the battle this unit boosted (CONT; duration_active case 6 -> sub_14031a0a0) |  | 47 | 18 | 0 | D-BT02/090, D-BT05/033, D-BT05/SP39 +44 |
| 4 | mirrored | until end of the opponent's next turn |  | 157 | 16 | 1 | BT01/039, BT01/079, BT02/076 +147 |
| 0x10000 | mirrored | during the battle this unit attacks (CONT) |  | 35 | 8 | 0 | BT02/017, D-BT03/075, D-BT10/007 +32 |
| 0x70000 | mirrored | during the battle this unit is boosted (CONT; duration_active case 7 -> sub_14031a160) |  | 7 | 5 | 0 | D-LBT01/LSP02, D-LTD01/002, D-LTD01/SP02 +4 |
| 0x20000 | mirrored | during the battle this unit attacked (CONT; duration_active case 2 -> 0x140319fe0) |  | 53 | 4 | 0 | D-BT01/083, D-BT03/086, D-BT04/058 +50 |
| 0xd0000 | mirrored | during the battle this unit attacked a grade 3 or greater unit (CONT; case 13) |  | 4 | 2 | 0 | D-BT04/064, D-LBT03/011, D-LBT03/FFR11 +1 |
| 0x30000 | mirrored | during the battle this unit attacked or boosted (CONT; duration_active case 3) |  | 2 | 2 | 0 | D-BT01/084, D-BT01/SP32 |
| 0x50000 | mirrored | during the battle this unit boosted a vanguard (CONT; case 5) |  | 2 | 2 | 0 | D-BT02/079, D-TD01/003 |
| 0xa0000 | mirrored | during your opponent's turn, not in the end phase (CONT; duration_active case 10) |  | 5 | 1 | 0 | D-LBT01/078, D-LBT02/028, DZ-BT10/037 +2 |
| 7 | mirrored | until the end of the trigger check (drive / damage check) that ends next: end kind 0xb (0x1402f6710), removed by FightActUpdateAdditional from trigger_check_update state 18 (0x1400ccb5b) |  | 4 | 1 | 0 | DZ-BT04/002, DZ-BT04/FFR02, DZ-BT04/SEC01 +1 |
| 0x130000 | mirrored | during the battle your vanguard attacked (CONT; case 19: is_vanguard on the attacker) |  | 1 | 1 | 0 | D-BT12/064 |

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
| D-BT13/002 | Pealing Dragon, Bliorvis | hand-written |
| D-BT13/004 | Demonic Jewel True Dragon, Drajeweled Ignis | missing |
| D-BT13/005 | Soul Funeral Dragon, Noctursio | hand-written |
| D-BT13/007 | Macrocosmic Dragon, Marstoge | hand-written |
| D-BT13/010 | Sword Light Dragon, Skylizen | hand-written |
| D-BT13/013 | Sea Strike Dragon, Enlargulv | hand-written |
| D-BT13/FFR02 | Pealing Dragon, Bliorvis | hand-written |
| D-BT13/FFR04 | Demonic Jewel True Dragon, Drajeweled Ignis | missing |
| D-BT13/FFR05 | Soul Funeral Dragon, Noctursio | hand-written |
| D-BT13/FFR07 | Macrocosmic Dragon, Marstoge | hand-written |
| D-BT13/FFR10 | Sword Light Dragon, Skylizen | hand-written |
| D-BT13/FFR13 | Sea Strike Dragon, Enlargulv | hand-written |
| D-LBT04/001 | Enduring Beauty, Herminia | missing |
| D-LBT04/003 | Colored Bop Dragon, Walbrigia | hand-written |
| D-LBT04/008 | Full Moon Magic, Fortia | missing |
| D-LBT04/025 | Rose of Exaltation, Custodia | missing |
| D-LBT04/091 | Trick & Treat! | missing |
| D-LBT04/092 | Trick & Treat! | missing |
| D-LBT04/FFR01 | Enduring Beauty, Herminia | missing |
| D-LBT04/FFR03 | Colored Bop Dragon, Walbrigia | hand-written |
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
| D-PR/1253 | Crushing Dragon, Spinoassaulter | hand-written |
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
| DZ-BT01/005 | Steam Gunner, Tizkar | hand-written |
| DZ-BT01/008 | Bullet of Creation, Pansmermia | hand-written |
| DZ-BT01/011 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/014 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/016 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/045 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/052 | Dragritter, Yumna | hand-written |
| DZ-BT01/053 | Stealth Dragon, Kudenmusubi | hand-written |
| DZ-BT01/075 | Crushing Dragon, Spinoassaulter | hand-written |
| DZ-BT01/076 | Roaring Thunder Beast, Kitenraiz | hand-written |
| DZ-BT01/078 | Stealth Rogue of Sword Throwing, Kageichi | hand-written |
| DZ-BT01/080 | Roaring Flame Beast, Karaleor | hand-written |
| DZ-BT01/083 | Heated Blade, Ardart | missing |
| DZ-BT01/121 | Mercy Sylvan Horned Beast, Lattice | hand-written |
| DZ-BT01/FFR05 | Steam Gunner, Tizkar | hand-written |
| DZ-BT01/FFR08 | Bullet of Creation, Pansmermia | hand-written |
| DZ-BT01/FFR11 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/FFR14 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/FFR16 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/FR06 | Dragritter, Yumna | hand-written |
| DZ-BT01/FR07 | Stealth Dragon, Kudenmusubi | hand-written |
| DZ-BT01/FR35 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/SEC04 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT01/SR09 | Steam Gunner, Tizkar | hand-written |
| DZ-BT01/SR16 | Bullet of Creation, Pansmermia | hand-written |
| DZ-BT01/SR23 | Divine Sister, Biscotti | hand-written |
| DZ-BT01/SR30 | Sea Rumble Brave Shooter | hand-written |
| DZ-BT01/SR34 | Sylvan Horned Beast, Ilkenwin | missing |
| DZ-BT01/SR36 | Fated One of Ever-changing, Krysrain | missing |
| DZ-BT02/001 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/004 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/009 | Great Sickle of White Flash, Baldareid | hand-written |
| DZ-BT02/017 | Loving Pink, Francette | missing |
| DZ-BT02/054 | Nova Grapple Arena: Urban City | missing |
| DZ-BT02/069 | Shooting Star, Vyrgilla | hand-written |
| DZ-BT02/110 | Abyss Fishing | missing |
| DZ-BT02/FFR01 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/FFR04 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/FFR09 | Great Sickle of White Flash, Baldareid | hand-written |
| DZ-BT02/FFR17 | Loving Pink, Francette | missing |
| DZ-BT02/FR24 | Nova Grapple Arena: Urban City | missing |
| DZ-BT02/SEC01 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/SR01 | Dragconnector, Grhyaundra | missing |
| DZ-BT02/SR08 | Fated One of Zero, Blangdmire | missing |
| DZ-BT02/SR17 | Great Sickle of White Flash, Baldareid | hand-written |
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
| DZ-BT04/013 | Destined One of Infinity, Levidras | hand-written |
| DZ-BT04/014 | Onfall Anotogaster | missing |
| DZ-BT04/018 | Moderate Mint, Rochelle | missing |
| DZ-BT04/DSR01 | Destined One of Infinity, Levidras | hand-written |
| DZ-BT04/FFR04 | Providence Disorder, Baromagnes | missing |
| DZ-BT04/FFR13 | Destined One of Infinity, Levidras | hand-written |
| DZ-BT04/FFR14 | Onfall Anotogaster | missing |
| DZ-BT04/FFR18 | Moderate Mint, Rochelle | missing |
| DZ-BT04/SEC04 | Destined One of Infinity, Levidras | hand-written |
| DZ-BT04/SR08 | Providence Disorder, Baromagnes | missing |
| DZ-BT04/SR29 | Destined One of Infinity, Levidras | hand-written |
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
| DZ-BT06/SR03 | Pealing Dragon, Bliorvis | hand-written |
| DZ-BT06/SR11 | Soul Funeral Dragon, Noctursio | hand-written |
| DZ-BT06/SR19 | Macrocosmic Dragon, Marstoge | hand-written |
| DZ-BT06/SR26 | Sword Light Dragon, Skylizen | hand-written |
| DZ-BT06/SR34 | Sea Strike Dragon, Enlargulv | hand-written |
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
| DZ-BT12/Re01 | Blazing Warcry | missing |
| DZ-BT12/Re05 | Knight of Starry Skies, Zero | missing |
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
| DZ-SD01/001 | Roaring Thunder Dragon, Triumph Dragon | hand-written |
| DZ-SD01/005 | Energy Generator | missing |
| DZ-SS01/001 | Spiritual King of Brightsky, Meridzanblia | missing |
| DZ-SS01/004 | Elementaria Sanctitude | hand-written |
| DZ-SS01/012 | Dark Bond Abyss, Surga&Dargage | missing |
| DZ-SS01/013 | Gallant Mechanical Agility, Valtrossa&Liel | missing |
| DZ-SS01/015 | Flame Leaf Chaotic Dance, Hakusui&Remred | hand-written |
| DZ-SS01/FFR15 | Dark Bond Abyss, Surga&Dargage | missing |
| DZ-SS01/FFR16 | Gallant Mechanical Agility, Valtrossa&Liel | missing |
| DZ-SS01/FFR18 | Flame Leaf Chaotic Dance, Hakusui&Remred | hand-written |
| DZ-SS07/011 | Flare Cosmor | hand-written |
| DZ-SS11/012 | King of Knights, Alfred | hand-written |
| DZ-SS11/020 | Wrought Iron Knight, Shabaan | missing |
| DZ-SS11/024 | Cinnabarine Blade of the Forefront, Wienappro | missing |
| DZ-SS11/027 | Knight of Exigency, Ynwnyl | missing |
| DZ-SS11/FFR10 | King of Knights, Alfred | hand-written |
| EB05/001 | CEO Amaterasu | missing |
| EB05/S01 | CEO Amaterasu | missing |
