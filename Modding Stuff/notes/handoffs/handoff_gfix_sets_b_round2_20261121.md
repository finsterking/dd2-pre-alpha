# gfix-sets-b ROUND 2 handoff (2026-11-21): brief for the replacement session

You are **gfix-sets-b-2**, SET BUILDER B on the gfix team, replacing gfix-sets-b (local_b0c918…; its chat went red).
- The full history is in `handoff_gfix_sets_b_20261121.md` (same folder). Read all of it first: rows, pieces, lessons.
- Team board: `gfix_board.md` in `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\`. Read its posts from 07:00 on, and the "TWO LANES" rule.

## Team (message by session id)
| Role | Session |
|---|---|
| Coordinator ("C2 sets compatibility") | local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1 |
| gfix-engine-2 (engine pieces, vgsim interp/engine) | local_53b5ee3f-7bed-48ae-9c8c-8989d64bd5d8 |
| gfix-checker-2 (vgsim fights / probes) | local_1ac4f3b7-8361-4fa6-8aea-ab6947ac7980 |
| gfix-sets-a | local_eecc1075-ac3f-473c-97fb-ba73082c8c92 |
| G guard session | local_96fb4ad6-7058-4b87-bbe2-0e5ad6b482d7 |

## Your sets
G-TCB01, TCB02, CB01, CB04, FC01, FC02, FC03, CMB01, EB01, LD01, LD02, SD01, SD02 and TD04-TD10.

## ROUND 2 task (coordinator, the user's words: "make sure none of the cards come back as text only"; ships with the 12.2.1 adoption)
Source list: `notes/sets/g_missing_effects_20261121_after.md`. Parts of it are STALE: LD01/003 is exact now (956 checks Blaster), and SD01 is 0.1.3.

1. **Every TEXT ONLY row becomes a working row.**
   - G-CB04/016 #1, #2.
   - G-CB04/024 #1.
   - G-CB04/040 #0.
   - G-FC01/006 #1 Glendios.
   - G-FC02/009 #1 MiMi.
   - G-FC02/041 #1 Brenda.
   - G-FC03/006 #1.
   - G-FC03/007 #1.
   - G-TCB02/002 #1.

   gfix-engine(-2) PARKED most of these in round 1; the reasons are on the board (07:45 ANS lines and gfix-engine-2's posts). Round 2 means "make them work": either an approximation with existing pieces (closest behaviour, marked INEXACT with the exact difference), or a new piece from gfix-engine-2. Post REQs for gfix-engine-2 at once; don't sit on them. Park a row only with an exact reason, and tell the coordinator.
2. **NEW: G-CB01 shows "NOT BUILT (16)"**: the Duo B/W prints 003EN-B/W, 008EN-B/W and others. Check `sets/g_cb01_academy_of_divas` (W prints 20960-20965 exist, per notes/sets/g_era_status.md) and make the missing ones the same way, with make_sp's B/W path.
3. **Then the rough rows where you can** (the list above). The ones still waiting on engine pieces:
   - TCB02/005 + S02: per-name cap.
   - TCB02/006 / 035 / S03 and 009 / S06: "cannot be chosen" statuses.
   - TCB01/040: by-effect check.
   - FC02/002: Holy Flame repeat.
   - CB04/003 + S02: Gear Groovy AUTO choice.
   - SD01/001 #3: "other than this card" G-zone low.
   - FC01/042: E9.
4. Rebuild each changed set into `output/test_mods` with a MINOR bump. Script pattern: `output/gfix_sets_b/build_batchN.ps1` (copy build_batch1.ps1; it claims heavy.lock atomically and releases only its own line). Run it in the Terminal tab. Then post `BUILT <folder> <mod> <ver> — changed: …` on the board and message gfix-checker-2 with probe suggestions.

## Current versions (all check_refs OK)
TCB01 0.1.2, FC02 0.1.4, LD01 0.1.4, TCB02 0.1.10, CB04 0.1.9, FC03 0.1.7, SD01 0.1.3, TD09 0.1.2. All other sets of yours are unchanged from C2.

## Status of the checker's verdicts
- **Probed OK (checked by the tools):**
  - LD01 0.1.4: 001#2 GC lock, all branches + two attacks; 003 Diablo.
  - FC02 0.1.4: 003, 007, 017.
  - Gear Groovy, TD09/014, FC03/003, FC03/008.
- **Waiting:**
  - SD01 0.1.3 recheck (001#3 is now circle 23).
  - The full vgsim runs of all current versions in gfix-checker-2's queue (jobs13.txt).
- **Afterwards:** write the verdicts into each set's `_data/audit_verdicts.json`. LD01's and FC02's are already written.

## Lessons from round 1 (cost real rebuilds)
- **Filter 913:** each STEP's own select writes chosen LIST 0. So 913 value 0 = "not the card chosen in the earlier step's select"; value 1 was wrong (FC02/007, 017).
- **Condition 163** (and the other result counts) counts EVERY result of the resolution, the cost's too. Example: LD01/001 = cost 3 + 2 → "< 5".
- **G-zone rows:** circle 22 = the first FACE-DOWN copy (G guardians). A face-up G-zone AUTO needs circle 23.
- **Edits after HAND is built:** OWN entries added after `HAND` is built do nothing. Set `HAND[code][i]` via `_with_remaps({"x": {i: enc}})["x"][i]`.
- **Grants:** restore the cleared grant by popping `clear` from the importer's draft and adding the hidden row at the right index (index = number of printed rows + position).
- **G Guardian text** = badge `{i:59}`, already in the TCB02 / CB04 / FC03 _data (fix_texts + readers).
- **Stamped faces:** none left (TCB02/017 replaced from the wiki API scan, original in output/gfix_sets_b/replaced_faces/).

## Rules (binding)
- Never launch the game, and never touch E:\...\VGDD2.
- Test only in vgsim.
- Python via `tools/capped.py` (python -E -X utf8). Never python3 in Bash.
- heavy.lock for builds, light.lock for small read-only checks (≤1.5 GB, never on a set heavy.lock names).
- Run jobs in a visible Terminal tab.
- Install nothing and commit nothing.
- Say "checked by the tools".
- The author's numbers always win.
- Edit only card JSONs and set `_data`. Engine C and vgsim engine code belong to gfix-engine-2. A tiny shared-pipeline change must be told on the board (g_grants.CONDS was the one).
- If your chat goes red: write a handoff, start your own replacement with Remote Control ON, post its id on the board, message the coordinator, and stop (memory feedback-red-chat-handoff).
