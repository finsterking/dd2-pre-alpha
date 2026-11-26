# G-BT04 Soul Strike Against The Supreme = mod vintage_g_bt04 0.1.0 (2026-11-13/14, schedule C1.8) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_bt04; folder sets/g_bt04_soul_strike_against_the_supreme. 104 + S / SR
printings (18), ids 20741-20886 (SR = SP base + 20 + nn). Clans: Angel Feather, Genesis, Megacolony, Neo Nectar, Shadow Paladin,
Royal Paladin, Gear Chronicle, Cray Elemental, Link Joker.
- Old text (scans): 015, 022, 032 (faces = scans, fetch_images.SKIP).
- Name parts NEW 445-448 (Chronojet Dragon, Gavrail, Fenrir, Darkface); reads 435 Sanctuary Guard (G-BT02). 2026-11-14 FIX:
  apply_same_shape had invented 416 for "Sanctuary Guard" (416 = Altmile) and the import used it on 011 / 045; same-shape now
  only uses known parts (g_era_parts.json), the set re-imported + rebuilt.
- Engine 10.6.158: LB4 enablers 054 Rumjal, 073 Mirror Angel, 092 Machining Yellowjacket (bt17.c) + vgsim.
- INEXACT (15): 042 #0 (Super action 902 "same name as" - was imported raw before the clash rule), 009 #0 / S07 #0 (event 482),
  016 #0 (cond 898), 025 #1 / 038 #1 (Super card ids PR/0226, PR/0232 not ours), 048 #1 / 055 #0 (Super filter 9 meanings),
  099 #0 (cond 872), 102 #0 (cond 881), 104 #0 (action 819), 006 #1 / 035 #1 / 077 #1 / S04 #1 (granted row flagged).
- Checks: 195 / 195 rows, 6000 fights 0 crashes. Audit verdicts: 165 ok, 15 INEXACT, 15 text.
