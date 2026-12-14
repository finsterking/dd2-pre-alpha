# Legion PR v2: one-page summary for the user (2026-12-06)

Branch `legion-rest-2` in `authors_repo/wt-legion`, built on his newest main (DZ-BT13.3.3, 2b766217).
Not committed or pushed. Builder: `tools/mod_pipeline/make_upstream_legion2.py`. Checks: `pr_check.py` + `pr_engine_check.py`.

## What is in it
- **Cards:** EB11, EB12, BT17 ver.E + TD17, PR Card Pack Vintage Vol.4. That is 310 cards and 463 abilities, with EN + JP faces.
  - 4 shop packs (EB11, EB12, BT17, VINTAGE-PR04) and the TD17 deck in `packs/packs.json`.
  - Package lists and credits in `package/make_package.py`.
  - The 44 Vol.4 rows that used `super_rows.json` are now normal card rows his own tool builds, proven byte-identical. There is no tool patch and no extra file.
  - The Legion heart rows are dropped: they need Stride in vintage. His own cards are not touched.
- **Engine v10.6.311:**
  - three new files:
    - `bt17.c`: BT17 rules.
    - `pr04.c`: Vol.4 promos, including the "regarded as the chosen card" action and the position filter, moved out of our G file.
    - `csleevesub.c`: custom SUB sleeves, which you allowed.
  - small wiring in 7 of his files:

| His file | Lines | Why |
|---|---|---|
| vgdd2_engine.c | +74 | hook up the 3 files, 4 shop rows, version, zone lows 0xE0 / 0xE1 + his own approxfix hook switched on (3 new cards need it) |
| egalt.c | +17 | sub sleeve pick (" ss=") and the vintage Sub Sleeves tab |
| eb09.c | +5 | BT17 "the next trigger does nothing" (action 907) |
| skins.c | +3 | vintage Sub Sleeves tab flag |
| nounlock.c | +2 | BT17 "these cards stay locked" (action 906) |
| aibridge.c | +1 | Vol.4 "your deck was shuffled by your card" (PR/0236) |

## What is NOT in it (the problems of PR 23)
F3 speed, perf, autoplay, Buddyfight, CPU versions / deck names, card filter, G units, gc1, our approxfix rewrite, the window-title
"Tester add-on" text, comment rewrites in his files, his Monster Strike files (untouched), Vol.5, `super_rows.json`, the modtool patch.

## Checks run
- Files: 921 changed, 0 outside the agreed list.
- Private words (speed, buddy, perf, gc1, gunits, tester add-on, ...): 0 hits.
- Rows: his own (unpatched) modtool builds all 463 abilities of the 310 cards, with 0 problems.
- Engine numbers: all 22 numbers the cards use are handled by the branch engine.
- Engine: compiles with his build line; self test **0 failed**, and the new checks pass. The only "FAIL" line is the online room-link probe, which needs the network.
- Fresh review by an agent that had not seen the work. It found these, and all are fixed and re-checked:
  - One Vol.4 card declared 93 leftover name parts (G / Touken names). Only the 7 the cards use are kept: 58, 488-493.
  - Pack patterns: "PR/0116" etc. would also have pulled in 4 of his FC02 promos, so they are exact codes now ($).
    His FC02 "PR/0159" would have pulled in our PR/0159JP, so it is "PR/0159$" now: a one-line edit to his entry, same cards for him.
  - Private quotes / note paths / "our PR" text in bt17.c and csleevesub.c removed. csleevesub.c had a dead block (his egalt.c
    already does it), now deleted.
  - Comments said 966 / 370 where the code uses 1966 / 1370 (his own numbers sit at 960-969 / 370-374): fixed everywhere.
  - Card notes: "add-on engines only", "history 370" and "part 410" fixed. A NULL check was added in bt17's Limit Break hook.
- Final run after the fixes: checker PASS (0 outside the list, 0 words, 463/463 rows, 22/22 numbers); engine self test 0 failed.

## Small things left as they are (say so in the PR text)
- His approxfix.c header still says its hook is "NOT called"; our changelog entry says it is now installed.
- FC01 / KAD / MB / VZ promos get the generic credit line in make_package.
- `rates_from: VINTAGE-PR03` and shop tab 11 for Vol.4 are taken over from the closed PR; a full package build would confirm them.
- 36 Vol.4 cards say in a note that their row comes from the DD2 Super mod. That is honest, so it is kept.

## Not checked
- His full package build (5 GB) was not run; the rows check covers the cards.
- Nothing in game: Monster Strike can only be checked by playing. Our PR no longer touches any of his Monster Strike or collab files.
- The old PR branch `vintage-legion-rest` is still on GitHub and shows speed.c. Deleting it is your call.
