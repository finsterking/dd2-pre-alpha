# vgsim mirror audit, 2026-11-06

Every code and field shape the **vintage mod rows** use, and where vgsim's meaning comes from. `hook` = one of our engine hooks defines it (vgsim applies it from the engine version that has it; installed engine: 10.6.88); `exe` = read from VGDD2.exe (address or RE note); **UNVERIFIED** = from card text / intent only, *not proven in game*. **MOD-ONLY** = no retail row uses the code: nothing shows the game honours it.

## event

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 3 | 136 | 658 | this unit attacks |  | UNVERIFIED | BT10/002, BT10/022, BT10/040 |
| 12 | 128 | 285 | this unit attacks a vanguard |  | UNVERIFIED | BT10/001, BT10/004, BT10/008 |
| 2 | 89 | 1050 | placed on RC |  | UNVERIFIED | BT10/009, BT10/023, BT10/036 |
| 330 | 74 | 15 | forerunner (same clan rides this) |  | UNVERIFIED | BT10/024, BT10/026, BT10/032 |
| 5 | 69 | 347 | rode upon |  | UNVERIFIED | BT10/001, BT10/004, BT10/008 |
| 1 | 50 | 200 | placed on VC |  | UNVERIFIED | BT10/009, BT10/036, BT10/068 |
| 14 | 45 | 136 | this unit's attack hits a vanguard |  | UNVERIFIED | BT10/012, BT10/016, BT10/029 |
| 35 | 40 | 195 | delayed / given: end of that turn |  | UNVERIFIED | BT11/056, BT11/061, BT11/066 |
| 7 | 39 | 194 | this unit boosts |  | UNVERIFIED | BT10/047, BT10/056, BT10/057 |
| 30 | 38 | 43 | an attack this unit boosted hits a vanguard |  | UNVERIFIED | BT10/026, BT10/031, BT10/032 |
| 6 | 25 | 261 | placed on GC |  | exe: put on GC (RE note vgdd2-engine-triggers) | BT10/010, BT10/011, BT10/015 |
| 54 | 19 | 42 | this unit is boosted by |  | UNVERIFIED | BT10/008, BT10/019, BT10/061 |
| 119 | 17 | 2 | your unit is placed on VC |  | UNVERIFIED | BT10/043, BT10/053, BT10/062 |
| 269 | 16 | 15 | this unit's drive check reveals |  | UNVERIFIED | BT11/003, BT11/014, BT11/S03 |
| 123 | 14 | 29 | end of the battle this unit attacked a vanguard |  | UNVERIFIED | BT11/018, BT11/S12, BT12/019 |
| 328 | 12 | 1 | your opponent's rear-guard is put into the drop zone by your card's effect |  | UNVERIFIED | BT10/007, BT10/035, BT10/S07 |
| 24 | 10 | 86 | this unit's attack hits |  | UNVERIFIED | BT10/014, BT11/019, BT12/013 |
| 283 | 9 | 20 | placed on GC from hand |  | UNVERIFIED | TD13/012, BT14/011, BT14/012 |
| 64 | 9 | 4 | another of your units is placed on RC |  | UNVERIFIED | BT15/000, BT15/003, BT15/006 |
| 11 | 8 | 239 | end of the battle this unit attacked |  | UNVERIFIED | BT11/005, BT11/S05, BT12/001 |
| 176 | 7 | 2 | your rear-guard attacks |  | exe: your RG attacks (incl. this unit) (RE note vgdd2-engine-triggers) | BT10/019, BT13/008, BT13/018 |
| 41 | 7 | 24 | this unit boosts a vanguard |  | UNVERIFIED | TD08/012, TD09/012, TD10/012 |
| 26 | 6 | 35 | this unit intercepts |  | UNVERIFIED | TD08/007, TD09/007, TD10/008 |
| 337 | 6 | 3 | this unit's drive check reveals |  | UNVERIFIED | BT14/043, BT14/055, BT14/067 |
| 16 | 5 | 164 | delayed: end of that battle |  | UNVERIFIED | BT10/019, BT10/100, BT10/101 |
| 58 | 5 | 53 | beginning of your main phase |  | UNVERIFIED | BT10/034, BT11/022, BT15/000 |
| 294 | 5 | 1 | your vanguard's attack hits a vanguard |  | UNVERIFIED | EB08/002, EB08/006, EB08/007 |
| 210 | 4 | 18 | placed on RC from the deck |  | exe: placed on RC from your deck (prev position deck) (RE note vgdd2-engine-triggers) | BT10/025, BT10/054, BT12/024 |
| 192 | 4 | 1 | this card is put into the drop zone from the soul |  | UNVERIFIED | BT11/028, BT11/029, BT14/068 |
| 47 | 4 | 52 | put into the drop zone from GC |  | UNVERIFIED | TD13/012, BT14/004, BT14/S04 |
| 288 | 4 | 9 | returned to hand from RC |  | UNVERIFIED | EB06/005, EB06/006, EB06/035 |
| 27 | 4 | 19 | during your main phase, an opponent's rear-guard is put into the drop zone |  | UNVERIFIED | EB09/002, EB09/019, EB09/026 |
| 120 | 3 | 4 | another of your units is placed on RC |  | UNVERIFIED | BT12/029, BT12/075, BT12/089 |
| 256 | 3 | 1 | your other unit is placed on RC from the deck |  | exe: placed from deck (RE note vgdd2-engine-triggers) | BT12/052, BT12/054, BT12/056 |
| 28 | 3 | 42 | an attack hits in the battle this unit boosted |  | UNVERIFIED | EB07/026, BT13/082, EB09/025 |
| 242 | 3 | 2 | a locked card is unlocked (mod 0x101: opponent's, their end phase) |  | UNVERIFIED | BT13/007, BT13/081, BT13/S07 |
| 70 | 3 | 95 | beginning of your end phase |  | UNVERIFIED | BT13/019, BT13/S11, BT15/012 |
| 390 | 3 | 13 | during your end phase, this unit from RC to the drop zone |  | UNVERIFIED | BT13/019, BT13/042, BT13/S11 |
| 395 | 3 | 2 | your unit is placed on RC from the soul |  | UNVERIFIED | BT15/078, BT15/079, BT15/080 |
| 305 | 2 | 3 | close step of the battle your unit attacked |  | UNVERIFIED | BT10/006, BT10/S06 |
| 144 | 2 | 28 | retired from RC |  | UNVERIFIED | BT11/037, BT11/082 |
| 4 | 2 | 70 | placed by riding on a named card |  | UNVERIFIED | BT12/031, BT14/021 |
| 590 | 2 | 0 | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) |  | hook: bt12_e1.c:B12_EV_LOCKED | BT12/063, BT12/068 |
| 21 | 2 | 145 | end of the battle this unit boosted |  | UNVERIFIED | BT12/083, BT13/039 |
| 140 | 2 | 13 | placed on RC from the soul |  | UNVERIFIED | BT12/095, EB07/015 |
| 266 | 2 | 11 | beginning of your attack step |  | UNVERIFIED | TD12/002, BT13/029 |
| 316 | 2 | 1 | your rear-guard's attack hits a vanguard |  | UNVERIFIED | EB08/002, EB08/S02 |
| 369 | 2 | 1 | during your battle phase, your unit stands |  | exe: your unit stands in your battle phase (RE note vgdd2-engine-triggers) | EB08/013, EB08/024 |
| 391 | 2 | 5 | a card is put into your damage zone |  | UNVERIFIED | BT13/009, BT15/016 |
| 342 | 2 | 5 | during your battle phase, this unit becomes {STAND} |  | UNVERIFIED | BT13/026, BT13/065 |
| 81 | 2 | 10 | placed on RC from the drop zone |  | UNVERIFIED | BT13/037, BT13/085 |
| 9 | 2 | 24 | beginning of your ride phase |  | UNVERIFIED | BT13/048, BT15/034 |
| 193 | 2 | 6 | your card is put into the drop zone from the soul |  | UNVERIFIED | BT14/069, BT14/072 |
| 80 | 2 | 5 | a unit in this unit's column attacks |  | UNVERIFIED | EB09/007, EB09/S04 |
| 49 | 2 | 2 | end of the battle this unit attacked a rear-guard |  | UNVERIFIED | BT15/004, BT15/S04 |
| 40 | 2 | 10 | your vanguard's attack hits |  | UNVERIFIED | BT15/058, BT15/062 |
| 401 | 1 | 4 | a unit in this unit's column becomes {STAND} |  | UNVERIFIED | BT10/092 |
| 110 | 1 | 13 | placed on RC during your battle phase |  | UNVERIFIED | BT10/098 |
| 43 | 1 | 20 | this unit boosts a rear-guard |  | UNVERIFIED | BT10/101 |
| 345 | 1 | 3 | beginning of the guard step: this unit is attacked |  | exe: this unit attacked (guard step) (RE note vgdd2-engine-triggers) | BT12/009 |
| 295 | 1 | 3 | your unit is placed on RC in this unit's column |  | UNVERIFIED | BT12/021 |
| 591 | 1 | 0 | mod engine: your unit is placed on VC in this unit's column |  | hook: bt12_e1.c:B12_EV_VC_COLUMN | BT12/021 |
| 333 | 1 | 4 |  |  | UNVERIFIED | TD12/001 |
| 230 | 1 | 4 | your grade N unit is placed on VC |  | UNVERIFIED | EB07/015 |
| 303 | 1 | 2 | your vanguard's drive check reveals |  | UNVERIFIED | BT13/061 |
| 307 | 1 | 1 | your other unit's attack hits a vanguard |  | UNVERIFIED | BT14/056 |
| 165 | 1 | 76 | this unit attacks a grade N unit |  | UNVERIFIED | BT14/081 |
| 483 | 1 | 0 | mod engine: this unit performed Legion |  | hook: legion.c:LEGION_EV_LEGIONED | TD14/001 |
| 162 | 1 | 2 | your other unit is returned to hand from RC |  | UNVERIFIED | EB06/027 |
| 268 | 1 | 3 | this unit's attack hits a rear-guard |  | UNVERIFIED | EB09/004 |
| 100 | 1 | 14 | this vanguard is attacked |  | UNVERIFIED | EB09/020 |

