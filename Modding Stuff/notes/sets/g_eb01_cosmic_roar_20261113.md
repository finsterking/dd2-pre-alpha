# G-EB01 Cosmic Roar = mod vintage_g_eb01 0.1.0 (2026-11-13, schedule C1.3) - vgsim testing only

**NOT installed, not registered.** Build: `output/test_mods/vintage_g_eb01` (build_mods.py; never mods/).
Folder `sets/g_eb01_cosmic_roar` (scripts copied from g_bt01 by tools/mod_pipeline/new_g_set.py). Status board:
notes/sets/g_era_status.md. G-TD04 (same release window) is its own mod / folder, not part of this one.

- Cards: DingDongDB, 35 + 4 SP (S01-S04 = copies of 001 / 002 / 003 / 005). Ids G-EB01/NNN = 20240+N (20241-20275), SP
  20280+nn (20281-20284); checked free with g_ids_free.py. One clan: Dimension Police.
- Old printed text: G-EB01/008 Cosmic Hero, Grandbeat (scan #75, read full size): shield 10000 (errata 15000), only the RC AUTO
  (the errata's damage-check draw is not on the card); make_specs OLD_TEXT + OLD_STATS. Face = the scan (EN + JP).
- Faces: official EN + JP (user OK 2026-11-13 for every G set), 76 files, 0 errors.
- Name parts: Metalborg 413 (existing), NEW Enigman 420, Gallop 421, Zeal 422 (new_name_parts.json; added by hand to
  name_part_mod_jp.h, + {Gallop, gallop} for Grandgallop's lower-case English name). check_name_parts: 0 findings.
- Drafts: Super mod rows (import_super.py): 34 imported + 9 hidden; the flagged ones hand-encoded in hand_encodings.OWN.
  import_super now keeps the Super rows of "whole card by hand" cards too (008 needed one).
- Engine 10.6.158 geb01.c (claimed in the shared claims file; BUILT output/engines/engine_10_6_158, self test ok; NOT
  installed): action 913 = power - the original power of select 0's first card (004 Omega), dispatched as action 1;
  G-EB01/025 Dailion added to bt17.c's LB4 enabler list. vgsim mirrors both (engine_at_least(158)).
- vgsim fixes found by this set (mirror gaps, rows right):
  - effect target zone high 0xC ignored the zone low's player: 0xC000F is the OPPONENT's front row (retail D-BT05/040
    Tamayura's order uses it too).
  - _grade_ok also compared the row's grade field for zone lows 0x1B / 0x2A, which only compare grade_compare with your
    vanguard's grade (exe 0x1400b5fe5 / 0x1400b6465): "the same grade as your vanguard" searches found nothing (026 Davain).
- Row fixes over the Super drafts: 027 Hammerhel ("you may pay" flag missing; their effect condition 884 -> kind 7 count on VC).
- INEXACT (engine backlog notes/sets/g_era_engine_backlog.md): E1 "when this unit's power is increased by your card's
  effect" (012 / 024 / 028 #1: fire on attack instead), E3 "has Legion" filter (011 #0, by name).
- Checks: coverage 63 / 63 rows; name parts / refs / exe checks clean; fights 1200 + 1200 (Legion pass), 0 crashes.
- Forced line-by-line audit (audit_lines.py -> output/vgsim/g_eb01_cosmic_roar_vgsim/audit/dimension_police.md) +
  hand-built boards (tools/vgsim/tests/test_g_eb01.py, 8 tests: sentinel in a real guard, Hammerhel real guard, Omega side,
  Grandbeat with / without a Gallop vanguard, Grasscutter grade 3 + 2, Davain ride, Daijet drop cost, Daiearth two calls).
  Verdicts: _data/audit_verdicts.json, 63 rows: 56 ok, 4 INEXACT (backlog E1 / E3), 3 text only (001 #1 exact since the heart zone 0x360006 was found: kind 5 on the cards on your VC other than this unit).
- Install later: build_mods.py VERSION --to-mods, engine 10.6.158+, pack art + shop row (pack_step.py), registration.
