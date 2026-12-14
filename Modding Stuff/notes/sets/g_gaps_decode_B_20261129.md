# decode_B: the Super mod's CONDITION / EVENT / FILTER / ZONE numbers in the parked G rows

Method: every parked row of each number read against its printed text, plus every Super G-era row of the same number (their
pool + cards.json text). "DLL" = a log string in output/super_dll_re/super_dinput8.dll (the Ghidra .c files do not cover these
handlers). "Ours" = tools/vgsim/interp.py tables, gc1.c notes, import_super.py. (=S08) = the SP twin parks with it.

## 0. How their numbers are built (read this first)
- **Event 499 is only a carrier.** Trigger filter 9 with top byte 0x78: the low 16 bits are THEIR timing number
  (0x2FA = 762, 0x2FB = 763 Success, 0x2FC = 764, 0x2FD.. = 765..796). DLL: "[PlaceExt] timing carrier %d for mod timings",
  "[W2P10] ... timing763 ... events764". 762 and 764 are two SEPARATE catalogues; the trigger's grade field is the
  sub-event inside each. All other 0x78 values have one meaning (sub-event 0). The carrier may sit in filter slot 1, 2 or 3
  (raw +0x6C); the importer only reads slot 1 for 0x2FA / 0x2FC (G-BT13/011, 059, G-BT10/103 fail on that alone).
- **Filter 9 value = subtype (top byte) | flags (2nd byte, 0x80 = NOT) | argument (low 16).** DLL: "[ExtFilters] subtype %u arg
  %#x neg %u". Subtypes seen: 0x01 previous position mask, 0x02 current position mask, 0x16 same column as, 0x20 original-name
  part, 0x27 has ability keyword, 0x28 stand / rest / face, 0x29 earlier-step reference, 0x2A has state, 0x2B grade ==, 0x36 not
  clan, 0x38 name differs from card id, 0x54 the event card, 0x69 power ==, 0x6A dominated, 0x6C / 0x6D grade tests, 0x78 carrier.
- **Compare codes** (count_compare): 1 >=, 2 <=, 4 <, 5 ==. (4 INFERRED from 5 rows: "could not lock two", "did not REST two",
  "no card was put".)
- **Cond 808** = "cards THIS ABILITY moved with action <subject_value>": zone 1 = your results, zone 14 = your opponent's (the
  opponent did the action); count + compare; optional filter pair on the moved cards.

## 1. Condition 369 (22 rows)
| theirs | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 369 count 4 | "during your turn" (295 rows in their pool; 57 G). DLL: "ToukenExt ... 369 turn/phase". Other numbers: 5 = your ride phase, 0 = your opponent's turn (G-CHB02/011); 1-3 not G. | 22: G-BT13/056#0, 081#0; G-BT14/011#0 (=S06), 021#2 (=S11), 030#1, 067#1, 075#0, 076#0, 078#0, 079#0, 080#0, 086#0, 087#0, 096#0; G-CB07/013#1, 030#1, 036#0; G-EB02/066#0; G-EB03/050#0, 061#0 | **our condition 1011** (it is your turn; the importer already sends their 382 there). Count 5 -> our 1002 (phase). Importer map only. | HIGH (22 texts + DLL) |

