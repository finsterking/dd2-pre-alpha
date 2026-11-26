# vgsim mirror audit, 2026-11-09

Every code and field shape the **vintage mod rows** use, and where vgsim's meaning comes from. `hook` = one of our engine hooks defines it (vgsim applies it from the engine version that has it; installed engine: 10.6.119); `exe` = read from VGDD2.exe (address or RE note); **UNVERIFIED** = from card text / intent only, *not proven in game*. **MOD-ONLY** = no retail row uses the code: nothing shows the game honours it.

## event

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 12 | 213 | 285 | this unit attacks a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/001, BT10/004, BT10/008 |
| 3 | 176 | 658 | this unit attacks |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/002, BT10/022, BT10/040 |
| 2 | 122 | 1050 | placed on RC |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/009, BT10/023, BT10/036 |
| 330 | 94 | 15 | forerunner (same clan rides this) |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/024, BT10/026, BT10/032 |
| 5 | 79 | 347 | rode upon |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/001, BT10/004, BT10/008 |
| 14 | 66 | 136 | this unit's attack hits a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/012, BT10/016, BT10/029 |
| 6 | 63 | 261 | placed on GC |  | exe: put on GC (RE note vgdd2-engine-triggers) | BT10/010, BT10/011, BT10/015 |
| 1 | 62 | 200 | placed on VC |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/009, BT10/036, BT10/068 |
| 35 | 47 | 195 | delayed / given: end of that turn |  | exe: dispatcher case 0x1402d6672: no subject check | BT11/056, BT11/061, BT11/066 |
| 30 | 44 | 43 | an attack this unit boosted hits a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/026, BT10/031, BT10/032 |
| 7 | 44 | 194 | this unit boosts |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/047, BT10/056, BT10/057 |
| 26 | 38 | 35 | this unit intercepts |  | exe: dispatcher case 0x1402d52d6: this unit | TD08/007, TD09/007, TD10/008 |
| 123 | 28 | 29 | end of the battle this unit attacked a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/018, BT11/S12, BT12/019 |
| 269 | 22 | 15 | this unit's drive check reveals |  | exe: dispatcher case 0x1402d5667: the attacker, your card (this one too) | BT11/003, BT11/014, BT11/S03 |
| 54 | 19 | 42 | this unit is boosted by |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/008, BT10/019, BT10/061 |
| 119 | 17 | 2 | your other unit is placed on VC (exe: dispatcher sub_1402d7b10) |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT10/043, BT10/053, BT10/062 |
| 283 | 16 | 20 | placed on GC from hand |  | exe: dispatcher case 0x1402d52d6: this unit | TD13/012, EB10/007B, EB10/S07B |
| 288 | 16 | 9 | returned to hand from RC |  | exe: dispatcher case 0x1402d52d6: this unit | EB10/013B, EB10/014B, EB10/019B |
| 24 | 14 | 86 | this unit's attack hits |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/014, BT11/019, BT12/013 |
| 328 | 13 | 1 | your opponent's rear-guard is put into the drop zone by your card's effect |  | exe: dispatcher case 0x1402d5652: the source is your card | BT10/007, BT10/035, BT10/S07 |
| 41 | 12 | 24 | this unit boosts a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | TD08/012, TD09/012, TD10/012 |
| 256 | 12 | 1 | your other unit is placed on RC from the deck |  | exe: placed from deck (RE note vgdd2-engine-triggers) | BT12/052, BT12/054, BT12/056 |
| 16 | 11 | 164 | delayed: end of that battle |  | exe: dispatcher case 0x1402d6672: no subject check | BT10/019, BT10/100, BT10/101 |
| 58 | 9 | 53 | beginning of your main phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT10/034, BT11/022, BT15/000 |
| 11 | 9 | 239 | end of the battle this unit attacked |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/005, BT11/S05, BT12/001 |
| 176 | 8 | 2 | your rear-guard attacks |  | exe: your RG attacks (incl. this unit) (RE note vgdd2-engine-triggers) | BT10/019, BT13/008, BT13/018 |
| 210 | 8 | 18 | placed on RC from the deck |  | exe: placed on RC from your deck (prev position deck) (RE note vgdd2-engine-triggers) | BT10/025, BT10/054, BT12/024 |
| 483 | 8 | 0 | mod engine: this unit performed Legion |  | hook: legion.c:LEGION_EV_LEGIONED | TD14/001, TD16/001, BT16/008 |
| 908 | 8 | 0 | mod engine 10.6.95 (legion.c, BT16): your vanguard performed Legion |  | hook: legion.c:LEGION_EV_VG_LEGIONED | BT16/028, BT16/032, BT16/037 |
| 64 | 7 | 4 | another of your units is placed on RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT15/000, BT15/006, BT15/025 |
| 337 | 6 | 3 | this unit's drive check reveals |  | exe: dispatcher case 0x1402d5667: the attacker, your card (this one too) | BT14/043, BT14/055, BT14/067 |
| 294 | 5 | 1 | your vanguard's attack hits a vanguard |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB08/002, EB08/006, EB08/007 |
| 124 | 5 | 1 | your other rear-guard is returned to hand (any effect; FightActReturnHand 0x1400f43ae) |  | exe: dispatcher case 0x1402d5404: your OTHER card | EB10/020B, EB10/025B, EB10/020W |
| 27 | 5 | 19 | during your main phase, an opponent's rear-guard is put into the drop zone |  | exe: dispatcher case 0x1402d5f05: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword ptr [rcx + 0x33e0], 4 | EB09/002, EB09/019, EB09/026 |
| 40 | 5 | 10 | your vanguard's attack hits |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT15/058, BT15/062, BT16/019 |
| 192 | 4 | 1 | this card is put into the drop zone from the soul |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/028, BT11/029, BT14/068 |
| 590 | 4 | 0 | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) |  | hook: bt12_e1.c:B12_EV_LOCKED | BT12/063, BT12/068, BT13/035 |
| 390 | 4 | 13 | during your end phase, this unit from RC to the drop zone |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/019, BT13/042, BT13/S11 |
| 47 | 4 | 52 | put into the drop zone from GC |  | exe: dispatcher case 0x1402d52d6: this unit | TD13/012, BT14/004, BT14/S04 |
| 71 | 4 | 8 | your opponent's rear-guard is retired during your turn (FightActRetreat) |  | exe: dispatcher case 0x1402d5d47: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | BT16/044, BT16/045, BT16/112 |
| 162 | 4 | 2 | your other unit is returned to hand from RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | FC02/023, PR/0116EN, FC02/023W |
| 43 | 3 | 20 | this unit boosts a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/101, BT16/053, BT16/138 |
| 120 | 3 | 4 | another of your units is placed on RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT12/029, BT12/075, BT12/089 |
| 4 | 3 | 70 | placed by riding on a named card |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/031, BT14/021, PR/0143 |
| 21 | 3 | 145 | end of the battle this unit boosted |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/083, BT13/039, BT16/142 |
| 266 | 3 | 11 | beginning of your attack step |  | exe: dispatcher case 0x1402d6672: no subject check | TD12/002, BT13/029, FC02/017 |
| 28 | 3 | 42 | an attack hits in the battle this unit boosted |  | exe: dispatcher case 0x1402d52d6: this unit | EB07/026, BT13/082, EB09/025 |
| 369 | 3 | 1 | during your battle phase, your unit stands |  | exe: your unit stands in your battle phase (RE note vgdd2-engine-triggers) | EB08/013, EB08/024, FC02/015 |
| 242 | 3 | 2 | a locked card is unlocked (mod 0x101: opponent's, their end phase) |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/007, BT13/081, BT13/S07 |
| 70 | 3 | 95 | beginning of your end phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/019, BT13/S11, BT15/012 |
| 395 | 3 | 2 | your unit is placed on RC from the soul, this unit too (exe: sub_1402d7aa0) |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT15/079, BT15/080, PR/0136 |
| 305 | 2 | 3 | close step of the battle your unit attacked |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT10/006, BT10/S06 |
| 110 | 2 | 13 | placed on RC during your battle phase |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/098, BT16/135 |
| 144 | 2 | 28 | retired from RC |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/037, BT11/082 |
| 140 | 2 | 13 | placed on RC from the soul |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/095, EB07/015 |
| 316 | 2 | 1 | your rear-guard's attack hits a vanguard |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB08/002, EB08/S02 |
| 391 | 2 | 5 | a card is put into your damage zone |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT13/009, BT15/016 |
| 342 | 2 | 5 | during your battle phase, this unit becomes {STAND} |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/026, BT13/065 |
| 81 | 2 | 10 | placed on RC from the drop zone |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/037, BT13/085 |
| 9 | 2 | 24 | beginning of your ride phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/048, BT15/034 |
| 907 | 2 | 0 | mod engine: your card is put into the drop zone from your soul (otherev.c) |  | hook: otherev.c:OE_EV_SOUL_DROP | BT14/069, BT14/072 |
| 80 | 2 | 5 | a unit in this unit's column attacks |  | exe: dispatcher case 0x1402d545c: filters, column | EB09/007, EB09/S04 |
| 49 | 2 | 2 | end of the battle this unit attacked a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | BT15/004, BT15/S04 |
| 906 | 2 | 0 | mod engine: another of your units is placed on RC from the soul (otherev.c) |  | hook: otherev.c:OE_EV_OTHER_SOUL_RC | BT15/078, PR/0137 |
| 310 | 2 | 1 | at the beginning of your opponent's ride phase (FightRidePhase 0x1400dd4c4, after 9) |  | exe: dispatcher case 0x1402d6672: no subject check | BT16/009, BT16/S11 |
| 909 | 2 | 0 | mod engine 10.6.95 (delete.c, BT16): your opponent's vanguard is deleted |  | UNVERIFIED **MOD-ONLY** | BT16/050, BT16/120 |
| 298 | 2 | 4 | during your turn, your rear-guard to the drop zone |  | exe: dispatcher case 0x1402d5404: your OTHER card | FC02/026, PR/0140 |
| 401 | 1 | 4 | your unit in this unit's column becomes {STAND}, this unit too (exe case 0x1402d5418) |  | exe: dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | BT10/092 |
| 345 | 1 | 3 | beginning of the guard step: this unit is attacked |  | exe: this unit attacked (guard step) (RE note vgdd2-engine-triggers) | BT12/009 |
| 295 | 1 | 3 | your unit is placed on RC in this unit's column |  | exe: dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this one too) | BT12/021 |
| 591 | 1 | 0 | mod engine: your unit is placed on VC in this unit's column |  | hook: bt12_e1.c:B12_EV_VC_COLUMN | BT12/021 |
| 333 | 1 | 4 | your opponent's unit is retired from GC (exe: sub_1402d7a30) |  | exe: dispatcher case 0x1402d5386: your opponent's card | TD12/001 |
| 230 | 1 | 4 | your grade N unit is placed on VC |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB07/015 |
| 900 | 1 | 0 | mod engine: during your turn, your opponent's card is put into the bind zone (oppbind.c) |  | hook: oppbind.c:OB_EV_OPP_BOUND | BT13/050 |
| 303 | 1 | 2 | your vanguard's drive check reveals |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT13/061 |
| 905 | 1 | 0 | mod engine: another of your units' attack hits a vanguard (otherev.c, 10.6.92) |  | hook: otherev.c:OE_EV_OTHER_HIT | BT14/056 |
| 165 | 1 | 76 | this unit attacks a grade N unit |  | exe: dispatcher case 0x1402d52d6: this unit | BT14/081 |
| 268 | 1 | 3 | this unit's attack hits a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | EB09/004 |
| 100 | 1 | 14 | this vanguard is attacked |  | exe: dispatcher case 0x1402d52d6: this unit | EB09/020 |
| 910 | 1 | 0 | mod engine: your unit is placed on GC from your hand (otherev.c, 10.6.100) |  | hook: otherev.c:OE_EV_HAND_GC | FC02/013 |
| 261 | 1 | 2 | your unit is placed on RC by your card's ability |  | exe: dispatcher case 0x1402d58b6: the source is your card | FC02/027 |
| 281 | 1 | 3 | a card is put into your soul during your main phase |  | exe: dispatcher case 0x1402d5ed3: turn / phase | cmp word ptr [rcx + 0x33d8], ax; cmp dword ptr [rcx + 0x33e0], 4 | PR/0147EN |

## condition

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 5 | 911 | 3167 | a matching card is in the zone | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/001, BT10/003, BT10/004 |
| 7 | 257 | 1025 | number of matching cards compared with count | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/002, BT10/022, BT10/023 |
| 1007 | 56 | 0 | mod engine: this unit has not done Legion yet | known | hook: legion.c | TD14/001, TD14/002, TD16/001 |
| 1006 | 55 | 0 | mod engine: this unit is in Legion (legion.c) | known | hook: legion.c | TD14/002, TD16/003, BT16/001 |
| 1013 | 36 | 0 | mod engine: your vanguard is in Legion | known | hook: legion.c:LEGION_COND_VC_LEGION | TD14/007, TD14/012, TD16/008 |
| 43 | 28 | 34 | (yours - count) <cmp> your opponent's, same query | exe | exe: condition dispatcher 0x1402e37dd: (your count - count) <cmp> the opponent's count of the same query | BT11/005, BT11/012, BT11/S05 |
| 53 | 24 | 55 | your attacks this turn (history 27) <cmp> count | exe | exe: condition dispatcher 0x1402e74e1: history 27 AttackNum of the owner <cmp> count | BT13/008, BT13/018, BT13/040 |
| 1064 | 16 | 0 | mod engine: different card names among the zone's cards <cmp> count (diffnames.c, 10.6.93) | known | hook: diffnames.c:DN_COND | BT15/033, BT15/070, BT15/072 |
| 6 | 12 | 271 | no matching card in the zone | known | exe: condition dispatcher 0x1402e34d9: selector count (0x1402f23a0) <= 0 | BT11/022, BT11/088, EB07/008 |
| 281 | 9 | 3 | no unit of the list stands (empty list: this card stands) | exe | exe: condition dispatcher 0x1402e41d8 -> 0x1402efbf0: no card of the list stands unlocked; empty list -> this card stands | BT11/008, BT11/018, BT11/S08 |
| 10 | 7 | 19 | the highest power in the zone (0 if none) <cmp> count | exe | exe: condition dispatcher 0x1402e3529 -> 0x1402ef7a0: the highest power of the list (0 if empty) <cmp> count | TD12/002, BT13/029, BT13/070 |
| 1065 | 6 | 0 | mod engine 10.6.95 (delete.c): your opponent has a deleted vanguard | known | hook: delete.c:DEL_COND | BT16/009, BT16/046, BT16/048 |
| 1052 | 5 | 0 | mod engine: the revealed card has the declared name | known | hook: declare.c | EB07/004, EB07/014, FC02/005 |
| 210 | 4 | 6 | this ability discarded nothing (no result type 2) | exe | exe: condition dispatcher 0x1402e430f: result list has no 2 (Discard) | BT11/007, BT11/S07, BT16/009 |
| 41 | 4 | 13 | a card in the zone has NOT grade <cmp> count | exe | exe: condition dispatcher 0x1402e36f2 -> 0x1402eeaf0 flag 1: a card of the list whose grade FAILS <cmp> count | BT11/088, BT13/093 |
| 39 | 4 | 20 | a card in the zone has grade <cmp> count | exe | exe: condition dispatcher 0x1402e36c6 -> 0x1402eeaf0: a card of the list with grade <cmp> count | BT11/088, BT13/093 |
| 1050 | 4 | 0 | mod engine: a declaration starts (declare.c) | known | hook: declare.c | EB07/004, EB07/014, FC02/005 |
| 1051 | 4 | 0 | mod engine: the deck is back in order | known | hook: declare.c | EB07/004, EB07/014, FC02/005 |
| 148 | 4 | 31 | this ability's results include Ride (result type 0x18) | exe | UNVERIFIED | BT16/002, BT16/S02, BT16/L03 |
| 1062 | 3 | 0 | mod engine: the unlocked unit can still be reached (unlocktarget.c) | known | hook: unlocktarget.c | BT13/007, BT13/081, BT13/S07 |
| 1060 | 3 | 0 | mod engine: this unit's critical <cmp> count (eb09.c) | known | hook: eb09.c:EB09_COND_CRIT | EB09/003, EB09/S03, PR/0163 |
| 250 | 3 | 4 | your vanguard's attack has not hit this turn | exe | exe: condition dispatcher 0x1402e7351: NOT history 10 SelfVanguardHit >= 1 (your vanguard has not hit this turn) | BT15/008, BT15/S08, FC02/025 |
| 76 | 3 | 70 | this ability's results include a deck search (result type 0xb) | exe | UNVERIFIED | BT16/002, BT16/S02, BT16/L03 |
| 1066 | 3 | 0 | mod engine 10.6.95 (legion.c): you performed Legion this turn | known | hook: legion.c:LEGION_COND_THIS_TURN | BT16/024, BT16/052, FC02/028 |
| 338 | 2 | 2 | this unit has not become {STAND} this turn | inferred | exe: history of the last selected card 0x1402f1190 (RE note vgdd2-engine-conditions) | BT11/005, BT11/S05 |
| 45 | 2 | 84 | this ability called a card (to RC or GC), any earlier step (result type 3) | known | exe: condition dispatcher 0x1402e4387: result list has 3 (Call) | BT12/002, BT12/S02 |
| 1063 | 2 | 0 | mod engine: slot `count` of this player not used in this battle (oncebattle.c, 10.6.91) | known | hook: oncebattle.c:OB_COND_FREE | BT14/004, BT14/S04 |
| 1061 | 2 | 0 | mod engine: your vanguard is {REST} | known | hook: eb09.c:EB09_COND_VC_REST | EB09/002, EB09/S02 |
| 59 | 2 | 3 | this ability retired a unit (result type 8, costs too) | exe | exe: condition dispatcher 0x1402e43f9: result list has 8 (Retreat; retire costs too) | EB09/035, FC02/014 |
| 28 | 2 | 12 | this ability put a card into the deck (result type 0x24) | known | exe: condition dispatcher 0x1402e4331: result list has 0x24 (ReturnDeck) | BT15/014, BT15/S10 |
| 222 | 2 | 23 | you have a vanguard/rear-guard not of clan <count> | inferred | UNVERIFIED | FC02/S03, FC02/S04 |
| 1053 | 1 | 0 | mod engine: the revealed card has not the declared name | known | hook: declare.c | EB07/004 |
| 300 | 1 | 3 | this unit is the boosted attacker and its booster is <<clan count>> | exe | exe: condition dispatcher 0x1402e423e -> 0x1402dfa70: subject == the boosted attacker and the booster's clan == count | BT14/036 |
| 47 | 1 | 2 | the subject is not a boosted attacker (no battle: true) | exe | exe: condition dispatcher 0x1402e38c5 -> 0x1402ebf40: NOT (subject == the boosted attacker); no boosted attacker -> true | EB09/020 |
| 102 | 1 | 10 | you rode by a card's effect this turn (any ability) | exe | exe: condition dispatcher 0x1402e7a6d -> 0x1402e1ed0: history 16 Ride with flag 0x10 (by a card's effect) >= 1 | BT15/012 |
| 11 | 1 | 20 | the battle number <cmp> count | exe | exe: condition dispatcher 0x1402e3550: battle number game+0x6b0+0xd78 <cmp> count | BT15/037 |
| 1002 | 1 | 0 | mod engine: it is phase `subject` (subject_value 1 your turn / 2 opponent's) | known | UNVERIFIED **MOD-ONLY** | FC02/026 |
| 80 | 1 | 27 | this ability put a card into soul | inferred | UNVERIFIED | PR/0117EN |

## condition join

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 77 | 440 |  |  | exe: list evaluator 0x1400aff90 (AND until the first high half 2, then OR) | BT11/008, BT11/018, BT11/088 |
| 2 | 4 | 287 |  |  | exe: list evaluator 0x1400aff90 (AND until the first high half 2, then OR) | BT11/088, BT13/093, FC02/S02 |

## cost

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 471 | 1916 | CB | known | hook: lbt02_e3.c:LB3_COST_CB | BT10/002, BT10/003, BT10/006 |
| 3 | 127 | 411 | discard | known | hook: lbt02_e3.c:LB3_COST_DISCARD | BT10/006, BT10/010, BT10/011 |
| 2 | 125 | 1181 | SB | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 2 SoulBlast | BT10/004, BT10/005, BT10/013 |
| 4 | 110 | 465 | this into soul | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 4 PutSoul | BT10/024, BT10/026, BT10/038 |
| 11 | 70 | 97 | put on the bottom of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xc ReturnDeck (no top flag: bottom) | BT11/022, BT12/002, BT12/S02 |
| 7 | 34 | 323 | retire | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 7 0x140321950 Retreat / Discard | BT11/012, BT11/013, BT11/076 |
| 34 | 28 | 3 | lock N of your rear-guards | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0x18 Lock | BT12/003, BT12/007, BT12/008 |
| 6 | 11 | 98 | {REST} this unit | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 6 Rest | BT12/055, BT12/058, BT13/096 |
| 12 | 8 | 44 | put into the drop zone (top N of the deck / this card) | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xd 0x140321950 Retreat (units on a circle) / Discard | BT12/081, TD12/011, TD12/012 |
| 5 | 6 | 32 | reveal (this card / a matching card from hand) | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 5 Reveal | EB09/002, EB09/006, EB09/S02 |
| 10 | 3 | 4 | put on the top of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xb ReturnDeck with the top flag 0x800 | BT14/042, BT15/013, BT15/S09 |
| 9 | 2 | 142 | bind | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 9 Bind | BT12/004, BT12/S04 |
| 15 | 2 | 15 | put a card from hand into the damage zone | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xe PutDamageZone | BT13/022, FC02/008 |
| 20 | 1 | 5 | this card / unit on top of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0x11 ReturnDeck with reveal 0x10 (top flag NOT set) | EB09/014 |
| 39 | 1 | 8 | put the named units into the soul | inferred | UNVERIFIED | FC02/S01 |

## zone high

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x21 | 1363 | 5740 | this unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/001, BT10/002, BT10/003 |
| 0x1b | 975 | 5643 | select 0 of the step | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x2 | 724 | 3044 | vanguard | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/004, BT10/008 |
| 0x3 | 408 | 1489 | rear-guards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/004, BT10/007 |
| 0x0 | 378 | 2677 | no cards (a choice select) | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): no zone added (nothing) | BT10/002, BT10/004, BT10/009 |
| 0x1 | 346 | 761 | units (VC + RC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
| 0x23 | 233 | 1150 | this card | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x21 | BT10/024, BT10/026, BT10/032 |
| 0x4 | 196 | 981 | hand | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/006, BT10/010, BT10/011 |
| 0x5 | 156 | 374 | deck | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/009, BT10/018 |
| 0x8 | 145 | 737 | soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/013, BT10/026, BT10/030 |
| 0x19 | 132 | 871 | top N of the deck | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): deck, top N = resolve_number(selector +0x20) | BT10/003, BT10/012, BT10/033 |
| 0x1a | 129 | 1027 | looked-at cards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/003, BT10/012, BT10/033 |
| 0x6 | 129 | 769 | drop | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/016, BT13/017, BT13/036 |
| 0x7 | 99 | 427 | damage zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/016, BT10/054, TD09/001 |
| 0x2b | 58 | 55 | the boosted unit | inferred | exe: target_collect 0x1400b2790 case 0x1400b34de (history / ability list zone) | BT10/047, BT10/056, BT10/057 |
| 0x1e | 47 | 380 | the cards this ability revealed | known | exe: target_collect 0x1400b2790 case 0x1400b3438 (history / ability list zone) | BT11/022, BT11/088, EB07/004 |
| 0x25 | 30 | 102 | your units being attacked | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x1e | BT10/010, BT10/011, BT10/015 |
| 0xe | 26 | 258 | all your rear-guards (effect target) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): same as 0x3 (RC) | BT10/005, BT10/S05, BT11/004 |
| 0x29 | 22 | 51 | VC + RC | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/045, BT10/064, BT10/089 |
| 0x6b | 17 | 55 | the unit(s) this ability called | inferred | exe: target_collect 0x1400b2790 case 0x1400b2e39 (history / ability list zone) | TD10/001, BT12/041, BT12/093 |
| 0x1f | 13 | 188 | units this ability called | known | exe: target_collect 0x1400b2790 case 0x1400b3478 (history / ability list zone) | BT12/008, BT12/S08, BT13/017 |
| 0xc | 11 | 335 | all your units (effect target) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): same as 0x1 (units) | BT11/002, BT11/010, BT11/S02 |
| 0x2e | 10 | 90 | the event card | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/092, BT11/003, BT11/S03 |
| 0x4b | 10 | 15 | cards this ability bound | known | exe: target_collect 0x1400b2790 case 0x1400b2ba9 (history / ability list zone) | EB07/009, BT13/002, BT13/010 |
| 0x26 | 9 | 439 | you (player-level grant) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x25 | BT11/007, BT11/S07, EB09/001 |
| 0x1c | 8 | 88 | select 1 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT14/019, BT15/003, BT15/081 |
| 0x20 | 7 | 84 | the attacking unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/019, EB09/007, EB09/020 |
| 0x86 | 6 | 14 | that unit, chosen by the ability that made this one | inferred | exe: target_collect 0x1400b2790 case 0x1400b44a4 (history / ability list zone) | BT13/020, BT13/041, BT13/101 |
| 0x5f | 5 | 1 | guardians (GC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | TD12/001, TD13/012, BT14/004 |
| 0x63 | 5 | 4 | all of a player's vanguards and rear-guards | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): VC + RC | BT15/018, BT15/019, BT15/042 |
| 0x3f | 4 | 124 | the cards action 174 remembered (D-SS09/001) | exe | exe: target_collect 0x1400b2790 case 0x1400b371e (history / ability list zone) | BT13/007, BT13/081, BT13/S07 |
| 0x3b | 4 | 50 | the unit this ability rode (action 132 / 167) | inferred | UNVERIFIED | BT16/002, BT16/S02, BT16/L03 |
| 0x9 | 3 | 205 | bind zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/010, BT13/025, PR/0162 |
| 0x30 | 2 | 77 | drop zone or soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/013, BT15/S09 |
| 0x79 | 1 | 5 | that (boosted) unit, delayed | inferred | exe: target_collect 0x1400b2790 case 0x1400b3f86 (history / ability list zone) | BT10/101 |
| 0x1d | 1 | 45 | select 2 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/081 |

## zone low

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x1 | 1961 | 9990 | yours | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x95 | 185 | 13 | not the same clan as this card (Lord) | inferred | exe: zone_low_qualifiers 0x1400b5f50: q+0x63d (query_flag_checks 0x14011e779: Lord, the owner's units of another clan) | BT10/001, BT10/003, BT10/004 |
| 0xe | 162 | 847 | opponent's | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/034, BT10/036, BT10/037 |
| 0x9 | 80 | 1528 | grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/009, BT10/067, BT10/S09 |
| 0x6 | 78 | 223 | other than this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/022, BT10/023, BT10/024 |
| 0x11 | 68 | 450 | opponent's + grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/038, BT11/004, BT11/S04 |
| 0x3 | 48 | 324 | face down | known | exe: zone_low_qualifiers 0x1400b5f50: q+0x603 face down | BT10/054, BT11/077, BT11/084 |
| 0xf | 37 | 56 | opponent's front row | known | hook: dzbt11_e2.c:B11E2_ZONE_ENERGY | BT10/005, BT10/036, BT10/095 |
| 0x7 | 31 | 205 | front row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/008, BT10/S08, BT11/008 |
| 0x1f | 27 | 14 | the same name as the LAST card chosen in select 0 | exe | exe: zone_low_qualifiers 0x1400b5f50: 0x1400b60ac: same name as select 0's chosen card | EB10/001B, EB10/004B, EB10/005B |
| 0x2 | 26 | 105 | face up | known | exe: zone_low_qualifiers 0x1400b5f50: q+0x602 face up | BT11/002, BT11/025, BT11/026 |
| 0x18 | 19 | 29 | opponent's (the opponent chooses) | known | exe: zone_low_qualifiers 0x1400b5f50: no query change (chooser 1 decides) | BT10/007, BT10/S07, BT12/003 |
| 0x65 | 17 | 2 | opponent's locked cards (exe 0x1400b7d59) | known | exe: 0x1400b7d59 (the opponent's cards with the lock bit, card +0x5C bit 10) | BT12/005, BT12/033, BT12/065 |
| 0xb | 14 | 78 | your other units in this unit's column | known | exe: 0x1400b5fc6 (q+0x61f same column + q+0x61d other than this card) | BT10/092, BT16/010, BT16/011 |
| 0x64 | 13 | 4 | your locked cards on the field (q+0x633, 0x1400b7d49) | exe | exe: 0x1400b7d49 (your cards with the lock bit) | BT14/003, BT14/S03, BT15/003 |
| 0x93 | 12 | 2 | the opponent's unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (the opponent's unit in the current battle) | BT13/008, BT13/018, BT13/020 |
| 0x55 | 9 | 87 | the same name as this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/018, BT11/018, BT11/S12 |
| 0x10 | 4 | 13 | opponent's back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | TD11/001, BT12/005, BT12/S05 |
| 0xa | 4 | 81 | same column | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB08/002, EB08/005, EB08/S02 |
| 0x4 | 3 | 5 | {REST} | known | exe: 0x1400b5fba (q+0x5ff rested; retail DZ-BT05/091 '{REST} cards') | BT11/093, BT11/096, BT11/098 |
| 0x2c | 3 | 62 | your unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (your unit in the current battle, global list) | BT14/004, BT14/063, BT14/S04 |
| 0xfd | 2 | 0 |  |  | hook: dzbt11_e5.c:E5_ZONE_FIXED_TOTAL | BT15/007, BT15/S07 |
| 0xf6 | 1 | 0 | mod engine: the same name as the FIRST card chosen in select 0, two or more chosen (namesel.c) | known | hook: namesel.c:NS_ZONE_FIRST_CHOSEN | BT14/019 |
| 0x8 | 1 | 45 | back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB06/010 |

