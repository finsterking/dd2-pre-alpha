# VINTAGE-PR05 (Legion promos) — 2026-11-24, session pr05-promos

Set folder `sets/pr05_vintage_promos/`, mod `vintage_pr05` (priority 22), built to `output/test_mods/vintage_pr05` only
(0.1.4 = current build, new Legion icon code: build half re-checked clean; vgsim half + fights ran on 0.1.1/0.1.2, rows unchanged since except the may-flags + Wild Hitter chooser). Nothing installed, game never started. Tools copied from `sets/pr_vintage_promos/_data`.

## Counts
- User's "Legion" rows: 32 names -> pack list of **33 codes** (Sheryl is a B/W pair).
- New cards: **29**, ids **27201-27229** (block 27201-27299 checked free with g_ids_free.py).
- Already ours, kept in vintage_pr (ids/specs untouched): PR/0193 Maximum Raizer, PR/0196 Maiden of Dreaming Aroma,
  PR/0209 Witch of Attraction Adora, PR/0254 Stealth Beast Tobihiko.
- Taffy / Evo: the user said "Yes, add both promos" -> PR/0261 Battle Sister, Taffy and MB/022 Clipping Deletor, Evo are new
  cards (same rows as G-BT05/026 / G-CMB01/020).
- Abilities: 39 printed paragraphs: 37 real rows (Super drafts + hand), 1 approx (Grossvile #1: column chosen, as BT17/002),
  **1 text only by design** (Harmonics Messiah's Stride reminder line). Details: `sets/pr05_vintage_promos/_data/coverage.md`.

## Codes (real codes only)
PR/0191 Claude, 0192 Sky Blow, 0194 Wild Hitter, 0195B/0195W Sheryl, 0199 Pellam, 0200 Thunder Arrow, 0201 Ezzell,
0202 Plasma Claw, 0204 Ars, 0207 Danner, 0208 Morion, 0210 Hesperis, 0211 Vicious, 0212 Geoconda, 0214 Elidos, 0215 Sulfur,
0248 Ladinas, 0250 Harmonics Messiah, 0251 Octavius, 0252 Ramune, 0253 Jade Nail, 0255 Earthcrack, 0256 King Serpent,
0257 Libergal, 0261 Taffy, MBD3/001 Grossvile, MBD3/006 Nazel, MB/022 Evo.
Two PR numbers exist for some (Ars 0204/0246, Sulfur 0215/0306, King Serpent 0256/0368, Libergal 0257/0295/0361): the earliest
was taken. Nazel / Grossvile have no PR printing: MBD3 = their DingDongDB / Super product code.

## Legion
- Grossvile (MBD3/001) #0 = our legion_act (BT16/BT17 shape, condition 1007, mate Nazel 27228 from this set); #1 = BT16/054
  Zaharias's event-269 frame (revealed card named Grossvile OR Nazel, 1006 this unit is Legion) + BT17/002's column retire.
- Elidos (PR/0214) uses condition **1093** (your vanguard is Legion; remapped from Super's 393).
- Build adds the house Legion heart row (g_grants, action 948) to Grossvile.
- `vgsim.mate_audit`: Nazel listed as Grossvile's mate, verdict n/a (its only ability is an RC one), no finding.
- Legion fight pass: Grossvile #0 and #1 completed; 0 crashes.

## Checks (run_set + extras), 0.1.2
- check_refs OK; visual 0 findings (face match worst 0.01); exe selector / trigger / filter / condition checks 0 findings.
- vgsim coverage 43/43 rows; scenario 36 resolved, 2 CONT, negatives 10/10 ok, row checks 0.
- fights: 15 generated decks x 300, plain + Legion pass, 0 crashes. Never completed (situational, not a row fault): Evo (needs a
  deleted VG), Elidos (Legion + called from deck), Octavius (3 Seekers), King Serpent (from drop), Hesperis (soul to drop), Sulfur
  (lock), Grossvile's heart row (no G units in the decks).
- check_text_rules: 2 warnings left, both explained: Grossvile #0 Legion cost (as every Legion ACT); Wild Hitter #0 cost sits on
  its granted row (Super shape: #0 = event 419 boosted VG's drive check grade 3 -> grant; row #1 = end of battle, CB1 + soul,
  any deck card to an open RC, chooser 256 as retail BT02/023).
- shapes: 2 unseen selects: Wild Hitter (no filter "search for one card", nothing retail matches) and Evo (= G-CMB01/020's row).
- describe STRONG on Wild Hitter #0 "drive": a describer gap (event 419 IS the boosted drive check, vgsim interp.py).

## Choices made
- **Harmonics Messiah PR/0250**: printed 2015 text (all-clans vanilla G unit) from the HD scan of PR/0145EN in
  B:\...\Updated Removed Erratas\PR, not the D-era errata DingDongDB / Super carry. Cray Elemental + all_clans rows, as Atmos.
- **"you may pay the cost" -> flags 0x10000** on 15 rows (13 imported Super rows lacked it). Retail has both forms (120 with,
  176 without), check_text_rules warns without it, so the house form was used.
- Faces: real JP scans (350x510) for all; English scans for Sheryl B/W (DDB), Messiah (HD), Earthcrack PR/0156EN, Ladinas
  PR/0153EN, Hesperis PR/0129EN, Ramune PR/0154EN (Cardfight wiki). King Serpent / Taffy / Evo EN promos exist only at 124 px
  (kept in art/lowres); their EN face = the JP scan. The other 19 have no English printing: EN face = JP scan.
- Pack art: Vol.3 recoloured **emerald** with a "5" (`pack/pr05_logo.png`, `pr05_pack.png`).

## Open questions (coordinator / user)
1. Shop place: user 2026-11-24 "its going where all the promo packs are" = DD2 Original tab 11 beside VINTAGE-PR..PR04 (pack_step.py: tab 11, sort 1205, 300 VP). Only the engine tile NUMBER is left to the coordinator (after VINTAGE-PR04's; donor 3.0 shifts our tiles after his 72-76).
2. Take PR/0193, 0196, 0209, 0254 out of VINTAGE-PR04's CODES (they are in PR05's list now; pack_step.py reads both mods).
3. Build priority 22 for vintage_pr05 (vintage_pr = 21): OK?
4. Icon codes: the Legion seal moves {i:54} -> {i:55} (author's Arma Arms took 54). The renumber session was asked to include
   this set (make_specs.py, fix_texts.py, MBD3/001 spec); rebuild vintage_pr05 after it.
5. Cross-set: PR04 / PR06 / G sets use the same Super importer: their "you may pay" rows may lack 0x10000 too (not touched).

## Later checks (2026-11-24)
- Code trap (FC02's plain PR/0130-0144, PR/0159-0164): none of ours fall there; no other game / mod card uses any of the 29
  codes (vgsim db with vintage_pr05 + vintage_pr). PR/0193/0196/0209/0254 in vintage_pr are the right cards (27005/6/7/9).
- G id move 20241-20965 -> 31241-31965 (final +11000; ids must stay below 32768): no PR05 spec names an old, 33xxx or 31xxx id. Our ids 27201-27229 are under the limit.
- Icon renumber: done by the renumber session ({i:55} = Legion 20000 in make_specs.py, fix_texts.py, MBD3/001); vintage_pr05 0.1.4 rebuilt with it, build checks clean.
- Next job uses tools/lane.py (2 heavy + 2 light lanes), not run_build.ps1's hand-made heavy.lock.