## condition

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 5 | 648 | 3167 | a matching card is in the zone | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/001, BT10/003, BT10/004 |
| 7 | 141 | 1025 | number of matching cards compared with count | known | exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions) | BT10/002, BT10/022, BT10/023 |
| 43 | 22 | 34 | more rear-guards than your opponent | known | UNVERIFIED | BT11/005, BT11/012, BT11/S05 |
| 53 | 17 | 55 | it is the Nth battle of that turn | known | UNVERIFIED | BT13/008, BT13/018, BT13/040 |
| 281 | 9 | 3 | every unit in the zone is {REST} | known | UNVERIFIED | BT11/008, BT11/018, BT11/S08 |
| 6 | 8 | 271 | no matching card in the zone | known | UNVERIFIED | BT11/022, BT11/088, EB07/008 |
| 10 | 5 | 19 | the power of the zone's card compared with count | known | UNVERIFIED | TD12/002, BT13/029, BT13/070 |
| 162 | 5 | 3 | your opponent has a locked card | inferred | UNVERIFIED | BT13/015, BT13/035, BT13/080 |
| 41 | 4 | 13 | no card in the zone has grade <cmp> count | known | UNVERIFIED | BT11/088, BT13/093 |
| 39 | 4 | 20 | a card in the zone has grade <cmp> count | known | UNVERIFIED | BT11/088, BT13/093 |
| 1062 | 3 | 0 | mod engine: the unlocked unit can still be reached (unlocktarget.c) | known | hook: unlocktarget.c | BT13/007, BT13/081, BT13/S07 |
| 338 | 2 | 2 | this unit has not become {STAND} this turn | inferred | exe: history of the last selected card 0x1402f1190 (RE note vgdd2-engine-conditions) | BT11/005, BT11/S05 |
| 210 | 2 | 6 | your opponent did not do the step before | inferred | UNVERIFIED | BT11/007, BT11/S07 |
| 45 | 2 | 84 | this ability called a card (to RC or GC), any earlier step (result type 3) | known | UNVERIFIED | BT12/002, BT12/S02 |
| 1050 | 2 | 0 | mod engine: a declaration starts (declare.c) | known | hook: declare.c | EB07/004, EB07/014 |
| 1051 | 2 | 0 | mod engine: the deck is back in order | known | hook: declare.c | EB07/004, EB07/014 |
| 1052 | 2 | 0 | mod engine: the revealed card has the declared name | known | hook: declare.c | EB07/004, EB07/014 |
| 1007 | 2 | 0 | mod engine: this unit has not done Legion yet | known | hook: legion.c | TD14/001, TD14/002 |
| 1013 | 2 | 0 | mod engine: your vanguard is in Legion | known | hook: legion.c:LEGION_COND_VC_LEGION | TD14/007, TD14/012 |
| 1061 | 2 | 0 | mod engine: your vanguard is {REST} | known | hook: eb09.c:EB09_COND_VC_REST | EB09/002, EB09/S02 |
| 1060 | 2 | 0 | mod engine: this unit's critical <cmp> count (eb09.c) | known | hook: eb09.c:EB09_COND_CRIT | EB09/003, EB09/S03 |
| 250 | 2 | 4 | it is the fourth battle of that turn or more | inferred | UNVERIFIED | BT15/008, BT15/S08 |
| 28 | 2 | 12 | this ability put a card into the deck (result type 0x24) | known | UNVERIFIED | BT15/014, BT15/S10 |
| 159 | 1 | 29 | the step before chose a card | inferred | UNVERIFIED | BT11/025 |
| 1053 | 1 | 0 | mod engine: the revealed card has not the declared name | known | hook: declare.c | EB07/004 |
| 300 | 1 | 3 | this unit is boosted by a <<clan count>> | known | UNVERIFIED | BT14/036 |
| 1006 | 1 | 0 | mod engine: this unit is in Legion (legion.c) | known | hook: legion.c | TD14/002 |
| 47 | 1 | 2 | no unit boosts in this battle | known | UNVERIFIED | EB09/020 |
| 59 | 1 | 3 | the step before chose a card ('if you do') | inferred | UNVERIFIED | EB09/035 |
| 102 | 1 | 10 | you rode by this ability | inferred | UNVERIFIED | BT15/012 |
| 11 | 1 | 20 | it is the Nth battle of that turn | known | UNVERIFIED | BT15/037 |

