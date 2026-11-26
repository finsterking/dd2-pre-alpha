# G-CMB01 Vanguard and Deletor = mod vintage_g_cmb01 0.1.0 (2026-11-13/14, schedule C1.9) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_cmb01; folder sets/g_cmb01_vanguard_and_deletor. 45 + 6 SP, ids 20901-20956.
Royal Paladin, Link Joker (Deletor), Cray Elemental.
- Name part NEW 449 Grei. Text fixes: 020 double bracket, 016 "{i:11} 6000" (its select's power filter is not read by the exe).
- vgsim: event 425 (an opponent's unit placed on RC by an effect, your turn; 039 Elro, retail DZ-BT06/054) fired + test.
- INEXACT (5): 001 #1 (action 424 + Super filter 9), 004 #1 (action 972), 022 #1 / 039 #1 (Alba / Elro column pair, Super filter 9).
- Checks: 79 / 80 rows at build time (event 425 was unknown to vgsim; added after), 2700 fights 0 crashes. Audit verdicts: 69 ok, 5 INEXACT, 6 text.
