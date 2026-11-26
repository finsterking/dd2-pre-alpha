# G-BT02 Soaring Ascent of Gale & Blossom = mod vintage_g_bt02 0.1.0 (2026-11-13, schedule C1.4) - vgsim testing only

**NOT installed, not registered.** Build: `output/test_mods/vintage_g_bt02`. Folder `sets/g_bt02_soaring_ascent_of_gale_and_blossom`
(new_g_set.py). Board: notes/sets/g_era_status.md.

- Cards: DingDongDB, 103 + 12 SP (S01-S12). Ids G-BT02/NNN = 20300+N (20301-20403), SP 20420+nn (20421-20432). Clans: Royal
  Paladin, Narukami, Gear Chronicle, Aqua Force, Great Nature, Neo Nectar, Cray Elemental (043 / 103).
- Old printed text (scans read full size): 011 Belenus / S09 (scan #84) and 016 Heart Thump Worker / S12 (scan #62): shield
  10000, only the RC AUTO; 023 Zorras (scan #9): Stride + the hit AUTO. The official 011 / 016 images carry an "UPDATED" stamp:
  their faces are the S09 / S12 scans (stamped files in output/_archive/g_bt02_updated_stamp_faces).
- Name parts NEW: Vanquisher 423, Thavas 424, Bigbelly 425, Ranunculus 426 (sets/g_era_parts.json, name_part_mod_jp.h);
  {Love, "Deity of Love"} added to name_part_not.h (058 Kama: the collab part "Love" matched its English name only).
- Engine: 086 Paint Otter / 097 Pilkko added to 10.6.158's LB4 enabler list (bt17.c) + vgsim LB4_ENABLERS_158.
- Importer rules added for every G set (import_super.py): Super condition 733 (heart) -> kind 5 on 0x360006; 393 (Legion) ->
  1006 on VC / 1013 elsewhere; "retire, and bind that card" (their bind on 0x1F0000 = our "called units") -> the retire's target;
  their select low 0x86 (same name as the chosen unit) -> our 0x1F; parts also from mod_jp / addon_jp; cond_filter / replace
  pairs remapped; a printed row is never imported again as a hidden row.
- Hand rows: Legion ACTs (012 Vermillion, 017 Milos, 026 Xang, 034 Guru Wolf), Legion conditions, event 911 (opponent RG to the
  deck: 026 / 062 / 064 / 066 / 067 / 069), Stride grade +2 (024 / 031 / 037 / 041), Belenus / HTW trigger filters (event 25 +
  name part AND filter 18 grade >= 3, as retail DZ-BT01/043; the exe ignores event 25's high half).
- INEXACT (backlog): E4 012 #1 (a mate ACT loses its cost: text only), E5 051 #0 (cannot be retired by your effects: text
  only), E6 054 #0 (front-row only: event 27 fires for any opponent RG).
- vgsim mirror gaps fixed: condition 140 (this battle hit a vanguard), zone low 0x9D (back centre + grade), event 254 (a card
  bound by your effect) - all retail codes vgsim never had; tests in test_interp.
- Checks: coverage 183 / 183 rows; 9600 fights (incl. Legion pass), 0 crashes, no unknown codes.
- Audit: output/g_bt02_..._vgsim/audit/<clan>.md (forced) + the compact view; verdicts _data/audit_verdicts.json: 170 ok, 16 text, 3 INEXACT. About 60 'ok' rows are verified by reading the row only: the forced board did not meet their conditions (power thresholds, Legion, column / boost states). Hand-built boards were not made for this set (G-EB01 / G-TD04 have them).
- Status: test-ready 0.1.0 in output/test_mods/vintage_g_bt02.
