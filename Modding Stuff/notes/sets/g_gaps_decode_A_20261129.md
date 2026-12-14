# decode_A: Super-mod ACTION / COUNT-HELPER / COST numbers of the 388 parked G rows (2026-11-29)

Keys are written without the "G-" prefix (BT13/002#1 = G-BT13/002#1); "+S06" = the SP / reprint twin has the same row.
Method: every Super G-era row holding the number compared with the printed text. The DLL material has nothing on 9xx / 10xx / 13xx
ops (`output/super_dll_re/out` = their deck-builder tag analyser; `set_engine_extensions` stops near op 782), so everything is
INFERRED from the cards' text, except 687 / 688 (W2M16.md log strings). Our numbers as in the engine_g_test source (several moved
+1000 on 2026-11-27: 944 -> 1944 ...). "retail N" = the exe's own action (exe_actions.json). Conf: H several cards agree, M 1-2 cards.

## 1. Action 905 = "select / count helper" for a LATER step
Shape: `amount` low word = the step S whose select 0 it changes; `amount` high word = family; `amount2` = mode; `target`
(+ target_filter) = the reference zone or card. It never does anything by itself.

| their number | what it does (basic steps) | parked keys | ours / NEW | conf |
|---|---|---|---|---|
| 905 hi 0, amount2 0 / 1, target = a zone | step S may choose as many cards as the target zone (+ filter) holds; replace_value N = x N, while_value N = + N | none for this alone (BT10/002, BT10/010, BT12/005, BT12/010, BT13/021, CB05/003, CB05/005, CB07/005 hold it beside another blocker) | importer map_905_gzone: numbers 954 / 963 (x2) / 964 (+1) / 958+S (zone + one filter); 951 = face-up G cards named as this card | H (78 uses) |
| 905 hi 0x20, amount2 = an action (4, 15, 17, 20, 242, 981) | step S may choose as many cards as THIS ability's results of that action (17 stood, 242 locked, 981 soul-blasted); replace_value 2 = two per result | 17: BT10/002#1 (reads it with 808 only), EB02/011#1 (x2); 242: FC04/038#1; 981: BT14/035#1 | 4 and 15 only (map_905_results: 958+S on zone 0x1F0000, 952 / 955). NEW = piece P1 (result-count number) | H |
| 905 hi 2, no amount2 ("131073 / None") | the card step S calls must go to an RC this unit is NOT on | BT13/085#1 | our select place 37 (gc1.c; G-BT06/083 has the same Super row) + retail zone low 0x1f. Pure data | H (10 uses) |
| 905 hi 1, amount2 -2 (-3) | step S is optional and all-or-nothing: exactly 2 (3) cards or none ("may discard / rest two") | -2: FC04/043#1, FC04/046#1 (-3: BT10/002#1 step 3) | by hand: a "you may" select (mode 0x20), then an exact-count select. Likely data | M (4 cards) |
| 905 amount2 -4 | step S's cards must have the same card name as the card chosen in the 905's own step | FC04/024#1; CB05/028B#0+W (also "ACT from hand") | retail zone low 0x1f (same name as the last card chosen in select 0) / our 0xF6-0xF7 (namesel.c). Pure data | H (9 uses) |
| 905 amount2 -6 ("zone 0x10001 / 0x210000 / 0x2b0000 / 0x2e0000") | step S's cards must have the same card name as ANY card in the target zone: 0x10001 your units (+ filter), 0x210000 this unit, 0x2b0000 the boosted unit, 0x2e0000 the trigger's unit, 0x6b0000 the units called earlier | BT12/011#0+S09, BT12/023#1, BT13/028#1, EB02/041#1, FC04/010#1, BT10/103#0 | this unit = retail zone low 0x55 (FC04/010 pure data). Others: likely data = a hidden "choose all" select (mode 5) of the reference zone, then zone low 0xF7 (any chosen card's name) later; else NEW tiny zone low "same name as any card of zone Z" | H meaning, M for the data route |
| 905 amount2 -7, replace_value = zone mask | step S chooses "in total" from several zones. Mask bits: 1 hand, 3 drop, 4 damage, 5 RC, 10 circles other than VC, 11 your circles (10 = hand+drop, 40 = RC+drop, 34 = RC+hand, 0x810 = circles+damage, 0x408 = circles+drop). while_value 1 = at most one from EACH zone | BT13/002#1 + CB07/001#1 + BT14/SR05#1 (10); BT13/010#1+S06, EB02/037#1 (40); EB02/012#1+S07 (34); EB02/009#0+S05 (0x408, one each); BT13/062#0 (0x810); RC01/002#0+S02 (four zones, one each, three in total) | retail combined zone highs: 0x33 hand+drop, 0x5E RC+drop, 0x7D RC+hand (exe_zone_high.json); "one each" = two selects in one step. Pure data for 10 keys. NEW small only for circles+damage (BT13/062, action 1306) and Arc Saver's 4 zones | H (16 uses) |
| 905 amount2 -8 | step S's cards must have grade <= the grade of the target card (the card bound in an earlier step) | BT12/022#0 | NEW tiny zone low "grade <cmp> the card this ability bound" (0xE6 / 0x1A2 do it for revealed / put-drop cards) | M |
| 905 amount2 -10 | step S may take ANY card on circles other than VC (locked cards too), not units only | BT13/035#2, BT13/064#0, BT13/085#0, BT13/088#1; CB05/001#1+S01 | drop the 905: the select's own RC zone (or retail zone high 0x13 = RC + GC). Pure data (locked cards = the only gap) | M |
| 905 amount2 -11 | the cards step S calls go to RCs in the same column as the RC chosen before | BT10/069#1 | NEW tiny place "column of the chosen RC" (our place 39 = that one circle) | M |
| 905 amount2 -12, replace_value 2 | step S must choose at least replace_value cards that all share a card name (while_value 0) or a grade (while_value 1) | FC04/030#1; CB05/013B#0 + 013W + S49B + S49W | NEW small select rule "N or more, all same name / grade" | M (2 cards) |
| 905 amount2 -14 / -15 | step S may only take the card(s) with the LOWEST / HIGHEST power in its zone | -14: EB03/002#2; -15: EB03/065#1 | NEW tiny: select filter "lowest / highest power of the zone" | M (1 card each) |
| 905 amount2 -16, target this unit | step S's cards must have power <= the target's power | EB03/025#0 | gbt01.c filter 903 (power <= the chosen card's) with this unit as select 0: likely pure data | M |
| 905 hi 0x80, amount2 3 | step S must choose cards whose grades sum to 3 or more (a Stride-cost style pick as an effect) | BT13/105#0 | NEW tiny select rule "grade sum >= N" (cost 27 does it only as a cost) | H (4 uses) |
| 905 hi 8, amount2 -1, target = a zone | step S may choose any number of cards whose grades sum to <= the number of cards in the target zone | BT12/020#1+S12 | NEW tiny select rule "grade sum <= number" (number 953 = your bind zone exists) | M |

