# Plan after the reset (2026-12-01)

Source: `handoff-reset-20261201.md` (the user's words, the 3 goals, 7 open bugs). This plan replaces every older brief,
including `g-gaps-10_brief_20261201.md` (no session is running).

## Team (3 + commander)
| Role | Goal | Owns (only writer) |
|---|---|---|
| Commander (this chat) | routing, packs, I: installs | `tools/addon/make_*`, `output/addon/*`, I: install, this plan |
| vgsim lead | 1 | `tools/vgsim/**` (incl. `carddb.py` source paths), new `tools/vgsim/oracle_replay.py`, vgsim tests |
| Card fixer (G) | bug fixes, then goal 3 | `sets/g_*`, `output/test_mods/*`, `output/engines/engine_g_test`, `tools/addon/addon_gpieces.py`, `notes/sets/g_parked_abilities.json` |
| Migration lead | 2 | inventory + repointing of `tools/**` except `tools/vgsim` and `tools/addon`; later `mods/` + `modloader/` |

Session names (2026-12-01): `vgsim-lead`, `card-fixer`, `migration-lead`. The user approved the team. The app's
session limit refused the direct start, so all three wait as cards the user starts.
Shared notes: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d`.

**Open bugs = 12** (8-12 added later on 2026-12-01, in the hand-off). Wherever this plan or a brief says 7, read 12.

Rules: one writer per file set; changes outside your set go through the owner. **One engine writer: the card fixer.**
Heavy jobs via `tools/lane.py` (RAM cap) in a visible Terminal tab. Never launch the game. Nothing outward, nothing
deleted, without the user's yes. No commits unless asked. Credit "Tristen".

## Order
**Phase 1: bugs fail first (vgsim lead + card fixer)**
1. vgsim lead: one test per bug (7). Each test checks the RESULT (a card moved, power changed, a picker offered only X),
   never "fired". Each must FAIL on the 1.8.38-T data. Bug 2 (Chronojet P2 cost) is the method check: red on 1.8.38-T,
   green with the g-gaps-9 fix.
2. Card fixer fixes 1, 3-7 until their tests go green (no fix without a red test first).
3. Commander packs 1.8.39-T: g-gaps-9 pieces + batch E + badge fix + phase 1 fixes. Installed on I: (standing yes).

**Phase 2: oracle (vgsim lead)**
4. Check first: can vgsim reproduce the game's RNG from the recorded RNG A+B in `.vgr`? If not, the oracle compares
   state per decision from the `.vgx` (fightlog.c writes the state per decision and the resolved abilities) and feeds the
   recorded decisions in.
5. `oracle_replay.py`: replay a `.vgr`, compare with its `.vgx` per decision, stop at the first difference, print it.
   Fixtures: only replays from the current build (2026-12-01 on); older ones do not match the data.
6. vgsim's card data source moves off `modloader/cache` to the I: author install + `output/test_mods` (vgsim lead only).

**Phase 3: migration (migration lead; inventory may start in phase 1, read only)**
7. Inventory table: every `mods/*` and `modloader/*` folder -> OUR SOURCE (move into Modding Stuff) / REBUILDABLE
   OUTPUT / AUTHOR COPY (exists elsewhere) / DEAD. Known sources: `mods/shared/native/donor_bt10_111/*.c` (our engine),
   `mods/shared/data`, `mods/shared/resources`, fighters, ex_fighters, dd2_rp_fighters, updated_fighters, skins,
   own_cpu_ai, collabs, customs, `modloader/native/dd2_modloader.cpp` (name parts read by vgsim).
8. Move the sources (engine sources only while engine edits are frozen, after 1.8.39-T is packed), repoint every tool,
   repoint `output/addon/selftest_exe/app` off the ModLoader `app`.
9. Proof, then the user's yes, then removal: 43 GB is too big for the Recycle Bin; default = move to a backup drive
   the user names.

**Phase 4: G audit (card fixer, after goals 1 and 2, as the user asked)**
10. Every G card: text vs encoding lint, vgsim result tests, the parked list, INEXACT rows. Report only.

**Phase 5: clean-up (commander, after each goal and at the end; user 2026-12-01: "clean up and remove old files once done
and keep everything clean and organized")**
11. Remove what the finished work left behind: old pack zips (max 6 rule), one-off scripts and scratch folders
    (e.g. `output/rp_zero_20261201`, `output/addon/*_1_8_3x*` chains once superseded), stale `bench_*` copies, old briefs in the
    shared notes folder, backups the user no longer needs. Notes stay in their topic folders; the hand-off + this plan are
    updated to the end state. Deletes: a list to the user first, then the Recycle Bin (or the backup drive for big ones).

Commander's order (2026-12-01 evening): card fixer applies 1, 4, 6, 7, 10 + the trace piece now; vgsim lead builds the
test_mods overlay first (fixes go green BEFORE install), then the name-part guard, then the replay oracle; 1.8.39-T is packed
without waiting for 3 / 8 / 11 / 12; the migration cut-over follows the pack.

## Done means
- **Goal 1:** all 7 tests went red -> green; the oracle replays the user's current-build fights to the end, or names
  the first difference; no test counts "fired" as a pass; vgsim reads no `modloader/` or `mods/` path.
- **Goal 2:** inventory table done; `grep` finds no live tool referencing `mods/` or `modloader/`; the 1.8.38-T add-on
  (or 1.8.39-T) rebuilt from the new paths gives the same output; engine self test 0 failed; vgsim suite passes;
  the user says yes; folders moved or removed.
- **Goal 3:** `notes/reports/g_audit_<date>.html` (readable): per set, each hole, how bad (breaks game / wrong result
  / cosmetic), how it was found, and whether it is parked.
