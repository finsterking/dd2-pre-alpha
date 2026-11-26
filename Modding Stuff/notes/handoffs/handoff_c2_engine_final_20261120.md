# Final handoff: C2 engine (c2-engine / c2-engine-2) -> the C3 (G 2017) engine session, 2026-11-20

The C2 engine work is finished; the queue is empty. Everything below was checked by the tools: engine self tests and vgsim tests.
**None of the G test pieces has been seen in game.** Nothing was installed or committed by this session.
Earlier detail: `handoffs/handoff_c2_engine_20261119.md` (rules, the 2026-11-19 pieces, files). Every number claim, with exe
addresses and shortcuts, is in `notes/sets/g_era_engine_backlog.md` (the C2 entries are at its end). Keyword mapping, including how
Charge, Engorge, Afterimage, Success and Rescue are built: `notes/sets/g_keywords_basics.md`.

## Role and rules (unchanged, binding)
- One session alone edits the G test engine (`Modding Stuff/output/engines/engine_g_test`) and vgsim `tools/vgsim/interp.py` /
  `engine.py` for new codes. All G code goes behind `#ifdef DD2_G_TEST`, so the plain build stays unchanged.
- Never launch the game. Never touch `E:\...\VGDD2` or `H:`. Install or commit nothing without the user's OK.
- Test set builds go to `output/test_mods` only.
- Run Python only via `tools/capped.py --mb N -- python -E -X utf8 ...`. Never use `python3` in Bash. Call `cmd.exe` by its full path.
- One heavy job at a time, under `heavy.lock`. Run jobs in visible Terminal tabs.
- Mirror every engine piece in vgsim the same turn, with a test tagged `@ti.covers((kind, code))` and an entry in a description
  table (plus an `EVENTS` name for an event). The suite's Coverage test fails without them; it only passes in a FULL suite run.
- Watch line endings when you edit with a script: `interp.py` and `engine.py` are CRLF. Read and write with `newline=""`.
  A text-mode Python read followed by `newline=""` on write converted `interp.py` to LF once; it was restored.

## Build and self test
- Build from a Terminal tab (run_in_terminal cannot take variables):
  `powershell -NoProfile -ExecutionPolicy Bypass -File 'I:\Dear Days 2 Modded\Modding Stuff\output\engines\engine_g_test\build_g_test.ps1'`
  The script:
  - sets `$env:CL='/DDD2_G_TEST'`, runs `build.bat` and resets `$env:CL`;
  - runs `build\selftest.exe <dll> 'I:\Dear Days 2 Modded\VGDD2.exe' build\selftest.log`;
  - prints the last FAIL / failed / E22 lines. Expect `self test: 0 failed`.
- **Stale-DLL guard:** the script compares `dinput8.dll`'s LastWriteTimeUtc before and after the build. If the DLL was not
  rebuilt (a compile error), it prints `BUILD FAILED ... self test NOT run` and exits 1. Once, a missing forward declaration
  (C2371) left the old DLL in place, and the self test passed on it.
- A new gc1.c function called from `vgdd2_engine.c` (eff_hook, dispatch) needs a forward declaration there, next to
  `gc1_blaze_note` (around line 1141). Otherwise MSVC assumes it returns `int` and fails with C2371.
- Focused vgsim tests: `cd "Modding Stuff/tools" && python -E -X utf8 capped.py --mb 3000 -- python -E -X utf8 -m unittest vgsim.tests.<module>`.
  The full suite belongs to the checker.
- Exe RE: `authors_repo/VGDD2-Fan-Mod/re/vgre.py --exe "I:/Dear Days 2 Modded/VGDD2.exe"`, with the commands `func`, `callers`,
  `xrefs`, `switch --by-case`, `bytes`, `find`, `names`, `strings --all` and `owner`.
  - Status enum names: `strings "^eAdditionalKind_" --all`. Line N of the output is kind N-1 (CannotChoice = 8, checked).
  - `hook()` copies the stolen bytes verbatim, so never steal a relative jump or call. Use `mid_hook` at a clean site
    (`r->resume` = the address to continue at) or replace the whole function.

