# Handoff: c2-sets-b (builder B), C2 G 2016 sets — 2026-11-19 ~21:45

Builder B's four C2 products: G-BT07, G-TCB02, G-CB04 + G-TD09. Id block 23000-23999.
All four are built build-only in `output/test_mods` and checked clean by c2-checker (0 crashes).
Verdict files are written for every set.
Nothing is installed or committed; the user has approved neither, and none is planned without them.

## Team (session ids; reach them with SendMessage)
- Coordinator "C2 sets compatibility": `local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1`
- c2-checker: `local_f3e86845-e608-4b74-b8f7-8a0b3ac0e28a`. Runs vgsim fights, audits, coverage, negatives and the suite. Only the checker runs heavy vgsim jobs.
- c2-engine: `local_6334b56b-c58c-488e-b766-f28d4576c840`. Builds exe and vgsim pieces, all behind `#ifdef DD2_G_TEST` (gc1.c).
- c2-sets-a: builder A (other C2 sets).
- Shared notes folder: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\`
  - `team_plan_20261119.md`: heavy-lock rules + the posted lock ORDER.
  - `c2_engine_queue_20261119.md`: the engine request queue, including B10-B14.
  - `c2-checker_20261119.md`: the checker's notes.
  - `c2-sets-b_20261119.md`: my status note.
  - `heavy.lock`: at handoff it was held by c2-sets-a (BT08 0.1.4 build, 21:40:58). I hold no lock. My background lock-wait was stopped.

## Rules (binding)
- Never launch the game. Never touch `E:\...\steamapps\common\VGDD2`.
- Never write to `I:\Dear Days 2 Author` (the user plays there) or `H:\DD2 Tester pack` (the user is playing from it now).
- No install and no commit without the user's OK.
- Test mods go only to `output/test_mods`, never `mods/`.
- Python only through `tools/capped.py`, as `python -E -X utf8`. Never `python3` in Bash.
- heavy.lock:
  - Check it before any build. If it exists and is under 30 min old, wait.
  - Otherwise write `c2-sets-b <what> <ISO time>` into it, run, then delete it — but only your own line.
  - Follow the posted ORDER and never take the lock out of turn.
  - Never delete another session's lock. I made that slip once at ~17:00 and restored the lock.
- Jobs over a minute run in a visible Terminal panel tab.
- Every engine change is mirrored in vgsim the same turn.
- Say "checked by the tools".
- Update the status board `Modding Stuff/notes/sets/g_era_status.md` (rows 45-48 are mine).

## Build command (from `Modding Stuff\tools`, PowerShell)
```
python -E -X utf8 capped.py --mb 4000 -- python -E -X utf8 mod_pipeline\run_set.py <set_dir> <VER> --no-legion --only build *> ..\output\<x>_build.log
```
- After the build, check the log for check_refs OK and exe checks 0.
- Then message c2-checker with the set, the mod id, the version and any risky rows.

## Per set

### G-BT07 Glorious Bravery of Radiant Sword — `sets/g_bt07_glorious_bravery_of_radiant_sword`, mod `vintage_g_bt07`
- **Ids:** 23001-23104, SP 23201-23235.
- **Version:** 0.1.3, built and CHECKED: 5700 fights, 0 crashes, coverage 299/299, negatives 34 / 0 failed.
- **Verdicts:** `_data/audit_verdicts.json` has 297 rows, 286 ok / 11 INEXACT.
- **Encoded by hand (`_data/hand_encodings.py`, OWN / HIDDEN / HIDDEN_OWN / TL_HIDDEN):**
  - 002, 003, 004, 005 (number 951), 008, 009 (number 953).
  - Old-text faces 013 / 015 / 021 (`_old_trigger`: event 150 + VC name condition).
  - 018 (entry cond 0x1000a), 025.
  - Rescue rows: 026 / 052 (event 944), 054 (944), 048 / 051 (event 945 in drop circle 9 + filter 914, keyword 56).
  - 032 / 087 (events 114 / 591), 040 (action 281 amount 0).
  - Time Leap rows: 043 / 096 (time_leap.py, grant=True).
  - 058 (event 210 + event 6 / filter 908), 075, 091 (filter 913), 098 (action 146 duration 4).
  - Unite markers (keyword 59).
- **INEXACT / text-only (waiting on c2-engine):**
  - 010 #0 (action 907): Chronofang Stride cost.
  - 010 #1 (action 904): opponent time leap -N, request B12.
  - 039 #0 / #1 (action 909): per-name search, request B13. #1 is a result count.
  - 050 (action 905): "put a card into damage" result, request item 8.
  - 058 GC half: filter 908.
  - 068 #1 / 072 #1: "becomes blazing" event.
  - 069: Doskin, opponent G2 placed on RC + count.
  - 101: any card bound event.
  - 104: Hyakko, action 925.
- **Held:** 048 / 051 step 1 (filter 914 across a call that makes a new card version). Waiting on c2-engine's answer. When it comes, recheck those two verdicts.

### G-TCB02 The GENIUS STRATEGY — `sets/g_tcb02_the_genius_strategy`, mod `vintage_g_tcb02`
- **Ids:** 23301-23375, SP 23401-23412. Name parts 483 Hammsuke, 484 Dueling Dragon.
- **Version:** 0.1.2, built and CHECKED: 3300 fights, 0 crashes, negatives 20 / 0 failed, coverage 213/214. 075 #0 never completed in fights: a sample issue.
- **Verdicts:** `_data/audit_verdicts.json` has 211 rows, 192 ok / 19 INEXACT (from 0.1.1 records; still valid).
- **STAGED, NOT BUILT:** 058 #0 Machining Cricket step 2, action 146 duration 5 -> 4.
  - It is a new OWN entry in `_data/hand_encodings.py`, closed as exact. The checker asked for it.
  - The build is 0.1.3. NEXT STEP 1.
- **Encoded:**
  - Old-text 013 / 017 / 021.
  - 005 #1 (event 269 + condition 0x2e00e2).
  - 010 #1 (deck zone 0x5001f), 025 #1 (action 330, INEXACT).
  - 028 / 049 / 053 on event 121.
  - 064 #0 on event 45.
  - 040 = HIDDEN BT08/042#1.
  - `_DELAYED` rows (019, 022, 044, 067, 069, 011, 045, 048) in the retail delayed shape.
  - `_KW_MARK` markers: Shadowstitch 68, Dark Device 67.
  - Success keyword via the importer: 946 + filter 26, 947, 949 amount 0, keyword 203.
- **INEXACT / text-only:**
  - 001 #1-4 (action 922), 002 #1 (action 935), 006 #1 (905), 014 #1 / #2 (909), 018 #1 (cond 813), 019 #1 / #3 (909).
  - 005 #0 (action 915): per-name search, request B13.
  - Granted rows left out: 004 #1, 008 #1, 009 #2, 035 #1, 046 #0, 047 #0.
  - 025 #1: back CENTER only.

### G-CB04 Gear of Fate — `sets/g_cb04_gear_of_fate`, mod `vintage_g_cb04`
- **Ids:** 23451-23495, SP 23531-23546, Re:01 = 23551 (G-BT04/002). Name part 487 Chronofang.
- **Version:** 0.1.2, built and CHECKED: 3000 fights, 0 crashes, coverage 118/118, negatives 18 / 0 failed.
- **Verdicts:** `_data/audit_verdicts.json` has 119 rows, 102 ok / 17 INEXACT (from the 21:24 records).
  - 006 #1 is "ok (forced; rare in fights)": it needs a grade 4 Chronojet vanguard.
- **Encoded:**
  - Time Leap 006 #1 / 028 / 029 / 040 via `_tl`.
  - 006 #0 (event 256), 005 #0 (254 on 0x20000e), 009 #1 (event 129 + filter 18 >= 4).
  - 011 #0 / 012 #2 (event 210), 023 #0 (event 256).
  - 025 (action 330), 036 (filter 909).
  - Event 911 rows (OPP_RG_TO_DECK).
  - Per-zone CONT power: the importer maps 912 to 918.
- **INEXACT / text-only:**
  - 002 #2-4 (action 922), 003 #1 (931), 010 #0 / 021 #0 (granted rows left out).
  - 016 #1 / #2, 041 #0 (Super filter 9 0x29...), 024 #1 (905), 040 #0 (935).
  - 035 #0 (action 904): opponent time leap, request B12.
  - 006 #0 / 011 #0 / 012 #2 / 023 #0: any deck call counts. Waiting on the "due to time leap" mark, item 15.
  - 025 #0: back CENTER only.

### G-TD09 True Zodiac Time Beasts — `sets/g_td09_true_zodiac_time_beasts`, mod `vintage_g_td09`
- **Ids:** 23561-23579. Printed deck `decks/g_td09_gear_chronicle.txt`.
- **Version:** 0.1.1, built and CHECKED: 900 fights, 0 crashes, negatives 6 / 0 failed, never completed 0.
  - Coverage 22/23 only because vgsim's EVENTS list has no name for event 139. The checker is telling c2-engine; it is not a row issue.
- **Verdicts:** `_data/audit_verdicts.json` has 23 rows, 22 ok / 1 INEXACT.
  - 014 #1's trigger (event 139 + 0x103) also counts calls from the hand.
- **Encoded:**
  - Time Leap 002 #1 (two event-186 triggers, races 12 / 34) and 011 #0.
  - 011 #1 (event 195), 002 #0 (918).
  - 014 #1 (zone 0x500e7, trigger 0x103008b).

## Open with c2-engine (queue file `c2_engine_queue_20261119.md`)
- **B12** opponent-side time leap -N → BT07/010 #1, CB04/035.
- **B13** search per chosen name ("same name as EACH chosen unit") → BT07/039, TCB02/005 #0.
- **B10** own-side same-grade low: DONE as 0xE7. **B11** per-zone CONT power: DONE as 918. **B14** filter 913: answered.
- **Item 15:** a "due to time leap" mark, so CB04 006 #0 / 011 #0 / 012 #2 / 023 #0 can be exact.
- **Item 8:** "put a card into damage" result → BT07/050.
- **Later batch:** blazing event (BT07/068, 072); any-card-bound event (BT07/101); Doskin 069; Nadel 068 #1; Chronofang 010 #0; Hyakko 104.
- **Question:** filter 914 across a new card version → BT07/048 / 051 step 1.
- **TCB02 Success-keyword cards** are encoded. Re-check the remaining TCB02 text-only rows (001 / 002 / 006 / 014 / 018 / 019) when new pieces land.

## Files and tools
- **Per set, `sets/<set>/_data/`:**
  - `hand_encodings.py` (OWN dict = my hand rows).
  - `import_super.py` (my edited copy).
  - `make_specs.py`, `fix_texts.py`, `fetch_images.py`, `make_sp.py`.
  - `super_hand.json`, `super_rows.json`.
  - `audit_verdicts.json`.
  - `show_rows.py CODE#k` (decodes retail rows).