## filter

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 16 | 892 | 1015 | clan (only) | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
| 2 | 484 | 3009 | name part | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/002, BT10/003, BT10/006 |
| 1 | 437 | 1389 | same name as card id | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/013, BT10/026, BT10/030 |
| 8 | 49 | 197 | has keyword | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/045, BT10/047, BT10/050 |
| 22 | 35 | 89 | grade == | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/043, BT10/053, BT10/062 |
| 10 | 23 | 353 | unit / order card | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT11/060, BT11/068, EB10/003B |
| 3 | 13 | 77 | different name | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/033, BT10/067, BT11/042 |
| 18 | 9 | 116 | grade >= | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT11/057, BT11/058, BT11/070 |
| 15 | 8 | 9 | without the name part | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT13/003, BT13/004, BT13/S03 |
| 19 | 6 | 71 | grade <= | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT14/030, EB09/002, EB09/S02 |
| 4 | 3 | 272 | normal / trigger / token unit | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/101, EB09/007, EB09/S04 |
| 130 | 1 | 0 | mod engine: not the attacker or its booster | known | hook: bt12_e1.c:B12_FILTER_NOT_BATTLING | BT12/009 |

## number mode

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x1 | 628 | 3915 | choose N (chooser 256: up to N) | known | exe: select number 0x140311530 (RE note vgdd2-engine-selectors) | BT10/001, BT10/004, BT10/007 |
| 0x2 | 258 | 1225 | choose and call to a circle | known | exe: select_kind_setup 0x140311a50 case 1: request kind 0x10 (choose and call) | BT10/002, BT10/003, BT10/009 |
| 0x5 | 35 | 122 | all of them | known | exe: select_kind_setup 0x140311a50 case 4: kind 0xf + flag 0x296 (all of them) | BT12/012, BT12/092, BT12/097 |
| 0xc | 12 | 99 | ride from a zone | known | exe: select_kind_setup 0x140311a50 case 11: kind 0xf, the same as mode 1 (a plain choose; select_number has no case for it) | BT10/085, BT12/001, BT12/S01 |
| 0x29 | 4 | 1 | N at random | known | exe: select_kind_setup 0x140311a50 case 40: kind 0xf + flags 0x299 / 0x2a5 (at random) | EB07/009, BT13/053, FC02/012 |
| 0x7 | 2 | 20 | choose one of your open RCs | known | exe: select_kind_setup 0x140311a50 case 6: kind 0x15 (a circle) | BT14/037, BT14/090 |
| 0x22 | 2 | 3 | call up to N with a grade sum limit | inferred | hook: dzbt11_e5.c:E5_MODE_TOTAL | BT15/007, BT15/S07 |
| 0x4 | 1 | 207 | choice between options | known | exe: select_kind_setup 0x140311a50 case 3: kind 0x12 + 0x282 (choice between options) | EB07/034 |

