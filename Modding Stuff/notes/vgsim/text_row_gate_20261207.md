# Text-vs-row gate: tools/vgsim/text_row_gate.py (2026-12-07)

**What it is.** One general check. It compares each card's TEXT clauses with what the exe actually READS from the card's
ability rows. It replaces writing one narrow test after each user bug.

**Why it exists.** The why-missed lines of the recent user bugs all say the same thing: vgsim played the row exactly as the
exe would, and nothing compared the row with the card text. The bugs were EB11 Fianna / Rias / Witch, G-CB03 Liddy / Lauris
and G-CHB01/022 Emit Hammer.

```
cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate             # findings (ours + theirs), NEW marked
python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate --gate      # exit 1 on a NEW finding on our cards
python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate --retail -v # calibration on retail (plain cache, never rebuilt)
python -E -X utf8 -m unittest vgsim.tests.test_text_row_gate_20261207           # 24 tests (1 needs VGSIM_POOL=author)
```

- **How rows are read.** Only through vgsim's exe-reading helpers, never through what the spec meant: `interp._pairs` (3 pairs
  plus the 4th pair in the grade slot), `interp.grade_read` with `GRADE_LOWS`, `interp._target_pairs`, the `interp.ZONE_LO`
  zone-low table, and `engine.GRADE_EVENTS` / `OTHER_EVENTS`.
- **How text is mapped to rows.** The same way textcheck does it (`textcheck.rows_of` + `_ab_parts`): each printed paragraph
  goes with its visible row plus the hidden rows that row gives. The row-shape clauses (gb-*, grant-auto) work per card, the
  way the old tests did.
- **Who owns a card.** "ours" = an id in `our_ids()` (output/test_mods cards.json) whose code does not start with D- / DZ- / V-.
  Everything else is "theirs" (retail or the author's): reported, never gated.
- **Baseline.** `tools/vgsim/data/text_row_gate_baseline.json`, keyed "clause CODE #ability". Every entry needs a written
  reason; the unittest rejects an empty one or one starting with "TODO". When the gate prints a key under "no longer found",
  drop it from the baseline.

## Pool state: PROVISIONAL baseline

- Author pool = the cache built **2026-12-06 20:02** = the **1.8.48** install, which is still what I: holds. The Tristen
  1.8.49 run **stopped before installing**: adopt_1335_all.log 09:09 says "STOPPED: check_ccgb_1_8_49 (CC / GB rows not
  carried over)", and data.lpkg is unchanged since 12-06 20:00.
- Nothing was rebuilt and no fight was run.
- After the next real I: install, rerun `--gate` and check the baseline.

## Clauses and calibration

Retail = the plain cache's retail rows: 6163 cards, 1450 vintage + 7689 standard printed rows.
Ours = 7293 printed rows on our cards. "Judged" = rows where the clause's text shape occurs.

