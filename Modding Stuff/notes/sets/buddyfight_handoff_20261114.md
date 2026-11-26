# Buddyfight in game + vgsim "installed game" mode: handoff (2026-11-14)

## Where it stands
- INSTALLED and confirmed in the game: mods/dz_tb_buddyfight 1.0.0 (ids 11011-11316, labels 3400+, parts 600-631, races
  99-240 named, nation 19), engine 10.6.167 collabnat.c (nation page, flag, win statistics), flag sheet in
  mods/shared/resources (SHARED_ORDER), deck importer Buddyfight support (deck 4ZL2J = library deck 134, opens fine).
- NOT working in the game: every Buddyfight mechanic (Gauge Zone crest, gauge itself, Call Cost, Buddy Call, Buddy Soul /
  Soulguard, Arms attack triggers, Link Attack, orders as guardians). They exist only as vgsim rules (tools/vgsim/engine.py
  BF_*). The user's fight: every deck got crest 511 Energy Generator, no gauge ever, so the cards cannot pay.
- Built, NOT installed: token row 19 (mod.json "tokens" in build_mods.py: 11314 / 11316 at position 16 / 11315;
  apply_token_rows.py appends a missing nation row). Findings: dz_tb_buddyfight_engine_design_20261114.md "In-game port".

## What the user wants (2026-11-14, see memory feedback-private-tests-model-the-game)
Test everything WITHOUT booting the game: vgsim + the exe oracle must tell the truth about the installed game.
1. vgsim "installed game" mode (default): a private rule runs only if the installed engine has it (engine feature list,
   e.g. a manifest written by the engine build or read from ENGINE_VERSION + module list); otherwise it is off and
   reported as a gap. Model the game facts vgsim missed: token rows (row 0 Energy Generator for every deck, nation rows),
   ride-deck abilities only hard-coded, ownerless gauge cleared at the check-timing cleanup (confirm in the exe with the
   oracle first: Super DLL string "[TB01Ext] gauge keep").
   Done = vgsim on the Buddyfight decks reproduces "no gauge, cards dead" with the CURRENT install.
2. Engine Buddyfight pieces, each mirrored in vgsim and switched on by the feature list, checked by engine self tests and
   vgsim fights in installed-game mode (never the game): Energy Generator skip (sealed.c sl_tokrows_hook path), ride event
   to the ride-deck Gauge Zone, Flag cost -> order zone, hand -> gauge cost kind, gauge keep, then Call Cost, Buddy Call,
   Buddy Soul, Arms events, Link Attack (the Super DLL's TB01Ext strings list what it needed).
3. Install once everything passes; the user tests at the end only.

## Rules that bit this time
- A card mod's resources/ are NEVER served: shared files go to mods/shared/resources + build_presets.py SHARED_ORDER.
- Check the game is not running before install_engines (it copies core first; a locked fighters DLL leaves core and the
  pins out of step: put the old core back).
- Engine versions: other sessions build too (G-BT01 took 10.6.168): ask, re-read the source, take the next number.

## Progress (same day, continued here: the app cannot start a new session over Remote Control)
- DONE: vgsim installed-game mode = default. tools/vgsim/game_features.py: FEATURES (feature -> engine version that has it,
  all Buddyfight ones None), installed engine read from the loader's DLL ("VGDD2 engine v10.6.168"), has() / gaps(),
  VGSIM_PRIVATE=1 = every private rule on. Gated in engine.py (Gauge Zone crest, Call Cost, buddies + Buddy Call, Soulguard,
  one Item, Arms events, orders on GC), interp.py (action 4476), players.py (GC order shield). test_buddyfight.py runs the
  private-rule classes with VGSIM_PRIVATE=1 + new InstalledGame test (15 OK); test_energy OK.
- vgsim_fights.py reports mode, gaps, "decks that never had a gauge card" and Buddyfight abilities per game. Installed
  mode, 61 decks x 2: 0 crashes, 16 of 61 decks never had gauge, 16 Buddyfight abilities started per game.
- OPEN (next): the other 45 decks got gauge from rows' action 314 (FightActPutGauge kind 2, ownerless). The Super DLL needed
  "gauge keep" (an ownerless gauge card is cleared at the check-timing cleanup) and a "fighter gauge source": find that
  cleanup in the exe (oracle / disassembly), model it in vgsim, then vgsim should show "no gauge" for every deck like the
  game. After that: the engine pieces (step 2 above), each switched on in FEATURES by the version that installs it.

## Gauge cleanup RE (started 2026-11-14, NOT finished)
- FightActPutGauge: ctor 0x1400ecd60(act, ?, owner unit r8 -> act+0x1C8, cards r9, kind [rsp+0x60] -> act+0x1D0); vtable
  0x1407138D8, update (slot 38) 0x1400edb10 with helpers 0x1400ed730 / 0x1400ed3b0 / 0x1400ecf60.
- Per card: 0x1401196f0(card, kind, on) = gauge flag card+0x5C bit 9 + kind card+0x58; only with an owner unit,
  0x140114c30(card, owner) links both ways (card+0x3C count / +0x48 array, the D-Legion link list). An ownerless gauge card
  (Buddyfight rows: action 314) has NO link.
- Gauge flag cleared only by zone_insert 0x1401323c0 (any move to another zone) and fight setup (0x140136da0..0x1401387d0):
  no dedicated "clear gauge" pass found. So the "check-timing cleanup" the Super patches ("gauge keep: card %u (gauge kind
  %d, %d owner(s)) stays in the gauge") must be a rule that MOVES gauge cards (probably those whose owner link is gone or
  missing) to the drop through an act; not found yet. The Super DLL locates 0x140114c30 (link) and 0x140119920 by byte
  signature (its pairs: "lea r8,<signature>; mov edx,<rva>"), which suggests it links ownerless gauge cards to a holder.
- Next: find check-timing rule processing (look at callers of the link-count reads card+0x3C near gauge-kind reads
  card+0x58 on zone-gauge cards, or the FightActPutDrop ctor's callers in the check-timing / rule code); confirm with the
  exe oracle, then model it in vgsim (installed-game mode).


## Gauge cleanup FOUND (2026-11-14, side session)
- The rule: **sub_1400d5df0**, a state of the check-timing rule machine sub_1400d7b00 (called at 0x1400d80a8, after
  rule_illegal_order / rule_arms_on_vc). For both fighters it walks the gauge list (fighter+0x9E8, 0x1401350d0) and puts into
  the drop (FightActPutDrop) every gauge card that has NO link (+0x3C == 0) or a linked card that is attached (+0x5C bit 10)
  or not in zones 1-7 / 0x11 (0x140126390 + `cmp ax, 0x11`). The count-0 branch is `test eax,eax; je` at 0x1400d5f33 (the
  place for a gauge-keep hook).
- Exe oracle: `python -E -X utf8 -m vgsim oracle gaugerule` (oracle.gauge_rule) runs it on fabricated cards: ownerless ->
  DROPPED, linked to a rear-guard -> kept, linked to a unit in the drop -> DROPPED.
- **Action 314's owner is "this card"**: dispatcher 0x1402f6087 passes [ctx+0xD0] (the ability's card) as r8 to
  sub_1402fdd40, which hands it to the FightActPutGauge ctor. (sub_1402fe090, the card-789 RC query, is action 409.) So a 314
  gauge stays while the card that put it is on the field / in the order zone; the Gauge Zone crest's own gauge (ride deck /
  crest zone) and a normal order's gauge (order then in the drop) are gone at the next check timing.
- vgsim: interp action 314 -> gauge_on = f.holder; engine._gauge_rule runs at every check timing (before standby AUTOs).
  New feature `bf_gauge_keep` (None): a Gauge Zone crest player's kind-2 gauges stay. Shortcut (in the docstring): ownerless
  gauges of OTHER kinds are still kept in vgsim (222 passes no owner until 223 links it; 348 / 366 owners not traced).
