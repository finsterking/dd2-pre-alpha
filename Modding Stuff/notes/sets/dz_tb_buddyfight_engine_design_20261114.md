# Buddyfight engine design (PRIVATE test work, 2026-11-14): nothing built, no engine number claimed

Scope: what our engine and vgsim would need for the 315 text-only and 134 APPROX rows of the test mod
`output/test_mods/dz_tb_buddyfight` (note: dz_tb_buddyfight_20261114.md, row lists: sets/dz_tb_buddyfight/_data/flag_numbers.md).
Rule (user 2026-11-14): test sets are private. Any code here goes in its OWN source file behind `#ifdef DD2_BF_TEST`, the
way the G tests sit behind DD2_G_TEST. It is built only into `output/test_engines/`, never installed, and adds nothing to
mods/shared. vgsim mirrors it only when VGSIM_EXTRA_MODS names dz_tb_buddyfight.

## What the Super mod does (read from its DLL strings, offline, F:\DD2 Super mod\dinput8.dll; module "TB01Ext" + W2M15/18/19)
- **Gauge** = face-down cards in a gauge zone (their zone code 0xF2). Costs read a "gauge kind" ("gauge cost (crest %d hand
  -> face-down gauge kind %d)"). Cards also arrive from effects ("put it into gauge face down", "the top card of your deck
  into gauge"). A "gauge keep" fix keeps gauge cards through the check-timing cleanup. Orders get "next order costs one gauge
  less" reductions, and an ext filter hides an order the player cannot pay ("order %u needs %d gauge, side %u has %d -> not
  offered").
- **Where the gauge comes from: OPEN.** The Flag cards (D-PR/1423 Dragon World, D-PR/1760 Darkness Dragon World) only say
  "become a Buddyfighter" (a Buddy Monster from the ride deck goes into the order zone). The DLL names a ride-deck crest
  "Gauge Zone" next to Energy Generator and a "Buddyfight Flag" ride-deck kind. Read their TB01Ext crest code, or the official
  DZ-TB01 rules sheet, before step 1.
- **Call Cost**: a unit with a Call Cost may only be called by paying it, or by its own ability ("called without paying its
  Call Cost" is a condition). The hidden rows on 25 units (their cond 403 / 395, action 471, event 487) are that machinery.
- **Buddy Soul**: cards under a unit or an order card ("card %u -> Buddy Soul of unit %u"). A unit called "on top of" another
  takes the old unit as Buddy Soul. Buddy Soul cards are hidden from searches and go to the drop when the order leaves (Q12058).
  Soulguard pays from it to stay on RC.
- **Buddyfighter / Buddy Monster / Buddy Call (1/Fight)**: op "become a Buddyfighter", ext filter "Buddy Monster", Buddy Call
  once per fight.
- **Arms / Items**: "unit %u armed to vanguard %u: now an Arms order", back to a unit when it leaves VC. Item triggers when the
  armed unit attacks.
- **Link Attack**: attacker + rested rear-guard in a "Link Attack state", power summed (GetPower hook).
- **Double Attack**: cond "your vanguard is [Stand]".
- **Orders as guardians**: "can be called to GC as a trigger unit ... Grade 0 / shield 15000".

## Step 1 DONE in vgsim (2026-11-14 night, private), test mod 0.1.3
- **Where gauge comes from**: the Super mod's ride-deck crest **"Gauge Zone"** (D-PR/1326, reprints 1473 / 1732 / 1767; nation 0,
  so the first import missed it). Its Super rows: ride-deck AUTO on their event 246 (cost: a <Flag> = race 169 from soul ->
  order zone; action 200 crest; action 314 top 2 deck -> gauge), CONT "you have gauge" (action 365), and an AUTO (their event
  481 / ride-phase event 9: cost hand -> gauge, draw 1). There is also a Buddy Call ACT (step 4). The Super decks never list
  it: their engine hands it to every Buddyfighter, as the game hands out the Energy Generator.
- **The encoding is uniform**: put into gauge = **action 314** (34 rows) = the exe's kind-2 gauge (retail "UnderCover").
  Pay a gauge = **cost 12 on zone 0xF2, count 1** (124 rows; cost 12 = chosen cards of the zone -> drop).
