# G-CB01 Academy of Divas = mod vintage_g_cb01 0.1.0 (2026-11-13/14, schedule C1.7) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_cb01; folder sets/g_cb01_academy_of_divas. Bermuda Triangle. 40 + SP,
ids 20681-20720, SP 20727-20740 (S03W 20739, S08W 20740), W prints of the main Duo pairs 20960-20965.
- B / W Duo prints (2026-11-14): 003, 008, 016, 019, 023, 031 each exist as -B and -W (same text, other art). make_specs
  (every G copy) reads `NNNEN-B / -W`: code G-CB01/NNNB (ID_BASE + N) and G-CB01/NNNW (W_IDS); faces fetched.
- Old text (scans): 012, 013, S12. Name parts NEW 444 Lauris, 452 Reit ("Reit" had been invented as 416 = Altmile by
  apply_same_shape: fixed there for every G copy, it now uses only known parts). Exclusion {Love, Love Joker} (023 Chulym).
- Engine 10.6.158: 031B / 031W PRISM-Duo, Loretta are LB4 enablers (bt17.c ids 20711, 20965) + vgsim.
- HARMONY works with retail exe pieces: the Harmony AUTO (event 159, your other unit placed in this unit's column) grants
  both units the keyword 47 marker row until end of turn; "in harmony" = filter 8 value 47. Fixed 2026-11-14: an importer rule
  that zeroed Super-only keywords also zeroed 47 (reverted; their keywords stay), and vgsim's filter 8 read only printed rows
  (now Game.abilities_of: printed non-hidden + granted). tests/test_g_cb01.py: a unit called behind Akari -> both in harmony.
- 022 Akari's CONT grants its ACT row with action 363: the importer now renumbers 363 grants too (their #5 -> our #4).
- vgsim: action 119 (status 59 CannotNormalCall, 020 Leyte / retail D-BT04/092) modelled in Game.can_call.
- Checks: 116 / 116 rows, 3900 fights 0 crashes. Audit verdicts: 96 ok, 0 INEXACT, 20 text (hidden Harmony markers,
  Sentinel / Heal lines, the LB4 enabler lines). Hunt: some abilities never complete (Harmony + GB + attack hits in the AI's
  play); the forced scenario checks resolve them.
