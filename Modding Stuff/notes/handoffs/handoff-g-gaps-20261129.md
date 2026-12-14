# Hand-off: g-gaps (every text-only G ability gets built) - kept current

Last update 2026-11-29 ~11:00 (session g-gaps, started by commander `local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d`).

## State in one look
- Plan: `notes/sets/g_gaps_plan_20261129.md` (section 1 Gyze / Zeroth Dragons, 2.1 no-engine groups M1-M9, 2.2 engine pieces,
  2.3 order). Sent to the commander 2026-11-29 with the Gyze design question (plan 1.4). **No answer yet.**
- Freeze still on (no "1.8.32-T packed" message yet): nothing written under `output/test_mods`, `tools/addon`, the park file,
  the live engine sources, no set specs, no heavy lane. Everything so far is in the bench.
- Nothing pushed, nothing committed, no park key removed, no set rebuilt.

## Commander's decisions (2026-11-29, after the plan; word for word in substance)
- **YES to the real double-faced Gyze**: Neon Gyze 26400 = front / code G-BT14/001, Gyze 26401 = back. Plan order approved.
- 1. ONE change, never half: FLIP_PAIRS reversal + code / data swap + the 5 pieces (G1-G5) + T1 + vgsim mirror land together, in
  a pack AFTER 1.8.32-T (which ships with the view-only pair {26401, 26400}). Do not touch main's FLIP_PAIRS until "packed".
- 2. Saves and decks are kept: before shipping, a save convert like `tools/mod_pipeline/save_convert_1303.py` (own backup, marker
  file, refuses a 2nd run) for 26401 in G decks / deck library / collection of every slot. Do NOT guess Neon Gyze's deck rule
  (copies, main deck): take it from the printed card / comprehensive rules and tell the commander what the convert should do
  with existing Gyze copies (the commander asks the user if it is a judgment call). Also check CPU recipes, shop decks and the
  Decklog import map for 26401.
- 3. 26401 as a back id: in no pack and no deck (copies 0, deck_limit 0, code outside the pack prefixes); Neon Gyze takes the
  pack slot; make_tester_addon's flip_faces guard must keep passing.
- 4. Exe-side pieces that vgsim cannot prove: list them in this hand-off as "needs Tristen's in-game check" with what to look for.
- Importer maps / hand rows with no engine code: go ahead IN THE BENCH, batched per set so each set is rebuilt once. The
  commander messages when 1.8.32-T is packed.

## Needs Tristen's in-game check (fill as pieces are built; none built yet)
| piece | what to look for |
|---|---|
| Zeroth hidden row (event 1955 on circle 23 + exe action 164 on the whole G zone) | after a Zeroth Dragon's turn ends, the G zone is empty and the cards show as removed; no freeze at end of turn |
| Dust (203 / 197 / 300 / 205 on 0x18000E) | the opponent's units show power 1 and grade 1 until end of turn and their AUTO / CONT do not work; grade 0 units also become grade 1 |