## condition join

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 21 | 440 |  |  | UNVERIFIED | BT11/008, BT11/018, BT11/088 |
| 2 | 2 | 287 |  |  | UNVERIFIED | BT11/088, BT13/093 |

## cost

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 297 | 1916 | CB | known | UNVERIFIED | BT10/002, BT10/003, BT10/006 |
| 3 | 86 | 411 | discard | known | UNVERIFIED | BT10/006, BT10/010, BT10/011 |
| 4 | 85 | 465 | this into soul | known | UNVERIFIED | BT10/024, BT10/026, BT10/038 |
| 2 | 76 | 1181 | SB | known | UNVERIFIED | BT10/004, BT10/005, BT10/013 |
| 34 | 28 | 3 | lock N of your rear-guards | known | UNVERIFIED | BT12/003, BT12/007, BT12/008 |
| 7 | 16 | 323 | retire | known | UNVERIFIED | BT11/012, BT11/013, BT11/076 |
| 11 | 13 | 97 | put on the bottom of the deck | known | UNVERIFIED | BT11/022, BT12/002, BT12/S02 |
| 6 | 9 | 98 | {REST} this unit | known | UNVERIFIED | BT12/055, BT12/058, BT13/096 |
| 12 | 8 | 44 | put into the drop zone (top N of the deck / this card) | known | UNVERIFIED | BT12/081, TD12/011, TD12/012 |
| 5 | 5 | 32 | reveal (this card / a matching card from hand) | known | UNVERIFIED | EB09/002, EB09/S02, BT15/052 |
| 9 | 2 | 142 | bind | known | UNVERIFIED | BT12/004, BT12/S04 |
| 20 | 2 | 5 | this card / unit on top of the deck | known | UNVERIFIED | BT14/042, EB09/014 |
| 10 | 2 | 4 | put on the top of the deck | known | UNVERIFIED | BT15/013, BT15/S09 |
| 15 | 1 | 15 | put a card from hand into the damage zone | known | UNVERIFIED | BT13/022 |

