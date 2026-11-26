# G-CB02 Commander of the Incessant Waves = mod vintage_g_cb02 0.1.0 (2026-11-13/14, schedule C1.10) - vgsim testing only

**NOT installed.** Build output/test_mods/vintage_g_cb02; folder sets/g_cb02_commander_of_the_incessant_waves. Aqua Force.
40 + 6 SP, ids 21101-21156 (S06 = a reprint of G-TD04/002 Thavas, made from that spec).
- Old text: 012 Kelpie Rider, Petros (scan; RC AUTO only). Name parts NEW 450 Blue Wave, 451 Ripple.
- 011 Blue Storm Shield, Homerus (2026-11-14): their pool has an extra empty marker row (keyword 50, Super-only "Wave"), so
  the card went "whole card by hand" and every paragraph was a SILENT text row. The importer (every G copy) now drops their
  empty markers with non-exe keywords when that makes the counts match: Homerus + 5 more rows imported.
- Wave ("Nth battle or more") rows run on the exe's battle-count conditions; the forced audit's single battle cannot meet
  most of them (the scenario checks do), the hunt AI rarely reaches 3-4 battles.
- INEXACT (4): 002 #1 / S01 #1 (granted row flagged), 013 #1 / 019 #0 (Super filter 9 meanings).
- Checks: 89 / 89 rows, 3000 fights 0 crashes. Audit verdicts: 83 ok, 4 INEXACT, 2 text.