## 2. Condition 808 by subject_value (41 rows)
Why RESULT_808 failed: it knows 3 subjects (15, 4, 41) and only "count 1 cmp 1, no filter", because it maps to the exe's yes/no
kinds (59 / 45 / 28). Anything counted (2+, ==, <), filtered, done by the opponent (zone 14), or of another subject fell out.
"None were" = count 0 cmp 5 zone 14. But the exe ALSO has counted result kinds (interp.py RESULT_COUNT):
**61 = put into deck, 133 = bound, 235 / 227 = put into soul, 163 = retired**, and ours 1090 called, 1080 put into drop, 1085
unlocked, 1086 discarded, 1082 retired (all sides). Most shapes are data.
| subj | action counted | shapes parked (count, cmp) | parked keys | ours / NEW | conf. |
|---|---|---|---|---|---|
| 4 | called | (2, >=); with filter 0x27000016 "two units with the ritual ability" | G-BT13/028#1, G-BT14/007#1 (=S02) | our 1090 count 2; filtered: condition 7 on zone 0x1F0000 (units this ability called) + filter 8 = 22, count 2. Data | HIGH |
| 7 | soul-charged ({SC:N} happened) | (1, >=); G-EB03/060 with name filter "the card soul-charged has Dimensional Robo" | G-BT14/013#0 (=S08), 043#1; G-EB03/005#1 (=S01), 060#0 | NEW (piece R below): no kind reads store type 0x23 SoulCharge | HIGH |
| 20 | put into the drop zone | (1, >=), (2, ==) | G-EB03/064#0 | our 1080. Data | HIGH |
| 22 | put into soul | (1, >=) x9 "if you do"; (2, >=), (4, >=); (2, ==); G-BT14/071 with name filter | G-BT13/022#2, 034#1; G-BT14/020#0 (=S10), 036#1, 044#2, 064#0, 071#1; G-CB07/044#1, 046#2; G-EB02/012#1 (=S07) | retail 235 (PutSoul 0xE count; 227 = type 0x1F: check which the put-soul act writes). Data, except G-BT14/071 (filter) -> R | HIGH |
| 41 | put on the deck bottom / into the deck | (3, >=), (4, >=), (2, ==) | G-BT13/045#1, G-BT14/088#0, G-CB07/002#2 (=S01), 017B#1, 017W#1, G-EB02/009#0 (=S05) | retail 61 (ReturnDeck count). Data. (017: text says "three with the same name"; their row only counts 3) | HIGH |
| 49 | bound | (3, >=) x2 | G-BT13/021#1 (=S11) | retail 133 (Bind count). Data (row also has a 905 count) | HIGH |
| 94 | {REST}ed by the OPPONENT | zone 14 (2, <) "did not REST two" | G-FC04/046#1 | NEW R (opponent's results) | MED (1 card) |
| 105 | returned to the deck (action 105) | (1, >=), (2, >=) | G-BT13/073#0 | retail 61. Data | HIGH |
| 176 | moved to GC | (2, ==) | G-FC04/028#1 | NEW R | MED (1) |
| 242 | locked by the OPPONENT | zone 14 (2, <) x2 "could not lock two"; (1, >=) "if he or she does" | G-EB03/020#1 (=S11), 037#1 | NEW R (opponent's results) | HIGH (2 cards) |
| 981 | Soul-Blasted as an effect (their action 981) | (3, >=) | G-BT14/035#1 | NEW R (store type 0x25) + their 981 | MED (1) |
| 1029 | rode from the deck (their action 1029) | (1, >=) "if you rode" | G-CB07/008#0 (=S07) | retail 148 (this ability rode). Data (row still needs 1029 / 1046) | MED |
Also waiting on R from the "(none)" rows: G-BT12/043#0 (41, 0, ==, zone 14), G-BT12/082#1 (49, 0, ==, 14 "could not bind"),
G-BT10/002#1 (stood 3+), G-FC04/006#1 (981).