## zone high

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x21 | 892 | 5739 | this unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/001, BT10/002, BT10/003 |
| 0x1b | 606 | 5643 | select 0 of the step | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x2 | 476 | 3044 | vanguard | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/004, BT10/008 |
| 0x3 | 278 | 1489 | rear-guards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/004, BT10/007 |
| 0x1 | 235 | 761 | units (VC + RC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
| 0x0 | 221 | 2677 | no cards (a choice select) | known | UNVERIFIED | BT10/002, BT10/004, BT10/009 |
| 0x23 | 179 | 1150 | this card | known | UNVERIFIED | BT10/024, BT10/026, BT10/032 |
| 0x4 | 122 | 981 | hand | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/006, BT10/010, BT10/011 |
| 0x8 | 105 | 737 | soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/013, BT10/026, BT10/030 |
| 0x19 | 98 | 871 | top N of the deck | known | UNVERIFIED | BT10/003, BT10/012, BT10/033 |
| 0x1a | 89 | 1027 | looked-at cards | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/003, BT10/012, BT10/033 |
| 0x7 | 70 | 427 | damage zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/016, BT10/054, TD09/001 |
| 0x5 | 49 | 374 | deck | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/002, BT10/009, BT10/018 |
| 0x2b | 44 | 55 | the boosted unit | inferred | UNVERIFIED | BT10/047, BT10/056, BT10/057 |
| 0x1e | 31 | 380 | the cards this ability revealed | known | UNVERIFIED | BT11/022, BT11/088, EB07/004 |
| 0x25 | 22 | 102 | your units being attacked | known | UNVERIFIED | BT10/010, BT10/011, BT10/015 |
| 0xe | 21 | 258 | all your rear-guards (effect target) | inferred | UNVERIFIED | BT10/005, BT10/S05, BT11/004 |
| 0x29 | 19 | 51 | VC + RC | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT10/045, BT10/064, BT10/089 |
| 0x6 | 19 | 769 | drop | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/016, BT13/017, BT13/036 |
| 0x6b | 14 | 55 | the unit(s) this ability called | inferred | UNVERIFIED | TD10/001, BT12/041, BT12/093 |
| 0xc | 11 | 335 | all your units (effect target) | inferred | UNVERIFIED | BT11/002, BT11/010, BT11/S02 |
| 0x1f | 9 | 188 | units this ability called | known | UNVERIFIED | BT12/008, BT12/S08, BT13/017 |
| 0x2e | 8 | 90 | the event card | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/092, BT11/003, BT11/S03 |
| 0x4b | 8 | 15 | cards this ability bound | known | UNVERIFIED | EB07/009, BT13/002, BT13/010 |
| 0x9 | 6 | 205 | bind zone | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT13/010, BT13/025, BT13/050 |
| 0x20 | 5 | 84 | the attacking unit | known | exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers) | BT10/019, EB09/007, EB09/020 |
| 0x63 | 5 | 4 | all of a player's vanguards and rear-guards | known | UNVERIFIED | BT15/018, BT15/019, BT15/042 |
| 0x26 | 4 | 439 | you (player-level grant) | inferred | UNVERIFIED | BT11/007, BT11/S07, EB09/001 |
| 0x5f | 4 | 1 | guardians (GC) | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | TD12/001, TD13/012, BT14/004 |
| 0x86 | 4 | 14 | that unit, chosen by the ability that made this one | inferred | UNVERIFIED | BT13/020, BT13/041, BT13/101 |
| 0x30 | 2 | 77 | drop zone or soul | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/013, BT15/S09 |
| 0x79 | 1 | 5 | that (boosted) unit, delayed | inferred | UNVERIFIED | BT10/101 |
| 0x3f | 1 | 124 |  |  | UNVERIFIED | BT15/031 |
| 0x1c | 1 | 88 | select 1 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/081 |
| 0x1d | 1 | 45 | select 2 | known | exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors) | BT15/081 |

