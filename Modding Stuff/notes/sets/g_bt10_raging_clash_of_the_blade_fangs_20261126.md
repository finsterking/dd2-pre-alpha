# G-BT10 Raging Clash of the Blade Fangs (C3 builder B, 2026-11-26) - 0.1.10 = TEST BUILD DONE

Test build only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.
Gate line of every run: `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.

- Folder `sets/g_bt10_raging_clash_of_the_blade_fangs`, mod `vintage_g_bt10` **0.1.10** (`output/test_mods`).
- Ids 25101-25204 (104 main), SP S01-S21 25231-25251, Re:01 25261 (= G-BT03/003); Re:02-04 are vintage retail reprints (not
  made). `g_ids_free.py 25100-25299`: free.
- DingDongDB 129 codes; Super drafts 172 + 31 hidden (22 flagged); faces 258 (256 official + S15). Name part **502 Garmore**
  (registered as 488, moved 2026-11-26: 488-501 are the add-on's PART_REMAP targets, off-limits for C3). Test name_part_not lines: Love / Loveholic Tamanoi (036), Blockade / Blockade Ganga (014).
- Errata: only S15 Parasaulauncher (main = G-TCB01/017, which already holds the old text). Face EN = the HD old-text scan,
  JP = the original gbt10_125 (not "up").
- Template trap again: `new_g_set.py`'s G-BT01 LB4 lines named G-BT10/059 and 088, REAL cards here (would have overwritten
  their #0 rows); removed before the first build.

## Engorge (keyword 62) on real cards - for g-engine

Probe `output/c3_builder_b/scripts/c3b_bt10_engorge_probe.py` -> `output/c3_builder_b/bt10_engorge_probe_0114.txt`: 15 checks,
0 failed (Desperado RC/VC, Savage Head, Gigant Flame #1/#2, Gaia Dynast "becomes engorged", Fullfire Elk; Erasmo shown).

Bugs found and fixed (0.1.1 -> 0.1.3):
1. **Engorged marker always on (shared importer bug)**: STATE_ROWS builds the engorged (201) and successful (203) markers
   from D-BT05/039#1, which is **kind 1**, so the hidden marker row is on the card all the time: filter 8 = 201 is always
   true, every Engorge card counted as engorged from the start (Desperado +5000 / Savage Head +3000 before attacking).
   Granted-only rows are kind 0 (the Super's own hidden rows, and the charging template D-LBT03/001#1 already is). Fixed in
   BT10's `_data/import_super.py` (`"kind": 0` on all three STATE_ROWS). **Still wrong in the other copies: G-TCB01 (8
   engorged markers) and G-TCB02 (11 successful markers)**, and the g_bt01 template that new_g_set.py copies.
2. **Engorge retired EVERY other rear-guard**: the Super's BT10 Engorge rows have no chooser 256 on the "any number" retire
   select (its G-TCB01 rows have it). Set on 007 #1, 015 #0, 016 #0, 061 #0, 064 #0 (S-copies follow).
3. 016 #1 / #2 Gigant Flame, 066 Fullfire Elk: were text only; now encoded (action 79 cannot attack vanguards + engorged
   filter; 918 CONT +5000 per other engorged; Elk = 144 + 1074, choose an engorge unit, marker + 919 on it).

Rows for g-engine:
- 066 Elk: action 919 on a CHOSEN unit (0x1b0000), not 0x210000: gc1.c reads the targets, vgsim does; only 0x210000 was proven
  (G-TCB01). Also "you may" is not asked. Label INEXACT.
- 064 #1 Erasmo "when this unit is engorged and retired from RC": the marker is gone once the card moves; nothing reads
  "was engorged when it left". Fires on any retire from RC (probe). Label INEXACT; needs a piece.
- Keyword > 34 effect rows (main prints, 19): Unite 59 (005 #2, 012 #0, 013 #2), Shadowstitch 68 (008 #2, 018 #0, 018 #2,
  035 #0), Bloom 52 (042 #1, 101 #0), Rush 51 (040 #0, 091 #0), Brave 57 (003 #2, 023 #1, 045 #0), Engorge 62 (007 #1, 015 #0,
  016 #0, 061 #0, 064 #0). Plus markers.

## Run 0.1.4 (`output/c3_builder_b/g_bt10_..._vgsim_20261126_0809.log`)

5100 fights, 0 crashes; coverage 282 / 283 (024 #0 Hallborn still on the Super's event 499); negatives 24 / 0 failed;
never completed 20; **text gate FAILS: 19 unparked text-only rows**.

## Left (next pass)

- 20 never-completed rows, some real bugs: 007 #2 Gaia Dynast (cancelled 3784 / 3784: condition 1074 reads this unit's
  previous position, not the retired rear-guard's), 082 #1 (cost unpayable 4059 / 4059), S15 Parasaulauncher (cost
  unpayable), 011 #0/#1, 013 #2, 054, 076, 093 #1 (condition false), 024 / 042 #1 (trigger filter), 044, 070, 083, SP copies.
- 19 text-only rows: P1 dynamic counts (002 #1, 004 #1, 010 #1), one-offs (001 #1, 049, 027 #1, 056, 068 #1, 069 #1 retired
  "by your card with X"), Blau (020 h, 022, 038, 092), 043, 101 #1, 103, 077 #1, 078, 080, 091, 096 #1. Each needs a real try
  with existing pieces before a label.
- Verdicts: `audit_verdicts.json` is the 0.1.0 draft; redraft after the next pass.

## 2026-11-26 part move (0.1.5 / 0.1.6)

Garmore 488 -> 502 (g_era_parts.json, new_name_parts.json, _test_name_part_mod_jp.h comment; re-import: the rows filter on
502). Builder A moved its 489 / 490 to 503 / 504; 0.1.6 holds nothing in 488-501. The 0.1.5 vgsim run stopped at name_parts
on 48 retail / author-card findings (D-TB06, D-TB02, DZ-BT09 ...), none of ours: a shared carddb.py / check_name_parts.py
change after 08:09, reported to the commander and bug-desk. 0.1.4's run (above) had 0 findings.

## 0.1.7 - 0.1.9 pass (2026-11-26 evening, after the PC crash)

Probe `output/c3_builder_b/scripts/c3b_bt10_017_probe.py` -> `output/c3_builder_b/bt10_019_probe.txt`: **29 checks, 0 failed**
(each fix with a positive AND a negative board). Engorge probe (15 checks) unchanged.

Fixed / encoded (all exact unless said):
- **001 #1 Ogma Ritual 5** (commander item): keyword 22 active 1/5 (the Super row's own header = D-PR/1038 standard); their 909
  -> G-FC03/010's step 1 (number 952, chooser 1) on zone 0x7D0018 (opponent's RC + hand, they choose) + action 20; their 808 ->
  1082 count 3. Probe: 4 grade 1 in drop -> no ACT; retire 3 -> opponent drops 3 -> draw; retire 1 -> 1 dropped, no draw.
- **007 #2 Gaia Dynast** (cancelled 3784/3784): 1074 -> exe condition 55 (by your vanguard's ability) on event 415.
- **054 / 076** "placed on RC due to the effect of a card": 1074 -> exe condition 125; 076 also got its missing GB1 condition.
  Note `{i:11}` is a power MINUS: 054 / 076 get -2000 and Boost (probe: 9000 + 3000 Dynast - 2000 = 10000).
- **011 #1**: + condition 125 (effect or cost of your card). 011 #0 / 093 #1 / 082 #1 / S15 were fine (fight decks lack a
  Luard vanguard / grade 3 Blau in soul / Hyakki Vogue Reverse; S15 lost its unit to the Gaia vanguard's own Engorge).
- **Counter Charge (11 rows: 007 #3, 021 #1, 022 #1, 027 #1, 033 #1, 044 #0, 050 #1, 074 #0, 095 #0, S05 #3, S12 #1)**: the
  Super's CC (action 6 on target 1, no select) flips NOTHING (probe log "Counter Charge 0", G-BT07's 0.1.6 finding) -> retail
  shape (select 0x70003 + action 6 on 0x1b0000, alone in its step; shared steps split as G-BT07 _CC_SPLIT). **Likely in other
  C3 sets too** (the template does not convert it): reported to the commander.
- **042 #1 Bloom** (never triggered): filter 1 = 25142 compares the G unit's PRINTED name -> gc1.c filter 910 (a name of your
  vanguard, heart included) as the trigger filter (exe trigger filter check: read). Probe: heart copy called -> both +8000.
- **046 Brave marker** (keyword 57 hidden row): its Brave sits on a GB1 CONT row, so 024's filter 8 = 57 never saw it.
- **024 Hallborn**: the 499 ("retired from GC") trigger emptied, the 415 half kept. INEXACT ('or GC').
- **027 #1** Unite into G zone = event 955 + Unite cond; **056** = event 47 + GB1 + 1088 == 0; **068 #1** = event 367 + 125
  (INEXACT: cost retires + source name).
- **013 #2** labelled INEXACT (Unite on GC: a guard call writes no history 50 in vgsim; exe unverified).

Verdicts redrafted from the 0.1.9 labels: **250 ok / 25 INEXACT** (main + SP rows; 0.1.0 draft backed up in the scratchpad).

### Still INEXACT (main prints, 22) and what each needs (g-engine lines)
- Text only, need a count / reference piece: 002 #1, 004 #1, 010 #1 (their 905 counts: "the number of face-up G cards / High
  Beasts revealed / ..."), 049 #0 (reveal 3, lowest grade to hand), 069 #1 (905 count + "your card with Rex" source).
- Text only, their filter 9 / 499 sub-events: 038 #0 (placed on VC by ride or Stride from grade 3), 077 #1 (placed on the same
  row as this unit), 092 #0 (your RG stood by your Blau vanguard's effect), 096 #1 ("that unit": earlier-step reference), 101 #1
  (another unit with the same name as THAT unit), 103 #0 (bloom unit placed on VC or RC + "the same name as the placed unit").
  **043 #0 can be done next pass** with two triggers (64 + 910, filter 1 = its own name) - not in 0.1.9.
- 022 #0: their event 173 ("your Blau unit rides this unit") has no native twin.
- 020 #1, 078, 080, 091: the granted / scheduled row is left out (flagged Super rows).
- 013 #2 (Unite on GC), 024 #0 (retired from GC event), 064 #1 (engorged when it left RC), 066 (919 on a chosen unit, no
  "you may"), 068 #1 (cost retires + any-source name filter).

### Run 0.1.9 (`output/c3_builder_b/g_bt10_raging_clash_of_the_blade_fangs_vgsim_20261126_2029.log`)
name_parts 0 findings; coverage **284 / 284**; scenario negatives 24 / 0 failed; **5100 fights, 0 crashes**; never completed
**14** (was 20); **text gate FAILS: 15 unparked text-only rows** (002 #1, 010 #1, 022 #0, 038 #0, 043 #0, 049 #0, 069 #1,
077 #1, 092 #0, 096 #1, 101 #1, 103 #0 + SP S02 #1 / S08 #1; parking = commander).
- Never completed, explained: 011 #0 / #1, 082 #1, 093 #1 = probe-proven, the fight decks lack the board (Luard vanguard,
  Hyakki Vogue Reverse, grade 3 Blau in soul); 013 #2 + S09 #2 = INEXACT Unite on GC; S05 #2 = 2 triggers, CB unpayable (main
  007 #2 now completes); 044, 070 / 083 (Forerunner), Re:01 #1, S02 #2, S03 #1, S17 #0 = never used in fights.
- Row check "new": S13 #1 (SP of 015 Desperado) CONT +5000 / crit missing = correct now: the engorged marker is kind 0, the
  scenario board has no engorged unit (015 #1 had the same line; Engorge probe proves +5000 when engorged).
- Keyword > 34 effect rows (main prints): 19 as listed above (042 #1 Bloom re-encoded, still keyword 52); markers +1
  (046 Brave 57). Gate line: `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.