## 3. Condition 802 = "what caused the triggering event" (count = which cause; subject pair = a filter on the SOURCE card)
Whole family (G pool): 1 by your magia ability, 2 by the hollow ability, 3 for the cost of your unit's ability, 4 by a rescue
ability, 5 from RC (our 1074), 6 by your card's effect, 9 for the effect OR cost of your card, 10 by a card's effect, 11 by time
leap, 13 / 14 / 16 / 18 the state it had when it left (successful / engorged / hollowed), 15 by this unit, 17 by your vanguard's
effect, 19 for the cost of calling G guardian <card id>, 20 for the effect or cost of ANY card.
| sub | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 6 | (event 33 stand) "due to the effect of your card" | G-BT13/102#1 | retail event 181 / 235 (your unit {STAND}s by your card's effect) + filter 2 = 729 + on VC. Data | HIGH (2 cards) |
| 9 + pair (2, part) | (event 144 / 415 retired) "for the effect or cost of your card with <name>" | G-EB03/021#1 (=S12), 043#1; 040#0 | "this unit" rows: retail event 199 (retired by your card's effect, filter on the source) + 34 (for the cost; source filter unverified). Data. G-EB03/040 ("your rear-guard ... is retired") -> NEW S | HIGH (19 rows) |
| 10 + pair (8, 62) | "due to the effect of your unit's engorge ability" (pair = the source has keyword 62) | G-BT13/080#1 | retail 199 + trigger filter 8 = 62. Data | HIGH |
| 16 | "this ENGORGED unit is retired" (was engorged when it left) | G-BT13/039#2 | NEW W (our marker row is dropped when the card moves) | MED (2 cards) |
| 20 | "for the effect or cost of any card" | G-BT13/081#0 | retail 367 (retired by a card's effect during your turn) + 34 as a second trigger. Data | HIGH |
| 17 + pair | "due to the effect of your vanguard with <name>" | G-BT10/092#0 | our 1026 + pair (retail event 436). Data | HIGH |
| 4 | "due to the effect of your rescue ability" | G-BT13/055#0 | our filter 914. Data | HIGH (6) |

## 4. Other conditions
| theirs | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 762 count 31 cmp 5 | "this trigger is timing 762 sub-event 31" (a re-check of the carrier: 762 = 0x2FA). No game meaning | G-BT13/009#2 (=S05) | drop it. Data | MED (1 card + the 762 = 0x2FA match) |
| 814 count N, zone 0x2000E | "your opponent's vanguard attacked N or more times this turn" (DLL: "RGbattle814") | G-BT14/100#0 | NEW small: gc1.c already counts event 25 per turn (inside our 1092 = RG + VC); needs a VC-only read for the given side | MED (1) |
| 815 count 30000 cmp 1, zone this | "this unit's {SHIELD} is N or greater" | G-FC04/037#1 | NEW small: shield compare (ours 1060 is critical only) | MED (1) |
| 890 count N | "you unlocked N or more with this effect" | G-EB03/004#2 | our 1085. Data | HIGH (3 rows) |
| 891 | "a locked card was unlocked this turn by your card's effect" | G-TD15/003#1 | NEW small: a turn flag set by the unlock (our 1085 is per ability) | HIGH (text) |
| 892 count = bit mask | Wave: bit n-1 = the n-th battle of the turn (8 = 4th only, 9 = 1st or 4th, 14 = 2nd to 4th) | G-BT13/024#1 (=S12), 103#1, 106#1 | our 1125 (battle number <cmp> count): one, two OR-joined, or two ANDed conditions. Data | HIGH (3 masks = 3 texts) |
| 1001 count 1, cmp 1 / 4 | "a card was put into your soul this turn by a card's effect" (cmp 4 = none was) | G-BT14/087#0, 037#1 | our 1000 subject 70 (as their 804 Darkness) + the "by an effect" flag; cmp 4 = "<". Data | MED (2) |
| 1013 count 1 / 2 | "this unit is on VC" / "on RC" | G-BT14/052#0 | retail 269 (this card is your vanguard) / kind 5 + filter 907. Data | MED (1 card, both halves) |
| 1014 | "the unit being attacked is a vanguard" (with event 302 "your other dominated unit attacks"). DLL: "last attack ... vanguard attacked %d" | G-BT14/079#0 | likely data: condition 5 on the attacked unit + filter 907 = VC; else a tiny condition | MED (1) |
| 1015 | "that chosen unit is your OPPONENT's" | G-BT14/011#0 (=S06) | kind 5 on the chosen card + filter 199 (owner), or zone 0x3000E + filter 913 IS. Data | MED (1) |
| 1017 | "by the revelation ability of your OTHER unit" | G-BT14/068#1, 072#2 | our event 1961 already means "while your ability resolves"; add filter 918 = 69 (the resolving row is a revelation row). Data ("other unit" not checked) | MED (2) |
| 1041 | "placed by the effect or cost of a card" (= their 802 count 10, no pair) | G-CB07/036#0 | retail 125 (the event was caused by your card's ability). Data | MED (1) |
| 1061 | "by the effect of your card with Liberator in its ORIGINAL name" (fixed name, no fields) | G-BT13/065#0 | NEW S (source pair on any card), name part 660 | MED (1) |
| 1338 | "the cause is your vanguard with the engorge ability" | G-BT13/039#2 | our 1026 + pair (8, 62). Data (the row also needs W) | MED (1) |
| 1340 | "that attack did not hit" | G-BT13/043#1 | our 1077. Data | MED (1) |
| 1341 | "your card was put into the drop zone from your damage zone this turn" | G-BT13/057#0 | NEW small: a turn flag on our event 944 (as 1075 is for soul -> drop) | HIGH (text) |
| 1344 count 3 | "three or more of your cards were put into the drop zone by this effect" | G-BT13/009#2 (=S05) | our 1080. Data (the row needs their action 1334) | MED (1) |