- Result, installed-game mode: **32 of 61 decks never have a gauge card left at a check timing**; the other 29 hold 1-2
  while the unit that put them stays on RC (a real game fact: the user's single fight saw none). PRIVATE mode: 0 of 61.
  test_buddyfight 16 OK (+ InstalledGame gauge rule test); full vgsim suite 647 OK. vgsim_fights.py samples the gauge only
  at check timings now.

## Step 2 groundwork (2026-11-14, side session; NO engine code written, no engine number taken)
- **A ride-deck row CAN trigger without a new hook**: circle_check 0x140312ca0 case 14 = place 0x10 (ride deck), and
  event_core_walk 0x140313200 walks zone 0x10 for player-wide events. vgsim's ride (engine.ride_effect) fires several
  player-wide events (119 "your unit is placed on VC", 42, 116, 159, 426 ...). Check in the exe which of them fire on a ride
  but NOT at Stand Up, then give the Gauge Zone row #1 that event + circle 14 (data, not code). Still needed for #1:
  a "soul <Flag> -> order zone" cost (Super cost 0x10002 race 169, their DLL patched it) and whether action 200
  (FightActGetCrest 0x1402fbe20, crest by card-id filter) moves the ride-deck card itself.
- **Gauge keep, simplest exe form**: action 314 gauges are linked to "this card"; once the Gauge Zone is in the crest zone
  (place 0x13) its gauges fail the rule's zone test (1-7 / 0x11). Mid hook in sub_1400d5df0's linked-card test
  (0x1400d5efa..0x1400d5f17): a kind-2 gauge (card+0x58 == 2) whose linked card sits in 0x13 counts as kept. Cross-check
  with `oracle gaugerule` (add a "linked to a crest" case). The crest's hand -> gauge cost 44 makes kind 4 (interp: 44 -> 4)
  and passes no owner: it needs the Super's "gauge kind" patch (kind 2) AND an owner/keep rule, or it dies too.
- **Energy Generator skip**: sl_tokrows_hook only steps in for Sneak Preview / Extreme decks (sl_deck_shape / ex_rec_mixed);
  a plain nation-19 deck needs its own branch: answer row 0 at the 0x1401379e3 read without the 511 entry when the deck's
  own nation row has a position-16 entry; self test through the existing sl_tok swap (sealed.c ~3816).
- Self tests run without the game: build.bat test -> selftest.exe <dinput8.dll> <exe> (use I:/Dear Days 2 Modded/VGDD2.exe,
  a copy elsewhere fails the deck-filter icon check). build_engines.ps1 builds core + fighters.
- Order: EG skip + Gauge Zone row (ride event) + gauge keep + hand -> gauge kind together (none is useful alone: skipping the
  EG without the crest = no energy and no gauge). Then Call Cost, Buddy Call, Buddy Soul, Arms, Link Attack (each one to
  two sessions per the design note). Set each FEATURES version the same change.

## Gauge pieces BUILT (2026-11-14, side session e7fe71): engine 10.6.169 + mod 1.0.1, NOT installed
- **Key find**: the Energy Generator's own hard-coded AUTO (FightAbility_DZ_SD01_005_01: slot 28 event 0xF6 = **246**, slot 2
  place 0x10 = ride deck, effect = action-200 builder 0x1402fbe20 then EC3) waits for event 246, which the exe fires to all
  the rider's cards on every ride (fire_event_source at 0x14033b21a in sub_14033aee0). Rows can use it: circle 14 = place
  0x10 (circle_check case 14), event_core_walk walks 0x10. So the Gauge Zone is now ROWS, no hook for the ride:
  - #1 (from super:25923#1, AUTO circle 14 event 246): step 0 = condition "a race-169 Flag in your soul" (kind 5, 0x80001,
    filter 7) + select it + action 84 (to the order zone) + action 200 on this card (FightActGetCrest moves its target list)
    + action 314 top 2 (kind 2, linked to this card); step 1 = if you have crest 11316 (kind 5, 0x480001, filter 1) and a hand
    card: choose one -> action 314, draw 1.
  - #3 (header from retail crest AUTO D-SS03/T03#3, circle-less like every crest row, event 9): same hand -> gauge + draw.
  - APPROX: the Flag move is an effect (not a cost); no "you may" on hand -> gauge. #3 also triggers (and does nothing:
    crest condition) while the card is still in the ride deck. #2 CONT and #4 Buddy Call stay text.
  - import_super.py: GAUGE_ZONE_ROWS; also made idempotent now that the mod is installed (our_by_code / our_part skip
    this mod's own ids 11011-11500 and parts; before, a re-import shifted the Gauge Zone to 11302 and emptied
    new_name_parts.json - restored from the 1.0.0 mod.json).
- **Engine 10.6.169** (claimed in engine_version_claims.md; G-sets session told), new `buddyfight.c`:
  - Energy Generator skip: sealed.c sl_tokrows_hook -> bf_tok_choose: a deck whose own nation row has a position-16 entry
    gets the table without row 0's position-16 entries (sealed.c's g_sl_tok_out answer).
  - gauge keep: mid hook 0x1400d5ef7 (34 bytes, callback always sets resume 0x1400d5f1c ok / 0x1400d5f19 bad): the game's
    own tests (zone 0x11 or 1-7) + a kind-2 gauge linked to a card in place 0x13 (crest) is kept. Unlinked gauges still go.
  - Built: Modding Stuff/output/engines/engine_10_6_169 (core a87a20d9..., fighters 4765b37a...). Self test fighters
    0 failed, core only the known fan-characters failure; 7 buddyfight checks.
- **Mod dz_tb_buddyfight 1.0.1** built into mods/ (token row 19 in mod.json; only D-PR/1326 rows #1/#3 + its card row
  changed vs 1.0.0; check_refs OK; oracle conditions/selects/triggers: nothing on 1326). NOT quick_installed: the game still
  has 1.0.0 + engine 10.6.168. Install engines + quick_install TOGETHER (1.0.1 rows without 10.6.169 = gauges dropped and EG
  still there).
- vgsim: FEATURES bf_no_energy_generator / bf_gauge_keep = "10.6.169"; ride fires 246 to the rider's cards (ride deck in
  every player-wide fire, as event_core_walk), ZONE_CODES 14 = ride_deck, action 200 on a card -> Game.put_crest, gauge rule
  keeps kind 2 linked to a crest. `VGSIM_ENGINE=169` now also drives game_features (plays a built, not installed engine).
  Fights: installed (168) 33 of 61 decks never keep a gauge; VGSIM_ENGINE=169: 0 of 61. Full suite 647 OK, test_buddyfight
  17 OK in both modes.
- Still vgsim only (NOT in the game): Call Cost, Buddy Call, Buddy Soul / Soulguard, one Item, Arms events, Link Attack,
  orders on GC.
- Pre-install checks (2026-11-14): fight_token_rows compares each row's nation with deck_nation_get 0x1401ba480 =
  deck +0x150 (no hook on it now), the field bf_tok_choose reads; the user's library deck 134 (タスク, 4ZL2J) has
  +0x150 = 19 and starter Dragon World DZ-TB01/088 (race 169). Only retail row 0 (511 Energy Generator) and our row 19
  (Gauge Zone) have position-16 entries, so no other deck loses its Energy Generator. quick_install builds the token
  table into every preset (build_presets -> apply_token_rows.token_table).
- **Flag in the order zone is dropped by the game**: rule_illegal_order 0x1400d7290 (CR 13.11) drops order-zone cards whose
  live kind (card +0, card_unit_kind_is 0x140117ee0) is not 2 = order. Dragon World is a unit, so after row #1 it goes to
  the drop at the next check timing. vgsim now models it (engine._order_zone_rule; private buddies kept with
  bf_buddy_call). This matters for Buddyfighter / Buddy Call later (the Buddy Monster in the order zone needs an engine
  exception); it does not touch the gauge (gauges link to the crest).
- Siblings asked not to quick_install until the joint install (both acked).
- **INSTALLED 2026-11-14** (user: "Game closed, install"): install_engines.py engine_10_6_169 (core a87a20d9..., fighters
  4765b37a..., rebuilt byte-identical before install) + quick_install.py --changed dz_tb_buddyfight: pins OK, live cache
  mix_e3897424d2c6c55f has token row 19 (11314 / 11316 pos 16 / 11315) and the Gauge Zone row #1 (circle 14). 50 other
  presets hold the old data (modloader/stale_presets.json) until a full build_presets. NOT yet seen in the game.

## Remaining mechanics: plan (2026-11-14, user: "add these Call Cost, Buddy Call, Buddy Soul / Soulguard, the one-Item rule,
## Arms attack abilities, Link Attack, and orders as guardians")
- **Super DLL exe site map**: notes/sets/super_dll_exe_sites_20261114.txt (556 named byte signatures from the Super's
  dinput8.dll, each found in OUR exe; lookup = their resolver 0x2b5ebb2d0(name, signature)). Verified: TB01Ext.GaugeCleanup
  -> 0x1400d5f25 (the keep/drop decision in sub_1400d5df0), TokenEntryTest -> 0x140137a05 (fight_token_rows). Useful TB01
  sites: GuardIsOrder 0x140132a1a, GuardCmdSort 0x1400d41aa, GuardActBuild 0x1400d3824, GetCardKind 0x140116550,
  IsCardKind 0x140117ee0, IsUnitKind 0x140119440, SnapKindFill 0x14011a51b (orders on GC); StandupFinish 0x1400e0a8d
  (Buddyfighter); CrestZoneCheck 0x1400abf45 (crest-zone ACT usable?); Op100Case 0x1402f565b; GetShield 0x1401167d0;
  HasStatus 0x140112a30; SearchArea 0x14011b8d1 (Buddy Soul hidden from searches); BsMoveFlags 0x14032d589;
  W2M15.CanPlayOrder 0x140132c75; W2M15.RaiseT3 0x1400cdc57 (attack event 3 raise: Arms attack).
- **Filter type 9** (74 flagged rows) = the Super's extended filter: id = value >> 24, bit 23 = negate, low 23 bits =
  argument (DLL strings "filter %d arg 0x%X neg %d"). Seen: 0x60 (82 uses, Call Cost hidden rows + Buddy Call: 0x60000001),
  0x62 (42), 0x67, 0x61, 0x5F (95 = has a Call Cost), 0x5E, 0x5C, 0x63, 0x66 (name-ish args), 0x64 (Link Attack state),
  0x68 (104 = order needs N gauge). Meanings must be read from the DLL or inferred from card text.
- Order (rows unlocked): Arms events + one Item -> orders on GC -> Link Attack -> Buddyfighter + Buddy Call (needs an
  order-zone exception in rule_illegal_order at 0x1400d7357 and a crest-zone ACT) -> Call Cost -> Buddy Soul (zone 0x2D).
  Each piece: engine number(s) + import remap + vgsim mirror in installed-game mode + FEATURES version; install in groups
  with the user's OK.

## Batch 2 BUILT (2026-11-14, side session e7fe71): engine 10.6.170 + mod 1.0.2, NOT installed
- **One Item**: no code. Every Buddyfight Item's Arms row has keyword 4 (Left Deity Arms), so equipment_deity_arms_rule
  0x1400c1740 (pairs with keyword 4 / 3 -> the earlier to the drop) already keeps one. vgsim FEATURES bf_items "10.6.0".
- **Arms events**: engine events 920 (the unit armed with this card attacks; raised in fire_hook after event 3 from the
  attack declaration site 0x1400cdc6d) and 921 (end of that battle; after event 11). Dispatch: the holder's link list holds
  the attacker. import_super ARMS_EVENTS {485: 920, 492: 921}: + Onimaru #2, Blast Axe #3. Gold Ritter #4 / Wicked King #3
  still need conditions 399 / 581 (first battle this unit attacked this turn ...).
