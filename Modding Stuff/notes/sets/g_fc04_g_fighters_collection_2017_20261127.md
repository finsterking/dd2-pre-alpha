# G-FC04 G Fighters Collection 2017 (C3 builder B, 2026-11-27) - 0.1.2 REPORTED (re-import waits on g-engine's G guardian package)

Test build only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.

- Folder `sets/g_fc04_g_fighters_collection_2017`, mod `vintage_g_fc04`, ids **25301-25375** (75 main, no SP / Re), from
  `new_g_set.py G-FC04 g_fc04_g_fighters_collection_2017 vintage_g_fc04 25300 25400` on the CURRENT g_bt01 template
  (2026-11-26 late: 802 flags, 913 IS, map_833, map_905_* / map_912_called, hidden slots closing up). `g_ids_free.py
  25300-25499`: free. Neither the author's package nor our sets hold G-FC04.
- Template trap again: the G-BT01 LB4 line named G-FC04/059 + 088 (real FC04 cards) -> removed; a G-BT01 constant comment
  said "G-FC04/040" -> fixed (unused).
- DingDongDB 75 codes (3 per clan, 25 clans): 51 G units + 24 units. No errata ("Updated" texts / "up" images): none.
  Faces 150 / 150 official (0 errors). No new name parts (no "X in its card name" text).
- Super import: 45 imported, **57 flagged**, 14 hidden imported, 6 hidden flagged, 3 auto text rows. FC04/004 #1 = numbers
  952 then 960 (g-engine's "units called" recipe).

## Blocker: 24 rows wait on a g-engine piece

G-FC04/049-072 #1: "When this card is discarded from hand for the cost of calling '<named G guardian>' from the G zone, ...".
Super: event 499 + filter 9 0x780002d4 (sub-event 0). No event for "discarded for the G guardian call cost" (187 = Stride
cost). Asked g-engine (cc commander) 2026-11-27: event fired per card discarded for a G guardian call's cost, source = the
G guardian (trigger filter 1 = its id), vgsim twin, EV499 map. Park these 24 until it lands.

## Builds
- 0.1.0: check_refs FAILED - 021 #2 (granted, Wave 2nd-4th) schedules row #3 that the importer left out (their 905 amount2
  -13 = place mode). Fixed: HIDDEN 021 #3 = Super 15991#3 without the 905, Wave check = filter 8 = 48 on the called unit;
  INEXACT (called to any RC, not "the RC of the unit that attacked").
- 0.1.1: builds clean (exe checks 0 findings). Visual: raw DDB markup in 006 / 013 / 037 EN -> fix_texts EN_FIXES ({i:9} SB,
  {i:12} critical, {i:19} shield noun). Describe 74 concept mismatches = the flagged / text-only rows (next: hand pass).
- Heart scan (commander 2026-11-26: "X on your VC" must be 0x360006): to run on the hand rows before the release.

## Next
1. fix_texts rerun (0.1.2), hand pass over the ~33 non-499 flagged rows + text rows (`_data/hand_encodings.py`), keyword > 34
   count + gate line, park the 24 G guardian rows with the piece.
2. Audit + verdicts, probes for rare / never-completed rows, fights, report.

## Hand-over state (2026-11-27 ~01:00, C3 builder B session moved to a fresh chat)

- Built: 0.1.1 in output/test_mods (clean). fix_texts EN_FIXES for 006 / 013 / 037 are written but NOT yet built (next: 0.1.2).
- Asked the commander (local_f3cccadf-a6e7-4476-acba-bf3de21d999c) + g-engine (local_9263e448-75fc-4df1-a1b5-e3be53d957b7):
  (1) event "discarded for the cost of calling G guardian X" for 049-072 #1 (24 rows); (2) 025-048 #1 (25 G guardian rows) cost
  "turn a face-down G GUARDIAN face up" = Super filter 9 0x1e000002: option A = g-engine filter + template map (then re-import),
  option B = cost 0x1001c on zone 0x470003 without the filter, INEXACT. WAIT for the answer before encoding those 49.
- Hand rows to do now (GB8 G units, `_data/hand_encodings.py` OWN + `_with_remaps`), from the Super rows (card N = Super
  15970 + N, e.g. 007 = 15977):
  - 007 #1 (15977#1): step 1 cond 808 sv 15 count 3 = "3+ units retired" -> cond 1082 count 3 cmp 1 (as G-BT10/001), exact.
  - 013 #1 imported, its scheduled hidden #2 (15983#2, end of that battle: cond 10 power >= 80000; their 912 "+10000 per this
    unit's critical" to your RCs) was left out: needs a per-critical number (dyn 119 = this unit's critical exists for SELECT
    counts only) -> try 918 / a 958-962 count, else INEXACT.
  - 012 #1: granted row 15982#2 (event 499 sub 22 "when this unit rests") left out -> look for a native "this unit rests" event.
  - 003 #1 (their 938 count store: heal up to 5, deal 1 damage per healed), 006 #1 (SB any number + per SB power; 912 0x401,
    808 sv 981, action 981), 010 #1 (905 -6 select mode), 014 #1 (action 911), 017 #1 (action 985), 018 #1 (action 688 = extra
    phases), 024 #1 (905 -4), 008 #1 (EV499 sub 24 "opponent's unit placed on GC from hand").
- Then: heart scan (0x20001 vs 0x360006 on "X on your VC"), keyword > 34 count + gate line, park what waits on pieces (with
  reason + piece, board post via the commander), audit + verdicts, probes, fights (`c3b_fights.ps1`, name_parts ON), report.

## 0.1.2 (2026-11-27 01:05) - commander: option A (g-engine's G guardian package after piece C)

