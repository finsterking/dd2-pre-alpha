# G-TD11 Divine Knight of Heavenly Decree (C3 builder B, 2026-11-25/26)

Test build only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.

- Folder `sets/g_td11_divine_knight_of_heavenly_decree`, mod `vintage_g_td11` **0.1.2** (`output/test_mods/vintage_g_td11`).
- Ids 25001-25018 (C3 block 25000-25999, `g_ids_free.py`: free). No SP prints.
- Royal Paladin. G unit 001 Selfes. Keyword: **Brave** (proven in G-BT06).
- Data: DingDongDB 18 cards; `make_specs`; Super drafts 17 + 1 hidden (2 flagged); printed deck `decks/g_td11_royal_paladin.txt` (prem-P10-G-TD11, 50 + 2 G, first 013 Alectos).
- Faces: 36 official EN/JP images (`fetch_images.py`, 0 errors). Old text / errata: none (no "Updated" text, no DDB "up" image).
- Name parts: none new (006 uses part 416 Altmile).
- Template trap: `new_g_set.py` copied G-BT01's renumbered ids (31100 / 31220) into make_specs / make_sp / build_mods, and its LB4 lines as fake G-TD11/059, 088. Fixed in this folder (builder A has since patched `new_g_set.py` line 44).

## Result

| | |
|---|---|
| audit | 24 rows: **23 ok / 1 INEXACT** (`_data/audit_verdicts.json`) |
| fights 0.1.2 | 1200 fights, 0 crashes, coverage 24/24, negatives 4 / 0 failed, never completed 0, text gate ok (0.1.1: the same) |
| probe | `output/c3_builder_b/scripts/c3b_td11_td12_probe.py` -> `output/c3_builder_b/td11_td12_probe_0112.txt`: 43 checks (both decks), 0 failed |
| logs | `output/c3_builder_b/g_td11_..._build_20261126_0013.log`, `..._build_20261126_0202.log` (0.1.2), `..._vgsim_20261126_0204.log` |

INEXACT (waits on g-engine):
- **013 #1 Alectos**: the row does the cost (CB1 + itself to soul) and draws 1 on event 38. Missing: "the brave abilities of your cards are active until end of turn". Needs a new piece: a turn flag that the Brave hand-count condition (kind 7, hand <= 3) ORs with. Event 38 is also only YOUR battle phase (the text says each battle phase).

## Rows changed from the Super drafts (0.1.0 -> 0.1.1 -> 0.1.2)

| row | problem in the draft | fix | proof |
|---|---|---|---|
| 001 #2 / #3 Selfes | the bound cards never came back: the delayed row returned 0x6b0000 = nothing (audit 0.1.0: 9 bound, "nothing -> hand") | G-BT06/049's shape: schedule 65 on 0x260001; delayed row scope 1 returns 0x4b0001 (this ability's bound cards); 0.1.2: the hand select's chooser 256 too (exact BT06/049 copy, clears an UNSEEN select) | probe 4/4 back, bind zone empty; fights #3 completed 5103 |
| 003 #0 / #1 Altmile | reprint of G-TD02/002; draft #1 had no "may pay" (the CB was forced on every Stride) | the installed G-TD02/002 encodings | probe: asked, "no" pays nothing; fights #1 completed 1787 |
| 004 Devout Falx Dragon | text only (Super event 65656) | event 64 (your other unit placed on RC) + trigger filter 18 (grade >= 2), GB1, VC/RC, +3000 | probe: grade 2 yes; grade 1 / GB0 / itself no; fights 555 completed |
| 010 Damascus | its only row holds GB1 (keyword 15), so Brave filters 8 = 57 (007, 009) missed it | Brave marker row (keyword 57), the G-BT06 lesson | probe: keywords [15, 57] |
| 012 Walgal | Super select zone 0x1002c | retail 0x250000 (BT01/011#1), as G-SD02/012 | audit: cannot be hit this battle |
| 013 #1 Alectos | text only (Super event 499 sub 8 + action 937) | event 38 RC GB1 [CB1 + soul] draw 1 (INEXACT above) | probe: soul + draw; fights 1286 completed |

Probe also: 007 Carausius calls a brave grade 2 (Claus) and it gets +3000 (12000).
Other fight counts (0.1.2): 002 #0 1667, 006 #1 180, 007 #0 215, 009 #0 110, 010 #0 227, 013 #2 1149.

## For g-engine (exe check, no label change)

vgsim_shapes UNSEEN (generic exe piece): 007 #0 effect +3000 on 0x6b0000 (the called unit) with target filter 8 = 57
(vgsim: brave Claus +3000, non-brave Ashhgal nothing).

## vgsim

No vgsim change was needed for G-TD11. The vgsim fix of this round (a CONT a CONT gives) is in the G-TD12 note.

## Header keyword above 34 (commander FYI 2026-11-26: the game never runs such AUTOs / ACTs; only 45 is opened)

4 effect rows on keyword 57 (Brave), dead in game until bug-desk's gate fix; vgsim still runs them (coverage will drop when
the vgsim gate closes): 002 #0 (AUTO), 006 #1 (AUTO), 013 #2 (ACT), 011 #1 (CONT on the deck: not covered by the AUTO / ACT
finding, unknown). Plus 1 no-effect marker row 010 #1 (keyword 57, read by filter 8). Keywords left as they are.

Gate (2026-11-26 rerun of the probe after bug-desk's vgsim gate, `output/c3_builder_b/td11_td12_probe_gate.txt`, 43 OK / 0 failed):
`vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`. In author / pack modes the rows above stay
CLOSED until add-on 1.8.27(-T) is installed.