## place

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 66 | 121 |  |  | exe: select place codes 0x1400b8690 (RE note vgdd2-engine-selectors) | BT10/003, BT10/012, BT10/018 |
| 3 | 3 | 19 |  |  | exe: select place codes 0x1400b8690 (RE note vgdd2-engine-selectors) | BT12/010, BT15/023, FC02/006 |

## chooser

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 256 | 457 | 2009 |  |  | UNVERIFIED | BT10/002, BT10/003, BT10/004 |
| 1 | 20 | 81 |  |  | UNVERIFIED | BT10/007, BT10/S07, BT12/003 |
| 257 | 8 | 11 |  |  | UNVERIFIED | BT11/007, BT11/060, BT11/068 |

## action

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 928 | 3714 | power | known | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT10/001, BT10/002, BT10/004 |
| 4 | 251 | 1248 | call to RC | known | exe: effect dispatcher 0x1402f5140 case 0x1402f51b7: builds FightActCall | BT10/002, BT10/003, BT10/009 |
| 12 | 211 | 1045 | shuffle | known | exe: effect dispatcher 0x1402f5140 case 0x1402f52af: builds FightActShuffle | BT10/002, BT10/009, BT10/018 |
| 52 | 185 | 59 | cannot attack (Lord) | inferred | exe: effect dispatcher case 0x1402f60dc: status 24 CannotAttack (action -> status table 0x140802920) | BT10/001, BT10/003, BT10/004 |
| 5 | 123 | 1121 | draw | known | exe: effect dispatcher 0x1402f5140 case 0x1402f51e5: builds FightActDraw | BT10/004, BT10/013, BT10/014 |
| 15 | 104 | 451 | retire | known | exe: effect dispatcher 0x1402f5140 case 0x1402f53ff: builds FightActRetreat | BT10/005, BT10/007, BT10/034 |
| 382 | 89 | 4 | CONT: this card is also a <<clan amount>> | known | exe: effect dispatcher case 0x1402f60dc: status 209 TreatAlsoSpecifyClan (action -> status table 0x140802920) | BT12/003, BT12/007, BT12/008 |
| 9 | 83 | 716 | look at the top N | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5256: builds FightActLook | BT10/003, BT10/012, BT10/033 |
| 3 | 81 | 247 | critical | known | exe: effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | BT10/001, BT10/002, BT10/006 |
| 88 | 60 | 264 | give an AUTO/ACT (hidden row) | known | exe: effect dispatcher case 0x1402f60dc: status 47 AppendAutoAbility (action -> status table 0x140802920) | BT10/004, BT10/008, BT10/019 |
| 442 | 59 | 0 | mod engine: record the Legion | known | hook: legion.c | TD14/001, TD14/002, TD16/001 |
| 441 | 59 | 0 | mod engine: Legion mate (legion.c) | known | hook: legion.c | TD14/001, TD14/002, TD16/001 |
| 28 | 58 | 169 | return to hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54c3: builds FightActReturnHand | EB08/025, BT13/035, EB10/001B |
| 17 | 57 | 442 | {STAND} | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5413: builds FightActStand | BT10/006, BT10/008, BT10/092 |
| 41 | 55 | 312 | bottom of deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5570: builds FightActReturnDeck | BT10/003, BT10/012, BT10/019 |
| 7 | 50 | 353 | Soul Charge | known | exe: effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | BT10/004, BT10/016, BT10/029 |
| 128 | 49 | 29 | turn a damage card face up | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f568f: builds FightActFaceChange | BT10/016, BT10/054, BT11/077 |
| 65 | 47 | 188 | delayed: end of that turn | known | exe: effect dispatcher case 0x1402f60dc: status 35 AppendThatTurnEndAutoAbility (action -> status table 0x140802920) | BT11/056, BT11/061, BT11/066 |
| 2 | 44 | 547 | shield | known | exe: effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | TD08/007, TD09/007, TD10/008 |
| 11 | 41 | 516 | reveal and put into hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5298: builds FightActAppendHand | BT10/033, BT11/042, BT11/058 |
| 13 | 30 | 97 | cannot be hit until end of battle | known | exe: effect dispatcher case 0x1402f60dc: status 7 CannotHit (action -> status table 0x140802920) | BT10/010, BT10/011, BT10/015 |
| 19 | 30 | 166 | status 13 GetBoost: the targets get Boost (CONT or until the duration ends) | exe | exe: effect dispatcher case 0x1402f60dc: status 13 GetBoost (action -> status table 0x140802920) | BT12/003, BT12/007, BT12/008 |
| 70 | 30 | 60 | status 38 GetIntercept: the targets get Intercept | exe | exe: effect dispatcher case 0x1402f60dc: status 38 GetIntercept (action -> status table 0x140802920) | BT12/003, BT12/007, BT12/008 |
| 10 | 29 | 452 | put into hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5281: builds FightActAppendHand | BT11/001, BT11/S01, EB07/001 |
| 242 | 29 | 13 | lock | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5d36: builds FightActLock | TD11/001, TD11/005, BT12/005 |
| 8 | 24 | 208 | reveal | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5242: builds FightActReveal | BT11/022, BT11/088, EB07/004 |
| 27 | 22 | 273 | discard | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54af: builds FightActDiscard | BT11/007, BT11/S07, BT13/002 |
| 137 | 21 | 35 | top of deck into damage | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f56bd: builds FightActPutDamageZone | BT11/001, BT11/022, BT11/025 |
| 22 | 20 | 480 | put into soul | known | exe: effect dispatcher 0x1402f5140 case 0x1402f543b: builds FightActPutSoul | BT10/013, BT10/S10, BT12/041 |
| 132 | 19 | 103 | ride (stand) | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5f2c: builds FightActRide | BT10/067, BT10/085, BT11/090 |
| 105 | 16 | 70 | return to the deck | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5516: builds FightActReturnDeck | BT11/056, BT11/061, BT11/066 |
| 136 | 16 | 33 | call the matching revealed cards to GC at {REST} | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f56a6: builds FightActCallGuardian | EB10/007B, EB10/S07B, EB10/007W |
| 39 | 12 | 114 | top of deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54eb: builds FightActReturnDeck | EB07/001, EB07/006, EB07/022 |
| 146 | 12 | 18 | cannot {STAND} during the next stand phase | known | exe: effect dispatcher case 0x1402f60dc: status 69 CannotStandInStandPhase (action -> status table 0x140802920) | BT15/018, BT15/019, BT15/095 |
| 25 | 11 | 164 | delayed: end of that battle | known | exe: effect dispatcher case 0x1402f60dc: status 15 AppendThatBattleEndAutoAbility (action -> status table 0x140802920) | BT10/019, BT10/100, BT10/101 |
| 174 | 11 | 64 | remember the targets for a later select on zone 0x3F (engine 10.6.94: every unit an unlock noted) | exe | exe: effect dispatcher case 0x1402f59f3 | BT13/007, BT13/081, BT13/S07 |
| 29 | 9 | 40 | call as {REST} to separate RCs | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f51ce: builds FightActCall | BT12/012, BT12/022, BT14/041 |
| 247 | 9 | 9 | unlock | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5e73: builds FightActUnlock | BT14/003, BT14/S03, PR/0126EN |
| 56 | 7 | 10 | CONT: power per matching rear-guard | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT10/003, BT10/S03, BT15/003 |
| 20 | 7 | 33 | put into the drop zone | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5427: builds FightActRetreat, FightActPutDrop | BT11/003, BT11/S03, BT13/001 |
| 18 | 6 | 201 | give a CONT (hidden row) | known | exe: effect dispatcher case 0x1402f60dc: status 11 AppendContAbility (action -> status table 0x140802920) | BT12/015, BT12/S09, BT16/005 |
| 243 | 6 | 20 | bind face down | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5d1f: builds FightActBind | EB07/009, BT13/002, BT13/053 |
| 94 | 5 | 6 | {REST} | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5647: builds FightActRest | BT11/022, BT15/018, BT15/019 |
| 288 | 5 | 4 | CONT: power per same-clan card in soul | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT12/007, BT12/015, BT12/S07 |
| 49 | 5 | 119 | bind the top N of the deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f55c6: builds FightActBind | BT12/029, BT13/010, BT13/024 |
| 203 | 5 | 11 | status 103 ChangeBasePower: the original power becomes N | exe | exe: effect dispatcher case 0x1402f60dc: status 103 ChangeBasePower (action -> status table 0x140802920) | BT16/008, BT16/009, BT16/113 |
| 197 | 5 | 23 | status LostContAbility: the unit's CONT abilities do not apply (from an effect) | exe | exe: effect dispatcher case 0x1402f60dc: status 99 LostContAbility (action -> status table 0x140802920) | BT16/008, BT16/009, BT16/113 |
| 300 | 5 | 24 | status LostAutoAbility: the unit's AUTO abilities do not trigger | exe | exe: effect dispatcher case 0x1402f60dc: status 163 LostAutoAbility (action -> status table 0x140802920) | BT16/008, BT16/009, BT16/113 |
| 905 | 5 | 0 | mod engine 10.6.95 (delete.c): the targets are deleted until their owner's turn ends + event 909 | known | hook: delete.c:DEL_ACTION | BT16/008, BT16/009, BT16/113 |
| 71 | 4 | 42 | cannot intercept | inferred | exe: effect dispatcher case 0x1402f60dc: status 39 CannotIntercept (action -> status table 0x140802920) | BT11/010, BT12/058, BT14/077 |
| 520 | 4 | 0 | mod engine: declare the chosen card's name | known | hook: declare.c:DECLARE_ACTION | EB07/004, EB07/014, FC02/005 |
| 270 | 4 | 9 | CONT: Restraint (cannot attack) | known | exe: effect dispatcher case 0x1402f60dc: status 138 Restraint (action -> status table 0x140802920) | EB07/008, EB08/010, EB09/019 |
| 271 | 4 | 8 | loses Restraint | known | exe: effect dispatcher case 0x1402f60dc: status 139 LostRestraint (action -> status table 0x140802920) | EB07/008, EB08/010, EB09/019 |
| 58 | 4 | 8 | battles every front row unit | inferred | exe: effect dispatcher case 0x1402f60dc: status 28 AllBattleFrontUnit (action -> status table 0x140802920) | BT16/005, BT16/006, BT16/S07 |
| 23 | 3 | 222 | drive +N | inferred | exe: effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | BT11/003, BT11/S03, FC02/003 |
| 319 | 3 | 5 | the top card face down into the damage zone | known | exe: effect dispatcher 0x1402f5140 case 0x1402f56d4: builds FightActPutDamageZone | BT11/049, BT13/009, BT15/009 |
| 74 | 3 | 9 | player status CannotCallGuardianGradeGE: no guardians of grade >= amount from hand | exe | exe: effect dispatcher case 0x1402f60dc: status 42 CannotCallGuardianGradeGE (action -> status table 0x140802920) | BT16/003, BT16/S04, FC02/019 |
| 73 | 2 | 3 | your opponent cannot call to GC from hand this battle | inferred | exe: effect dispatcher case 0x1402f60dc: status 41 CannotCallGuardian (action -> status table 0x140802920) | BT11/007, BT11/S07 |
| 530 | 2 | 0 | mod engine: repeat from step `amount` (bt12_e1.c) | known | hook: bt12_e1.c:B12_ACT_REPEAT | BT12/002, BT12/S02 |
| 257 | 2 | 1 | power per matching card in your bind zone | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT12/004, BT12/S04 |
| 440 | 2 | 0 | mod engine: nullify 'cannot be hit' | known | hook: vgdd2_engine.c (nullifies 'cannot be hit') | TD12/001, PR/0163 |
| 313 | 2 | 7 | loses Twin Drive!! | known | exe: effect dispatcher case 0x1402f60dc: status 169 LostTwinDrive (action -> status table 0x140802920) | EB08/005, EB09/004 |
| 167 | 2 | 44 | ride as rest | known | exe: effect dispatcher 0x1402f5140 case 0x1402f58a7: builds FightActRide | BT13/029, PR/0115EN |
| 138 | 2 | 5 | exchange the positions of two rear-guards | inferred | exe: effect dispatcher case 0x1402f56eb | BT13/039, BT16/142 |
| 904 | 2 | 0 | mod engine: this player used slot `amount` in this battle (oncebattle.c, 10.6.91) | known | hook: oncebattle.c:OB_ACTION_MARK | BT14/004, BT14/S04 |
| 334 | 2 | 3 | CONT: power per your open RC | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT14/008, BT14/S08 |
| 80 | 2 | 9 | CONT: power per opponent's open RC | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT14/008, BT14/S08 |
| 75 | 2 | 16 | move to the chosen open RC | known | exe: effect dispatcher 0x1402f5140 case 0x1402f55f4: builds FightActMove | BT14/037, BT14/090 |
| 281 | 2 | 2 | CONT: no grade 0 to GC during this unit's battle | inferred | exe: effect dispatcher case 0x1402f60dc: status 150 CannotNormalCallGuardianGradeEqual (action -> status table 0x140802920) | EB09/001, EB09/S01 |
| 26 | 2 | 17 | deal N damage to the chosen vanguard | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5463: per target card+0x28 += the per-x amount (0x140114b70, the pending damage the damage step deals) = deal N damage | BT15/002, BT15/S02 |
| 292 | 2 | 10 | player status CannotNormalRide: no ride in the ride phase | exe | exe: effect dispatcher case 0x1402f60dc: status 158 CannotNormalRide (action -> status table 0x140802920) | BT16/009, BT16/S11 |
| 31 | 1 | 10 | heal | inferred | hook: dzbt11_e3.c:B3_ACT_HEAL | BT11/025 |
| 315 | 1 | 2 | CONT: power per your other unit with this card's name on VC / RC (exe status Power; retail BT04/079) | known | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT11/102 |
| 901 | 1 | 0 | mod engine: you win the game (winaction.c) | known | hook: winaction.c:WIN_ACTION | BT15/000 |
| 900 | 1 | 0 | mod engine: opponent's locked cards stay locked (nounlock.c, 560 until 10.6.89) | known | hook: nounlock.c:NOUNLOCK_ACTION | BT15/000 |
| 902 | 1 | 0 | mod engine: put on RC, not called (facedown.c) | known | hook: facedown.c:FACEDOWN_ACTION | BT15/031 |
| 903 | 1 | 0 | mod engine: the unit being attacked changes (redirect.c) | known | hook: redirect.c:RD_ACTION | BT15/032 |
| 55 | 1 | 2 | status Power: + amount2 per `amount` cards (you: rc; per_x plain case, vgsim.exe_perx) | exe | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT16/013 |
| 182 | 1 | 15 | FightActExchange: the target and this unit (or the two targets) exchange circles | exe | exe: effect dispatcher 0x1402f5140 case 0x1402f5aee: builds FightActExchange | BT16/056 |
| 107 | 1 | 3 | status Power: + amount2 per `amount` cards (you: units; per_x plain case, vgsim.exe_perx) | exe | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT16/063 |
| 45 | 1 | 10 | status Power: + amount2 per `amount` cards in your soul (per_x query zone 9) | exe | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | PR/0119EN |
| 296 | 1 | 3 | status Power: + amount2 per `amount` cards with name part 0x72 in your soul (per_x 0x1402f71ca) | exe | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | FC02/S06 |
| 268 | 1 | 3 | CONT: your units cannot boost this unit | known | exe: effect dispatcher case 0x1402f60dc: status 137 SelfUnitCannotBoostThisUnit (action -> status table 0x140802920) | PR/0144 |