- **Shared tools:**
  - `tools/mod_pipeline/run_set.py`, `time_leap.py`, `g_grants.py` (the Legion heart-pick row is added at build).
  - `new_g_set.py` (G guardians get no Stride row).
  - `tools/donor_modtool/abilities.py` (row format, 5 steps).
  - `tools/capped.py`.
- **Test name-part headers:** `output/test_mods/_test_name_part_mod_jp.h` (Giraffa) and `_test_name_part_not.h` (Honorary Professor).
- **Checker audit records:** `output/vgsim/<set>_vgsim/audit/*.md`.
- **Scratchpad helpers** (session-local; recreate them if they are gone):
  - `H:\claude\claude\f8bf8e44a78c3aa1\f955c084-e38b-4f4f-aecb-cfcbc61b63ad\scratchpad\draft_verdicts.py`
    - Run it from the set's `_data` with the audit dir as its argument. It writes `audit_verdicts.draft.json` and lists REVIEW rows.
    - Give every REVIEW row a reason, then write `audit_verdicts.json` and delete the draft.
  - `...\scratchpad\dump_flagged.py`
- **Notes:** `notes/sets/g_keywords_basics.md` (Success, Rescue).
- **Terminals:** none left running.

## Exact next steps
1. Build G-TCB02 0.1.3 (the 058 duration fix):
   - First check `team_plan_20261119.md` for the current lock ORDER.
   - When it is your turn and heavy.lock is free, take the lock and run the build command with `g_tcb02_the_genius_strategy 0.1.3`.
   - Confirm check_refs OK and exe checks 0, then release your lock.
   - Message c2-checker: "vintage_g_tcb02 0.1.3 built: only 058 #0 step 2 duration 4".
   - Update board row 46.
2. When c2-engine delivers B12 / B13 / item 15 / item 8 / the blazing and bind events / the 914 answer:
   - Encode the affected rows in that set's `hand_encodings.py`.
   - Bump the minor version, build in the lock slot, and send it to the checker.
   - Rewrite that set's verdicts from the new records.
3. Keep `c2-sets-b_20261119.md` and the board rows current.
