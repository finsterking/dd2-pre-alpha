Decks: 290 Star-vader, Chaos Breaker Dragon (vintage); 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage); 432 Sword Saint Knight Dragon Emperor, Gramgrace Sieg (standard); 34 For One's Precious Thing, Rorowa (standard)

### Ability kinds (header +0x08)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 0 | hidden helper row (granted/delayed) | 12 | BT06/006#2, BT08/099#1, BT09/008#3, D-BT11/014#3 +8 | no |
| 1 | CONT | 23 | BT06/006#1, BT06/020#0, BT09/008#1, BT09/008#2 +19 | no |
| 2 | AUTO | 49 | BT06/007#0, BT06/019#0, BT06/020#1, BT06/038#0 +45 | partial (8/49: forerunner, sentinel_cost, sentinel_then, starter_draw) |
| 3 | ACT | 12 | BT06/006#0, BT06/094#1, BT06/096#0, BT09/008#0 +8 | no |
| 4 | order | 3 | D-BT08/033#1, D-PR/262#0, D-SS11/045#1 | partial (order rules and simple costs; effect stub) |
| 5 | trigger text | 2 | D-BT01/025#0, D-SS05/002#0 | no (trigger icons are rules; the text is a stub) |

### Keywords (header +0x18)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | Sentinel | 4 | BT06/020#0, BT12/014#0, D-BT01/052#0, D-BT06/050#0 | yes |
| 10 | {i:27} Regalis seeker: active if your vanguard is a {i:27} named X (D-BT05) | 7 | D-BT05/012#2, D-BT05/013#1, D-BT05/018#1, D-BT05/053#1 +3 | no |
| 17 | Regalis Piece order ({i:31}, once per fight) | 2 | D-BT08/033#1, D-SS11/045#1 | no |
| 26 | active with N damage (Limit Break N) | 6 | BT06/006#0, BT09/008#0, BT12/005#0, BT12/005#3 +2 | yes (gate applied; the gated abilities are stubs) |

### Trigger events (triggers[].event, low half)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | placed on VC | 5 | BT06/007#0, BT06/019#0, BT06/039#0, BT08/099#0 +1 | no |
| 2 | placed on RC | 7 | BT06/007#0, BT06/019#0, BT06/039#0, BT08/099#0 +3 | no |
| 3 | this unit attacks | 6 | BT09/039#0, D-BT05/013#1, D-BT11/014#1, D-SS06/007#1 +2 | no |
| 4 | placed by riding on a named card | 2 | D-BT05/088#0, D-BT11/014#0 | no |
| 5 | rode upon | 6 | BT06/094#0, D-BT05/090#0, D-BT13/083#0, D-BT13/087#0 +2 | partial (3/6: forerunner, starter_draw) |
| 6 | placed on GC | 4 | BT06/020#1, BT12/014#1, D-BT01/052#1, D-BT06/050#1 | yes (sentinel_cost, sentinel_then) |
| 7 | this unit boosts | 1 | D-PR/707#0 | no |
| 11 | this unit is attacked | 2 | D-BT05/018#1, D-PR/386#0 | no |
| 12 | attacks a vanguard | 2 | D-PR/1081#1, TD11/001#1 | no |
| 13 | set order put into the order zone | 1 | D-PR/262#1 | no |
| 14 | attack hits a vanguard | 1 | BT06/038#0 | no |
| 16 | delayed: at the end of that battle | 1 | D-PR/707#1 | no |
| 19 | placed on RC from hand | 1 | DZ-BT02/037#0 | no |
| 21 | end of the battle this unit boosted | 2 | D-BT03/047#0, D-BT03/054#0 | no |
| 30 | hits a vanguard in a battle this unit boosted | 1 | BT12/071#1 | no |
| 35 | delayed: at the end of that turn | 3 | BT08/099#1, D-BT11/014#4, DZ-DD2/001#4 | no |
| 41 | boosts a vanguard (TD09/012) | 1 | TD09/012#0 | no |
| 58 | beginning of your main phase | 1 | D-BT08/011#0 | no |
| 94 | end of the battle your named unit attacked, from hand (D-BT08/011) | 1 | D-BT08/011#1 | no |
| 100 | this vanguard is attacked (D-BT05/012) | 1 | D-BT05/012#1 | no |
| 117 | your grade 3+ vanguard is placed in the ride phase, from drop (D-BT05/018) | 1 | D-BT05/018#0 | no |
| 144 | retired from RC | 1 | D-BT11/014#3 | no |
| 213 | your rear-guard is placed in front of this unit (D-BT09/012) | 1 | D-BT09/012#1 | no |
| 239 | your grade 3+ unit in the center column attacks (D-SS06/007) | 1 | D-SS06/007#0 | no |
| 242 | opponent's locked card is unlocked (BT13/007) | 1 | BT13/007#0 | no |
| 309 | placed on RC from hand outside the battle phase (DZ-SS01/014) | 1 | DZ-SS01/014#0 | no |
| 330 | Forerunner (same clan rides this) | 1 | BT12/071#0 | yes (forerunner) |
| 357 | end of the battle your back row rear-guard attacked (DZ-DD2/001) | 1 | DZ-DD2/001#2 | no |
| 590 | opponent's rear-guard is locked by your card (BT12/068) | 1 | BT12/068#0 | no |

