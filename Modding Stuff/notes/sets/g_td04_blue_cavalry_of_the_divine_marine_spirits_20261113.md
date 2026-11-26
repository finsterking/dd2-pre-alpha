# G-TD04 Blue Cavalry of the Divine Marine Spirits = mod vintage_g_td04 0.1.0 (2026-11-13, schedule C1.3) - vgsim only

**NOT installed, not registered.** Build: `output/test_mods/vintage_g_td04`. Folder
`sets/g_td04_blue_cavalry_of_the_divine_marine_spirits` (new_g_set.py from g_bt01). Board: notes/sets/g_era_status.md.

- Cards: DingDongDB, 19 (Aqua Force), rarity TD. Ids G-TD04/NNN = 20060+N (20061-20079), next to G-TD01..03.
- Printed deck: decks/g_td04_aqua_force.txt (50 + 2 G units; copy counts from the Super mod's deck list prem-P8-G-TD04, the
  Cardfight wiki answered HTTP 402). First vanguard G-TD04/014 Officer Cadet, Andrey.
- Old printed text: G-TD04/001 Tidal Bore Dragon (scan #4, read full size): main-deck line + Stride + the hit AUTO (third
  battle or later: draw, call up to one from hand); the errata's G-zone ACT / CONT are not on the card. Trial-deck layout:
  the kind-8 Stride row on the main-deck line, STRIDE_TEXT on the Stride paragraph (new_g_set's _g_units picks it by text).
  Face = the scan.
- Drafts: Super rows, 16 imported + 2 hidden; 004 #0 was flagged only because +6000 equals a Super card id.
- Importer fix found here (all G copies): a Super card with errata rows had its printed AUTO imported a second time as a
  "hidden" row (001 had the AUTO twice); hidden rows now skip rows a printed paragraph already took. apply_hand keeps old
  hidden rows, so the specs were regenerated (make_specs --force).
- Checks: coverage 22 / 22 rows; exe / name / ref checks clean; 1800 fights (incl. the printed deck), 0 crashes.
- Audit: output/g_td04_..._vgsim/audit/aqua_force.md + tools/vgsim/tests/test_g_td04.py (third / fourth battle conditions,
  sentinel in a real guard). Verdicts _data/audit_verdicts.json: 19 ok, 3 text.
- Pack art: sets/.../pack/gtd04_deck.png (from B:\Cardfight Vanguard\Hd Cardfight logos\Decks\gtd04.png).