- **Orders as guardians**: no engine code. +1 hidden CONT row on the 52 "can be called to {GC} as a trigger unit" orders
  (all normal orders): circles GC + hand, condition 245 (your opponent's battle phase), action 193 on this card = status 95
  TreatNormalUnit (as retail DZ-BT06/029#1). The exe's guard test sub_1401329f0 only refuses card_unit_kind_is(card, 2)
  (order), which answers "unit" under status 95; on GC it keeps the status (rule_illegal_order leaves it). Their own GC
  CONT (shield 15000 + retired-from-GC grant) works as imported. vgsim Game.gc_order reads the row.
  APPROX: the whole opponent's battle phase (text: guard step); normal unit (text: trigger unit).
- **Link Attack**: action 922 = the game's action 1 on this unit with the summed current power of the cards paid for this
  activation's cost still on an RC (dzbt10_e3.c E3Paid now keeps the paid cards), duration 2 (end of battle) when the row
  says 0; then event 923 ("becomes in the Link Attack state", subj this card) to each. import ACTION_MAP {476: 922 on
  0x210000}, ARMS_EVENTS 491 -> 923: Gao Mikado #0 and the Drum Bunker 047 / 049 rows. Shortcut: power summed at
  resolution (Super: live). Filter 9 0x64 / condition 400 (Link Attack state) not kept.
- Built: output/engines/engine_10_6_170 (core f82d2145..., fighters 08345883...), self test fighters 0 failed, 12
  buddyfight checks. Mod 1.0.2 in mods/ (imported 458 rows, was 452). check_refs OK; oracle: no new findings. vgsim suite
  648 OK; fights installed 0 crashes (922 unknown = true on 10.6.169), VGSIM_ENGINE=170: 0 crashes, 0 unknown.
- NEXT (not started): Buddyfighter + Buddy Call (Flag rows: Super event 480 + action 470; the Buddy Monster must survive
  rule_illegal_order in the order zone: mid hook near 0x1400d7357; Buddy Call is an ACT on the crest: check whether the exe
  offers ACTs of crest-zone cards: Super site TB01Ext.CrestZoneCheck 0x1400abf45), then Call Cost (hidden rows cond 403 /
  395, action 471, event 487; Super refuses normal calls of Call Cost cards and lets the card's own ACT pay + call), then
  Buddy Soul (zone 0x2D, 35 rows) + Soulguard.
- **Batch 2 INSTALLED 2026-11-14** (user: "Game closed, install"): engine 10.6.170 (core f82d2145, fighters 08345883,
  rebuilt byte-identical first) + quick_install --changed dz_tb_buddyfight (pins OK, live cache mix_e3897424d2c6c55f holds
  the Gauge Zone, Onimaru #2 and the GC-order rows). Not yet seen in the game.

## Batch 3 BUILT (2026-11-14): engine 10.6.171 + mod 1.0.3, NOT installed - Buddyfighter + Buddy Call
- Buddy Monster = a Buddyfight unit (nation 19) of neither race 166 <Buddyfighter> nor 169 <Flag> (60 of 61 Super decks
  have exactly one in the ride deck; the user's deck 134: Jackknife Dragon). import_super.py writes the 111 ids to
  mods/shared/native/donor_bt10_111/bf_buddy_ids.h (engine + vgsim engine.bf_buddy_ids read it).
- Engine 10.6.171 buddyfight.c: filter 920 (a Buddy Monster) on recpair/pairbuild/criteval like gbt01's 903; mid hook
  0x1400d734f (17 bytes, resume 0x1400d7387 next / 0x1400d7360 drop) so rule_illegal_order keeps a Buddy Monster in the
  order zone. Self test fighters 0 failed, 15 buddyfight checks. Built output/engines/engine_10_6_171 (core be747f3e...,
  fighters a63aab99...). Claimed 10.6.171.
- Rows (mod 1.0.3): Gauge Zone row #1 step 2 = select a filter-920 card from the ride deck (0xB0001) -> action 84 (order
  zone) = "you become a Buddyfighter" at the FIRST RIDE (shortcut: not at Stand Up; no Stand Up event in the exe). Each
  Buddy Monster gets a hidden ACT circle 8 (order zone, like DZ-BT03/073): grade 3+ vanguard (kind 5 0x20009) -> select
  this card in call mode 0x10002 + action 4 on 0x230000 (BT06/031#0 step 1), then CC1. Shortcuts: an ACT of the buddy
  (text: of the Gauge Zone), no 1/Fight lock (one buddy per deck; it leaves the order zone). check_refs taught the
  BT06/031 call pattern. The Flag still goes to the drop (not an order).
- vgsim: filter 920 + order-zone exception (FEATURES bf_buddyfighter 10.6.171), private Stand Up / buddy_call rules off
  when the Gauge Zone has rows. NOTE: vgsim's default card base = the INSTALLED preset; new mod rows need
  VGSIM_EXTRA_MODS=dz_tb_buddyfight until quick_install. Fights (EXTRA_MODS) installed engine 170 / VGSIM_ENGINE=171:
  0 crashes, 0 unknown. Suite 648 OK (the row test skips without the 1.0.3 rows).
- Oracle: + DZ-TB01/049 #2 (an imported Super row: grade on zone 0x1002c not read by the exe) - pre-existing encoding.
- NEXT: Call Cost, then Buddy Soul / Soulguard.
- **Call Cost (in batch 3, rows only)**: 15 cards whose whole Call Cost is gauges (1 / 2 / 3 / 5) or "two gauges & retire a
  rear-guard" get 2 hidden rows (import_super CALL_COST_RE): CONT in hand = status 59 CannotNormalCall on this card
  (retail D-BT04/092#0 with its condition 75 cleared) + ACT from hand (circle 6): cost gauge (12 on 0xF00001, N<<16) [+ retire
  7 on 0x30001], then call this card (BT06/031 call step). Calls by other abilities stay free (status 59 only blocks normal
  calls; the Super's way). Not covered (still callable for free in the game, the PRIVATE vgsim rule only): the 11 Buddy
  Soul / "on top of a unit" Call Costs and "two gauges OR retire". vgsim plays the rows (no normal call; ACT only with gauge).
- 2026-11-14 ~18:13: the game was RUNNING while I rebuilt; build_mods' rmtree died on the locked assets.lpkg.0 after
  deleting the rest of mods/dz_tb_buddyfight. Restored from its temp build (identical index + assets). Rebuilt since by
  overlaying changed files only (no rmtree). Memory: feedback-no-build-mods-while-game-runs. mods/dz_tb_buddyfight = 1.0.3
  (Buddyfighter, Buddy Call, Call Cost rows), needs engine 10.6.171; neither installed.
- **CORRECTION (2026-11-14, later)**: rule_illegal_order checks the order AREA, not the order zone. Its list is
  sub_140133b60(fighter, 0x17) = fighter + 0x470 + place * 0x28 (place 0x23 -> +0x9E8 = the known gauge list, so the
  formula is right): place 0x17 = order area (orders while they resolve). Units live in the order zone in retail
  (Stoicheia Meteorites, D-PR/633). So the Flag STAYS in the order zone in the game (its "{VC}/Order Zone" CONT runs) and
  the Buddy Monster needs no exception: the 10.6.171 order-zone mid hook was removed (engine rebuilt: core 8b1402d0...,
  fighters c47cd3ec..., self test fighters 0 failed). vgsim _order_zone_rule now checks pl.order_area.
- Exe precedents for the new ACT rows (retail row-driven cards, so the exe offers them): a UNIT's own ACT from the order
  zone that calls itself = D-PR/633#0 (Buddy Call row now uses its encoding: select this card mode 0x10002 + action 4 on
  0x1B0000); UNIT ACTs from hand = BT01/010 Gancelot, BT02/069 Dinochaos (Call Cost ACT). Action 84 on units: DZ-BT01/036.
- Batch 3 = engine 10.6.171 (filter 920 only) + mod 1.0.3 (Buddyfighter step, Buddy Call ACT, Call Cost rows); vgsim suite
  648 OK, fights 0 crashes / 0 unknown (EXTRA_MODS, engine 170 and 171). NOT installed.
- **Batch 3 INSTALLED 2026-11-14** (user: "Install now"): engine 10.6.171 (core 8b1402d0, fighters c47cd3ec, rebuilt
  byte-identical first) + quick_install --changed dz_tb_buddyfight 1.0.3 (pins OK; live cache holds the Buddy Call and Call
  Cost ACT rows). Not yet seen in the game. Remaining: Buddy Soul / Soulguard (zone 0x2D, 35 rows) and the 11 Buddy Soul /
  "on top of a unit" / either-or Call Costs.

## Batch 4 BUILT (2026-11-14 night): engine 10.6.172 + mod 1.0.4, NOT installed (the install was refused by the permission
## check: it needs the user's explicit OK) - Buddy Soul + Soulguard + the Buddy Soul Call Costs
- Buddy Soul = kind-6 gauges linked to the unit: dzbt12_e1.c action 641 (amount 6) puts cards there, zone low 0xE8
  (0xF000E8) reads them, the game's gauge rule drops them when the unit leaves the field. import: Super zone 0x2D0000 ->
  0xF000E8 (+7 rows); BSOUL_KIND 6.
- Call Costs (+9, 24 total): "pay N gauges & put the deck top / a drop card into this card's Buddy Soul" = the ACT from hand
  + step 2 action 641 amount 6 (deck or drop -> deck top); "two gauges OR retire a rear-guard" = alternative-cost marker
  layout (0x10012 + options cond_kind 18 count 0 / 1). Left as text (free normal call): the 5 "put this card on top of a
  unit with X" / "units from your RC into this card's Buddy Soul" Call Costs.
- Soulguard (engine 10.6.172 buddyfight.c): retreat_start 0x1403390b0 detour (notes the act) + retire_allowed 0x140115110
  detour (its only caller is retreat_start, which drops refused cards from the list): a [Soulguard] unit (16 ids in
  bf_buddy_ids.h g_bf_soulguard_ids) on RC with a kind-6 gauge, retired not for a cost (act +0x198 bit 8), is refused and
  one Buddy Soul gauge is unlinked (card_unlink_pair 0x1401155d0) -> the gauge rule drops it. Shortcuts: retires only, "you
  can" always taken, not a call over. Self test fighters 0 failed, 20 buddyfight checks; core 9f71414e, fighters ec44c379
  (output/engines/engine_10_6_172, rebuilt byte-identical).
- vgsim: engine.bf_soulguard_ids / _bf_header_ids (reads both header arrays), Soulguard in Game.retire (bf_soulguard
  10.6.172), gauge rule now drops unlinked kind-6 gauges too. Suite 649 OK; fights (EXTRA_MODS, 171 / 172) 0 crashes, one
  vgsim-only note (Demon Doctor, Buer delayed row held by a moved card, once). 30 games: 33 cards into Buddy Soul, 5
  Soulguard saves.
- TO INSTALL (game closed): python -E install_engines.py "<...>/output/engines/engine_10_6_172" "10.6.172: ..." then
  quick_install.py --changed dz_tb_buddyfight. Then the user's mechanics list is complete except those 5 Call Costs.

## 2026-11-15: Soulguard on every leave act, INSTALLED (engine 10.6.174 + mod 1.0.4)
- Overnight the donor session's engine 10.6.173 (built from the shared source) already shipped my 10.6.172 Soulguard and its
  quick_install shipped mod 1.0.4 (Buddy Soul rows): checked in the live cache (8 action-641 rows) and the DLL.
- User: Soulguard for "All ways of leaving RC". FightActBind / ReturnDeck / ReturnHand / PutDrop / PutDamageZone start
  (state 0) with move_allowed 0x140114c70(card, source record) and drop refused cards (its only 5 callers): detoured -> a
  [Soulguard] unit with Buddy Soul stays when the SOURCE is the opponent's (src +6 != card +0xC), one Buddy Soul gauge is
  unlinked (dropped by the gauge rule). Own bounces / binds and costs are not blocked. Not covered: RC -> soul / order zone
  (FightActPutSoul / PutOrderZone use other checks). No vtable swaps (collab_qq.c compares PutDrop's slot 38).
- vgsim: Game.move mirrors it (bf_soulguard_leave 10.6.174, the resolving frame's owner = the source). Suite 652 OK, fights
  0 crashes. Self test fighters 0 failed, 24 buddyfight checks.
- INSTALLED 2026-11-15 (user: "ok install it ... after u fix soul guard"): core 5b1d1c8e, fighters f9587e84 (rebuilt
  byte-identical first), quick_install pins OK.
- Still text only: 5 Call Costs ("put this card on top of a unit with X" x3, Tsukikage + Byakuya units, <Hundred Demons>
  rear-guards into this card's Buddy Soul) and the flagged Super rows (filter type 9, Super-only conditions / events).
- **2026-11-15 mod 1.0.5 INSTALLED** (quick_install, pins OK; engine stays 10.6.174): the last 5 Call Costs as rows
  (import call_cost_units_row): step 0 = the named unit(s) on your RC must exist, [pay gauges], choose them, action 641
  amount 6 (they become THIS card's Buddy Soul while it is in hand; the links follow it onto the RC), step 1 = call it.
  "on top of a unit with Jackknife" x3 (part 601), Tsukikage (612) + Byakuya (613), "<Hundred Demons>" = race 163
  (Parade of Hundred Demons World, APPROX). APPROX: called to any RC, not the old unit's circle. All 29 Call Cost cards now
  refuse the normal call and pay via their hand ACT. vgsim: Thunder Storm checked (unit -> kind-6 gauge on the card,
  kept). Suite 652 OK, fights 0 crashes.
- Still text only: the flagged Super rows (filter type 9 = their extended filters, Super-only conditions / events such as
  399 / 400 / 403 / 487 / 499) - 223 rows; the mechanics the user listed are all in the game now.

## 2026-11-15 shop packs DZ-TB01 / DZ-TB03 (BUILT, NOT installed)
- User: "a way for the player to get the buddyfight cards". As in the DD2 Super mod (its supply rows 65 / 75, shop_buy tab 6,
  300 VP, sort 604 / 608, names / descriptions copied with the \ue001 line break). sets/dz_tb_buddyfight/_data/pack_step.py
  (add_pack + replace_pack_art per pack): tiles 80 (131 cards) / 81 (139 cards), rates from DZ-BT08 by rarity, featured
  001/002/009 and 001/004/005. The 15 D-PR promos are in no pack (dlc table only).
- Art: DZ-TB01 = the user's HD art (B:\Cardfight Vanguard\Hd Cardfight logos\Legos\bfvg_logo.png + Packs\bf-1.png);
  DZ-TB03 = the Super mod's textures (pack/dztb03_*.png, decoded from its data.lpkg; the Super's TB01 ones kept as *_super.png).
- Engine 10.6.175 (output/engines/engine_10_6_175, core 93f45fb4, fighters c0f3454f; self test fighters 0 failed, core only
  the known fan-characters check): g_extra_shop {80,"DZ-TB01",300,6}, {81,"DZ-TB03",300,6} (24 rows = EXTRA_SHOP_MAX 24, full).
- build_presets SHARED_ORDER has both rate files. Backup: output/_archive/before_dztb_packs_20261115.
- TO INSTALL (game closed): make_shared_assets.py; install_engines.py <output/engines/engine_10_6_175> "10.6.175: ...";
  quick_install.py --changed dz_tb_buddyfight shared.
- **INSTALLED 2026-11-15** (user: "Game closed, install"): engine 10.6.175 (core 93f45fb4, fighters c0f3454f, rebuilt
  byte-identical first), make_shared_assets (both rate files in mods/shared/assets.lpkg), quick_install --changed
  dz_tb_buddyfight shared: pins OK, live cache mix_e3897424d2c6c55f has tiles 80/81 (131 / 139 cards). First quick_install
  stopped on an ADDON-only name-part finding (G-BT01/065 Nono: ウィッチ vs the add-on's 魔女 for part 410 Witch); added to
  check_name_parts.py KNOWN like BT15/081 (ModLoader matches English names). Not seen in the shop yet.

## 2026-11-15 user: "buddyfight still dont work it dont turn the player in to a buddyfighter"
- Log of their fight (deck library 40 タスク, standard; ride deck Flag 088 g0 -> 084 -> 079 -> 002, + 005): nation 19 token row
  chosen (Energy Generator dropped), but NO crest for player 0 (the CPU's EG fired 651) and no "condition 5 on card 11316"
  = the Gauge Zone row #1 never got to its condition. Token data checked: runtime/tokens fight_token_card_mod.tbb row 19 =
  11314 / 11316 pos 16 / 11315. Exe: the ride fires 246 (0x14033b202, every ride), dispatcher default = match, circle 14 =
  place 0x10, cont_zone_check (FightTableAbility slot 15) uses it. No retail data row uses 246 (only the hard-coded EG).
- Engine 10.6.176 (BUILT, core 190edebd, fighters 0e65c841; self test as 175): diagnostic only - per ride, the player's
  place 0x10 / 0x13 card ids, and every card the trigger loop asks about 246 (MATCH / no). fire_event_source does not pass
  fire_hook (0x140313080), so the dump runs from the trigger loop. Needs one fight with タスク, then read the log.
- **10.6.176 INSTALLED 2026-11-15** (pins OK). Waiting for the user's fight log.
- **10.6.176 fight log (2026-11-15 12:05)**: 11316 IS in place 0x10 at both rides; the trigger loop asked every other
  ride-deck / hand / VC AUTO about 246 (11089, 11094, 11306, ...) but never 11316 (not even its circle-less #3) = it had no
  ability objects. Cause: FightAbilityMgr's ONE pool of 512 ability slots per fight (0x320 each at mgr +0x108, free_slot
  0x1402f4ad0 returns -1 when full, ability_instantiate then makes nothing). The CPU side is made first; the user's side
  (~250: deck 156 + row-0 tokens 71 + row 19 23) ran out, and the Gauge Zone is the last token. The Super mod's card is the
  same (type 29, token row 19 pos 16; its set 36, ours 40 - irrelevant: lookup is by id).
- **Engine 10.6.177 BUILT** (core 4cb2aea7, fighters b636aa77; self test fighters 0 failed + 5 ability pool checks):
  abilitypool.c - ability_row_lookup 0x1402f42f0 detour: a MOD card's empty placeholder row (kind 1, no steps / keyword /
  continuous kind / circles / trigger / flags) makes no object (301 of 955 Buddyfight rows, 110 other mod rows); free_slot
  wrapped to log a full pool. vgsim: abilitypool.py + FEATURES ability_pool_skip_empty 10.6.177, test AbilityPool (deck 40:
  244 -> ~175 slots). Next after the user confirms: Buddyfighter at Stand Up (user's rules paste), not at the first ride.
- **10.6.177 INSTALLED 2026-11-15** (pins OK). Waiting for the user's fight.
- **10.6.177 fight log**: no "pool full" line, 11316 still never asked -> the pool was not it (10.6.177 stays: harmless,
  saves slots). Ability creation at fight start (FightAbilityMgr vf16 0x1402f3f90) walks fighter +0x448 (the deck card
  list); the token-table cards are evidently not in it (the EG works because its ability is hard-coded). Stopped engine
  guessing (2 cycles) and asked the user: option 1 chosen.
- **Mod 1.0.6 BUILT (not installed), no engine change**: the setup moved onto the <Flag> (a deck card) as hidden rows
  (import_super.flag_rows, all 11 Flags): A {VC} event 9 (BT03/036#0): a Buddy Monster (filter 920) ride deck -> order zone
  ("Raise the Flag", at the first ride phase: the exe fires nothing at Stand Up); B rode upon event 5 (DZ-BT01/094#0,
  mandatory, no trigger filter - BT01/003#0 had a Royal Paladin filter + "you may"): Flag soul -> order zone, Gauge Zone
  ride deck -> crest (step 1: action 200 on its select 0, as retail), top 2 -> gauge (action 314 linked to the Flag; the game's own rule keeps it
  while the Flag is in the order zone 0x11), then hand -> gauge + draw; C {Order Zone} event 9 (DZ-BT01/108#1, its grade
  filter cleared): hand -> gauge + draw. The Gauge Zone's rows are text only. Rows changed: exactly 11316 #1/#3 + 33 new.
  check_refs OK, oracle clean on them, vgsim FlagRows test (installed mode, engine 177), suite 654 OK, 61 decks x 2 fights:
  0 crashes, every deck had gauge. A rebuild drops the pack art: ALWAYS run pack_step.py after build_mods (done).
  Backup of 1.0.5 data: output/_archive/dz_tb_buddyfight_1_0_5_data_20261115.
- TO INSTALL (game closed): quick_install.py --changed dz_tb_buddyfight shared (pack_step rewrote shared; engine stays 10.6.177). Evidence after the fight: "condition 5 on card 11098" + "COLLAB MK: event 651: player 0 got crest 11316". If it fails: report, no new variant.
- **mod 1.0.6 INSTALLED 2026-11-15** (quick_install --changed dz_tb_buddyfight shared, pins OK; FlagRows test passes on the installed data). Waiting for the user's fight.
- **CONFIRMED IN GAME 2026-11-15** (user: "ok that works"): Flag rows - Buddyfighter, Gauge Zone crest, gauge.

## 2026-11-15 line-by-line audit (user: "go through all buddyfight cards line by line and test everything")
- Tool: sets/dz_tb_buddyfight/_data/audit_lines.py (G-BT01's audit() / header() loaded by path; boards from the 61 Super
  decks; each row's spec status). Run: cd tools && VGSIM_ENGINE=177 python -X utf8 capped.py --mb 4096 -- python -E -X utf8
  ../sets/dz_tb_buddyfight/_data/audit_lines.py [DZ-TB01|DZ-TB03|D-PR] -> output/vgsim/dz_tb_buddyfight_vgsim/audit/*.md (9 files,
  5587 lines, ~470 KB).
- First run: 647 rows forced, 0 errors, 160 with no board change (to review: conditions unmet on the board, CONTs, etc.);
  351 rows without steps: ~245 text-only (Super-only numbers: filter 9, conditions 395-403/581/584, events 480-499,
  actions 470-486; 22 gap rows), 62 APPROX keyword/marker rows, 38 imported keyword rows, 4 Gauge Zone text rows.
- Next: verdicts per row into sets/dz_tb_buddyfight/_data/audit_verdicts.json ("ok: ..." / "WRONG: ..." / "TEXT: ..."),
  file by file (DZ-TB01_1 first); fix WRONG rows in import_super.py; then decode the Super-only numbers by group.

## 2026-11-15 audit DONE (side session): verdicts, engine 10.6.178 + mod 1.0.7 BUILT, NOT installed
- Verdicts for all 998 rows: sets/dz_tb_buddyfight/_data/audit_verdicts.json ("_summary" key first). audit_stamp.py stamps
  the mechanical rows (text-only, Sentinel / Arms / Call Cost / Soulguard lines, hidden templates) and keeps hand verdicts.
- Audit tool fixes (audit_lines.py, G-BT01's file untouched): seeded board (Gauge Zone in the crest zone, a Flag in the order
  zone, 3 kind-2 gauges, 3 drop cards, order-zone rows' card in the order zone; the Gauge Zone was being picked as the "G3"
  vanguard on some boards: replaced by a real G3), orders (kind 4, 94 rows) are now played, CONT rows diff the board with vs
  without the row (the old list showed other cards' CONTs). Run with VGSIM_ENGINE=178 VGSIM_EXTRA_MODS=dz_tb_buddyfight
  until 1.0.7 / 178 are installed.
- FIXED, engine 10.6.178 (buddyfight.c, claimed; output/engines/engine_10_6_178, self test fighters 0 failed, core only the
  known fan-characters check): gauges put by orders / discarded / soul cards (action 314 links to that card) were dropped
  by the gauge rule: 13 printed lines. Mid hook at the rule's drop decision 0x1400d5f3a (both no-link and bad-link paths):
  a kind-2 gauge of a fighter with the Gauge Zone 11316 in its crest zone (rbx - 0x9E8 = fighter, crest list +0x768) is
  kept. NOT by card id: the Super decks hold retail cards too. Retail kind 2 (DZ-BT03 undercover) / Buddy Soul unchanged.
  vgsim: FEATURES bf_gauge_keep_all 10.6.178, engine._gauge_rule, test_gauge_keep_all_with_engine_178. Audit: 16 drops on
  177, 0 on 178.
- FIXED, mod 1.0.7 (import_super.HAND_FIXES): DZ-TB01/049#2 + 034#1 (grade on zone 0x1002c never read -> trigger event 165
  grade 3), 008#1 + 021#1 (kind 5 reads no grade -> kind 39 count 3 compare 1, retail D-BT05/055). Only those 4 card specs
  changed. check_refs OK; oracle selects 1 (084#0: redundant grade field, filter 19 already limits), triggers 0, conditions 0.
- UNVERIFIED: DZ-TB01/101#0, DZ-TB03/101#0 (reveal -> one to hand -> action 20 on the reveal list 0x1e0000: does the exe's
  list still hold the card put into hand? vgsim discards it too).
- vgsim gaps seen (game fine per retail precedent): token by action 84 on 0x280001 (DZ-BT04/088 pattern, DZ-TB01/115#0),
  cost 15 on 0x190001 takes a hand card in vgsim (DZ-TB03/058#0), target 0xE0011 grade filter ignored (PR/0091 pattern).
- Still text only: 171 printed lines (+ 11 Flag lines PARTIAL) (Super-only numbers; 13 of them are empty Super rows = Super DLL code). Most common
  in printed lines: filter type 9 (37), actions 473 / 474 / 675 (10), cond 584 (9), actions 484 / 472, cond 396 (8). The
  83 text rows without printed text are the Super's own helpers (Call Cost cond 403 / 395 + action 471, event 487 ...),
  replaced by our hidden rows. Decoding them (step 5) NOT started.
- Checks (engine 178 + 1.0.7): vgsim suite 656 OK; vgsim_fights 2: 0 crashes, 0 unknown, 0 of 61 decks without gauge.
  Verdict counts: {'TEXT': 254, 'ok': 714, 'PARTIAL': 11, 'FIXED': 17, 'UNVERIFIED': 2}. Engine rebuilt byte-identical; the user's 1.0.6 fight log shows 11316 in place 0x13 from the 2nd ride (the list the keep reads).
- TO INSTALL (game closed, user's OK): install_engines.py output/engines/engine_10_6_178 "10.6.178: Buddyfighter gauge
  keep" then quick_install.py --changed dz_tb_buddyfight shared. Engine + mod together (the mod alone is fine on 177).

## 2026-11-15 "every card working" batch 1 (BUILT, NOT installed; same numbers: engine 10.6.178 + mod 1.0.7)
- import_super: Super filter type 9 decoded (ext_filter: 0x60 Buddy Monster -> 920, 0x62 sentinel -> zone low 0x3D/0x4A or
  filter 8 kw 1, 0x5E race -> 7 / NOT <Buddyfighter>, 0x5F NOT Call Cost, 0x61 <Dragon> race, 0x63 Thunder Mine, 0x5D World),
  new engine filter 921 = card id set (bf_buddy_ids.h g_bf_set_keys, import_super.set_keys; vgsim interp + FEATURES
  bf_id_sets 10.6.178). Their action 81 (Buddy Soul = originalDress) -> 641 kind 6; event 489 -> 560; action 514 -> 187;
  action 475 dropped. Choice labels now stay put (old ones by card/ability/step; new from max+1: 3414-3421).
- merge_shared.py must run after a build that adds choices (else check_refs: "offers options but no row").
- 35 more lines work; cards with every row imported 165 / 287. Engine core 369cf8e8 / fighters 68fc76e7, fighters self
  test 0 failed. check_refs OK, oracle clean (084 only).
- 2026-11-15 ~14:20 my mods/ rebuilds collided with the Ren AI session's quick_install (pins broken in the live cache).
  Nothing installs without the user's OK; the full install = engine 178 + quick_install --changed shared dz_tb_buddyfight.
- Next (engine): Buddy Monster queries (zone 0x26, cond 580/584, action 675: 11 cards), another card's Buddy Soul (473/474),
  order-card Buddy Soul (484), Final Phase (472/483/396), Thunder Mine (480 + events), the 13 Super-DLL-code lines.
- Batches 2-6 (same day, same numbers, NOT installed): importer maps their cond 399 -> 86, 398 -> kind 7 on 0x8F, events
  490 -> 445 / 482 -> 74 / 486 -> 466, action 411 -> 512 (APPROX turn), 514 -> 187, 474/473 -> ours 924/925 (another card's
  Buddy Soul, buddyfight.c), 480 / 472 / 475 / 479 / 486 dropped (markers; 479 / 486 APPROX), cond 396 dropped, filter 0x67 ->
  zone low 0x37, name slots 675/584 -> approxfix 909 / 1068 slot 16+N (AF_SLOTS 32, slots 26+ last the fight). 183 / 287
  cards have every row imported. Engine core 6e40b39c, fighters 6e446a8a (fighters self test 0 failed).
- Left: Flag CONTs (11 cards: World-only + not affected), Final Phase attack (483, 6 cards: a battle outside the battle
  phase), order-card Buddy Soul (484/485, ~6 lines), "your Buddy Monster" name (cond 580, 2), discard the whole hand (target
  0x40001, 3), 13 Super-DLL lines, gap rows, single ones (477 only-named orders, 478, 481, 677, 434/371, 400, 428, 469/382,
  499, 495, 483, 66020, f9 0x4 / 0x3 / 0x16 / 0x5a / 0x5c / 0x65 / 0x66 / 0x78).
- Batch 7 (same day): "only one X in your order zone" = hidden CONT in hand (D-BT04/092#0 layout, condition kind 5 on 0x490001
  with this name, action 191); vgsim Game._cannot_play now evaluates conditional CannotPlay CONTs (test OneInOrderZone).
  Ability pool: Buddyfight mirror would have needed 528 of 512 slots -> Buddy Call is now ONE ACT on the Flag (order zone,
  select 0xA0001 filter 920 number 0x1001F as retail DZ-BT03/009, once per fight = approxfix slot 28) instead of a row on
  every Buddy Monster copy; their Overdress-style Call Cost rows (keyword 2) and effect-less play rows of cards that cannot be
  played -> text. Heaviest mirror now 474 of 512 (installed 1.0.6: 500). NOTE vgsim with VGSIM_EXTRA_MODS keeps the installed
  rows whose index the new build no longer has (stale per-card Buddy Call rows) until quick_install.
- State: 903 rows; cards fully working 206 / 287 (after install); 103 dead printed lines on 81 cards. vgsim suite 661 OK,
  fights 0 crashes / 0 unknown / 0 of 61 without gauge, 60.8 Buddyfight abilities per game. check_refs OK, oracle clean (084).
- Batches 8-11 (same numbers, NOT installed): filters 922 (Buddy Soul count) / 923 (circle mask), sets 5-9 + 30, 0x16 -> zone low 0x22, 0x66 -> zone 0xF000E8, 484 dropped, action 927 (only order X this turn, dzbt11_e2 play check), hand target 0x40001, Buddy Soul grant hand rows (gauge-zone CONT circle 17: unverified in the exe), Soulguard via set 30. Checks: refs OK, oracle clean (084), suite OK, fights 0 crashes, 65.0 Buddyfight abilities per game. ~228 / 287 cards fully working.
- Batches 12-13 (2026-11-15, NOT installed, engine 10.6.178 BUILT): 001#1, 007#1, 018#3, 029#3, 033#0, 043#2, 045#0, 073#0
  fixed (see verdicts); 018#1 = copies of the set's 7 Thunder Mine rows on Yamigedo (rows #11-#17), each with "that card is
  in this unit's Buddy Soul" (zone low 0xE8; vgsim ThunderMineFromBuddySoul; the 018 decks go 238 -> 266 ability slots, still
  under the heaviest deck 274); 067#0 = PARTIAL (+15000 only; their action 478 "does not stand" dropped with its discard step:
  no exe status, retail 146 is only "next stand phase"). Checks: refs OK, oracle clean (084), suite 671 OK.
- DZ-TB01 known gaps (need new RE / engine work, NOT started): 013#1 + 030#3 (discard from hand to stay: the Soulguard detour
  only unlinks a gauge, a hand discard has no such path), 017#2 "called while ignoring grade" (call grade check hook), 040#3,
  054#1 + 055#1 (Final Phase attack), 067#0 rest, 069#3 (face-down Buddy Soul trigger nullify), 099#0 (next order -1 gauge),
  Flags 088/105/116/128/131 + 128#2 (World lock / not affected), T01#2 + #4 (play an order from the Buddy Soul). 101#0 stays
  UNVERIFIED: hand + "discard the rest" on the reveal list 0x1e0000 has no retail precedent (retail uses action 27 on the
  look list); vgsim drops the hand card too.
- **INSTALLED 2026-11-15 evening** (user: "yes do it"): install_engines.py engine_10_6_178 (core 8bfc69a8, fighters 344e5485) +
  quick_install --changed dz_tb_buddyfight shared: pins OK, live cache mix_e3897424d2c6c55f. Not seen in game yet.
- Tester add-on: make_tester_addon / addon_install / check_addon_build now ship + read 'super:' rows (data/addon/super_rows.json,
  addon_install.super_rows_patch) - also needed by G-BT01 already in 1.8.5. Buddyfight itself is NOT in the add-on (port list above).

## 2026-11-16 batch 14: engine 10.6.180 + mod 1.0.8 (BUILT, NOT installed)
- 099 #0 Zagan: their 481 -> our action 933 on you (import ACTION_RETARGET): "the next order you play this turn costs N
  gauge(s) less". buddyfight.c record per player; bf_cost_setup in costsetup_hook (after dzbt12_e4) cuts the FIRST gauge
  entry (cost type 12) of a table ability of kind 4 (self +0x50, as dzbt12_e4.c), used up when execute_cost_part pays it
  (return 0x1403226ea + ExecuteCost vtable, as lbt02_e3). vgsim: interp _order_cut / pay_entry, test NextOrderGaugeCut.
- 013 #1 / 030 #3 "discard a card from hand to stay" (opponent's turn): id set 31 (import DISCARD_STAY_TEXT); the
  Soulguard refusal (retire not for a cost / leave act by the opponent's source) when it is NOT the owner's turn and the
  owner has a hand card (fighter +0x470 + 9*0x28 +0xC), then event 934 (rec_init + fire_orig) -> hidden AUTO
  DISCARD_STAY_ROW (D-TD01/011#0 layout: select 0x40001 x1, action 27). APPROX "you may" always taken. vgsim
  Game._bf_discard_stay, test DiscardToStay.
- Engine 10.6.180 (output/engines/engine_10_6_180, core 96a37b05, fighters 334084d7): self test core = only the known fan
  characters line, fighters 0 failed. Add-on: make_addon_engine vt33 (933 / 934 / bf_cost_setup hunks) builds on
  references/donor_dzbt12_1_3, self test 0 failed (scratch build only).
- Checks: refs OK, oracle clean (084), vgsim suite 674 OK, fights 0 crashes / 79.0 Buddyfight abilities per game.
- mod 1.0.8 built into mods/ but pack_step.py did NOT run (game was open): RUN pack_step.py before quick_install.
- TO INSTALL (game closed, user's OK): pack_step.py; install_engines.py output/engines/engine_10_6_180 "10.6.180: ...";
  quick_install.py --changed dz_tb_buddyfight shared.
- DZ-TB01 now 119 / 132 fully working once installed. Left: 017#2, 040#3, 054/055 + 069#4 Final Phase, 067#0 rest,
  069#3, 101#0, 128#2, T01#2/#4, Flags World lock.
- 2026-11-16 09:15: engine 10.6.180 + mod 1.0.8 (first build: 099, 013, 030) INSTALLED by session "Tester addon missing
  updates" with the user's OK (pack_step first, pins OK, live cache mix_e3897424d2c6c55f).
- batch 15 (mod 1.0.8 REBUILT after that install, NOT installed): DZ-TB01/017#2 ok (Azi Dahaka only called by its Call
  Cost ACT = superior call, ignores grade). DZ-TB03: 099#0 (0x67 arg 2 on a side-naming target -> filter 923 value 4),
  012#0 / 131#2 / 132#2 (event 469 -> 228, ext 0x49 + 0x1/0x7C dropped, cond 382 -> 1011), 061#2 / 131#1 = hidden rows.
  Checks: refs OK, oracle clean (084), suite OK, fights 0 crashes / 79.0. Install: quick_install --changed dz_tb_buddyfight.
- DZ-TB03 next: event 499 group (086#1, 108#3, 010#8, 029#4, 043#2, 074#1: ext id 0x78), Buddy Monster cond 580/581/583
  (033, 123, 016, 038, 077), Final Phase (051, 073-076), 002#0 (placed by Buddy Call: ext 0x1 arg 0x20000).
- batch 16 (2026-11-16, user: "finish the rest of the cards, we will do one large update once you are done" = NO installs
  until the end; builds only with the game CLOSED - gate every build on tasklist):
  - DZ-TB03/086#1: event 499 signal 0x28C (ext 0x78) -> ours 920, HAND_FIXES circle 17 (gauge zone); vgsim fires 920 to the
    attacker's kind-6 gauges too (engine already does: links). Test BuddySoulAttackEvent.
  - cond 580 "your Buddy Monster has NAME" -> buddy_name_or(): two OR entries kind 5 (filter NAME + 920) on your order zone
    0x490001 / your units 0xE0001, last in the step (033#0, 123#0). APPROX: not in the drop.
  - cond 583 -> 1064 on exe zone union 0x5E (RC + drop) (016#2); EXE_ZONE_HI {0x5E, 0xA, 0x1C, 0x1D} allowed (022#1, 042#1,
    057#0, 059#0). COND_MAP now also writes f (the checks read it).
  - engine 10.6.181 (output/engines/engine_10_6_181, core 099c69c7, fighters f755999e; self test = only fan characters /
    0 failed): buddyfight.c action 935 "N (0 = all) of the target's Buddy Soul into drop" = their 671 (ACTION_SAME, clash
    check skips mapped actions): 057#0 all, 042#1 one (APPROX first one). vgsim interp 935 + test BuddySoulToDrop.
    make_addon_engine vt33 has 935 too.
  - mod NOT rebuilt since (game open). Rebuild + checks before the next report.
- still open DZ-TB03 (each new engine work, none in retail): 016#1 persona ride +15000, 100#0 ability damage -1, 120#0 attack
  while going first + drive 1, 108#3 Buddy Soul becomes zero (event), 029#3 / 043#1 replacement effects, 077#2 +1000 per
  different name (number), 019#3 / 034 / 038 / 061#3-4 / 091 / 123#2 / 002#0 / 010#2-4, Final Phase 051 / 073-076, Flags
  087 / 095 / 107 / 130 World lock.
  - Final Phase: their 483 -> the author's action 500 (ACTION_SAME): DZ-TB01/054#1, 055#1, DZ-TB03/051#1, 073#1, 075#1, 076#1
    now rows (stand + attack the opponent's vanguard at the end of turn). RISK for the big install: the game's 291 effect
    attack from the END phase is not verified in the exe (vgsim effect_attack allows it). 396 / 472 dropped (APPROX).
    RE 2026-11-16 (vgre): action 291 (case 0x1402f5f5a) only calls attack_request_add 0x14014f290; the queue is run by
    attack_request_phase 0x1400d4e10 at check timings, whose gate checks hist+0x120 == 0, no current battle_attacker and a
    queued request - NO phase test. So an end-phase effect attack should start; still unseen in game.
- batch 17 (2026-11-16, not installed): 016#1 persona +15000 (hand row = D-PR/352#1 action 162); 120#0 PARTIAL (cond 371 ->
  335, 434 dropped); 043#1 engine 10.6.181 id sets 32 (DROP_BIND_TEXT) / 33 (units of its two races) + event 936 ->
  DROP_BIND_ROW (circle 9, action 49 on 0x230000), engine bf_drop_bind_stays (drop list fighter +0x470 + 0xB*0x28, data
  +0x18); vgsim _bf_drop_bind_stay + test DropBindToStay. Engine 10.6.181 rebuilt (core 3e39671d, fighters ce16252e; self
  test: fan characters only / 0 failed). Suite OK, fights 0 crashes / 79.4. make_addon_engine (now vt34 by the add-on
  session) has 935 / 936. pack_step still pending (game open).
- batch 18 (not installed; mod NOT rebuilt: the add-on session snapshotted mods/ at ~10:18 and asked me to wait): 002#0
  PARTIAL (ext 0x1 arg 0x20000 dropped + HAND_FIXES clears trigger 1), 010#3 (ext 0x5C with no compare = 922 ">= arg"),
  010#4 engine 10.6.181 id set 34 bf_bsoul3_stays (BC zone 2, 3+ kind-6 links: unlink 3) + vgsim _bf_bsoul3_stay + test,
  BUG FIX: g_bf_soulguard_ids came from the substring "[Soulguard]" (010 "cannot get [Soulguard]" had Soulguard) -> now
  "{CONT}:[Soulguard]". Engine 10.6.181 rebuilt (core 70a33369, fighters da3dc3a5).
- batch 19 (2026-11-16, mod 1.0.8 REBUILT + pack_step OK, not installed): 100#0 engine 10.6.181 action 938 (= their 677) +
  action 26 cut in eff_hook (copy, amount - 1); 038#3 cond 581 -> 86 on 0x30037; 123#2 (DROP_CONDS 428, EXE_ZONE_HI 0x48).
  002#0 HAND_FIX now zeroes trigger 1 with "set" (make_mod's "clear" only takes steps[k] entries: it broke the build).
  Engine 10.6.181 rebuilt (core 31f4062d, fighters cb1b444b). Checks: refs OK, oracle clean (084), suite OK, fights 0
  crashes / 79.4. make_addon_engine has 938 + the 26 cut.
- batch 20 (2026-11-16, mod 1.0.8 rebuilt + pack_step OK, not installed): 077#2 engine 10.6.181 action 939 (= their 674; id
  set 35 = <Disaster> not <Buddyfighter>; HAND_FIXES 077#2), 108#3 event 940 (id set 36, bf_bsoul_zero_scan from fire_hook;
  their 499 signal 0x28B). Engine 10.6.181 core 8f5d5c7c / fighters 99fe6a22 (one self-test run showed 3 extra fails -
  cut-in row path, rooms, save slots - a rerun was clean: transient). Suite OK, fights 0 crashes / 79.2. make_addon_engine
  has 939 / 940 + the fire_hook scan line.
- batch 21: 101#0 settled from retail: DZ-SS03/002 has the same words and does 10 on the chosen + 27 on 0x1e0000 (and
  D-BT02/104 calls one then 27s 0x1e0000), so the exe's revealed list leaves out a card moved to hand / a circle.
  vgsim interp zone 0x1E fixed accordingly (revealed_at; a soul-charged card stays: PR/0142 Ohirume test). DZ-TB01/101#0
  HAND_FIX 20 -> 27. Suite 681 OK.
- batch 22 (2026-11-16, NOT rebuilt yet: game open): 040#3 engine 10.6.181 actions 941 (note grade) / 942 (retire the
  targets of that grade; copy of the effect as action 15 on a filtered CardList) = their 482 + cond 401 (DROP_CONDS 401 /
  402, HAND_FIXES 040#3); engine core a157a2b0 / fighters 64a91602, self test as before; vgsim RetireSameGrade.
  T01#2 / #4 PARTIAL: their 485 "play it" -> action 10 (to hand), ext 0x68 -> race 168 Ninja Arts. 074#1 PARTIAL (signal
  0x28E dropped + HAND_FIX zeroes trigger 1). 034#3 (DROP_CONDS 450) -> 034#1; 091#2 (event 472 -> 466) -> 091#0.
- LEFT (deep / low value): Flag World lock + "cannot be affected" (all Flags), 069#3/#4 drive-trigger cancel, 029#3 call
  from Buddy Soul instead of drop, 067 "does not stand", 019#3 armed-card cost, 061#3/#4 (no nullify by others; soul
  nullify), DZ-TB03/T01 Fenrir token rows, D-PR/1423 / 1760 partial. TO DO before install: overlay_build 1.0.8 +
  pack_step + merge_shared + refs/oracle/suite/fights (game closed), then install_engines 10.6.181 + quick_install.
- batch 23 + INSTALL (2026-11-16, user "Install now"): user bug (installed 1.0.8): Call Cost ACT = superior call ignored
  grade -> call_grade_cond: every hidden Call Cost ACT needs condition kind 5 on 0x23001B grade_compare 2 (this card's
  grade <= your vanguard's, the zone-low qualifier of retail D-BT01/055's select); Azi Dahaka: OR "017 Kyoya Gaen is your
  vanguard" (Dragon Throne). vgsim CallCostGrade. User suggestion: gauge under the Gauge Zone crest, not the Flag ->
  engine action 943 (d12_put_gauge linked to the crest from fighter list 0x13, else the game's 314 on this card); the
  Flag / crest gauge rows use 943; vgsim 943 + GaugeOnTheCrest; FlagRows test now at engine 181. Their 420/421 (nullify
  abilities) DROPPED: the game's 420 = "loses Boost" (status 0xEA). INSTALLED: install_engines engine_10_6_181 (core
  3ebb8532, fighters 3b7a51f4) + quick_install --changed dz_tb_buddyfight shared: pins OK, live cache
  mix_e3897424d2c6c55f. Checks before: refs OK, oracle clean (084), suite 684 OK, fights 0 crashes / 84.4.
  Not seen in game: whether the game DRAWS gauges under a crest-zone card (943) - ask the user.
- 2026-11-16 user bug after the 10.6.181 install (screenshot): gauges linked to the crest (943) are KEPT (engine log: "gauge keep
  ... linked to the crest") but drawn nowhere: no unit badge counts them, and the crest's circles are the ENERGY view.
  Engine 10.6.183 (BUILT, NOT installed; contains the collab session's 10.6.182): buddyfight.c mid hook at 0x140353d01 in the
  energy view update sub_1403538a0 (rbp = fighter, rdi = view state: +8 target, +0xC shown, -4 dirty; energy getter
  sub_140134d30 = fighter +0x88C): a Buddyfighter's view target = its kind-2 gauge count (place 0x23, Buddy Soul kind 6 out).
  Display only. Self test: core fan characters only, fighters 0 failed; suite 684 OK. Add-on: buddyfight.c is copied whole
  (no hunk). NOT seen in game: whether the circles draw over a non-Energy-Generator crest - ask the user after install.
  INSTALLED 2026-11-16 (user "Install it now"): install_engines engine_10_6_183 (core 35356b2f, fighters 6e239738) + quick_install --changed shared: pins OK, live mix_e3897424d2c6c55f. Waiting on the user's in-game look.
- 10.6.183 showed NOTHING in game (user screenshot 2026-11-16): its site 0x140353d01 is only reached after an animation step
  (bl set); every other frame jumps to 0x140353d09, so the view never changed. Engine 10.6.184 (BUILT; self test core fan
  characters only, fighters 0 failed): hook at 0x140353d09 (getter call + compare + update, 16 bytes, always resumes at
  0x140353d38), count capped at 10 (circle slots r14 + (0x38 + slot + player*0x10) * 0x18). Each count step plays effect
  0xB6/0xB5 at sub_1403527f0's slot position: no Energy Generator test seen in that path.
  10.6.184 INSTALLED 2026-11-16 (user "Install it"; core 7f3a7bd7, fighters e62eeb45, pins OK). Waiting on the user's look.
  CONFIRMED IN GAME 2026-11-16 (user: "Yes, they show"): gauge circles on the Gauge Zone crest.
- 2026-11-16 World lock audit (nothing built): Flag allowances = their World or <Generic>; Dragon Ein also any race with
  "Dragon", Parade of Hundred Demons also race "Hundred Demons". <Dragon Ein> is missing from import_super.BF_SET_WORLD (add
  it). No nation-19 card lacks a World tag. Super deck pool (output/vgsim/dz_tb_buddyfight_vgsim/decks.json): 11 of 61 decks hold
  off-World cards (5 Kyoya Dragon Ein decks 1-4 cards: 11017 / 11033 / 11059 / 11060 / 11091 / 11096 / 11219; Gao / Magoroku
  gb2-* decks 6-11 cards) -> those cards would be dead with the lock: needs the user's call. Design: bf_world_blocked(card)
  (Flag in VC / order zone 0x11) in bf_play_blocked (orders), ride_hook, and a mid hook at 0x14011cf65 in query_flag_checks
  (status-59 test, resume 0x14011daca = refuse) for normal calls.
- 2026-11-16 user: "none of the jackknife cards are working right" (after 10.6.184). Engine log of that game: Dispersal's
  Call Cost paid + 641 put Jackknife Dragon in its Buddy Soul, Baby called from drop, Gift choice ran, 920/921 Arms events
  for 11014's link. Asked the user what exactly went wrong.
- 2026-11-16 user: Jackknife Dragon ACT (005 #1) and Jackknife Gift (025 #0) wrong.
  - 005 #1: the call went to any circle; fix HAND_FIXES place 8 (= "the RC this unit is on", retail DZ-BT09/033 Corleanis);
    vgsim free_circles place 8 + test JackknifeOnTop. Mod 1.0.8 REBUILT (overlay_build + pack_step + merge_shared).
  - 025 #0 (and 084 #0, likely all 19 Buddyfight "choose one" rows): the game builds NO buttons (log "flag 1: 0 -> 0"; a
    working retail choice shows "0 -> 2"). Ruled out: row present in the served fight_ability_select.tbb (card 11035, ab 0,
    step 0, labels 3430/3431 present), lookup = linear scan (row order irrelevant), card id only strips bit 31, no
    "no choice row" fallback line. Left: vf37's entry gate 0x1400ac060 (ability handle +8 in the 512-slot pool,
    sub_1402f3550) or a silent miss. Engine 10.6.185 (BUILT, self test clean) logs the gate result + any mod-card lookup miss.
    vgsim's choice passes (it does not model the button builder) -> after the cause is known add a vgsim check.
  - Checks after the rebuild: refs OK, oracle clean (084), suite 685 OK, fights 0 crashes / 84.0.
- 2026-11-16 user: the crest circles stop at 10 ("you can in theory just dump your entire deck in the gauge"; under the Flag
  only as a last resort). Engine 10.6.185 adds: field_unit_badges' card_gauges call (0x1403441e9) is asked about the
  Buddyfighter's Gauge Zone crest when the card is a <Flag> (import_super BF_SET_FLAG = 37, the 11 Flags) -> the Flag's
  gauge badge (the icon from before 10.6.181) shows the exact count (list up to 50). Gauges stay linked to the crest. Mid hook
  0x1403441d5 (17 bytes: lea r9 / xor r8 / mov rdx), resume 0x1403441e6. Crest circles (10.6.184) kept. Self test clean.
  10.6.185 + mod 1.0.8 (005 place 8) INSTALLED 2026-11-16 (user "Install it"; core ec8f0382, fighters 1b1474de, pins OK). Waiting: Flag badge look + a Jackknife Gift game log.
- 2026-11-16 user screenshot: deck editor "The ride deck has too many cards (up to 4)" with Flag + G1-G3 + Buddy Monster. The
  deck checker deckcheck_error 0x140051ca0(deck, check) falls through checks from `check` on (0x1D none); its only caller is
  DeckCheckMgr vf28 0x140052ec0 (per saved deck, codes block the deck). Error 2/3 = ride deck count (deck +0xA0 +0x10) <4 / >4
  (5 only with deck info +0x150 and +0xD8 == 1, a format option). Engine 10.6.186 (BUILT, self test clean) wraps it: error 3
  with exactly five ride-deck cards (list deck +0x28) including a <Flag> (set 37) -> the checks from 4 on.
  10.6.186 INSTALLED 2026-11-16 (user "Install it"; core f54c59e6, fighters b46d17de, pins OK).
- 2026-11-17 user (engine 10.6.189 installed by the donor session): (a) trigger orders give their effect, never +10000:
  master +0x44 trigger power was 0 on all 52 Buddyfight trigger orders (retail triggers 10000). FIX: modtool RAW_STATS
  'trigger_power' (0x44, 'I'); import_super stats "trigger_power" = theirs or 10000 for trigger 1-4; vgsim carddb
  trigger_kind also for a normal order (type 4) with a trigger icon (the game checks it as a trigger); test TriggerOrderPower.
  Mod 1.0.8 rebuilt + pack_step + merge_shared; refs OK, oracle clean (084), suite 690 OK, fights 0 crashes / 73.1 (was 84:
  trigger orders are now triggers in vgsim too).
  (b) Impact orders' {Hand} end-of-turn AUTO never started (no log line). RE: event_core_walk 0x140313200 walks hand (place 9)
  too; 0x140313a80 has a repeat guard for events 35/45/70 only. Engine 10.6.190 logs event 70 reaching the trigger loop of
  the Final Phase cards (bf_diag_final): no line = refused before the loop (activity check vf+0x10 / the guard).
  (c) ALL mod choices: 10.6.185 log = pool gate 1 but lookup MISS for mod cards 8828 / 13199 / 11035 (rows at index >= 138 of
  the served 392-row table; the archive table has 138), retail rows (< 138) found. Not a bundle table, served override
  confirmed. 10.6.190 logs the per-language row counts (ctl +0xCC + k*0x28) and whether label 151 has text.
  Engine 10.6.190 BUILT (self test clean), not installed.
  10.6.190 + mod 1.0.8 (trigger power) INSTALLED 2026-11-17 (user "Install it"; core b79ef0f4, fighters f40ab809, pins OK). Waiting on a test game log.
- 2026-11-17 user: ride deck of five still "too many" on 10.6.190 (hook "Flag ride deck of five on" in the log; every caller
  of deckcheck_error goes through it, no other copy of the ride-count test in the exe) -> bf_ride5_ok's reading is wrong for
  that deck. Engine 10.6.191 (BUILT, self test clean) logs check / info +0x10 / list +0x28 count + ids / +0x150 / +0xD8 when it
  still returns 3. Self-test runner: %TEMP%\bf_selftest is gone; use output/engines/engine_10_6_189/selftest.exe.
  10.6.191 INSTALLED 2026-11-17 (core 4f74922e, fighters ba36e91b, pins OK). Waiting: editor save log line 'ride deck too many'.
- 2026-11-17 10.6.191 log: NO "ride deck too many" line while the deck list said "Cannot Use" -> the codes come from the deck
  EDITOR: deckedit_problem_code 0x140362750(editor, first) (twin of deckcheck_error; ride count editor +0xC588, saved to the
  record +0x210 codes[30]). sealed.c already detours it; its plain-editor path now calls buddyfight.c bf_edit_codes (error 3 +
  exactly five with a <Flag> -> from 4 on). Editor ride list: count +0xC174, 16-byte entries at +0xC180 (+4 group index, -1
  empty), groups 12 bytes at +0xC0B0 (+0 card id). Engine 10.6.192 BUILT (self test clean incl. the editor reader), NOT
  installed (game running). The user must open the deck and SAVE again after install (the old codes are stored with it).
  10.6.192 INSTALLED 2026-11-17 (core b2ca70eb, fighters b4b4fd02, pins OK). User must re-save the deck in the editor.
- 2026-11-17 STOPPED (2 failed install cycles on the ride deck of five: 10.6.186 checker, 10.6.192 editor): user re-saved,
  still "too many". Log: "sealed: editor problem list" hook + "Flag ride deck of five" installed; a standard editor is not
  g_ex_edit, so bf_edit_codes runs -> bf_ride5_ed_ok's reading is unproven (editor +0xC588 count / +0xC174 / +0xC180 /
  +0xC0B0 taken from case 18 of deckedit_problem_code, never checked against a live editor). NEXT (needs the user's OK): a
  log line in bf_edit_codes when it returns 3 (c, +0xC588, +0xC174, each entry's +4 and group id), one save in the editor;
  or read the editor in Unicorn (vgsim oracle) instead of another install.
  10.6.193 (editor ride deck diagnostic: 'editor ride deck too many' + 'editor list' lines) INSTALLED 2026-11-17 (user "Logging build"; core 24db21fa, pins OK). Waiting for one editor Save.
- 2026-11-17 10.6.193 log after the user's editor Save: NO "editor ride deck too many" / "ride deck too many" line, no fault.
  So neither deckedit_problem_code (via sealed.c -> bf_edit_codes) nor deckcheck_error returned 3 during that session.
  Likely: the editor recomputes its codes (sub_140369cd0 loop, +0xC8D0) only when the deck changes, and a plain Save copies
  the OLD stored codes (deckcustom_to_record) -> asked the user to remove + re-add one card, then Save. Not yet confirmed.
  CONFIRMED IN GAME 2026-11-17 (user: "Now it works"): a 5-card ride deck with a Flag is usable after removing + re-adding a card and saving. The editor recomputes its codes only when the deck changes; a plain Save keeps the stored codes. Testers with an old blocked deck: change any card, then Save.
- 2026-11-17 CHOICE CAUSE FOUND (10.6.193 log): the fight's choice table had 138 rows (the archive's) and label 151 was empty:
  fight_loader hands fight_ability_select.tbb / .mbb to the table loader 0x1402bbc50, which reads MOUNTED ARCHIVES only (as
  fight_token_card.tbb, fixed 2026-10-29 by fight_tables.c) -> every mod "choose one" on the ModLoader install had no row and
  no labels (the author's install patches the archive, so theirs work). FIX: build_presets.py puts the preset's choice table
  + labels (jp + en, en copied to zhch/zhtw) as table/fight/fight_ability_select_mod.tbb/.mbb into runtime/tokens/assets.lpkg
  and writes runtime/choice_tables.txt; engine 10.6.194 fight_tables.c redirects both paths while the marker exists.
  Scratch preset build checked: 392 rows with 11035, label 3430 in all languages. Engine 10.6.194 BUILT (self test clean),
  NOT installed (game running). Install = install_engines + quick_install --changed shared (rebuilds the presets).
  10.6.194 INSTALLED 2026-11-17 (core 01d86963, pins OK, live runtime/choice_tables.txt present). Not yet seen in game.