## 2. Action 912 with cond_kind 0x10007 = "stat per count"
`amount` low byte = the stat (1 power, 2 shield, 3 critical), next byte = what is counted (0 = cards of cond_zone = our 918);
`amount2` = the stat value; while_value N = "for every N"; replace_value 2 = back row only. Not parked: 0x201 per rear-guard
battle this turn (our 957), 0x101 per engorge retire, 0x1001 per critical of the cond card.

| their number | what it counts | parked keys | ours / NEW | conf |
|---|---|---|---|---|
| amount 0x401 / 0x402 (flag 4), cond_zone 1, cond_grade = an action | per result of that action in THIS ability (4 called, 20 dropped, 22 put into soul, 27 discarded, 28 returned to hand, 105 returned to deck, 981 soul-blasted) | 22: BT14/066#0; 27: BT12/001#1; 28: CB05/001#1+S01; 981: FC04/006#1; 105 (0x402 shield): FC04/030#1; 4: FC04/024#1 | 4 and 20 only (map_912_called: 918 on zone 0x1F0000 / number 956). FC04/024 = pure data now. Rest = P1 | H |
| amount 0x2001 / 0x2002 (flag 0x20) = "912 count 8193 / 8194" | per OPEN circle of cond_zone: 0x3000e = the opponent's open RCs, 0x10001 = your open circles; replace_value 2 = back row; while_value 2 = every two | BT11/033#1+S29 (shield 10000), BT11/034#1+S30, BT11/064#2 (CONT, back row), BT13/075#1, EB02/031#1 (two entries), FC04/033#1, FC04/039#1 (every two) | NEW small P6: a number "open RCs of a player" (back row flag, / N) for 918's number mode (cond_count; works in a CONT) | H (10 uses) |
| amount 0x801 (flag 8) | per card cond_zone has MORE than the other player's same zone (0x4000e: their hand minus yours) | BT14/053#0 | NEW tiny number "zone count difference" for 918 | M (2 cards) |

