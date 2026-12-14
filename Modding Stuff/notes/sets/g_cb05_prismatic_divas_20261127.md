# G-CB05 Prismatic Divas = mod vintage_g_cb05 0.1.3 (C3 builder A, 2026-11-27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_cb05. Folder sets/g_cb05_prismatic_divas. Checked by the tools only.
106 card files, 213 ability rows. Ids: mains 24551-24610, W prints 24611-24614, SP 24620+ (SR_OFFSET 60), S48-S53 W 24674-24679.
Bermuda Triangle (Harmony, Chouchou, PR♥ISM, Duo).

## How it is built
- Super rows + 113 hand encodings (`_part_alias_rows`: their part 774 -> our Chouchou 506; Super card ids -> ours by code).
  New name parts Chouchou 506 (Latin in JP names too, corrected 2026-11-27), Riviere 507, Shizuku 508; Raindear 478 /
  PR♥ISM 101 reused.
- Harmony = the G-CB03 pieces (filter 8 = 47; keyword 46 / 47 rows). g-engine's Harmony recheck is still pending.
- Hand rows: 012 #1 (in harmony + condition 254 on VC), 018 #2 (event 913), 026 #1 (0x1030391), 038 #0 / 047 #0 (events 124 /
  220), 031 #0 / 040 #1 (place 3 = this unit's column), 034 B/W (not in the Super pool: Karen MB/048's row with CB1, SC1 + draw),
  15 text rows + hidden 002 row 2 / 009 row 4 (pieces below).
- **0.1.1 (2026-11-27): 032 #0 / 043 #0 had condition 45 for "if you returned it" (45 = "this ability CALLED a card": never
  true; my slip, the vgsim row check caught it).** 032 = entry condition "you have a PR♥ISM rear-guard" (kind 5, filter 2),
  then "choose one" returns it and the draw follows. 043 = the return as the cost (type 26, zone 0x210000 = this card, the
  retail EB02/016 Raindear shape), then the +3000. Audit: Melovil FR -> hand, Robel 9000 -> 12000. Fights: 032 completed 71,
  043 completed 22.
- **0.1.2 (2026-11-27): 016 #0 (+ S36) 'a "Super Idol, Riviere" on your VC or in your soul': their VC zone 0x20001 is the
  vanguard only, so a Riviere that became the heart under a G unit did not count. Now 0x360006 (VC circle, heart too), as
  G-BT12/050. Audit resolves (+2000 and the hit row); the fight decks hold no Super Idol, Riviere (deck content).**

