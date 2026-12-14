# C3 chooser-256 round (C3 builder B, 2026-11-26 evening) - commander's order, before G-FC04

Checked by the tools (vgsim, `VGSIM_G_TEST=1`), output/test_mods only, nothing installed, nothing committed.

**Why:** the Super's "any number" / "one or more" selects (number -65535) without chooser 256 take EVERY card (found on G-BT10
Engorge). Read-only scan of every G set's built card rows against the card texts -> the player-chosen ones below.

| Set | New version (from) | Rows fixed (hand row, SP follows via make_sp) | Run |
|---|---|---|---|
| G-BT03 | **0.1.6** (0.1.5) | 002 #1 unlock "any number of locked cards" | 191/191, 4800 fights 0 crashes, negatives 36/0 |
| G-BT08 | **0.1.22** (0.1.21) | 030 #2 soul -> drop (WHOLE soul before), 006 hidden #2 (+ S04 #2) locked cards | 331/331, 6300 fights 0 crashes, negatives 40/0 |
| G-BT05 | **0.1.13** (0.1.12) | 001 #1 unlock "any number of locked cards" | 218/218, 7200 fights 0 crashes, negatives 28/0 |
| G-BT07 | **0.1.12** (0.1.11) | 009 #1 (+ S07) bind "one or more RGs" (ALL before), 020 #1 (+ S30) Resist, 042 #1 grade 3 guardians | 300/300, 6000 fights 0 crashes, negatives 33/0 |

Every run: name_parts SKIPPED (`c3b_fights_from.ps1`, starts at vgsim_coverage): part 506 "Chouchou" conflicts between
bug-desk's vintage_pr04 (シュシュ) and vintage_pr06 ("Chouchou"), reported to bug-desk-2; these versions add no part.

Probe `output/c3_builder_b/scripts/c3b_chooser_round_probe.py` (before = old builds, after = new):
- SO 030 #2 (real guard on the opponent's turn): before 5 of 5 soul cards to drop + 5 called to GC; after 2 chosen -> 2 to
  drop, 2 called to GC (`chooser_probe_before.txt` / `chooser_probe_bt08.txt`).
- UL BT03/002 #1: 1 of 3 locked cards chosen -> 1 unlocked, stop offered; +3000 per unlocked unit.
- BD BT07/009 #1: before 3 of 3 rear-guards bound; after 1 chosen -> 1 bound.

**vgsim fix (shared, one spot):** `interp.py` action 247 appended the Unlock result (0x1E) a second time after `g.unlock`
had stored it -> every "per card unlocked" count (per_x 249, cond 1085) doubled (BT03/002 +6000 per unlock). vgsim only; the
exe stores it once. (The BT03 0.1.6 run had mostly started before the edit.)

**Counter Charge list corrected:** a scan of the BUILT card rows (from + clear + set) finds NO Super-shape CC left in
G-BT07, G-BT08, G-CB03 (my earlier list read stale HAND entries the SP copies never use). Only G-CHB03 has 4 (builder A).

**802 re-audit:** G-BT08/080 #1: their 802 count 1 sits in condition slot 1 behind `conditions_count` 1 (never read); the
meaning rides on trigger filter 918 -> no change. G-BT10 rows: see the G-BT10 note (0.1.10).

Not from this round (BT03 hunt, cards not touched): hidden rows 015 #4 / S10 #4 (Magatsu Typhoon) and 040 #3 (Rigil) newly
"condition false", scenario line 016 #1 "call / to deck missing" - probably shared vgsim changes since BT03's last run.