## 3. Action 938 = "store a number for a later step"
`amount` low byte = step, next byte = effect index, high word = family; `amount2` = extra.

| their shape | what it does | parked keys | ours / NEW | conf |
|---|---|---|---|---|
| hi 0, target = zone (+ filter) | number of cards in the zone -> that step's effect target_number ("look at as many cards as ...") | BT12/003#1+S01, CB05/015#1+S14, RC01/014#1 (same text shape) | importer map_938_count (number 958+S). Pure data: re-import | H |
| hi 0x10 (second 938 of the row) | ADD another zone's count to the stored number (units named "Maiden of" + face-up G cards named so) | BT12/023#1 | NEW tiny: a sum of two counts (or 958+S taking a second condition) | M |
| hi 1 | the count -> the later effect's AMOUNT (Soul Charge as many as cards in your soul; draw / CC / SC per chosen unit) | BT11/040#1 | P7 (number as an effect amount); 918 stat 5 already draws per count | M (3 cards) |
| hi 2 + target_number = an action | results of that action -> a later effect's target_number (4 called -> "put that many deck-top cards into the damage zone") | BT13/005#2+S01 | P1 (called = zone 0x1F0000, so 958+S may already do it: likely data) | M |
| hi 3 + target_number = an action | results of that action -> a later effect's AMOUNT (31 healed -> deal that much damage; 41 put on the deck -> draw that many) | FC04/003#1, CB05/005#1+S05 | P1 + P7 | H (5 uses) |
| hi 8, amount2 N, target deck + filter | reveal deck-top cards until N cards passing the filter show up ("until two grade 1") | BT12/014#0+S10 | NEW small: "reveal until N matching" count (no piece found in ours) | H |

## 4. Other actions (one line each)