## 5. Event 499 catalogue: one meaning per (value, sub-event)
The brief put sub-events 9, 11, 16, 17, 18, 21, 24, 27, 28 under 0x780002FA; in the rows they are **0x780002FC**. "Sub-event 0"
rows are none of the two: each has its own value.
### 0x780002FA (timing 762)
| sub | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 7 (+ name filter, carrier in slot 2) | end of the battle your rear-guard attacked | G-BT13/011#1 (=S07) | retail 318 + filter 2 = 729 (importer has 7 only in slot 1). Data | HIGH |
| 8 (+ name) | your unit is placed on VC | G-BT13/059#1 | retail 426 + filter. Data | HIGH (3) |
| 12 | your other rear-guard {STAND}s (cause in cond 802) | G-BT10/092#0 | retail 436 (by your vanguard's ability) or 33. Data | HIGH (2) |
| 14 (carrier in slot 3) | your unit is placed on VC or RC (15 = a card into your trigger zone) | G-BT10/103#0 | two triggers 426 + 52 with filters 8 = 52 and 18 = 1; "same name as the placed unit" = retail zone low 0x4D. Data (row also has a 905) | HIGH |
| 22 | THIS unit is put into your deck from RC | G-BT13/046#3, 094#2, 101#1 | NEW D: our 913 fires "your rear-guard into your deck by your card" to the owner; needs the "this card" twin (as 1950 / 945) and any cause | HIGH (4) |
| 41 | your card is put into the drop zone from your damage zone | G-BT13/054#1 | **our 944** (not in EV2FA). Data | HIGH (5) |
| 42 | THIS card is put into the drop zone from your damage zone | G-BT13/055#0 | **our 945**. Data | HIGH (3) |
Mapped already: 3 Bloom, 6, 11, 13, 17, 18, 20, 21, 23, 31. Not parked: 4 (1958), 5 (916), 16 another card unlocked, 24, 30 (941),
44 (1953), 45 (1952), 46.
### 0x780002FC (timing 764)
| sub | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 9 | this unit {REST}s due to the effect of your card | G-BT14/068#1, 072#2; G-EB02/037#1 | **our 1961**. Data. G-EB02/037's text is "put into the G zone from VC" = sub 12: a Super data slip, use 1955 | HIGH (3) / slip |
| 11 | this card is put into your drop zone from your deck (G-BT08/089 = our 1950) | G-CB07/031#0, 035#1 | their two CB07 rows print "put from RC into your DECK" (= 0x2FA sub 22): second slip; encode as piece D | LOW (conflict) |
| 12 | this unit is put into your G zone from VC | G-BT14/005#1 | **our 1955** (not in EV2FC). Data (row needs action 1052 / cost 1033) | HIGH (4) |
| 16 (+ 0x2000080 = on GC) | your other unit with this unit's name is placed on RC or GC | G-EB02/021#2 (=S12) | retail 428 (your card put on GC) + filter 1 own id; RC half = the Bloom map (64). Data | HIGH (3) |
| 17 | your opponent shuffles their deck by their own card's effect (DLL: "deck shuffled by its own card") | G-BT12/104#0 | NEW small event (no shuffle event of ours) | HIGH |
| 18 | this card is put FACE UP into your G zone (a G guardian going back) | G-BT12/046#1 | NEW G | MED |
| 19 (+ name) | your unit is placed on VC by riding or Stride FROM a grade 3 unit | G-BT10/038#0 | NEW V (previous vanguard's grade; G-EB02/033 does the ride half with retail event 145 + grade 3) | HIGH |
| 20 (+ name) | your unit is placed on the same ROW as this unit | G-BT10/077#1 | NEW small trigger test (same row) + name part 741 | HIGH |
| 21 | this unit is chosen by your opponent's card effect | G-BT13/043#0 (G-BT12/018#0 in "(none)") | **our 1962** (359 re-fired; fires as "your card": limit to this card). Data | HIGH (2) |
| 24 | your opponent's unit is placed on GC from hand | G-FC04/008#1 | retail 466 + trigger filter 908 (previous position = hand). Data | MED |
| 27 | any player's unit {STAND}s by a card's effect during your turn | G-BT11/083#0 | NEW small (retail 181 is yours only; fire it to both players). "Same column as that unit" = our filter 917 | MED |
| 28 | your OTHER rear-guard {REST}s due to the effect of your card | G-BT11/029#1 (=S35) | retail 346 + "other" + retail condition 125. Data (row needs their 983) | HIGH (2) |
Mapped: 2, 3 (948 / 949). Not parked: 1, 4 (1954), 5 (1960), 6 (1958), 7, 8, 10 (1962), 13 (911), 14, 26, 29 (1961).
### Single-meaning values (sub-event 0)
| value (timing) | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 0x780002FD (765) | an attack hits a vanguard in the battle this unit boosted | G-CB07/045B#1, 045W#1 | retail 30. Data | HIGH |
| 0x780002FE (766) | your drive check reveals THIS card | G-CB07/010#0 (=S09) | retail 32. Data | HIGH |
| 0x780002FF (767) | your VANGUARD becomes engorged | G-BT13/079#0 | NEW small: re-fire our 915 to the owner's other cards (as 949) | HIGH |
| 0x78000301 (769) | your opponent's unit in this unit's column is retired during your turn | G-BT13/077#0 | NEW small (retail 319 is front row only) + their action 1062 | HIGH |
| 0x7800030C (780) | this card is put into your soul by a card's effect during your turn | G-BT14/087#0 | retail 191 / 403. Data | HIGH |
| 0x7800030D (781) | this card is put into your bind zone face up | G-BT14/095#1 | retail 128. Data | HIGH |
| 0x7800030E (782) | this card is put into your G zone face up (= 0x2FC sub 18) | G-CB07/012#2 (=S10) | NEW G; the "turn it face down" half = our action 1957 | HIGH |
| 0x7800030F (783) + 0x27000039 | an attack hits in the battle this unit boosted a unit with the brave ability | G-BT14/055#1 | retail 28 + trigger filter 8 = 57 on the boosted unit. Data (row needs action 1032) | MED |
| 0x78000310 (784) | an attack hits in the battle this unit attacked or boosted | G-CB07/041#1 | two triggers, retail 24 + 28. Data | HIGH |
| 0x78000312 (786) | end of the battle your other rear-guard attacked a vanguard | G-BT14/042#1 | retail 37 + "other rear-guard". Data | HIGH |
| 0x78000313 (787) + name | end of the battle this unit was boosted by <name> | G-CB07/034#1 | retail 347 (filter on the booster). Data | HIGH |
| 0x78000314 (788) | your other rear-guard with ritual is retired for the effect or cost of your card | G-BT14/059#1 | two triggers, retail 188 / 396 + our 917, filter 8 = 22. Data | MED |
| 0x78000315 (789) | this unit is retired for the effect or cost of your card with the ritual ability (older rows: 802 count 9 pair (8, 22)) | G-BT14/062#1 | retail 199 + filter 8 = 22, + 34. Data | HIGH |
| 0x7800031B (795) | this unit is retired for the effect or cost of your vanguard with the engorge ability | G-BT13/078#1, 082#1, 084#1 | two triggers, retail 202 + 122, + "your vanguard has keyword 62". Data (078 also needs W: their cond 1060 "this engorged unit") | HIGH (3) |
| 0x7800031C (796) | the number of your units in harmony becomes four or more | G-CB07/043#2 | NEW small event (count crossing) | HIGH |
| 0x27000039 | not an event: filter "has the brave ability" on the event card | G-BT14/055#1 | filter 8 = 57 | HIGH |
### Events 173, 195 / 1955, 269
| number | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 173 + filter 2 = 672 | a RETAIL event: this unit is rode upon, filters / grade read the rider | G-BT10/022#0 | retail 173 as is. Data. (The park note says "no native twin": re-check, interp.py lists 173 as exe) | MED |
| "195" | not a Super number: the token is OUR event 1955 cut short. Their row is kind 8 (Stride) + cond 734 count 3; the DLL removes the G zone itself ("UltStride: ... returned from (V) -> G zone removed from the game") | G-BT13/001#0, 002#0; G-EB02/001#0; G-EB03/001#0 | event = our 1955; NEW U: an action "remove your G zone from the game" on a hidden 1955 row | HIGH |
| 269 + filter 22 = 3 | a RETAIL event (this unit's drive check reveals), used for "your drive check reveals a grade 3" on a rear-guard | G-CB07/046#1 | retail 104 (your drive check reveals a card, filter) + 22 = 3. Data | MED |

## 6. Filter 9 values used as filters, zone lows, name parts
| theirs | meaning | parked keys | ours / NEW | conf. |
|---|---|---|---|---|
| 0x28000001 | {REST} (0 = {STAND}) | G-EB02/002#2 (other row), 023#1 (a 905 count of the opponent's {REST} units) | our filter 912; the count = our 1071 as a number: not data yet | HIGH |
| 0x28000002 | face DOWN. 10 rows are the cost "a face down card named as this unit from your G zone" (zone 0x470055) | G-BT13/005#1 (=S01), 007#1 (=S03), 010#1 (=S06), 011#1 (=S07), 021#1 (=S11); G-EB02/002#2, 026#0 | our filter 911, or write the cost as G-BT14/007 does (zone 0x470003 + filter 1 own id). Data | HIGH (7 cards) |
| 0x28000003 | face UP | G-EB02/006#1 (=S02); G-BT12/044#0 | your zones: face-up zone low 2. Opponent's damage zone / on a bind trigger: NEW tiny (911 turned, "face up") | HIGH (2) |
| 0x29000000 / 0x29000001 | IS a card chosen in step 0 / 1 | G-BT10/096#1; G-BT13/014#2, 088#0; G-CB07/033#0; (G-EB03/005) | our filter 913 value 0x100 by hand (the template refuses these shapes; check the list survives) | HIGH |
| 0x29800002 (0x298000NN) | NOT chosen in step NN | G-BT12/014#0 (=S10) | our 913 by hand | HIGH |
| 0x29010000 / 0x29010001 | same NAME as a card chosen in step 0 / 1 (flag 0x01 = by name) | G-EB02/009#1 (=S05), G-FC04/048#1; G-BT10/010#1 | zone lows 0x1F (last chosen) / 0xF7 (any chosen) of select 0. Data by hand | HIGH (3) |
| 0x2902001C | a card THIS ABILITY returned to hand (flag 0x02 = "moved by action <low>", 0x1C = 28), tested per owner's hand | G-CB07/009#0 (=S08) | NEW R (results by side); retail 166 only says "something was returned" | MED (1) |
| 0x29810100 | NOT the same name as THIS unit | G-BT13/067#1 | zone low 0x5D, or filter 3 own id. Data | MED (1) |
| 0x2A000002 / 0x2A000003 | is charging / is successful (0x2A = has state N; 1 = engorged) | G-BT13/098#2; G-EB02/061#2 | filter 8 = 202 / 203 (our marker rows). Data | HIGH |
| 0x16000001 | in the same column as the card the previous step called (3 = as the event card) | G-BT14/008#1 (=S03) | zone lows 0x22 / 0x3F (column of select 0's card); value 3 = our filter 917. Data by hand, check the list after the call | MED |
| 0x6A000000 | is dominated | G-BT14/010#2 (=S05) | zone high 0x6C (the units you dominate) as the CONT target. Data | MED (1) |
| 0x6C000001 | grade = grade of the card this effect moved + 1 | G-BT14/014#1 (=S09) | our filter 904 value 1 (select 0's card; check it is not purged once in the deck) | MED (1) |
| 0x69001B58 | {POWER} is exactly 7000 (low 16 = the power) | G-BT14/029#0, 031#0 | filters 26 = 7000 and 27 = 7000 in slots 2 / 3. Data | HIGH (2) |
| 0x6D00000A | grade is in the bit mask (0xA = grade 1 or 3; select mode 0x14 = one of each) | G-BT14/048#1 | two selects (grade 3, grade 1) by hand, or a tiny mask filter | MED (1) |
| 0x3600000F | does NOT belong to clan 15 (Link Joker) | G-CB06/026#0 | NEW tiny filter (clan != V); ours has clan == only | MED (1) |
| 0x2000002 | is on VC (0x02 = current position mask: bit 1 VC, 2-6 RC, 7 GC; 0x7C = rear-guard, 0x64 = back row) | G-BT13/092#0; G-EB03/021#0 (=S12) | retail condition 269, or our filter 907 = 2. Data | HIGH (5) |
| 0x2000080 | is on GC | G-EB02/021#2 (=S12); G-BT12/048#2 | filter 907 = 0x80 (INFERRED: bit 7 = GC). Data | MED |
| 0x2040002 | on VC, with flag 0x04 (unknown: cards of the query that are not on a circle seem to pass) | G-EB03/007#0 (=S03) | by hand: "no grade 4 Gallop on VC" AND "none face up in the G zone" as two conditions. Data | LOW |
| 0x54000000 | is the event card ("that unlocked unit") | G-CB06/007#1 (=S05) | target 0x2E0000 / our 1062 (unlocktarget.c). Data; the "not retired by this card this turn" half is their 382 count 1 = a once-per-turn slot | MED (1) |
| zone low 0x68 | your units AND your locked cards (0x64 = your locked cards only) | G-BT13/066#0 | our zone low 0xED (lockpick.c). Data | HIGH |
| zone low 0x6A | your drop zone or soul | G-BT14/025#2 | zone high 0x30 (drop + soul, as their own G-BT13/045), low 6, filter 1 own id. Data | MED (1) |
| name parts | 773 Blademaster, 787 Honorary Professor need a part (also 741 Hyakki, G-BT10/077). 781 Acrasiel, 782 / 783 / 784 Rivierre, 789 Jotun are whole card names: filter 1 + card id, no part. 780, 785, 786, 788: in no parked row | 773: G-BT13/071#1, 074#1 (+ G-BT11/034, S30); 787: G-EB02/033#1; ids: G-BT14/021#2 (=S11), 025#2; G-CB07/008#0 (=S07), 025#0, 029#0 | data only | HIGH |

## Same piece (numbers that are one mechanic)
- **R, "this ability's results"**: one condition = count of the cards this ability moved with one act type (soul charge 0x23,
  rest, lock, move to GC, soul blast 0x25, return to hand 0x11, stand 0x13), by side (you / the opponent), with an optional filter
  pair on the moved card, <cmp> count. Covers 808 subjects 7, 94, 176, 242, 981, the filtered 22, filter 0x2902001C, "none
  were". 15 parked rows + 4 in "(none)". Their 890 / 1344 are the same idea; ours exist (1085, 1080).
- **S, "caused by your card, filter on the source"** (any card, effect or cost): 802 counts 9 / 10 / 17 with a pair, 1017, 1041,
  1061, 1338, timings 788 / 789 / 795. Ours: 1026 does it for the vanguard only; retail event 199 does it for "this unit is
  retired". New only for G-EB03/040, G-BT13/065 (+ G-BT10/069 in "(none)").
- **W, "the state the unit had when it left"**: 802 counts 13 / 14 / 16 / 18 and their cond 1060 (engorged / successful /
  hollowed unit is retired). 2 parked rows (G-BT13/039, 078).
- **D, "this unit is put into your deck from RC"**: 0x2FA sub 22 and the two CB07 rows on 0x2FC sub 11. 5 rows.
- **G, "this card is put face up into your G zone"**: 0x2FC sub 18 = timing 782. 3 rows.
- **"When X by your card's effect" events** exist one by one (1961 rest, 1962 chosen, 1958 / 1959 soul, 944 / 945, 1955, 1950):
  no new common piece.
- **Turn / phase**: 369 (4, 5, 0) = our 1011 / 1002 / 1340; 892 = our 1125; 762 = nothing.
- **Turn history flags** (new, tiny, same pattern as 1075): 891 unlocked by your effect, 1341 damage -> drop, 814 vanguard attacks.

## Pure data (no engine code): about 105 rows
By token 117 rows need only existing numbers; 11 of them carry an extra the tokens did not list (a 905 count: G-BT10/010, 103,
G-BT13/021 (=S11), 043#0; CONT 912: G-BT14/086, 096, G-EB02/002#2; action 983: G-BT11/029 (=S35); 1029: G-CB07/025).
- Importer maps: 369 -> 1011 (22 rows); 0x2FA 41 / 42 -> 944 / 945; 0x2FC 9 -> 1961, 12 -> 1955, 21 -> 1962; carrier read from
  filter slots 2 / 3; 0x28000002 -> 911; 0x2A00000N -> filter 8 = 200 + N; 0x0200MMMM -> 907; 808 -> 61 / 133 / 235 / 1080 /
  1090 / 148 with the count and compare kept; 890 -> 1085; 1340 -> 1077; 1344 -> 1080; 892 -> 1125; zone low 0x68 -> 0xED.
- Hand rows with retail events: timings 765, 766, 780, 781, 783, 784, 786, 787, 788, 789, 795; 0x2FA 7 / 8 / 12 / 14; 0x2FC 16 /
  24 / 28; 802 counts 6 / 9 / 10 / 20; events 173, 269; conds 1013, 1015, 1017, 1041, 1001, 1338.
- Hand rows with 913 / zone lows: every 0x29 row except G-CB07/009; 0x16000001, 0x6C000001, 0x69001B58, 0x6D00000A, 0x6A000000.
- Name parts: 773, 787 (+ 741); the rest by card id.

## Traps
- Their conds **1001, 1013, 1061, 1340 are also OUR numbers with other meanings** (not-1000, old Legion / the author's Bomb GC,
  your vanguard is {REST}, opponent's turn). Today they are flagged only because no card of ours uses them: map or refuse them
  by name in the importer.
- Their newest data has slips: G-EB02/037 (sub 9 for sub 12), G-CB07/031 / 035 (0x2FC 11 for "into your deck"), G-CB07/017
  ("same card name" missing). Trust the printed text.
- Our 913-IS lists are purged of moved cards: every "chosen / called card" reference after a move (0x16, 0x6C, 0x2901) needs a
  check in vgsim before it is called data.