## Built and proven (bench only, checked by the tools)
Bench `Modding Stuff/bench_ggaps` (vgsim + engine + addon; `engine_g` = copy of output/engines/engine_g_test, base `.base_engine_g`).
| what | where | proof |
|---|---|---|
| Row lab: a spec row (from / steps / entries / clear / set) -> real row bytes (modtool.build_ability) -> vgsim ability on a db card | `bench_ggaps/vgsim/tests/rowlab.py` | used by the tests below |
| Zeroth Dragons "when it returns to the G zone, remove your G zone" = hidden row `REMOVE_GZONE` (from BT01/073#0, circle 23, event 1955, action 164 on 0x470001) | `bench_ggaps/vgsim/tests/zeroth_rows.py` | `test_g_gaps_zeroth_20261129` 5 tests OK |
| Dust G-BT14/003 + SR04 #1 = row `DUST` (203 power 1, 197 / 300 abilities lost, 205 grade 1 on 0x18000E; damage <= 4 on 0x7000E -> 26 on 0x2000E) | same | same (both damage branches) |
Run: `cd bench_ggaps; $env:VGSIM_G_TEST='1'; python -E -X utf8 ..\tools\lane.py run light --who g-gaps --targets bench_ggaps -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_zeroth_20261129`
Weak spot: the Dust test asserts power / grade / damage, not yet that CONT / AUTO abilities are really off (tighten it).

## Next steps (in order)
1. On "packed": put `REMOVE_GZONE` as a `_marker` row in `HIDDEN_OWN` and fix the #0 `_close` to exact in the hand_encodings.py of
   g_bt13 (001, 002), g_eb02 (001), g_eb03 (001), g_bt14 (002, 003; SR01-SR06 come through reprints), g_cb07 (001); Dust into
   g_bt14 `OWN["G-BT14/003"][1]`; apply_hand, run_set with a version bump (heavy lane), forced probes on the built sets, then
   remove the park keys (dated backup of the park file first).
2. Megiddo (zone 0x330001 for hand + drop, drop their 905; grant row = Super 17044#2), Zoa (203 for power 99999, their 1303
   out; call needs a circle select), Stark (stand at end of its battle while it attacked < 3 times; find the per-unit attack
   count condition) as rowlab rows + tests, same file.
3. Gyze: wait for the commander's answer (reverse FLIP_PAIRS + data swap, or third id). Pieces G1-G5 + T1 are listed in plan 1.4.
   T1 facts found: trigger effects are one act class per type (FightActAbilityCritical/Draw/Front/Heal/Over/StandTrigger, made
   in trigger_check_update 0x1400cb720 states 8-13); exe statuses 120 TriggerPower, 126 "no trigger power" (action 250) and 227
   "...AppendAll" (action 403) already exist: read where the acts test 126 / 227 before writing a hook.
4. Importer maps M1-M5 in `sets/g_bt01/_data/import_super.py` (template), then the 2017 set copies.
5. Piece R, P2, ... (plan 2.2).

## Numbers used so far
None new. Rows use only the exe's numbers and ours already shipped (event 1955 needs DD2_GFIX, in the Tristen add-on).

## For the commander's next pack
Nothing yet (no set version changed, no engine piece, no park change).

## Scratch (rebuildable, may be cleaned)
`H:\claude\claude\f8bf8e44a78c3aa1\30946025-c923-4c38-afb5-151f324d99ee\scratchpad\`: parked_rows.tsv, parked_texts.json,
parked_tokmap.json, super_row.py / super_find.py (decoded Super rows by code / number / value / name), decode_A.md (actions,
905 / 912 / 938 helpers, lock recipes), decode_B.md (conditions, event-499 catalogue, filter 9, name parts). If the scratchpad is
gone: rerun the two decodes from the plan's method, or ask the commander. **Copy decode_A.md / decode_B.md into
`notes/sets/` before relying on them long term** (not done yet).

---
## Update 2026-11-29 afternoon (second g-gaps session, the take-over; still BEFORE the "packed" message)
Freeze kept: nothing written under `output/test_mods`, `tools/addon`, the park file, the live engine sources, no set spec, no heavy
lane. No park key removed, no set rebuilt, nothing pushed / committed. All work is in `bench_ggaps`.

### Built and proven in the bench since the first section (checked by the tools; 8 bench tests OK)
| what | where | proof |
|---|---|---|
| Megiddo G-BT13/002, G-BT14/SR05, G-CB07/001 #1 = `megiddo(base)` (2 rows: #1 + the granted exchange AUTO) | `bench_ggaps/vgsim/tests/zeroth_rows.py` | `test_g_gaps_zeroth2_20261129` Megiddo: CB2, 5 cards from hand AND drop each to its own RC, +5000, the attacker exchanges after its battle |
| Zoa G-EB02/001, G-BT14/SR06 #1 = `zoa(base)` (3 rows: #1, CONT cannot be chosen + power 99999, AUTO hit a vanguard -> you win) | same | Zoa: draw, call with a circle choice, power 99999, unchoosable, the hit ends the fight (winner = you) |
| Stark G-EB03/001, G-BT14/SR03 #1 = `stark(base)` (3 rows: #1 drive -2 + two granted AUTOs: stand again while it attacked < 3 times; 3+ -> cannot attack) | same | Stark: drive -2, stands after attacks 1 and 2, stays {REST} after the 3rd, no 4th attack even if stood |
`base` = the row number of the printed #1 on the card (1 on the real cards); hidden rows go at base + 1 ... so in the sets they
are `HIDDEN_OWN` rows 2 (, 3) BEFORE the `REMOVE_GZONE` marker row. All data: exe numbers + ours already shipped (901
winaction.c for "the opponent loses" = their 424; exe condition 86 "this unit attacked <cmp> N times this turn"; 0x6B the units
this ability called; zone high 0x33 hand + drop). Stark is `_close` near (stands again at the end of its battle instead of
never resting). A row's 2nd step does NOT run when its 1st step's condition is false (vgsim; assume the exe too): one row per
condition.
Run: `cd bench_ggaps; $env:VGSIM_G_TEST='1'; python -E -X utf8 ..\tools\lane.py run light --who g-gaps --targets bench_ggaps -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_zeroth2_20261129 vgsim.tests.test_g_gaps_zeroth_20261129`

### vgsim change in the bench (to push with the rows)
`bench_ggaps/vgsim/engine.py`: action 52 (status 24 CannotAttack) given by an EFFECT for a duration is now a timed unit status
(`UNIT_STATUS_ACTIONS[52] = "cant_attack"`, read in `_attack_moves`); before it was modelled for CONT rows only. Exe fact
(generic status case 0x1402f60dc), no engine code.

### Importer maps M1-M5 (bench importer; 58 parked keys now import, 0 regressions)
`bench_ggaps/importer/`: `make_importer.py <set folder>` patches THAT SET'S OWN `import_super.py` copy (the copies have drifted:
G-FC04 has its own G guardian maps, G-BT10 an older 905 rule) into `out/<set>/import_super.py`, which writes
`out/<set>/super_hand.json` / `super_rows.json` / report (nothing in `sets/`). `run_all.sh` = all sets + `diff_hand.py`
(newly imported / newly flagged / changed vs the live draft, `*` = parked key). `force_new.py [set ...]` builds every newly
imported parked row with the real build tool (rowlab), puts it on the card of the set's vgsim overlay and forces it once.
Maps in it: M1 cond 369 (4 -> 1011, 0 -> 1340); M2 cond 808 counted on your results (4 -> 1090, 20 -> 1080, 22 -> 235, 41 / 105
-> 61, 49 -> 133), 890 -> 1085, 1344 -> 1080, their 1340 -> 1077, 892 single-battle mask -> 1125 ==; their 1001 / 1013 / 1061
flagged by name; M3 sub-events 0x2FA 41 / 42 -> 944 / 945, 0x2FC 9 / 12 / 21 -> 1961 / 1955 / 1962, the carrier in filter slot
2; M4 filter 9 0x28000002 -> 911, 0x2A00000N -> filter 8 = 200 + N, zone low 0x68 -> 0xED; M5 905 -7 (masks 10 / 40 / 34 ->
zone highs 0x33 / 0x5E / 0x7D), 905 -10 dropped, 905 hi 2 -> place 37.
Result (out/run_all.txt, out/force_new.txt), parked keys newly imported / forced:
| set | parked keys newly imported | forced: resolved or applied | condition false on the probe board | SP twin not built in the bench |
|---|---|---|---|---|
| G-BT13 | 22 | 13 | 007#1 011#1 022#2 034#1 098#2 | S01 S03 S07 S11 |
| G-BT14 | 15 | 12 | 088#0 | S10#0 SR05#1 |
| G-CB07 | 8 | 6 | 002#2 | S01#2 |
| G-EB02 | 8 | 3 | 002#2 026#0 | S04#0 S04#1 S07#1 |
| G-EB03 | 5 | 3 | 061#0 | S09#1 |
0 crashes, 0 unknown numbers. "Condition false" = the generic probe board did not meet the row's condition (not a failure; each
needs its own forced test before its key is un-parked). SP twins: the live `super_rows.json` lacks their rows, the set's own
re-import writes them. G-BT10 / BT11 / BT12 / CB05 / CB06 / CHB02 / FC04 / TD15: no parked key moved by these maps (only un-parked
rows / SP twins changed); G-BT03, G-RC01, G-TD12 have OLDER importer copies the patch does not fit (6 parked keys: by hand).
NOT in the maps yet (plan 2.1): the event-499 single timings (765, 766, 780, 781 ... -> retail events), filter 9 0x02 / 0x69 /
0x29 forms, 905 -4 / -6, 938 hi 0, 802 causes, M6-M9 hand rows.

### Next steps (in order)
1. On "packed", per set (BT13, BT14, CB07, EB02, EB03 first; each rebuilt ONCE):
   a. put section A-less `make_importer.py` replacements into the set's `import_super.py` (and the template g_bt01), run it;
   b. hand rows: `REMOVE_GZONE` marker + Megiddo / Zoa / Stark / Dust from `zeroth_rows.py` into `hand_encodings.py` (first section
      step 1 lists the codes; SR prints come through reprints);
   c. `apply_hand`, `run_set.py <set> <version + 1 minor>` on a heavy lane (visible Terminal tab), fights 0 crashes;
   d. forced test per newly built row (start from `force_new.py`'s list; the "condition false" ones need a hand-made board);
   e. dated backup of `notes/sets/g_parked_abilities.json`, then remove the proven keys.
2. Push the bench vgsim change (52 timed) + the three test files to main vgsim (`lane.py bench push ggaps`), commander's OK.
3. More maps (the list above), then piece R (this ability's results), P2, ... (plan 2.2).
4. Gyze (commander's 4 conditions, first section). NOT started: Neon Gyze's deck rule still has to be read from the printed
   card / comprehensive rules; no FLIP_PAIRS change, no save convert written.

### Needs Tristen's in-game check (add to the table above when the sets ship)
| piece | what to look for |
|---|---|
| Megiddo | the select offers hand AND drop zone cards together (up to five), each goes to a different RC; a called unit swaps with another rear-guard after its attack |
| Zoa | the called unit shows power 99999 and cannot be targeted; its hit on the vanguard ends the fight as a win (finishing animation as Glendios) |
| Stark | drive check is one card; the vanguard stands again after its 1st and 2nd attack, not after the 3rd |

### For the commander's next pack
Still nothing to ship (bench only). After step 1: the rebuilt sets' new versions + the vgsim push; no engine piece yet, no new
number.

### Tools kept out of the scratchpad
`bench_ggaps/scratch_tools/`: super_row.py / super_find.py (decoded Super rows by code / number / value), parked_rows.tsv,
parked_texts.json, parked_tokmap.json, show_texts.py. decode_A / decode_B are in `notes/sets/g_gaps_decode_{A,B}_20261129.md`.

---
## Update 2026-11-29 ~12:00 (after "1.8.32-T is packed"; user 11:45: engine pieces approved, keep vgsim up to date with all of it)
### Sets rebuilt to output/test_mods (each: fights 0 crashes, text gate 0 unparked, check_refs OK)
| set | version | park keys removed | built but forced test owed (key kept, reason rewritten "BUILT ... forced test owed") |
|---|---|---|---|
| G-BT13 `vintage_g_bt13` | 0.1.1 -> **0.1.2** | 17 (15 by scenario + 001#0, 002#0) | 007#1, S03#1 (condition 1000 not set up), 011#1, S07#1 (other rear-guard's battle), 022#2, 034#1 (235 count), 035#2 |
| G-EB02 `vintage_g_eb02` | 0.1.4 -> **0.1.5** | 7 (incl. Zoa 001#0 / #1) | 026#0 |
| G-EB03 `vintage_g_eb03` | 0.1.3 -> **0.1.4** | 6 (incl. Stark 001#0 / #1) | - |
| G-BT14 `vintage_g_bt14` | 0.1.3 -> 0.1.4 | RUNNING at the time of writing (terminal tab "g-gaps G-BT13 0.1.2") | |
| G-CB07 `vintage_g_cb07` | 0.1.2 -> 0.1.3 | NOT started (importer patched + re-imported; 001 = reprint of G-BT13/002) | |
Park file 388 -> 358 keys; backups `output/backups/g_parked_abilities_20261129_11*.json`; importer backups
`output/backups/g_gaps_importer_20261129_*`.
Pre-existing notes seen again, not from these changes: G-EB02/073 #2 negative check, G-EB03 "cont action 13", the
"delayed row held by a card that moved" lines.

### New tools (main, not bench)
- `tools/mod_pipeline/zeroth_rows.py` = the Zeroth Dragon rows (copy of the bench file; the sets' hand_encodings.py import it).
- `tools/mod_pipeline/unpark_built.py <set> [--apply]` = parked keys whose row is built now, checked against the set's forced
  scenario result; --apply backs the park file up, removes the proven keys, marks the unproven ones.
- `bench_ggaps/importer/make_importer.py <set> --live` = the M1-M5 maps into that set's own import_super.py (backup first);
  `wire_zeroth.py` = the hand-row blocks of G-BT14 / G-EB02 / G-EB03 (already applied).
Live importers patched: g_bt13, g_bt14, g_cb07, g_eb02, g_eb03. NOT yet: the template g_bt01 and the other 2017 sets
(no parked key moves there with M1-M5).

### Still owed
1. G-BT14 0.1.4: read the run, `unpark_built.py g_bt14_divine_dragon_apocrypha --apply`, remove 002#0 / 003#0 (+ SR prints'
   #0 if their reprint rows carry the hidden marker) by hand as for G-BT13.
2. G-CB07: `run_set.py g_cb07_divas_festa 0.1.3` (heavy), un-park.
3. Push bench vgsim (52 timed status + rowlab + the two zeroth test files; the tests should import zeroth_rows from
   tools/mod_pipeline) to main: `lane.py bench push ggaps`, tell the commander.
4. Hand-made forced tests for the "forced test owed" keys.
5. More maps, then engine pieces (R first), Gyze. Nothing of these started.

### For the commander's next pack (1.8.33-T)
Ready: vintage_g_bt13 0.1.2, vintage_g_eb02 0.1.5, vintage_g_eb03 0.1.4 (data only: no engine piece, no new number; all rows
use numbers already in the add-on engine: 901, 1955, 1085, 1080, 1090, 1011, 944 / 945, 1961, 1962, filter 911, zone low 0xED,
place 37). Pending: vintage_g_bt14 0.1.4, vintage_g_cb07 0.1.3.

---
## Update 2026-11-29 12:25 - five sets green, vgsim pushed (this replaces "Still owed" 1-3 of the 12:00 section)
| set (mod) | version now | fights | park keys removed | built, forced test owed (key kept, reason starts "BUILT 2026-11-29") |
|---|---|---|---|---|
| G-BT13 `vintage_g_bt13` | **0.1.2** | 11400, 0 crashes | 17 | 007#1, S03#1, 011#1, S07#1, 022#2, 034#1, 035#2 |
| G-EB02 `vintage_g_eb02` | **0.1.5** | 9000, 0 crashes | 7 | 026#0 |
| G-EB03 `vintage_g_eb03` | **0.1.4** | 9000, 0 crashes | 6 | - |
| G-BT14 `vintage_g_bt14` | **0.1.4** | 9600, 0 crashes | 18 (Dust 003 / SR04, Stark SR03, Megiddo SR05 + 14 map rows) | - |
| G-CB07 `vintage_g_cb07` | **0.1.3** | 6600, 0 crashes | 6 (Megiddo 001#1 + 5 map rows) | 002#2, S01#2 (count 61 "put into deck" not set up on the probe board) |
Every run: text gate 0 unparked, check_refs OK, no new unknown code. **Park file 388 -> 334.** All data only: no engine piece,
no new number.
Every Zeroth Dragon print (G-BT13/001-002, G-EB02/001, G-EB03/001, G-BT14/002-003 + SR01-SR06, G-CB07/001) now has the hidden
"remove your G zone" row. Still text only on them: Ultima #1 (G-BT14/002, SR01: piece T1) and Drachma #1 (G-BT13/001,
G-BT14/SR02: forced ride).
**vgsim pushed to main** (`lane.py bench push ggaps`, 12:15): engine.py (action 52 as a timed status), tests/rowlab.py,
tests/zeroth_rows.py (shim to tools/mod_pipeline/zeroth_rows.py), test_g_gaps_zeroth_20261129.py + zeroth2 (8 tests OK on main).
Bench engine / addon: nothing to push (no engine change yet).

### Next (for the fresh g-gaps session)
1. Hand-made forced tests for the 10 "forced test owed" keys (rowlab + a board that meets the condition), then remove the keys.
2. More importer maps (event-499 single timings 765 / 766 / 780 / 781 ..., filter 9 0x02 / 0x69 / 0x29, 905 -4 / -6, 938 hi 0,
   802 causes) in `bench_ggaps/importer/make_importer.py`, `--live` per set, one rebuild per set. Also the 12 other 2017
   sets + template g_bt01 (their copies differ: G-BT03 / G-RC01 / G-TD12 need the patch fitted by hand).
3. Engine pieces (user 2026-11-29: approved, vgsim kept up to date with each): R (this ability's results) first, then P2, P11,
   P6, P8, T1 (Ultima + Neon Gyze), Drachma's forced ride; each in bench_ggaps/engine_g behind DD2_G_TEST + its own flag, add-on
   hunk, vgsim mirror, 19xx numbers, 3-way push + a message to the commander.
4. Gyze as ONE change under the commander's 4 conditions (first section). Not started; Neon Gyze's deck rule not read yet.
5. The 193 INEXACT rows.

### For the commander's next pack (1.8.33-T)
Ready now: vintage_g_bt13 0.1.2, vintage_g_eb02 0.1.5, vintage_g_eb03 0.1.4, vintage_g_bt14 0.1.4, vintage_g_cb07 0.1.3
(+ the park file as it is, 334 keys; main vgsim as pushed). In-game check rows for Tristen: the two tables above (Zeroth
hidden row, Dust, Megiddo, Zoa, Stark).

---
## Update 2026-11-29 ~14:00 - third g-gaps session (g-gaps-3): helpers on hand rows, engine pieces R + P7 written (bench only)
Nothing in main changed yet: no set rebuilt, park file still 334, nothing pushed. PC note: a Java program held ~17.5 GB, free
RAM 1.5-3.5 GB, so lanes (heavy needs 6 GB + spare) waited a long time; that is the tool working as meant, not a hang.

### Six helper agents (subagents of this session; they write ONLY rows + tests + a report, never sets / engine / park file)
Brief: `bench_ggaps/rows/HELPER_BRIEF.md`; new pieces they may use: `bench_ggaps/rows/NEW_PIECES.md` (kept current).
Shared input: `bench_ggaps/scratch_tools/parked_super_rows.md` (decoded Super rows of all 309 parked cards).
| helper | sets | output |
|---|---|---|
| h-bt14 | G-BT14 (61 keys) | `bench_ggaps/rows/<set folder>.py` (ROWS / HIDDEN / TWINS), `bench_ggaps/vgsim/tests/test_g_gaps_<short>_20261129.py`, `bench_ggaps/rows/<set folder>_report.md` (KEY, PROVEN / NEEDS piece / VGSIM GAP) |
| h-bt13 | G-BT13 (57; the 7 "forced test owed" keys first) | same |
| h-cb07 | G-CB07 (44; 002#2 / S01#2 first) + G-CB06 (12) | same |
| h-eb | G-EB02 (34; 026#0 first) + G-EB03 (29) | same |
| h-bt1x | G-BT12 (24), G-BT11 (15), G-BT10 (12), G-BT03/018#1 | same |
| h-misc | G-CB05 (20), G-FC04 (17), G-RC01 (4), G-TD15 (2), G-TD12, G-CHB02 | same |
When a helper is done (or dead): read its report, paste ROWS into the set's `hand_encodings.py` OWN / HIDDEN_OWN, apply_hand,
`run_set.py <set> <minor + 1>` on a heavy lane (one rebuild per set), `tools/mod_pipeline/unpark_built.py <set> --apply`, and
remove the keys the helper's forced test proves (dated backup first). Their NEEDS lines = the engine piece list by real demand.

### Engine pieces written in the bench (bench_ggaps/engine_g + addon + vgsim); NOT pushed, bench engine build not green yet
| piece | numbers | where | proof so far |
|---|---|---|---|
| R: this ability's results | **condition 1094** (count = N \| result type << 8 \| side << 20; side 0 yours, 1 opponent's, 2 both); **numbers 1901-1963** (1900 + type, yours) / **1801-1863** (opponent's), type in decimal | gc1.c (`GC1_COND_RESULTS`, `gc1_results_count`, `GC1_NUM_IS_RESULTS`, self test lines "1094: ..." / "number 1937"), vgdd2_engine.c cond_hook + resolve_hook lines, addon_gpieces.py (CONDS + a PIECES row), vgsim interp.py (condition 1094, dyn_count 18xx / 19xx) | `bench_ggaps/vgsim/tests/test_g_gaps_r_20261129.py` OK (light lane). Engine self test: build queued |
| P7: a count as an effect amount | action 918 also runs the game's 6 Counter Charge, 7 Soul Charge, 23 drive, 26 damage (was 1 / 2 / 3 / 5) | gc1.c `GC1_918_STAT_OK` + self test "918 P7", vgsim interp.py | vgsim: by reading only; no test yet |
No own compile flag: both sit under DD2_G_TEST; in the add-on they are on through the CONDS list / the PIECES row (Tristen
profile). 1094-1099 were free (only buddyfight.c, which leaves the add-on); numbers 18xx / 19xx never clash with a plain amount
(x00 excluded) and the author's numbers are all < 300.
Lock / Rest / move to GC write NO result record in the game: "if he or she does not lock two" (G-EB03/020, S11, 037),
G-FC04/046 (rest), G-FC04/028 (to GC) still need a store-record hook each (as GC1_STORE_PUT_DAMAGE 950 does for damage).
Build: `bench_ggaps/build_bench_engine.ps1` (Tristen profile, DD2_GTEST_SRC = bench engine_g, author base DZ-BT13.1.2) in the
terminal tab "g-gaps bench engine build"; green = "self test: 0 failed" and the lines `ok   1094:` / `ok   918 P7`.
When green: `lane.py bench push ggaps` (3-way), add the rows to `vgsim/tests/test_engine_parity_20261121.py` PIECES, tell the
commander (the add-on engine needs a rebuild for 1.8.33-T: new condition 1094, numbers 18xx / 19xx, 918 stats).

### Next after that (my order)
1. Integrate helper rows set by set (above). 2. Store records for Lock / Rest / GC move (R part 2). 3. P6 open circles
number, P2 alternative Stride cost, P11 select rules, P8, small events, then T1 / Drachma. 4. Gyze as one change. 5. INEXACT rows.

---
## Update 2026-11-29 ~17:00 (g-gaps-3, after the usage-limit break; still lead + only engine writer)
### Engine pieces PUSHED to main (bench add-on engine self test: **0 failed**, output/engines/bench_ggaps/selftest.log)
- `output/engines/engine_g_test/gc1.c` + `vgdd2_engine.c` copied from the bench (main was unchanged since the bench base;
  backup `output/backups/g_gaps_engine_push_20261129_165429/`). `lane.py bench push` does NOT cover engine_g: push it by hand.
- `tools/addon/addon_gpieces.py` (CONDS + 1094, numbers 18xx / 19xx / 965-970 row, 1971 hunks) via `lane.py bench push ggaps`.
- main vgsim (interp.py: 1094, 18xx / 19xx, 965-970, 918 stats 6 / 7 / 23 / 26) via the same push, after pulling main
  (touken's 1971 mirror + zone low 0xA fix) into the bench: 8 conflicts, both sides kept (backup of the conflicted file in
  output/backups/interp_bench_ggaps_conflict_*.py).
- Pieces: R = condition 1094 + numbers 1901-1963 / 1801-1863; P6 = numbers 965-970 open RCs (the old guard check "965 is not
  ours" moved to 971); P7 = 918 also runs 6 / 7 / 23 / 26; **touken 1971 -> status 622** (Taroutachi Stride grade +2; checked:
  no clash with the author's status / action blocks). Commander: the add-on engine needs a rebuild for 1.8.33-T.
- Main tests OK: test_g_gaps_r / zeroth / zeroth2 / stride_cost_flag (14), test_g_gaps_bt13 (34, 1 skipped).
- TRAP: the push also carried the helpers' UNFINISHED test files (test_g_gaps_bt14 / cb07 / eb02 / bt10_20261129.py) to main
  vgsim: they load rows from `bench_ggaps/rows/...` by a bench-relative path and fail to import from main until each set is
  integrated (fix = the bt13 test's loader: the set's `_data/g_gaps_rows.py` first).
### G-BT13 integrated (helper h-bt13 done: 33 PROVEN, 1 not proven, 23 NEEDS; report bench_ggaps/rows/g_bt13_ultimate_stride_report.md)
- `sets/g_bt13_ultimate_stride/_data/g_gaps_rows.py` = the helper's rows; hand_encodings.py merges every row except 059#1
  (backup output/backups/g_gaps_bt13_rows_*). Rebuild `run_set.py g_bt13_ultimate_stride 0.1.3` RUNNING (log
  bench_ggaps/run_bt13_013.log); then `unpark_built.py g_bt13_ultimate_stride --apply` and remove the 33 proven keys.
- Helper's decode corrections (keep): the Super's CC "action 6 on you" charges nothing (needs a face-down damage select, BT02/048#0);
  "your opponent chooses one of their rear-guards" = 0x30018 + chooser 1, not 0x3000E; a cost retire fires 202 / 367 too, so
  two-trigger pairs (795 = 202 + 122, cause 20 = 367 + 34) fire twice: one trigger only; action 20 on a field unit records type 8
  (retire), not 4: use 1094 type 8, not 1080; 907 must come before the 26 in a step.
- G-BT13 NEEDS (23): R1 forced ride 001#1; P2 alt Stride cost 006 / S02 / 066; power becomes N + frozen 013 / S09; face-up filter
  beside 0xE2 028; W 039 / 078; D 046 / 094 / 101; G-zone ACT + 1306 047; turn flag 1341 057; S 065; name part Blademaster 071 / 074
  (data only: declare the part); P6 075 (now exists); column retire event 077; vanguard engorged event 079; P11 grade sum 105;
  1059 exchange 110; P7 in a CONT (drive = opponent's damage) 003#2.
### Helpers
h-bt13 finished; h-bt14 resumed and still working; h-cb07, h-eb, h-bt1x, h-misc stopped by the usage limit with partial files
(resume two at a time).

### Update ~17:50 (g-gaps-3)
- **G-BT14 0.1.5 green** (5,100 fights 0 crashes, text gate 0): 38 helper-proven keys un-parked (012#2 / S07#2 kept: vgsim gap,
  281 duration 0 only applied in the attacking battle). Old negative failure G-BT14/034 #0 (also triggers when placed from hand)
  is in the last three runs: pre-existing, follow-up.
- **G-BT13 0.1.3 green** after 3 runs: run 1 had 311 "no vanguard" crashes, run 2 had 11. Cause: Super hidden rows scheduled by
  action 65 that act on "this unit" (0x21): vgsim holds the delayed row on the SCHEDULING card, so Genma (010 / S06, on VC)
  returned itself to hand; 085 #2 / 087 #1 the same with 41. Fix (hand_encodings HIDDEN_OWN): BT09/022#1's row with action 28 / 41
  on 0x6B, the form the user saw work in game on BT14/014 (0x87 left the units on RC, 2026-11-04). Run 3: 6,000 fights 0 crashes.
  33 keys un-parked (059#1 kept). FOLLOW-UP: scan the other G sets' Super hidden rows for event 35 + target 0x21 scheduled by 65.
- Park file **263** (backups output/backups/g_parked_abilities_20261129_172456 / _174728).
- **G-EB02 / G-EB03**: helper h-eb done (EB02 27 proven / 7 NEEDS, EB03 11 / 18). Rows merged into hand_encodings (they replace the
  PARKED text placeholders 003#1, 004#1, 008#0/#1, 061#1 + hidden rows 003 / 008 / 061; backups output/backups/g_gaps_eb_rows_*),
  tests in main OK alone (41 + 17; run TOGETHER the eb03 module skips itself: harness quirk). Rebuilds RUNNING: EB02 0.1.6, then
  EB03 0.1.5. Commander chose with me: (a) rebuild + fight, then pack (make_tester_addon ships SPECS, which only apply_hand in a
  rebuild changes).
- Helpers left: h-cb07 (CB07 + CB06), h-bt1x (BT10/11/12), h-misc (CB05/FC04/RC01/TD/CHB02): partial files, resume after the pack.

### Update ~18:05 (g-gaps-3) - PACK-READY sent to the commander; holding set rebuilds until "packed"
- Ship: vintage_g_bt13 0.1.3, vintage_g_bt14 0.1.5, vintage_g_eb02 0.1.6, vintage_g_eb03 0.1.5 (all 0 crashes, text gate 0);
  vintage_g_cb07 0.1.3 unchanged. Park file 225 (109 un-parked today in this session). Add-on engine rebuild needed (1094,
  18xx / 19xx, 965-970, 918 stats, 1971).
- Main tests: the unfinished helper tests test_g_gaps_cb07 / bt10 were removed from main vgsim (Recycle Bin; bench copies kept),
  so main holds only finished g_gaps tests.
- Needs Tristen's in-game check (add to the table):
  | piece | what to look for |
  |---|---|
  | Genma G-BT13/010 #1 (+S06), Ikkaku 085, Instant Swapper 087 | the unit the ability called goes back to hand / deck bottom at the end of that turn; the vanguard stays on VC |
  | condition 1094 / numbers 19xx (e.g. G-BT14/013 "Soul Charge 2. If you do") | the "if you do" part runs only when the charge happened |
- Next (after "packed"): resume h-cb07, h-bt1x, h-misc (two at a time); integrate + rebuild their sets; follow-ups: scan other G
  sets for the 65 + "this unit" delayed-row shape; G-BT14/034 #0 negative (triggers from hand); 'cont action 13' on G-EB03.
- KEEP (commander, user's yes, ~18:10): G-BT14/001 Gyze spec art_jp -> ../../art/printed/G-BT14_001_jp.png and
  flip_faces/G-BT14B_001_neon_gyze.json art_jp -> ../art/printed/G-BT14_001b_jp.png. run_set never rewrites them (make_sp only
  writes SP prints); NEVER rerun g_bt14 _data/make_specs.py without carrying them over. The Gyze change (section 1.4) must keep them.
- A new session hanamaru-builder (G-THD01 / 02) shares the lanes; its engine wishes come through the commander.

### Update ~19:40 (g-gaps-3) - 1.8.33-T scan gate stop fixed, pack-ready re-sent
- Commander's scan (output/addon/scan_old_numbers_1_8_33.py tristen --wide) stopped the pack: vintage_g_cb07 0.1.3 had 10 rows
  with the Super's Harmony keyword 47 / filter 8 = 47 (ours are 146 / 147 since 2026-11-27).
- ROOT CAUSE: every importer copy writes super_rows.json from the Super pool; renumber_author_1303 had fixed the outputs only
  once, so a re-import (the morning's make_importer --live on CB07) brought them back. FIX: tools/author_kw.py (fix_rows /
  fix_hand; self-check `python -E -X utf8 tools/author_kw.py`), called by ALL 62 sets/*/_data/import_super.py on both writes
  (backup output/backups/author_kw_importers_20261129_191402). bench_ggaps/importer/make_importer.py copies a set's own
  importer, so it carries the call too.
- vintage_g_cb07 **0.1.4** rebuilt (3300 fights 0 crashes), scan 0 rows. Ship list now: g_bt13 0.1.3, g_bt14 0.1.5, g_eb02
  0.1.6, g_eb03 0.1.5, g_cb07 0.1.4.
- TRAP: the scan reads make_tester_addon.mod_dir, which prefers the GAME's mods/<mod>; vintage_g_bt01 / eb01 0.1.2 there still
  hold action 948 (pre-renumber). Not ours to fix without the commander / user (told the commander).

### Update ~19:55 (g-gaps-3) - helpers h-cb07 + h-bt1x resumed (user: "keep fixing the cards"); delayed-row scan
- Set rebuilds stay held until the commander's "packed"; helpers write bench files only. h-misc not resumed yet (two at a time).
- Scan of every built vintage_g_* in output/test_mods for "a row schedules a hidden row (25 / 65) onto OTHER cards, and the
  hidden row acts on this unit / this card (0x21 / 0x23)": 18 rows in 9 sets -
  g_bt08 22688#1, 22790#1; g_bt09 22838#1, 22855#2, 22939#1; g_bt13 25945#2; g_chb02 24259#2, 24286#2, 24366#2; g_chb03 24455#1;
  g_eb02 26007#1, 26015#1, 26059#0, 26103#1; g_fc01 31487#2; g_fc04 25319#1; g_tcb02 23337#1, 23341#1.
  OPEN QUESTION (not changed): which card is "this unit" when a delayed row fires? vgsim (interp.py action 25 / 65 ->
  g.delayed "holder": f.holder) runs it as the SCHEDULING card; its own comment says the exe holds the row as a status on the
  TARGET card. If the exe uses the target, these Super rows are right in game and vgsim is wrong (the G-BT13 crashes were vgsim
  acting on the vanguard). Settle it with an exe read of the delayed-status firing (status 15 / 35), then either fix vgsim
  (holder = each held target) or move the 18 rows to the in-game-proven form (BT09/022#1 row on 0x6B / 0x86). The G-BT13 fix
  (Genma, 085, 087 on 0x6B) is safe either way.

---
## Update 2026-11-29 ~21:45 - fourth g-gaps session (g-gaps-4, lead + only engine writer; g-gaps-3's helpers were dead)
### Delayed-row question SETTLED (exe read)
- Action 25 / 65 -> effect_dispatcher case 0x1402f60dc -> status_apply 0x1402f9c30: a loop over the TARGET card list, one
  FightActAppendAdditional (status 15 / 35) per card, that card the holder; count <= 0 -> no status at all. So "this unit" in a
  delayed row = each held target (vgsim already did this since 2026-11-19), and an empty card target runs NOTHING.
- vgsim bug fixed (main, hand copy from the bench; backup output/backups/g_gaps4_vgsim_delayed_20261129_212445): an empty
  card target fell back to the SCHEDULER (G-BT13 Genma on VC, nothing called -> returned itself: the 311 crashes). Now
  `g.delayed` entries carry `"cards"` (target high != 0); only a player / no-card target keeps the scheduler.
  Test `tools/vgsim/tests/test_g_gaps_delayed_20261129.py`; gadriel / bt13 / donor_recheck / zeroth / r tests OK.
- The 18 rows listed at ~19:55 are RIGHT in game: no row change. The G-BT13 Genma / 085 / 087 fix stays (correct either way).
### Helpers (mine now)
- h-cb07 (G-CB07 + G-CB06) and h-bt1x (G-BT10 / 11 / 12 + G-BT03/018#1) RESUMED from the dead helpers' partial files; they
  write each set's `_report.md` first (TODO lines) and fill it as they go. h-misc waits for a slot.
### Next
1. Store records Lock / Rest / GC move as 1094 result types (G-EB03/020, S11, 037, FC04/046, FC04/028), then P2 (needs the
   exe's own "may pay" prompt checked first + stride.lua's answer). 2. Free rows with pieces that exist now: G-BT13/075#1 (P6),
   003#2 (P7 in a CONT), the P7 half of G-BT14/012#1. 3. Set rebuilds still HELD until "packed".

### Update ~23:00 (g-gaps-4)
- **Engine piece "Lock record" PUSHED** (bench add-on engine self test 0 failed, output/engines/bench_ggaps/selftest.log lines
  "951: a locked card ..."): store kind **951** per card locked on RC, written from bt12_e1.c's lock detour (b12_fire_locked ->
  gc1_lock_note); counted by condition 1094 type 951 (side 2 safe). A mid hook at 0x1400ead75 was tried first and broke BT12
  E1's byte check of the same act: never hook FightActLock's loop directly. Files: engine_g_test gc1.c / bt12_e1.c /
  vgdd2_engine.c (prototype), vgsim engine.py lock() + interp.py RES_LOCK, test test_g_gaps_r.LockRecords; backup
  output/backups/g_gaps4_lock951_push_224235. Add-on: gc1.c + G bt12_e1.c ride in whole (no hunk). NEW_PIECES.md updated.
- **h-cb07 DONE**: G-CB07 26 PROVEN / 18 NEEDS (report bench_ggaps/rows/g_cb07_divas_festa_report.md; 002#2 / S01#2 built rows are
  DEAD as shipped: their event 16, must be overwritten from ROWS), G-CB06 11 PROVEN / 1 NEEDS (EXE CHECK owed on 002#1 / 004#1:
  137 on the opponent's cards). Tests: 29 + 17 OK alone. Integrate after "packed".
- h-cb07's "Super action 26 passed through" alarm checked: all 25 kept 26 rows are Rescue's "choose one of your vanguards, deal
  one damage" (26 = deal damage, correct). Only Rhone was wrong (fixed in its ROWS). Scan: scratchpad scan26.py (rebuildable).
- h-misc STARTED (G-FC04, CB05, RC01, TD15, TD12, CHB02 + extras in bench_ggaps/rows/extra_g_gaps4.py: G-EB03/020, S11, 037
  with 1094 type 951; G-BT13/075#1 P6; 003#2 P7 CONT). h-bt1x still running.
- NEEDS tally (finished reports): P2 alternative Stride cost ~12 keys (BT13 006 S02 066, BT14 008 S03 014 S09 054, EB02 020 046
  S11, CB07 040) = next piece; then P8 (3), P11 (3), P5 cost 990 (3), D "this unit RC -> deck" (5), 1306 (2).

### P2 alternative Stride cost - DESIGN (g-gaps-4 ~23:30, not written yet)
Base = the game's own alternative-cost layout, already used by our v10.2 Heartblaze hook (vgdd2_engine.c costs_payable_hook,
ability vf30 0x1400ac100; author's copy has it too, line ~3315): a cost step [entry 0 marker cost 0x10012, option 0 = normal
discard (entry cond kind 18 count 0), option 1 = alt cost (kind 18 count 1)] makes the game ask "Select the cost to pay"
(unpayable option greyed); both clients decide at cost payment state 0 (online safe). vgsim already runs kind-18 cost options.
LIMIT: a step holds only 3 cost entries (abilities.py costs 3 x 0x74) -> only a ONE-entry alt cost fits:
  fits: G-BT13/006 + S02 (CB1 of a rescue card, G unit with rescue), G-BT14/014 + S09 (bind a grade 3 Zodiac Time Beast from
  drop face up), G-BT14/054 (retire a Gyoonmy RG), G-EB02/046 (retire a Vulgar Blister RG, G unit with dark device), G-BT11/005 +
  S03 (SB3 revelation cards). Not: BT14/008 + S03, EB02/020 + S11, BT12/066, BT13/066 (two parts), CB07/040 ("this card" from
  hand = the offering card, an entry would read the G unit).
Plan: offering card CONT row: action **1972** (target 0x260001 = you, amount = the card's hidden row index holding the alt
cost entry in its step 0 cost 0, replace / replace_value = the G-unit filter pair, 0 = any) -> status **623** on the player card
(status_of_effect, like 1971 -> 622; statuses 623 / action 1972 checked free: author blocks 595-609, 643-689). In
costs_payable_hook (a hunk in the author's vgdd2_engine.c, before Heartblaze), for a kind-8 row's step 0 with ONE plain entry
(cost 0x3001b): if the player has 623 from a source card whose 1972 filter matches the G unit, rewrite to the choice layout
with the source's hidden entry as option 1 (+0 card id = the G unit's, +0xC slot), else back to plain (hb_set style toggle).
vgsim mirror: _do_stride offers the option when the 1972 CONT is active. CPU: check stride.lua / the AI Cost hook answers the
"Select the cost" choice (Heartblaze precedent, never seen in game). Goes in "needs Tristen's in-game check".
P2 exe reads (g-gaps-4 ~23:50, vgre on VGDD2.exe 1.7.2):
- cost_pay_kinds 0x1402de2fb: when the ability's kind (vf+0x28) is 8, pay kind 0x1A is APPENDED after the part's own kinds
  (req +0x2B4 count, +0x2B8 list) for EVERY part of a Stride row. execute_cost_part pays with the FIRST kind, so an SB / retire /
  bind option still pays as itself; but the Stride grade weight (sub_140317000, "while the request holds 0x1A") would also
  weigh that part's cards -> strip 0x1A from option-1 requests in the existing cost_request_build wrapper (gc1_costreq).
- ability_can_activate 0x1400ac6d0 (vf19) calls ability_costs_payable 0x1400ac100 DIRECTLY (0x1400ac788): the can-Stride loop
  (0x140166c10 -> row vf19) and the think list filter reach the vf30 hook -> the toggle is in place before "can Stride" is asked;
  an alt-only Stride (no grade-3 discard in hand) will be offered.
- Hazard to handle: offers that pay with THEMSELVES (G-BT14/054 Gyoonmy, G-EB02/046 Vulgar Blister retire "a <name> from RC").
  After the retire 623 is gone; if vf30 ran again during that payment the toggle would flip the step to plain mid-payment.
  Per-entry rebuilds go through vf33 cost_setup (lbt02_e3.c note), not vf30, but do not flip choice -> plain while a
  FightActAbilityCostPayment of that ability runs (or prove vf30 is not called then); self-test line for it.
- Filter pair: OUR numbers (rescue = filter 8 value 56, as G-BT13/031's spec), never the Super's 9 / 0x27000038.
- 941 remap check (h-cb07): only G-CB06/013#1 ships 941 amount 1 -> 906, and its text is "that (chosen) locked card cannot be
  unlocked": 906 is right. Nothing shipped is wrong.
- G-CB06/002#1 / 004#1 (h-cb07): vgsim-proven but 137 on the OPPONENT's cards is unread in the exe: do not un-park as PROVEN
  without that read; list for Tristen's check.

### Update 2026-11-30 ~00:00 (g-gaps-4) - overnight run (commander: pack-ready by 03:30, green only; more helpers allowed)
- **GC1_913_IS for the testers' engine PUSHED** (commander's stop of the testers' 1.8.33: vintage_g_ttd01 28112 #1 913 IS):
  tools/addon/addon_gpieces.py apply() defines GC1_913_IS for profile tester too (bench copy same). Tester build from main
  output/engines/g_gaps4_tester_913 (script output/engines/build_tester_913.ps1): self test 0 failed, "913 IS:" in the dll.
- **G-CB07 / G-CB06 merge PREPARED, NOT applied**: rows copied to sets/<set>/_data/g_gaps_rows.py, merge block before
  `HAND = {}` (EB02 style, _GG_UNPROVEN: CB06 002#1 / 004#1 (+S02 twin) held for the 137-on-opponent exe read). Backups
  output/backups/g_gaps4_<set>_hand_encodings_*.py. After "packed": apply_hand + run_set g_cb07_divas_festa 0.1.5,
  g_cb06_rondeau_of_chaos_and_salvation <minor+1>; copy the two tests to main (fix their rows loader as bt13's); un-park.
- Helpers running: h-bt1x (BT10/11/12/BT03), h-misc (FC04/CB05/RC01/TD15/TD12/CHB02 + extras EB03 lock rows, BT13 075/003),
  h-rough-a (rough rows CHB03 + CHB01), h-rough-b (rough rows CB03, TCB02, BT09, then BT05/FC03/FC01/CB04; brief
  bench_ggaps/rows/ROUGH_BRIEF.md, list rough_list_20261129.txt), p2-engine (P2 in the bench only; lead reviews + pushes).

### Update 2026-11-30 ~00:30 (g-gaps-4) - after "packed" (1.8.33-T installed 23:30, vt90)
- **G-CB07 0.1.5 GREEN** (3300 fights 0 crashes, text gate 0): 26 keys un-parked (25 report + 045W twin).
- **G-CB06 0.1.5 GREEN** (2100 fights 0 crashes, text gate 0): 8 un-parked; 002#1 / 004#1 / S02#1 HELD (137 on the opponent's
  cards, exe unread) - rows are NOT in the build (_GG_UNPROVEN).
- Park file **192** (backups output/backups/g_parked_abilities_20261130_00*). Tool: `bench_ggaps/scratch_tools/unpark_report.py
  REPORT.md [--skip KEY ..] [--apply]` (removes the report's PROVEN / EXACT keys, dated backup).
- **h-bt1x DONE** (BT10 11 / BT11 9 / BT12 12 / BT03 1 PROVEN; 19 NEEDS, list in its reports): merged into BT10 / BT11 / BT12
  hand_encodings (held: BT10/002#1 Victor - 1094 0x0204 counts the cost discard, exe record unread; BT11/083#0 - near with a real
  gap). BT10 HIDDEN 077 = helper row 2 as the first hidden row. BT03/018#1 NOT merged (its spec #1 TEXT must change: the
  printed #1 is "[AUTO](VC) attacks a vanguard +2000", the reminder belongs to #0; do it with the next G-BT03 rebuild).
  Rebuilds RUNNING (terminal tab c1, script bench_ggaps/rebuild_bt10_11_12.ps1): BT10 0.1.13, BT11 0.1.6, BT12 0.1.5.
  Tests copied to main vgsim (bt10 27, bt11 20, bt12 27, cb07 29, cb06 17: all OK alone).
- h-bt1x importer findings for later: 16846#0 trigger filter 908 0x800100 = NOT flag ignored; 16801#1 GB2 as cond 7 misses the
  VC G unit; event 466 is moves to GC only (not calls).

### Update 2026-11-30 ~01:35 (g-gaps-4)
- **GREEN + un-parked**: G-BT10 0.1.13 (5400 fights, 0 crashes; 10 keys), G-BT11 0.1.6 (6600, 0; 8), G-BT12 0.1.5 (6600, 0; 12).
  Park file **162**.
- **All helpers DONE** (h-bt1x, h-misc, h-rough-a, h-rough-b; reports in bench_ggaps/rows). Merged into hand_encodings (backups
  output/backups/g_gaps4_<set>_hand_encodings_*):
  - rough rows (module `g_gaps_rough_rows.py` per set): CHB03 (all ROWS but 002#1), CHB01, CB03, BT09 (058#0), FC03 (007#1).
  - h-misc (`g_gaps_rows.py`): FC04 (+ HIDDEN 010 Mandala), CB05 (held: 013B#0 + twins 013W / S49B / S49W, zone low 0x1f on the
    hand unproven), RC01, TD12; extras (`g_gaps_extra4_rows.py`): EB03 020 / S11 / 037 (Lock 951), BT13 075#1 (003#2 held).
  - Tests copied to main vgsim with set-first loaders, all OK alone: rough_chb03 23, rough_chb01 7, rough_cb03 8, rough_bt09 4,
    rough_fc03 2, fc04 20, cb05 18, rc01 8, td12 1, extra4 12 (1 expected failure: vgsim CONT 918 stat 23).
- **Rebuilds RUNNING**: tab c2 bench_ggaps/rebuild_rough.ps1 (CHB03 0.1.8, CHB01 0.1.8, CB03 0.1.14, BT09 0.1.18, FC03 0.1.20;
  rough rows: no park keys, the _close labels change); tab c1 bench_ggaps/rebuild_misc.ps1 (EB03 0.1.6, FC04 0.1.5, CB05 0.1.6,
  RC01 0.1.3, TD12 0.1.3, BT13 0.1.4). Logs bench_ggaps/run_rough_*.log / run_misc_*.log. After each: un-park with
  unpark_report.py (CB05 --skip G-CB05/013B#0 G-CB05/013W#0 G-CB05/S49B#0 G-CB05/S49W#0; extras report --skip G-BT13/003#2).
- Follow-ups found by helpers (not done): (1) bug CLASS: reveal into 0x1E, put some into soul, then 41 on 0x1E also moves the
  soul cards (built CHB03/031#0 had it; scan other sets); (2) built G-BT09/058's note says cond 0 -> 1074 but it decodes as zone 6 /
  kind 0: a remap may be lost in other rows (decode sweep); (3) G-BT14/035 Muspell uses 1080 / 956 type 4 for soul->drop while
  NEW_PIECES / gc1 say 0x25: check which the exe writes; (4) vgsim gaps: CONT 918 stat 23, zone low 0x1f with zone high 4, cost 3
  on 0x230000; (5) Loretta CB05/S52B/W ids into bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS_158 (engine, small).

### Update 2026-11-30 ~02:35 (g-gaps-4) - PACK-READY sent for 1.8.34-T
Every set below: run_set to output/test_mods, 0 crashes, text gate 0 unparked (logs bench_ggaps/run_*.log).
| mod | version | keys un-parked / what changed |
|---|---|---|
| vintage_g_cb07 | 0.1.5 | 26 |
| vintage_g_cb06 | 0.1.5 | 8 (002#1 / 004#1 / S02#1 held) |
| vintage_g_bt10 | 0.1.13 | 10 (002#1 held) |
| vintage_g_bt11 | 0.1.6 | 8 (083#0 held) |
| vintage_g_bt12 | 0.1.5 | 12 |
| vintage_g_fc04 | 0.1.5 | 11 |
| vintage_g_cb05 | 0.1.6 | 14 (013B / 013W / S49B / S49W held) |
| vintage_g_rc01 | 0.1.3 | 4 |
| vintage_g_td12 | 0.1.3 | 1 |
| vintage_g_eb03 | 0.1.6 | 3 (Lock 951 rows) |
| vintage_g_bt13 | 0.1.4 | 1 (075#1; 003#2 held) |
| vintage_g_chb03 / chb01 / cb03 / bt09 / fc03 | 0.1.8 / 0.1.8 / 0.1.14 / 0.1.18 / 0.1.20 | rough rows made exact / closer (no park keys) |
Park file 225 -> **128**; rough labels 185 -> 172. Engine: the 1.8.34-T add-on engine must be built from CURRENT main (Lock 951:
vt90 = installed 1.8.33-T has NO "951: a locked card", vt91 23:43 has it). P2 stays in the bench (green, no rows use it yet).
G-CB03 lesson: a helper's row index past the printed abilities is a HIDDEN row (Lauris #4 -> HIDDEN[001][1]; S01 has only one
hidden row in this set and keeps the old #4).
Next (fresh session): P2 rows + choice labels for G-BT13/006 S02, G-BT14/014 S09 054, G-EB02/046, G-BT11/005 S03, then push P2;
the follow-ups list in the ~01:35 section; held keys above (exe reads); Gyze; remaining NEEDS by piece (reports in bench_ggaps/rows).
- 02:45: hanamaru park keys G-THD01/018#0 + G-THD02/018#0 were already in the park file (130 keys). Engine wish for the NEXT pack
  (g-gaps-5's first item, before P2 rows): a 206 variant "discard as grade 3 only while striding a G unit with name part X"
  read in gc1.c's Stride weight hook when g_gc1_stride_req.id has name part replace_value (531 Hanamaru, 217, 406); numbers
  after 1972 / 623 (check free); cards G-THD01/018, G-THD02/018, G-CB06/027, 029. Proposal: notes/handoffs/
  handoff-hanamaru-builder-20261129.md "Engine piece". g-gaps-5 brief: shared notes folder g-gaps-5_brief_20261130.md.
- 02:50 commander: 1.8.34-T packing from main (engine vt92), then testers 1.8.34. HOLD set rebuilds and park edits until
  "packed" (~05:00); bench work only meanwhile. Hanamaru keys merged by the commander (backup
  output/backups/g_parked_abilities.before_hanamaru_20261130_0236.json).

## Update 2026-11-30 ~03:30 - fifth g-gaps session (g-gaps-5, lead + only engine writer)
- **Hanamaru wish BUILT in the bench (not pushed)**: action **1973** -> status **624** on the hand card itself (retail 206 shape,
  {Hand} CONT 0x230000, amount N, replace 2 / replace_value part). gc1.c `gc1_stride_as` in the Stride weight hook: max(index, N)
  while g_gc1_stride_req's G unit id is in g_gc1_as_531 / 217 / 406 (ids from our sets' grade-4 cards; the exe's name compare
  0x140119a80 needs a whole card record (+0x330), so no live name test). Files (bench): engine_g/gc1.c, engine_g/vgdd2_engine.c
  (status_of_effect + NULL list), addon/addon_gpieces.py (folded into the P2 entry: same push), vgsim interp.py (stride_grade +
  STRIDE_AS_GUNITS + action table), engine.py (CONT pass list), test vgsim/tests/test_g_gaps_1973_20261130.py (OK with touken / P2 /
  cost_pieces tests). Bench add-on engine self test **0 failed** (9 "1973:" lines).
- Rows: `bench_ggaps/rows/apply_1973.py [--apply]` (dry run checked) switches G-THD01/018, G-THD02/018, G-CB06/027, 029 to 1973.
  AFTER "packed" + the P2/1973 push: apply, rebuild g_thd01 / g_thd02 / g_cb06, un-park G-THD01/018#0 + G-THD02/018#0.
- For Tristen's in-game list: CPU (stride.lua) may count these cards at their printed grade (safe side), unchecked.
- Side find: G-THD01/019 "Taroutachi -Hanamaru-" (28419) is not in 1971's Taroutachi id list (28008 only); only matters if it
  can be stridden (it is a G guardian? check) - not changed.

### Update ~04:15 (g-gaps-5) - P2 rows READY (bench); procedure for after "packed"
- Rows: `bench_ggaps/rows/p2_rows.py` (P2 table: G-BT13/006 + S02, G-BT14/014 + S09, 054 (+ NEW hidden #1 retire a Gyoonmy,
  filter 1 = 26454), G-EB02/046 (pair 8 / 67 dark device), G-BT11/005 + S03). CONT = the Super's own 936 row with action 1972
  (amount = hidden row index, importer remaps restated); choices label row on the hidden row's step 0 (Heartblaze wording for the
  discard). `own(prefix)` / `hidden(prefix)` feed hand_encodings; `--apply` writes only the `choices` into the card files
  (apply_hand keeps other keys; it WOULD overwrite direct ability edits, so rows go through hand_encodings).
- Forced tests `bench_ggaps/vgsim/tests/test_g_gaps_p2_rows_20261130.py`: 9 OK on the real cards (negatives: GB0, Brave off with
  4 in hand, a G unit without dark device, no revelation cards in soul) + P2 piece + 1973 tests = 18 OK.
- Report for un-parking: `bench_ggaps/rows/p2_1973_report.md` (10 keys incl. the 2 Hanamaru; dry run finds all 10).
- AFTER "packed", in order:
  1. Push P2 + 1973: engine_g gc1.c / vgdd2_engine.c by hand (check main == .base_engine_g first), tools/addon/addon_gpieces.py,
     vgsim interp.py / engine.py + tests (test_g_gaps_p2_20261129, _p2_rows_20261130, _1973_20261130) -> main; add-on engine self
     test 0 failed from main.
  2. Copy p2_rows.py to sets/{g_bt13_ultimate_stride, g_bt14_divine_dragon_apocrypha, g_eb02_the_awakening_zoo,
     g_bt11_demonic_advent}/_data/g_gaps_p2_rows.py; in each hand_encodings.py before `HAND = {}`:
         import g_gaps_p2_rows as _P2   # noqa: E402   (g-gaps-5 P2 rows, forced tests test_g_gaps_p2_rows_20261130)
         for _c, _e in _P2.own("G-BT13/").items():      # the set's own prefix
             OWN.setdefault(_c, {}).update(_e)
         HIDDEN_OWN.update(_P2.hidden("G-BT13/"))
  3. `python -E -X utf8 bench_ggaps/rows/p2_rows.py --apply` (choices) and `bench_ggaps/rows/apply_1973.py --apply`.
  4. apply_hand + run_set: g_bt13, g_bt14, g_eb02, g_bt11, g_thd01, g_thd02, g_cb06 (minor + 1 each).
  5. unpark_report.py bench_ggaps/rows/p2_1973_report.md --apply.
- Tristen's in-game list: the Stride "Select the cost to pay" choice for these 8 cards (+ CPU answers it?), Gyoonmy / Vulgar
  Blister paying with themselves.

### Update ~07:50 (g-gaps-5) - after "packed" (1.8.34-T installed 05:38, vt92)
- **P2 + 1973 PUSHED to main**: engine_g_test gc1.c / vgdd2_engine.c (main was == .base_engine_g), tools/addon/addon_gpieces.py
  (lane push), vgsim engine.py / interp.py (hand 3-way merge: the bench base is CRLF, git merge-file after tr -d '\r'; only P2 +
  1973 lines differ), tests test_g_gaps_p2_20261129 / _p2_rows_20261130 / _1973_20261130 (23 OK with touken / cost_pieces).
  Backup output/backups/g_gaps5_p2_1973_push_20261130_074253. Numbers checked vs the author's DZ-BT13.2.1 (none of his blocks).
- **dzbt11_e4.c** (adopt-1321's request for the author's 13.2.1): engine_g_test + bench = HIS 13.2.1 file + our 3-line
  DD2_G_TEST gc1_per_zone_perx after his dzbt13_e5_perx (sha 6ae7fde20613). Its diff3 was wrong (dropped his 963 perx + musicrc
  keep: our old copy predated them). .base_engine_g refreshed for gc1.c / vgdd2_engine.c / dzbt11_e4.c.
- Rows wired: sets/{bt13, bt14, eb02, bt11}/_data/g_gaps_p2_rows.py + hand_encodings block (BT11 has no HIDDEN_OWN: line left
  out); choices + 1973 applied to the card files.
- **G-RC01 bug**: 002 / 014 / 017 are reprints; `_source_rows()` ran after the g-gaps block and put the pr06 source's text rows
  back -> 0.1.3 shipped them text only though un-parked (commander re-parked 4 keys for 1.8.34-T). Fixed: proven rows re-applied
  after _source_rows. **unpark_report.py now HOLDS keys whose card-file row is still text only** (rebuild first, then un-park).
  Check other sets with reprint sources for the same order (G-RC01 only one with _source_rows? grep before trusting).
- Rebuilds RUNNING (tabs c1 / c2, bench_ggaps/rebuild_g5_a.ps1 / _b.ps1, logs bench_ggaps/run_g5_*.log): bt13 0.1.5, bt14 0.1.6,
  thd01 0.1.3, rc01 0.1.4 | eb02 0.1.7, bt11 0.1.7, thd02 0.1.1, cb06 0.1.6. After: unpark_report p2_1973_report.md +
  g_rc01_revival_collection_report.md --apply; add-on engine self test from main; pack-ready list to adopt-1321 (packs 1.8.35-T).
- Helper agent running (read-only exe reads for the held keys: CB06 137 on opponent cards, BT10/002 Victor cost-discard record,
  CB05 zone low 0x1f on hand) -> scratchpad exe_reads/held_keys_exe_reads.md.

### Update ~09:40 (g-gaps-5) - rebuilds GREEN, pack-ready sent; Tristen's in-game bugs; the "never fired" backlog
- **8 rebuilds GREEN** (0 crashes, text gate 0): bt13 0.1.5, bt14 0.1.6, thd01 0.1.3, rc01 0.1.4, eb02 0.1.7, bt11 0.1.7, thd02
  0.1.1, cb06 0.1.6. Un-parked 14 (RC01 4 + P2/1973 10): park file **120**. Main add-on engine (Tristen) on
  _clean_base_DZ-BT13.2.2: self test 0 failed (output/engines/g_gaps5_main, script build_g5_main.ps1). 13.2.2 dzbt11_e4.c ==
  13.2.1, no number clash. Pack-ready sent to the commander + adopt-1321 (1.8.35-T). **Do not touch output/test_mods of those 8
  mods until 1.8.35-T is installed** (commander: it packs from them).
- **Tristen in game: G-BT14/098 Chrono Dran Z #1 never binds** (g2 ZTB placed on VC). Cause: the Super's event 1 + scope 1 =
  THIS unit placed on VC in our engine. Fix in sets/g_bt14 hand_encodings (OWN 098#1 event 119, filters kept; retail PR/0083
  = 119 + filters). vgsim proven (g2 ZTB binds + searches; g2 non-ZTB / g1 ZTB nothing). **REBUILD g_bt14 after 1.8.35-T is
  installed** (frozen now). Scan: only this row has that shape (event 1 + trigger filters / RC circle).
- **Tristen: Great Nature units not retired at end of turn.** Found the class "action 65 / 25 amount = the row to schedule,
  pointing at the wrong row" (scan of every G card: 6 rows): G-CHB02/066 + 069 (1 -> 2), G-CHB02/009 + S06 (4 -> 5): fixed in
  sets/g_chb02 hand_encodings (HAND patch at the end), vgsim proven (Reader Pig: old stays, fixed -> drop). Rebuild 0.1.9 running
  (tab c3). **G-BT08/005 + S03 Urth #1 STILL WRONG**: action 25 (delayed end of battle) where the card GRANTS an ACT until end of
  turn ("{ACT}(VC) SB6: +10000 / crit +1"); hidden #2 is a kind-0 row without the SB6 cost -> needs a granted ACT row (action 74
  + duration as Nihongou) - not done. The other Great Nature "retire that unit" rows (0x860000, e.g. G-EB02/008 / 061) match
  retail's shape (65 on 0x210000 + 0x86 delayed row, retail BT02/039) and run in vgsim: ASKED Tristen which cards failed.
- **Why vgsim did not catch these**: the hunts record every row that never fires (hunt_summary.json `abilities`), but run_set
  only fails on crashes / text-only rows; "AUTO / ACT never completed: N" is printed as a count. **321 unparked AUTO/ACT rows
  never fired** across the G sets (list: g-gaps-5 scratchpad never_fired.json; rebuild it with the snippet in this section's
  history: hunt_summary abilities kind 2/3, not parked, no triggered/offered/started). Some are just rare; many are bugs like
  the above. Proposed next: a "never fired" gate in run_set (new rows that never fire = finding that blocks pack-ready) + work the
  list by set (CB05 32, BT14 25, CB07 18, CB04 17, BT13 14, FC01 14, RC01 14, EB02 12, ...).
- Helper agent for the held-key exe reads DIED (billing error 403); not done.
- ~10:10: **vintage_g_chb02 0.1.9 GREEN** (4200 fights, 0 crashes, text gate 0): delayed rows now run (066#2 88, 069#2 432,
  009#5 724; before 0). Scenario note "069 #0 missing grant" = the row gives action 21 directly (not a granted row): label only.
  Pack-ready add sent to the commander. g_bt14 0.1.7 (Dran Z) waits for 1.8.35-T install.
- ~10:40: **never_fired step ADDED to run_set** (commander: warning, not a stop): tools/mod_pipeline/never_fired.py --set NAME lists
  built (unparked) AUTO / ACT rows with 0 triggered / offered / started in hunt_summary + hunt_legion_summary; step "never_fired"
  after text_gate in VGSIM (G sets only). Now: BT14 25, CHB02 7. "no reason recorded" = the trigger event never matched =
  strongest bug signal; "not in its zone" with huge counts = check the circles field too. Work order (commander): G-BT14, the
  CHB sets, the trial decks; Urth G-BT08/005 + S03 included. g_bt14 0.1.7 (Dran Z) waits; no run_set into output/test_mods until
  adopt-1321 says the 1.8.36-T + testers' packs are done (pack started 14:18, ~1.5 h + testers'). chb02 0.1.9 rides the next build.

## Update 2026-11-30 ~13:30 - sixth g-gaps session (g-gaps-6, lead + only engine writer): never-fired list, G-BT14 + side finds
**Tool**: `tools/mod_pipeline/force_never_fired.py --set NAME [--only RE] [--all]` runs vgsim force.run_one (set-up board, event
fired / ACT used) on each never-fired row with the set's built overlay -> output/vgsim/<set>_vgsim/force_never_fired.json.
"resolved" on a forced board = rare in the decks, not dead. "did not start" / refusals = look closer.

**G-BT14 verdicts (25 rows)**: 7 real bugs fixed in source (below), 098 Dran Z fixed earlier, 17 rare but working: Zeroth #1 / #2-4
(only one Zeroth stridden per fight, 002 Ultima fires; 1955 rows = test_g_gaps_zeroth), S04 / S05 / SR0x = SP twins never
stridden (bases 009 / 010 / 002 fire), 048 #1 / 072 forerunner resolve forced, 088 Whitefang (needs soul 20 + soul put this turn;
forced: ACT offered + resolves).

**Fixes (source only; NOT built - no run_set until adopt-1321 says the packs are done; g_bt14 also waits for "1.8.36-T installed")**
1. Heal triggers "discarded for the cost of calling a G guardian": G-BT14/016 018 022 023 026 027 + **G-CB07/020** were imported
   on event 311 (start of guard step; the Super's 446 + circle 22 + their action 832). Now G-BT13/015's proven row (Super
   17057#0 on event 1963). bt14 HEAL_1963 / cb07 OWN. Test test_g_gaps6_heal_1963_20261130 (real cards in the G guardian fight).
   Class scan: only these 7 non-G cards had 311 rows (the other 159 are real G guardians).
2. **vgsim**: `_zone_cards` hi 6 (drop) ignored zone low 6 "other than this card" -> "bind this & another Heal from the drop"
   bound itself twice. Fixed (interp.py, LF file). Not checked: other branches (soul / bind / damage) may lack low 6 too.
3. **G-BT08/005 Urth (+S03 via make_sp)**: #1 step 1 action 25 -> **363** (retail "gets an ACT": BT06/059, BT07/102, Balih) amount 2
   duration 1; hidden row 2 stays kind 0 (363 makes it an ACT, Engine._act_row). Test test_g_gaps6_urth_20261130.
   NOTE retail granted rows are kind 0 everywhere (545); action 88 = AUTO/CONT, 363 = ACT.
4. **G-BT14/077 Bakuren**: action 25 (end of BATTLE) -> 65, held by this unit (0x210000), hidden row 1 target 0x2E -> 0x4B000E
   (retail BT05/019 Euryale shape), select 0x4000E -> 0x40018. Before: it bound ITS OWN player's hand card and returned it
   after the next battle. **G-BT14/081 Burai** (g_gaps_rows BURAI): 25 -> 65. Test test_g_gaps6_end_of_turn_20261130.
5. **Chooser class** ("your opponent chooses one of his or her X" = Super chooser 1 + low 0xE; chooser 1 flips the query to the
   opponent, 0xE flips it BACK - retail D-BT06/045 0x11000e = your Prison): they chose from the OWNER's side (vgsim: Chaos
   Breaker Crisis locked its own rear-guard). Retail = chooser 1 + low 0x18. Swapped (HAND/HIDDEN patch at each file's end):
   G-BT14/013 #1, G-CB06/007 #0, 026 #1, 039 #1 step 2, G-CHB02/016 hidden row 1 (0x5f0018), G-CMB01/001 #1 step 2 (0x60018),
   G-TD15/013 #0 select 1; SP copies via make_sp. Test test_g_gaps6_chooser_20261130. Scan: scratchpad ch1g.py (all G cards,
   chooser 1 + an OPP_LOWS low other than 0x18) -> 0 left after rebuild.
- Side find (not fixed): G-CHB02/S20 HIDDEN lacks the Burst marker row 016 has (make_sp may copy it - check after rebuild).
- Suite (1070 tests): 6 failures, all pre-existing (fc02 Ciao + interp Coverage checked without my change; 4 engine parity =
  build checks, not re-checked).

**Rebuild pending (in this order, minor +1 each, when allowed)**: g_bt14 (also Dran Z), g_cb07, g_bt08, g_cb06, g_chb02 (0.1.9
is in the next pack already: rebuild after), g_cmb01, g_td15. Then never_fired + the scans again; un-park nothing new.
**Importer**: both bad shapes come from import_super (Super 446 -> 311 on non-G cards; chooser 1 + 0xE kept). Fix there before
any re-import. never_fired cannot see a row that fires on the WRONG side: keep the chooser scan as a check.
**Next**: CHB01 / CHB02 / CHB03 never-fired lists, then the trial decks (force_never_fired per set).

### Update ~14:30 (g-gaps-6) - CHB sets + trial decks: no new bugs
- CHB01 10 / CHB02 7 / CHB03 3 never-fired rows: all rare, not broken. Forced refusals "trigger filter" were force's artifact
  (it passes the card itself as the event card for events not in force.EVENT_CARD): direct _trigger_check with the right event
  card -> CHB01/007 #1 + Re:06 trigger with a Chronojet VG attacking, CHB02/068 with a 20000+ booster (GB1), 019 on a ride from
  Chatnoir. ACTs 016 (2 Chronojet in hand), 017 Arka (another Arka + ZTB trigger in the drop; uses the vgsim low-6 drop fix),
  061 (4 Dimensional Robo RGs), S23 (SP, never stridden) are just hard to meet.
- Trial decks / LD / SD / TTD / THD: 7 rows total (TD04/019, TD14/002 #2 #3, TD15/002 #2 #3, TD15/014, THD01/022): rare. The
  TD14 / TD15 002s are G guardians never called in their decks (their placed-on-GC row never fired either).
- Trigger "scope" = the ability's own index (back-reference), NOT "this unit": not a bug class.
- Forced-check scripts (scratchpad, throwaway): dec.py (decode a built row), trig.py (direct trigger check).
**Next (brief order)**: rebuilds when allowed (list in ~13:30); then held keys BT13/003#2, BT11/083#0, BT03/018#1; ~01:35
follow-ups; engine pieces by NEEDS count. Also open: low 6 in other _zone_cards branches; import_super guards for the two shapes.

### Update ~14:45 (g-gaps-6) - commander correction: trigger = "1.8.35-T installed"
The build installing now kept the name 1.8.35-T. When the commander says "1.8.35-T installed": rebuild g_bt14, g_cb07, g_bt08,
g_cb06, g_chb02, g_cmb01, g_td15 (minor +1 each, run_set to output/test_mods via tools/lane.py, visible tab), check never_fired +
the chooser scan, then PACK-READY (for 1.8.36) to the commander + adopt-1321 with this in-game check list:
- G-BT14/016 Remedy Angel (any of 016/018/022/023/026/027, G-CB07/020): discard it to call a G guardian -> offered "bind this +
  another Heal from drop", then CC1 or SC1.
- G-BT08/005 Urth: Stride with a Regalia heart, pay CB1 + flip an Urth, 2+ face-up Regalia -> Urth gets an ACT: SB6, +10000 /
  crit +1 until end of turn.
- G-BT14/077 Bakuren (GB1, called from hand, opponent's bind empty): the OPPONENT binds one of their hand cards; it returns at
  the end of that turn (not after a battle).
- G-BT14/081 Burai: the unit the opponent called from their drop is retired at end of turn.
- G-CB06/007 Chaos Breaker Crisis / 026 / 039, G-TD15/013, G-BT14/013, G-CMB01/001, G-CHB02/016 granted AUTO: "your opponent
  chooses" picks from the OPPONENT's cards (before: your own).
- G-BT14/098 Chrono Dran Z (from g-gaps-5): a grade 2 Zodiac Time Beast on VC -> bind + search works.

### Update ~17:30 (g-gaps-6) - 7 rebuilds GREEN, PACK-READY sent (1.8.36)
bt14 0.1.7, cb07 0.1.6, bt08 0.1.24, cb06 0.1.7, chb02 0.1.10, cmb01 0.1.4, td15 0.1.3 (scripts bench_ggaps/rebuild_g6_a/_b.ps1,
logs run_g6_*.log): 0 crashes, text gate 0, chooser scan 0 left. Hunts: BT14/016 Heal 1393x, CB07/020 2923x, Dran Z #1 633x,
Urth row 2 offered / used, Bakuren end-of-turn row runs; BT14 never-fired 25 -> 18 (all on the rare list). PACK-READY + in-game
list sent to the commander (adopt-1321's session was gone: the commander forwards). Do not touch these 7 in output/test_mods until
1.8.36 is packed. G-CMB01/008 #3 / 013 #3 "always cancelled" = the Legion heart-pick row (vgsim stopgap), not a bug.
FC02/001-002 heart row: adopt-1321's make_tester_addon.py heart_codes (add "FC02"), told the commander.
Open: cb07 17 / cb06 10 never-fired rows not triaged yet (force_never_fired.py); then the brief's NEXT list.

### Update ~18:15 (g-gaps-6) - Tristen: G-FC03/002 Wakahirume GB2 Oracle "would not let me use her skill" (5 in hand, 3 soul)
Checked: built row = installed row (VGSIM_POOL=author): header keyword 16 (= exe GB2 gate; exe 0x140169670 counts the
face-up grade-4 VC + face-up G units in the G zone, as vgsim), cond 1 hand >= 5 (kind 7 zone 0x40001 compare 1 = retail shape,
59 retail rows), cond 0 kind 0 (exe case 0 = true), costs CB1 + SB1 + turn a FACE-DOWN Wakahirume (filter 1 22543) face up.
vgsim forced board (scratchpad t/waka.py): 5 in hand -> offered + resolves; 4 -> not offered. Most likely in game: a cost part
was not payable (no face-down Wakahirume left in the G zone, or no face-up damage for CB1). ASKED Tristen. If he had both,
the next suspect is the exe's AUTO cost-availability check for cost type 0x1C (turn face up) - exe read needed.
- ~18:40: Tristen confirmed he HAD a face-down Wakahirume + face-up damage -> real in-game bug. Also ruled out: gc1_gb_hook (neutral).
  Main suspect now: the exe's cost-availability for cost 0x1001C (type 28) on 0x470003 with filter 1 (name compare needs the card
  record; a FACE-DOWN G zone card may hide it) -> would kill EVERY "turn a face-down same-name G card face up" cost in game
  (vgsim always knows face-down cards, so it cannot see this). Handed to g-gaps-7 (engine writer) for the exe read / trace.

## Update 2026-11-30 ~19:30 - seventh g-gaps session (g-gaps-7, lead + only engine writer): held keys done (source + vgsim)
Exe reads (tools/re/vgdis.py; effect switch 0x1402f5140, index table +0x2f62b4, dword table +0x2f616c):
- **137 / 319** -> 0x1402fd2f0 (r9 = 0 / 1) builds FightActPutDamageZone; its state 2 (0x140333600) queues each target as
  (card instance +6, zone 0x0C) with NO player field, move mode 0x15 (137) / 0x25 (319 = face down). So the card goes to its
  OWNER's damage zone, on ANY resolved target (retail 319 only targets the deck top, but the handler is the same).
- **Call record vs 902**: FightActCall writes store type 3 itself (0x1403305e3 -> store_write_all 0x1400c7810 kind 3), outside
  the RC-placed event function 0x140315350 that facedown.c 902 skips -> number 1803 counts the put cards.
- **Discard cost record**: the cost payer 0x140321950 splits the paid cards: not on a circle -> FightActDiscard (0x14031f150,
  called at 0x140321c38), which writes type 2 (0x14033175a); on a circle -> FightActRetreat. Retail cond 57 reads cost-flag
  records during resolution -> cost records stay in the store; 1094 0x0204 counts the cost card.
- **Zone low 0x1f on the hand**: build_card_query 0x1400b9740 runs zone_high_resolve (0x1400b8980) then zone_low_qualifiers
  (0x1400b5f50) for EVERY high; case 0x1f (0x1400b60ac) adds a name criterion from select 0's last card (0x1400bf740).
Source fixes (NOT built; frozen output/test_mods untouched):
- G-CB06/002 #1 Deluge step 2: 137 + 1957 -> **319** (137 queues the move, 1957 flipped the card at once while still on RC; the
  move could land it face up). _GG_UNPROVEN emptied: 002#1, 004#1 (+S02 twin) ship. g_gaps_rows.py kept CRLF.
- G-BT10/002#1, G-CB05/013B#0 (+013W / S49B / S49W twins), G-BT13/003#2 released (skip sets emptied).
- G-BT11/083#0 released: scan of every card (retail + mods): no effect stands an opponent's unit (action 17 on opponent lows or
  on chosen opponent units: 0), so 181 + 1011 covers every reachable stand; _close says "exact for the pool".
- G-BT03/018#1 Keios: spec text fixed in fix_texts.py (reminder joins #0, #1 = DingDongDB's dropped 3rd line, the AUTO VC
  +2000); h-bt1x row copied to sets/g_bt03/_data/g_gaps_rows.py, wired as HAND['G-BT03/018'][1]; test copied to main
  (test_g_gaps_bt03_20261129, 2 OK).
vgsim (mirrored, tests OK): interp 319 honours its targets (deck top only for hi 0 / 0x19); interp hand zone (hi 4) honours
low 0x1f / 0xF6 / 0xF7; engine CONT 918 takes stat 23 (drive). Tests: cb06 17, cb05 19 (+ Priani.test_other_names_not_revealed),
extra4 12 (PurgeDrive expectedFailure removed), bt10 / bt11 / bt13 OK, 319 users (item8, standard_gaps, codes_m3 ...) 205 OK.
Rebuild + un-park pending (commander's go): g_cb06 (frozen until 1.8.36 is packed), g_bt10, g_bt11, g_bt13, g_cb05, g_bt03.
Keys to un-park after those rebuilds: G-CB06/002#1 004#1 S02#1, G-BT10/002#1, G-BT11/083#0, G-BT13/003#2, G-CB05/013B#0
013W#0 S49B#0 S49W#0, G-BT03/018#1. Still open: G-BT13/059#1 Ruhiel (parked, draw never fired), Wakahirume cost 0x1C (below).
### ~20:10 (g-gaps-7) - Wakahirume cost 0x1C: partial exe read (usage limit hit; continue here)
- Name filter 1 is NOT the cause: filter pair 1 -> name criterion type 2 (0x1400b90a1 -> 0x14011bde0); the matcher
  0x14011cb70 case 2 -> 0x1401257e0 -> name getter 0x140116200 / 0x140115a40 drop names only for HOLLOW cards (+0x5C bit 10);
  face-down is +0x5C bit 1 (0x1401184f0 / 0x1401196d0). A face-down G-zone card keeps its name.
- Cost type 28 on 0x470003: retail = 8 rows, filter 0 (DZ-BT06/FFR16 ...); ours with filter 1 = 12 G-BT01 / G-EB01 ACT rows
  (kind 3) + G-FC03/002 Wakahirume #1, which is an **AUTO** (kind 2, keyword 16 = GB2, VC) - check whether the AUTO path's
  cost check (ability_costs_payable 0x1400ac100, reached from ability_can_activate 0x1400ac6d0) handles type 28 differently
  for kind 2, and which kind the retail type-28 rows are. Next step: list retail type-28 rows' ability kinds, then read
  0x1400ac100's per-part branch for type 28 (pay kind via 0x1402ddfb0, cost type - 1).
- Parked list (119 keys) and CB07 17 / CB06 10 never-fired rows: NOT started.
### ~20:40 (g-gaps-7) - Wakahirume: no exe defect found in the row's shape
- Retail HAS AUTO rows with cost type 28 on 0x470003 (D-SS03/018, D-SS04/018, D-SS10/018, DZ-BT06/FFR16/18: event 3, CB1 + turn
  a face-down G card face up) and keyword-16 AUTO rows with active_kind/value 0 (DZ-BT06/FFR15 + 11). The only shape retail
  lacks is filter 1 on the type-28 cost, and the name criterion works on face-down cards (see ~20:10). So the row is payable.
- Unasked so far: was GB2 met? The gate counts the stridden VC (1) + FACE-UP G units in the G zone; a face-down Wakahirume does
  not count. First Stride of the game (G zone all face down) = GB1 -> correctly not offered. ASKED the commander to ask Tristen
  how many face-up cards his G zone had. If >= 1 face up and still not offered: trace live (next suspects: event 12 with header
  flags 0x10000, SB1 0x10002 in a 3-part cost) - a dynamic trace, not a static read.
### ~21:20 (g-gaps-7) - parked list: the "their 936 alternative Stride cost" cluster (7 keys)
- P2 (1972) takes ONE alternative cost entry, copied into the G unit's Stride row (so 0x230000 "this card" there = the G UNIT).
- **G-CB07/040 #1 Sonia DONE (source, not built)**: sets/g_cb07/_data/g_gaps7_rows.py (CONT 17706#1 -> 1972 amount 2, VG filter
  1 = 24703 Chouchou Debut Stage, Tirua; hidden row 2 = cost type 12 on 0x7D0001 RC + hand + filter 1 = Sonia 26740; exe: type
  12 -> pay kind 0xD = the query payer of types 17/32/37/38, read 0x1402ddfb0 table +0x2de33c), wired in hand_encodings before
  HAND; choice label written into the card file (backup output/backups/g_gaps7_choices_*). Test
  tools/vgsim/tests/test_g_gaps7_sonia_20261130.py 3 OK (hand, RC, wrong vanguard). Un-park G-CB07/040#1 after the cb07 rebuild.
- Still blocked (two-part alternative costs; P2 would need several entries per offer = engine change): G-BT12/066#0 Blue Espada
  (CB1 + retire a Blue Espada), G-BT14/008#0 + S03#0 Luard (CB4 reduced per grade 1 in drop + drop->deck), G-EB02/020#1 + S11#1
  Rozeeta (CB1 + two Musketeers drop->deck, Musketeer G units only). G-BT13/066#1 Easgal = an AUTO granting the cost for the next
  Stride this turn (needs a timed 623). Engine idea for a later round: 1972 amount = a hidden row whose step 0 holds N entries,
  costs_payable_hook copies all of them as option 2 (slot layout allows 3 entries total today).
### ~22:00 (g-gaps-7) - Wakahirume is a REAL bug (Tristen: 3 face-up G cards + a face-down Wakahirume): trace plan written
bench_ggaps/trace_wakahirume_plan_20261130.md (DD2_TRACE_WAKA log lines in six existing hooks: firecore, cantrig, ab_usable,
costs_payable, gb, cond; how to read them; the one-fight test for Tristen). Sent to the commander; he fits it into a build after
1.8.37-T. g-gaps does NOT install it. Retail G units use event 12 (6 rows): trigger shape is retail.
### ~20:15 (g-gaps-7) - Wakahirume trace patch BUILT in the bench (not pushed)
See bench_ggaps/trace_wakahirume_plan_20261130.md "BUILT" (push list, build script build_trace_waka.ps1, self test 0 failed on
13.2.3). Push only after "1.8.37-T packed"; rides 1.8.38-T with the rebuilds. NOTE: bench_ggaps/engine + bench_ggaps/addon are
STALE (lane.py bench build refuses both 13.1.2 and 13.2.3 on the author-reviewed gate); bench_ggaps/addon_tw = a fresh main copy.
### ~20:40 (g-gaps-7) - Wakahirume after Tristen's answers (ACTs with the same flip cost WORK; "Oracle" = keyword on the card)
- Keyword: header keyword 16 only. Exe gate 0x140319200 case 16 = 0x140169670(fighter, ability's card 0x1400abb50, 2) = GB2
  (case 15 = GB1 n 1, case 31 = GB3 n 3); 16 < 34, no gate kill. "Oracle" has NO keyword on our row: it is the step-0
  condition (kind 7 hand 0x40001 >= 5), as retail does such "active when" texts. The author has no Oracle keyword in his rows.
- Header flags 0x10000 = the AUTO "may pay" form (620 retail AUTO rows). Trigger event 12 scope 1 = retail G units' shape.
- vgsim hunts: 22543 #1 triggered 1040, started 1040, completed 128 (912 cancelled: hand < 5 / cost; 303 GB gate). So vgsim
  fires it; the game does not. The vgsim/exe difference is NOT found statically yet.
- NEW prime suspect: Soul Blast on a G UNIT. No retail G unit pays SB (scan: 0 retail G rows with cost type 2). Ours: G-FC03/002
  #1 (CB1 + SB1 + flip), G-EB01/004 Omega AUTO (CB2 + SB1, placed on VC), G-BT01/001 Chronoscommand AUTO (CB2 + SB1 + discard,
  attack hits); the author's DZ-BT12/001 ACT too. Saint Blow & co (working) pay CB + flip, no SB. Asked the commander to ask
  Tristen whether Omega / Chronoscommand ever offered their cost. The trace's "costs payable" line settles it in game.
- ~20:50 commander: 1.8.37-T building (Tristen vt98 / testers vt97). Still HOLD. At push time re-apply the trace PIECE + flag
  onto the CURRENT tools/addon/addon_gpieces.py (bench_ggaps/patch_gpieces_tw.py PATH does it; diff first), do not copy addon_tw's
  file over main (main may have moved).
### ~21:15 (g-gaps-7) - user: "fix them" (all open G items). Event-499 group decoded (no fixes yet)
- Two trigger records on one row are ORed by the exe (retail DZ-BT08/038 Cephis; filters inside one record are ANDed).
- "this unit is put into your deck from RC" (sub 22 / 11): G-BT13/046#3 094#2 101#1, G-CB07/031#0 035#1 -> candidate our 913
  (gbt01.c: your rear-guard to the deck BOTTOM by your own card's EFFECT) + "event card = this card"; check costs / top-of-deck
  cases before using it.
- G-BT14/005#1 (sub 12, put into G zone from VC): event 1955 fits, BUT the row also needs action 1052 (additional turn, skip ride
  phase...) + cost 1033 (turn 4 ZTB face down): extra-turn engine piece = big; leave parked unless asked.
- One-card sub-0 timings: G-BT13/077 (opponent's unit in this column retired during your turn: retail 319 front row any player
  + 174 by your effect -> two trigger records), G-BT13/078 (engorged unit retired by your engorge VG), G-BT13/079 (your VG
  becomes engorged: our 915 is "this unit"), G-CB07/012 + S10 (put into G zone face up), G-CB07/043 (harmony count reaches 4).
- G-EB03/007 + S03: a CONT "cannot be normal called without a grade 4 Gallop" (not an event).

## Update 2026-11-30 ~23:30 - eighth g-gaps session (g-gaps-8, lead + only engine writer): "put into your deck from RC" done (source)
- Event-499 sub 22 (0x2FA) / sub 11 (0x2FC) "this unit is put into your deck from RC" = event 445 + trigger filter 907 0x100 (as
  G-TCB01 _sub22). EXE READ: FightActReturnDeck state 6 (sub_1400f1990) collects the act's records by position 8 (0x1400c8670
  edx 8) and fires 166 / 169 / 287 / 445 per record (445 at 0x1400f1d65); event_core_walk 0x140313200 walks position 8 (deck)
  first, so the card hears its own 445 from the deck. gc1.c filter 907 already reads any position: NO engine change.
- vgsim MIRROR FIX (interp.filter_ok 907): read any ePosition (exe_zones.POSITIONS), not only circles. Before this, vgsim never fired
  ANY 445+907 row (G-TCB01/036#2 038#3 070#2 too: their coverage lines were other rows).
- import_super.py (g_bt13 + g_cb07 copies ONLY; CRLF kept): (1) sub-22/11 map, (2) GB rule: header keyword == GB_KEYWORD[n] ->
  cond 699 becomes kind 0 (no 2nd gate), (3) Super Counter Charge (action 6 on target 1) -> retail select 0x70003 + 0x1b0000.
  Rows merged by TARGETED merge only (scratch import, take the key): super_hand.json G-BT13/046#3 101#1, G-CB07/031#0 035#1
  (+ _flagged keys dropped). Backups output/backups/super_hand_<set>_before_g_gaps8_20261130.json.
  DRIFT: a fresh G-BT13 import differs from the current super_hand.json on G-BT13/098 #1/#2/hidden (left alone) - never full re-import.
- G-BT13/094 #2 Laser Blackguard: hand row sets/g_bt13_ultimate_stride/_data/g_gaps8_rows.py (wired in hand_encodings after P2):
  445+907, GB1 keyword, step 0 = 022 #1's search with grade != 2 (filter 23) + filter 8 63; INEXACT: "charging" not checked (the
  marker row is dropped on the move), may call to the RC it left.
- Forced tests: tools/vgsim/tests/test_g_gaps8_deck_from_rc_20261130.py 12 OK (031 deck bottom / top / drop / hand; 035 GB2 with VC G
  unit + no 2nd gate + GB1 refused; 046 +20000 from 2 face-up in bind, itself not counted; 101 cost + bind + call, GB0 refused; 094
  calls the non-grade-2 charge card, GB0 refused). test_force_gguard 10 OK; test_interp's Coverage test fails as before (alone run).
- NEW FINDINGS (lists in side-session-notes/local_4f67ea2b.../g-gaps-8_findings_gb_gate_cc_20261130.md): (A) 107 built rows carry GB
  keyword N + "face-up G zone >= N" (abilities wait one Stride); (B) 27 built rows use the Super's Counter Charge on target 1
  (vgsim CC 0; retail never). Importer rules exist in 2 copies; the other sets need targeted merges + rebuilds (commander's call).
- After "1.8.37-T packed": rebuild g_bt13 + g_cb07 also for these (un-park G-BT13/046#3 094#2 101#1, G-CB07/031#0 035#1).
- Next: event-499 one-card timings (G-BT13/077 078 079, G-CB07/012 S10 043), then the old 6 sub-events table in g_keywords_basics.md
  (line ~201 says 4/5/7/14/17/18 were built 2026-11-17 in the G test engine: check before working on them), Unite, the park list.

## Update 2026-11-30 ~23:45 - ninth g-gaps session (g-gaps-9): 1.8.37-T packed + installed -> pushes, shared rules, rebuilds
- Wakahirume trace PUSHED (Tristen only): bench engine_g gc1.c / vgdd2_engine.c -> output/engines/engine_g_test (cmp of the
  .before_trace_waka backups vs main: unchanged); patch_gpieces_tw.py applied to tools/addon/addon_gpieces.py (result == addon_tw;
  backup bench_ggaps/addon_gpieces.py.before_tw_push).
- Commander (A) YES + (B) "exe first": BOTH rules now live ONCE in tools/donor_modtool/modtool.py build_ability (every set's spec
  row passes there): _gb_single_gate (header GB N keyword 15/16/31 + step cond kind 7 on 0x470002 count N -> kind 0; skipped when
  the step ORs conditions, count_compare high half 2) and _cc_on_selected (action 6 target 1 -> select 0x70003 number N|N<<16 +
  target 0x1b0000 + select index, amount 0; retail select checked: zone + number only). Per-set import_super copies (bt13 / cb07)
  are now redundant but harmless. Test tools/donor_modtool/test_g_rules_20261130.py 6 OK. Scan of built ability_rows.bin before the
  rebuilds: 107 GB + 27 CC rows, == g-gaps-8's lists (scratch scan script: modtool._cc_on_selected(modtool._gb_single_gate(row))).
- EXE READ action 6: effect switch case 0x1402f5208 -> 0x1402fac40: returns 0 when the target list count ([r8+0xc]) is 0, else
  builds FightActCounterCharge (vtable 0x140804a08, size 0x1a0) from the target list (0x1400c6240, flags 0x280); NO amount read
  (action 5 Soul Charge calls 0x1402f6780 for the amount and stores it at +0x1a4). Target 1 = the player -> nothing turned face up.
- Rebuilds (heavy lane, logs bench_ggaps/run_g9_*.log): A = bt03 0.1.8, cb05 0.1.7, bt13 0.1.6 (built BEFORE the CC rule: redone as
  0.1.7 in C); B = bt10 0.1.14, bt11 0.1.8, cb06 0.1.8, cb07 0.1.7; C = bt13 0.1.7, bt14 0.1.8, eb02 0.1.8, chb02 0.1.11, tcb02
  0.1.19, bt07 0.1.15, bt08 0.1.25, bt12 0.1.6, chb01 0.1.9, rc01 0.1.5, td15 0.1.4. HELD: g_tb02 (GB row G-TB02/031#0) and
  g_thd02 (CC row G-THD02/013#1): the Touken/Hanamaru crash helper works there; ask the commander.
- Un-parked after A (unpark_report.py, report bench_ggaps/unpark_g9_a.md): G-BT03/018#1, G-CB05/013B#0 013W#0 S49B#0 S49W#0 (115 left).
  PACK-READY batch 1 sent (bt03, cb05).
- ~06:10 2026-12-01 (g-gaps-9): ALL rebuilds in. B: bt10 0.1.14, bt11 0.1.8, cb06 0.1.8, cb07 0.1.7. C: as listed above, all exit 0.
  D (commander's go, crash helper stopped): tb02 0.1.5 (check_refs FAIL on G-TB02/005 + S02 = same as 0.1.4 on 11-29, a cross-step
  0x1f0000 grant; vgsim half run with --only vgsim: all OK) and thd02 0.1.2 OK. Rescan of all built vintage_g_*: 0 GB / CC rows left.
  Un-parked 12 more (bench_ggaps/unpark_g9_bc.md): G-CB06/002#1 004#1 S02#1, G-BT10/002#1, G-BT11/083#0, G-BT13/003#2 046#3 094#2
  101#1, G-CB07/040#1 031#0 035#1 -> park file 103 (later 102: another session). PACK-READY batches 1-3 sent; commander packs 1.8.38-T.
- Next for the g-gaps lead: brief items 1-3 (event-499 one-card timings, Unite, the park list); Wakahirume waits on Tristen's trace log.

## Update 2026-12-01 ~09:30 - g-gaps-9, user: "keep working on the rest of the bugs": event-499 one-card timings
- CORRECTION to ~23:45: in our exe action 5 = draw, 7 = Soul Charge (both read the amount via 0x1402f6780); 6 = Counter Charge
  (no amount). Select number = count << 16 | MODE (low half: 1 choose N (+ chooser 256 = up to), 2 call to a circle, 5 all of
  them; vgsim interp.MODES). The shared CC rule wrote N<<16|N (= a CALL mode for N >= 2): fixed to N<<16 | 1 in modtool and in
  the bt13 / cb07 import_super copies; scan: every built CC row is CC1 (0x10001), nothing shipped was wrong.
- G-BT13/077 Fire Chase: retail event 226 (D-BT10/016 #1; dispatcher case 0x1402d5d74: holder's owner = turn player + column test
  on the EVENT RECORD's +0x10 = the RC the retired card left -> trigger records of retires are built BEFORE the move). Effect
  0xe000e + gc1.c filter 917 value 1 (no engine change; a value-2 "previous position" idea was wrong and reverted). vgsim: 226 was
  NEVER fired (retail gap too): now fired with the 71 group + the dispatcher rule; standby subject_pos = ctx "left" when given.
- G-BT13/078 #1 Arzene: retail 202 + trigger filter 8 62 (source has Engorge). INEXACT: "engorged" not checked (marker dropped).
- G-BT13/079 Savage Ranger: gc1.c 915 + marker 0x103 = your OTHER unit (addon_gpieces 915 dispatch) + trigger filter 907 0x2 (VC);
  CC2 (printed; their row had SC2); hidden engorged marker row 1 (keyword 201) + 919 on the chosen units.
- G-CB07/012 + S10 Elly #2: NEW gc1.c event 1967 "this card is put into the G zone face up" (gc1_gzone_from_vc_check now fires
  for any Unstride act ending face up in the G zone: 955 still only from VC; a G guardian's 207 return fires 1967), circle 23,
  GB2 keyword 16, 1957 on 0x230000. Event 1967 free (author has no 19xx events; 1964 / 1965 are our ACTIONS).
- Rows: sets/g_bt13_ultimate_stride/_data/g_gaps9_rows.py, sets/g_cb07_divas_festa/_data/g_gaps9_rows.py (wired in hand_encodings).
  Forced tests tools/vgsim/tests/test_g_gaps9_timings_20261201.py 11 OK; 12 related suites 141 OK.
- ENGINE PUSHED (commander told first): engine_g_test gc1.c (event 1967 + self tests) + vgdd2_engine.c (bench mirror: 915 / 1967
  dispatch + a 915 self test; NOT used by add-on builds); tools/addon/addon_gpieces.py via bench_ggaps/patch_gpieces_g9.py (backup
  bench_ggaps/addon_gpieces.py.before_g9_push). Bench build output/engines/g_gaps9_events (13.2.3 Tristen): self test 0 failed.
  TRAP seen: the first self test mapped the exe LOW (0x0227...) -> 49 false layout failures; a rerun mapped high -> 0 failed.
- G-CB07/043#2 Lauris stays parked (reason rewritten: harmony is granted on the Harmony AUTO's resolution; no event to hang on).
- Unite (GC calls not counted): matters in the OPPONENT's turn for G-BT10/055, PR/0444 (CONT on GC), G-BT10/013 + S09 (placed on
  GC), G-BT10/006 + S04, G-BT07/027 (intercept grants). Exe history type 61 "Call" (data/exe_history_types.json) may be the exact
  count, but where the exe writes it (and whether guardians from hand count) is NOT read yet; vgsim never writes 61.
- ~09:50 g-gaps-9: batch E built (bt13 0.1.8, cb07 0.1.8), un-parked G-BT13/077#0 078#1 079#0, G-CB07/012#2 S10#2 (98 left).
- USER BUG (1.8.38-T, in game): G-BT14/014 Chronojet Dragon Z's P2 bind-from-drop Stride cost never went through. CAUSE (static):
  gc1_p2_stride_cost copied the offering card's hidden-row cost entry as option 1 with card +0 / slot +0xC fixed but ability
  number +4 / step +8 still the HIDDEN row's -> the entry's owner key named no row of the G unit. FIX: +4 / +8 from the row's own
  discard entry (e1); self test "P2: option 1's owner key" OK; bench build 0 failed; gc1.c PUSHED (backup
  bench_ggaps/engine_g/gc1.c.before_g9_p2owner). Hits every P2 offer (Sonia, BT13/006, BT11/005, BT14/054, EB02/046). Not seen in
  game yet; vgsim cannot model the owner key (its P2 tests already paid: test_g_gaps_p2_rows_20261130 + Sonia 9 OK).
- PACK-READY 4 sent (bt13 0.1.8, cb07 0.1.8 + this engine fix) for 1.8.39-T. Next brief: side-session-notes/local_41cee2f4-.../g-gaps-10_brief_20261201.md.