## 0.1.10 (2026-11-26 late): template pull + 802 re-audit + parking

- **Template pulled** (g-engine's earlier-step push: STATE_ROWS kind 0, chooser block, 913 IS refs, 802 counts flagged, hidden
  slots closing up) into `_data/import_super.py` (old copy + super_hand / super_rows backed up in the scratchpad), re-imported:
  166 + 32 hidden, 29 + 6 flagged. Row diff checked: Engorge choosers now from the importer; the 802-count rows (007 #2, 011 #1,
  032, 054, 064 #1, 074, 076) flagged and covered by OWN; **101 #1 now imported via filter 913 (NOT chosen in step 0)** = exact
  (probe +3000 with / +0 without a same-name unit) -> un-parked; 093 #0 = importer's 206 "counts as grade 3"; S16 +hidden #3.
  **Pack guard: 101 #1 uses 913 IS** (an add-on engine without GC1_913_IS refuses the set).
- **802 rows** (their 802 is a family; only count 5 = 1074): 032 #0 count 9 -> 125 (exact); 074 #0 count 9 -> 125, count 10 +
  source filter 8 = 62 ("retired due to engorge") -> 1026 (INEXACT: vanguard Engorge only); 011 #1 125 now in slot 0 (1074 out);
  064 #1 conditions 0 (event 144 = from RC; "engorged" count 16 stays INEXACT).
- **043 #0** encoded: triggers 64 + 910 (filter 1 = own name), select zone 0x130001. INEXACT (GC from hand only; self-guard
  triggers too). Probe +4000.