| their number | what it does | parked keys | ours / NEW | conf |
|---|---|---|---|---|
| 936 | CONT marker "you may pay <another cost> for Stride". The row holds NO cost (amount 1-3, amount2 -1 / -2 / -4 = modes; replace pair = which G units): the DLL must hold each card's cost by card id | BT11/005#1+S03, BT12/066#0, BT13/006#1+S02, BT13/066#1 (AUTO: next Stride this turn), BT14/008#0+S03, BT14/014#0+S09, BT14/054#0, CB07/040#1, EB02/020#1+S11, EB02/046#1 (15 keys, 10 cards) | NEW P2: an alternative Stride cost OFFERED BY ANOTHER CARD (vanguard, rear-guard, hand card): the Stride step may pay that card's hidden cost row. Base: gunits.c E22 Sebreeze (second kind-8 row) + 1951 | H meaning |
| 914 | "your opponent cannot call grade G cards from hand to GC": amount = G, replace_value 1 = "G or greater", amount2 1 / 0x700 = the grades of the cards this effect moved / bound | plain: BT14/012#2+S07, BT14/084#0, EB02/055#1, EB03/071#0; ">= 1": BT12/001#1; bound grades: BT11/002#1 | plain = retail 281 (status 150), ">=" = retail 74 (status 42): pure data. "Grades of moved cards" = NEW small P3 | H (30+ uses) |
| 921 | amount -1: "this unit loses this ability until end of turn"; amount 2: the targets' AUTO abilities cannot be activated (duration given) | -1: BT14/042#1; 2: BT14/010#1+S05, BT14/011#1+S06 | retail 308 (LostThisAbility) / retail 411 (CannotActivateAutoAbility) or 300. Pure data (042 also needs its trigger) | H |
| 964 | "during that damage check, all trigger effects are nullified" (on the opponent's player card, after action 26) | BT13/003#1 | bt17.c action 907 (the opponent's next trigger check this turn is nullified) + retail 26. Pure data | H |
| 979 | put the chosen card on your VC as a heart (amount2 3 = as a Legion heart) | EB02/016#1+S09 | gunits.c 1963 (heart place). Data; unchecked: the row then returns this card (now a heart) to hand with action 10 | H |
| 983 | remember the ORIGINAL power of the target (amount 1 = add, -1 = subtract); the next action 1 with no amount uses it | EB02/057#0, EB03/008#0+S04, BT11/029#1+S35 (needs sub-event 28) | gc1.c 1944 (+ original power of the first card of select 0) / geb01.c 913 (minus). Data by hand: make the called unit select 0 | H |
| 981 | Soul Blast the chosen cards as an EFFECT ("Soul Blast any number") and count them | BT14/035#1, FC04/006#1 | retail 20 on soul cards moves them; the count needs P1 | H |
| 985 | the targets ALSO get names / clans / races: amount2 1 = all of the opponent's vanguards' names, clans, races, nations; amount 2 = this card's race (Abyss Dragon) | BT11/037#0, FC04/017#1 | NEW P9 (retail 236 TreatSpecifyCard gives one card's name only; statuses 94 / 209 look close) | M |
| 902 / 908 | 902: the target is also regarded as another card (amount = zone high of the name source: 27 the chosen card, 33 this unit, 46 in BT12/010's granted row = all soul cards); 908 amount2 -1: two chosen units get each other's names | 902: EB02/071#0; BT12/010#1+S08 (with 909); 908: TD12/013#2 | gc1.c 915 (= retail 236 on the first card of select 0). EB02/071 pure data; TD12/013 = 915 twice with the 913-IS filter; "names of all soul cards" = P9 | H / M |
| 819 | "choose one of your vanguard's LB5 abilities, it becomes LB4" | CB07/019#2 | gc1.c 916 holds only while the noting unit is on an RC; this one is bound for cost: NEW tiny "until end of turn" form | H |
| 687 | amount 4: the unit does not REST when it attacks, up to three attacks this turn (seen in the DLL log, W2M16.md) | EB03/001#1 + BT14/SR03#1 (Stark) | NEW P12 | H |
| 688 | amount2 1: an additional main + battle phase after this battle phase (seen in the DLL log, W2M16.md) | FC04/018#1 | NEW P12 (extraturn.c 910 is a whole extra turn) | H |
| 911 | the opponent puts a hand card of their choice on an open RC of theirs as a locked card (amount 1 = one; target 14 + amount2 1 = one per card in their damage zone) | CB06/002#1 (twice), FC04/014#1 | solved as data in our G-BT05/007 Chaos Universe: open-RC select (mode 0x15, places 1 / 39) + chooser-1 hand select + facedown.c 902 + action 4 + 242 on 0x1F0000 (retail 241 FightActPutLock exists too) | H |
| 998 | amount 1: until end of turn your trigger effects are given to ALL of your units | BT14/002#1+SR01 | NEW (one card) | M |
| 1040 | put the cards left in the chosen list (not called) on top of your deck in any order | BT14/002#1+SR01 | retail deck-top put (action 148 family) on the 913 "not chosen" rest: data | M |
| 1003 | this unit gets the chosen unit's CURRENT power until end of turn | BT14/012#1+S07 | P10: 1944 is the original power; NEW tiny (or retail 135 / 381 power-by-card) | M |
| 1027 | amount 2: Soul Charge 2 for each face-up G zone card | BT14/012#1+S07 | P7 (number 963 = two per face-up G card exists) | M |
| 1028 | amount 3: Soul Charge 3 and count the charged cards that have the revelation ability (the next select uses it) | BT14/019#2 | P1 with a filter (soul-charged cards with keyword 69) | M |
| 1029 | ride the chosen card on VC as STAND (superior ride from the deck) | BT14/052#0, CB07/008#0+S07, CB07/025#0, CB07/029#0 | retail 167 / 132 (FightActRide): data; 052 also has cond 1013, the CB07 three are ACT from hand + name parts 782-784 | H |
| 1030 | stand the chosen units; if this unit was one of them, put the bottom card of your deck into your hand | BT14/065#1 | data by hand: 17 + 913-IS + a deck-bottom target (unchecked) | M |
| 1032 | of the two revealed cards: one to hand, the other to soul (one only -> hand) | BT14/055#1 | data by hand (11 then 22 on the 913 rest); the trigger 0x7800030f is the blocker | M |
| 1035 | CONT in hand: when this card would be placed on RC, drop up to two grade 2 soul cards and gain ALL their abilities until end of turn | BT14/024#1+S12 | NEW big one-off | M |
| 1036 | CONT: cards you would discard for the Stride cost may be called to RC instead | CB07/009#1+S08 | NEW small, beside 1951 / status 591 (Chronofang binds them instead) | H |
| 1039 | amount 4000: each target gets +4000 per critical of that unit | CB07/013#1 | NEW tiny (918 per own stat; their 912 0x1001 is the same) | M |
| 1047 | the opponent cannot call from hand to GC cards with the same grades as the chosen (revealed) cards, that battle | CB07/004#1+S03 | P3 | H |
| 1049 | return ALL your rear-guards with the same names as the chosen cards to hand; the next stat is "per two returned" | CB07/005#1+S04 | data for the return (0xF7 name zone + 28); "per two returned" = P1 | M |
| 1050 / 1026 | 1050: the opponent's vanguards and rear-guards lose all abilities, grade and power become 1; 1026: deal one damage to the chosen vanguard | BT14/003#1+SR04 | 1026 = retail 26; 1050 = retail 420 + 262 + NEW "power becomes N" | M |
| 1051 | grants: if the opponent has only one guardian, attacks of your brave units hit whatever the power | BT14/004#1 | NEW one-off (retail statuses 96 / 134 are close) | M |
| 1052 + cost 1033 | 1052: an additional turn, its ride phase skipped, this card Strides at its main phase start. Cost 1033 (0x40409): turn 4 other face-up G cards (filters) face down | BT14/005#1 | parts exist: extraturn.c 910, retail 371 (SkipRidePhase), gunits.c 1968, gc1.c 1957 (face down, an action), event 1955. NEW: the cost type + the delayed Stride | M |
| 1053 | CONT in hand: this card counts as a Heal trigger card for the cost of calling a G guardian | CB07/015#0+S11 | NEW tiny in gunits.c's G guard cost check | H |
| 1054 | choose an ability of your heart (replace = name part) and this unit gets it | CB07/006#1+S05 | NEW: extend gc1.c 1960 (copy an AUTO of a G zone card) to a heart's ability | M |
| 1055 / 1056 | 1056: declare a grade (3 or less) and Soul Charge until a card of that grade is charged; 1055: +10000 power / shield per card charged | CB07/039#0 | NEW one-off (declare.c declares a grade; loop + count new) | M |
| 1058 / 1334 | choose circle(s) other than VC (1058 one; 1334 up to two per face-up G card), ALL cards on them go to the drop zone; cond 1344 = how many of YOURS went | BT13/008#0+S04; BT13/009#2+S05 | NEW P8: a circle select (both players, locked cards too) + number 963; 1344 = number 956 | M |
| 1059 | the chosen rear-guards exchange positions freely | BT13/110#0 | retail 182 swaps two: repeat it (INEXACT) or NEW tiny | M |
| 1065 | (a) G-CB07 Harmony rows, step 2 on this unit + the placed unit: "both become in harmony" = the 993 of the G-CB01 Harmony rows under a new number. (b) target 0x26000e amount 1 (Glendios): the opponent puts all possible damage-zone cards on RCs as locked cards | (a) CB07/003#1+S02, 014#0, 024#0, 041#0, 043#1; (b) CB06/004#1+S02 | (a) our Harmony row (the 993 map). Pure data, 6 keys. (b) see section 5 | H |
| 1300 | draw up to as many cards as your opponent's REST rear-guards | EB02/002#1 | 918 stat 5 (draw per count) on the opponent's RCs + filter 912 (rest). Pure data ("up to" lost) | M |
| 1306 | amount N: turn N cards in total on your circles or in your damage zone face up (= 905 -7 mask 0x810 + action 128) | BT13/047#2, EB03/024#2 (both ACT in the G zone), EB03/055#0 | NEW small zone "your circles incl. locked cards + damage zone" (lockpick.c = the circle half); the G-zone ACTs also need circle 23 + a face-down cost | H |
| 1309 | with 833: this drop-zone card may be chosen as a grade 3 for a cost that takes a card from the drop zone | EB03/035#0 | NEW tiny (833 part = retail 206, but limited to "Dimensional Robo" G units) | M |
| 1310 | choose a column: the opponent cannot call to the RCs of that column during the next turn | EB02/006#0+S02 | NEW P8 (retail 60 CannotCallFront / their 935 amount 1 are whole-field) | H |
| 1313 | CONT: of the opponent's units in this unit's column only one may STAND in their stand phase | EB02/044#0 | NEW P8 (retail 146 CannotStandInStandPhase is per unit) | M |
| 1314 | CONT: the opponent's units in the same columns as their locked cards cannot intercept | EB03/071#1 | retail 71 (CannotIntercept) on a NEW zone low "their units in a column with their locked card" | M |
| 1328 | Drachma: retire and bind ALL the opponent's units (vanguard too); they pick 3 hand cards, discard 2, ride 1 as STAND (from soul if no hand; lose if neither) | BT13/001#1 + BT14/SR02#1 | NEW big one-off | H |
| 1329 | CONT: this unit's drive = the number of cards in the opponent's damage zone | BT13/003#2 | NEW tiny: 918 with stat "drive" (918 has 1, 2, 3, 5) | H |
| 1336 | amount 11000: the chosen vanguard's power becomes 11000 and cannot change except by guardians' shield | BT13/013#1+S09 | NEW small "power becomes N (+ frozen)" (also needed by 1050) | M |
| 1337 | CONT: the opponent cannot call to GC from hand or G zone cards with grade < the number of cards with the name part (replace 2 / 60) in your soul | BT13/024#1+S12 | P3 with a dynamic grade (retail 46 GuardianCallLowerLimit is close) | M |
| 242 / 1024 / 1025 | 242 = retail lock (FC04/038: only its 905 count blocks). 1024: double the boosted unit's power, +1 critical if it has GB2. 1025: the opponent cannot call from hand to GC nor intercept that battle | CB07/050#0; CB07/042#0 | 1024 = P10 (NEW tiny: + its own current power); 1025 = retail 73 + 71: pure data | M |
| cost 990 (cost 0x103de) | COST: put a card from your hand (+ cost filters) on your RC as a locked card | CB06/024#0, EB03/009#0+S05, EB03/070#0 | NEW small cost type, or the effect recipe of 911 with your own hand as step 0 (INEXACT: not a cost) | H |

## 5. Lock pieces (G-CB06 / G-TD15) and the prose rows
- **CB06-L1 "the opponent puts cards on RC as locked cards"** (their 911 hand, 994 drop zone, 1065(b) damage zone; cost 990 = your
  own hand): CB06/002#1, CB06/023#0, CB06/004#1+S02, FC04/014#1, CB06/024#0. Steps: the opponent picks the card(s) -> each goes to an
  open RC of theirs, not as a call -> locked. Ours: the G-BT05/007 recipe (902 + action 4 + 242, places 1 / 39, chooser 1).
  CB06/002's "choose one of their locked cards, they put it into their damage zone face down" (their 991) = select on zone 0x10065
  + retail 319 / 137. CB06/004's "as many drop cards as were put, into the damage zone" = number 958+S on zone 0x1F0000 + 319;
  their 941 amount 1 = nounlock.c 900. Data by hand (H meaning, M that it runs first time).
- **CB06-L2** CB06/003#1+S01 (their 992 + cond 890): per face-up G card choose a locked card and a rear-guard of any player, unlock /
  lock each; "if you unlocked" = our condition 1085. Data: two selects with count 954 (zone 0x10066 -> 247, both RCs -> 242).
- **CB06-L3** CB06/005#1+S03 (their 1057): the opponent locks one of their rear-guards per face-up G card = chooser-1 select, count
  954, action 242. Pure data.
- **CB06-L5** CB06/007#1+S05 (their 382 + 0x54000000 + 163): event 242 (the opponent's locked card is unlocked) + the 1/turn flag
  their row has + retire "that unit" (unlocktarget.c) + draw if retired (retail result condition 59). Data; "not retired by this
  card this turn" becomes once per turn.
- TD15/003#1 (cond 891): history "a locked card was unlocked this turn by YOUR card's effect": NEW tiny turn counter (1085 is per
  resolution). TD15/008#0 (935 amount 4): "this unit cannot be locked by card effects": NEW tiny status (935 amounts: 1 no RC calls,
  3 not into deck = our 594, 5 not into soul, 6 no G guardians / grade 0 to GC). CB06/026#0 = a filter (other list).
