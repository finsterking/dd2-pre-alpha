# G-BT03 Sovereign Star Dragon = mod vintage_g_bt03 0.1.0 (2026-11-13, schedule C1.6) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_bt03; folder sets/g_bt03_sovereign_star_dragon. 104 + 12 SP, ids 20531-20634,
SP 20651-20662. Clans: Shadow Paladin, Gold Paladin, Kagero, Murakumo, Link Joker, Dark Irregulars, Granblue, Gear Chronicle ...
- Old text (scans read full size): 014 Jannat (#69, shield 10000, RC AUTO only), 026 Cambell (#16), 032 Ushimitsu Train (#11),
  039 Kisskill Lira (#12; the scan map's strip read 029). Scan map corrected: #12 = G-BT03/039, #33 = G-BT02/011 (a clean
  Belenus main print, now G-BT02/011's face).
- Name parts NEW 439-443 (Magatsu, Claret Sword Dragon, Gurguit, Yasuie, Scharhrot); {Love, Love Tempest / Pure Love} exclusions.
- Engine 10.6.158: LB4 enablers 048 / 078 / 094 added (bt17.c) + vgsim.
- Importer rules added here (all G copies): event 499 family (Legion / opponent deleted / soul to drop / harmony ...), condition
  717, Stride grade 833, text rows 817 / 818, Legion ACTs by mate name (hand_encodings._auto_legion), "[Legion 21000]" seal text,
  delete trio -> action 905, call-then-power reordering, granted and scheduled row renumbering.
- vgsim fixes: zone high 0x87 (delayed rows: the units the scheduling ability called, inferred = 0x6B; retail BT09 uses it),
  actions 136 / 299 add to the called units (target 0x1F0000).
- INEXACT (backlog): E8 009 #1, E12 030 #0 / 031 #0 (granted damage-step rows), E13 016 #0.
- Checks: 186 / 186 rows, 9600 fights 0 crashes. Audit verdicts: 165 ok, 20 text, 4 INEXACT.