## Every C2 piece and where it lives (G test engine; vgsim mirrors in interp.py / engine.py)
| Code | What | File |
|---|---|---|
| numbers 951 / 952 / 953 / 954 | face-up G zone with this card's name / your cards this resolution retired / your bind zone count / all face-up G zone cards | gc1.c |
| conditions 1076 (heart name in damage), 1078 (Engorge count), 1081 (opponent did not ride last turn), 1082 (all retired this resolution), 1083 (action 947's per-turn sum), 1084 (this ability put N cards into the damage zone; store kind 950, mid hook 0x14033332c) | | gc1.c (dispatch range 1071-1084 in vgdd2_engine.c) |
| actions 915 (regarded as the chosen card), 916 (LB5 as LB4), 918 (stat per card in a zone; also in a CONT), 919 (Engorge count + event 915), 944 (power + chosen card's original power), 946 (into the G zone face up, Unstride redirect + GB count hooks), 947 (power per soul), 949 (becomes successful -> events 947-949), 950 (power per card this resolution retired) | | gc1.c |
| action 945 / status 590 | all of a player's trigger effects nullified (CONT) | gc1.c + eb09.c |
| **action 951 / status 591** | Chronofang G-BT07/010: Stride-cost discards count grade +3 and are bound face up (wrap of the Stride weight 0x140317000; pay-kind 0x1A row of the executor table 0x14080b540 -> FightActBind kind 9) | gc1.c (end) |
| **action 952** | Pichan G-BT08/104: this unit's column loses Resist this turn (mid hook 0x140117dac in the "cannot be chosen" test) | gc1.c (end) |
| **action 953** | Hyakko G-BT07/104: the vanguard's next CB4+ / SB6+ ability costs [0] (wrap of cost_request_build 0x1402dbad0; used up in eff_hook) | gc1.c (end) |
| action 914 + filter 915 | Time Leap remembers select 0; placed on RC by that time leap | tleap.c |
| action 948 | the chosen card is the G unit's heart (Stride onto Legion) | gunits.c (also LIVE 10.6.200) |
| events 914 (Afterimage: a card from bind into the opponent's hand), 915 (becomes engorged), 941 (82 re-fired), 944 / 945 / 950 (Rescue: damage / deck -> drop, PutDrop mid hook 0x140333c91), 946 (RG power crosses N), 947 / 948 / 949 (successful / charging), 951 (vanguard becomes blazing, from eff_hook action 18), 952 (any card bound, both players), 953 (opponent's RG retired by an effect, 177 re-fired) | | gc1.c |
| filters 904 (grade relative to the chosen card), 913 (NOT chosen in select N), 914 (put into drop by a Rescue row this turn) | | gc1.c |
| zone lows 0xE4 (Dark Device), 0xE5-0xE7, 0xEE / 0xEF (the chosen card's grade -1 / -2, owner-keyed for the opponent's Time Leap), 0xF7 (each chosen name) | | gc1.c (dispatch next to 0xE5 in vgdd2_engine.c) |
| E22 Sebreeze | second kind-8 Stride row: hooks 0x140166c10 (whole) + 0x140115710 (return addresses 0x1400dde43 / 0x1401289b8) | gunits.c |
Not used by any built row (per the tester-pack scan): filter 910, condition 1073.
Installs from the end of gc1.c: `install_gc1` (Unstride + GB count, and `install_gc1_rescue` = PutDrop 944/945 + PutDamage 1084),
`install_gc1_lower` (the 952 bind listener; 951 / 953 ride eff_hook / gc1_event) and `install_gc1_cost_pieces` (weight, cost
request, Resist mid hook, pay-table row). All of them are always installed in a DD2_G_TEST build; no install looks at which rows exist.

## Open backlog
- INFERRED and never confirmed in the exe:
  - the cost pieces: an emptied cost request pays nothing; the "can Stride" total reaches the weight hook;
  - filter 915 is read at event-match time;
  - deck high 5 honours the player switch for 0xEE / 0xEF;
  - action 330; the event 139 gate; Resist (status 8) only blocks the opponent's selects.
- Shortcuts that are written down:
  - Chronofang's "may" is always taken;
  - a Sebreeze cost-3 discard is not bound;
  - Pichan ignores any status 8;
  - Hyakko's "choose one" = the first ability used;
  - 951 is matched by keyword 54;
  - 953 counts retires only;
  - 946 ignores CONT power changes.
- Checker, 2026-11-20 09:13, checked by the tools on B's real BT07 0.1.9 rows (`bt07_cost_probe.py`): Chronofang passes (GB2 Stride
  with one grade 0 card, the discard bound face up, no event 187; at GB1 the cost can't be paid). Hyakko passes (Grandgardy 073 #1
  used once at [0] with an empty damage zone, not offered again, so the vgsim use-up works on a real row; my unit tests still
  cover only `hyakko_free` and `_playable`). Full suite: 775 OK, 8 skipped. Pichan passes on A's real BT08 0.1.8 row
  (`pichan_probe.py`: from FL its column's FR Resist unit becomes choosable, FL stays unchoosable, neither next turn, no ACT at GB0;
  5700 fights / 0 crashes). All three cost pieces (951 / 952 / 953) are verified on real rows in vgsim, not in game.
- Left text-only (answered, no engine piece planned): see the builder handoffs (`handoff_c2_sets_a/b_20261119.md`).
- engine_g_test vs mainline: on any resync KEEP both sides. engine_g_test carries all the G dispatch lines above, the
  dzbt11_e4.c 918 per-x line and gunits.c E22. Mainline has 10.6.200 (gunits.c 948, dl_active_mate), which engine_g_test also has.
- Waiting on the user: H: Tester Pack, live 10.6.200 into the loader, PR upstream.

## What C3 needs from the engine first
1. **Engorge (Tachikaze, G-BT10):** already built and run on G-TCB01 cards (2026-11-17).
   - How it is built: the Super's state action 916 becomes action 88, which grants marker row keyword 201 until end of turn.
     gc1.c action 919 counts the retires and fires event 915. Condition 1078 = that count. Condition 7 + filter 8 = 201 means
     "is engorged".
   - C3 work: run it on the real G-BT10 rows and check the importer STATES pass maps every 916 / 809 / 806 shape. G-BT10/077
     is still flagged (name part 741 Hyakki missing).
2. **Afterimage (Nubatama, G-BT12):** event 914 is built (gc1.c, hist_append_hook: a card now in hand whose previous position was
   bind fires 914 to its owner's opponent). Importer EV2FA 20 -> 914 is in every copy. Not yet run on a real G-BT12 set, so run it
   there first, with a vgsim fight.
3. **Ultimate Stride / Zeroth Dragons (G-BT13):** NOTHING built or mapped yet. Map it from the card text and the Super rows
   first (their condition / action numbers are flagged by import_super.py). Likely building blocks:
   - a gated Stride: a kind-8 row with step-0 conditions, as E22 does with gunits.c's 0x140166c10 / 0x140115710 hooks and the
     Stride list filter;
   - once-per-fight bookkeeping (a fight-reset table like `gc1_fight_reset`);
   - any Zeroth "cost becomes" / Stride-cost changes, which can reuse the cost-piece hooks: the Stride weight 0x140317000,
     cost_request_build 0x1402dbad0 and the pay-kind table 0x14080b540.
   Do the RE before claiming numbers. Free numbers: actions from 954, statuses from 592, events from 954, conditions from 1085.
   Recheck every new number against vgdd2_engine.c's dispatch, status_of_effect and vgsim's interp tables, because the Super's
   numbers clash with ours (their 907 / 925 are our bt17 / Buddyfight actions).
