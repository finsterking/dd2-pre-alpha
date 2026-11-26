# G-FC01 G Fighters Collection 2015 = mod vintage_g_fc01 0.1.0 (2026-11-13, schedule C1.5) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_fc01; folder sets/g_fc01_g_fighters_collection_2015. 50 cards (25 clans x 2:
a G unit + its support), ids 20471-20520.
- Old text (scans read full size): 027 Uriel (#15; DingDongDB record broken "$48"), 032 (#17), 033 (#18), 039 (#20), 041 (#21),
  046 (#24), 047 (#10: English = DDB, Japanese errata), 050 Peaker (#25: GB1 RC AUTO +1000 + all clans). Faces = the scans.
- Name parts NEW 427-435 (Tsukuyomi, Glendios, Shura Stealth Dragon, Shirayuki, Asura Kaiser, Cocytus, Leo-pald, Cecilia,
  Sanctuary Guard); {Big Bang Knuckle, ビックバンナックル} spelling and {Seal Dragon, "Maximum Seal Dragon"} exclusion added.
- Heart conditions (Super 733) on most G units -> kind 5 on zone 0x360006 (auto). vgsim force now strides over a heart that
  passes the condition, so the audit resolves them.
- Importer fixes found here: granted rows of errata'd Super cards sit at another index (033 / 047: their #4 = our #2, grant
  amount follows); a call followed by power on 0x1B0000 -> 0x1F0000 (check_refs); build_mods declares parts other mods declare.
- INEXACT (backlog): E8 006 Glendios (text only), E9 009 Mikhael (+5000 without the same-name check), E10 013 Pearly Titan (no
  crit part), E11 042 Upheaval Pegasus (no re-call). vgsim gap: action 254 (exe status 128, 005 Big Bang Knuckle Turbo's
  multi-attack) not mirrored; the row is the game's own.
- Checks: 118 / 119 rows (action 254), 7500 fights 0 crashes. Audit verdicts: 113 ok, 4 INEXACT, 4 text.