- **Private model**: Buddyfight gauge = the exe's kind-2 gauge. import_super.py maps their zone high **0xF2 -> 0xF0**, the
  installed mod-engine zone "your kind-2 gauges" (dzbt10_e3 family). So the gauge ROWS need **no new engine code**, in vgsim
  or the exe. They are marked "APPROX: gauge model" because our kind-2 gauge is face up (theirs is face down) and shares kind 2
  with retail UnderCover cards (no deck mixes them).
- **Gauge Zone crest = a vgsim rule** (tools/vgsim/engine.py GAUGE_ZONE_CODE, `_gauge_zone_enter` / `_gauge_zone_hand`). It is
  active only when a ride deck holds the test card D-PR/1326 (our id 31366) and then replaces the Energy Generator: Flag soul
  -> order zone, top 2 -> gauge, and on entering the crest zone and every ride phase a hand card -> gauge + draw. Shortcut:
  vgsim picks the lowest-grade hand card itself (no player choice). The card's own rows are text only. The Buddy Call ACT
  and the "you have gauge" CONT are not modelled.
- Test decks (vgsim_fights.py) now carry the Gauge Zone in the ride deck (grades 1-3 + crest; the Buddy Monster waits for
  step 4).
- **Results**: imported rows 373 -> **443** (70 back from text-only, 44 of them only through the gauge model); cards with every
  row imported 110 -> 147 of 287. 488 fights: **0 crashes, 0 NOT IMPLEMENTED**. In 20 sample games 361 cards went into
  gauge and 53 were spent; 68 orders were played. Force resolved 188 (was 140). Scenario: 0 errors, 124 imported rows
  resolve clean (was 68). check_refs OK.
- **Left for the exe (private, not built)**: only the crest rule. The game hard-codes the Energy Generator, so a DD2_BF_TEST
  file would hook the same first-ride / ride-phase sites for a ride deck holding card 31366. It cannot be checked without
  the game (vgsim only), so it waits for the user.
- The other 80 gauge-cost rows stay text only because they also use other Super-only numbers (filter 9, Call Cost, Buddy
  Soul ...): steps 2-6.

## Step 2 DONE in vgsim (2026-11-14 night, private): Call Cost
- 29 cards print "Call Cost [...]" (a paragraph with no row; the Super engine does it in TB01Ext). The parts are: pay 1 / 2 / 3 / 5
  gauges (27), retire a rear-guard, "two gauges or retire", top of deck / a drop card into this card's Buddy Soul (8), "put
  this card on top of a unit with X" (3), named units or <Hundred Demons> rear-guards from your RCs into its Buddy Soul (2).
- vgsim rule (tools/vgsim/engine.py `_call_cost` / `_call_cost_payable` / `_pay_call_cost`), read from the card TEXT. No
  installed card prints "Call Cost", so it only acts on the test cards. A NORMAL call from hand is offered only when an
  option can be paid, and the cheapest payable option is paid on the call. "On top of a unit with X" offers only the circles
  holding such a unit.