| clause | text shape | row read (exe) | retail judged / flagged | ours judged / flagged |
|---|---|---|---|---|
| grade | "grade N or greater / less" | no criterion reads (>=N or >N-1) / (<=N or <N+1) anywhere in the rows (filter pairs 18-23 incl. the 4th pair, selector grade only where `grade_read`, low-9 effect targets, GRADE_EVENTS trigger grade). Flagged only if the row ALSO writes N in a dead grade field, or the sentence searches / chooses "grade N cards" from a zone | 2042 / **0** | 871 / **1** (G-CHB01/022) |
| up-to | "your opponent ... chooses ... call" without "up to" / "may call" | call select (mode 2) chooser has 0x100 (`interp.UPTO`) | 4 / 0 | 9 / 0 |
| call-circle | "to that {RC}" / "those {RC}" / "over that" | call select place 0 / 1 (any RC) | 0 / 0 | 9 / 0 |
| reveal | "your opponent reveals ... call" | action 9 (look) and no action 8 (reveal) | 0 / 0 | 5 / 0 |
| other | "choose ... other / another rear-guard / unit" (select or cost); "if you have (N or more) other / another ..." (kind 5 / 7 condition). Not judged: "... with the same card name as that unit" (other than THAT unit) | the judged entries on RC / unit zones have no "other than this card" low (6, 0xB, 0x55, every ZONE_LO entry with q+0x61d) | 123 / **1** (BT05/020, retail's own same-column low 0xA) | 295 / 2 (both compensated, baseline) |
| cost-count | {CB:N} / {SB:N} / "discard N cards" in any printed cost bracket (granted text too) | the same cost type exists in the rows with other amounts | 2983 / **3** | 1917 / 0 |
| power | {POWER} / {i:11} amounts (U+E071 = the minus glyph) | action 1 amounts + per-X amount2. Flagged only when they disagree BOTH ways; amounts < 500 (dynamic codes) and over-trigger 100,000,000 ignored; "for each / every" skipped | 3354 / **0** | 2184 / 0 |
| legion-1013 | "Legion" in the paragraph | condition kind 1013 (or cond_kind 1013). The game reads 1013 as the author's Bomb-GC count (his vgdd2_engine.c:2000, build base 13.3.5); Legion is 1093 (:1993) | 0 / 0 | **7** (installed rows) |
| ability-missing | the printed card (sets/*/_data/dingdongdb.json: only the entry whose own id is this code's English printing, same card name; "Updated:" errata texts, later reprints under the same key (PR/0250 false positive) and deck-rule lines skipped) | more [AUTO] / [ACT] / [CONT] markers in the printed text than {AUTO} / {ACT} / {CONT} in the card's text (granted ones count on both sides: quotes are unbalanced in both texts) | n/a (no printed data) | **2** (G-TD09/001, PR/0250) |
| cost-only | (none) | a visible ACT / AUTO pays a cost and no row of it (or the rows it gives) has an effect | 0 | **6** |
| engine-param | (none) | a row asks an engine piece for a value the piece's own guard refuses. engine_numbers.DOMAINS names the guard; its allowed set is read from the shipped source every run: 918 in a CONT (gc1_per_zone_perx `stat >= 1 && stat <= 3`), 918 in an effect (GC1_918_STAT_OK) | 0 | **1** (G-BT13/003 #2 The Purge) |
| status-filter-dead | (none) | a card filter (replace pair) on a status the exe asks with no card (`NO_CARD_STATUS`: action 312 -> status 168 next Stride free, from the G Super-rows session's High Flame sweep) | 0 (D-SS10/001 uses 312 without a filter) | **4** (G-BT09/037 #0, G-CHB01/040 #0, G-BT13/073 #1, G-EB03/019 #1: the owner is clearing the first three) |
| cont-inert | (none) | a CONT row (or a hidden row only action 18 gives) uses an action that is neither an exe status (data/exe_actions.json, action -> status table) nor claimed by any engine piece: the exe's one-shot actions do nothing in a CONT | 0 | 0 |
| number-dead | (none) | a condition >= 1000 / action / event >= 900 that no piece of the shipped engine source claims (engine_numbers.claims) | 0 | 0 |
| number-alias | (none) | a number vgsim reads alike with others in one branch while the shipped engine sends them to different pieces (engine_numbers.alias_splits) | 0 | 0 |
| gb-g-zone | {GB:N} anywhere in the card text, ability without a GB header | condition kind 7 on 0x470002 alone | 39 / 0 | 1569 / 4 (ALLOWED, baseline) |
| gb-doubled | (none) | GB header + kind 7 on 0x470002 >= the GB level | 0 | 0 |
| grant-auto | (none) | action 18 gives a row with trigger events (must be 88) | 187 / 0 | 240 / 0 |
| gc-grant | (none) | a GC row (trigger event 6 placed on GC / 26 intercepts / 311 G guardian, or a header circle 3 GC / 22 G guardian: 16 bits per code, two per field) gives a row (88 / 25 / 65) to a target other than 0x210000 / 0x230000 (section "PR/0316 Bellog and the gc-grant clause") | 9 rows / **0** (all to the guardian itself) | **11** (Bellog fixed -> 10 open) |

### Dropped or narrowed after calibration (each flagged many retail rows)

**Dropped**
- "you may pay the cost" needs flag 0x10000: 290 retail cost-AUTOs lack it (super_fix64). Not ported from textcheck.

**Narrowed: grade**
- The plain "the exe reads no grade" check flagged **163 of 2042** retail rows.
- Retail writes many grade clauses as action amounts, events or condition kinds:
  - action 74 amount 1 = "cannot call grade 1 or greater to {GC}"
  - action 76 amount 2
  - event 0x32 / 0x5C / 0x42
  - condition 106 count 3
  - per-X action 103
- The check also flagged **403 of 871** of our rows: G reminder texts and grants.

**Narrowed: up-to**
- The general form (a 0x100 pick with no "up to" in the paragraph) flags **329 of 4293** retail pick rows.
- Kept: only the opponent-call shape from test_text_call_shape.

**Narrowed: reveal**
- The general form ("reveal" + action 9 without action 8) flags **268 of 327** retail rows.
- Kept: only "your opponent reveals ... call".

**Narrowed: other**
- The plain check (any "other unit" with no exclusion anywhere in the rows) flagged 76 retail rows.
- Retail builds "other" into per-X actions 55 / 107 / 315 and events 0x50 / 0x61.

**Narrowed: textcheck's own rules**
- Plain CB/SB compare: 79 retail rows. Plain power compare: 146 retail rows. Both are mostly costs or powers that sit in a
  later {COST}, a hidden row or another action.
- Kept as contradiction-only clauses.

## Findings on our cards (installed 1.8.48 rows)

| key | verdict |
|---|---|
| legion-1013 G-BT03/053 #0, G-BT04/102 #0, G-BT05/058 #0, G-CB01/015 #0, G-CB04/030 #0, G-CB04/031 #0, G-CB04/039 #0 | **REAL; fixed in the specs and test mods, not installed.** Each spec held a flat `"steps[0].conditions[0].kind": 1013` from the Super import, which renumber_cond_1013.py (2026-11-23) missed. In game, his `mk_compare` treats count_compare 0 as `>=` and these rows have count 0, so "if your vanguard is Legion" was **always true**. Another session changed the 7 specs to 1093 and rebuilt their test mods at 09:49-09:51; gate 4 (overlay) passes them now. The installed rows keep 1013 until the next install. The 40 sets' `_data/import_super.py` that still emitted `else 1013` now emit 1093 (2026-12-07; their `THEIR_CLASH_CONDS` 1013 is the Super mod's own number, kept). |
| grade G-CHB01/022 #0 Emit Hammer Dragon | **REAL, fixed in the build**: deck select 0x50001 grade 1 >= on low 1, so the exe ignores the grade. vintage_g_chb01 0.1.14 (pair 18 / 1) is built but not installed (1.8.49 stopped). Not in the baseline: the gate passes once the build is overlaid (gate 4 does that). |
| gb-g-zone G-BT09/001 #1 #2, G-BT12/006 #2, G-BT12/S04 #2 | baseline: card-fixer-3's reviewed ALLOWED list from test_gb_shape |
| other G-CB02/027 #0, G-CB02/039 #0 | baseline: compensated count. The condition is (2+ rested Ripple units AND this unit standing) OR 3+; the unit attacks rested, so 3 = itself + two others |

## Findings on theirs (report only, never changed)

**Grade**
- DZ-BT10/010 #1 (+ FFR10 / SEC04 / SR22) "grade 3 or greater": no grade read.
- DZ-BT11/DSR01 #1 "grade 3 or greater": no grade read.
- DZ-BT11/048 #1 (+ FR14) "grade 1 or greater": the exe reads only grade == 0.

**Other**
- D-BT13/EX40 #1, D-PR/1306 #1: "choose one of your other rear-guards" on 0x30007 / 0x300f3.
- BT05/020 #0: retail, low 0xA.

**Power**
- DZ-BT05/EX02 #2: text 5000, row 10000.
- DZ-BT10/020 #1 (+ FR02, SR05): text 10000, row 5000.
- DZ-BT12/040 #0 (+ FR38, SR37) and DZ-BT13/035 #0 (+ FR10, SR12): text 5000 + 15000, row 5000 + 10000.

**Cost-count** (18 rows)
- Shape: CB / SB printed once, paid twice. Mostly DZ-BT09 / DZ-BT12 EX / MSR and D-PR/1390-1494, plus retail D-BT05/024 and
  D-BT10/035.
- Likely alternative-cost steps. If one of our cards uses that shape it will need a baseline reason.

**gb-g-zone**
- DZ-BT12/001 #1 (+ FFR01 / SEC01 / SR01): the same 4 rows the old test listed as the author's.

**DZ-SS11/025: not reproduced.**
- A filter pair reads grade >= 3 (0x20012 / 3, OR-joined with the Meteorite pair), so the exe has the grade.
- The dead grade field (3 >= on low 0xA4) is redundant.
- Today's earlier scan was not seen here.

## Folded tests: same hits on the 12-06 cache

Each old test's function was run on the same pkl and its keys compared with the new clauses:

| old test | old hits | new clause | new hits |
|---|---|---|---|
| test_gb_shape `offenders` | 8 raw: 4 ours (ALLOWED) + 4 DZ-BT12 | gb-g-zone | the same 8 |
| test_gb_shape `doubled_gates` | 0 | gb-doubled | 0 |
| test_grant_shape `findings` | 0 | grant-auto | 0 |
| test_text_call_shape `findings` | 0 | up-to / call-circle / reveal | 0 |

- test_gb_shape's third test (1095 counts the G unit on VC) is a vgsim behaviour test, not a text check, and stays.
- The old tests are left in place.

## Gate wiring: output/addon/gates_1_8_50.py

**What it adds.** gates_1_8_49.py + gate 4.

**Where its rows come from.** The author install, plus every built output/test_mods set that has a card this add-on folder
ships (data/addon/cards/*.json codes, D- / DZ- / V- excluded). That makes **61 mods** for the 1.8.49-T folder, so a fix in any
shipped set is seen, not only the C3 list.

**How it runs.**
- `lane.py run heavy -- python -m vgsim.text_row_gate --gate`, with `VGSIM_POOL=author` and that list as `VGSIM_EXTRA_MODS`.
- It is a subprocess because carddb reads VGSIM_* at import.
- Loading takes ~15 s with the 61 overlays. The first run after an install also rebuilds carddb_author.pkl once (heavy lane).

**Verified end-to-end** on the built 1.8.49-T add-on folder:
- Gates 1-3 OK.
- Gate 4 FAILED on exactly the 7 legion-1013 rows; Emit Hammer passed through its 0.1.14 overlay.
- After the 7 specs were fixed and rebuilt (09:49-09:51), the same overlay passes (ours: only the 6 baselined keys).
- Exit code 1. The exit code passes through lane.py (checked with a light-lane `sys.exit(3)` job).

**Shortcut.** A test mod older than its spec shows the old row. A false fail means: rebuild that set's test mod (vgsim needs
it anyway).

**TRAP for the next make_scripts.** make_scripts_1_8_49.py builds each version's gates file from the previous one by text
replace. A make_scripts_1_8_50 / _51 that copies gates_1_8_49.py would drop gate 4. Copy gates_1_8_50.py instead; its
docstring says so.

## Number check: tools/vgsim/engine_numbers.py (added 2026-12-07 after the 1013 bug)

**Why.** The 1013 bug was a number problem, not a text problem. The author took 1013 for his Bomb-GC condition, ours moved
to 1093, but rows kept 1013 and vgsim kept reading it as Legion. So every fight looked right.

**What it reads.** The assembled add-on engine source the pack ships: `output/addon/engine_<ADDON_VERSION>/src`, from
make_addon_engine.py (vt123 today), or `VGSIM_ENGINE_SRC`.

**What it gives.**
- `claims()`: {(space, n): pieces} for conditions / actions / events / filters. Sources:
  - code: `kind == N`, `action == N`, `ev == N`, and ranges `kind >= A && kind <= B`;
  - `#define *COND* / *ACT* / *EV* / *FILTER* N`;
  - the pieces' header docs ("condition 1013  the Bomb markers ...").
  A vgdd2_engine.c dispatcher line counts for the piece its comment names. vt123: 1060 claims.
- `alias_splits()`: vgsim branches (`kind in (...)`, `a in (...)`, `tev in (...)`, `t in (...)`) that read several numbers
  alike while the shipped engine sends them to different pieces.
  - Not counted: branches gated by engine_at_least / g_test / our_action, and branches whose body uses the variable again
    (actions 454 / 561, filters 190-206 via `_dz12_filter`).
  - On the old code it found exactly `kind in (1093, 1013)`. Today: 0.

**Gate clauses.**
- number-dead and number-alias run on every row.
- 0 findings on retail, ours and theirs, with and without the 61-mod overlay.
- They are guards for the next renumber.

**vgsim fixes.**
- interp.py: from engine 10.6.185, condition 1013 = his Bomb-on-GC check (n 0 / 1, compare default `>=`); 1093 = Legion.
- The CONDITIONS table entry for 1013, audit.py's piece map and scenario.py's Legion setup no longer treat 1013 as Legion.
- Tests: test_codes_m3 `test_legion` and test_stride_legion now use 1093. New test_standard_gaps
  `test_bomb_gc_1013_is_not_legion`. 4 EngineNumbers tests in test_text_row_gate (24 tests, OK).

## Gear Chronicle user report (2026-12-07, played on 1.8.50-T / engine vt125)

**Owner.** The card fixes belong to the session "G Super-rows work: Gear fixes + build Heritage" (local_4e459603), which had
them staged before this report reached me. I backed out:
- The three specs I had edited are restored to their original content.
- vintage_g_td09 0.1.5 / vintage_g_bt12 0.1.16 were rebuilt from those restored specs, so test_mods match the specs again.

| card | in game | why vgsim missed it | now caught by |
|---|---|---|---|
| G-TD09/001 Metapulsar, Huang-long | the AUTO does not exist | it had no text and no row (the import kept 3 of the 4 printed paragraphs); vgsim plays only rows that exist, and nothing compared the card with its printed text | **ability-missing** (red on the installed rows) |
| G-BT12/009 + S07 Chronodragon Gearnext | the ACT pays SB1 + a G zone flip, nothing happens | the granted row was a text row (labelled INEXACT, shipped); vgsim played the ACT exactly as built | **cost-only** (red on the installed rows) |
| G-BT14/014 Chronojet Dragon Z | the alternative Stride cost is never offered | engine path: the I: log shows the 623 found 12 times and no offer, so gc1_p2_offer rejected the hidden row's ability object (vgsim models the source, not the live object) | the owner's gc1.c fallback (engine_g_test, 14:46, not built yet) logs which check failed |
| G-BT14/005 Chronovisor Heritage | does nothing | parked as text only, "waiting engine piece" (extra turn + skip ride + Stride at main phase): a known gap, not a vgsim miss | parked list; being built by the owner |

**Same shapes elsewhere (open, reported to the owner):**
- cost-only: G-FC04/036 #1, G-CB07/002 #1 + S01 #1, G-CB07/013 #0. Each pays a cost and does nothing.
- ability-missing on PR/0250 Harmonics Messiah was a FALSE POSITIVE: the printed card has only Stride + all clans. The extra
  AUTO came from a later reprint entry under the same key. Fixed in official().

They are NOT baselined, because they are bugs: gate 4 reports them as NEW until fixed.

**Fixed later on 2026-12-07 (cost-only session, started by local_4211bf78).** Each card took one of two branches. Built:
vintage_g_fc04 **0.1.8** and vintage_g_cb07 **0.1.13** (test_mods). The test is `vgsim/tests/test_g_cost_only_rows_20261207.py`,
one test per card. Every test fails on the old rows (checked by putting the old shapes back in memory).

| key | branch | what changed |
|---|---|---|
| cost-only G-FC04/036 #1 Gundreed | **pays nothing** (text only, INEXACT, parked) | Its effect gives the vanguard an AUTO from the GC with action 88. A G guardian's 88 grant dies once the guardian leaves the GC (replay 165938, Kundalini G-FC03/047; vgsim `Engine.grant_alive`). Guardians leave at the retire stage, before the close step's 417. PR/0316 Bellog's identical row, run in vgsim, does nothing; with Bellog kept on the GC it fires. Retail never grants from the GC to another unit (all 11 retail GC grants target the guardian itself). Row #1 is now the house text row `D-BT05/039#1`, and `G-FC04/036#1` is in notes/sets/g_parked_abilities.json. |
| cost-only G-CB07/002 #1 + S01 #1 Tirua | **built** | The ACT's grant is back: action 18 on this unit, duration 1 (as all 21 retail ACT 0x210000 / 18 grants). It gives hidden CONT #3, built on the retail granted-CONT row DZ-BT01/049#1: target 0xC0007 (your front row) + part 506 Chouchou, action 334 (status 1 Power per open RC, as DZ-LBT01/097), amount 1, amount2 5000. The Super's action 1000 and part 774 are gone. 334 has no retail CONT use, but 50 other per-X status-1 actions do. |
| cost-only G-CB07/013 #0 Glister Emeral | **built** | The grant is back: action 88 on the chosen vanguard (0x1b0000, duration 1) gives hidden #2 (Super 17676#2). Its step 1 uses gc1.c 1094 count 0x1102, cmp 5 (two ReturnHand 0x11 records) instead of the Super's 808. The call select is mode 2 (0x10002); the Super's 0x10001 would choose a card and call nothing. Triggers 5 / 186 are retail (186 = D-SS03/001 "when your G unit Strides"; vgsim's heart hears it). The giver sits in the heart or soul, so `grant_alive` keeps the grant. Both triggers are tested in vgsim (Stride with Glister as heart; ride over Glister). Risk: the row keeps the Super's circle VC, while retail "rode upon" rows carry no circle. vgsim triggers it from the soul; the exe site is not traced. |
**Gate, author pool + vintage_g_fc04 / vintage_g_cb07 / vintage_pr05 overlaid:** 60 findings before, 56 after.
- Gone: exactly the four cost-only keys.
- Nothing new: number-dead and cont-inert accept 334 and 1094 against the shipped engine.
- text_only_gate passes both sets.
- The new tests: 6 OK on the plain pool and 6 OK on the author pool.
- Seen, not mine: test_g_gaps_cb07_20261129 `Tirua.test_built_row_is_dead` is stale. It expects #2's old event 16, but the
  spec's #2 already used retail event 11 before this fix. `Rides.test_trois` needs vintage_g_cb05 overlaid.

**Same dead shape, not fixed (not one of the five):** PR/0316 Lizard Soldier Bellog #0 gives the vanguard an AUTO from the GC
with 88 (event 417 + 1077) and is closed "exact". By the giver rule it never fires, and since it has no cost, no gate clause
sees it.
- A clause candidate: an 88 / 25 / 65 grant from a GC row (event 6 / 311, circle 3 / 22) to a target other than 0x210000
  / 0x230000.
- G-RC01/033 + PR/0379 Rulen ("when this unit intercepts ... until end of that battle") left the grant out and is marked
  INEXACT.

## "vgsim allows what the engine refuses" (G-BT13/003 The Purge, user 2026-12-07)

**The bug.** The CONT path of action 918 counts only stats 1-3. The Purge's drive (23) got nothing, so the row's drive -3
stood alone and the card strode with 0 drive. vgsim gave the drive. The card fix belongs to the "G Super-rows work" session,
which also gated vgsim's drive on PZ_DRIVE_MARK at 15:20.

**What catches this class now:**
1. **engine-param (gate).** The guard is read from the C source: `guard_values` evaluates the condition for every value,
   with other names' comparisons taken as true. A row whose value the guard refuses is flagged, and a widened guard is seen at
   once. The registry is `engine_numbers.DOMAINS`. Today it holds the only two value guards in the shipped engine (a survey of
   `*_OK(` macros and `x >= a && x <= b` lines on row fields). A new piece with a value guard gets one entry.
2. **cont-inert (gate).** For CONT rows: an action no one applies in a CONT. Retail never does it.
3. **vgsim parity test.** `EngineParam.test_vgsim_918_cont_matches_the_modelled_engine` runs vgsim's own CONT code for every
   stat 0-31 and compares with the guard of the engine vgsim models (`engine_numbers.modelled_src`: the installed DLL's
   source on the author pool, engine_g_test otherwise).
   - Author pool: green.
   - Plain pool: RED today, a real mismatch. vgsim's G-test mode gives the drive, but engine_g_test/gc1.c still refuses 23.
     It turns green when the owner's gc1.c change lands.

## PR/0316 Bellog and the gc-grant clause (2026-12-07, session started by local_2a4c4fdd; nothing committed)

**The bug.** Bellog #0 (GB1, placed on GC) chose your vanguard and gave it hidden #1 (event 417 "end of the battle this unit was
attacked" + gc1.c 1077 "not hit" -> retire an opponent's REST rear-guard) with action 88. Its `_close` said "exact", but it can
never fire:
- An 88 grant dies once its giver leaves the GC (replay 165938, Kundalini G-FC03/047; vgsim `Engine.grant_alive`).
- Guardians retire at the retire stage, before the close step's 417.
- It has no cost, so the cost-only clause did not see it.

**Fixed, not parked: vintage_pr 0.1.5 (output/test_mods).** Bellog now uses two retail shapes:
- **#0:** event 6 + GB1 (keyword 15). The condition is kind 5 on 0x2002c, "your vanguard is in the current battle" (retail
  D-BT07/076#0 "if your vanguard is being attacked"). The effect is 88 to **0x210000** (Bellog itself) of #1, until end of that
  battle (retail DZ-BT06/048#0).
- **#1:** event 47 "put into the drop zone from GC", scope 1, no circle (retail DZ-BT06/048#1, which runs from the drop),
  + 1077 -> select 0x3000e filter 912 1 (REST) -> retire.
  - The battle record still holds at the retire stage: 1077 reads game+0x6B0+0x60 (gc1.c).
  - Not DZ-BT06/048#1's flags 0x10000: that flag makes the AUTO optional, and Bellog's retire is mandatory.
- `_close` is "APPROX" (coverage.py lists it as approx), not exact:
  - The effect runs from Bellog at the retire stage, not from the vanguard at the close step.
  - An effect that removes Bellog from the GC before the damage step makes it fire early (no hit known yet) or not at all
    (Bellog not retired).

**vgsim gap fixed (engine.py `retire()`).** vgsim never ran retail DZ-BT06/048's own self-given event-47 row: `grant_alive`
dropped it because the giver (the card itself) had left the GC. For a GC card, `retire()` now passes the 88 rows the card gave
ITSELF to event 47 (`field_grants`), next to its CONT-given ones (the RC precedent is event 390's `rc_grants`). A row ANOTHER
guardian gave it keeps the `grant_alive` rule. This is INFERRED from the retail shape (7 cards, DZ-BT06/048 / 051 / 077 / 082 /
090 / 096 / 105); no replay or exe trace.

**Tests.** `tools/vgsim/tests/test_bellog_gc_self_row_20261207.py`: 5 OK on vintage_pr 0.1.5.
- The control (DZ-BT06/048 -> soul) failed before the engine change.
- The Bellog cases:
  - Vanguard attacked, no hit: the REST rear-guard is retired and the standing one stays.
  - Hit: nothing.
  - Bellog guards a rear-guard: nothing.
  - No GB1: nothing.
- The first Bellog case needs both the 0.1.5 rows and the `retire()` change. The three "nothing" cases only guard against
  over-firing (a dead row passes them too). None was run on the 0.1.4 rows.
- Also OK: test_rules, test_softness_20261205, test_codes_m3 and test_text_row_gate_20261207.
- test_interp: all OK except `Coverage.test_every_implemented_code_has_a_test`, which listed hundreds of codes when run with
  only these modules. Not checked on the full suite; this change adds no condition, action or event number.

**The new clause gc-grant (`card_clauses`, unit test `FoldedRowShapes.test_gc_grant_to_another_unit`).**
- It flags a row that hears a GC event (6 placed on GC, 26 intercepts, 311 a G guardian's guard-step row) or sits on circle
  3 (GC) / 22 (G guardian), and gives a row (88, or delayed 25 / 65) to any target other than 0x210000 "this unit" /
  0x230000 "this card".
- A circle field holds two 16-bit codes (hand_encodings writes "circle": "0x20001" = VC + RC), so both halves are read.
- The message names the given row's events. Such a row is live only if it fires before the retire stage.
- Retail `--retail`: 0. There are 9 retail GC grants (7 cards + 2 FR reprints, plain cache) and every one gives the row to the
  guardian itself. The brief said 11. The author pool with our test mods overlaid has 11 such self rows (event 6 / 88 /
  0x210000); the 2 extra rows were not traced to their cards. The plain retail cache has 9.
- Retail event 26: no row gives anything from an intercept.
- Ours (author pool + every built `vintage_*` test mod): 11 before the rebuild (Bellog included), **10 after**.
  `--gate` is RED on them, which is intended. They are not baselined: each needs its owner's review.
- Theirs: 1. The author's DZ-BT09/067 Utsusemikuuya #0 gives #1 (event 47) from the GC to a chosen unit (0x1b0000): the same
  shape as the "order-dependent" rows below, in his own card. Report only.

The last column is a first guess from the event numbers only; the card texts were not read.

| card | row | gives | given row's events | first guess |
|---|---|---|---|---|
| G-BT03/077 Emissary Crow | #0 (event 26) | #1 -> 0x1f0000 | 47 | order-dependent |
| G-BT06/014 Headstrong-battle | #2 | #3 -> 0x1b0000 (chosen) | 446 (attacked, start of guard step) | dead (a later battle) |
| G-BT06/018 + S10 Hoop Master | #2 | #3 -> 0x6b0000 | 70 | check |
| G-BT10/014 Blockade Ganga | #1 | #2 -> 0x1b0000 | 47, 144 | order-dependent (guardians retire one by one) |
| G-BT10/036 Tamanoi (circle 3) | #2 | #3 -> 0x5f0006 | 47 | order-dependent |
| G-FC03/034 Hougen Wing | #1 | #2 -> 0x1f0000 | 47 | order-dependent |
| G-FC03/047 Kundalini | #1 | #2 -> 0x1b0000 | 45 | dead (the replay case itself) |
| G-FC04/029 Ellise | #1 | #2 -> 0x1b0000 | 304 (close step, not hit) | dead (Bellog's case) |
| G-FC04/047 Spangled | #1 | #2 -> 0x1b0000 | 47 | order-dependent |

Not in the clause: event 283 "placed on GC from your hand". No retail row uses it to give a row. Ours: TD13/012 Cider
88 -> chosen (author pool), G-CMB01/012 Ender 65 -> 0x20001, G-BT08/033 Nobelium 25 -> 0x250000. Add 283 to `GC_EVENTS` if
an owner confirms these are dead too.

**Rulen (G-RC01/033 #0, PR/0379 #0): same text, same fix (done later the same day, on the go-ahead).**
- Before: the Super's grant was cleared, which left event 26 "intercepts" + GB1 + a "choose one of your vanguards" select with
  no effect (INEXACT, did nothing, no park entry).
- Now Bellog's rows from Rulen's own Super rows (15156#0 / #1, byte for byte Bellog's 26032 rows apart from the trigger):
  - #0: event 26 + GB1 + kind 5 on 0x2002c -> 88 to 0x210000 of #1. The unit is already on the GC when 26 fires (vgsim's
    intercept move puts it on the GC before event 26), so the self grant is noted from the GC.
  - #1: event 47, scope 1 + 1077 -> retire a REST rear-guard.
  - Both rows are `_close` APPROX, for Bellog's reason.
- Built: vintage_pr06 **0.1.16**, vintage_g_rc01 **0.1.11** (output/test_mods). text_only_gate on g_rc01: 0. The gate has no
  finding on either Rulen.
- Tests: `test_bellog_gc_self_row_20261207` now also runs the four cases for each Rulen (intercepting from FL): 13 OK with
  `VGSIM_EXTRA_MODS=vintage_pr,vintage_pr06,vintage_g_rc01`.
- PR/0316, PR/0379 and G-RC01/033 all ship in the vintage add-on (1.8.50 author state), so the next pack needs the three
  builds.

## Follow-ups (not done here)

1. **Remove the three folded one-off tests** if their owner agrees (keep test_gb_shape's 1095 test).

(Done 2026-12-07: the 40 `import_super.py` copies now write 1093 for "your vanguard is [Legion]".)

## Limits

- **Grade missing with no dead field and no pick sentence** (e.g. a missing grade on a condition) is not caught. The broad
  form flags 8 % of retail grade texts.
- **Ownership by code prefix.** BT16 / TD14 / TD16 are in our_ids but now ship in the author's package. A change he makes to
  them could show as a NEW finding on "ours".
- **Sentence-level text mapping**, so a clause can miss when one paragraph holds two picks, or when a G text does not split into
  paragraphs (the row-shape clauses work per card for that reason).

## 2026-12-08: clause p2-no-labels (user bug: Dragfall, Luard)
User screenshot (1.8.51-T): Luard's Stride showed "Select the cost to pay" with no options. Engine log: "P2 alt Stride cost:
labels of card 26407 from card 26408's row #2: NONE (the choice has no options)". The 1972 offer reads its two option labels from
the OFFERED row's choice rows (gc1.c gc1_p2_label_cb -> choice_row_lookup); 5 cards had no spec "choices": G-BT14/008, /S03,
G-BT12/066, G-EB02/020, /S11. New clause p2-no-labels in clauses() (red on exactly those 5, then 0). Why missed: vgsim pays the
P2 cost without a choice screen, and no clause read the choice rows. Fix: notes/handoffs/g_p2_labels_20261208/add_p2_labels.py
(option 0 = the normal discard, option 1 = the card's cost, as G-BT14/014), sets rebuilt (g_bt14 0.1.27, g_bt12 0.1.18,
g_eb02 0.1.17), the 5 cards hot-written on I: with tools/addon/fix_card.py (14:02-14:06, labels 4104-4113). Tristen-only sets:
the testers' pack does not ship them.