## zone low

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 0x1 | 1225 | 9990 | yours | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 0x95 | 150 | 13 | not the same clan as this card (Lord) | inferred | UNVERIFIED | BT10/001, BT10/003, BT10/004 |
| 0xe | 107 | 847 | opponent's | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/034, BT10/036, BT10/037 |
| 0x9 | 48 | 1528 | grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/009, BT10/067, BT10/S09 |
| 0x6 | 47 | 223 | other than this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/022, BT10/023, BT10/024 |
| 0x7 | 25 | 205 | front row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/008, BT10/S08, BT11/008 |
| 0xf | 24 | 56 | opponent's front row | known | hook: dzbt11_e2.c:B11E2_ZONE_ENERGY | BT10/005, BT10/036, BT10/095 |
| 0x3 | 24 | 324 | face down | known | UNVERIFIED | BT10/054, BT11/077, BT11/084 |
| 0x2 | 22 | 105 | face up | known | UNVERIFIED | BT11/002, BT11/025, BT11/026 |
| 0x18 | 17 | 29 | opponent's (the opponent chooses) | known | UNVERIFIED | BT10/007, BT10/S07, BT12/003 |
| 0x65 | 14 | 2 | opponent's locked cards (exe 0x1400b7d59) | known | exe: 0x1400b7d59 (the opponent's cards with the lock bit, card +0x5C bit 10) | BT12/005, BT12/033, BT12/065 |
| 0x11 | 12 | 450 | opponent's + grade compare | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/038, BT11/004, BT11/S04 |
| 0x93 | 9 | 2 | the opponent's unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (the opponent's unit in the current battle) | BT13/008, BT13/018, BT13/020 |
| 0x55 | 8 | 87 | the same name as this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT10/018, BT11/018, BT11/S12 |
| 0x4 | 3 | 5 | {REST} | known | exe: 0x1400b5fba (q+0x5ff rested; retail DZ-BT05/091 '{REST} cards') | BT11/093, BT11/096, BT11/098 |
| 0x10 | 3 | 13 | opponent's back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | TD11/001, BT12/005, BT12/S05 |
| 0xa | 3 | 81 | same column | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB08/002, EB08/005, EB08/S02 |
| 0x66 | 2 | 4 | any player's locked cards (exe 0x1400b7d71) | known | exe: 0x1400b7d71 (ANY player's cards with the lock bit; retail D-SS04/017 'any player's') | BT14/003, BT14/S03 |
| 0x2c | 2 | 62 | your unit(s) in the current battle (global battle list) | known | exe: 0x1400b7739 / matcher 0x14011d3e5 (your unit in the current battle, global list) | BT14/004, BT14/S04 |
| 0x1f | 2 | 14 | the same name as the card chosen in select 0 | known | UNVERIFIED | BT14/014, BT14/019 |
| 0x64 | 2 | 4 |  |  | exe: 0x1400b7d49 (your cards with the lock bit) | BT15/005, BT15/S05 |
| 0xfd | 2 | 0 |  |  | hook: dzbt11_e5.c:E5_ZONE_FIXED_TOTAL | BT15/007, BT15/S07 |
| 0xb | 1 | 78 | your other units in this unit's column | known | exe: 0x1400b5fc6 (q+0x61f same column + q+0x61d other than this card) | BT10/092 |
| 0x5d | 1 | 75 | not the same name as this card | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | BT14/089 |
| 0x8 | 1 | 45 | back row | known | exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors) | EB06/010 |

