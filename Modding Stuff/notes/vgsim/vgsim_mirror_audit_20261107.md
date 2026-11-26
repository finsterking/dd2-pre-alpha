# vgsim mirror audit, 2026-11-07

Every code and field shape the **vintage mod rows** use, and where vgsim's meaning comes from. `hook` = one of our engine hooks defines it (vgsim applies it from the engine version that has it; installed engine: 10.6.92); `exe` = read from VGDD2.exe (address or RE note); **UNVERIFIED** = from card text / intent only, *not proven in game*. **MOD-ONLY** = no retail row uses the code: nothing shows the game honours it.

## event

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 3 | 136 | 658 | this unit attacks |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/002, BT10/022, BT10/040 |
| 12 | 128 | 285 | this unit attacks a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/001, BT10/004, BT10/008 |
| 2 | 89 | 1050 | placed on RC |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/009, BT10/023, BT10/036 |
| 330 | 74 | 15 | forerunner (same clan rides this) |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/024, BT10/026, BT10/032 |
| 5 | 69 | 347 | rode upon |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/001, BT10/004, BT10/008 |
| 1 | 50 | 200 | placed on VC |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/009, BT10/036, BT10/068 |
| 14 | 45 | 136 | this unit's attack hits a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/012, BT10/016, BT10/029 |
| 35 | 40 | 195 | delayed / given: end of that turn |  | exe: dispatcher case 0x1402d6672: no subject check | BT11/056, BT11/061, BT11/066 |
| 7 | 39 | 194 | this unit boosts |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/047, BT10/056, BT10/057 |
| 30 | 38 | 43 | an attack this unit boosted hits a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/026, BT10/031, BT10/032 |
| 6 | 25 | 261 | placed on GC |  | exe: put on GC (RE note vgdd2-engine-triggers) | BT10/010, BT10/011, BT10/015 |
| 54 | 19 | 42 | this unit is boosted by |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/008, BT10/019, BT10/061 |
| 119 | 17 | 2 | your other unit is placed on VC (exe: dispatcher sub_1402d7b10) |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT10/043, BT10/053, BT10/062 |
| 269 | 16 | 15 | this unit's drive check reveals |  | exe: dispatcher case 0x1402d5667: the attacker, your card (this one too) | BT11/003, BT11/014, BT11/S03 |
| 123 | 14 | 29 | end of the battle this unit attacked a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/018, BT11/S12, BT12/019 |
| 328 | 12 | 1 | your opponent's rear-guard is put into the drop zone by your card's effect |  | exe: dispatcher case 0x1402d5652: the source is your card | BT10/007, BT10/035, BT10/S07 |
| 24 | 10 | 86 | this unit's attack hits |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/014, BT11/019, BT12/013 |
| 283 | 9 | 20 | placed on GC from hand |  | exe: dispatcher case 0x1402d52d6: this unit | TD13/012, BT14/011, BT14/012 |
| 11 | 8 | 239 | end of the battle this unit attacked |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/005, BT11/S05, BT12/001 |
| 176 | 7 | 2 | your rear-guard attacks |  | exe: your RG attacks (incl. this unit) (RE note vgdd2-engine-triggers) | BT10/019, BT13/008, BT13/018 |
| 41 | 7 | 24 | this unit boosts a vanguard |  | exe: dispatcher case 0x1402d52d6: this unit | TD08/012, TD09/012, TD10/012 |
| 64 | 7 | 4 | another of your units is placed on RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT15/000, BT15/006, BT15/025 |
| 26 | 6 | 35 | this unit intercepts |  | exe: dispatcher case 0x1402d52d6: this unit | TD08/007, TD09/007, TD10/008 |
| 337 | 6 | 3 | this unit's drive check reveals |  | exe: dispatcher case 0x1402d5667: the attacker, your card (this one too) | BT14/043, BT14/055, BT14/067 |
| 16 | 5 | 164 | delayed: end of that battle |  | exe: dispatcher case 0x1402d6672: no subject check | BT10/019, BT10/100, BT10/101 |
| 58 | 5 | 53 | beginning of your main phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT10/034, BT11/022, BT15/000 |
| 256 | 5 | 1 | your other unit is placed on RC from the deck |  | exe: placed from deck (RE note vgdd2-engine-triggers) | BT12/052, BT12/054, BT12/056 |
| 294 | 5 | 1 | your vanguard's attack hits a vanguard |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB08/002, EB08/006, EB08/007 |
| 210 | 4 | 18 | placed on RC from the deck |  | exe: placed on RC from your deck (prev position deck) (RE note vgdd2-engine-triggers) | BT10/025, BT10/054, BT12/024 |
| 192 | 4 | 1 | this card is put into the drop zone from the soul |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/028, BT11/029, BT14/068 |
| 590 | 4 | 0 | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) |  | hook: bt12_e1.c:B12_EV_LOCKED | BT12/063, BT12/068, BT13/035 |
| 47 | 4 | 52 | put into the drop zone from GC |  | exe: dispatcher case 0x1402d52d6: this unit | TD13/012, BT14/004, BT14/S04 |
| 288 | 4 | 9 | returned to hand from RC |  | exe: dispatcher case 0x1402d52d6: this unit | EB06/005, EB06/006, EB06/035 |
| 27 | 4 | 19 | during your main phase, an opponent's rear-guard is put into the drop zone |  | exe: dispatcher case 0x1402d5f05: turn / phase | movzx eax, word ptr [rcx + 0x33d8]; cmp dword ptr [rcx + 0x33e0], 4 | EB09/002, EB09/019, EB09/026 |
| 120 | 3 | 4 | another of your units is placed on RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | BT12/029, BT12/075, BT12/089 |
| 28 | 3 | 42 | an attack hits in the battle this unit boosted |  | exe: dispatcher case 0x1402d52d6: this unit | EB07/026, BT13/082, EB09/025 |
| 242 | 3 | 2 | a locked card is unlocked (mod 0x101: opponent's, their end phase) |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/007, BT13/081, BT13/S07 |
| 70 | 3 | 95 | beginning of your end phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/019, BT13/S11, BT15/012 |
| 390 | 3 | 13 | during your end phase, this unit from RC to the drop zone |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/019, BT13/042, BT13/S11 |
| 395 | 3 | 2 | your unit is placed on RC from the soul, this unit too (exe: sub_1402d7aa0) |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT15/078, BT15/079, BT15/080 |
| 305 | 2 | 3 | close step of the battle your unit attacked |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT10/006, BT10/S06 |
| 144 | 2 | 28 | retired from RC |  | exe: dispatcher case 0x1402d52d6: this unit | BT11/037, BT11/082 |
| 4 | 2 | 70 | placed by riding on a named card |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/031, BT14/021 |
| 21 | 2 | 145 | end of the battle this unit boosted |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/083, BT13/039 |
| 140 | 2 | 13 | placed on RC from the soul |  | exe: dispatcher case 0x1402d52d6: this unit | BT12/095, EB07/015 |
| 266 | 2 | 11 | beginning of your attack step |  | exe: dispatcher case 0x1402d6672: no subject check | TD12/002, BT13/029 |
| 316 | 2 | 1 | your rear-guard's attack hits a vanguard |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB08/002, EB08/S02 |
| 369 | 2 | 1 | during your battle phase, your unit stands |  | exe: your unit stands in your battle phase (RE note vgdd2-engine-triggers) | EB08/013, EB08/024 |
| 391 | 2 | 5 | a card is put into your damage zone |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT13/009, BT15/016 |
| 342 | 2 | 5 | during your battle phase, this unit becomes {STAND} |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/026, BT13/065 |
| 81 | 2 | 10 | placed on RC from the drop zone |  | exe: dispatcher case 0x1402d52d6: this unit | BT13/037, BT13/085 |
| 9 | 2 | 24 | beginning of your ride phase |  | exe: dispatcher case 0x1402d6672: no subject check | BT13/048, BT15/034 |
| 193 | 2 | 6 | during your turn, THIS card is put into the drop zone from the soul (exe case 0x1402d5cad; retail D-BT08/012) |  | exe: dispatcher case 0x1402d5cad: turn / phase | movzx ecx, word ptr [rax + 0x33d8] | BT14/069, BT14/072 |
| 80 | 2 | 5 | a unit in this unit's column attacks |  | exe: dispatcher case 0x1402d545c: filters, column | EB09/007, EB09/S04 |
| 49 | 2 | 2 | end of the battle this unit attacked a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | BT15/004, BT15/S04 |
| 40 | 2 | 10 | your vanguard's attack hits |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT15/058, BT15/062 |
| 401 | 1 | 4 | your unit in this unit's column becomes {STAND}, this unit too (exe case 0x1402d5418) |  | exe: dispatcher case 0x1402d5418: filters, column, sub_1402d8660 | BT10/092 |
| 110 | 1 | 13 | placed on RC during your battle phase |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/098 |
| 43 | 1 | 20 | this unit boosts a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | BT10/101 |
| 345 | 1 | 3 | beginning of the guard step: this unit is attacked |  | exe: this unit attacked (guard step) (RE note vgdd2-engine-triggers) | BT12/009 |
| 295 | 1 | 3 | your unit is placed on RC in this unit's column |  | exe: dispatcher case 0x1402d54e5: filters, column, fighter_of, record_in_zone, your card (this one too) | BT12/021 |
| 591 | 1 | 0 | mod engine: your unit is placed on VC in this unit's column |  | hook: bt12_e1.c:B12_EV_VC_COLUMN | BT12/021 |
| 333 | 1 | 4 | your opponent's unit is retired from GC (exe: sub_1402d7a30) |  | exe: dispatcher case 0x1402d5386: your opponent's card | TD12/001 |
| 230 | 1 | 4 | your grade N unit is placed on VC |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | EB07/015 |
| 900 | 1 | 0 | mod engine: during your turn, your opponent's card is put into the bind zone (oppbind.c) |  | hook: oppbind.c:OB_EV_OPP_BOUND | BT13/050 |
| 303 | 1 | 2 | your vanguard's drive check reveals |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT13/061 |
| 307 | 1 | 1 | your unit's attack hits a vanguard, this unit too (exe: sub_1402d7aa0; retail D-SS09/010) |  | exe: dispatcher case 0x1402d52f0: your card (this one too) | BT14/056 |
| 165 | 1 | 76 | this unit attacks a grade N unit |  | exe: dispatcher case 0x1402d52d6: this unit | BT14/081 |
| 483 | 1 | 0 | mod engine: this unit performed Legion |  | hook: legion.c:LEGION_EV_LEGIONED | TD14/001 |
| 162 | 1 | 2 | your other unit is returned to hand from RC |  | exe: dispatcher case 0x1402d5404: your OTHER card | EB06/027 |
| 268 | 1 | 3 | this unit's attack hits a rear-guard |  | exe: dispatcher case 0x1402d52d6: this unit | EB09/004 |
| 100 | 1 | 14 | this vanguard is attacked |  | exe: dispatcher case 0x1402d52d6: this unit | EB09/020 |

## condition

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 5 | 645 | 3167 | a matching card is in the zone | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/001, BT10/003, BT10/004 |
| 7 | 137 | 1025 | number of matching cards compared with count | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/002, BT10/022, BT10/023 |
| 43 | 22 | 34 | (yours - count) <cmp> your opponent's, same query | exe | exe: condition dispatcher 0x1402e37dd: (your count - count) <cmp> the opponent's count of the same query | BT11/005, BT11/012, BT11/S05 |
| 53 | 17 | 55 | your attacks this turn (history 27) <cmp> count | exe | exe: condition dispatcher 0x1402e74e1: history 27 AttackNum of the owner <cmp> count | BT13/008, BT13/018, BT13/040 |
| 281 | 9 | 3 | no unit of the list stands (empty list: this card stands) | exe | exe: condition dispatcher 0x1402e41d8 -> 0x1402efbf0: no card of the list stands unlocked; empty list -> this card stands | BT11/008, BT11/018, BT11/S08 |
| 6 | 8 | 271 | no matching card in the zone | known | exe: condition dispatcher 0x1402e34d9: selector count (0x1402f23a0) <= 0 | BT11/022, BT11/088, EB07/008 |
| 10 | 5 | 19 | the highest power in the zone (0 if none) <cmp> count | exe | exe: condition dispatcher 0x1402e3529 -> 0x1402ef7a0: the highest power of the list (0 if empty) <cmp> count | TD12/002, BT13/029, BT13/070 |
| 41 | 4 | 13 | a card in the zone has NOT grade <cmp> count | exe | exe: condition dispatcher 0x1402e36f2 -> 0x1402eeaf0 flag 1: a card of the list whose grade FAILS <cmp> count | BT11/088, BT13/093 |
| 39 | 4 | 20 | a card in the zone has grade <cmp> count | exe | exe: condition dispatcher 0x1402e36c6 -> 0x1402eeaf0: a card of the list with grade <cmp> count | BT11/088, BT13/093 |
| 1062 | 3 | 0 | mod engine: the unlocked unit can still be reached (unlocktarget.c) | known | hook: unlocktarget.c | BT13/007, BT13/081, BT13/S07 |
| 162 | 3 | 3 | you have a locked rear-guard (the owner's only) | exe | exe: condition dispatcher 0x1402e3f94: the OWNER's RC (query player [ctx+4]) has a locked card (q+0x633) | BT13/015, BT13/080, BT13/083 |
| 338 | 2 | 2 | this unit has not become {STAND} this turn | inferred | exe: history of the last selected card 0x1402f1190 (RE note vgdd2-engine-conditions) | BT11/005, BT11/S05 |
| 210 | 2 | 6 | this ability discarded nothing (no result type 2) | exe | exe: condition dispatcher 0x1402e430f: result list has no 2 (Discard) | BT11/007, BT11/S07 |
| 45 | 2 | 84 | this ability called a card (to RC or GC), any earlier step (result type 3) | known | exe: condition dispatcher 0x1402e4387: result list has 3 (Call) | BT12/002, BT12/S02 |
| 1050 | 2 | 0 | mod engine: a declaration starts (declare.c) | known | hook: declare.c | EB07/004, EB07/014 |
| 1051 | 2 | 0 | mod engine: the deck is back in order | known | hook: declare.c | EB07/004, EB07/014 |
| 1052 | 2 | 0 | mod engine: the revealed card has the declared name | known | hook: declare.c | EB07/004, EB07/014 |
| 1063 | 2 | 0 | mod engine: slot `count` of this player not used in this battle (oncebattle.c, 10.6.91) | known | hook: oncebattle.c:OB_COND_FREE | BT14/004, BT14/S04 |
| 1007 | 2 | 0 | mod engine: this unit has not done Legion yet | known | hook: legion.c | TD14/001, TD14/002 |
| 1013 | 2 | 0 | mod engine: your vanguard is in Legion | known | hook: legion.c:LEGION_COND_VC_LEGION | TD14/007, TD14/012 |
| 1061 | 2 | 0 | mod engine: your vanguard is {REST} | known | hook: eb09.c:EB09_COND_VC_REST | EB09/002, EB09/S02 |
| 1060 | 2 | 0 | mod engine: this unit's critical <cmp> count (eb09.c) | known | hook: eb09.c:EB09_COND_CRIT | EB09/003, EB09/S03 |
| 250 | 2 | 4 | your vanguard's attack has not hit this turn | exe | exe: condition dispatcher 0x1402e7351: NOT history 10 SelfVanguardHit >= 1 (your vanguard has not hit this turn) | BT15/008, BT15/S08 |
| 28 | 2 | 12 | this ability put a card into the deck (result type 0x24) | known | exe: condition dispatcher 0x1402e4331: result list has 0x24 (ReturnDeck) | BT15/014, BT15/S10 |
| 159 | 1 | 29 | this ability chose a card or paid a cost (result type 0x1a) | exe | exe: condition dispatcher 0x1402e4797: result list has 0x1a (a select chose cards / a cost part paid cards) | BT11/025 |
| 1053 | 1 | 0 | mod engine: the revealed card has not the declared name | known | hook: declare.c | EB07/004 |
| 300 | 1 | 3 | this unit is the boosted attacker and its booster is <<clan count>> | exe | exe: condition dispatcher 0x1402e423e -> 0x1402dfa70: subject == the boosted attacker and the booster's clan == count | BT14/036 |
| 1006 | 1 | 0 | mod engine: this unit is in Legion (legion.c) | known | hook: legion.c | TD14/002 |
| 47 | 1 | 2 | the subject is not a boosted attacker (no battle: true) | exe | exe: condition dispatcher 0x1402e38c5 -> 0x1402ebf40: NOT (subject == the boosted attacker); no boosted attacker -> true | EB09/020 |
| 59 | 1 | 3 | this ability retired a unit (result type 8, costs too) | exe | exe: condition dispatcher 0x1402e43f9: result list has 8 (Retreat; retire costs too) | EB09/035 |
| 102 | 1 | 10 | you rode by a card's effect this turn (any ability) | exe | exe: condition dispatcher 0x1402e7a6d -> 0x1402e1ed0: history 16 Ride with flag 0x10 (by a card's effect) >= 1 | BT15/012 |
| 11 | 1 | 20 | the battle number <cmp> count | exe | exe: condition dispatcher 0x1402e3550: battle number game+0x6b0+0xd78 <cmp> count | BT15/037 |

## condition join

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 21 | 440 |  |  | exe: list evaluator 0x1400aff90 (AND until the first high half 2, then OR) | BT11/008, BT11/018, BT11/088 |
| 2 | 2 | 287 |  |  | exe: list evaluator 0x1400aff90 (AND until the first high half 2, then OR) | BT11/088, BT13/093 |

## cost

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 297 | 1916 | CB | known | hook: lbt02_e3.c:LB3_COST_CB | BT10/002, BT10/003, BT10/006 |
| 3 | 86 | 411 | discard | known | hook: lbt02_e3.c:LB3_COST_DISCARD | BT10/006, BT10/010, BT10/011 |
| 4 | 85 | 465 | this into soul | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 4 PutSoul | BT10/024, BT10/026, BT10/038 |
| 2 | 76 | 1181 | SB | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 2 SoulBlast | BT10/004, BT10/005, BT10/013 |
| 34 | 28 | 3 | lock N of your rear-guards | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0x18 Lock | BT12/003, BT12/007, BT12/008 |
| 7 | 16 | 323 | retire | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 7 0x140321950 Retreat / Discard | BT11/012, BT11/013, BT11/076 |
| 11 | 13 | 97 | put on the bottom of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xc ReturnDeck (no top flag: bottom) | BT11/022, BT12/002, BT12/S02 |
| 6 | 9 | 98 | {REST} this unit | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 6 Rest | BT12/055, BT12/058, BT13/096 |
| 12 | 8 | 44 | put into the drop zone (top N of the deck / this card) | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xd 0x140321950 Retreat (units on a circle) / Discard | BT12/081, TD12/011, TD12/012 |
| 5 | 5 | 32 | reveal (this card / a matching card from hand) | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 5 Reveal | EB09/002, EB09/S02, BT15/052 |
| 9 | 2 | 142 | bind | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 9 Bind | BT12/004, BT12/S04 |
| 20 | 2 | 5 | this card / unit on top of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0x11 ReturnDeck with reveal 0x10 (top flag NOT set) | BT14/042, EB09/014 |
| 10 | 2 | 4 | put on the top of the deck | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xb ReturnDeck with the top flag 0x800 | BT15/013, BT15/S09 |
| 15 | 1 | 15 | put a card from hand into the damage zone | known | exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: pay kind 0xe PutDamageZone | BT13/022 |

## zone high

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x21 | 889 | 5739 | this unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/001, BT10/002, BT10/003 |
| 0x1b | 606 | 5643 | select 0 of the step | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x2 | 473 | 3044 | vanguard | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/004, BT10/008 |
| 0x3 | 278 | 1489 | rear-guards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/004, BT10/007 |
| 0x1 | 235 | 761 | units (VC + RC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
| 0x0 | 221 | 2677 | no cards (a choice select) | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): no zone added (nothing) | BT10/002, BT10/004, BT10/009 |
| 0x23 | 181 | 1150 | this card | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x21 | BT10/024, BT10/026, BT10/032 |
| 0x4 | 122 | 981 | hand | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/006, BT10/010, BT10/011 |
| 0x8 | 105 | 737 | soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/013, BT10/026, BT10/030 |
| 0x19 | 98 | 871 | top N of the deck | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): deck, top N = resolve_number(selector +0x20) | BT10/003, BT10/012, BT10/033 |
| 0x1a | 89 | 1027 | looked-at cards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/003, BT10/012, BT10/033 |
| 0x7 | 70 | 427 | damage zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/016, BT10/054, TD09/001 |
| 0x5 | 49 | 374 | deck | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/009, BT10/018 |
| 0x2b | 44 | 55 | the boosted unit | inferred | exe: target_collect 0x1400b2790 case 0x1400b34de (history / ability list zone) | BT10/047, BT10/056, BT10/057 |
| 0x1e | 31 | 380 | the cards this ability revealed | known | exe: target_collect 0x1400b2790 case 0x1400b3438 (history / ability list zone) | BT11/022, BT11/088, EB07/004 |
| 0x25 | 22 | 102 | your units being attacked | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x1e | BT10/010, BT10/011, BT10/015 |
| 0xe | 21 | 258 | all your rear-guards (effect target) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): same as 0x3 (RC) | BT10/005, BT10/S05, BT11/004 |
| 0x29 | 19 | 51 | VC + RC | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/045, BT10/064, BT10/089 |
| 0x6 | 19 | 769 | drop | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/016, BT13/017, BT13/036 |
| 0x6b | 14 | 55 | the unit(s) this ability called | inferred | exe: target_collect 0x1400b2790 case 0x1400b2e39 (history / ability list zone) | TD10/001, BT12/041, BT12/093 |
| 0xc | 11 | 335 | all your units (effect target) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): same as 0x1 (units) | BT11/002, BT11/010, BT11/S02 |
| 0x1f | 9 | 188 | units this ability called | known | exe: target_collect 0x1400b2790 case 0x1400b3478 (history / ability list zone) | BT12/008, BT12/S08, BT13/017 |
| 0x2e | 8 | 90 | the event card | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/092, BT11/003, BT11/S03 |
| 0x4b | 8 | 15 | cards this ability bound | known | exe: target_collect 0x1400b2790 case 0x1400b2ba9 (history / ability list zone) | EB07/009, BT13/002, BT13/010 |
| 0x20 | 5 | 84 | the attacking unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/019, EB09/007, EB09/020 |
| 0x63 | 5 | 4 | all of a player's vanguards and rear-guards | known | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): VC + RC | BT15/018, BT15/019, BT15/042 |
| 0x26 | 4 | 439 | you (player-level grant) | inferred | exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): internal zone 0x25 | BT11/007, BT11/S07, EB09/001 |
| 0x5f | 4 | 1 | guardians (GC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | TD12/001, TD13/012, BT14/004 |
| 0x86 | 4 | 14 | that unit, chosen by the ability that made this one | inferred | exe: target_collect 0x1400b2790 case 0x1400b44a4 (history / ability list zone) | BT13/020, BT13/041, BT13/101 |
| 0x9 | 2 | 205 | bind zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/010, BT13/025 |
| 0x30 | 2 | 77 | drop zone or soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/013, BT15/S09 |
| 0x79 | 1 | 5 | that (boosted) unit, delayed | inferred | exe: target_collect 0x1400b2790 case 0x1400b3f86 (history / ability list zone) | BT10/101 |
| 0x3f | 1 | 124 |  |  | exe: target_collect 0x1400b2790 case 0x1400b371e (history / ability list zone) | BT15/031 |
| 0x1c | 1 | 88 | select 1 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/081 |
| 0x1d | 1 | 45 | select 2 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/081 |

## zone low

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x1 | 1222 | 9990 | yours | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x95 | 150 | 13 | not the same clan as this card (Lord) | inferred | exe: zone_low_qualifiers 0x1400b5f50: q+0x63d (query_flag_checks 0x14011e779: Lord, the owner's units of another clan) | BT10/001, BT10/003, BT10/004 |
| 0xe | 103 | 847 | opponent's | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/034, BT10/036, BT10/037 |
| 0x9 | 48 | 1528 | grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/009, BT10/067, BT10/S09 |
| 0x6 | 47 | 223 | other than this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/022, BT10/023, BT10/024 |
| 0x7 | 25 | 205 | front row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/008, BT10/S08, BT11/008 |
| 0xf | 24 | 56 | opponent's front row | known | hook: dzbt11_e2.c:B11E2_ZONE_ENERGY | BT10/005, BT10/036, BT10/095 |
| 0x3 | 24 | 324 | face down | known | exe: zone_low_qualifiers 0x1400b5f50: q+0x603 face down | BT10/054, BT11/077, BT11/084 |
| 0x2 | 22 | 105 | face up | known | exe: zone_low_qualifiers 0x1400b5f50: q+0x602 face up | BT11/002, BT11/025, BT11/026 |
| 0x18 | 17 | 29 | opponent's (the opponent chooses) | known | exe: zone_low_qualifiers 0x1400b5f50: no query change (chooser 1 decides) | BT10/007, BT10/S07, BT12/003 |
| 0x65 | 14 | 2 | opponent's locked cards (exe 0x1400b7d59) | known | exe: 0x1400b7d59 (the opponent's cards with the lock bit, card +0x5C bit 10) | BT12/005, BT12/033, BT12/065 |
| 0x11 | 12 | 450 | opponent's + grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/038, BT11/004, BT11/S04 |
| 0x93 | 9 | 2 | the opponent's unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (the opponent's unit in the current battle) | BT13/008, BT13/018, BT13/020 |
| 0x55 | 8 | 87 | the same name as this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/018, BT11/018, BT11/S12 |
| 0x64 | 4 | 4 |  |  | exe: 0x1400b7d49 (your cards with the lock bit) | BT14/003, BT14/S03, BT15/005 |
| 0x4 | 3 | 5 | {REST} | known | exe: 0x1400b5fba (q+0x5ff rested; retail DZ-BT05/091 '{REST} cards') | BT11/093, BT11/096, BT11/098 |
| 0x10 | 3 | 13 | opponent's back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | TD11/001, BT12/005, BT12/S05 |
| 0xa | 3 | 81 | same column | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB08/002, EB08/005, EB08/S02 |
| 0x2c | 2 | 62 | your unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (your unit in the current battle, global list) | BT14/004, BT14/S04 |
| 0x1f | 2 | 14 | the same name as the card chosen in select 0 | known | exe: zone_low_qualifiers 0x1400b5f50: 0x1400b60ac: same name as select 0's chosen card | BT14/014, BT14/019 |
| 0xfd | 2 | 0 |  |  | hook: dzbt11_e5.c:E5_ZONE_FIXED_TOTAL | BT15/007, BT15/S07 |
| 0xb | 1 | 78 | your other units in this unit's column | known | exe: 0x1400b5fc6 (q+0x61f same column + q+0x61d other than this card) | BT10/092 |
| 0x5d | 1 | 75 | not the same name as this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT14/089 |
| 0x8 | 1 | 45 | back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB06/010 |

