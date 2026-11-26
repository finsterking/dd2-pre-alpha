# G-BT10 Raging Clash of the Blade Fangs (C3 builder B, 2026-11-26) - IN PROGRESS

Test build only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.
Gate line of every run: `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.

- Folder `sets/g_bt10_raging_clash_of_the_blade_fangs`, mod `vintage_g_bt10` **0.1.6** (`output/test_mods`).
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