## filter

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 16 | 773 | 1015 | clan (only) | known | exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors) | BT10/001, BT10/003, BT10/004 |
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
| 0x2 | 172 | 1225 | choose and call to a circle | known | UNVERIFIED | BT10/002, BT10/003, BT10/009 |
| 0x5 | 12 | 122 | all of them | known | UNVERIFIED | BT12/012, BT12/092, BT12/097 |
| 0xc | 5 | 99 | ride from a zone | known | UNVERIFIED | BT10/085, BT12/001, BT12/S01 |
| 0x29 | 2 | 1 | N at random | known | UNVERIFIED | EB07/009, BT13/053 |
| 0x7 | 2 | 20 | choose one of your open RCs | known | UNVERIFIED | BT14/037, BT14/090 |
| 0x22 | 2 | 3 | call up to N with a grade sum limit | inferred | hook: dzbt11_e5.c:E5_MODE_TOTAL | BT15/007, BT15/S07 |
| 0x4 | 1 | 207 | choice between options | known | UNVERIFIED | EB07/034 |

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
| 1 | 680 | 3713 | power | known | UNVERIFIED | BT10/001, BT10/002, BT10/004 |
| 4 | 167 | 1248 | call to RC | known | UNVERIFIED | BT10/002, BT10/003, BT10/009 |
| 52 | 150 | 59 | cannot attack (Lord) | inferred | UNVERIFIED | BT10/001, BT10/003, BT10/004 |
| 12 | 99 | 1045 | shuffle | known | UNVERIFIED | BT10/002, BT10/009, BT10/018 |
| 5 | 85 | 1121 | draw | known | UNVERIFIED | BT10/004, BT10/013, BT10/014 |
| 15 | 81 | 451 | retire | known | UNVERIFIED | BT10/005, BT10/007, BT10/034 |
| 382 | 59 | 4 | CONT: this card is also a <<clan amount>> | known | UNVERIFIED | BT12/003, BT12/007, BT12/008 |
| 9 | 58 | 716 | look at the top N | known | UNVERIFIED | BT10/003, BT10/012, BT10/033 |
| 17 | 49 | 442 | {STAND} | known | UNVERIFIED | BT10/006, BT10/008, BT10/092 |
| 88 | 48 | 264 | give an AUTO/ACT (hidden row) | known | UNVERIFIED | BT10/004, BT10/008, BT10/019 |
| 3 | 47 | 247 | critical | known | UNVERIFIED | BT10/001, BT10/002, BT10/006 |
| 65 | 40 | 188 | delayed: end of that turn | known | UNVERIFIED | BT11/056, BT11/061, BT11/066 |
| 7 | 37 | 353 | Soul Charge | known | UNVERIFIED | BT10/004, BT10/016, BT10/029 |
| 41 | 33 | 312 | bottom of deck | known | UNVERIFIED | BT10/003, BT10/012, BT10/019 |
| 11 | 29 | 516 | reveal and put into hand | known | UNVERIFIED | BT10/033, BT11/042, BT11/058 |
| 128 | 25 | 29 | turn a damage card face up | inferred | UNVERIFIED | BT10/016, BT10/054, BT11/077 |
| 13 | 22 | 97 | cannot be hit until end of battle | known | UNVERIFIED | BT10/010, BT10/011, BT10/015 |
| 242 | 22 | 13 | lock | inferred | UNVERIFIED | TD11/001, TD11/005, BT12/005 |
| 137 | 20 | 35 | top of deck into damage | inferred | UNVERIFIED | BT11/001, BT11/022, BT11/025 |
| 10 | 19 | 452 | put into hand | known | UNVERIFIED | BT11/001, BT11/S01, EB07/001 |
| 28 | 17 | 169 | return to hand | known | UNVERIFIED | EB08/025, BT13/035, BT14/014 |
| 105 | 16 | 70 | return to the deck | inferred | UNVERIFIED | BT11/056, BT11/061, BT11/066 |
| 22 | 15 | 480 | put into soul | known | UNVERIFIED | BT10/013, BT10/S10, BT12/041 |
| 8 | 15 | 208 | reveal | known | UNVERIFIED | BT11/022, BT11/088, EB07/004 |
| 132 | 13 | 103 | ride (stand) | known | UNVERIFIED | BT10/067, BT10/085, BT11/090 |
| 27 | 12 | 273 | discard | known | UNVERIFIED | BT11/007, BT11/S07, BT13/002 |
| 2 | 11 | 547 | shield | known | UNVERIFIED | TD08/007, TD09/007, TD10/008 |
| 136 | 8 | 33 | call the matching revealed cards to GC at {REST} | inferred | UNVERIFIED | BT14/011, BT14/012, BT14/013 |
| 29 | 7 | 40 | call as {REST} to separate RCs | inferred | UNVERIFIED | BT12/012, BT12/022, BT14/041 |
| 39 | 7 | 114 | top of deck | known | UNVERIFIED | EB07/001, EB07/006, EB07/022 |
| 146 | 7 | 18 | cannot {STAND} during the next stand phase | known | UNVERIFIED | BT15/018, BT15/019, BT15/095 |
| 20 | 6 | 33 | put into the drop zone | known | UNVERIFIED | BT11/003, BT11/S03, BT13/001 |
| 25 | 5 | 164 | delayed: end of that battle | known | UNVERIFIED | BT10/019, BT10/100, BT10/101 |
| 94 | 5 | 6 | {REST} | known | UNVERIFIED | BT11/022, BT15/018, BT15/019 |
| 288 | 5 | 4 | CONT: power per same-clan card in soul | inferred | UNVERIFIED | BT12/007, BT12/015, BT12/S07 |
| 56 | 4 | 10 | CONT: power per matching rear-guard | inferred | UNVERIFIED | BT10/003, BT10/S03, BT15/003 |
| 49 | 4 | 119 | bind the top N of the deck | known | UNVERIFIED | BT12/029, BT13/010, BT13/024 |
| 270 | 4 | 9 | CONT: Restraint (cannot attack) | known | UNVERIFIED | EB07/008, EB08/010, EB09/019 |
| 271 | 4 | 8 | loses Restraint | known | UNVERIFIED | EB07/008, EB08/010, EB09/019 |
| 243 | 4 | 20 | bind face down | known | UNVERIFIED | EB07/009, BT13/002, BT13/053 |
| 71 | 3 | 42 | cannot intercept | inferred | UNVERIFIED | BT11/010, BT12/058, BT14/077 |
| 319 | 3 | 5 | the top card face down into the damage zone | known | UNVERIFIED | BT11/049, BT13/009, BT15/009 |
| 23 | 2 | 222 | drive +N | inferred | UNVERIFIED | BT11/003, BT11/S03 |
| 73 | 2 | 3 | your opponent cannot call to GC from hand this battle | inferred | UNVERIFIED | BT11/007, BT11/S07 |
| 530 | 2 | 0 | mod engine: repeat from step `amount` (bt12_e1.c) | known | hook: bt12_e1.c:B12_ACT_REPEAT | BT12/002, BT12/S02 |
| 257 | 2 | 1 | power per matching card in your bind zone | inferred | UNVERIFIED | BT12/004, BT12/S04 |
| 18 | 2 | 201 | give a CONT (hidden row) | known | UNVERIFIED | BT12/015, BT12/S09 |
| 520 | 2 | 0 | mod engine: declare the chosen card's name | known | hook: declare.c:DECLARE_ACTION | EB07/004, EB07/014 |
| 313 | 2 | 7 | loses Twin Drive!! | known | UNVERIFIED | EB08/005, EB09/004 |
| 247 | 2 | 9 | unlock | inferred | UNVERIFIED | BT14/003, BT14/S03 |
| 334 | 2 | 3 | CONT: power per your open RC | inferred | UNVERIFIED | BT14/008, BT14/S08 |
| 80 | 2 | 9 | CONT: power per opponent's open RC | inferred | UNVERIFIED | BT14/008, BT14/S08 |
| 75 | 2 | 16 | move to the chosen open RC | known | UNVERIFIED | BT14/037, BT14/090 |
| 442 | 2 | 0 | mod engine: record the Legion | known | hook: legion.c | TD14/001, TD14/002 |
| 441 | 2 | 0 | mod engine: Legion mate (legion.c) | known | hook: legion.c | TD14/001, TD14/002 |
| 281 | 2 | 2 | CONT: no grade 0 to GC during this unit's battle | inferred | UNVERIFIED | EB09/001, EB09/S01 |
| 26 | 2 | 17 | deal N damage to the chosen vanguard | inferred | UNVERIFIED | BT15/002, BT15/S02 |
| 31 | 1 | 10 | heal | inferred | hook: dzbt11_e3.c:B3_ACT_HEAL | BT11/025 |
| 315 | 1 | 2 |  |  | UNVERIFIED | BT11/102 |
| 440 | 1 | 0 | mod engine: nullify 'cannot be hit' | known | hook: vgdd2_engine.c (nullifies 'cannot be hit') | TD12/001 |
| 167 | 1 | 44 | ride as rest | known | UNVERIFIED | BT13/029 |
| 138 | 1 | 5 | exchange the positions of two rear-guards | inferred | UNVERIFIED | BT13/039 |
| 561 | 1 | 0 |  |  | hook: winaction.c:WIN_ACTION | BT15/000 |
| 560 | 1 | 0 | mod engine: opponent's locked cards stay locked (nounlock.c) | known | hook: nounlock.c:NOUNLOCK_ACTION | BT15/000 |
| 174 | 1 | 64 |  |  | UNVERIFIED | BT15/031 |
| 562 | 1 | 0 |  |  | hook: facedown.c:FACEDOWN_ACTION | BT15/031 |
| 563 | 1 | 0 |  |  | hook: redirect.c:RD_ACTION | BT15/032 |

