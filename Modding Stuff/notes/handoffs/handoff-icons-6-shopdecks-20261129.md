# icons-6 hand-off (2026-11-29): missing G shop decks -> 1.8.31-T

User: decks missing from the shop, "make sure they are all there". 1.8.27-T / 1.8.29-T shipped 13 shop decks (TD14 135 ... G-TD10 147).

## What was missing (every G trial / start / legend set with cards in our pack)
| deck | before | now |
|---|---|---|
| G-TD06, G-TD07, G-TD08 | cards only ("no list" since 1.8.16) | list from the Super mod's prem-P9 lists, tile art was already there |
| G-TD11, G-TD12 | list, no tile art, no shop entry | B:\...\Hd Cardfight logos\Decks\gtd11/12.png |
| G-TD13, G-TD14, G-TD15 | cards only | prem-P11 / P12 lists + gtd13/14/15.png |
| G-LD03 | cards only | prem-P11 list (50 + 8 G units); **tile art = the G-LD03/001 card face** (no box art on B:; swap in sets/g_ld03_the_blaster_aichi_sendou/pack/g-ld03_deck.png when the user has one) |
| G-SD01 | cards only | **PARKED: no printed list anywhere** (not in VGDD2Mod_decks.tsv) |
| C4 (G-EB02, EB03, BT14, CB07) | boosters, no decks | nothing to add |

## Change
- Lists: `sets/<folder>/decks/<file>.txt` made by the existing `tools/mod_pipeline/g_trial_deck.py` (new files only, nothing overwritten).
- Tile art: `sets/<folder>/pack/g-tdNN_deck.png` / `g-ld03_deck.png` (new files only).
- `tools/addon/make_tester_addon.py`: after G-TD10, `if TRISTEN and TESTER_VERSION != "1.8.30-T"` appends to G_DECKS_AFTER_MT01, in
  English release order: G-TD06 148 / recipe 190, TD07 149 / 191, TD08 150 / 192, TD11 151 / 193, TD12 152 / 194, LD03 153 / 195,
  TD14 154 / 196, TD13 155 / 197, TD15 156 / 198. Only decks whose set ships (C3 gate VGDD2_ADDON_C3_READY); indexes are given by
  position so they stay gapless (the installer stops on a gap) if a C3 set is left out.
- Recipes: 188 / 189 are TD14's vintage filler recipes, so ours start at 190. His 13.1.0: decks end at index 132 (+ standard
  D-TTD02 / D-TTD03), recipes max 183, CPU deck ids 173 / 271-292: no clash.
- Saves: new shop rows 48-56 come after every existing one, so no bought flag (1900 + row) moves; rotate_shop_bought not needed.
  No user deck or save is touched (tools only add).

## Checked by the tools
- Import as Tristen 1.8.31-T with every C3 set ready: g_deck's own rules on all 14 G shop decks (50 main + the list's G units,
  every card a spec of its set, key card /001, tile art) = no problems; indexes 143-156 gapless; recipes unique, none of his.
  Script: scratch `check_decks.py` (logic = make_tester_addon's own checks).
- Default env (C3 not ready) as 1.8.31-T: only G-TD06/07/08 are added (gate works).
- vgsim: 30 mirror fights per new list (lane light), 210 fights, **0 crashes** (TD06/07/08, LD03, TD13/14/15); log
  `output/icons6/shop_decks_fights.txt`. TD11 / TD12 lists were already fought by the C3 builders (1200 / 900, 0 crashes).
- Not checked: a full make_tester_addon run (blocked here by C4's missing JP titles; pack-lead-6 runs it), the shop in game.

## Where the changes are (end of icons-6, 2026-11-29)
All in the MAIN checkout `I:\Dear Days 2 Modded` (branch main, working tree), which pack-lead-6 packs from; none in a bench or
worktree. NOT committed: make_tester_addon.py / build_text_icons.py also carry other sessions' uncommitted edits, so a commit of
those files is the commander's call. New untracked files: sets/g_bt07_.../icons/generation_break_{4,8}.png,
sets/g_bt13_ultimate_stride/icons/ultimate_stride.png, sets/g_td06|07|08|13|14|15|ld03 decks/*.txt, sets/g_td11-15|ld03 pack/*_deck.png,
tools/vgsim/tests/test_text_badges_20261128.py. Icons work: notes/handoffs/handoff-icons-6-20261128.md.