- Shortcuts (marked in the code): calls by abilities are free; Buddy Soul parts take the cards out of the game ("removed")
  instead of under the unit (step 3); the <Hundred Demons> race is not checked; "if this card's Call Cost was paid"
  (DZ-TB03/010 #1) is not tracked.
- The 28 Call Cost text rows are marked "APPROX: Call Cost paid by the private vgsim rule". The Super's hidden Call Cost
  rows (cond 403 / 395, action 471, event 487) stay text only: the rule replaces them.
- Tests: tools/vgsim/tests/test_buddyfight.py (parse, needs + pays gauge, Gauge Zone entry); skipped without the test mod.
  test_energy still OK. 20 sample games: 61 Call Cost payments (gauge 1: 25, gauge 1 + deck top: 21 ...). 488 fights 0
  crashes, scenario 0 errors.
- Exe (not built): the same rule would be a hook on the normal-call request for cards listed by id. Like the crest, it waits
  for the user (it can't be checked without the game).

## Step 3 DONE in vgsim (2026-11-14 night, private): Buddy Soul, test mod 0.1.4
- Text survey: 76 Buddy Soul mentions. The big ones are **[Soulguard]** (15 cards: "When this unit would leave a {RC}, you can
  put a card from this unit's Buddy Soul into drop to have it stay") and the Call Cost parts. Only 7 Super rows that address
  their Buddy Soul zone 0x2D (low 0 = this card's) can import; the rest also use other Super-only numbers.
- vgsim (tools/vgsim/engine.py): a new zone **"bsoul"** (Inst.pos = the holder), `bsoul_of` / `put_bsoul`. When the holder
  leaves the field or the order zone, its Buddy Soul goes to the drop (Super Q12058). Call Cost parts now put cards there:
  deck top / a drop card / named or <Hundred Demons> rear-guards / the unit called over. **Soulguard** in `retire`: if the
  unit prints "[Soulguard]" and has Buddy Soul, one card goes to the drop and the unit stays ("you can" always taken).
  interp: zone high **0x2D** = the ability card's Buddy Soul.
- Shortcuts: Soulguard covers retires only (not bounce / bind / deck). A unit called over is never kept by Soulguard; a fight
  bug proved this matters, and there is a test for it. Face-down Buddy Soul is not modelled.
- import_super.py keeps 0x2D raw for vgsim and marks those rows "APPROX: Buddy Soul zone 0x2D, read by the private vgsim model
  only (no exe zone)". Imported rows 443 -> **450**.
- Results: 20 sample games: 27 cards into Buddy Soul, 5 Soulguard saves. 488 fights **0 crashes** (the first run had 17, all
  Soulguard keeping a unit that was called over: fixed). Scenario 0 errors, check_refs OK. test_buddyfight.py: 6 tests OK;
  test_energy / test_bt16 OK.
- Exe (not built): it has no Buddy Soul zone. The nearest existing machinery is the originalDress list under a unit
  (dress), but its overDress queries would see Buddy Soul cards, so an exe version needs its own list plus query zone 0x2D.

## Step 4 DONE in vgsim (2026-11-14 night, private): Buddyfighter / Buddy Monster / Buddy Call
- The Buddy Monster is each Super deck's 5th ride card (Azi Dahaka 13 lists, Tsukikage 9, Demios Sword Dragon 8, Destarika 7 ...).
  Every Flag (D-PR/1423, DZ-TB01/088 ...) prints "When you Stand Up!!, [say Raise the Flag!], and you become a Buddyfighter!
  (put a Buddy Monster from the ride deck into the order zone)". The Gauge Zone prints "Buddy Call - {ACT}[1/Fight]: if your
  vanguard is grade 3 or greater, choose a buddy monster from your order zone, call it to {RC}, and {CC:1}".
- vgsim (engine.py): ride-deck cards listed AFTER the Gauge Zone are the player's `buddies` and are never ridden. At Stand Up,
  a vanguard printing "you become a Buddyfighter" moves them to the order zone (`buddyfighter`). The main-phase move
  `("buddy_call", uid, circle)` is offered once per fight with the Gauge Zone crest and a grade 3+ vanguard; it calls the buddy
  (Call Cost not paid: an ability call) and does CC1. The greedy AI (players.py) takes it at once, on an empty front circle
  first.
- Test decks (vgsim_fights.py): ride deck = grades 1-3 + Gauge Zone + the buddy (all 61 lists have one).
- Shortcuts: the buddy enters the order zone quietly (no order-zone AUTOs at Stand Up); "Raise the Flag!" is not a choice; the
  "<Buddyfighter>" race (character cards) and "Buddy Monster" filters in Super rows are not mapped. Event 480 + action 470 ("become
  a Buddyfighter" rows) stay text only.
- Results: 20 sample games: 40 of 40 players became Buddyfighters and Buddy Called. 488 fights **0 crashes**, scenario 0 errors.
  test_buddyfight.py 7 tests OK (+ Stand Up / Buddy Call / 1-per-fight); test_energy / test_bt16 OK.
- Exe (not built): Stand Up hook + an ACT on the crest; same as the crest rule, waits for the user.

## Step 5 DONE in vgsim (2026-11-14 night, private): Arms / Items, test mod 0.1.5
- 12 Items (card type 6, category 7 like retail Deity Arms). Most rows already imported: "Arms - Vanguard", "Play this with
  [pay a gauge]!" (gauge model) and the {CONT}{VC} bonuses. vgsim ALREADY played them: retail Arms orders are armed on
  resolution (Game.arm). Checked: Sun Fist pays 1 gauge, is armed, and the vanguard goes 13000 -> 18000.
- Added (engine.py): a Buddyfight Item (text "If a new Item is armed") replaces any other such Item (retail only replaces the
  same Deity side). Two PRIVATE events, `BF_EV_ARMED_ATTACKS` 4485 / `BF_EV_ARMED_BATTLE_END` 4492, are fired to the
  vanguard's Arms when it attacks and at the end of that battle. Retail has no "the armed unit attacks" event (17 = is
  attacked). import_super.py maps the Super's events 485 / 492 onto them ("APPROX: ... no exe event"): +2 rows (452 imported).
- Not done: the 3 "Arms - Grade 3 or greater card with X" Items that are armed by an ACT from hand / another card (rows use
  their filter 9 and conditions 399 / 581 / 583 / 584, actions 674 / 675) stay text only. Event-492 rows also need
  condition 399 ("the first battle this unit attacked this turn").
- Results: 61 games: 26 Items armed. 488 fights **0 crashes**, scenario 0 errors, check_refs OK. test_buddyfight.py 9 tests
  OK (Item armed + replaced, armed-attack event reaches the Item); test_energy / test_bt16 / test_eb10 OK.

## Step 6 DONE in vgsim (2026-11-14 night, private): Double Attack, orders on GC, Link Attack, test mod 0.1.6
- **Double Attack** (9 rows): their condition 397 "your vanguard is {STAND}" = retail condition kind 5 on zone 0x20005
  (D-BT07/028 "you have a {STAND} vanguard"). import_super.py COND_MAP remaps it. This one is **exact in our exe too**.
- **Orders called to GC** (52 rows print "can be called to {GC} as a trigger unit"): their GC CONT rows (shield 15000) already
  imported. vgsim `_guard_moves` now offers such orders from hand as guardians (engine.BF_GC_TEXT), and the greedy AI values
  them at 15000 (players.bf_gc_shield). 61 games: 213 order guards at 15000.
- **Link Attack** (4 rows): Super action 476 -> PRIVATE vgsim action **4476** (interp: the units paid for the cost and the
  attacker are linked until end of that battle; Game.power adds the linked units' power to the attacker). Event 491 ("becomes
  in the Link Attack state") -> private **4491**, fired to the linked unit. Their target 0x7A ("units paid for this cost") is
  retargeted to this card. 61 games: 21 Link Attacks.
- Not done: their condition 400 (a Buddy Monster rear-guard in the Link Attack state) and filter 9 0x64000000 ("in the Link
  Attack state", DZ-TB01/001 #1) stay text only.
- Results: imported 452 -> **465** of 744. 488 fights **0 crashes**, scenario 0 errors, check_refs OK. test_buddyfight.py 12
  tests OK; test_energy / test_bt16 / test_eb10 OK.

## Where all six steps stand (vgsim, private)
Imported rows 373 (0.1.0) -> 465 (0.1.6); every mechanic of the design has a vgsim model. The exe has none of the private parts:
crest rule, Call Cost, Buddy Soul zone, Buddy Call, the private events / action 4476 / 4485 / 4491 / 4492, orders on GC. What
works in the exe as it is: the gauge rows (0xF0 + 314 + cost 12), the Items (retail Arms), Double Attack (kind 5 / 0x20005).
Text only still: 223 rows (Super-only conditions / filters / actions not mapped, e.g. 403 / 395 / 471 hidden Call Cost rows,
filter 9 values, cond 399 / 400 / 580-584, Buddy Monster / Buddyfighter filters).

## Plan in steps (each step = vgsim mirror first, exe second, both private; stop after 2 failed build cycles)
1. **Gauge zone** (124 rows + most orders playable): pick a free zone code in our exe (the exe oracle `vgsim oracle zonelows`
   lists the used ones) and keep face-down cards there per player. Add a cost kind "pay N gauge" (gauge -> drop), an effect
   "put into gauge face down" (from deck top / drop / hand), and a count condition. Map their 0xF2 rows in import_super.py
   (the way G mapped event 499 values). vgsim: a `gauge` zone in Game, the cost in interp.cost_cands, tests. This is the first
   private build: engine source copy in output/test_engines/bf/, flag DD2_BF_TEST.
2. **Call Cost** (49 Call Cost lines + 25 hidden-row cards): a per-card call rule (pay the cost when called from hand,
   free by its own ability), read from the spec, not from their cond 403 rows.
3. **Buddy Soul** (22 rows zone 0x2D + 8 Buddy Soul APPROX): our exe already keeps cards under a unit for Legion / dress
   (originalDress). Check whether Buddy Soul can reuse the dress list (vgsim: `dressed` cards) before writing a new zone.
4. **Buddyfighter / Buddy Monster / Buddy Call** (11 rows): Flag AUTO at Stand Up -> Buddy Monster from ride deck to order
   zone (a retail-like ride-deck crest move), a player status "Buddyfighter", Buddy Call as a 1/fight player status.
5. **Arms** (cond 584 / 583 / 399, actions 675 / 514, events 485 / 489 / 492): retail already has Deity Arms (D-SD06/014
   type 6): reuse that arming path, then add the Item triggers.
6. **Double Attack, Link Attack, orders on GC**: small rules each (condition, a battle power sum, a guard permission).
7. Before anything leaves the private build: nation 19 (flags / nation page), races 162-240 names, ids recheck, labels and
   parts renumbered into main ranges, quick_install only with the user's OK.

## Cost estimate
Step 1 alone is the size of a donor-style feature (new zone, cost, effect, condition + vgsim mirror + tests): about one
session. Steps 2-6: one to two sessions each. Rows each step would turn from text-only into real: step 1 about 124 (+ orders),
step 2 about 75, step 3 about 30, step 4 about 15, step 5 about 20, step 6 about 25 (overlaps).

## In-game port (2026-11-14, after the install: user "none of the buddyfight cards are working ... not setting the crest")
Engine log of the user's fight: Buddyfight rows DO run (choices, conditions, damage-check events), but every player got
crest 511 Energy Generator and no gauge ever exists, so the gauge costs never pay. The private steps were vgsim only.
Findings so far:
- Energy Generator = token table row 0, entry (511, 1, position 16 = ride deck, kind 0); its abilities are hard-coded
  (no rows). The Super gives Buddyfight decks row 19 = (TB01/T01 x1 pos 21, Gauge Zone x1 pos 16, TB03/T01 x4 pos 21).
  Ours: mod.json "tokens" row 19 = 11314 / 11316 / 11315 (build_mods.py) and apply_token_rows.py now appends a row for a
  nation the retail table lacks (checked: rebuild byte-exact). NOT yet installed. Planned engine rule (sealed.c token
  path, sl_tok_crest): a deck whose own nation row holds a ride-deck crest (position 16) skips row 0's Energy Generator.
- The Super's Gauge Zone rows: #1 AUTO (circle 14 ride deck, their event 246 "when you ride", raised by their DLL: "timing
  246: crest side, rider") cost 0x10002 race 169 (their DLL patches it: "crest cost: soul card(s) -> order zone") ->
  action 200 get crest + action 314 top 2 of deck (0x190001) into gauge; #2 CONT action 365 (gauge, ours knows it);
  #3 AUTO their event 481 (= our 651 "you get this crest") or event 9 (ride phase start), cost 44 hand -> gauge (their DLL
  patches the gauge kind: "crest hand-to-gauge cost ... gauge kind"), action 5 draw; #4 Buddy Call ACT (their cond 395,
  action 471, filter 9 0x60000001).
- No card of ours has a ride-deck AUTO row (circle 14): the game only runs ride-deck abilities hard-coded, so the ride
  trigger needs engine code (fire our own event to the ride-deck Gauge Zone on ride).
- The Super's TB01Ext also needed: "gauge keep" (an ownerless gauge card is cleared at the check-timing cleanup), the
  fighter gauge source, Call Cost (filter / W2M15), Buddy Call (1/Fight op), Buddy Soul bonuses + hidden from searches,
  gauge cost reductions, forced attacks, card fixes. vgsim does not model the gauge cleanup.

