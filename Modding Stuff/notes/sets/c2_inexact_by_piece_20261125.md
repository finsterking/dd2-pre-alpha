# C2 rows still INEXACT, grouped by the missing piece (g-engine, 2026-11-25)

**The board's ~150 count is stale.** It comes from the sets' `_data/audit_verdicts.json`, written 11-17 .. 11-21, before
gfix round 2 / gfix-engine-3..6 (11-21 / 11-22). Source of truth used here = the card files' `_close` labels as read by
`tools/mod_pipeline/text_only_gate.gap_kinds` (`tools/missing_effects.py`, run 2026-11-25 16:50).

**Real count now: 49 C2 rows (63 with SP reprints), 0 text-only, all "rough" (they run, with a labelled shortcut).**
Plus 1 row whose INEXACT label was lost (BT05/054#1, see the end). G-FC02 = the author's, left out.

| set | rows now (main + SP) | old board count | verdict file date |
|---|---|---|---|
| G-BT05 | 7 + 2 = 9 (+ 054#1 unlabelled) | 15 | 11-17 |
| G-BT06 | 4 | ~6 | 11-19 |
| G-BT07 | 2 | 3 | 11-20 |
| G-BT08 | 10 + 1 = 11 | 33 | 11-20 |
| G-BT09 | 7 + 2 = 9 | 31 | 11-19 |
| G-CB03 | 5 + 4 = 9 | 15 | 11-20 |
| G-CB04 | 3 + 2 = 5 | 12 | 11-21 |
| G-FC03 | 4 | 5 | 11-21 |
| G-TCB02 | 5 + 3 = 8 | 19 | 11-21 |
| G-TCB01 | 1 | 8 | 11-21 |
| G-SD01 | 1 | - | NO verdict file |
| G-TD08 / TD09 / TD10 / SD02 / LD02 | 0 | 0 / 1 / 0 / 0 / 0 | - |

Re-audit needed (verdict file older than the build): BT05, BT06, BT07, BT08, BT09, CB03, CB04, FC03, TCB01, TCB02; SD01 has none.
Shipped C2 sets (LD02, TD09, TD10, SD02) have **0** gaps: nothing below touches the add-on / tester pack unless a piece is
later made live.

Old backlog pieces (Super 912 per counted card 171, 905 157, 832 + cond 732 131, cond 808 127, cond 802 98): **mapped**
in every `import_super.py` (912 -> 918, 905 -> prompt drop / delete.c 905, 832/732 -> G_GUARD, 808 -> RESULT_808 / STATES,
802 -> 1074). 0 C2 rows wait on them. C3 risk: their `bad.append(... "no mapping")` branches (912 amount bits above 0xFF /
CONT shapes, 905 other amounts, 808 other results) will show up as flagged rows in C3 imports.

## A. Data only (no engine piece; re-encode / relabel / probe) - 11 rows (+3 SP)

| row | gap now | what to do |
|---|---|---|
| BT05/086 Leslie #0 | event 427 (by your card's ability) | event 916 (otherev.c: into soul from RC, any cause, built 11-18 for BT06/079) + name filter |
| BT05/088 Bicorn #1 | 427 + filter 908 0x7C | event 916 + "other" |
| BT05/090 Prankster #0 | events 212 / 264 (deck / RC / hand) | events 958 / 959 exist but are OFF (`GC1_SOUL_EVENTS_ON`, crash 11-22; engine-6 moved them to a vf38 wrapper). Turning them on = commander's call; else keep |
| BT06/097 Cropmaker #0 | "until probed" | engine-6 pinned it: 0x3F drops a card that moved after 174; record made after the retire -> passes. Scenario + relabel exact |
| BT08/021 + S12 Verna #1 | the chosen unit counts itself | check filter 913 (not in chosen list) on the count selector |
| BT08/091 Raistutor #0 | the milled card may be called | check low 6 / 913 on the drop select |
| BT08/031 Distarv #0 | a Zero Dragon already in bind may be ridden | check a "bound by this ability" read (remembered 0x3F / store) |
| SD01/001 #3 | may choose this card itself | check low 6 'other than this card' on the G zone query |
| BT09/058 Weitgore #0 | any rear-guard retired counts | check "other" + "by your card" filters on its event |
| CB04/024 Chanomai #1 | any of your guardians | remembered list 0x3F (now version-checked) = "the ones this effect called" |
| BT07/058 Connor #0 | GC half: prev position deck after a look | probe only |
| BT05/004 + S02 Globe Magus #1 | Super events 42 / 52 / 104 + 560 | probe: may already be exact; relabel |
| CB03/008 + S08 Liddy #2 | the call may go to an occupied RC | check a "chosen RC is open" condition on the call step |

## B. Engine pieces, by row count (with SP)

| # | piece | rows | count | notes |
|---|---|---|---|---|
| P1 | **dynamic count as an amount**: "for each X" draw / call / reveal / power / leap where X is a live count. Today these are repeated steps capped by the 5-step limit. Shape: one action that runs a base action with amount = number(N) x amount2 (as 947 / 950 dispatch action 1 from a copy) + numbers for the missing counts. The retail per_x_amount (0x1402f6780) is fixed per action (no draw / call), so it does not cover these. | BT08/025 Estelle (call x other Jewel Knights), 030 Elsie (call x cards dropped), 095 Compost (draw x same-name RGs); BT09/002 Thavas (+5000 x 957), 065 Bisham (reveal x OPP bind: 953 is your bind); CB03/003 + S03 Coral (select up to N: select numbers already take (N<<16)); FC03/006 Warp Drive (leap x 951), 007 Maread (crit + sum) | 9 | design after an exe read of which actions take an amount the hook can set; Coral may be data-only with a new number |
| P2 | **compound cost precheck**: costs with "bind a hand card" / "return a drop card to deck" / "discard grade sum 3+" are later steps today (unpaid = skipped, the rest still resolves) | CB04/002 + S01, TCB02/001, BT09/029 + S14, FC03/008, BT09/004 + S02 (cost half) | 8 | a new cost kind, or a step-0 condition that the later cost can be paid (cheapest: a condition per cost shape) |
| P3 | **"cannot be chosen by ..." statuses**: their 934 "cannot be chosen by its owner's card effects and costs"; granted CONT "cannot be chosen by trigger effects" | TCB02/006 + S03, 035, 009 + S06 | 5 | status read in the select / trigger-target builder; Dark Device family |
| P4 | **placement-source filter**: "placed by your magia ability" / "due to an effect from one of your cards" | BT08/037, 080, 082 (magia), TCB01/040 (by an effect; a hand call triggers it now) | 4 | filter 914's resolving-row keyword read, at call time (keyword = magia; 0 = any ability) |
| P5 | **one per chosen name** on 0xF7 searches | BT07/039, TCB02/005 + S02, FC03/008 | 4 | a per-name cap in the namesel.c 0xF7 low, or a filter "name not already picked in this select" |
| P6 | **one unit battles several units** (choice at attack time) | BT05/029 Djinn, BT09/001 VMAX | 2 | battle-state work: needs an in-game test, ask first |
| P7 | opponent chooses the RC + their hand card face down locked (E10) | BT05/007 + S05 | 2 | facedown.c 902 on an opponent select; same piece as C1 FC01/006 |
| - | one-offs (each its own piece, most need an in-game test) | BT09/104 Honoly (CB1 attack cost not offered), BT09/004 Rapt (re-Stride a new G unit), BT06/104 Twitterun (G unit beyond GB), BT06/019 Negrolazy (retired by hollow only), BT06/021 Thuria ("when it would be placed"), CB03/001 + S01 Lauris (vanguard harmony row), CB03/040 Sapphire (ORIGINAL name filter), BT08/001 Fenrir #2 ("up to one" soul charge), BT05/040 (in-game check only) | 10 | Sapphire / Fenrir may be small; the rest ask the user |
| - | parked / accepted / user-deferred | CB03/004 + S04 Raindear (parked exact), FC03/049 Sebreeze (E22 timing accepted), **CB04/003 + S02 Gear Groovy: user said build it after everything else** | 5 | not in the build order |

C3 use (likely, NOT checked: no C3 folders yet): P4 magia = Pale Moon (G-BT10 / G-BT12 era); P3 + Dark Device = Dark
Irregulars; P1 "for each" counts and P5 "same name as each" searches are common in Neo Nectar / Narukami / Nubatama C3
cards; P6 multi-unit battles return with Vanquisher (G-BT12/13). Check against the C3 Super drafts once they are imported.

## C3 risk: the "no mapping" branches of the old maps (phase-2 input)

Read from `sets/g_tcb02_the_genius_strategy/_data/import_super.py` (the newest copy; every set has the same code). A C3
Super row that hits one of these comes out FLAGGED (text only until hand-encoded). Row counts for C3: not measured yet (the
C3 Super drafts are not imported); measure them on the first C3 import with the importer's report (`why` counter).

| their piece | mapped today | falls out as "no mapping" |
|---|---|---|
| action 912 (stat x per counted card), AUTO / ACT | amount 1 / 2 / 3 (power / shield / crit) + cond_kind 0x10007 + no cond_count -> our 918 | any other stat (drive, grade, ...), a cond_kind other than 0x10007 (their other count modes), a cond_count (a cap) |
| action 912 in a CONT (or granted CONT) | stat 1 / 2 / 3, cond_kind 0x10007, "per N" (while_value) 0-255 -> 918 with amount = stat \| per << 8 | other stats, other cond_kinds, per N >= 256 |
| action 905 | only target 0x260001 amount 1 / amount2 -1 (the "you may" prompt) -> dropped | every other 905 shape (their 905 has more uses) |
| action 816 / 993 (Deletor family) | -> delete.c 905, duration 4, first of the three | not a "no mapping" line, but a 816 row that is not the 3-action delete shape is not checked |
| action 832 + cond 732 (G guardian call) | only rows on circle 22 -> event 311 + action 299, 732 cleared | an 832 / 732 outside circle 22 is left as is (not flagged): C3 G guardians with other shapes (e.g. G-BT10+ Quintet Wall-style or "from drop" G guardian calls) |
| cond 808 "this ability's <action> results >= 1" | subject 15 / 4 / 41 (retired / called / put into deck) with count 1 cmp 1 and no filter -> 59 / 45 / 28 | any other result type, count > 1, other compares, a filter on it |
| cond 806 (state rows) | STATE_ROWS subjects with count 1 cmp 5 -> kind 7 filter 8 kw 200 + subject | other subjects / compares |
| cond 802 "from RC" | always -> 1074 (count cleared) | not flagged; a C3 802 with a meaning other than "from RC" would be mis-mapped silently |
| cond 809 (Engorge retired count) | grade 15 only -> 1078 | other grades |
| cond 376 | compare 5 ("did not hit") -> 1077 | other compares |
| cond 813 (Dark Device) | zone 0x210000 only -> kind 6 on 0x100E4 | G-TCB02/018 / D-PS01/007 shapes (zone 1 count 3, zone 14 count 5) |
| Engorge / Success marker | adds 919 / 949 in the next effect slot | a step that already has 3 effects |
| EV499 sub-events | 9 filter values -> our events (476, 911, 483, 908, 912, 913, 909, 159, 907) | any other filter-9 value (C3 sub-events: Zeroth Dragon / Ultimate Stride / Harmony variants likely) |
| select place / zone lows | ours only | their own places / lows: flagged |
| "numbers our cards never use" | - | any action / condition / event number we have no row for: the main C3 flag source |

Silent ones (no flag, may be WRONG): 802 always -> 1074, 832/732 outside circle 22, 805 -> kind 7 (the "original name"
detail dropped). Check those by hand on the first C3 import.

## Lost label

- **BT05/054#1 Oracle**: the old verdict said INEXACT ("put the rest into your hand" = action 10 on 0x1E; vgsim also returns
  the two cards the opponent sent to the drop; exe read not checked). The row has NO `_close` now, so the gate passes it
  silently. Probe + label.
- The other verdict-INEXACT rows with no `_close` now (BT07/039#1, CB04/002#3-4, TCB02/001#2-4) are the later-step halves
  of their labelled parents (split costs): fine.

## C1 (not counted above)

BT02/012 + S10 Kaiser Crimson #1 (mate ACT never offered, blocker not pinned), FC01/006 Glendios (P7), FC01/012 Jorurirakan
(inferred 0x21 hold), FC01/021 Nectaria (step order), FC01/042 Pegasus (P1 + an opponent-side call). G-FC01 is in the
tester pack: a fix there = port as you go.

## Proposed order

1. A (data only, ~11 rows): it touches set rows the builders own. Do it with the commander's OK, set by set.
2. P1 after an exe read (9 rows), P2 (8), P3 (5), P4 (4), P5 (4).
3. P6 / P7 / one-offs: ask the user (fight-state pieces, need in-game tests).
Engine numbers: there is no claims file; the latest seen are action 965, events 958 / 959, filter 916, condition 1085 / 1089,
number 957, zone lows 0x1A0 / 0x1A1. Each new number gets grepped in the bench engine, vgsim and the author's DZ-BT12.3.2
first (his: actions 790-798, events 820-824, conditions 1440-1443, filters 240-245).

## Progress log (g-engine)

### 2026-11-25 evening: data re-encodes (my sets) + P1
- **Exe fact (P1)**: table_effect_targets 0x1400b1163 -> build_card_query(r9 = entry + 0x40) -> zone_high_resolve case 0x19
  (0x1400b8de9) = query_add_zone(q, 6, resolve_number(ctx, [target + 0x20])). target_number (entry +0x60) = target + 0x20,
  so a deck-top target's count goes through the numbers hook: every dynamic number works there, no engine code needed.
- **Engine (bench_genginee/engine_g = private copy of output/engines/engine_g_test, DD2_G_TEST + DD2_GFIX; self test 0 failed,
  7 new checks)**: numbers 958-962 = the cards condition 0 of step (n - 958) of the resolving row finds (gc1_step_cond_count,
  row copy at game+0x1430 +0x48); action 918 + stat 5 (draw) + number mode (cond zone 0 -> count = number in cond_count).
- **vgsim (bench)**: interp.top_n (deck-top target_number through dyn_count, a 0 count takes nothing: `deck[-0:]` trap
  fixed in 4 places), dyn_count 958-962, per_zone_count number mode, 918 stat 5, describe knows 918's stat.
  tests/test_genginee_p1_20261125.py (6 tests OK).
- **Rows** (builds in output/test_mods): BT08 0.1.20 = 021 + S12 Verna (918 + filter 913 in step 1), 030 Elsie (target_number
  956), 025 Estelle (959), 095 Compost (918 draw); BT09 0.1.13 = 002 Thavas #2 (918 x 957), 065 Bisham (959), 058 Weitgore
  (415 + 0x103, still rough: "by your card" not modelled); CB04 0.1.15 = 024 Chanomai (select from 0x1F = units this ability
  called; reveal/136 probe stays).
- Bench scenario: all resolve; Compost "draw 1" and Thavas "1089 not set up" are the SAME as main's last scenario (board
  set-up limits), CB04/024 cancelled as before. Not fight-checked yet (checker job, needs the bench vgsim or the push).
- Left rough in P1's list: CB03/003 Coral (+5000 per returned needs a "returned by this ability" count), FC03/006 / 007
  (not my sets).
- Stray file I could not remove: `I:\scen1.txt` (a scenario log written to the drive root by a wrong relative path).

### P1 follow-up checks
- 958-962 layout VERIFIED in the exe: ability_row_lookup 0x1402f4424 sets vtbl_FightTableAbility, clears 0x1BE8 (= row size
  7144) bytes at +0x48, then sub_1400b1250 = memcpy(ability + 0x48, row, 0x1BE8): the whole row (every step) is there.
  Still INFERRED: game+0x1430 points at the resolving ability while its targets / selects are built (as filter 914 reads it).
- RULE for dynamic counts: gate every row with a ">= 1" step condition (done on Elsie / Estelle / Bisham / Thavas / Compost):
  a SELECT count number that resolves to 0 means "all" in the exe (gfix-checker-3), and a 0 deck-top count is unread.
- Engine patch saved: bench_genginee/engine_g/p1.patch (diff vs output/engines/engine_g_test, which is unchanged since the copy).
- Bench suite (891 tests): 6 failures + 2 errors. The 6 failures are the SAME in main (run 2026-11-25: engine parity x4 =
  built add-on DLL checks, test_fc02_new Ciao, Coverage condition 1093 without a test). The 2 errors are bench paths only
  (text_only_gate import, the Glendios board file). My 6 new tests pass.

### P2 compound cost precheck: DATA, no engine piece
- Real cause: a step holds at most 3 cost entries, so the 4th cost part sits in step 1 (paid there, after step 0's).
  Exact fix = a step-0 condition that the step-1 cost can be paid.
- Done: CB04 0.1.16 /002 + S01 Chronotiger (hand >= 1, kind 7 on 0x40001), BT09 0.1.14 /004 + S02 Rapt (2+ rear-guards
  + a face-down Rapt in the G zone, kind 7 on 0x470003: a shape no retail condition uses; the exe condition check reads it
  as written). Rapt stays rough for its "same G unit stays on VC" part.
- For the owners of other sets: TCB02/001 Shibarakku = EXACT as built (its own step-0 discard always puts a card in the
  drop, so the step-1 drop-to-deck cost can always be paid: relabel only); FC03/008 Verano needs a step-0 "drop >= 1"
  condition (its 0xF7 per-name cap is P5). BT09/029 Owl is not a cost (an effect: skipping when it cannot be done matches
  the rule); left as is.

### P3 "cannot be chosen by its owner's effects / trigger effects": SCOPED, NOT BUILT (hook rule)
- The game's test = sub_140117d60(card rcx, source rdx): source NULL -> allowed; same owner as the source -> allowed (returns
  at 0x140117daa); else status 8 (Resist) or 0xE5 -> blocked. Pichan's mid hook (952) already sits INSIDE it at 0x140117dac
  (the different-owner path only). Callers: query_flag_checks+0x432 (only when query flag +0x606 is set and a source card
  r12 exists) and sub_14030e470 (a list purge, source = [r13+0xD0]).
- The only route that keeps "one hook per game function": MOVE Pichan's mid hook to 0x140117d6e (15 PI bytes: mov eax,[rdx+0x5C]
  / shr / mov [rsp+0x30],rbx / movzx ebx,[rdx+0xC]) and do both tests in one callback (status 620 owner-blocked when the
  owners match; Pichan's column test otherwise); the callback must restore rbx before resuming at the "blocked" exit
  0x140117ddc (that path does not reload it). Unread: whether COST candidate queries set +0x606 / pass a source (TCB02 "and
  costs"). Arusha's "cannot be chosen by trigger effects" is a separate test (a trigger source has to be told apart).
- Free numbers if it is built: action 966 / status 620 (owner) and 967 / 621 (trigger); none in our tree or the author's 3.2.
- Needs: the commander's / user's call (it touches Pichan's shipped-in-test hook) + an in-game choice test. Rows: TCB02/006
  + S03, 035, 009 + S06 (no data owner yet).

### P4 "placed by your magia ability": BUILT (bench), filter 918
- Engine (bench engine_g, DD2_G_TEST): trigger filter 918 on the event card's record = the resolving ability (game+0x1430
  table row) has header keyword `value` (0 = any) and its card's owner is the event card's owner; read at match time
  (as 915). Self test 0 failed (4 new checks). vgsim: filter_ok 918 on g.frames[-1] (trigger filters are matched inside
  fire, so the top frame is the resolving ability); test ByKeyword918.
- Rows (BT08 0.1.21): 080 Dualhorn #1 = event 140 + 918/28 (exact); 037 Mireille #1 and 082 Tumbler #0 = the printed row
  keeps the first part, the "Then, if placed by your magia ability" part is a HIDDEN copy on the same event with 918/28
  (two abilities on one trigger; same result). Hidden scopes renumbered by the build (037 #3, 082 #2, checked).
- Bench scenario: the 918 rows "did not start" on forced boards (no magia ability resolving there: correct); the chain
  (a magia row calls from the soul -> the called unit's 918 row) is NOT fight-checked yet.
- NOT done: TCB01/040 Frog Raider ("due to an effect from one of your cards"): its event also fires on a plain hand call,
  and game+0x1430 is not proven to be cleared after a resolution, so 918 value 0 could misfire there. Needs either the
  exe's own "by an ability" flag on the placement (rc_placed_events 0x14031580f knows it: retail events 139 / 220 / 261) or
  a column trigger filter on event 261. Left rough.
- Shortcut (918): only safe on events that need an ability (event 140 from the soul). Documented in gc1.c.

### P5 "one per chosen name" (0xF7): DATA, no engine piece
- Retail select number mode 27 = "choose N with different card names" (request kind 0xF, flag +0x289; vgsim models it,
  retail rows use 0x2001b / 0x3001b with chooser 256 on hand / looked-at / RC selects). On the 0xF7 search select
  (same name as ANY chosen card), mode 27 gives "up to one per chosen name".
- Rows (none in my sets): BT07/039 Nine-break, TCB02/005 + S02 Aragoto (number 0x3001b chooser 256), FC03/008 Verano.
  shortcut: two chosen units with the SAME name still allow only one card of that name (the text would allow two).
  Check BT07/039's text first: "up to three cards with the same name as each" may mean three per name.

### P6 / P7 / one-offs (listed only; the commander asks the user)
| row | needs | user call? |
|---|---|---|
| BT05/029 Djinn, BT09/001 VMAX (P6) | one unit battling several units, chosen at the attack | YES: battle state, in-game test |
| BT05/007 + S05 Chaos Universe (P7), C1 FC01/006 | the opponent chooses the RC + puts a hand card face down locked | YES: opponent prompt, in-game test |
| BT09/104 Honoly | a CB1 attack cost offered for the 5th+ attack | YES: attack prompt |
| BT09/004 + S02 Rapt | a real re-Stride of a new G unit (now the same G unit stands) | YES: Stride flow |
| BT06/104 Twitterun | "regarded as a G unit" beyond Generation Break | maybe (count sites) |
| BT06/019 Negrolazy | retired by the hollow rule only | no: small (a retire-cause test) |
| BT06/021 Thuria | name "when it would be placed" | YES: placement timing |
| CB03/001 + S01 Lauris | the vanguard's harmony row | no: data check first |
| CB03/040 Sapphire | ORIGINAL name filter | no: small filter |
| BT08/001 Fenrir #2 | "up to one" soul charge | no: data (a "you may" step) |
| BT05/040 | in-game check only | YES: in-game look |
| BT09/058 Weitgore | "by your card's effect or cost" for your own rear-guards | no: an event re-fire (as 953) |
| BT08/031 Distarv, BT08/091 Raistutor | "the card this ability bound / milled" exclusions | no: data probes |
| CB03/003 Coral | "+5000 per unit returned by this ability" count | no: a result-count number (as 956) |
| CB03/008 + S08 Liddy | call only to the chosen empty RC | no: data probe |
| CB04/003 + S02 Gear Groovy | choose which AUTO | USER-DEFERRED (after everything) |

### Add-on side of the new pieces (port as you go; NOTHING changed in tools/addon)
The add-on copies engine_g_test's gc1.c whole (addon_gpieces.gc1_source), so the gc1.c code + self tests travel by themselves.
What tools/addon/addon_gpieces.py PIECES will need when a set using them ships (BT08 / BT09 / CB04 / TCB02 / FC03: none
shipped yet; testers = Tristen's pieces since 1.8.25, TESTER_ALL_G):
- numbers 958-962 (P1): the "numbers 950-957" hunk's line -> `if (value >= 950 && value <= 962) return gc1_number(ctx, value);`
  (rows: BT08/025 Estelle, BT09/065 Bisham = 959).
- action 918 draw + number mode (P1): no new hunk (918 is already dispatched); gc1_918_count calls resolve_hook, which the
  author's vgdd2_engine.c has under the same name and signature (checked in the 3.2 install source). Rows: BT08/095, BT09/002.
- target_number through resolve_number (P1): exe behaviour, nothing to port (Elsie / Estelle / Bisham use numbers 956 / 959).
- filter 918 (P4): a new hunk in the "trigger filters 907 / 911 / 912 / 915" piece:
  `if (type == 918) return gc1_by_keyword_filter(rec, value);` + its prototype `static uint8_t gc1_by_keyword_filter(uint8_t
  *rec, int32_t value);` (it sits OUTSIDE the gtest_decls() block 'gc1_condition .. #endif', so it needs its own decl line).
  Rows: BT08/037 #3 (hidden), 080 #1, 082 #2 (hidden).
- add the five sets' row numbers to the scan list (output/addon/gpieces_scan_*.json) when they ship.

### Main suite comparison (commander items, not mine)
Main's failing tests (2026-11-25): test_engine_parity_20261121 x4 (test_built_addon_dlls_self_test,
test_every_build_has_every_piece, test_marker_check_bites, test_tristen_pieces), test_fc02_new.Ciao.test_returned_by_a_rear_guard_effect,
test_interp.Coverage.test_every_implemented_code_has_a_test (condition 1093 without a test in the full run).
The bench full suite fails the same six (892 tests; 2 more ERRORS = bench paths only: test_text_only_gate import, the Glendios
board file). Stray-file cause: I passed `..\..\..\scen1.txt` from bench_genginee (= the drive root); every log path is
absolute now.

### Bench fight runs (2026-11-25 night; bench vgsim via bench_genginee/setrun/<set> copies; results bench_genginee/out)
| set (build) | fights | crashes | coverage | negatives | never completed vs main's last hunt |
|---|---|---|---|---|---|
| G-BT08 0.1.21 | 6300 (21 decks) | 0 | 331/331 | 40 / 0 failed | 10 = same 10 |
| G-BT09 0.1.14 | 5400 (18 decks) | 0 | 291/292 | 28 / 0 failed | 13 = same 13 |
| G-CB04 0.1.16 | 3000 (10 decks) | 0 | 123/123 | 12 / 0 failed | 32 vs 31: + CB04/016 #3 Slow Divider (main's own vgsim "Legion heart AUTO stopgap" rule, added after main's 11-21 hunt; not my diff) |
Text gate 0 on all three. Changed rows in fights: Elsie 030 #2 516 / 516 completed (dynamic 956 deck-top count); Mireille 037 #3
365 completed and Tumbler 082 #2 64 (new magia rows, were 0; Mireille's 918 row triggers 365 vs its printed row 377 = the filter
tells the placements apart); Dualhorn 080 #1 451; Compost 095 135, Thavas 002 #2 510, Bisham 065 2, Rapt 004 #1 7,
Chronotiger 002 #2 196, Chanomai 024 #1 148 (same rates as main's last hunt). Estelle 025 #1: 0 / 372, as in main's last hunt
(step 0 "Jewel Knight vanguard" never true in the generated decks; the forced scenario resolves it).
Base check for the engine push: engine_g_test has no file newer than the copy (18:57); diff = only my hunks (gc1.c,
vgdd2_engine.c); hash list bench_genginee/engine_g.base.sha1 (141 files, taken 2026-11-25 ~21:40 from the unchanged folder).

### 2026-11-25 late: PUSHED (commander OK) + main checks
- vgsim pushed to main (interp.py, describe.py, tests/test_genginee_p1_20261125.py). engine_g_test: base clean (141 hashes),
  p1.patch applied (originals in bench_genginee/engine_g_test_before_p1/), rebuilt with build_g_test.ps1: self test 0 failed,
  dinput8.dll sha1 0a8a55eb15a310d9cd7fb079f44a8832c5ff3007 (was 54c7d5af...).
- Short MAIN checks (100/deck, no Legion): BT08 0.1.21 2100 / BT09 0.1.14 1800 / CB04 0.1.16 1000 / FC03 0.1.16 2500 /
  TCB02 0.1.13 1100 fights: 0 crashes, full coverage, negatives 0 failed, text gate 0. New never-completed lines = rare
  triggers at 100/deck on untouched rows + CB04/016 #3 (main's Legion stopgap).
- P5 BT07/039 Nine-break (BT07 0.1.11): JP "それぞれ３枚まで" = three PER chosen unit, so not mode 27: step 1 = select 0 on
  0x5001F (last chosen's name) gated by a select-level condition (kind 7 >= 2 on 0x1b0000) + select 1 on 0x500F6 (first
  chosen's name), up to three each, into soul; step 2 = shuffle + 347. Main fights 6000 / 0 crashes / 300 of 300 / negatives
  0 failed / never-completed same 17; 039 scenario: 3 into soul, +3000; fights 48 / 48 completed.
- Finding (mine now, BT07 has no other owner): BT07/005 + S03 #2 scenario "missing retire / given #4 crit+" is NEW vs the
  11-21 run; 005 uses none of today's pieces (number 951 only): from main vgsim changes after 11-21 (suspect engine-6's
  0x3F version check). For the re-audit pass.
- Engorge (keyword a): PROVEN in vgsim on real cards: G-TCB01 last run (3900 fights, 0 crashes): engorge rows 006 #1 2801 /
  2801, 007 #0 722 / 722, 030 #0 2068 / 2068, S04 #0 2047 / 2047 completed; "engorged" readers 006 #2 676, #3 147 completed.
  Engine pieces (action 919, event 915, condition 1078) self-tested, NOT seen in game. G-BT10 rows: waiting on builder B.

### 2026-11-26: keyword gate for engine_g_test (commander, high priority) - BUILT in the bench, push waits for OK
- gc1.c (DD2_G_TEST): install_gc1_kw_gate redirects FightTableAbility vf20's tail jump 0x1400b048d (E9 -> thunk 0x1403191f0)
  to gc1_kw_active (rm_near_stub), the author's ms3_kw_active shape: keyword 45 / 46-99 / 200-255 -> asked as keyword 0 of
  0x140319200; every other keyword unchanged (40 / 41 / 43 / 44 closed). Byte checks = the author's (vf20 0x1400b047e, the
  thunk, cmp ebx,0x22 at 0x14031924d, vtable slot 20).
- GUARD: install + its "redirected" self check only with /DGC1_KW_GATE (engine_g_test's build_g_test.ps1). The add-on copies
  gc1.c whole and calls install_gc1() BEFORE install_monstrike_e3(): unguarded, this hook would take 0x1400b048d first and the
  author's ms3 byte check would fail (Strike Shot dead). The add-on keeps the author's hook (bug-desk extends it).
- Bench self test 0 failed (4 new checks); cl /Zs OK without the flag (GFIX and G-test-only configs). Bench dll sha1
  df176fe8a7177b66629e55e9ad5c29b5ecbfeca2. Patch: bench_genginee/engine_g/kwgate.patch (gc1.c) + the CL flag.
- Consequence for the keyword proofs: Engorge / Charge / Harmony / Afterimage / Rescue ... rows were DEAD in game until this
  (and in the add-on until bug-desk's change); vgsim's gate was open, so the 11-17 G-TCB01 Engorge numbers overstate. Re-prove
  after bug-desk's vgsim _gates_ok change is pushed.

### BT07/005 + S03 #2 scenario "missing retire": NOT a regression
Fights unchanged (3037 completed now vs 2984 in the previous hunt). The forced board turns up a face-down card that is not
a Taiten, so number 951 (face-up Taiten in your G zone) = 0, and since gfix-engine-3 a count that resolves to 0 chooses
nothing (as the exe: request max 0). The 11-21 scenario "retire" was the false pass (0 read as "all").

### Re-audit notes (read before the C2 re-audit pass)
- BT07/005 + S03 #2 "missing retire" in the scenario: a fake pass that is now an honest 0, no regression (commander
  accepted 2026-11-26). Number 951 = 0 on the forced board; a count that resolves to 0 chooses nothing since gfix-engine-3,
  as in the exe. Fights are unchanged (3037 vs 2984 completed). Do not chase it.
- BT08/082 #0 "grant missing" in the scenario: expected, the grant moved to the hidden magia row #2 (filter 918).
- Estelle BT08/025 #1 never completes in fights (0 / 372, as before): its step-0 "Jewel Knight vanguard" condition is never
  true in the generated decks; the forced scenario resolves it.

### 2026-11-26: P3 built in the bench (own flag GC1_P3; Tristen's pack first, testers keep today's Pichan hook)
- Exe fact: query flag +0x606 has NO writer, so the choose test sub_140117d60 runs only in the effect executor's target purge
  (sub_14030e470 0x14030e4fa). Even Resist: the unit can be chosen, the effect does nothing. P3 = the same for the owner's side.
- gc1.c (GC1_P3): ONE mid hook at 0x140117d6e (15 PI bytes after the source NULL test) replaces Pichan's 0x140117dac hook;
  gc1_choose_decide: same controller (+0xC, +0x5C bit 12 flip) -> status 620 or (621 and source in ePosition 13 = trigger
  zone) -> resume 0x140117ddc (blocked), else 0x140117de4 (allowed); other controller -> Pichan column -> 0x140117dc4 (skip
  status 8, still 0xE5), else the game's code. Resumes skip the stolen bytes (rbx untouched). vgdd2_engine.c status_of_effect:
  966 -> 620, 967 -> 621 (GC1_P3). Bench self test 0 failed (8 P3 checks; Pichan 952 checks pass); cl /Zs OK without GC1_P3.
  Patch: bench_genginee/engine_g/p3.patch (gc1.c + vgdd2_engine.c).
- vgsim (bench): engine CONT 966 / 967 -> cont flags owner_resist / trigger_resist (g_test); interp._affectable drops an
  owner_resist unit from its OWNER's effect targets; trigger power to a trigger_resist unit of the trigger's owner = 0.
  tests/test_genginee_p3_20261126.py (the 621 test only checks the description: a trigger-power test is still to write).
- Rows (TCB02 0.1.14): granted hidden CONT rows (action 18): 006 / S03 #1 -> row 2 (966, duration 4), 035 #1 -> row 4 (966,
  duration 4), 009 / S06 #2 -> row 4 (967, duration 1, this unit on VC). Labels stay INEXACT (choosable; costs not blocked).
- Add-on hunks (Tristen's profile only, when the user tests): GC1_P3 in the Tristen profile's CL; status_of_effect hunk
  `#ifdef GC1_P3 if (a == 966) return 620; if (a == 967) return 621; #endif` after the `a == 945` line; gc1.c travels whole
  (install_gc1_cost_pieces already installed there). Testers' profile: nothing (no GC1_P3 = today's Pichan hook).
- In-game steps: notes/sets/g_ingame_test_sheet_20261126.md T2a / T2b / T2c.

### 2026-11-26: P3 PUSHED (engine_g_test sha1 49a5bcde...; vgsim on main), Engorge re-proven with the gate (TCB01 counts
unchanged under "vgsim keyword gate: OPEN"), TCB02 0.1.15 main 3300 / 0 crashes; TCB01/023 #4 369 -> 0 = main's Legion heart
AUTO stopgap (not ours). name_parts fails on builder B's G-BT10 parts (036 "Love", 014 "Blockade"): run_set needs --from.

### 2026-11-26: P7 built in the bench (own flag GC1_P7; Tristen's pack first)
- gc1.c: select place 39 = place 1 (open RC) + tag CGC3; placecrit keeps only pos == e2_chosen_circle(E2_CUR(game())) (the
  ability store's circle list +0xBC0, every circle select fills it; dzbt10_e2.c, number 137's source). No circle / not open ->
  none. vgdd2_engine.c place hook: `*place == 39` -> gc1_place (GC1_P7). Bench self test 0 failed (3 new checks). p7.patch.
- vgsim (bench): mode 0x15 honours place 1 (open RCs only; INFERRED for the exe) and records its picks in
  f.ctx["circles_chosen"] (the store keeps them for the whole resolution; f.sel is overwritten by later selects); free_circles
  place 39. tests/test_genginee_p7_20261126.py.
- Row: G-BT05/007 (+ S05 by make_sp) step 1 = select 0 mode 0x15 zone 0xE place 1 (you), select 1 = D-SS09/001's hand select
  chooser 1 place 39 (the opponent), 902 + call on 0x1C0000, step 2 lock 0x1F0000. BT05 0.1.12.
- Add-on hunks (Tristen only, later build): GC1_P7 in the Tristen CL; place hook hunk
  `#ifdef GC1_P7 if (place && *place == 39 && gc1_place(player, place, cs, &mk_r)) return mk_r; #endif` before the 37 / 38 line;
  gc1.c whole. Testers: nothing. C1 FC01/006 Glendios (tester pack) can reuse place 39 later (port as you go, not now).
- In-game steps: test sheet T3.