## filter

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 16 | 770 | 1015 | clan (only) | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
| 2 | 323 | 3009 | name part | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/002, BT10/003, BT10/006 |
| 1 | 209 | 1389 | same name as card id | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/013, BT10/026, BT10/030 |
| 8 | 49 | 197 | has keyword | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/045, BT10/047, BT10/050 |
| 22 | 28 | 89 | grade == | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/043, BT10/053, BT10/062 |
| 3 | 12 | 77 | different name | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/033, BT10/067, BT11/042 |
| 15 | 8 | 9 | without the name part | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT13/003, BT13/004, BT13/S03 |
| 18 | 7 | 116 | grade >= | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT11/057, BT11/058, BT11/070 |
| 10 | 7 | 353 | unit / order card | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT11/060, BT11/068, EB06/002 |
| 19 | 4 | 71 | grade <= | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT14/030, EB09/002, EB09/S02 |
| 4 | 3 | 272 | normal / trigger / token unit | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/101, EB09/007, EB09/S04 |
| 130 | 1 | 0 | mod engine: not the attacker or its booster | known | hook: bt12_e1.c:B12_FILTER_NOT_BATTLING | BT12/009 |

## number mode

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x1 | 379 | 3915 | choose N (chooser 256: up to N) | known | exe: select number 0x140311530 (RE note vgdd2-engine-selectors) | BT10/001, BT10/004, BT10/007 |
| 0x2 | 172 | 1225 | choose and call to a circle | known | exe: select_kind_setup 0x140311a50 case 1: request kind 0x10 (choose and call) | BT10/002, BT10/003, BT10/009 |
| 0x5 | 12 | 122 | all of them | known | exe: select_kind_setup 0x140311a50 case 4: kind 0xf + flag 0x296 (all of them) | BT12/012, BT12/092, BT12/097 |
| 0xc | 5 | 99 | ride from a zone | known | exe: select_kind_setup 0x140311a50 case 11: kind 0xf, the same as mode 1 (a plain choose; select_number has no case for it) | BT10/085, BT12/001, BT12/S01 |
| 0x29 | 2 | 1 | N at random | known | exe: select_kind_setup 0x140311a50 case 40: kind 0xf + flags 0x299 / 0x2a5 (at random) | EB07/009, BT13/053 |
| 0x7 | 2 | 20 | choose one of your open RCs | known | exe: select_kind_setup 0x140311a50 case 6: kind 0x15 (a circle) | BT14/037, BT14/090 |
| 0x22 | 2 | 3 | call up to N with a grade sum limit | inferred | hook: dzbt11_e5.c:E5_MODE_TOTAL | BT15/007, BT15/S07 |
| 0x4 | 1 | 207 | choice between options | known | exe: select_kind_setup 0x140311a50 case 3: kind 0x12 + 0x282 (choice between options) | EB07/034 |