## duration

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 2 | 564 | 1678 | until end of that battle | known | UNVERIFIED | BT10/001, BT10/002, BT10/008 |
| 1 | 451 | 2831 | until end of turn | known | UNVERIFIED | BT10/001, BT10/004, BT10/005 |
| 524288 | 98 | 685 | during your turn (CONT) | inferred | exe: duration_active 0x1403186c0 case 8: owner is the turn player and the phase is not the end phase | BT10/003, BT10/065, BT10/070 |
| 4 | 32 | 87 | until end of the opponent's next turn | known | UNVERIFIED | BT15/018, BT15/019, BT15/095 |
| 65536 | 2 | 28 | during the battle this unit attacks (CONT) | known | exe: duration_active case 1 -> 0x140319fe0: this card is the battle's attacker | EB09/001, EB09/S01 |
| 6 | 2 | 9 | during that ride phase (only ride-phase rows: ends with the turn here) | inferred | UNVERIFIED | BT16/009, BT16/S11 |

## circle

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 895 | 2072 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 2 | 681 | 3561 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/012, BT10/014, BT10/016 |
| 7 | 9 | 55 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/081, TD12/011, TD12/012 |
| 6 | 4 | 68 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | EB09/002, EB09/S02 |
| 10 | 1 | 38 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/097 |
| 19 | 1 | 3 |  |  | exe: circle_check 0x140312ca0 case 19: the card's place == 0xc (damage zone; BT13/009, BT09/076) | BT13/009 |
| 9 | 1 | 144 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | FC02/022 |

