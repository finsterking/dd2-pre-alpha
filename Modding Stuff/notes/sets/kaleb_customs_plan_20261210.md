# Kaleb's Customs pack: plan (2026-12-10)

User 2026-12-10: make the user's friend Kaleb his own add-on pack for his custom cards, like our custom fighters. It must not
change the author's code: it is an extension. User's choice: **it sits on top of the tester pack** (needs it installed).

Cards: `Modding Stuff/references/kaleb_customs_20261210/cards.md` (all 40 cards + the Point Counter marker, word for word).
Source (read-only): `B:\Cardfight Vanguard\Hd Cardfight logos\Cards\Kaleb's Customs\Starter Deck\`.

- GS-TD01 "The Wings That Guide Home": Tetsugai, every card has TWO clans (Tetsugai + Gold Paladin / Kagero / Dark Irregulars /
  Nova Grappler). 12 units, 4 triggers, Stride G unit, X-Access G unit, G guardian, G Order.
- GS-TD02 "Fist Of A Man's Truth": Nova Grappler only, built on Point Counters. Same shape as TD01 + marker card GS-MK/002EN.

## Where it lives

- A private DLC piece like the RP fighters: `data/addon/dlc_kaleb/` (dlc.json with `needs_addon`), its own zip, its own line in
  tester_switches.pyw. Off or missing = the game plays as before (DLC style, [[feedback-release-pipeline]]).
- Engine parts: our own files (`kaleb_*.c`) in the tester add-on engine (OUR_FILES in tools/addon/make_addon_engine.py), each
  acting only on Kaleb's card ids. The author's files are used as they are; only the usual one-line wiring hunks.
- Never in an author PR unless the user says so (private, like the RP fighters).
- Order: I:\Dear Days 2 Author first, then Kaleb's copy.
- Every engine piece goes into vgsim first, with a test ([[feedback-keep-improving-vgsim]]); no game launches for tests.

## New mechanics -> engine pieces

| # | Piece | Cards | What we already have |
|---|---|---|---|
| A | Tetsugai clan (new clan, filter button, icon) | all TD01 | Touken Ranbu / Cray Elemental clan buttons (cardfilter.c) |
| B | Second clan on one card: deck rules, «Tetsugai» checks, "different clans" counts, Forerunner "same clan" | all TD01; counts on 001 005 010 017 020 | exe has first + second NATION on the card master (+0x1C / +0x20, his iconext.c); clan formats are his clanfmt.c. Size unknown |
| C | Point keeper + Point Counters (order zone card, max 5, +1 on hit, all gone at end of your turn, spend as cost) | TD02 001-011, 017, 019, 020 (14 cards) | his Energy Generator (dzbt10_e3.c / dzbt11_e2.c) = counters on an order-zone card; markers (his markers.c). Model ours on these, don't touch his |
| D | X-Access: in the Stride step pick ONE of Stride or X-Access; discard 1, call to a front RC from face down (stays in the G zone if both front RC are locked); back to the G zone face up at end of turn or when it leaves | TD01/018, TD02/018 | our gc1_live.c / gunits.c (Zeroth Dragons called to RC, G units going home face up) |
| E | "when your G unit is placed on your circles during your Stride Step" (includes X-Access) | TD01/001, TD02/001 | Stride events in gunits.c |
| F | Generation Break also counts G units on your RC: ONLY Kaleb's X-Access units, so other G cards play as before | all GB cards in both decks | our GB condition 1095 ([[gb-cond-1095]]) |
| G | G Orders: order cards in the G zone, play one per turn from face down at its own timing, then to the drop zone; into deck = back to G zone face up | TD01/020 (main phase), TD02/020 (opponent's turn, when their sentinel is placed on GC) | NOTHING found: the G zone only takes type 22. Size unknown |

Already in the game (D-era engine): order zone, Restraint (TD02/009), sentinel "cannot be hit", G guardians, Stride with heart.
Still to look up with modtool search-text: TD02/005 "opponent must call two or more guardians at the same time", TD01/011
grade 1 gaining Intercept.

## Order of work

1. Ids, codes, card data + art for all 40 cards through run_set into a test mod (cards whose abilities need B/C/D/G wait for them).
2. A + B (Tetsugai, dual clan): unblocks the whole TD01 deck.
3. C (point counters): unblocks TD02.
4. D + E + F (X-Access).
5. G (G Orders).
6. Shop decks / recipes, DLC zip + switch, install on I:, then Kaleb's zip.
7. Optional, only if asked: CPU decks + AI for the two decks, Kaleb as a fighter.

## Step 1 DONE (2026-12-10): test builds, not installed

- Sets: `sets/kaleb_gstd01_wings_that_guide_home`, `sets/kaleb_gstd02_fist_of_a_mans_truth` (from new_g_set.py; folders kept out
  of `sets/g_*` so G-era tools don't pick them up; run_set.json `"g_test": true`). Mods `kaleb_gstd01` / `kaleb_gstd02` 0.1.0 in
  `output/test_mods` (19 cards each, 0.1.1). Ids GS-TD01/NNN = 27900+N, GS-TD02/NNN = 27920+N (27901-27940; 27941-27960 free
  for the marker / SPs; g_ids_free.py: free). This is the END of OUR planned D block (27000-27999), not a gap we offered the
  author (0.1.0 used 29501-29540, inside the 28000-29900 we told him was free: moved). D's own sets must stop at 27900.
- Records + faces: `tools/kaleb/make_records.py` (Kaleb's wording in game markup, spelling fixes, a few unclear lines reworded:
  see the questions below; JP text = the English;
  faces = his images at 350x510). Build: `tools/kaleb/build_set.ps1 -Set FOLDER -Version V` (heavy lane, log in output/kaleb/logs).
- Copied-script changes: make_specs skips "G Order" (no spec until piece G); hand_encodings `_g_units()` skips "[X-Access]" (no
  Stride row); `super_hand.json` = {} (no Super import).
- Real rows (14): both sentinels (Sentinel, any-card perfect guard BT02/019#1 without clan filters, placed on VC draw BT03/026#1
  step 0), both heal texts, both G guardian calls (super:31157#0 as G-BT07/011), both Strides, TD01/004 Forerunner, TD02/009
  Restraint. Everything else = text-only rows, listed with their piece in `notes/sets/kaleb_parked_abilities.json`
  (`tools/kaleb/parked.py` writes and checks it): B 11, C 17, D 4, E 2, N 5, H 7 (H = no new piece, encode later).
- Built and reference-checked only: no row has been RUN yet. First vgsim pass: force the six rows that differ from their source
  or sit on a new card (both 012 perfect guards + VC draws, both 019 G guardian calls).
- Checks: check_refs OK, 0 visual findings; describe's text-vs-row findings are the parked paragraphs plus the Stride / G
  guardian reminder lines (same as other G sets). No vgsim fights yet (no deck lists).
- Not done: Rank Fight ban for custom cards is in the AUTHOR's exfmt.c by id list; Kaleb's 29501-29540 are not in it (decide at
  the DLC step). The marker card GS-MK/001-002 not built (comes with piece C).

## Step 2 DONE (2026-12-10): Tetsugai + "different clan", test engine only

- Tetsugai = clan **28** (27 = our Touken Ranbu; no filter tile, tiles stop at 25). Cards keep their PRINTED clan (nation,
  emblem, One Clan unchanged); `engine/src/kaleb_clan.c` hooks card_clan_list 0x140126490 and adds 28 as the 2nd entry for
  ids 27901-27920 (TD01), so clan filter 16 / same-clan checks see it in every zone. shortcut: a TD01 card that also has a 209
  "is also" status keeps the game's list.
- Filter **931** = "printed clan is not V" (Kaleb's "a different clan than this unit", V = the card's own printed clan),
  same three paths as 909 (trigger records, select / condition pairs, live card). Actions 931-939 are a different number space.
- Wiring: `make_addon_engine.kaleb_files` runs ONLY when `VGDD2_ADDON_KALEB=1` (set by `tools/kaleb/build_engine.ps1`); a normal
  tester / Tristen build leaves kaleb_clan.c out. Test engine `output/addon/engine_kaleb_test` (10.6.349+vt145, tester
  profile, DZ-BT13.5.3): self test 0 failed, 6 kaleb checks ok. NOT installed.
- vgsim: engine.py `extra_clans` (KALEB_CLAN_MARK), interp.filter_ok 931 (KALEB_931_MARK);
  `tools/vgsim/tests/test_kaleb_tetsugai_20261210.py` 11 tests OK: zones, 931, 010 Ino +2000 with GP + Kagero units and
  fires on event 129 from the back row only, 005 Arms fires on a call AND a ride, +5000 only under a non-Kagero vanguard, nothing
  on the opponent's turn, 003 real attack +2000 then soul, 003 on VC calls as REST.
- Engine checks are self tests + static checks (criteval value = crit[2] and card_clan_of(card+0x18), both as lbt02_e5's filter
  170); not run in the game. A build WITHOUT VGDD2_ADDON_KALEB was not test-built.
- TD01 0.1.4 (output/test_mods): 14 hand rows, 17 text-only. Now encoded: 002#1, 003#0 (+ HIDDEN DZ-BT04/081#2 = to soul at end
  of battle), 003#1, 004#0 (reminder), 005#1 (two OR triggers, events 1 VC / 2 RC: 0.1.3 had
  only event 1 = VC), 010#0 (action 918 x filter 931), 011#0. One new UNSEEN shape: condition kind 5
  on the VC with filter 931 (expected: our number).
- Still parked B (3): 001#0 and 017#1 need a "distinct printed clans" count / condition (new kaleb_clan.c number); 017#2 needs a
  granted CONT until end of turn (filters 16=28 + 931=17 are ready).

## Step 3 DONE (2026-12-10, TD02 0.1.10): Point Counters (test engine only)

- Design: no retail unit keeps live abilities in the order zone (units only sit there: D-BT08/044's action 84), so the
  keeper's rules are the engine's, not rows. `engine/src/kaleb_points.c`: keeper = a GS-TD02/004 (27924) in your order
  zone (zone list ePosition 17, layout checked as collab_lb.c); count per player 0-5 kept by the DLL (shortcut: reset when
  the FightMgr changes or the turn number goes back; replays re-run the fight, as D-Legion's records); event 24 (your
  unit's attack hits) +1, event 70 (your end of turn) -> 0. Condition 2790 (count <cmp> N), actions 2790 put one / 2791
  remove one, numbers 2795 / 2796 / 2797 = 1000 / 2000 / 3000 x count. Ids 2790-2799 checked free (engine src, vgsim,
  author package). Not shown on screen (the count is not on a card).
- (Correction to the piece table: dzbt10_e3.c / dzbt11_e2.c are NOT counter code; the models used are markers.c and
  collab_lb.c.)
- Wiring in kaleb_files (VGDD2_ADDON_KALEB only): fire_hook / resolve_hook / extra_condition / eff_hook lines. A line
  for an anchor whose body is on the next line goes BEFORE it (first build put it after: 161 self-test failures).
  fire's 3rd argument is a RECORD: the hit owner is LIVE(rec)+0xC (first version read the record: fixed + checked).
  Test engine: self test 0 failed, 15 kaleb checks ok (incl. condition / effect / number through the author's hooks).
  NOT installed; nothing has run in the game.
- vgsim: engine.py kaleb_keeper / kaleb_points / kaleb_add_points + fire 24 / 70, interp condition / actions / numbers
  279x (KALEB_POINTS_MARK). `tools/vgsim/tests/test_kaleb_points_20261210.py` 11 tests OK (004 to the order zone on a grade 1
  ride, not on a grade 2; cap 5, opponent's hits / end of turn, no keeper; 011 in a real boosted battle; 002 on a real
  vanguard attack only with GB1; 001 on a real VC attack pays CB1 + discard; 001 +9000 at 2 -> 3 points). Point
  actions target 1 (you, as draw / SC). 004's soul -> order zone move by action 84 is vgsim-only evidence (D-BT08/044
  moves from the drop).
- TD02 0.1.4 (output/test_mods; 15 hand rows, 14 text-only, all checks clean) encoded: 001#1, 002#1, 003#1, 004#0 (+ #1-#3 engine-rule rows), 011#0. The exe condition check caught 011's
  "vanguard grade 3+" on zone 0x20001 (the exe never reads the grade there; 0x20009 does): vgsim read it anyway (gap).
- Rest of step 3 (2026-12-10, TD02 0.1.5): action 2792 = CONT stat + amount2 per Point Counter (the path of gc1.c's 918
  CONT: status_of_effect + dzbt11_e4.c's per-x chain; vgsim engine._apply_cont_body) for 001#0 (GB2, your turn, front row
  +2000 each). Name parts 535 "Death Army" / 566 "God Hand" (g_new_parts.py gave 536 = the AUTHOR's Aizawa Ema; 539 = our PART_REMAP
  521 target: moved to 566, the first id free of his, ours and the remaps; the clash test watches it). Encoded: 001#0, 002#0 (God Hand, was N),
  006#0, 007#0 (gc1.c condition 1077 "did not hit"), 008#0, 009#1, 010#0, 017#1 (gc1.c filter 912 = {REST}), 019#1.
  APPROX: 006 "if this unit is on VC" = your vanguard has its name; 008's CB1 always paid (the main-phase waiver is
  dropped); 010's "remove a Point Counter" is a condition + effect, not a cost.
- vgsim fix found on the way: action 29 (call as {REST}) ignored the circle its mode-2 select chose (place 7 = back row):
  now uses it, as action 4 (also DZ-BT05/022#0). interp suite: 226 OK + the old Coverage failure (1156 retail codes
  without a test, unchanged).
- Test engine after 2792: 18 kaleb checks ok (incl. 2792 through status_of_effect). The LAST builds (11:4x) show 67
  non-Kaleb failures in BOTH the Kaleb and the -NoKaleb build (engine_kaleb_off_test: 0 kaleb lines): VGDD2.exe was
  running from the play folder and the self test loads that exe. Re-run build_engine.ps1 with the game closed
  (11:36 build, game not running: 0 failed). TD02 0.1.5: hand 21 (approx 3), text-only 5, check_refs OK,
  exe checks clean (10 conditions, the Death Army trigger filter on event 114 read as written).
- TD02 0.1.8 (final today): 017 counts the rested front row before its stand (first version stood the attacker
  first: one point short); 010 flags 0x10000 (asks "use it?"). vgsim 32 Kaleb tests OK (007 real missed attack,
  017 real rear-guard attack, 019 on event 6 = what action 299 fires, 008 real call). Full vgsim suite: 1351 tests,
  16 failures: 1 mine (part 536, fixed), 15 older (9 checked by reverting the action 29 change: same failures;
  4 engine parity on addon_vt54/56; Coverage; speed.c action 1000 in his tbp_e1.c block).
- check_name_parts: flags the Death Army / God Hand cards "no Japanese name": by design their JP name IS the English
  one, so the game's plain compare should find the English part (header maps it to the same text). Not seen in game.
  At install (step 6) the two parts go into the engine's name_part_mod_jp.h (now only in the private test header).
- Numbers 2795-2797 as power amounts: proven at the number hook only (no shipped row uses an 18xx/19xx amount).
- 005 DONE (TD02 0.1.10): no engine piece needed. The game has it: action 46 = player status 22 GuardianCallLowerLimit
  ("calls from hand to GC must be N or more at once"), target 0x26000e = your opponent, amount 2, duration 2 (end of that
  battle): D-BT01/074, D-BT02/051 / 072 / 082 (my first text search missed their wording "would call cards from hand").
  vgsim already models it (Game.guard_min). Its "+3000 each instead on VC" and 006's "if on VC" use your vanguard's
  NAME (filter 1 / 3): APPROX, wrong only when another copy is your vanguard (zone 0x20006 was tried: vgsim counts the
  vanguard itself and no retail row uses it). TD02 0.1.10: hand 21, approx 4, text-only 4; exe checks clean; vgsim 35
  Kaleb tests OK. No piece C row is parked any more.

## Step 4 (2026-12-10): X-Access + piece E done, test engine only

- Correction to the piece table: nothing in our engine called a G unit to RC before (the Zeroth Dragons are an Ultimate
  Stride onto VC). What exists: the exe's card_valid_in_zone 0x1401181e0 sends a G unit (kind 4) that leaves a circle home
  (the G zone) face up = X-Access's "when this unit leaves the field".
- `engine/src/kaleb_xaccess.c`: the X-Access paragraph is a kind-8 row (DZ-BT06/005#0 with [discard 1], costs_count 1: the
  AUTHOR's base row carries his Heartblaze marker + 2 parts) so FightStrideStep 0x1400de080 offers it with the Stride units
  and pays its cost (state 4). gunits.c's gunit_step_hook calls kaleb_xaccess_step: pending state 5 with 27918 / 27938 picked
  (+0x1A0) -> state 6 (no FightActStride: no VC, heart, 186 / 300, history 69), card_set_face_up 0x1401196e0, event 2798 to
  the card (fresh record). Hidden row #2 (event 2798, no circle = heard in the G zone): call this card to a front row RC
  (place 38, gc1.c: open or not) + action 65 -> row #3 (end of turn, event 35: action 1946 into the G zone face up).
  Event 2799 = "your G unit is placed on your circles during your Stride Step": fire_hook re-fires 186 (same record: the heart
  hears it as it hears 186, the Chronojet proof) and an X-Access card's 2 (placed on RC), only at game+0x33E0 == 3.
- Rows: GS-TD01/018 #0 / GS-TD02/018 #0 (X-Access) + hidden #2 / #3; GS-TD01/001 #1 and GS-TD02/001 #2 (event 1 scope 1 OR
  2799). TD01 0.1.6, TD02 0.1.12. Test engine (game closed): self test 0 failed, 23 kaleb checks. vgsim: 6 X-Access tests
  (offered in the Stride step, front row, face up, discard, Stride used up, no 186, 2799 heard by TD02/001, home face up on
  leaving, a Stride fires 2799 too, no piece = plain Stride).
- G zone card to RC: CONFIRMED by the user (G-BT10/008 #1 Yasuie Gouma, a Super row, calls face-up G zone cards to RC in
  game: select zone 0x470002 + action 4). Row #2 now uses that shape on its own card id (XA_CID), place 38, chooser 256
  (TD01 0.1.7, TD02 0.1.13; 41 Kaleb vgsim tests OK). Still not seen in game: the heart hearing 2799. shortcut: X-Access turns the card face up
  before its call (both front RCs locked -> it stays in the G zone face up); gc1.c's bind / out-of-game detours may keep a
  bound / removed X-Access unit away from home.
- Still parked D: both 018 #1 ("during your vanguard's first battle this turn, one of your vanguards gets +5000 / Triple
  Drive"). Piece F (GB counts X-Access units on RC) and "called over a rear-guard" (place 38 allows it) are NOT confirmed by
  Kaleb: ask.

## Install on I: (user 2026-12-10 "Install on I:")

- Piece F (Kaleb: "yes they do"): X-Access units on RC count for Generation Break: kaleb_xaccess_gb (RC field positions 2-6,
  field_count 0x140133f30 / field_rec 0x140133de0) added to gc1.c's gc1_gb_hook "extra" (the game's count 0x140169670);
  vgsim engine.generation_break (KALEB_XACCESS_GB_MARK). The X-Access keyword logo (user picture,
  sets/kaleb_gstd01_wings_that_guide_home/icons/x_access.png) = our badge 64 "X-Access" + BADGE_WORDS "[X-Access]", added by
  make_tester_addon only with VGDD2_ADDON_KALEB=1 (shipped after the author's badges, by name).
- Route: 1.8.53-T rebuilt with VGDD2_ADDON_KALEB=1 (it is Tristen-only, never handed out). Drift check first: the Tristen
  engine built WITHOUT Kaleb from today's sources = I:'s dinput8.dll byte for byte (A0706A5C...). With Kaleb:
  engine_kaleb_tristen (self test 0 failed, 24 kaleb checks) copied over output/addon/engine_vt144 (old one kept as
  engine_vt144_nokaleb_20261210). make_tester_addon: Kaleb's two sets appended after SETS, TRISTEN_ONLY, gate_kaleb (no
  pack without the Kaleb engine). Scripts: tools/kaleb/build_tristen_engine.ps1, pack_kaleb_1_8_53_T.ps1, then the usual
  install_i_1_8_53_T_on_13_5_3.ps1 (with its mirror backup). Rows on I:'s base (tools/kaleb/compare_rows_author.py): 61 the
  same; the two 017 Stride rows carry the author's Heartblaze marker (as every G unit on I:); 2 super: G guardian rows.
- A later 1.8.53-T rebuild WITHOUT VGDD2_ADDON_KALEB drops Kaleb's sets and engine pieces together (DLC style).
- Rank Fight ban list (the author's exfmt.c by id) does not list 27901-27940.

## Questions for Kaleb

- Deck lists: how many copies of each card (no counts are printed; needed for the shop decks).
  ANSWER (user 2026-12-10): the SDs are made like G-era start (trial) decks: copy counts follow a retail G-TD's shape.
- G Orders: do they start face down in the G zone, and do they count toward the 16-card G zone?
  ANSWER (Kaleb via user 2026-12-10): yes, they start face down and count toward the 16. They are NOT units: a G Order
  flipped face up does NOT count toward Generation Break (piece F / G: GB counts face-up G UNITS only).
- X-Access: does it use up the Stride for the turn (paste says "Stride or X-access")? Can it be called over a rear-guard?
  ANSWER (Kaleb via user 2026-12-10): yes, X-Access uses up the Stride for the turn and vice versa: ONE G unit with
  power per Stride step. (Calling over a rear-guard: not answered yet.)
  RULE (user 2026-12-10): X-Access is NOT a Stride. It must not fire "when your G unit Strides" (event 186) or any
  other Stride trigger; that is why Kaleb's grade 3s say "when your G unit is placed on your circles during your Stride
  Step" (piece E): that new event = a Stride OR an X-Access placement; the old Stride events stay Stride-only.
- Point keeper (TD02/004): in G-era play there is no order zone; fine to use the game's D-era order zone?
  ANSWER (user 2026-12-10): yes, the points can use the D zone. Kaleb 2026-12-10: the order zone is introduced by this
  deck; the Nova Grappler starter goes to the order zone when rode upon (= what step 3 built).
- Dual clan: can a Tetsugai deck mix all four second clans? Can a Gold Paladin deck use only the Tetsugai + Gold Paladin cards?
  ANSWER (Kaleb via user 2026-12-10): full clans. A deck whose chosen clan is Tetsugai may play ANY Tetsugai card (all
  second clans mixed: their gimmick); each card may also go in a deck of its second clan (Sora = Tetsugai + Gold
  Paladin: in a Tetsugai deck or a Gold Paladin deck). TODO: One Clan deck checks (the author's clanfmt.c counts the
  printed clan only) need our own 'Tetsugai counts as the deck clan' piece; game play already sees both clans.
- Lines I reworded (check the meaning): TD01/006 "for each card with "Sora" in its card name with a different card name in your
  soul"; TD01/011 "If a trigger unit or a card with "Sora" in its card name was put into your soul by Soul Charge"; the G guardian
  cost written as "[Choose a card with HEAL from your hand, and discard it]"; the 017 / 018 cost "[CB1 & Choose a face down card
  from your G zone, and turn it face up]".

## Shop decks + fresh install on I: (2026-12-10 evening, session started from local_45a5a5de)

- Deck lists = Kaleb's print-outs (`C:\Users\finst\Downloads\TD01 Print Out.docx` / `TD02 Print Out.docx`; image count = copies:
  TD01 58 = 50 + 8 G zone, TD02 63 = 50 + 8 G zone + 5 Point Counter markers; multisets match the hand-off's decode).
  Each list: 50 main + 6 G units (017 / 018 / 019 x2); G Order 020 x2 and TD02's 5 markers left out until built.
  Pack: GS-TD01 shop index 160 / recipe 206 (Gold Paladin), GS-TD02 161 / 207 (Nova Grappler), 56 cards, first vanguard 004,
  box art webp; 38 Kaleb cards (020 has no spec). Pack 17:21: GATES OK, EOT/GB GATE OK (`output/job_logs/kaleb-pack_*.log`).
- **Install mode gate**: any new card id makes addon_install.install_mode pick FRESH (the author's full rebuild);
  install_i_1_8_53_T_on_13_5_3.ps1 then stops with exit 4 ("tell the user first") unless `-AllowFresh`. The first Kaleb install
  (16:54) stopped there with nothing installed. Measured fresh install on I: 2026-12-07: 908 s (1297 s total), not the 4 h the
  gate's text says; the card checks before it took ~41 min this time (17:28-18:09). User: "Not now" while it sounded like 4 h, then "yes do the fresh
  install" once told the timing (they note the author's 13.5.2 "Even Faster install").
- Install: `install_i_1_8_53_T_on_13_5_3.ps1 -NoBackup -AllowFresh` via run_logged (label kaleb-install), started 17:23.
  **DONE: GAME READY 18:33** (rc 0; the author's installer 18:09:40-18:33 = ~23 min fresh, 8989 cards). I:\Dear Days 2 Author\dinput8.dll
  = E70FC431 (Kaleb Tristen engine); shop deck rows GS-TD01 64 / GS-TD02 65. unlock_all.py 18:33: 41 cards added (all 38 Kaleb ids,
  4 copies each, checked in SV_000.dat), save backup output/save_backups/unlock_all_20261210_183325.
  Checked by the tools only: no Kaleb engine piece has been seen in a game yet.
- Rollback = `I:\DD2 Author backup (before last install)` (made 15:58 before Kaleb; 72.1 GB; dinput8 A0706A5C = the pre-Kaleb
  engine). Restore it to undo Kaleb on I:.

## User report 2026-12-10 ~18:45: "cards are not working right" (fix plan)

User played GS-TD01 on I: (vgdd2_battlelog.txt 18:44, no crash; vgdd2_freeze.log 18:40 = "a long wait, not a hang"):
- **Forerunner dead for a different printed clan**: rode 010 Ino (Nova Grappler + Tetsugai) over the starter 004 (Gold Paladin +
  Tetsugai): no event 330 call. 004#1 is the plain retail row BT09/028#0 (event 330, no filter): the exe decides "same clan"
  when it fires 330, not through card_clan_list (kaleb_clan.c's hook). Engine fix.
- **No "Sora" name part**: no TD01 spec has name_parts; every 'card with "Sora" in its card name' paragraph is still parked (N).
  Free part id: **567** (free in the author's specs, every mod.json of ours and the PART_REMAP targets; nothing else named Sora).
- The hand-off's "text-only" list was INCOMPLETE. Source of truth = notes/sets/kaleb_parked_abilities.json (17 parked + 2 not built):
  N: TD01 002#0, 006#0, 008#0, 011#1. H (existing rows): TD01 004#2, 005#0, 007#0, 007#1, 008#1, 009#0, 019#1; TD02 003#0.
  B (engine): TD01 001#0, 017#1, 017#2. D: TD01 018#1, TD02 018#1 (Triple Drive). G: TD01/020, TD02/020 (not built). Marker GS-MK/002.
Staging (by install cost): 1) data only, same ids (Sora part, N + H rows) -> in-place install; 2) engine pieces, same ids (B, D,
Forerunner); 3) new ids (G Orders, marker) -> one more FRESH install (~70 min, game closed). Every row gets a vgsim test first.
Kaleb's -K zip built 18:3x from the broken cards: do NOT send it; rebuild after the fixes.

### Fixed 2026-12-10 evening (stages 1 + 2; TD01 0.1.9, TD02 0.1.15; vgsim 61 Kaleb tests OK)

- Engine (kaleb_clan.c; Tristen test build: self test 0 failed, 34+ kaleb checks):
  - Forerunner: mid hook 0x14033B0C0 (right where the author's exfmt.c hook 0x14033B0AD resumes; always resumes: 0x14033B0EA fire
    330 / 0x14033B117 skip): two TD01 cards count as the same clan. vgsim engine.py KALEB_FORERUNNER_MARK.
  - Number 2794 = 2000 x different printed clans among your <<Tetsugai>> units (unit_at positions 1-6) -> 001 #0.
  - Soul log: action 2793 clears, event 427 (put into your soul by an effect, any phase; fired through fire_event_source, so
    fire_src_hook calls kaleb_soul_event; 281 is MAIN PHASE ONLY in the exe), condition 2793 = count+ logged cards whose clans
    (printed + Tetsugai) are not all the same -> 017 #1.
  - Filter 932 = the lowest power among its owner's rear-guards (ties pass; card_power) -> TD02/003 #0.
- Rows: 002#0 / 008#0 (part 567 + kind 5 / 6), 004#2 (action 180 + kind 124), 005#0 (5 stacked kind 43), 006#0 (4 stacked
  kind 72 + per-entry 254), 007#0/#1 (chooser 257 on rear-guards: composed), 008#1 (gc1.c 1077), 009#0, 011#1 (zone 0x350000 OR
  0x20004), 017#1 (2793), 017#2 (event 427 scope 2, filters 16/28 AND 931/17, grants D-BT04/010#0 as hidden kind 0), both
  018#1 (action 72 Triple Drive + 5000, APPROX: until end of turn instead of "the vanguard's first battle"), 019#1, TD02/003#0.
  Donor research: H:/claude/claude/s/305851631937/scratchpad/donor_rows.md (scratch; the facts are in hand_encodings.py notes).
- Gotchas: entries take RETAIL refs only ("super:" only in "from"); a granted row must be hidden kind 0; select call mode
  0x10002 (0x10001 = choose, nothing called); vgsim's deck top = the END of the list (deck.pop()).
- parked.py: PARKED empty, only the two G Orders not built.
- Kaleb's -K zip (19:08, I:\Dear Days 2 Author Package\Kaleb Pack) has the OLD cards: rebuild with tools/kaleb/pack_kaleb_K.ps1.

### G Orders: plan after the user's Daikaiser hint (2026-12-10 ~20:10)

- User: "daikaiser negate and retire from the gc": the AUTHOR's DZ-BT09/008 Super Dimensional Robo, Daikaiser (his spec, not the
  game archive, so find_text never shows it) grants "{AUTO}{{VC}}: At the beginning of your drive step, choose one of your
  opponent's guardians other than {i:24}, and retire it" = hidden row on event 476 (beginning of your drive step), select zone
  0x5f000e (opponent's GC) + filter 17 value 0x8005 (0x8000 = NOT, 5 = the Sentinel icon?: CHECK), and event 0x0102014D (333 +
  his trigger marker 0x102 = "by this unit's ability").
- TD02/020 Counter Sweep: no event for "your opponent's Sentinel is placed on GC" exists (retail or his), so: event 476 + a
  condition "your opponent's GC has a card with Sentinel" (filter 17 value 5) -> may [discard 1]: Point Counter +1, one unit
  +1000 per your {REST} unit. APPROX: drive-step timing, same battle.
- Both G Orders: a CONT on the G Order card with circle 24 (face down in the G zone works since GZ_DOWN_MARK, G-EB03/019
  Gaoield) + both vanguards grade 3+ -> grants the vanguard a hidden row (TD01/020: ACT main phase [REST a rear-guard &
  discard 1]: draw, then 3+ units with different clans -> STAND a rear-guard; TD02/020: the 476 AUTO). The row turns the G
  Order face up / sends it to the drop. New engine bits: a played face-up G Order must not count for GB (kaleb_xaccess_gb
  style), a condition "3+ different clans among ALL your units", maybe the G zone -> drop move. Cards 27920 / 27940 = new
  ids -> one more FRESH install (~70 min).

## Piece G DONE 2026-12-11: G Orders (TD01 0.1.10, TD02 0.1.16; Tristen engine built, NOT installed yet)

- Cards: make_specs maps "G Order" -> type 22 (a G zone card: the deck builder and G zone take it; no Stride / G guardian row,
  so neither list offers it; `_g_units` skips "[G Order]"). Shop decks: 020 x2 added (50 main + 8 G zone cards each).
- Engine (`engine/src/kaleb_clan.c`, wired in make_addon_engine.kaleb_files):
  - condition **2795** = a G Order is released for you: both vanguards grade 3+ (card_grade, as dl_fire_for_mate) AND you played
    no G Order this turn; action **2795** = you played one (each G Order row's first effect). Per player per turn in the DLL
    (reset when the FightMgr changes or the turn number goes back, as kaleb_points.c).
  - condition **2794** = `count`+ of your units (VC + RC) whose clans all differ, key = printed clan + Tetsugai (the soul log's key).
  - GB: gc1_gb_hook `extra -= kaleb_gorder_gb` = face-up 27920 / 27940 in that fighter's G zone (the game counts every face-up
    kind-4 card there). Sign checked in the self test.
- Rows: TD01/020 #0 text (the rules); #1 CONT circle 24 (face down in the G zone) + condition 2795 -> action 363 gives YOUR
  VANGUARD (0x20001) hidden ACT #2; #2 ACT VC [REST a rear-guard (DZ-BT02/122#0) & discard 1 & turn a face down Evocation Of
  Memories face up]: 2795, draw; step 1 condition 2794 count 3 -> STAND a rear-guard (BT01/008#1).
  TD02/020 #0 text; #1 AUTO circle 24 on event 476 (the G zone hears every event), may: conditions 2795 + opponent's GC
  (0x5f000e) has a card with filter 8 = keyword 1 (Sentinel, BT01/011#0; NOT Daikaiser's 0x8005 = "not an Over trigger");
  [discard 1 & turn this card face up]: 2795, Point Counter (2790), one of your units +1000 per your REST unit until end of
  turn (action 109, D-BT05/054#0's per-X on a chosen unit).
- shortcuts / APPROX: a played G Order stays FACE UP in the G zone (Kaleb: to the drop zone; only drop counts differ, the
  "into the deck" rule never comes up). TD02's "when your opponent's Sentinel is placed on GC" = the beginning of your drive
  step while they have a Sentinel on GC.
- vgsim: engine.py KALEB_GORDER, kaleb_unit_clans / kaleb_gorder_released / kaleb_gorder_mark, generation_break, the G zone
  hears 476, and 476's AUTOs resolve BEFORE the first drive check (drive_hook state 1; vgsim drew one check first: fixed);
  interp conditions 2794 / 2795, action 2795; marks KALEB_CLANS / KALEB_GORDER / KALEB_GORDER_GB_MARK.
  `tools/vgsim/tests/test_kaleb_gorders_20261211.py` 8 tests (two face-down copies each: one play, one flip; one a turn, the
  second copy next turn; 2 clans = draw, no stand; grade 2 opponent = not released; no Sentinel = nothing; GB). All 69 Kaleb
  tests OK, also with VGSIM_ENGINE_DLL = the built Tristen DLL (marks read from the DLL). 476 / drive test files: 144 tests,
  1 failure = test_fc02_promos Izaya, fails without today's change too.
- Engine: engine_kaleb_tristen 0F663F0F... (self test 0 failed, 41 kaleb checks). Set builds: exe condition checks clean
  (TD01 20, TD02 15 conditions).
- NOT SEEN IN GAME (check list): a G zone card's CONT giving the VANGUARD an ACT by 363 (retail 363 only targets its own card;
  ours G-BT06/103 / G-BT04/035 give other units ACTs but are unconfirmed); the 363 ACT running after its own cost turned the
  giver face up (the CONT ends mid-activation); whether the game runs a drive step (476) in a rear-guard battle (vgsim does);
  filter 8 value 1 on the opponent's GC (composed: no retail row).
- pack_kaleb_K.ps1: 40 Kaleb cards now; its engine warning compares engine_vt144 with engine_kaleb_tristen (was a stale hash).
- 2026-12-11 pack: 1.8.53-T rebuilt with the G Orders (pack_kaleb_1_8_53_T.ps1; 40 Kaleb cards, both shop decks 50 + 8 G units).
  Stops met on the way: the deck-list header must say "+ N G units" (make_tester_addon g_deck reads N from line 1; a G Order is
  type 22 so it counts); the text-row gate flagged the two 020 #0 rules lines (printed-inert): reviewed reasons added to
  tools/vgsim/data/text_row_gate_baseline.json. Then GATES OK, EOT/GB GATE OK, CCGB OK ("KALEB PACK READY", nothing installed).
- 2026-12-11 Kaleb's -K zip REBUILT with the G Orders (pack_kaleb_K.ps1, now expects 40 Kaleb cards): drift check OK (tester
  build without Kaleb = shipped 9801486B...), engine_kaleb_tester ABF6DFDB... self test 0 failed / 41 kaleb checks, gates OK,
  preinstall 0 problems; `I:\Dear Days 2 Author Package\Kaleb Pack\Testers Install\VGDD2-Vintage-Addon-1.8.53-K.zip` 264 MB
  08:08. Not sent (the user sends it). Kaleb vgsim tests also pass with VGSIM_ENGINE_DLL = the tester DLL (all marks in it,
  GZ_DOWN_MARK too).
- 2026-12-11 FRESH install on I: (user "Yes, install"): install_i_1_8_53_T_on_13_5_3.ps1 -NoBackup -AllowFresh via run_logged
  (output/job_logs/kaleb-install_20261211_080948.log), started 08:09:48. **DONE: GAME READY 09:15:47, rc 0** (~66 min;
  INSTALL MODE fresh: 2 new cards). I:\Dear Days 2 Author\dinput8.dll = 0F663F0F... (engine_kaleb_tristen); shop deck rows
  GS-TD01 64 / GS-TD02 65. unlock_all.py 09:17: 2 cards added (27920, 27940), all 40 Kaleb ids now 4 copies in SV_000.dat;
  save backup output/save_backups/unlock_all_20261211_091737. The POINT COUNTERS label is NOT in this install.

## Point Counter label (user 2026-12-11 picked "B" of A log line / B on-screen label / C marker cards)

- kaleb_points.c `kaleb_points_draw`: "POINT COUNTERS n/5" (and "OPPONENT POINT COUNTERS n/5") on the fight sheet's red bar
  (cb_sheet 12 sprite 21) in the game's font (bl_text), for each player with a point keeper. Called from the battle log's
  per-frame draw (battlelog.c bl_draw, one hunk after `if (cb_fh(0) <= 0) return;`: after its HUD-hidden check, so cut-ins hide
  it). Bottom side = bl_bottom. Place in vgdd2_ui.ini next to VGDD2.exe, re-read when the file changes: kaleb_points_x /
  kaleb_points_y (yours), kaleb_points_top_x / kaleb_points_top_y, kaleb_points_h; built-in 1500,860 / 1500,170 / 34 (chosen
  WITHOUT a fight screenshot: move it from the user's screenshot by editing vgdd2_ui.ini, no reinstall).
- Not in the 08:09 install (built after it). Shipping = engine rebuild + pack + in-place install (yesterday's in-place took
  ~57 min with its card checks): tell the user the time first.
- Faster route (DLL-only change, no card ids): build_tristen_engine.ps1 (~1 min) then copy its dinput8.dll over
  I:\Dear Days 2 Author\dinput8.dll, game closed, keeping 0F663F0F as dinput8.kaleb_g.bak.dll (same as the 2026-11-22 G guard
  pick test swap). Then pack_kaleb_1_8_53_T.ps1 (~21 min) + pack_kaleb_K.ps1 (~34 min) BEFORE the next pack install or
  sending Kaleb the zip, or a pack install puts the label-less engine back.
- **2026-12-11 10:07 LABEL SWAPPED IN on I:** (user "Yes, swap it in"): tools/kaleb/swap_label_engine.ps1 (run_logged
  kaleb-label-swap) copied engine_kaleb_label_test (E25FA47C, Tristen profile build 08:12, self test 0 failed / 43 kaleb
  checks, no engine source changed since) over I:\Dear Days 2 Author\dinput8.dll; G Order engine kept as
  dinput8.kaleb_g.bak.dll (0F663F0F). Rollback (game closed) = copy the .bak back. No vgdd2_ui.ini exists yet: the built-in
  place applies. A fresh build_tristen_engine.ps1 was started first but stopped while queued (lane wanted 9 GB free; the
  user's own b:\Cardfight Vanguard\text_remover_gui.py held ~25 GB): nothing built, engine_kaleb_tristen still 0F663F0F.
  STILL TO DO before the next pack install / sending Kaleb the zip: pack_kaleb_1_8_53_T.ps1 + pack_kaleb_K.ps1 (they rebuild
  the engine with the label), or the pack install puts 0F663F0F back.
  **DONE 2026-12-11 10:09-11:06** (user "Rebuild now"; tools/kaleb/rebuild_label_packs.ps1 via run_logged kaleb-label-packs):
  engine_kaleb_tristen = copy of engine_kaleb_label_test E25FA47C (old G Order one kept as
  output/addon/engine_kaleb_tristen_gorders_20261211); 1.8.53-T pack rebuilt (KALEB PACK READY 10:28; its engine = I:'s =
  E25FA47C); -K zip rebuilt: drift check OK (9801486B), engine_kaleb_tester 4983121E self test 0 failed / 43 kaleb checks,
  40 Kaleb cards = -T, GATES / EOT-GB / CCGB OK, preinstall 0 problems; VGDD2-Vintage-Addon-1.8.53-K.zip 264 MB written 10:32
  (has the G Orders AND the label; not sent). Waited 10:09-10:13 in the heavy lane for RAM (text_remover_gui.py's leftover
  process, window already closed by the user, idle: ended). Badge 67-71 width warnings in the -K checks were already in the
  08:09 install log (not from this change).
- The user's GS-TD01/02 shop decks were bought 2026-12-10 (bought marks 1): those copies are the old 50 + 6 lists. The game
  never changes an owned deck, so the 020s go in by hand (deck editor, G zone, 2 each).

## Kaleb's first in-game report (2026-12-12, relayed by the user; on 1.8.54-K)

| Report | Cause (checked) | Fix |
|---|---|---|
| Sora 001 #1 fires on the Stride half only, not when ridden | look_call's base EB03/014#1 kept its trigger filter (card name 19201 Spectral Duke Dragon) on triggers[0]; K001_1 set the trigger by hand (with_header clears filters only when given an event) | triggers[0] filters zeroed (hand_encodings) |
| Ryuma 017 "did not get his skill" (Kaleb thought: CONT should be AUTO) | the row was an AUTO already; event 427 is fired with a source (fire_event_source) and the exe tests TRIGGER filters on the SOURCE = Ryuma during his own ACT (printed Dark Irregulars, so filter 931 never passed). vgsim models it (SOURCE_FIRED) but no test played it | no trigger filter; step-0 condition kind 5 on the event card (zone 0x2e0000): Tetsugai AND printed clan not DI (BT02/015#0's own condition entry, as D-PR/628#1 tests its bound card) |
| Tap The Hyper's "when your unit's attack hits, +1" never came | the exe fires event 24 through fire_event_list (0x1400d1758); kaleb_points listened in fire_hook only | fire_list_hook -> kaleb_points_hit(card = the LIVE attacker); fire_hook keeps 70 only (KALEB_HIT_MARK) |
| "up to five on THIS card": a second keeper should hold five more | cap was 5 per player | cap = 5 x keepers in the order zone (one total per player: equal while keepers never leave); label "n/(5 x keepers)" (KALEB_KEEPERS_MARK) |
| Counter Sweep shown in the G GUARDIAN pick | gunits.c takes any G zone card without a Stride row for a G guardian | kaleb_files: gb_available / gp_candidates / gp_voice_tick skip kaleb_is_gorder |
| G Orders should go to the drop after use | (was the documented shortcut) exe research: action 20 is zone-generic, but FightActPutDrop / card_valid_in_zone / the UpdateContAbility sweep send a G-homed card (live +0x24 = 0x12) back to the G zone face up | kaleb_clan.c action 2796: clear the face-up G Orders' home, then the game's action 20 on a copy of the entry (as 946 -> 207). TD02/020 step 1: 2796 on this card; TD01/020 #2 step 2: select the face-up Evocation (0x470002, filter 1 = 27920) -> 2796 (KALEB_GORDER_DROP_MARK). shortcut: "would be put into the deck -> G zone face up" not built (no card of the two decks moves drop cards to the deck) |
| Yuma 008 #1 offered only with 3+ face-down damage | NOT FOUND in the exe: the offer (FightActAbilityAutoAbility 0x14031ce00 -> ability_can_activate 0x1400ac6d0) reads step 0's conditions + costs only; 52 retail AUTOs have Yuma's shape (D-BT08/005#1). Row unchanged | question for Kaleb: after a missed attack with 0-2 face-down damage, does Yuma leave the RC? (a "retire this unit" cost may be paid without a question; the prompt he sees with 3+ may be step 1's choose-a-face-down-card) |
| Label | user 2026-12-12: "Skip the label" (stays at the built-in place) | - |

Exe facts (research agent 2026-12-12, scratchpad exe_research): per-entry conditions (select / effect cond_*) compare with the
HIGH half of cond_kind (0x10007 = kind 7 ">="; plain 7 = always true); a false effect entry condition skips that effect.
Open question for Kaleb: once G Orders are in the drop, TD01/004's "a <<Tetsugai>> from your drop into the soul" can pick
Evocation Of Memories (it is Tetsugai): intended?
vgsim: tests/test_kaleb_reports_20261212.py (Sora ride, Ryuma own-ACT + same clan / non-Tetsugai, hit mark, two keepers: the
Sora / Ryuma ones were RED on the old rows) + test_kaleb_gorders asserts the played copy is in the drop.
Tools: tools/kaleb/pack_kaleb_K_1_8_55.ps1 (1.8.55-K on the testers' 1.8.55 / vt148; -Fixed = Kaleb codes that may differ
from the 1.8.54-T zip, checked by tools/kaleb/kaleb_cards_vs_t.py), tools/kaleb/swap_kaleb_engine.ps1 (engine-only swap on I:).
- Built 2026-12-12: TD01 0.1.11 / TD02 0.1.17 (exe checks clean: TD01 0 trigger filter pairs, 21 conditions; TD02 15); row diff vs the
  morning build = exactly GS-TD01/001 #1, 017 #2, 020 #2, GS-TD02/020 #1. Counter Sweep's drop targets 0x230000 (this CARD, any
  zone: 107 retail rows, e.g. BT01/073#0); 0x210000 = this unit on a circle / GC resolves to nothing in the G zone (vgsim showed
  "nothing -> drop"). Tristen test engine output/addon/engine_kaleb_reports_test sha256 40B026F0... (vt146 sources + today's
  kaleb changes only; self test 0 failed, 47 kaleb checks; a first build's run had 8 flaky failures in the author's season /
  bonus box tests, 0 on re-run). vgsim: 75 Kaleb tests OK; the 1.8.54 Ryuma row is rejected ("trigger filter") with the source
  set right, the fixed row triggers. 1.8.55-K: pack_kaleb_K_1_8_55.ps1 started 11:46 (kaleb-k-1855 log).
- 1.8.55-K: first run STOPPED 11:50 at gates_1_8_55 (text-row gate "number-dead: action 2796": the gate read engine numbers from
  engine_vt146/src, Tristen's pack source without today's 2796). Fixed in pack_kaleb_K_1_8_55.ps1: VGSIM_ENGINE_SRC =
  engine_kaleb_tester/src (the engine the zip ships) + new -ChecksOnly switch; kaleb_cards_vs_t.py now also compares each card's
  rows file (addon.json entries carry no rows: the old check never compared rows). Checks-only re-run: drift OK (C4A3C56A = vt148),
  engine_kaleb_tester self test 0 failed / 47 kaleb checks, rows differ from 1.8.54-T for exactly the 4 fixed cards, GATES OK,
  EOT/GB OK, built 6177 of 6177, preinstall 0 problems: **VGDD2-Vintage-Addon-1.8.55-K.zip 264 MB READY 12:08** (Kaleb Pack\
  Testers Install; not sent; 1.8.54-K kept).
- I: (user "You do it", 2026-12-12): engine swap 12:08 (tools/kaleb/swap_kaleb_engine.ps1 engine_kaleb_reports_test vt146):
  I:\Dear Days 2 Author\dinput8.dll = 40B026F0 (vt146 + today's Kaleb pieces), old A078A957 kept as dinput8.vt146.bak.dll.
  fix_card.py (VGSIM_ENGINE_SRC = engine_kaleb_reports_test/src) GS-TD01/001, 017, 020, GS-TD02/020, 12:11-12:17: each 1 of 6
  files changed (textures kept), author status ok, vgsim 0 failed; its check of the OLD installed rows showed both reported bugs
  (001 #1 "did not start", 017 #2 "trigger check refused: trigger filter").
- AT RISK: Tristen's 1.8.54-T zip still has vt146 + the old rows; a 1.8.54-T reinstall would undo this. The next -T pack must
  be built from today's sources (make_addon_engine kaleb_files + both sets 0.1.11 / 0.1.17). engine_vt146/src (the text-row
  gate's default "shipped" source) is older than I:'s engine until then.
- 2026-12-12 user "Yes, rebuild it" (Tristen's 1.8.54-T): fix_card --parity first: 3906 same, 29 differ = Kaleb's 4 (on I: via
  fix_card) + 25 cards of other sessions' finished fixes NOT on I: (their install-folder files = the frozen zip): G-BT04/042 102,
  G-BT06/021 100 014 077 018 S10 048, G-TCB02/004 S01, G-BT08/042 096, G-TD12/013, G-CHB01/035 069 070, G-BT10/008 S06 S16,
  G-BT13/010 S06, G-EB02/016 S09 071 (action-915 crash fixes, Yasuie, Chaverite, ...: the notes say "I: via fix_card, the user
  runs them"; not done). "The next pack picks the fix up from source": the rebuilt 1.8.54-T carries them; installing it brings
  them to I:. 2 specs newer than their built sets = unbuilt edits, not in the pack (it reads built test mods).
  tools/kaleb/rebuild_T_1_8_54_kaleb.ps1 (from output/addon/build_T_1_8_54.ps1: old zips kept in
  output/backups/tristen_1_8_54_T_before_kaleb_fix_20261212, kaleb checks 47, Kaleb rows vs the old zip, pack engine vs I:'s).
  QUEUED 12:4x: the game was open (H:\DD2 Tester pack\VGDD2.exe, 12:32), the run starts by itself when VGDD2 closes
  (scratchpad rebuild_T_when_closed.ps1 in terminal tab c4; log output/job_logs/kaleb-T-rebuild_*.log; ~83 min measured 12-11).