- **0.1.3 (2026-11-27, commander's close-out):** 018 #1 / 026 #0 (+ S15) were text only: my CB05 block assigned
  OWN["G-CB05/018"] / ["G-CB05/026"] AFTER the Chouchou alias helper had filled #1 / #0, so the alias rows were dropped. Now
  merged (setdefault + update): fights 018 #1 completed 215, 026 #0 completed 8. vgsim overlay (run_set.json 'with') +
  vintage_g_cb03, so S24's Coral filter (our G-CB03/003, 22603) resolves.
- Text gate: the other 29 text rows are PARKED in notes/sets/g_parked_abilities.json, each with its waiting piece (per-count =
  g-engine piece A / its data extensions for 003 / 008 / 015, engine 963 for 004 / 005, Stride by an effect for 007, filter 913
  IS re-encode for 049 / 050 / S37, named pieces for 013 / 020 / 028, S52 = G-CB01/031B's LB4 row). Gate passes.
- **0.1.3: 19 decks, 5700 fights, 0 crashes, coverage 213 / 213, negatives 25 / 0 failed, unknown codes none, never completed
  27, name parts 0, text gate 0 unparked (29 parked).** Audit 213 = 179 ok / 34 INEXACT (018 #1 / 026 #0 / S15 #1 live now).
- **Harmony recheck (g-engine's proof for kw 46 / 47), 0.1.3 fights:** the 14 keyword-46 rows (the Harmony trigger, event 159)
  fired 2308 times, all completed (12 rows with fires; 021 #1 / S44 #1 none: their cards rarely in the decks). The 15 keyword-47
  rows are the 'in harmony' marker rows the kw46 rows grant (no events of their own). Consumers: 009 #1 completed 69, 024 #1
  14 (condition false 110), 042 #1 CONT applied 3840. **Open: 046 #1 (Subaru) step 1 skipped 494 / 494**: its select needs a
  unit with BOTH filter 8 = 47 (in harmony) and 8 = 16 (GB2 header) and finds none, on the forced board too: either the marker
  is granted after this event-159 trigger resolves or GB2 harmony units are rare. For g-engine's recheck.

## Audit (audit_lines.py on 0.1.1, VGSIM_G_TEST=1): 213 rows = 176 ok / 37 INEXACT (20 rows + 17 SP copies)
001 #1, 002 #1, 003 #1, 004 #1, 005 #1, 007 #1, 008 #1, 009 #2, 013 B/W #0, 015 #1, 018 #1, 020 B/W #1, 026 #0, 028 B/W #0,
040 #1, 049 #0, 050 #0. All text only except 002 #1 / 009 #2 (granted rows left out: Super flagged them) and 040 #1 (the
"open" RC is not enforced). Labels in sets/.../_data/audit_verdicts.json.

## Fights (run_set --only vgsim --no-legion -n 300, from vgsim_coverage)
- 0.1.0: 20 decks, 6000 fights, 0 crashes, 213 / 213, negatives 25 / 0 failed, row checks 5 (the three 45 rows + 007 / S07).
- **0.1.1: 20 decks, 6000 fights, 0 crashes, coverage 213 / 213, negatives 25 / 0 failed, unknown codes none, never completed
  29.** Row checks 2: 007 #1 / S07 #1 "no LB4 gate": a text row (no effect), not a live row.
- **0.1.2: 19 decks, 5700 fights, 0 crashes, coverage 213 / 213, negatives 25 / 0 failed, unknown codes none, name parts 0,
  never completed 28, row checks 2 (the same text rows).**
- Super-id leak scan (output/c3_builder_a/scripts/super_leak_scan.py): none. S24 #1's Coral filter = our G-CB03/003 (22603); CB05's
  vgsim overlay (run_set.json 'with') lacks vintage_g_cb03, so in vgsim only that filter never matches.
- Text gate FAIL: 32 text-only rows (with SP copies), not parked; they need a board post + g_parked_abilities.json entries.
- Never completed, mostly deck content: 002 #1 (needs three differently named Pacificas in hand: cost unpayable 8880 / 8880),
  033 #2 (three Harmony cards in the drop), 041 #0 (a Riviere rear-guard), 016 #0 / S36 / S51 (Super Idol, Riviere on VC or in
  soul), 006 #1, 021, 027, 036, 054, 055, and SP prints not in the fight decks.
- name_parts: **0 findings** (whole check 2026-11-27, after vintage_pr04 0.1.4 took the corrected Chouchou text; BT12 0.1.2's own step 0 too).
- **Header keyword > 34 (not 45): 29 rows (Harmony 46: 14, 47: 15).** vgsim keyword gate: OPEN (G test engine).

## For g-engine
- Harmony recheck (rows with keyword 46 / 47; filter 8 = 47).
- Pieces: per-count effects (001 / 004 / 005 / 008 / 015 / 003: their 905 / 912 / 938 counts), "Stride a face-down card as
  STAND by an effect" (007), "ride a grade 3 from the deck as REST / STAND" (013, 049), "the opponent chooses one of two
  revealed" (020), ACT from hand (028), "if you chose a unit with Coral" (050), "can attack from the back row" granted (002 row 2,
  their 924), 009 row 4 (their 0x2b000002).

## 0.1.4 (2026-11-27, template re-import + piece C + 913 IS check)
- import_super.py = the current template (old copy .bak). It now maps the Chouchou rows itself (010 / 014 / 018 / 019 / 023 / 026 / 039
  / 045 / 053) and g-engine's data extensions: **004 #1 (number 963: two per face-up G card) and 008 #1 (number 959)** are template
  rows now (text overrides removed). 031 / 040 are my hand rows (their 905 dropped), untouched by the map_905_gzone bug (their old
  drafts carried no remaps).
- **007 #1 = piece C (968)**: the template maps it (plus the Duo heart 0x360006 and filter 913 IS on the strided card) but flags the
  row (AUTO_KNOWN lacks 950: reported), so the Super row is taken with those remaps; their 921 'loses all of its AUTO' dropped (INEXACT).
  Probe output/c3_builder_a/scripts/cb05_007_stride_probe.py: this Reit goes to the G zone face up, the face-down Reit strides as STAND
  over the same heart, drive -1 (PROBE OK).
- **049 / S37 / 050: 913 IS is not usable** (the template's own chosen_step_filter refuses both): 049's searched card moves deck -> hand
  (moved cards are purged from list 0) and its ride select had action 29 -> step 1 rides a Mermaid Idol, Riviere from hand as STAND (132),
  INEXACT (any Mermaid Idol in hand). 050's CC select overwrites list 0 before step 2 -> the Coral check stays on step 1 and the
  'hand card into soul' becomes step 1's second select (retail BT03/026 #1 step 1), INEXACT (chosen before the draw). Fights: 050
  completed 15. Parks for 004 / S04 / 007 / S07 / 008 / S08 / 049 / S37 / 050 removed.
- 046 #1 Subaru: exact. Probe output/c3_builder_a/scripts/cb05_046_harmony_probe.py (and g-engine's): Lauris called behind Subaru ->
  both in harmony, Subaru gives #3 (Resist) to Lauris and +3000 itself. 0 / 494 in fights = only 6 CB05 cards have GB2.
- 004 #1 'a heart card with PR♥ISM': probe cb05_004_heart_probe.py: True with a PR♥ISM heart (Karina), False with a non-PR♥ISM one;
  3491 / 3491 cancelled in fights = deck content.
- **0.1.4: 19 decks, 5700 fights, 0 crashes, coverage 213 / 213, negatives 26 / 0 failed, row checks 0, unknown codes none, name
  parts 0, check_refs OK, never completed 34, text gate 0 unparked (20 parked).** Audit 213 = 183 ok / 30 INEXACT.
