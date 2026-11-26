# vgsim: code meanings checked against VGDD2.exe (2026-11-07)

User: "Verify codes" (the mirror audit's UNVERIFIED meanings, most-used first). UNVERIFIED for the vintage mod rows:
**187 -> 68** (events, actions), then **68 -> 6** (part 2: conditions, costs, zones, select modes, circles).

## How

- **Events**: the trigger dispatcher 0x1402d5280 has one case per event (switch, 466 events). Each case's code was read:
  its turn / phase checks and its subject handler. Handlers: `subject_this_card` 0x1402d7920 (this unit), `sub_1402d7aa0`
  (your card, this one too: grade 0x1402d7670 + trigger filters + `sub_1402d8660` same owner, card in a valid zone),
  `sub_1402d7b10` (your OTHER card: same + not this card), `sub_1402d7a30` (your opponent's card: `sub_1402d8500`), source
  checks `sub_1402d86f0` / `sub_1402d8590`, the column test 0x140126260 (VC/BC, FL/BL, FR/BR; a unit's own circle counts).
  Table: tools/vgsim/data/exe_events.json.
- **Actions**: the effect dispatcher 0x1402f5140 switch; each case's builder names the act class it creates
  (FightActCall, FightActBind, ...); status actions go through the action -> status table 0x140802920 (eAdditionalKind names).
  Table: tools/vgsim/data/exe_actions.json.
- `vgsim audit` reads both tables (notes/vgsim/vgsim_mirror_audit_20261107.md).

## vgsim corrected to the game

| Code | The game | vgsim had |
|---|---|---|
| event 193 | during your turn, **this card** goes from the soul into the drop zone (case 0x1402d5cad: turn check, then "this unit"; retail D-BT08/012) | any of your cards, any turn |
| event 307 | your unit's attack hits a vanguard, **this unit too** (retail D-SS09/010 "When your unit's attack hits") | other units only |
| event 395 | your unit placed on RC from the soul, **this unit too** | other units only |
| event 119 | your **other** unit placed on VC | any unit |
| events 295 / 401 | same column **including this unit's own circle** (column test + "your card") | other circles only (80 stays "your other": its case calls sub_1402d7b10 after the column test) |
| event 333 | your opponent's unit is retired from GC (fired to the other player) | never fired |
| marker 0x102 | "by this unit's ability" (our disp_hook) | not supported (TD12/001 #4) |
| trigger grade | honoured for the ~50 events of the game's grade test | 6 events |
| action 315 | status Power: +N per your other unit with this card's name on VC / RC (retail BT04/079 Snogal) | unknown (BT11/102 Mass Production Sailor did nothing) |

Every other event and action the vintage rows use already matched.

## Card problems this found (vgsim now shows them; card fixes are the user's call)

1. **BT14/069 Myth Guard, Denebola #0 and BT14/072 Myth Guard, Achernar #0 (United Sanctuary / Genesis)** never trigger in
   the game. "When your 'Myth Guard, X' is put into the drop zone from your soul" sits on event 193 = THIS card only; the
   holder is on RC, so another copy going soul -> drop never matches. No retail event means "your other card from the soul
   to the drop zone": an exact fix needs an engine event (e.g. a re-fire of 192 as "your card", as bt12_e1.c re-fires 119
   as 591). The negative checks now flag both ("the printed event triggers it": no).
2. **BT14/056 Dolgal Liberator #0 (United Sanctuary / Gold Paladin)** prints "another of your units with Liberator attacks and
   hits"; event 307 includes this unit, and Dolgal has "Liberator" in its name, so it also triggers on its own hit.
3. **BT15/078 Silver Thorn, Upright Lion #0 (Dark Zone / Pale Moon)** prints "another of your units with Silver Thorn is
   placed on RC from soul"; event 395 includes this unit, so it triggers when it is placed from the soul itself.
4. BT11/102 Mass Production Sailor: the row (action 315, as retail) counts OTHER copies; the mod's text says "each unit
   named ...". Wording only, or the card means its own copy too: check the printed card.

**Fixed 2026-11-07 (top session, user: "fine fix them"), engine 10.6.92 + vintage_bt14 0.1.16 + vintage_bt15 0.1.17,
installed, not seen in game:** new events in otherev.c, run by markers.c firecore_hook after the game's own dispatch:
905 = 307 for your OTHER units (Dolgal; its 0x2e0006 condition removed), 906 = 395 for your OTHER units (Upright Lion),
907 = 192 (fired at 0x140333d8d for every card leaving the soul for the drop) for ANY of your cards, owner + trigger
filters on the card (Myth Guards). "Other" = LIVE(extra) != LIVE(self), the compare of the game's own handler
0x1402d7b10. Self tests: core / fighters / add-on vt7 all 0 failed (core: the known fan-characters check). vgsim must
mirror 905-907 (told the vgsim session). BT11/102 not changed.

## Checks after the corrections

Scenario on every vintage ability: 0 of 1378 flagged; your decks 0 of 471. Negative + trigger-control checks: 413, 2
failed (the Myth Guards). vgsim tests: 176 OK.

## Left (68 UNVERIFIED)

Conditions 18, target zones 16, costs 12, number modes 6, durations 5, zone lows 5, choosers 3, condition joins 2,
circle 1. Same method next: the condition dispatcher 0x1402e3410 switch, the zone resolver 0x1400b8980, cost_req_flags.

## Part 2 (user: "Keep verifying"): 68 -> 6

Read from the exe: the condition dispatcher 0x1402e3410 case of every condition the vintage rows use (and its helper),
the cost type -> pay kind switch 0x1402ddfb0 + pay table 0x14080b540 (act class per cost), execute_cost_part
0x140322650, zone_high_resolve 0x1400b8980 (two-level table, byte index 0x1400b8fc4), target_collect 0x1400b2790,
zone_low_qualifiers 0x1400b5f50, select_kind_setup 0x140311a50, circle_check 0x140312ca0, duration_active 0x1403186c0.
`vgsim audit`: exe 245, hook 32, UNVERIFIED 6 (durations 1/2/4: they become status end events 4/3/8 via 0x1402f6710,
where those expire is not read; choosers 256/1/257: the reading code is not found yet).

### vgsim corrected to the game

| Code | The game | vgsim had |
|---|---|---|
| condition 250 | your vanguard's attack has NOT hit this turn (history 10 SelfVanguardHit; written per unit hit, rear-guards too, 0x1400d1724) | "fourth battle or more" |
| conditions 46 / 251 | history 10 >= 1 / <cmp> count | not implemented |
| condition 43 | (your count - count) <cmp> the opponent's count of the SAME query (EB07/020, BT13/099 compare hands) | always the opponent's rear-guards |
| condition 41 | a card of the list whose grade FAILS <cmp> count | "no card passes" (same for one card) |
| condition 10 | the HIGHEST power of the list (0 if empty) <cmp> count | any card |
| condition 281 | no card of the list stands unlocked; empty list -> this card stands | every unit rested + a "three" special case |
| condition 47 | the subject (last card of the list, else this card) is not a boosted attacker; no battle -> true | needed a battle |
| condition 53 | the OWNER's attacks this turn (history 27) | the turn player's |
| conditions 11 / 53 | compare 0 = always true (ecompare) | defaulted to == |
| conditions 59 / 159 / 58 / 210 | this ability's result list: has Retreat (8) / has "chosen" (0x1a) / has no CounterBlast (7) / has no Discard (2); COSTS write it too (every paid part with cards writes 0x1a) | the step before's select |
| condition 102 | you rode by a card's effect this turn (any ability; history Ride flag 0x10) | "by this ability" |
| condition 162 | YOU have a locked rear-guard: the query's player is the owner ([ctx+4]; word 2 would be both) | the opponent's |
| CONT durations | 0x80000 = your turn but NOT the end phase; 0xA0000 = the opponent's turn (not end phase); 0x10000 = while this card is the battle's attacker | 0x80000 any phase of your turn; 0x10000 only for action 281 |
| select mode 0xC | a plain choose (same setup as mode 1, "up to" works) | auto-picked the last card |
| header circles | 12 = bind zone (retail BT08/017), 13 = deck, 11 = trigger zone, 19 = damage zone | 10 mapped to bind (dead), 12/13/11 missing |
| action 26 | deal N damage (card+0x28 += N, 0x140114b70) — exe_actions.json said "FightActDiscard" (scan ran into case 27; rescanned with case bounds: also 148, 286 fixed) | (vgsim was right) |

Checked and already right: conditions 6, 39, 300, condition joins 1/2 (0x1400aff90), costs 1 2 4 5 6 7 9 10 11 12 15
20 34 (act classes; cost 20 = reveal + ReturnDeck WITHOUT the top flag 0x800 that cost 10 sets: top vs bottom of cost 20
is not settled), zone highs 0 1 0xC 0xE 0x19 0x23 0x25 0x26 0x63 and the target_collect ones, zone lows 2 3 0x18 0x1F
0x95, select modes 2 4 5 7 0x29.

### Card problems this found (not fixed: the user's call)

1. **BT13/015 Star-vader, Colony Maker, BT13/080 Devastation Star-vader, Tungsten, BT13/083 Star-vader, Chaos Beat
   Dragon (Star Gate / Link Joker)**: "if your opponent has a locked card" is condition 162, which the game reads on YOUR
   OWN rear-guards only. Locking the opponent's units does not turn them on; locking your own (Maelstrom / Yatagarasu
   costs) does. Retail 162 cards (D-SS04/005, 006, DZ-BT06/088) say "any player" and have the same limit. One in-game
   check settles it: lock an opponent's rear-guard, attack with Tungsten: no {POWER}4000.
2. **BT11/025 Candle Celestial, Sariel (United Sanctuary / Angel Feather)**: "If you put a card into your damage zone
   this way" is condition 159, true as soon as the CB cost is paid (the cost writes 0x1a). Pay CB1, choose no card from
   the deck, and you still put a face-up damage card into the drop zone (a heal 1).
3. Minor, same as retail BT02/042: BT11/088 Dragon Dancer, Julia and BT13/093 Tidal Rescue Sea Turtle Soldier do not
   shuffle when the revealed card is another clan (the 41 conditions read the revealed card WITH the clan filter, so the
   list is empty).

Checked fine: BT15/008 Maelstrom "Reverse" #3 (250 = "your vanguard has not hit this turn" is right for its end-of-
battle check), EB07/020 / BT13/099 (hand counts compare right in the game), EB09/020 (47).

### Checks after part 2

vgsim tests 179 OK. Scenario on every vintage ability: 0 of 1378 flagged; your decks 0 of 471. Negatives: 413, 2 failed
(the Myth Guards, being fixed elsewhere).

## Engine 10.6.92 (top session's card fixes) mirrored

otherev.c (ours): 905 = the game's 307 for ANOTHER unit (BT14/056 Dolgal Liberator), 906 = 395 for another unit (BT15/078
Silver Thorn, Upright Lion), 907 = 192 re-fired to the owner's cards with the trigger filters on the event card, any turn
(BT14/069 / 072 Myth Guards; filter 1 = own name). vgsim (engine_at_least(92)): engine.move fires 907 after 192, the
soul-placement fires 906 after 395, the hit step fires 905 after 307; _trigger_check refuses 905 / 906 when the holder is
the event card. Scenario: 905 attacks with another unit and hits, 906 is a soul placement, 907 puts a named card soul ->
drop. Tests 180 OK (test_otherev_events: each card triggers on another card and not on itself / other names).
Checks: the four cards resolve; negatives 413 of 413 pass (the Myth Guards' "printed event triggers it" now passes);
scenario 0 of 1378 flagged.

## GUESS / APPROX cards (user: "read the guess cards and try to fix them"), 78 -> 11

Every ability marked GUESS / APPROX in the set coverage notes was read against its text and the exe facts above.

**Settled by the exe, no change (notes now say "exe-checked"):** filtered Counter Blasts (BT11/002 013 045 062,
BT12/045 066 078 090, EB07/002 003 005: cost_req_candidates applies the cost selector's filters to every cost type);
"with {LB:4}" filters (BT12/082 084 096 098, BT13/051 055 056 071 073 074: filter 8 = header keyword, on triggers
card_has_keyword of the live event card); Quintet Walls (BT14/011 012 013 016, BT15/010 015 017 020: history lists such
as 0x1e go through the target query's filters, 0x1400bf0f0 -> 0x14011b360); type 0xB costs from drop / RC (BT13/042,
BT14/002 048 061 074, BT15/050); BT11/095 ride from looked cards; BT11/102 flat +1000 (it DOES count itself: the earlier
"wording" report was wrong); BT13/001 action 137; BT13/003 / 004 three filter pairs; BT13/016 + BT14/014 0x6b at the end
of the turn (this turn's Call history by the card); BT13/019 two grants; BT14/004 #1 CONT grant to GC; BT14/008 0xe0001
and actions 334 / 80 in a CONT; BT15/019 0x29000e; EB07/006 action 39; EB08/013 024 event 369 + clan; TD10/007 012 kind 43
compare 4; BT15/000 #3 / 006 #1 (382 handled by the Я units' own hidden rows).

**Real bugs fixed in hand_encodings.py (built: NOT yet, the game was running):**

| Card | Bug in the game | Fix |
|---|---|---|
| BT13/015 Colony Maker, BT13/080 Tungsten, BT13/083 Chaos Beat Dragon (Star Gate / Link Joker) | "your opponent has a locked card" was kind 162 = your OWN locked rear-guards | kind 5 zone 0x10065 (the opponent's locked units; retail D-SS04/T01#3) |
| BT13/009 Emergency Celestial, Danielle (United Sanctuary / Angel Feather) | event 391 includes itself: put into damage, it could call itself | step-0 condition kind 5 zone 0x2e0006 (the event card is another card) |
| BT11/025 Candle Celestial, Sariel (United Sanctuary / Angel Feather) | the author's kind 159 is true once the CB is paid: a free heal with nothing found | AFTER_DONOR layer in BT11 apply_hand: kind 5 zone 0x1b0000 (the card chosen in step 0; retail D-SS11/054#1) |
| BT14/089 Stealth Beast, Deathly Dagger (Dragon Empire / Murakumo) | zone low 0x5d = "a different name from this card": the +3000 on almost every boost | step 0 selects the boosted unit (0x2b0000, mode 5), step 1 counts units with its name (0x1001f) >= 2 (retail DZ-BT01/017#1's two-step shape) |
| BT14/003 Grand Ezel Scissors (United Sanctuary / Gold Paladin) | you chose which locked cards to unlock | select mode 5 (all of them) |
| BT14/042 Maiden of Cherry Stone (Zoo / Neo Nectar) | cost 0x14 (reveal + deck, no top flag: maybe the bottom) | cost 0xA on this unit (retail BT05/022#0) |
| BT14/046 Sanctuary of Light, Little Storm (United Sanctuary / Royal Paladin) | the rider's clan was not checked | step-0 condition Royal Paladin vanguard (the rider) |
| BT14/063 Scarlet Lion Cub, Caria (United Sanctuary / Gold Paladin) | an Ezel REAR-GUARD boosted counted too | step-0 condition kind 5 zone 0x2002c + Ezel (your Ezel vanguard is in this battle) |
| BT15/003 Liberator, Monarch Sanctuary Alfred #1 (United Sanctuary / Gold Paladin) | locked cards may stay on RC | second action 39 on 0x10064 (your locked cards) |
| BT15/027 Starry Skies Liberator, Guinevere (United Sanctuary / Gold Paladin) | four rear-guards at most (+20000) | step 0 takes the first count: five (+25000) |
| BT15/033 Ruin Magician, BT15/072 Praseodymium (Star Gate / Link Joker) | four at most | five (still "rear-guards with Я", not different names) |
| EB09/001 #2 Dragonic Nouvelle Vague (Dragon Empire / Kagero) | also when attacking a rear-guard | CONT condition kind 5 zone 0x20093 (the opponent's vanguard is in this battle) |
| EB09/006 Nouvellecritic Dragon (Dragon Empire / Kagero) | "reveal" was only "have it in hand" | a real reveal cost (type 5, zone 0x40001, D-LBT02/034#0) |

**Still approximate (11):** BT13/007 / 081 (timing of an unlocked card: needs a game test), BT14/019 (one for each),
BT14/056 (the other session's Dolgal, note stale), BT15/003 (deck order), BT15/005 (lock one or more), BT15/028 (via the
hand), BT15/033 / 070 / 072 (different names: no game count for it), EB06/027 (event 162's fire sites not read).

vgsim: zone 0x2e applies low 6 (other than this card), zone low 0x1f on units; tests GuessFixes (Danielle, Deathly
Dagger, Sariel) wait for the install (vgsim reads the installed runtime).

## The last approximations (user: "fix these i guess they need engine work")

**Engine 10.6.93** (built 2026-11-07, self tests pass; core has only the known fan-characters hook check):
- `diffnames.c` condition **1064** = the number of different card names among the cards the condition's selector finds
  <cmp> count. The game's own build_card_query 0x1400b9740 with the dispatcher's arguments (player = ctx+4, ctx, a2, as
  kind 43 at 0x1402e37dd), query_collect 0x14011b590, query freed with 0x140003200; names via card_name_of
  (decl_same_name), so an SP printing is the same name. BT15/033 Ruin Magician, BT15/072 Praseodymium (five steps) and
  BT15/070 Erbium (four CONT steps + the hidden fifth) count DIFFERENT names now.
- `namesel.c` zone low **0xF6** = the same name as the FIRST card chosen in select 0, when two or more were chosen (else
  matches nothing). Found on the way: the game's **0x1f is the LAST chosen card only** (0x1400b60fe takes the last
  record), so BT14/019 Master Wisteria (Zoo / Neo Nectar) could only ever find the SECOND chosen rear-guard's name.
  Wisteria's step 1 now has two deck selects: 0x1f (last) and 0xF6 (first), up to one each, both called. The selects of a
  step are asked together, their queries built before select_chosen_events writes any list, so both still read step 0's.

**Data only:**
- EB06/027 PR♥ISM-Smile, Coro (Dark Zone / Bermuda Triangle): event **124** (FightActReturnHand fires it for every
  return from RC, 0x1400f43ae; retail D-PR/190#0 "your other rear-guard is returned to hand"). Event 162 is fired only
  when the effect's source is on VC (0x1400f43cb).
- BT15/003 Alfred #1: "in any order" as retail D-BT01/046#0 = mode-5 selects (rear-guards 0x30001, locked cards 0x10064),
  then action 39 on each chosen list.
- BT15/028 Arum: step 1 only when step 0 chose a card (kind 5 on 0x1b0000, retail D-SS11/054#1); the found card still
  passes through the hand (the user saw a searched card stay in the deck when 39 came after the shuffle, 0.1.6).

**Still open:** BT13/007 Chaos Breaker Dragon and BT13/081 Palladium (Star Gate / Link Joker) need one game test of the
unlock moment (lock an opponent's rear-guard, let it unlock in their end phase: Chaos Breaker offers retire + draw,
Palladium offers to lock it again). BT15/028 passes through the hand (no visible difference).

**vgsim:** condition 1064, zone low 0xF6, 0x1f = the LAST chosen card, a step's selects read the chosen lists frozen at
the step's start (ctx sel_frozen), events 124 (any return) and 162 (only when the source is on VC), "one or more" costs
up to five cards.

**BT15/005 Dragonic Overlord "The Яe-birth": reverted (BT15 0.1.20).** 0.1.19 made "[lock one or more Kagero
rear-guards]" one cost with count 0xFFFF; the user: the old version (lock one as the cost, then choose up to four more) is
how the 3DS games play it. Back to the old rows; the hand_encodings note says INTENDED.

**Final state (2026-11-07):** engine 10.6.93; BT11 0.1.17, BT12 0.1.15, BT13 0.1.15, BT14 0.1.18, BT15 0.1.20, EB06+EB09
0.1.8, EB07+EB08+TD12 0.1.10. vgsim 187 tests OK; scenario 0 of 1378 flagged, your decks 0 of 471; negatives 413/413.
Open: BT13/007 / 081 need one game test of the unlock moment; nothing from today seen in the game yet.

## Declined costs (2026-11-07, AI training session)

- An AUTO's step-0 cost is paid by FightActAbilityResolveAbility (vtable 0x14080f3f8, vf38 0x140326570) state 3
  (0x1403261b0: FightActAbilityCostPayment, then flag bit 2 of act+0xd48). Not paid (declined or unpayable) -> state 6:
  the whole ability ends, no step runs. Paid -> state 4/5 -> 0x140326370 builds FightActAbilityActivate.
- A later step's cost is paid in FightActAbilityActivate (vf38 0x14031bd30) state 4 (flag bit 2 of act+0xd58). Not
  paid -> state 2 (UpdateContAbility) -> 3 -> activate_next_step 0x14031ae80: only that step is skipped.
- State 0 of ResolveAbility asks a think request 0xF first only for five hard-coded cards (ids 7600, 7720, 7721, 7726,
  7793 with ability flag 0x14 and the card not rested, 0x140168e60); answer != 0 -> state 6.
- Retail agrees: 504 retail AUTOs with a step-0 cost have later steps without a condition (BT01/025, BT05/012 ...).
- vgsim before: a declined step-0 cost skipped only step 0 (Raging Form BT12/001 #0 still gave +10000). Fixed in
  interp.py; test_rules.TestCostDecline. Vintage scenario 1378 / 0 flagged and negatives 413 / 0 failed afterwards.