- Prose rows not in the tables above. G-BT11/018 = their 982: dominate an opponent's back-row grade 1 and move it to YOUR GC as a
  guardian (NEW; retail 176 FightActMoveGuardian is nearest). G-BT11/104 = their 988 amount 1: the opponent's effects that choose
  your units must include this unit (NEW). G-BT10/004 = 905 on the revealed zone 0x1E0000 + race filter (count of revealed High
  Beasts: 958+S on that zone, likely data). G-BT10/010 = 954 + 951 + a same-name reference (P4). G-BT12/043 "if none were put" =
  retail result condition 134 (type 36 negated): pure data. G-BT12/074 is not in the Super pool. G-CB05/013 = 905 -12 + retail 167
  (ride as REST). G-CB05/020 = the opponent picks one of two revealed cards (chooser 1), then "same name as that card" (0x1f after
  their pick: likely data). G-CB05/S52 = their 818 "LB4 active at three or less damage" = bt17.c's enabler id list (G-EB01/025
  Dailion is in it): add the ids, no row. G-RC01/017 = a ride-from trigger + GC limit "other than grade 1" (retail 281 x3 or P3).
  G-CHB02/037 = their 435 "if hit, it does not retire" (NEW tiny; retail status 129 is close). The other prose rows of G-FC04 /
  G-BT10-12 / G-CB05 / G-RC01 are named in sections 1-4 by key, or are event / filter / condition rows (the other list).

