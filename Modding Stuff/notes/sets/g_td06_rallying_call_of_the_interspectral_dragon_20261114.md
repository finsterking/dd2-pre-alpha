# G-TD06 Rallying Call of the Interspectral Dragon = mod vintage_g_td06 0.1.0 (2026-11-14, schedule C1.10) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_td06; folder sets/g_td06_rallying_call_of_the_interspectral_dragon. 19 cards,
ids 21161-21179, Gear Chronicle. No printed deck list in the Super TSVs.
- Time Leap = Super action 904 (OUR 904 is BT14 Yatagarasu): it slipped in as "known" until the importer subtracted
  super_check.clash_values() (2026-11-13). BUILT 2026-11-14 (user: "built it for mod testing, do not put in main game unless
  I give you the ok"): tools/mod_pipeline/time_leap.py rows = bind (49) + engine 10.6.158 tleap.c action 914 (remember),
  retail D-PR/676 #0 step 1 (deck zone 0x50089 = grade 1 + the chosen card's, call, shuffle) + schedule (65); end-of-turn
  row: called unit to the deck bottom (41 on 0x6B), bind-zone select with tleap.c filter 905, call. 001 #2, 002 #1 (granted
  by #0), 007 #0, 011 #0. vgsim mirrors 914 / 905; tests/test_g_td06.py plays Timebreak end to end. 010 Danish (the
  opponent's grade -1 swap) stays text only.
- 014 #1: Super condition 802 (bound from RC) - text only (backlog, 98 rows).
- apply_hand now drops stale hidden rows the import no longer gives (002 #1 broke the build).
- Checks: 25 / 25 rows, 600 fights 0 crashes. Audit verdicts: 20 ok, 2 INEXACT (010 #0, 014 #1), 3 text.
- vgsim gap (general): a delayed row whose holder left the field fires anyway and is reported "unproven in the exe".
