# Team briefs: commander #6 (2026-11-28 16:10 EST)

Commander #6 = `local_72e4aa49-ef94-428c-91a6-d8cb984153a6`. Send every report there (SendMessage to that id).
Only the commander edits the board `notes/sets/g_era_status.md`. Put long findings in your own handoff file and send the path.

## The goal (user, Tristen)
**C4 (G-EB02, G-EB03, G-BT14, G-CB07) + all 1.8.30 contents + the 4 user bugs, built, vgsim-tested and INSTALLED in Tristen's pack on I: by 22:00 EST tonight.**

## ONE install, not two (time from logs)
1.8.29-T took: pack ~30 min (10:56-11:27), pre-install check_addon_build 98 min (11:55-13:33), install 56 min (3355 s).
So the content freeze is **18:45**. Anything not handed over by 18:45 ships PARKED (named reason) or waits for the next pack. Shipping beats perfect.
- 16:10-18:45: build (C4 builders), fix (icons), prepare and dry-run the pack (pack lead).
- 18:45 freeze -> pack -> check -> install -> read-back by ~21:50.
- Version: **1.8.30-T** (one pack carries 1.8.30 contents + C4). Base: **DZ-BT13.1.0** unless the commander says the user picked 13.1.1.

## Rules (from MEMORY.md, keep them)
- NEVER launch the game. All testing in vgsim / tools. Say "checked by the tools".
- Author's numbers always win: on a clash ours moves.
- Heavy jobs only through `tools/lane.py` (2 heavy 6 GB + 2 light 1.5 GB). Run builds / installs / checks in a visible Terminal panel tab. No `python3` in Bash (use `python` or `py`).
- Test builds go to `output/test_mods` / side folders, never the folders the pack reads, until handed over.
- The park file `notes/sets/g_parked_abilities.json` is read at install time: **no park edits after 18:45**.
- Never skip the pre-install check_addon_build.
- After 2 failed build/launch cycles on one thing: stop and report, no blind loops.
- Times to the commander come only from real progress (logs), never guesses.
- Keep C: free: big scratch goes to H: or I:.
- Write a handoff file before your chat runs out (notes/handoffs/handoff-<name>-20261128.md) and tell the commander.

## Old team (may still be running, do NOT write their files)
adopt-13-b (`local_100d15c7`), ids-sprites-2 (`local_7ec65b85`), g-engine-3 (`local_f5b6e5d7`, idle), c3-builder-a-2 (`local_3bc6ee29`, idle). The user may stop them.
Read their work from disk; do not message them unless the commander says so.

## Team
| name | job |
|---|---|
| pack-lead-6 | 1.8.30-T pack + check + install on I:, user bugs 3 + 4, shop tile numbers |
| icons-6 | user bugs 1 + 2 (GB8 icon, G Guardian badge) + Ultimate Stride badge |
| c4-builder-x | G-EB02 + G-EB03 (182 cards) |
| c4-builder-y | G-BT14 (121 cards) |
| c4-builder-z | G-CB07 (59 cards), then helps x |

## User bugs (exact, from the user 16:00)
1. **GB8 icon wrong:** "gb8" = Generation Break 8 (NOT G-BT08). G-FC04/018 Beyond Order Dragon: the printed card says "1/Turn [GB8]", our text shows a small circled (2) after "1/Turn". So the GB8 icon code draws the wrong picture.
2. **G Guardian badge not drawn:** G-FC04/029 Ellise: the text starts with the plain words "[G Guardian]" instead of the badge (ours = 65 on 13.1.0). The GB1 icon on the same card is fine.
3. **FC 2014 tile in the wrong place:** the Fighters Collection 2014 tile (vintage_fc02) sits at the end of the VG-BT tab, after G-BT12. It should be in release order or on its own tab, not after the C3 boosters.
4. **G-RC01 Revival Collection goes away as a pack** (mostly reprints). Its few NEW cards move into "vintage pack 06".

## Shared facts
- Workbench `I:\Dear Days 2 Modded\Modding Stuff`. Game install `I:\Dear Days 2 Author`. Tester Pack `I:\Dear Days 2 Author Package\Tester Pack`.
- 1.8.29-T installed 14:30 (vt80 3CA005DD, exe 9e3f811a). Full state: `notes/handoffs/handoff-adopt-13.md` (sections 8, 10, 11).
- 1.8.30 queue: vintage_g_bt13 0.1.1 (74 parks), vintage_g_fc04 0.1.4 (39 rows unparked), vintage_g_cb06 0.1.4 (7 Delete rows), BADGE_PX[65] = 134 px (main addon_install.py, exe 36acdc0a), Witch partalt.c (vt82 0a43b2fc / vt83 c6efe7c6), frozen park-file copy in the pack.
- C4 ids **26000-26999** (free, checked). Shop tiles from **114** (pack lead may renumber after bug 4; it sends final numbers by 17:00).
- C4 faces: `B:\Cardfight Vanguard\Cardfight Sets FIxed` (G-EB02, G-EB03, G-BT14, G-CB07); errata folder `B:\Cardfight Vanguard\Hd Cardfight logos\Updated Removed Erratas` wins for stamped ones. Real scans before VCC.
- How each mod is done: `notes/tools_ports/mod_schedule_to_end_of_G_20261107.md` ("How each mod is done") + the C3 builders' notes: `output/c3_builder_a/`, `output/c3_builder_b/`, `sets/g_bt13/_data`, `notes/handoffs/handoff-adopt-13.md`. Card sources: DingDongDB + official PNGs. JP titles: `notes/sets/g_c3_jp_titles_20261128.md` style.
- Rows needing a missing engine piece: PARK with a named reason (exact action / cond / filter numbers) in your hand-off; send the commander the list. No engine writer tonight unless a blocker hits many cards.
- G-BT13's parks list for the pattern: `output/c3_builder_a/g_bt13_parked_20261128.txt`.

## Hand-off format (builders -> pack lead, copy to commander)
`<set> <version> HANDED`: mod folder path, card count, rows ok / INEXACT / parked, vgsim fights + crashes, park list path, JP title, tile art path, name parts added.