## Mod-only field combinations (the code is retail, this combination is not)

| Dimension | Code | Combination | Mod uses |
|---|---|---|---:|
| action | 136 | target high = 30 | 15 |
| condition | 7 | zone = 0x10065 | 12 |
| condition | 7 | zone = 0x1000b | 12 |
| zone low | 0x64 | grade field set = False | 11 |
| condition | 5 | zone = 0x20093 | 8 |
| condition | 7 | zone = 0x10006 | 8 |
| condition | 7 | zone = 0x10007 | 6 |
| filter | 1 | trigger filter join = 2 | 6 |
| action | 197 | target high = 2 | 5 |
| action | 300 | target high = 2 | 5 |
| condition | 281 | zone = 0x10007 | 4 |
| condition | 7 | zone = 0x3000f | 4 |
| condition | 7 | zone = 0x30004 | 3 |
| event | 242 | event hi = 257 | 3 |
| action | 174 | target high = 46 | 3 |
| action | 382 | target high = 3 | 3 |
| condition | 43 | zone = 0x10001 | 3 |
| action | 41 | target high = 32 | 2 |
| action | 20 | target high = 46 | 2 |
| cost | 9 | zone high = 25 | 2 |
| action | 88 | target high = 95 | 2 |
| condition | 7 | zone = 0x6b0000 | 2 |
| cost | 6 | zone high = 2 | 2 |
| action | 39 | target high = 28 | 2 |
| condition | 7 | zone = 0x10064 | 2 |
| cost | 10 | zone high = 48 | 2 |
| action | 94 | target high = 14 | 2 |
| action | 94 | target high = 41 | 2 |
| action | 146 | target high = 41 | 2 |
| action | 41 | target high = 43 | 2 |
| condition | 5 | zone = 0x2e000b | 1 |
| cost | 11 | zone high = 7 | 1 |
| action | 94 | target high = 33 | 1 |
| condition | 7 | zone = 0x1000e | 1 |
| event | 333 | event hi = 258 | 1 |
| condition | 5 | zone = 0x2e0006 | 1 |
| event | 165 | event hi = 5 | 1 |
| condition | 7 | zone = 0x1001f | 1 |
| condition | 5 | zone = 0x290001 | 1 |
| action | 174 | target high = 25 | 1 |
| action | 242 | target high = 31 | 1 |
| condition | 7 | zone = 0x1000a | 1 |
| action | 1 | target high = 28 | 1 |
| action | 137 | target high = 33 | 1 |
| action | 146 | target high = 2 | 1 |
| condition | 5 | zone = 0x2e0000 | 1 |
| action | 17 | target high = 2 | 1 |
| action | 242 | target high = 28 | 1 |