## place

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 34 | 121 |  |  | exe: select place codes 0x1400b8690 (RE note vgdd2-engine-selectors) | BT10/003, BT10/012, BT10/018 |
| 3 | 2 | 19 |  |  | exe: select place codes 0x1400b8690 (RE note vgdd2-engine-selectors) | BT12/010, BT15/023 |

## chooser

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 256 | 261 | 2009 |  |  | UNVERIFIED | BT10/002, BT10/003, BT10/004 |
| 1 | 18 | 81 |  |  | UNVERIFIED | BT10/007, BT10/S07, BT12/003 |
| 257 | 5 | 11 |  |  | UNVERIFIED | BT11/007, BT11/060, BT11/068 |

## action

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 677 | 3713 | power | known | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT10/001, BT10/002, BT10/004 |
| 4 | 167 | 1248 | call to RC | known | exe: effect dispatcher 0x1402f5140 case 0x1402f51b7: builds FightActCall | BT10/002, BT10/003, BT10/009 |
| 52 | 150 | 59 | cannot attack (Lord) | inferred | exe: effect dispatcher case 0x1402f60dc: status 24 CannotAttack (action -> status table 0x140802920) | BT10/001, BT10/003, BT10/004 |
| 12 | 99 | 1045 | shuffle | known | exe: effect dispatcher 0x1402f5140 case 0x1402f52af: builds FightActShuffle | BT10/002, BT10/009, BT10/018 |
| 5 | 85 | 1121 | draw | known | exe: effect dispatcher 0x1402f5140 case 0x1402f51e5: builds FightActDraw | BT10/004, BT10/013, BT10/014 |
| 15 | 81 | 451 | retire | known | exe: effect dispatcher 0x1402f5140 case 0x1402f53ff: builds FightActRetreat | BT10/005, BT10/007, BT10/034 |
| 382 | 59 | 4 | CONT: this card is also a <<clan amount>> | known | exe: effect dispatcher case 0x1402f60dc: status 209 TreatAlsoSpecifyClan (action -> status table 0x140802920) | BT12/003, BT12/007, BT12/008 |
| 9 | 58 | 716 | look at the top N | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5256: builds FightActLook | BT10/003, BT10/012, BT10/033 |
| 17 | 49 | 442 | {STAND} | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5413: builds FightActStand | BT10/006, BT10/008, BT10/092 |
| 88 | 48 | 264 | give an AUTO/ACT (hidden row) | known | exe: effect dispatcher case 0x1402f60dc: status 47 AppendAutoAbility (action -> status table 0x140802920) | BT10/004, BT10/008, BT10/019 |
| 3 | 47 | 247 | critical | known | exe: effect dispatcher case 0x1402f60dc: status 2 Critical (action -> status table 0x140802920) | BT10/001, BT10/002, BT10/006 |
| 65 | 40 | 188 | delayed: end of that turn | known | exe: effect dispatcher case 0x1402f60dc: status 35 AppendThatTurnEndAutoAbility (action -> status table 0x140802920) | BT11/056, BT11/061, BT11/066 |
| 7 | 37 | 353 | Soul Charge | known | exe: effect dispatcher 0x1402f5140 case 0x1402f521c: builds FightActSoulCharge | BT10/004, BT10/016, BT10/029 |
| 41 | 33 | 312 | bottom of deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5570: builds FightActReturnDeck | BT10/003, BT10/012, BT10/019 |
| 11 | 29 | 516 | reveal and put into hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5298: builds FightActAppendHand | BT10/033, BT11/042, BT11/058 |
| 128 | 25 | 29 | turn a damage card face up | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f568f: builds FightActFaceChange | BT10/016, BT10/054, BT11/077 |
| 13 | 22 | 97 | cannot be hit until end of battle | known | exe: effect dispatcher case 0x1402f60dc: status 7 CannotHit (action -> status table 0x140802920) | BT10/010, BT10/011, BT10/015 |
| 242 | 22 | 13 | lock | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5d36: builds FightActLock | TD11/001, TD11/005, BT12/005 |
| 137 | 20 | 35 | top of deck into damage | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f56bd: builds FightActPutDamageZone | BT11/001, BT11/022, BT11/025 |
| 10 | 19 | 452 | put into hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5281: builds FightActAppendHand | BT11/001, BT11/S01, EB07/001 |
| 28 | 17 | 169 | return to hand | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54c3: builds FightActReturnHand | EB08/025, BT13/035, BT14/014 |
| 105 | 16 | 70 | return to the deck | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5516: builds FightActReturnDeck | BT11/056, BT11/061, BT11/066 |
| 22 | 15 | 480 | put into soul | known | exe: effect dispatcher 0x1402f5140 case 0x1402f543b: builds FightActPutSoul | BT10/013, BT10/S10, BT12/041 |
| 8 | 15 | 208 | reveal | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5242: builds FightActReveal | BT11/022, BT11/088, EB07/004 |
| 132 | 13 | 103 | ride (stand) | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5f2c: builds FightActRide | BT10/067, BT10/085, BT11/090 |
| 27 | 12 | 273 | discard | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54af: builds FightActDiscard | BT11/007, BT11/S07, BT13/002 |
| 2 | 11 | 547 | shield | known | exe: effect dispatcher case 0x1402f60dc: status 5 Shield (action -> status table 0x140802920) | TD08/007, TD09/007, TD10/008 |
| 136 | 8 | 33 | call the matching revealed cards to GC at {REST} | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f56a6: builds FightActCallGuardian | BT14/011, BT14/012, BT14/013 |
| 29 | 7 | 40 | call as {REST} to separate RCs | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f51ce: builds FightActCall | BT12/012, BT12/022, BT14/041 |
| 39 | 7 | 114 | top of deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f54eb: builds FightActReturnDeck | EB07/001, EB07/006, EB07/022 |
| 146 | 7 | 18 | cannot {STAND} during the next stand phase | known | exe: effect dispatcher case 0x1402f60dc: status 69 CannotStandInStandPhase (action -> status table 0x140802920) | BT15/018, BT15/019, BT15/095 |
| 20 | 6 | 33 | put into the drop zone | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5427: builds FightActRetreat, FightActPutDrop | BT11/003, BT11/S03, BT13/001 |
| 25 | 5 | 164 | delayed: end of that battle | known | exe: effect dispatcher case 0x1402f60dc: status 15 AppendThatBattleEndAutoAbility (action -> status table 0x140802920) | BT10/019, BT10/100, BT10/101 |
| 94 | 5 | 6 | {REST} | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5647: builds FightActRest | BT11/022, BT15/018, BT15/019 |
| 288 | 5 | 4 | CONT: power per same-clan card in soul | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT12/007, BT12/015, BT12/S07 |
| 56 | 4 | 10 | CONT: power per matching rear-guard | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT10/003, BT10/S03, BT15/003 |
| 49 | 4 | 119 | bind the top N of the deck | known | exe: effect dispatcher 0x1402f5140 case 0x1402f55c6: builds FightActBind | BT12/029, BT13/010, BT13/024 |
| 270 | 4 | 9 | CONT: Restraint (cannot attack) | known | exe: effect dispatcher case 0x1402f60dc: status 138 Restraint (action -> status table 0x140802920) | EB07/008, EB08/010, EB09/019 |
| 271 | 4 | 8 | loses Restraint | known | exe: effect dispatcher case 0x1402f60dc: status 139 LostRestraint (action -> status table 0x140802920) | EB07/008, EB08/010, EB09/019 |
| 243 | 4 | 20 | bind face down | known | exe: effect dispatcher 0x1402f5140 case 0x1402f5d1f: builds FightActBind | EB07/009, BT13/002, BT13/053 |
| 71 | 3 | 42 | cannot intercept | inferred | exe: effect dispatcher case 0x1402f60dc: status 39 CannotIntercept (action -> status table 0x140802920) | BT11/010, BT12/058, BT14/077 |
| 319 | 3 | 5 | the top card face down into the damage zone | known | exe: effect dispatcher 0x1402f5140 case 0x1402f56d4: builds FightActPutDamageZone | BT11/049, BT13/009, BT15/009 |
| 23 | 2 | 222 | drive +N | inferred | exe: effect dispatcher case 0x1402f60dc: status 6 Drive (action -> status table 0x140802920) | BT11/003, BT11/S03 |
| 73 | 2 | 3 | your opponent cannot call to GC from hand this battle | inferred | exe: effect dispatcher case 0x1402f60dc: status 41 CannotCallGuardian (action -> status table 0x140802920) | BT11/007, BT11/S07 |
| 530 | 2 | 0 | mod engine: repeat from step `amount` (bt12_e1.c) | known | hook: bt12_e1.c:B12_ACT_REPEAT | BT12/002, BT12/S02 |
| 257 | 2 | 1 | power per matching card in your bind zone | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT12/004, BT12/S04 |
| 18 | 2 | 201 | give a CONT (hidden row) | known | exe: effect dispatcher case 0x1402f60dc: status 11 AppendContAbility (action -> status table 0x140802920) | BT12/015, BT12/S09 |
| 520 | 2 | 0 | mod engine: declare the chosen card's name | known | hook: declare.c:DECLARE_ACTION | EB07/004, EB07/014 |
| 313 | 2 | 7 | loses Twin Drive!! | known | exe: effect dispatcher case 0x1402f60dc: status 169 LostTwinDrive (action -> status table 0x140802920) | EB08/005, EB09/004 |
| 247 | 2 | 9 | unlock | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5e73: builds FightActUnlock | BT14/003, BT14/S03 |
| 904 | 2 | 0 | mod engine: this player used slot `amount` in this battle (oncebattle.c, 10.6.91) | known | hook: oncebattle.c:OB_ACTION_MARK | BT14/004, BT14/S04 |
| 334 | 2 | 3 | CONT: power per your open RC | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT14/008, BT14/S08 |
| 80 | 2 | 9 | CONT: power per opponent's open RC | inferred | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT14/008, BT14/S08 |
| 75 | 2 | 16 | move to the chosen open RC | known | exe: effect dispatcher 0x1402f5140 case 0x1402f55f4: builds FightActMove | BT14/037, BT14/090 |
| 442 | 2 | 0 | mod engine: record the Legion | known | hook: legion.c | TD14/001, TD14/002 |
| 441 | 2 | 0 | mod engine: Legion mate (legion.c) | known | hook: legion.c | TD14/001, TD14/002 |
| 281 | 2 | 2 | CONT: no grade 0 to GC during this unit's battle | inferred | exe: effect dispatcher case 0x1402f60dc: status 150 CannotNormalCallGuardianGradeEqual (action -> status table 0x140802920) | EB09/001, EB09/S01 |
| 26 | 2 | 17 | deal N damage to the chosen vanguard | inferred | exe: effect dispatcher 0x1402f5140 case 0x1402f5463: per target card+0x28 += the per-x amount (0x140114b70, the pending damage the damage step deals) = deal N damage | BT15/002, BT15/S02 |
| 31 | 1 | 10 | heal | inferred | hook: dzbt11_e3.c:B3_ACT_HEAL | BT11/025 |
| 315 | 1 | 2 | CONT: power per your other unit with this card's name on VC / RC (exe status Power; retail BT04/079) | known | exe: effect dispatcher case 0x1402f60dc: status 1 Power (action -> status table 0x140802920) | BT11/102 |
| 440 | 1 | 0 | mod engine: nullify 'cannot be hit' | known | hook: vgdd2_engine.c (nullifies 'cannot be hit') | TD12/001 |
| 167 | 1 | 44 | ride as rest | known | exe: effect dispatcher 0x1402f5140 case 0x1402f58a7: builds FightActRide | BT13/029 |
| 138 | 1 | 5 | exchange the positions of two rear-guards | inferred | exe: effect dispatcher case 0x1402f56eb | BT13/039 |
| 901 | 1 | 0 | mod engine: you win the game (winaction.c) | known | hook: winaction.c:WIN_ACTION | BT15/000 |
| 900 | 1 | 0 | mod engine: opponent's locked cards stay locked (nounlock.c, 560 until 10.6.89) | known | hook: nounlock.c:NOUNLOCK_ACTION | BT15/000 |
| 174 | 1 | 64 |  |  | exe: effect dispatcher case 0x1402f59f3 | BT15/031 |
| 902 | 1 | 0 | mod engine: put on RC, not called (facedown.c) | known | hook: facedown.c:FACEDOWN_ACTION | BT15/031 |
| 903 | 1 | 0 | mod engine: the unit being attacked changes (redirect.c) | known | hook: redirect.c:RD_ACTION | BT15/032 |

