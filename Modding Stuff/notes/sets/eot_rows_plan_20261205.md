# End-of-turn rows: what works in game and the fix plan (card-fixer 2026-12-05)

## What the exe does (static RE, VGDD2.exe)
- **FightEndPhase** (vf38 `0x1400dac20`) runs in order: state 3 **Unstride** (G units back to the G zone) -> 7/8 expire end kinds
  5 / 6 -> **9 fires events 35 and 45 per player, then 70** (`sub_1400d9f20`) -> 11 CONT update -> **12 expires end kind 4 (=
  effect duration 1, "until end of turn")** -> 13 kind 0xC -> 14 fires 35/45/70 again (15 -> 14 repeats).
- So a **grant "until end of turn" (88, duration 1) is still on** when the end-of-turn events fire: given end-of-turn rows can work.
- A **delayed row (65)** is held by a status with end kind 0 (never expired by these passes): it starts at the end-step events.
- A delayed row **held by a G unit is gone** before those events (Unstride first): the G-BT02/033 Phoeniciax report.
- A delayed row acting on **0x86** resolves to nobody: retail never uses 0x86 there. Retail uses the same 65 held by the card itself
  and the row on **0x7b** (the cards this card chose this turn) or **0x6b** (the units this ability called).
- The exe's can-activate check reads **step 0 only**: a mandatory select there with nothing to choose blocks the whole AUTO.

## Game evidence (replays + user reports)
- Tapir G-BT02/083, Stationery Hero G-EB02/061, old Chatnoir BT13/020: delayed row on 0x86 -> drew, retired nobody.
- Bigbelly G-EB02/007: delayed row held by the called unit (65 on 0x6b), retire on 0x21 -> drew, retired nobody (what 0x21 means
  in a row held by another card is not proven).
- Kundalini G-FC03/047 (replay 165938): its given row never started. Its step 0 is a mandatory Counter Charge select (no face-down
  damage = nothing to choose) -> blocked, retire lost too. Asked vgsim-lead to confirm the damage state in the replay.

## Plan
1. **Done (code), builds after the testers' pack**: `tools/mod_pipeline/g_grants.py` applied by `donor_build.build_specs`:
   - `EOT_TARGETS`: 15 rows / 14 cards, delayed rows on 0x86 -> 0x7b / 0x6b (retail Trudeliese / Semias), nothing else changes.
   - `ROW_SETS`: Kundalini row 2 select -> "up to" (chooser 256).
   - Queue `bench_ggaps/rebuild_eot_20261205.ps1` (7 sets). After each build: `mod_diff.py` + rerun scratch `eot_ours.py`.
2. **Next: the 19 parked rows** (delayed row held by another unit, a G guardian, a G unit, or a card its cost moves:
   G-EB02/003, G-FC02/023, G-FC03/024, G-BT08/018, S10, G-BT09/018, S11, G-CHB02/009, 036, S06, G-CHB03/055, G-EB02/007, 015,
   059, S03, G-FC04/019, G-TCB02/037, 041, MB/061): **give the end-of-turn row to the unit** (88, duration 1, row on event 70 /
   circle RC acting on 0x21 = the holder of a given row, the `g_grants.HIDDEN_SET` shape). Grants are alive at the end-step events,
   the row follows the unit (not the source that leaves), and the draw half stays in the same row only where the text has one
   draw per unit (all of these: "up to one", Galleon = retire only). Red vgsim test per shape first.
3. **Scan done**: 22 delayed rows (65) on 19 of our G-unit cards are held by the G unit itself (scratch gunit_held_65.py): Rikudo
   Stealth "bound cards back to hand" (G-BT11/036, S23, G-BT14/Re:03, G-FC01/012, G-FC02/013, G-TCB01/001, 004, 022, S01),
   G-BT10/017, G-CHB02/003, 008, S05, G-FC02/015, 020, G-FC03/005, G-TCB02/001, 022 + the 3 parked (Balaurl, Cath Palug,
   Hrimthurs). Exe: action 65 -> status 35, and the zone-change reset 0x140168ad0 KEEPS kinds 15/35/94/95 (88 -> status 47 is
   dropped). So the status survives Unstride; whether its row still starts from the G zone is open (Phoeniciax / Gadriel reports
   say no). Candidates for the grant shape once one game shows it; do not convert blind.
4. **59 plain given end-of-turn rows** (g_grants list, Time Leap, Cat Knight ...): no failure seen; nothing blocks their step 0.
   Keep. First game evidence (a replay with one of them) settles it.
5. **Not ours**: BT13/041 Abacus Bear, BT13/101 Telescope Rabbit (0x86, same bug) = the author's: only on the user's ask.

## Update 16:30 (vgsim-lead replay answers)
- Kundalini 165938: the owner HAD a face-down damage card, so the mandatory select does not explain it alone: still OPEN. The
  "up to" change stays (harmless, correct).
- Replay 111835: Stationery Hero's row (held by the Hero) still STARTED after the Hero went to the soul. So a self-held delayed row
  survives its holder leaving the field (status 35 kept by the zone reset). Plan item 2 changed: the parked rows use the RETAIL
  shape, not grants: G-unit holders (G-EB02/003, G-FC02/023, G-FC03/024) = retarget only; rows held by another card (13) =
  `EOT_HOLD` (65 onto this unit) + 0x7b / 0x6b. Still excluded: G-CHB03/055 Styx, G-EB02/015 Meilleur (cost moves the card before
  the 65 = the Gadriel case), G-TCB02/041 Aribelly (boosted unit). Plan item 3 (22 G-unit-held rows) needs nothing: they start.
- Dead filters fixed in ROW_SETS: G-BT09/032, G-CB03/040 (trigger filter 33 -> 2), G-BT13/094, G-CHB03/029 (select filter 23 ->
  zone low 9 + grade_compare 6).
- Builds: queue (7 sets) + "cb03" + "more" (g_eb02 0.1.12, g_chb02 0.1.12, g_fc04 0.1.7, pr06 0.1.12, g_fc02 0.1.9, g_bt13 0.1.12,
  g_chb03 0.1.9).