### Condition kinds (steps[].conditions[].kind)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | you went second | 2 | D-BT05/090#0, D-SS06/004#0 | yes (starter_draw) |
| 5 | you have a ... (zone has a matching card) | 30 | BT06/007#0, BT06/019#0, BT06/038#0, BT06/039#0 +26 | no |
| 6 | you do not have a ... | 3 | D-BT05/013#0, D-BT05/018#0, D-BT08/011#0 | no |
| 7 | N or more cards in a zone | 8 | BT12/005#0, BT12/005#3, D-BT01/052#1, D-BT06/050#1 +1 | partial (2/8: sentinel_then) |
| 9 | you persona rode | 1 | D-PR/690#0 | no |
| 22 | you played an order this turn | 1 | D-PR/707#0 | no |
| 24 | your damage >= opponent's (over trigger heal) | 1 | D-BT01/025#0 | no |
| 33 | you did not call a card | 2 | D-BT13/083#0, D-BT13/087#0 | no |
| 43 | more rear-guards than your opponent | 1 | D-PR/707#0 | no |
| 58 | the step before was not done ("instead" branch; inferred, D-PR/1081) | 1 | D-PR/1081#1 | no |
| 80 | you put a card into soul | 1 | DZ-DD2/001#2 | no |
| 83 | this unit attacks from back row center (inferred, D-PR/1081) | 1 | D-PR/1081#1 | no |
| 97 | you did not ride this turn | 1 | D-BT08/033#1 | no |
| 162 | your opponent has a locked card | 1 | BT13/015#0 | no |
| 164 | center column attacked two or more times this turn | 1 | D-SS06/007#1 | no |
| 215 | vanguard placed in the ride phase this turn | 1 | D-PR/690#0 | no |
| 217 | you did not play an order this turn | 1 | DZ-BT02/037#0 | no |
| 222 | you have a non-<<clan>> unit | 1 | BT06/006#1 | no |
| 1062 | mod engine condition (vintage_bt13) | 1 | BT13/007#0 | no |

### Cost types (steps[].costs[].cost, low half)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | Counter-Blast | 15 | BT06/006#0, BT06/019#0, BT06/094#1, BT08/099#0 +11 | primitive (orders pay it) |
| 2 | Soul-Blast | 6 | BT13/007#0, D-BT05/012#0, D-BT05/013#1, D-PR/386#0 +2 | primitive (orders pay it) |
| 3 | discard | 5 | BT06/020#1, BT12/014#1, BT13/007#1, D-PR/386#0 +1 | partial (2/5: sentinel_cost) |
| 4 | put this unit into soul | 7 | BT06/094#1, BT06/096#0, BT12/071#1, D-BT03/047#0 +3 | primitive (orders pay it) |
| 7 | retire this unit | 3 | D-BT05/053#0, D-PR/262#0, D-PR/707#1 | primitive (orders pay it) |
| 9 | bind this card | 1 | D-BT11/014#1 | primitive (orders pay it) |
| 19 | retire one or more token units (D-BT05/012) | 1 | D-BT05/012#1 | no |
| 22 | Soul-Blast one or more (D-BT05/018) | 1 | D-BT05/018#1 | no |
| 29 | retire a named rear-guard and a token (D-BT08/011) | 1 | D-BT08/011#1 | no |
| 36 | Energy-Blast | 2 | D-PR/1081#0, DZ-DD2/001#1 | no |
| 40 | reveal three cards with different grades (D-BT13/083) | 2 | D-BT13/083#0, D-BT13/087#0 | no |

### Effect actions (steps[].effects[].action)