## duration

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 2 | 380 | 1678 | until end of that battle | known | UNVERIFIED | BT10/001, BT10/002, BT10/008 |
| 1 | 309 | 2830 | until end of turn | known | UNVERIFIED | BT10/001, BT10/004, BT10/005 |
| 524288 | 76 | 685 | during your turn (CONT) | inferred | exe: duration_active 0x1403186c0 case 8: owner is the turn player and the phase is not the end phase | BT10/003, BT10/065, BT10/070 |
| 4 | 7 | 87 | until end of the opponent's next turn | known | UNVERIFIED | BT15/018, BT15/019, BT15/095 |
| 65536 | 2 | 28 | during the battle this unit attacks (CONT) | known | exe: duration_active case 1 -> 0x140319fe0: this card is the battle's attacker | EB09/001, EB09/S01 |

## circle

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 565 | 2072 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 2 | 490 | 3561 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/012, BT10/014, BT10/016 |
| 7 | 8 | 55 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/081, TD12/011, TD12/012 |
| 6 | 4 | 68 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | EB09/002, EB09/S02 |
| 10 | 1 | 38 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/097 |
| 19 | 1 | 3 |  |  | exe: circle_check 0x140312ca0 case 19: the card's place == 0xc (damage zone; BT13/009, BT09/076) | BT13/009 |