## Same piece (numbers that are one mechanic)
- **P1 result-count number** "how many cards THIS ability <called / retired / put into drop / discarded / put into soul / returned
  to hand / returned to deck / bound / stood / rested / healed / locked / soul-blasted / drew>", usable as a select count, a 918
  per-count stat, an effect amount and a compare: 905 hi 0x20, 912 0x4xx, 938 hi 2 / 3, cond 808 subj N with a count, cond 1344,
  1028, 1049. Ours has call (0x1F0000), retire (952 / 955 / 1082), put drop (956 / 1080), unlock (1085), discard (1086), put damage
  (1084). About 16 keys here + about 40 "cond 808" keys of the other list.
- **P2 alternative Stride cost** 936 (15 keys); 1036, 1309, 1053 are small cost changes in the same code area.
- **P3 GC call limit by grade** 914 (amount2 forms), 1047, 1337, RC01/017; plain forms are retail 281 / 74 / 73.
- **P4 same-name reference** 905 -4 / -6, their filter 9 0x2901xxxx, 1049, CB05/020: retail 0x1f / 0x55 + namesel.c 0xF6 / 0xF7.
- **P5 put on RC as a locked card** 911, 994, 1065(b), cost 990, with 991 / 992 / 1057 / 941.
- **P6 open circles** 912 0x2001 / 0x2002 (9 keys).
- **P7 number as an effect amount** 938 hi 1 / 3 / 5, 1027, 1300; 918 stat 5 is the start.
- **P8 circle / column pieces** 1058, 1334, 1310, 1313, 1314, 905 -11.
- **P9 extra names / races** 985, 902 amount 46 + 909, 908. **P10 power from another card** 983, 1003, 1024 (ours 1944 / 913).
- **P11 select rules** 905 -12, -14, -15, -16, -8, hi 8, hi 0x80, hi 1 -2. **P12 extra attacks / phases / turn** 687, 688, 1052.
- One-offs: 1328, 1050, 998, 1035, 1051, 1054, 1055 / 1056, 982, 988.