- **Parked** 14 rows in `notes/sets/g_parked_abilities.json` (002 #1, 004 #1, 010 #1, 022, 038, 049, 069 #1, 077 #1, 092, 096 #1,
  103, S02 #1, S08 #1 ... with the piece each waits for); 043 / 101 un-parked.
- Probe 0.1.10: 35 checks, 0 failed (+ SM 032 bind / LA 074 hand + CC on Dynast's Engorge / NI 043 / EL 101).
  vgsim note: Dynast #2 "call that card" also calls it from the HAND if it left the drop first (event card 0x2E is not
  re-checked) - exe behaviour unverified.
- Run 0.1.10 (`..._vgsim_20261126_2223.log`, name_parts skipped: pr04 / pr06 part 506 conflict): coverage 284 / 284, negatives
  25 / 0 failed, **5100 fights 0 crashes**, never completed 14 (0 new), **text gate PASSES** (13 parked here). Verdicts 250 ok /
  25 INEXACT (101 #1 ok; 074 INEXACT).

## 0.1.11 (2026-11-26 night): current template (905 / 912 count maps)

Re-pulled the template again (g-engine's map_905_results / map_912_called / map_905_gzone + exact map_833), re-imported:
167 + 32 hidden, 28 + 6 flagged. Row diff: only **049 #0** changed - imported with number 959 (= EVERY revealed card), but the
text takes ONE card of the lowest grade -> pinned to exactly one (0x10001), INEXACT (lowest grade not checked; their 905
amount2 -9), un-parked; OWN keeps the importer's clear of their 905 helper (`_with_remaps` carries only `set`). 093 #0 keeps
its "grade 3 Blau in soul" condition since 0.1.10 (map_833). 013 #2 / S09 #2 relabelled with g-engine's exe answer (a guard
writes no history 50: needs a GC-call count piece).
Probe 0.1.11: 36 checks, 0 failed (+ FG 049: 1 revealed card to hand, 2 to drop).
Run 0.1.11 (`..._vgsim_20261126_2320.log`, full, name_parts back): name_parts 0 findings, coverage 284 / 284, negatives
26 / 0 failed, **5100 fights 0 crashes**, never completed 14 (0 new), text gate PASSES (12 parked here). Verdicts 250 ok / 25
INEXACT.