## Mod-only field combinations (the code is retail, this combination is not)

| Dimension | Code | Combination | Mod uses |
|---|---|---|---:|
| condition | 7 | zone = 0x10065 | 12 |
| action | 136 | target high = 30 | 8 |
| condition | 5 | zone = 0x20093 | 6 |
| condition | 7 | zone = 0x10007 | 4 |
| condition | 281 | zone = 0x10007 | 4 |
| condition | 7 | zone = 0x30004 | 3 |
| event | 242 | event hi = 257 | 3 |
| action | 382 | target high = 3 | 3 |
| action | 20 | target high = 46 | 2 |
| cost | 9 | zone high = 25 | 2 |
| action | 15 | target high = 46 | 2 |
| zone low | 0x64 | grade field set = False | 2 |
| action | 88 | target high = 95 | 2 |
| condition | 7 | zone = 0x6b0000 | 2 |
| cost | 6 | zone high = 2 | 2 |
| action | 39 | target high = 3 | 2 |
| condition | 7 | zone = 0x10064 | 2 |
| cost | 10 | zone high = 48 | 2 |
| action | 94 | target high = 14 | 2 |
| action | 94 | target high = 41 | 2 |
| action | 146 | target high = 41 | 2 |
| action | 41 | target high = 32 | 1 |
| condition | 5 | zone = 0x2e000b | 1 |
| cost | 11 | zone high = 7 | 1 |
| action | 94 | target high = 33 | 1 |
| condition | 7 | zone = 0x1000e | 1 |
| event | 333 | event hi = 258 | 1 |
| action | 242 | target high = 46 | 1 |
| cost | 20 | zone high = 33 | 1 |
| condition | 5 | zone = 0x2e0006 | 1 |
| event | 165 | event hi = 5 | 1 |
| condition | 7 | zone = 0x1005d | 1 |
| condition | 5 | zone = 0x290001 | 1 |
| action | 174 | target high = 25 | 1 |
| action | 242 | target high = 31 | 1 |