## Card specs marked GUESS / APPROX (sets/*/_data/coverage.md)

55 abilities. Not proven in game until checked.

| Card | # | Note |
|---|---:|---|
| BT14/056 | 0 | GUESS to test: 'hits a vanguard' checked as 'the opponent's vanguard is being attacked' |
| BT15/028 | 1 | APPROX: the found card passes through the hand (step 1, gated on a card chosen in step 0 by kind 5 on 0x1b0000 since 0.1.18, puts a Blaster Blade Liberator from the hand on top) |
| BT16/001 | 1 | APPROX: counts your rear-guards (56's per_x zone 3), not 'other units' (the Legion mate on VC is not counted) |
| BT16/003 | 1 | APPROX: 'your unit placed on RC from your deck' is event 256 (your OTHER unit): this card is on VC anyway |
| BT16/006 | 1 | APPROX: 'choose four of your opponent's units, battle all of them' is the game's 'battles all front row units' (action 18 amount 3); no game act battles chosen units |
| BT16/008 | 1 | APPROX: the deleted vanguard is not turned face down (no game act shows a vanguard face down) and keeps its ACT abilities (no action gives status 171 DisableAllAbility); engine numbers 905 / 1065 / 90 |
| BT16/009 | 0 | APPROX: the deleted vanguard is not turned face down (no game act shows a vanguard face down) and keeps its ACT abilities (no action gives status 171 DisableAllAbility); engine numbers 905 / 1065 / 90 |
| BT16/010 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| BT16/011 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| BT16/013 | 0 | APPROX: counts your other rear-guards with Seeker (55's per_x zone 3), not your vanguard / mate |
| BT16/015 | 1 | APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway) |
| BT16/016 | 1 | APPROX: 'look at five' uses EB02/015#0's look + select (the deck is shuffled after) |
| BT16/021 | 1 | APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway) |
| BT16/025 | 1 | APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway) |
| BT16/033 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| BT16/044 | 0 | APPROX: 'put into the drop zone' is the game's 'retired' event (71) |
| BT16/053 | 0 | APPROX: 'a grade 1 or greater rear-guard' is any rear-guard (event 43); 0.1.2 used event 21 (any boost) and sent the boosted VANGUARD to the deck in vgsim |
| BT16/056 | 0 | APPROX: the exchange partner keeps BT08/007#1's Aqua Force filter (hidden row #1) |
| BT16/100 | 0 | APPROX: 'a card named X in the same column as this unit' read as 'boosts X' (the boosted unit is the one in this unit's column) |
| BT16/112 | 0 | APPROX: 'in the same column as the RC that card was on' and 'front row' are not filtered |
| BT16/113 | 0 | APPROX: granted until end of turn, not end of that battle (the row only fires at the end of a battle this unit attacked) |
| BT16/138 | 1 | APPROX: 'grade 1 or greater' is not checked (event 43 = any rear-guard) |
| EB10/002B | 0 | APPROX: 'if all the discarded cards have the same name' is not checked (a cost has no same-name filter) |
| EB11/001 | 1 | APPROX: the chosen rear-guard is retired first and the opponent picks the RC for the grade 0 (the text calls over that RC: the same board unless the opponent picks another circle) |
| EB11/001 | 2 | GUESS to test: zone low 0x2E on a cost's zone (the exe lists it as a qualifier of selectors) |
| EB11/004 | 1 | APPROX: every opponent's vanguard (the Legion mate too) instead of one chosen; the game's per-count action 380 (BT08/002#0) counts your own rear-guards, so steps are used |
| EB11/004 | 2 | APPROX: the chosen rear-guard is retired first and the opponent picks the RC for the grade 0 (the text calls over that RC: the same board unless the opponent picks another circle) |
| EB11/005 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| EB11/006 | 0 | GUESS to test: a chooser-1 select on the opponent's drop zone (D-SS09/001 selects from a remembered list, 0x3f); the rear-guard is retired first (the text calls over it) |
| EB11/008 | 1 | APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway) |
| EB11/009 | 0 | APPROX: any of the opponent's rear-guards ('not attacking or boosting' is not filtered); the printed {ACT} is the card's misprint, the row is the AUTO the real card has |
| EB11/014 | 0 | GUESS to test: a chooser-1 select on the opponent's drop zone (D-SS09/001 selects from a remembered list, 0x3f); the rear-guard is retired first (the text calls over it) |
| EB11/024 | 0 | GUESS to test: kind 43 (count comparison with the opponent) on zone 0x10001 (your units) |
| EB12/001 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| EB12/003 | 0 | APPROX: 'up to three' always retires while the opponent has rear-guards (no stopping early) |
| EB12/005 | 1 | APPROX: 'with the same card name as a unit on your VC' is not checked (any card from your soul) |
| EB12/008 | 1 | APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway) |
| EB12/010 | 1 | APPROX: 'with different card names' is not enforced |
| FC02/005 | 0 | APPROX: the declaration picks an Oracle Think Tank card of your deck (EB07's declare.c form) |
| FC02/013 | 0 | GUESS to test: zone 0x2e0000 as a select on the triggering card; action 136 at REST by the game's call |
| FC02/014 | 0 | APPROX: 'three or more retired' is 'any retired' (kind 59 has no count) |
| FC02/021 | 0 | APPROX: 'separate RC' is not enforced (each step calls to any RC) |
| FC02/023 | 0 | GUESS to test: zone low 0x1F after the first card left the field (the name is the chosen card's) |
| PR/0132 | 1 | APPROX: the second step also counts a damage card named like the mate when this unit is not Legion |
| PR/0132 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| PR/0133 | 0 | APPROX: putting this unit into the damage zone is an effect after the cost, not part of the cost |
| PR/0134 | 2 | APPROX: 'a unit on your VC' = either name; with only this unit on VC a rear-guard named like the mate counts too |
| PR/0135 | 0 | APPROX: 'not named Kuzunoha' is not filtered; the remembered rear-guard may be a Kuzunoha |
| PR/0140 | 1 | APPROX: the end phase is not checked (298 is 'during your turn'), and the two drop cards to the deck bottom are left out |
| PR/0148EN | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| PR/0159 | 1 | GUESS to test: zone low 0x1F after the first card left the field (as FC02/023 #0) |
| PR/0159 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| PR/0161 | 2 | APPROX: zone low 0xB lists your other units in this unit's column; a Legion mate on VC is not a separate unit in the game's lists (checked in vgsim only) |
| PR/0163 | 2 | APPROX: 'your legion mate's critical' is this unit's (the game's Legion mate is not a unit with its own critical) |
| PR/0164 | 2 | APPROX: 'a unit with Amon in its card name in your middle column' is the mate (named by id) in this unit's column |

## Totals

exe: 261, hook: 42, UNVERIFIED: 15
