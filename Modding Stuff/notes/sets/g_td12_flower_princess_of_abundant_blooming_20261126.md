# G-TD12 Flower Princess of Abundant Blooming (C3 builder B, 2026-11-25/26)

Test build only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.

- Folder `sets/g_td12_flower_princess_of_abundant_blooming`, mod `vintage_g_td12` **0.1.1** (`output/test_mods/vintage_g_td12`).
- Ids 25021-25038. No SP prints.
- Neo Nectar. G unit 001 Celine. Keyword: **Bloom** (proven in G-BT06; the importer maps it to event 64 + filter 1 own id).
- Data: DingDongDB 18 cards; Super drafts 15 + 3 hidden (2 flagged); printed deck `decks/g_td12_neo_nectar.txt` (prem-P10-G-TD12, 50 + 2 G, first 013 Ida).
- Faces: 36 official images, 0 errors. Errata: none. Name parts: none new (006 uses part 426 Ranunculus).
- DDB slips fixed in `fix_texts.py`: 001 #2 `[{CB:1}]]`, 007's given ability missing `[` before `{CB:1}`.
- Same template trap as G-TD11 (ids 31100 / LB4 lines), fixed here.

## Result

| | |
|---|---|
| audit | 24 rows: **23 ok / 1 INEXACT** |
| fights 0.1.1 | 900 fights, 0 crashes, coverage 24/24, negatives 2 / 0 failed, never completed 0 |
| text gate | **FAILS on 013 #2** (text only, not parked; parking needs a board post = the commander) |
| probe | `c3b_td11_td12_probe.py` -> `output/c3_builder_b/td11_td12_probe_0112.txt`: 43 checks (both decks), 0 failed |
| logs | `output/c3_builder_b/g_td12_..._build_20261126_0014.log`, `..._audit_20261126_0015.log`, `..._vgsim_20261126_0128.log` |

INEXACT (waits on g-engine):
- **013 #2 Ida** (text only): "choose two of your units, until end of turn they are regarded as having each other's card names". Tried retail first: action 236 (a fixed card id's name), 267 (a name part), 216 (names of face-up cards) all copy FIXED names, nothing copies the name of a chosen unit. Needs a new piece: two chosen units each also carry the other's card name until end of turn (the Super used their own action 908).

## Rows changed from the Super drafts (0.1.0 -> 0.1.1)

| row | problem | fix | proof |
|---|---|---|---|
| 003 #0 / #1 / hidden #2 Ahsha | reprint of G-TD03/002; draft #1 had no "may pay"; its given CONT used kind 5 on 0x290082 | the installed G-TD03/002 encodings (all three) | probe: asked, "no" pays nothing; Patricia pair 16000, alone 11000; fights #1 721 completed |
| 004 Floraneura Dragon | text only (Super event 65656) | Patricia's imported event-64 row with trigger filter 18 (grade >= 2), GB1, +3000 | probe as G-TD11/004; fights 362 completed |
| 006 Anelma | its only row holds GB1, so Bloom filters 8 = 52 (001 #2, 007, 009 #1, 013 #1) missed it | Bloom marker row (keyword 52) | probe: keywords [15, 52]; Ramona counts Anelma |
| 011 Pis Tateo | Super select zone 0x1002c | retail 0x250000, as G-SD02/012 | audit |
| 013 #2 Ida | text only | kept text only, INEXACT label (above) | - |

Probe also proved (rows unchanged): 001 #2 Celine (bloom call -> CC1 + SC1, non-bloom -> none), 006 Anelma (Ranunculus vanguard -> gets Boost, else not), 007 Ramona (2+ other bloom units -> +2000, 1 -> none), 013 #1 Ida (card to deck bottom; bloom -> draw, else none), 010 Nelly (+1000 per other Nelly: 1 -> 8000, 2 -> 9000, opponent's turn 7000), 007 given #1 (a bloom card in the top 5 goes to hand).
Fight counts: 001 #2 3698, 006 77, 007 given #1 15, 009 given #1 91, 011 #1 1002, 013 #1 1023.

## vgsim fix (tools/vgsim/engine.py, two one-spot Edits)

A CONT row that a CONT gives (action 18) never applied in vgsim: `_cont_granted` read `cont_flags()`, which is empty while
CONTs are being applied, and the second CONT pass only ran for "friend" / World statuses. This also hid the INSTALLED
G-TD03/002 Ahsha's +5000 in every vgsim fight. Now `_cont_granted` reads `cont_flags_during()` (the previous pass) and
`_cont` runs the second pass when any CONT gave a row. New test `tools/vgsim/tests/test_cont_grant_cont_20261126.py` (2 OK).
Full vgsim suite (light lane, `output/c3_builder_b/vgsim_tests_20261126_0207.txt`): 895 tests, 7 failures, none from this change:
5 engine / add-on build-folder checks (addon_vt54 / vt56 sources), the coverage meta-test (condition 1093 has no test), and
FC02 Ciao + test_946_off_without_test_engine (both fail the same with the old `_cont_granted` patched back in).
This is vgsim only; the exe already applies CONT-given CONTs (retail DZ-LBT01/001 does it). Earlier G-TD03 fight numbers
were made without Ahsha's +5000.

## For g-engine (exe check, no label change)

vgsim_shapes UNSEEN, generic exe pieces: 006 #0 action 19 (gets Boost) on 0x210000; 007 #0 condition kind 7 on 0x10006 with
filter 8 = 52.

## Header keyword above 34 (commander FYI 2026-11-26: the game never runs such AUTOs / ACTs; only 45 is opened)

2 effect rows on keyword 52 (Bloom), dead in game until bug-desk's gate fix; vgsim still runs them: 002 #0 (AUTO), 009 #0
(AUTO). Plus 1 no-effect marker row 006 #1 (keyword 52, read by filter 8). Keywords left as they are.

Gate (2026-11-26 rerun of the probe after bug-desk's vgsim gate, `output/c3_builder_b/td11_td12_probe_gate.txt`, 43 OK / 0 failed):
`vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`. In author / pack modes the rows above stay
CLOSED until add-on 1.8.27(-T) is installed.