## Card specs marked GUESS / APPROX (sets/*/_data/coverage.md)

77 abilities. Not proven in game until checked.

| Card | # | Note |
|---|---:|---|
| BT11/002 | 1 | GUESS to test: Counter Blast filtered to cards with the name part (no real card to copy) |
| BT11/013 | 1 | GUESS to test: Counter Blast filtered to "Ancient Dragon" cards (no real card to copy) |
| BT11/045 | 0 | GUESS to test: Counter Blast filtered to cards of the clan / name (no real card to copy) |
| BT11/062 | 0 | GUESS to test: Counter Blast filtered to cards of the clan / name (no real card to copy) |
| BT11/095 | 1 | GUESS to test: riding from the looked-at cards inside a ride event |
| BT11/102 | 1 | GUESS to test: the flat +1000 on a CONT with duration 0x80000 (your turn) |
| BT12/045 | 0 | GUESS to test: Counter Blast filtered to the clan |
| BT12/066 | 0 | GUESS to test: Counter Blast filtered to the clan |
| BT12/078 | 0 | GUESS to test: Counter Blast filtered to the clan |
| BT12/082 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger |
| BT12/084 | 1 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger |
| BT12/090 | 0 | GUESS to test: Counter Blast filtered to the clan |
| BT12/096 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger |
| BT12/098 | 1 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger |
| BT13/001 | 0 | GUESS to test: action 137 on a rear-guard (real row moves a hand card); step 2 does not re-check that step 1 happened |
| BT13/003 | 1 | GUESS to test: three filter pairs on a condition |
| BT13/004 | 1 | GUESS to test: three filter pairs on a condition |
| BT13/007 | 0 | GUESS to test: retire with target 0x2e0000 on an unlocked card |
| BT13/009 | 0 | GUESS to test: event 391 reaching a card in the damage zone; counter blast with zone 6 |
| BT13/015 | 0 | APPROX: 'your opponent has a locked card' is any player's locked card (kind 162) |
| BT13/016 | 0 | GUESS to test: hidden row target 0x6b0000 with two called units, scheduled from the soul |
| BT13/019 | 0 | GUESS to test: both grants in one step; #4 still applies when the unit is in the drop zone (as BT08/102#2) |
| BT13/042 | 0 | GUESS to test: the drop zone + two filters on a type 0xB cost; the game may pick the order |
| BT13/051 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check (as BT12) |
| BT13/055 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger (as BT12) |
| BT13/056 | 1 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger (as BT12) |
| BT13/071 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check (as BT12) |
| BT13/073 | 0 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger (as BT12) |
| BT13/074 | 1 | GUESS to test: filter 8 = 26 as the 'with {LB:4}' check on a trigger (as BT12) |
| BT13/080 | 0 | APPROX: any player's locked card (kind 162) |
| BT13/081 | 0 | GUESS to test: lock with target 0x2e0000 on an unlocked card |
| BT13/083 | 0 | APPROX: any player's locked card (kind 162) |
| BT14/002 | 0 | GUESS to test: cost 0xB on a chosen rear-guard (real rows use it on this unit) |
| BT14/003 | 0 | APPROX: you choose which of your locked cards to unlock (the card unlocks all of them) |
| BT14/004 | 1 | GUESS to test: action 88 from a CONT onto GC units |
| BT14/008 | 0 | GUESS to test: target 0xe0001 for your own rear-guards |
| BT14/008 | 1 | GUESS to test: actions 334 / 80 in a CONT (real rows are AUTO / order) |
| BT14/011 | 1 | GUESS to test: action 136 on a filtered revealed-card list; called at REST is how GC cards stand anyway |
| BT14/012 | 1 | GUESS to test: action 136 on a filtered revealed-card list; called at REST is how GC cards stand anyway |
| BT14/013 | 1 | GUESS to test: action 136 on a filtered revealed-card list; called at REST is how GC cards stand anyway |
| BT14/014 | 0 | GUESS to test: 0x5001f (same name as the chosen card) with your vanguard chosen; 'separate RC' is the game's normal call |
| BT14/016 | 1 | GUESS to test: action 136 on a filtered revealed-card list; called at REST is how GC cards stand anyway |
| BT14/019 | 0 | APPROX: up to two cards named like either chosen unit (the card: one for each) |
| BT14/042 | 0 | GUESS to test: cost 0x14 on this unit (real rows use it on a hand card) |
| BT14/046 | 1 | APPROX: the riding unit's clan is not checked (two trigger filters at most) |
| BT14/048 | 0 | GUESS to test: cost 0xB from the drop zone (BT13/042 Racoon is the same guess) |
| BT14/056 | 0 | GUESS to test: 'hits a vanguard' checked as 'the opponent's vanguard is being attacked' |
| BT14/061 | 0 | GUESS to test: cost 0xB from the drop zone (BT13/042 Racoon is the same guess) |
| BT14/063 | 1 | APPROX: 'a vanguard with Ezel': the boosted unit with Ezel (Ezel rear-guards count too) |
| BT14/074 | 0 | GUESS to test: cost 0xB from the drop zone (BT13/042 Racoon is the same guess) |
| BT14/089 | 0 | GUESS to test: zone low 0x5d ('has a namesake') counted on your units instead of comparing with the boosted unit |
| BT15/000 | 3 | GUESS to test: action 382 on other units through a filtered target |
| BT15/003 | 1 | APPROX: locked rear-guards go with 0x30001 only if the zone lists them; 'in any order' is the deck's order |
| BT15/005 | 0 | APPROX: 'lock one or more' = lock one as the cost plus up to four. (2026-11-06: was zone 0x10066 = any player's locked cards; 0x64 = yours, qualifier 0x1400b7d49) |
| BT15/006 | 1 | GUESS to test: action 382 on other units through a filtered target |
| BT15/010 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/015 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/017 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/019 | 0 | GUESS to test: 0x29000e as an effect target |
| BT15/020 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/027 | 0 | APPROX: four rear-guards at most count (five would give +20000) |
| BT15/028 | 1 | APPROX: the found card passes through the hand; step 1 also offers a Blaster Blade Liberator that was already in the hand when the search found none (up to one: it can be declined) |
| BT15/033 | 0 | APPROX: counts your rear-guards with Я, not different card names; four at most |
| BT15/050 | 0 | GUESS to test: cost 0xB on a chosen rear-guard (as BT14/002) |
| BT15/070 | 0 | APPROX: counts rear-guards with Я, not different card names |
| BT15/072 | 0 | APPROX: counts your rear-guards with Я, not different card names; four at most |
| EB06/027 | 1 | APPROX: only when your vanguard's ability returned the other unit (no event for any return) |
| EB07/002 | 1 | GUESS to test: counter blast limited to a name by a filter on the cost (as sets/bt12 paid_attack) |
| EB07/003 | 1 | GUESS to test: counter blast limited to a name by a filter on the cost (as sets/bt12 paid_attack) |
| EB07/005 | 0 | GUESS to test: counter blast limited to a name by a filter on the cost (as sets/bt12 paid_attack) |
| EB07/006 | 0 | GUESS to test: action 39 (top of deck) on this unit from RC |
| EB08/013 | 0 | GUESS to test: event 369 with a clan filter |
| EB08/024 | 0 | GUESS to test: event 369 with a clan filter |
| EB09/001 | 2 | APPROX: also when this unit attacks a rear-guard |
| EB09/006 | 0 | APPROX: revealing "Transcendence Dragon, Dragonic Nouvelle Vague" = having it in your hand (step condition; nothing is shown to the opponent) |
| TD10/007 | 0 | GUESS to test: count_compare 4 = less (3 = more on BT06/079); no real card prints 'less' to copy |
| TD10/012 | 0 | GUESS to test: count_compare 4 = less, as TD10/007 |

## Totals

exe: 245, hook: 32, UNVERIFIED: 6