## duration

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 2 | 380 | 1678 | until end of that battle | known | UNVERIFIED | BT10/001, BT10/002, BT10/008 |
| 1 | 307 | 2830 | until end of turn | known | UNVERIFIED | BT10/001, BT10/004, BT10/005 |
| 524288 | 81 | 685 | during your turn (CONT) | inferred | UNVERIFIED | BT10/003, BT10/065, BT10/070 |
| 4 | 7 | 87 | until end of the opponent's next turn | known | UNVERIFIED | BT15/018, BT15/019, BT15/095 |
| 65536 | 2 | 28 | during the battle this unit attacks (CONT) | known | UNVERIFIED | EB09/001, EB09/S01 |

## circle

| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |
|---|---:|---:|---|---|---|---|
| 1 | 565 | 2072 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/001, BT10/002, BT10/003 |
| 2 | 490 | 3561 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT10/012, BT10/014, BT10/016 |
| 7 | 8 | 55 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/081, TD12/011, TD12/012 |
| 6 | 4 | 68 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | EB09/002, EB09/S02 |
| 10 | 1 | 38 |  |  | exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors) | BT12/097 |
| 19 | 1 | 3 |  |  | UNVERIFIED | BT13/009 |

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
| cost | 1 | zone high = 0 | 1 |
| action | 242 | target high = 46 | 1 |
| cost | 20 | zone high = 33 | 1 |
| condition | 5 | zone = 0x2e0006 | 1 |
| event | 165 | event hi = 5 | 1 |
| condition | 7 | zone = 0x1005d | 1 |
| condition | 5 | zone = 0x290001 | 1 |
| action | 174 | target high = 25 | 1 |
| action | 242 | target high = 31 | 1 |