## Pure data (no engine code; existing numbers, by hand or re-import)
Firm (51 keys): 914 plain -> 281: BT14/012#2+S07, BT14/084#0, EB02/055#1, EB03/071#0. 964 -> 907 + 26: BT13/003#1.
1065 Harmony: CB07/003#1+S02, 014#0, 024#0, 041#0, 043#1. 921 -> 308 / 411: BT14/010#1+S05, BT14/011#1+S06. 902 -> 915: EB02/071#0.
979 -> 1963: EB02/016#1+S09. 983 -> 1944: EB02/057#0, EB03/008#0+S04. 905 -7 -> zone highs 0x33 / 0x5E / 0x7D or two selects:
BT13/002#1, CB07/001#1, BT14/SR05#1, BT13/010#1+S06, EB02/012#1+S07, EB02/009#0+S05, EB02/037#1 (the last five still carry an
808 count / filter / event of the other list). 905 -10: BT13/035#2, 064#0, 085#0, 088#1. 905 hi 2 -> place 37: BT13/085#1.
905 -4 + 912 per called: FC04/024#1. 905 -6 this unit -> 0x55: FC04/010#1. 938 hi 0: BT12/003#1+S01, CB05/015#1+S14, RC01/014#1.
905 soul count: CB05/003#1+S03. 1025 -> 73 + 71: CB07/042#0. 1300 -> 918 stat 5: EB02/002#1. BT12/043#0 -> condition 134.
818 -> bt17.c id list: CB05/S52B#0+S52W.
Likely, needs a vgsim check (23 keys): CB06/002#1, 023#0, 004#1+S02, 003#1+S01, 005#1+S03, 007#1+S05, FC04/014#1 (lock
recipes); 905 -6 by select-all + 0xF7: BT12/011#0+S09, BT13/028#1, EB02/041#1; TD12/013#2 (915 twice); EB03/025#0 (filter 903);
FC04/043#1, FC04/046#1 (may + exact 2); BT13/005#2+S01 (called count); BT10/004#1+S02 (revealed count).
