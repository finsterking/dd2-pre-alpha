Decks: 290 Star-vader, Chaos Breaker Dragon (vintage); 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage); 432 Sword Saint Knight Dragon Emperor, Gramgrace Sieg (standard); 34 For One's Precious Thing, Rorowa (standard) (+ the Plant / Momokke tokens and the Dragontree marker their rows create)

#### Ability kinds (header +0x08)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 0 | hidden row (given / delayed) | 12 | BT06/006#2, BT08/099#1, BT09/008#3, D-BT11/014#3 +8 | yes |
| 1 | CONT | 25 | BT06/006#1, BT06/020#0, BT09/008#1, BT09/008#2 +21 | yes |
| 2 | AUTO | 49 | BT06/007#0, BT06/019#0, BT06/020#1, BT06/038#0 +45 | yes |
| 3 | ACT | 13 | BT06/006#0, BT06/094#1, BT06/096#0, BT09/008#0 +9 | yes |
| 4 | order | 3 | D-BT08/033#1, D-PR/262#0, D-SS11/045#1 | yes |
| 5 | trigger text (over trigger) | 2 | D-BT01/025#0, D-SS05/002#0 | yes |

#### Keywords (header +0x18)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | Sentinel (deck-building marker) | 4 | BT06/020#0, BT12/014#0, D-BT01/052#0, D-BT06/050#0 | yes |
| 10 | {i:27}-X gate: your vanguard is a {i:27} with X in its name | 8 | D-BT05/012#2, D-BT05/013#1, D-BT05/018#1, D-BT05/053#1 +4 | yes |
| 17 | Regalis Piece: once per fight | 2 | D-BT08/033#1, D-SS11/045#1 | yes |
| 26 | Limit Break N gate | 6 | BT06/006#0, BT09/008#0, BT12/005#0, BT12/005#3 +2 | yes |