## Card specs marked GUESS / APPROX (sets/*/_data/coverage.md)

85 abilities. Not proven in game until checked.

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
| BT13/035 | 1 | APPROX: the game has no 'a card was locked' event: an ACT once a turn while a card is locked, instead of an AUTO at the moment of the lock |
| BT13/042 | 0 | GUESS to test: the drop zone + two filters on a type 0xB cost; the game may pick the order |
| BT13/050 | 0 | APPROX: the game has no 'card put into the bind zone' event: +2000 while the cards are there on your turn, at most +8000, also for cards bound earlier |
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
| BT14/003 | 0 | APPROX: you choose which locked cards to unlock (any player's: pick your own ones to match the card) |
| BT14/004 | 1 | APPROX: every such guardian goes to the soul (the card: one per battle); GUESS to test: action 88 from a CONT onto GC units |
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
| BT14/056 | 0 | GUESS to test: event 307 from VC/RC; 'hits a vanguard' checked as 'the opponent's vanguard is being attacked' |
| BT14/061 | 0 | GUESS to test: cost 0xB from the drop zone (BT13/042 Racoon is the same guess) |
| BT14/063 | 1 | APPROX: 'a vanguard with Ezel': the boosted unit with Ezel (Ezel rear-guards count too) |
| BT14/069 | 0 | GUESS to test: event 193 with a name filter (D-BT08/027#1 used 193 for its own card) |
| BT14/072 | 0 | GUESS to test: event 193 with a name filter (D-BT08/027#1 used 193 for its own card) |
| BT14/074 | 0 | GUESS to test: cost 0xB from the drop zone (BT13/042 Racoon is the same guess) |
| BT14/089 | 0 | GUESS to test: zone low 0x5d ('has a namesake') counted on your units instead of comparing with the boosted unit |
| BT15/000 | 3 | GUESS to test: action 382 on other units through a filtered target |
| BT15/003 | 0 | APPROX: fires on any placement of Blaster Blade Liberator on RC, not only from the deck (no such event) |
| BT15/003 | 1 | APPROX: locked rear-guards go with 0x30001 only if the zone lists them; 'in any order' is the deck's order |
| BT15/005 | 0 | APPROX: zone 0x10066 counts any player's locked cards; 'lock one or more' = lock one as the cost plus up to four |
| BT15/006 | 1 | GUESS to test: action 382 on other units through a filtered target |
| BT15/007 | 0 | GUESS to test: the sum-of-grades select with a fixed grade (retail's only use has grade 0 = a chosen card's grade) |
| BT15/010 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/015 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/016 | 0 | APPROX: no 'a card was locked' event: +3000 while any card is locked on your turn, instead of +3000 per lock |
| BT15/017 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/019 | 0 | GUESS to test: 0x29000e as an effect target |
| BT15/020 | 1 | GUESS to test: action 136 on a filtered revealed-card list (as BT14's Quintet Walls) |
| BT15/027 | 0 | APPROX: four rear-guards at most count (five would give +20000) |
| BT15/028 | 1 | APPROX: the found card passes through the hand; step 1 also offers a Blaster Blade Liberator that was already in the hand when the search found none (up to one: it can be declined) |
| BT15/033 | 0 | APPROX: counts your rear-guards with Я, not different card names; four at most |
| BT15/050 | 0 | GUESS to test: cost 0xB on a chosen rear-guard (as BT14/002) |
| BT15/070 | 0 | APPROX: counts rear-guards with Я, not different card names |
| BT15/072 | 0 | APPROX: counts your rear-guards with Я, not different card names; four at most |
| BT15/078 | 0 | APPROX: 'another of your units' is any (event 395 with a name-part filter) |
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

UNVERIFIED: 189, exe: 65, hook: 27