| code | meaning | uses | cards | vgsim |
|---|---|---|---|---|
| 1 | power +N | 31 | BT06/006#0, BT06/006#1, BT06/096#0, BT09/008#0 +23 | primitive |
| 2 | shield +N | 3 | D-BT04/054#0, D-BT04/059#0, D-PR/690#1 | primitive |
| 3 | critical +N | 6 | BT09/008#0, D-BT01/025#0, D-BT11/014#1, D-SS05/002#0 +1 | primitive |
| 4 | call to RC | 18 | BT06/094#0, BT12/071#0, BT13/015#0, D-BT05/012#0 +12 | partial (2/18: forerunner) |
| 5 | draw | 10 | BT12/071#1, BT13/007#0, D-BT01/025#0, D-BT05/090#0 +6 | partial (2/10: starter_draw) |
| 9 | look at top N | 5 | BT06/094#1, D-BT13/083#0, D-BT13/087#0, D-PR/707#1 +1 | no |
| 10 | put into hand | 4 | D-BT05/018#1, D-PR/707#1, D-SS05/002#0, DZ-SS01/014#0 | primitive |
| 11 | reveal and put into hand | 2 | BT06/094#1, D-PR/262#1 | no |
| 12 | shuffle the deck | 8 | BT06/094#1, BT08/099#1, BT13/015#0, D-BT13/083#0 +4 | primitive |
| 13 | cannot be hit until end of battle | 4 | BT06/020#1, BT12/014#1, D-BT01/052#1, D-BT06/050#1 | yes (sentinel_cost, sentinel_then) |
| 14 | cannot be chosen by opponent's effects | 1 | D-SS11/045#3 | no |
| 15 | retire | 2 | BT06/019#0, BT13/007#0 | primitive |
| 18 | grant a CONT | 6 | BT06/006#0, BT09/008#0, D-SS11/045#1, DZ-BT02/037#0 +1 | no |
| 21 | can attack from the back row | 1 | DZ-DD2/001#3 | no |
| 22 | put into soul | 3 | D-BT05/018#1, D-SS11/045#1, DZ-DD2/001#2 | primitive |
| 23 | drive +N | 2 | D-PR/1081#1, D-PR/386#0 | no |
| 25 | delayed: at the end of that battle | 1 | D-PR/707#0 | no |
| 27 | discard | 4 | D-BT01/052#1, D-BT06/050#1, DZ-BT02/037#0, DZ-SS01/014#0 | partial (2/4: sentinel_then) |
| 31 | heal (over trigger text) | 1 | D-BT01/025#0 | no |
| 39 | put on top of deck | 1 | DZ-SS01/014#0 | primitive |
| 41 | put on bottom of deck | 1 | D-PR/707#1 | primitive |
| 52 | cannot attack (Lord) | 4 | BT09/008#2, BT12/005#2, BT13/007#2, TD11/001#2 | no |
| 58 | battles every front row unit (Vermillion) | 2 | BT06/006#2, BT09/008#3 | no |
| 65 | delayed: at the end of that turn | 2 | BT08/099#0, D-BT11/014#1 | no |
| 71 | cannot intercept | 2 | BT06/007#0, BT06/039#0 | no |
| 88 | grant an AUTO/ACT | 2 | D-BT11/014#0, DZ-DD2/001#2 | no |
| 105 | return to deck and shuffle | 1 | BT08/099#1 | no |
| 114 | power +N for each card paid | 1 | D-BT05/012#1 | no |
| 128 | turn a damage card face up (Counter-Charge) | 1 | BT06/038#0 | no |
| 132 | ride from deck | 1 | D-PR/690#0 | no |
| 135 | gets the power of another unit | 1 | D-BT05/013#1 | no |
| 137 | top card of deck into damage | 1 | BT08/099#0 | no |
| 160 | persona ride also powers the back row | 1 | DZ-DD2/001#0 | no |
| 167 | ride (the card bound for the cost) | 1 | D-BT11/014#4 | no |
| 178 | can be played from drop | 1 | DZ-BT02/037#1 | no |
| 179 | to deck bottom instead of drop | 1 | DZ-BT02/037#1 | no |
| 208 | activate persona ride | 2 | D-BT08/033#1, D-BT11/014#0 | no |
| 209 | power increases by a retired token's power | 1 | D-BT08/011#1 | no |
| 221 | put a Dragontree marker | 1 | D-BT09/012#0 | no |
| 242 | lock | 4 | BT12/005#1, BT13/007#1, TD11/001#0 | no |
| 280 | cannot be moved off RC by opponent's effects | 1 | D-SS11/045#3 | no |
| 287 | you cannot persona ride this turn | 1 | D-PR/690#0 | no |

### Cards whose text has more paragraphs than ability rows (hard-coded FightAbility classes)

| card | name | paragraphs | rows |
|---|---|---|---|
| DZ-BT01/011 | Divine Sister, Biscotti | 2 | 0 |
| DZ-BT01/014 | Sea Rumble Brave Shooter | 2 | 0 |
| DZ-SS01/015 | Flame Leaf Chaotic Dance, Hakusui&Remred | 1 | 0 |

Summary: action no 29, action partial 3, action primitive 9, action yes 1, condition no 17, condition partial 1, condition yes 1, cost no 5, cost partial 1, cost primitive 5, event no 26, event partial 1, event yes 2, keyword no 2, keyword yes 2, kind no 4, kind partial 2