- 007 #1 encoded (cond 1082 count 3), probe `c3b_fc04_probe.py`: 3 retired -> +10000 / crit +1, 2 retired -> no (OK x6).
- Parked 56 rows in g_parked_abilities.json: 025-048 #1 (24) + 049-072 #1 (24) on g-engine's FC04 G guardian package (G-guardian
  filter + 0x1e000002 template map; cost-discard event), 003 / 006 / 008 / 010 / 014 / 017 / 018 / 024 #1 each with its piece.
  The G guardian rows' OTHER flags (905 / 912 / 808 on 028 / 030 / 033 / 037 / 038 / 039 / 043 / 046 / 048) get fixed right
  after the re-import (an OWN row now would ship their raw cost filter).
- name_parts: G-FC04/042 "Time Maiden of Eternity, Uluru" (JP has no メイデン) -> not-line in output/test_mods/_test_name_part_not.h.
- Run 0.1.2 (`output/c3_builder_b/g_fc04_..._vgsim_20261127_0116.log`): name_parts 0, coverage 199 / 199, negatives 0 checks,
  **7500 fights 0 crashes**, never completed 7 (GB8 rows, "gate": fight boards rarely reach GB8), text gate PASSES (56 parked).
- Template note for g-engine: 16 GB8 rows keep conditions_count 1 with an empty kind-0 condition after the GB8 -> keyword 29 /
  active 8 header map (vgsim_shapes "UNSEEN condition kind 0").
- Still to do: audit + verdicts, keyword > 34 count + gate line, rare-row probes, report.

## Release report 0.1.2 (2026-11-27 ~01:50)
- Gate line (fights.log): `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.
- Keyword > 34 effect rows: **3** (021 #2 = 50, 002 #2 = 61, 009 #1 = 62 Engorge) + 1 marker row (009 #3 engorged 201).
- Audit (`c3b_audit.ps1`) + `draft_verdicts.py`: **141 ok / 58 INEXACT** (56 parked text rows + 021 #3 + 012 / 013 granted /
  scheduled rows; 007 ok).
- Probe `c3b_fc04_probe.py`: 12 checks, 0 failed - BZ 007 (3 / 2 retired), IG 019 (GB8 Stride: 5 drop cards called +10000),
  CW 005 (Unite after 2 calls gives the rows, after 0 none). The other never-completed GB8 rows (001, 004, 009 #2, 015, 023)
  resolve with effects on the audit's forced boards.
- name_parts: run before a new set's build lands in test_mods (commander's rule, 2026-11-27).
- Negatives (commander 2026-11-27: the generator's 0 checks = no LB / clan / placement shapes in FC04): added to
  `c3b_fc04_probe.py` -> 29 checks, 0 failed, **20 negatives**: GATE 16 GB8 rows (engine `_gates_ok` shut at GB 7, open at
  GB 8), 007 (2 retired: no +10000 / crit), 005 (0 calls: no rows given), 019 (GB 7: nothing called), 021 Wave (1st attack:
  no +5000). **G-FC04 = test build done** (pending the G guardian package re-import).

## 0.1.4 (c3-builder-b-2, 2026-11-28 ~10:00) - G guardian package re-import, HELD for 1.8.30-T
- 1.8.29-T ships **0.1.3** (rebuilt 10:49 from the 09:42 inputs: 7500 fights 0 crashes, probe 29 / 0 failed, 56 parked).
- 0.1.4 = g_bt01 template import_super.py (g-engine-3's package: event 1963 + filter 919) + one FC04-only branch: their
  cond 802 count 19 (subject_value = the named G guardian's Super id) -> kind 0 on event 499 / 1963 (gguard_named's trigger
  filter 1 already checks the name). g-engine-3 folds it into the template after the 1.8.29-T pack.
- Import: 84 imported / 18 flagged (was 45 / 57). 049-072 #1: all 24 -> event 1963 + filter 1 = our G guardian id (049 ->
  25325). 025-048 #1: 15 import (filter 919); 39 rows unparked in total.
- Still parked (9), reason = the Super shape left after the package:
  - G-FC04/028#1: cond 808 subject_value 176 count 2 cmp 5: no mapping
  - G-FC04/030#1: action 912 amount 0x402 cond_kind 0x10007: no mapping; action 905 amount 1 / -12: no mapping
  - G-FC04/033#1: steps[0].effects[0].amount = 8194 is a Super G card id; action 912 amount 0x2002 cond_kind 0x10007: no mapping
  - G-FC04/037#1: numbers our cards never use: cond 815
  - G-FC04/038#1: 905 count of action 242: no number, by hand
  - G-FC04/039#1: steps[1].effects[0].amount = 8194 is a Super G card id; action 912 amount 0x2002 cond_kind 0x10007: no mapping
  - G-FC04/043#1: action 905 amount 65537 / -2: no mapping
  - G-FC04/046#1: action 905 amount 65537 / -2: no mapping; cond 808 subject_value 94 count 2 cmp 4: no mapping
  - G-FC04/048#1: filter 9 0x29010000 (a card chosen in an earlier step) in steps[1].conditions[1]: shape not provable, by hand
- Run: name_parts FAILED on another set's line (G-CHB02/052 Aqua Witch NeNe lacks part 410 Witch as the add-on installs it,
  vintage_pr; new since 04:07, sent to adopt-13-b / commander), so no fights yet.
- 0.1.4 inputs (import_super.py, super_hand.json, super_rows.json, super_import_report.md, hand_encodings.py, parked json):
  output/c3_builder_b/fc04_0_1_4_inputs (copy the set files back after "1.8.29-T packed"; the sources hold 0.1.3 until then. The parked json there is a WHOLE-FILE snapshot: re-apply only its G-FC04/025-072 #1 changes, never copy it over the shared list). NEXT: restore, rebuild 0.1.4, fights + G guardian counts.