#### Trigger events (triggers[].event, low half)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | placed on VC | 5 | BT06/007#0, BT06/019#0, BT06/039#0, BT08/099#0 +1 | yes |
| 2 | placed on RC | 7 | BT06/007#0, BT06/019#0, BT06/039#0, BT08/099#0 +3 | yes |
| 3 | this unit attacks | 6 | BT09/039#0, D-BT05/013#1, D-BT11/014#1, D-SS06/007#1 +2 | yes |
| 4 | placed by riding on a named card | 2 | D-BT05/088#0, D-BT11/014#0 | yes |
| 5 | rode upon | 6 | BT06/094#0, D-BT05/090#0, D-BT13/083#0, D-BT13/087#0 +2 | yes |
| 6 | placed on GC | 4 | BT06/020#1, BT12/014#1, D-BT01/052#1, D-BT06/050#1 | yes |
| 7 | this unit boosts | 1 | D-PR/707#0 | yes |
| 11 | end of the battle this unit attacked | 2 | D-BT05/018#1, D-PR/386#0 | yes |
| 12 | this unit attacks a vanguard | 2 | D-PR/1081#1, TD11/001#1 | yes |
| 13 | put into the order zone | 1 | D-PR/262#1 | yes |
| 14 | this unit's attack hits a vanguard | 1 | BT06/038#0 | yes |
| 16 | delayed: end of that battle | 1 | D-PR/707#1 | yes |
| 19 | placed on RC from hand | 1 | DZ-BT02/037#0 | yes |
| 21 | end of the battle this unit boosted | 2 | D-BT03/047#0, D-BT03/054#0 | yes |
| 30 | an attack this unit boosted hits a vanguard | 1 | BT12/071#1 | yes |
| 35 | delayed / given: end of that turn | 3 | BT08/099#1, D-BT11/014#4, DZ-DD2/001#4 | yes |
| 41 | this unit boosts a vanguard | 1 | TD09/012#0 | yes (inferred) |
| 58 | beginning of your main phase | 1 | D-BT08/011#0 | yes |
| 94 | end of the battle your named unit attacked (from hand) | 1 | D-BT08/011#1 | yes (inferred) |
| 100 | this vanguard is attacked | 1 | D-BT05/012#1 | yes (inferred) |
| 117 | your vanguard is placed in the ride phase | 1 | D-BT05/018#0 | yes (inferred) |
| 144 | retired from RC | 1 | D-BT11/014#3 | yes (inferred) |
| 213 | your rear-guard is placed in front of this unit | 1 | D-BT09/012#1 | yes (inferred) |
| 239 | your unit in the center column attacks | 1 | D-SS06/007#0 | yes (inferred) |
| 242 | a locked card is unlocked (mod 0x101: opponent's, their end phase) | 1 | BT13/007#0 | yes |
| 309 | placed on RC from hand outside the battle phase | 1 | DZ-SS01/014#0 | yes (inferred) |
| 330 | forerunner (same clan rides this) | 1 | BT12/071#0 | yes |
| 357 | end of the battle your back row rear-guard attacked | 1 | DZ-DD2/001#2 | yes (inferred) |
| 590 | mod engine: your opponent's rear-guard is locked by your card (bt12_e1.c) | 1 | BT12/068#0 | yes |

#### Condition kinds

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | you went second | 2 | D-BT05/090#0, D-SS06/004#0 | yes |
| 5 | a matching card is in the zone | 32 | BT06/007#0, BT06/019#0, BT06/038#0, BT06/039#0 +28 | yes |
| 6 | no matching card in the zone | 3 | D-BT05/013#0, D-BT05/018#0, D-BT08/011#0 | yes |
| 7 | number of matching cards compared with count | 8 | BT12/005#0, BT12/005#3, D-BT01/052#1, D-BT06/050#1 +1 | yes |
| 9 | you persona rode this turn | 1 | D-PR/690#0 | yes |
| 22 | you played an order this turn | 1 | D-PR/707#0 | yes |
| 24 | your damage >= your opponent's (heal) | 1 | D-BT01/025#0 | yes (inferred) |
| 33 | this ability did not call a card | 2 | D-BT13/083#0, D-BT13/087#0 | yes (inferred) |
| 43 | more rear-guards than your opponent | 1 | D-PR/707#0 | yes |
| 58 | the step before was not done ('instead') | 1 | D-PR/1081#1 | yes (inferred) |
| 80 | this ability put a card into soul | 1 | DZ-DD2/001#2 | yes (inferred) |
| 83 | this unit is on the back row center | 1 | D-PR/1081#1 | yes |
| 97 | you did not ride this turn | 1 | D-BT08/033#1 | yes |
| 162 | your opponent has a locked card | 1 | BT13/015#0 | yes (inferred) |
| 164 | your center column attacked N+ times this turn | 1 | D-SS06/007#1 | yes (inferred) |
| 215 | your vanguard was placed in the ride phase this turn | 1 | D-PR/690#0 | yes |
| 217 | you did not play an order this turn | 1 | DZ-BT02/037#0 | yes |
| 222 | you have a vanguard/rear-guard not of clan <count> | 1 | BT06/006#1 | yes (inferred) |
| 1062 | mod engine: the unlocked unit can still be reached (unlocktarget.c) | 1 | BT13/007#0 | yes |

#### Cost types (cost low half)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | CB | 15 | BT06/006#0, BT06/019#0, BT06/094#1, BT08/099#0 +11 | yes |
| 2 | SB | 6 | BT13/007#0, D-BT05/012#0, D-BT05/013#1, D-PR/386#0 +2 | yes |
| 3 | discard | 5 | BT06/020#1, BT12/014#1, BT13/007#1, D-PR/386#0 +1 | yes |
| 4 | this into soul | 7 | BT06/094#1, BT06/096#0, BT12/071#1, D-BT03/047#0 +3 | yes |
| 7 | retire | 3 | D-BT05/053#0, D-PR/262#0, D-PR/707#1 | yes |
| 9 | bind | 1 | D-BT11/014#1 | yes |
| 19 | retire 1+ token units | 2 | D-BT05/012#1, D-BT05/T01#0 | yes (inferred) |
| 22 | SB 1+ | 1 | D-BT05/018#1 | yes (inferred) |
| 29 | retire a named RG and a token | 1 | D-BT08/011#1 | yes (inferred) |
| 36 | EB | 2 | D-PR/1081#0, DZ-DD2/001#1 | yes |
| 40 | reveal N cards of different grades | 2 | D-BT13/083#0, D-BT13/087#0 | yes (inferred) |

#### Effect actions

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | power | 32 | BT06/006#0, BT06/006#1, BT06/096#0, BT09/008#0 +24 | yes |
| 2 | shield | 3 | D-BT04/054#0, D-BT04/059#0, D-PR/690#1 | yes |
| 3 | critical | 6 | BT09/008#0, D-BT01/025#0, D-BT11/014#1, D-SS05/002#0 +1 | yes |
| 4 | call to RC | 18 | BT06/094#0, BT12/071#0, BT13/015#0, D-BT05/012#0 +12 | yes |
| 5 | draw | 10 | BT12/071#1, BT13/007#0, D-BT01/025#0, D-BT05/090#0 +6 | yes |
| 9 | look at the top N | 5 | BT06/094#1, D-BT13/083#0, D-BT13/087#0, D-PR/707#1 +1 | yes |
| 10 | put into hand | 4 | D-BT05/018#1, D-PR/707#1, D-SS05/002#0, DZ-SS01/014#0 | yes |
| 11 | reveal and put into hand | 2 | BT06/094#1, D-PR/262#1 | yes |
| 12 | shuffle | 8 | BT06/094#1, BT08/099#1, BT13/015#0, D-BT13/083#0 +4 | yes |
| 13 | cannot be hit until end of battle | 4 | BT06/020#1, BT12/014#1, D-BT01/052#1, D-BT06/050#1 | yes |
| 14 | rear-guards cannot be chosen by the opponent | 1 | D-SS11/045#3 | yes (inferred) |
| 15 | retire | 2 | BT06/019#0, BT13/007#0 | yes |
| 18 | give a CONT (hidden row) | 6 | BT06/006#0, BT09/008#0, D-SS11/045#1, DZ-BT02/037#0 +1 | yes |
| 21 | can attack from the back row | 2 | D-BT05/T01#1, DZ-DD2/001#3 | yes (inferred) |
| 22 | put into soul | 3 | D-BT05/018#1, D-SS11/045#1, DZ-DD2/001#2 | yes |
| 23 | drive +N | 2 | D-PR/1081#1, D-PR/386#0 | yes (inferred) |
| 25 | delayed: end of that battle | 1 | D-PR/707#0 | yes |
| 27 | discard | 4 | D-BT01/052#1, D-BT06/050#1, DZ-BT02/037#0, DZ-SS01/014#0 | yes |
| 31 | heal | 1 | D-BT01/025#0 | yes (inferred) |
| 39 | top of deck | 1 | DZ-SS01/014#0 | yes |
| 41 | bottom of deck | 1 | D-PR/707#1 | yes |
| 52 | cannot attack (Lord) | 4 | BT09/008#2, BT12/005#2, BT13/007#2, TD11/001#2 | yes (inferred) |
| 58 | battles every front row unit | 2 | BT06/006#2, BT09/008#3 | yes (inferred) |
| 65 | delayed: end of that turn | 2 | BT08/099#0, D-BT11/014#1 | yes |
| 71 | cannot intercept | 2 | BT06/007#0, BT06/039#0 | yes (inferred) |
| 88 | give an AUTO/ACT (hidden row) | 2 | D-BT11/014#0, DZ-DD2/001#2 | yes |
| 105 | return to the deck | 1 | BT08/099#1 | yes (inferred) |
| 114 | +N power for each card paid | 2 | D-BT05/012#1, D-BT05/T01#0 | yes (inferred) |
| 128 | turn a damage card face up | 1 | BT06/038#0 | yes (inferred) |
| 132 | ride (stand) | 1 | D-PR/690#0 | yes |
| 135 | gets the power of the chosen unit | 1 | D-BT05/013#1 | yes (inferred) |
| 137 | top of deck into damage | 1 | BT08/099#0 | yes (inferred) |
| 160 | persona ride also powers the back row | 1 | DZ-DD2/001#0 | yes (inferred) |
| 167 | ride as rest | 1 | D-BT11/014#4 | yes |
| 178 | can be played from drop | 1 | DZ-BT02/037#1 | yes (inferred) |
| 179 | to the deck bottom instead of the drop | 1 | DZ-BT02/037#1 | yes (inferred) |
| 208 | activate persona ride | 2 | D-BT08/033#1, D-BT11/014#0 | yes (inferred) |
| 209 | power + the retired token's power | 1 | D-BT08/011#1 | yes (inferred) |
| 221 | put a Dragontree marker | 1 | D-BT09/012#0 | yes (inferred) |
| 242 | lock | 4 | BT12/005#1, BT13/007#1, TD11/001#0 | yes (inferred) |
| 280 | rear-guards cannot be moved by the opponent | 1 | D-SS11/045#3 | yes (inferred) |
| 287 | you cannot persona ride this turn | 1 | D-PR/690#0 | yes (inferred) |

#### Selector zones, high half (what is searched)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 0x0 | no cards (a choice select) | 1 | D-PR/1081#1 | yes |
| 0x1 | units (VC + RC) | 23 | BT06/096#0, BT09/008#2, BT12/005#0, BT12/005#2 +11 | yes |
| 0x2 | vanguard | 29 | BT06/007#0, BT06/019#0, BT06/038#0, BT06/039#0 +24 | yes |
| 0x3 | rear-guards | 17 | BT06/007#0, BT06/019#0, BT06/039#0, BT12/005#1 +12 | yes |
| 0x4 | hand | 11 | BT06/020#1, BT12/014#1, BT13/007#1, D-BT01/052#1 +5 | yes |
| 0x5 | deck | 4 | BT13/015#0, D-PR/262#1, D-PR/690#0, DZ-BT02/037#0 | yes |
| 0x6 | drop | 3 | D-SS05/002#0, DZ-SS01/014#0 | yes |
| 0x7 | damage zone | 5 | BT06/038#0, BT08/099#1, D-BT01/025#0, TD09/012#0 | yes |
| 0x8 | soul | 3 | BT09/008#1, D-BT05/018#1, D-BT11/014#1 | yes |
| 0xc | all your units (effect target) | 2 | D-BT01/025#0, D-PR/262#2 | yes (inferred) |
| 0xd | all your vanguards (effect target) | 1 | D-SS11/045#2 | yes (inferred) |
| 0xe | all your rear-guards (effect target) | 2 | D-SS11/045#3 | yes (inferred) |
| 0x19 | top N of the deck | 6 | BT06/094#1, BT08/099#0, D-BT13/083#0, D-BT13/087#0 +2 | yes |
| 0x1a | looked-at cards | 8 | BT06/094#1, D-BT13/083#0, D-BT13/087#0, D-PR/707#1 +1 | yes |
| 0x1b | select 0 of the step | 57 | BT06/007#0, BT06/019#0, BT06/020#1, BT06/038#0 +40 | yes |
| 0x1c | select 1 | 1 | DZ-SS01/014#0 | yes |
| 0x1d | select 2 | 1 | DZ-SS01/014#0 | yes |
| 0x1f | units this ability called | 2 | D-BT08/011#1, D-BT11/014#0 | yes |
| 0x20 | the attacking unit | 1 | DZ-DD2/001#2 | yes |
| 0x21 | this unit | 43 | BT06/006#0, BT06/006#1, BT06/006#2, BT06/094#1 +33 | yes |
| 0x23 | this card | 11 | BT06/094#0, BT12/071#0, D-BT05/018#0, D-BT08/011#1 +6 | yes |
| 0x25 | your units being attacked | 4 | BT06/020#1, BT12/014#1, D-BT01/052#1, D-BT06/050#1 | yes |
| 0x26 | you (player-level grant) | 5 | D-PR/690#0, D-SS11/045#1, DZ-DD2/001#0, DZ-DD2/001#2 | yes (inferred) |
| 0x28 | a token / marker to create | 8 | D-BT05/012#0, D-BT05/013#0, D-BT05/053#0, D-BT05/088#0 +4 | yes |
| 0x29 | VC + RC | 1 | BT06/006#1 | yes |
| 0x2b | the boosted unit | 1 | TD09/012#0 | yes (inferred) |
| 0x2e | the event card | 2 | BT13/007#0, D-SS06/007#0 | yes |
| 0x4d | units on this circle (marker) | 1 | D-BT09/T03#0 | yes (inferred) |
| 0x55 | the chosen unit and this unit | 1 | D-BT11/014#1 | yes (inferred) |
| 0x5d | bound for this cost | 1 | D-BT11/014#4 | yes |
| 0x7c | the card the previous effect moved | 1 | DZ-BT02/037#0 | yes (inferred) |

#### Selector zones, low half (qualifier)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 0x0 | no qualifier | 133 | BT06/006#0, BT06/006#1, BT06/006#2, BT06/007#0 +75 | yes |
| 0x1 | yours | 79 | BT06/006#1, BT06/007#0, BT06/019#0, BT06/020#1 +55 | yes |
| 0x6 | other than this card | 1 | D-BT05/T01#0 | yes |
| 0x7 | front row | 6 | BT12/005#0, BT12/005#3, D-BT01/025#0 | yes |
| 0x8 | back row | 1 | D-PR/262#2 | yes |
| 0x9 | grade compare | 8 | BT13/015#0, D-BT09/054#0, D-BT13/083#0, D-BT13/087#0 +4 | yes |
| 0xa | same column | 2 | D-BT05/013#1, D-BT05/T01#1 | yes |
| 0xe | opponent's | 5 | BT06/007#0, BT06/019#0, BT06/039#0, BT13/007#1 +1 | yes |
| 0xf | opponent's front row | 1 | TD11/001#0 | yes |
| 0x10 | opponent's back row | 2 | BT12/005#1, TD11/001#0 | yes |
| 0x11 | opponent's + grade compare | 5 | D-BT04/054#0, D-BT04/059#0, D-BT08/011#1, D-PR/386#0 +1 | yes |
| 0x34 | same grade as the sum paid for the cost | 1 | D-BT05/018#1 | yes (inferred) |
| 0x37 | back row center | 1 | DZ-DD2/001#1 | yes |
| 0x50 | with the persona ride icon | 1 | D-BT08/033#1 | yes (inferred) |
| 0x65 | opponent's locked cards | 5 | BT12/005#0, BT12/005#3 | yes (inferred) |
| 0x6c | no Regalis Piece (keyword 17) | 1 | DZ-BT02/037#0 | yes |
| 0x95 | not the same clan as this card (Lord) | 4 | BT09/008#2, BT12/005#2, BT13/007#2, TD11/001#2 | yes (inferred) |

#### Filter types (low half; high half 2 = OR with the next pair)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | same name as card id | 16 | BT09/008#1, D-BT05/012#0, D-BT05/013#0, D-BT05/053#0 +8 | yes |
| 2 | name part | 23 | BT09/039#0, BT13/007#0, BT13/007#1, BT13/015#0 +17 | yes |
| 4 | normal / trigger / token unit | 3 | D-BT05/012#1, D-BT05/013#1, D-PR/262#2 | yes |
| 5 | order type | 1 | DZ-SS01/014#0 | yes |
| 8 | has keyword | 2 | BT12/071#1, D-BT11/014#1 | yes |
| 10 | unit / order card | 3 | D-BT13/083#0, D-BT13/087#0, DZ-BT02/037#0 | yes |
| 16 | clan (only) | 23 | BT06/007#0, BT06/019#0, BT06/020#1, BT06/038#0 +14 | yes |
| 18 | grade >= | 1 | BT06/094#1 | yes |
| 19 | grade <= | 1 | BT06/019#0 | yes |

#### Select number modes (low half)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | choose N (chooser 256: up to N) | 37 | BT06/007#0, BT06/019#0, BT06/020#1, BT06/038#0 +27 | yes |
| 2 | choose and call to a circle | 18 | BT06/094#0, BT12/071#0, BT13/015#0, D-BT05/012#0 +12 | yes |
| 4 | choice between options | 2 | DZ-SS01/014#0 | yes |
| 12 | ride from a zone | 1 | D-BT11/014#4 | yes |
| 22 | put a marker on a circle | 1 | D-BT09/012#0 | yes (inferred) |

#### Effect durations

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 0 | permanent (CONT) / one-shot | 91 | BT06/006#1, BT06/006#2, BT06/019#0, BT06/038#0 +58 | yes |
| 1 | until end of turn | 32 | BT06/006#0, BT06/007#0, BT06/039#0, BT06/096#0 +17 | yes |
| 2 | until end of that battle | 15 | BT06/020#1, BT09/039#0, BT12/014#1, D-BT01/052#1 +10 | yes |
| 4 | until end of the opponent's next turn | 3 | D-BT11/014#0, D-SS11/045#1 | yes |
| 0x80000 | during your turn (CONT) | 8 | BT12/005#0, BT12/005#3, D-BT09/T03#0, D-PR/262#2 +1 | yes (inferred) |

#### Cards whose text has more paragraphs than ability rows (hard-coded FightAbility classes)

| card | name | paragraphs | rows | vgsim |
|---|---|---|---|---|
| DZ-BT01/011 | Divine Sister, Biscotti | 2 | 0 | yes: 2 hand-written in hardcoded.py |
| DZ-SS01/015 | Flame Leaf Chaotic Dance, Hakusui&Remred | 1 | 0 | yes: 1 hand-written in hardcoded.py |
| DZ-BT01/014 | Sea Rumble Brave Shooter | 2 | 0 | yes: 2 hand-written in hardcoded.py |

Summary: action yes 42, condition yes 19, cost yes 11, duration yes 5, event yes 29, filter yes 9, keyword yes 4, kind yes 6, select mode yes 5, zone high yes 31, zone low yes 17
