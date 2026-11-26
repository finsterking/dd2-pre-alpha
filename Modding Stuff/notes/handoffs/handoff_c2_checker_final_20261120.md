# Handoff: C2 checker -> C3 checker (G 2017 sets), 2026-11-20

Written by c2-checker-2 (took over from c2-checker, whose handoff is handoff_c2_checker_20261119.md: read it too for older
checker edits). Role: the checker in a team of builders + an engine session. The checker runs EVERY heavy job (vgsim pass,
G-test line audit, fights, full suite) one at a time under heavy.lock, in a visible Terminal tab, and reports findings to the
builders. It owns vgsim's CHECKERS: tools/vgsim/scenario.py, force.py, describe.py, coverage.py, hunt.py (deck generator),
players.py (AI used in fights). The engine session owns tools/vgsim/engine.py + interp.py: message it before touching those.

## Hard rules (user + memory)
- Never launch the game; never touch E:\...\VGDD2, H: or I:\Dear Days 2 Author.
- Install / commit nothing without the user's OK. Test mods only in Modding Stuff/output/test_mods.
- Python only via tools/capped.py (`--mb 5000` heavy, `--mb 3000` probes, run_set `-j 4`); one heavy job at a time.
- No python3 in Bash: use `python -E -X utf8`. Every build / fight / suite / audit in a visible Terminal tab, linked in the reply.
- vgsim-only rules don't count as done (tests must model the real game). Say "checked by the tools".

## Lock rules (heavy.lock)
- File: heavy.lock in the team's shared notes folder (C2 path:
  C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\heavy.lock;
  the C3 team gets a new folder: change `$lock` in the three .ps1 scripts below).
- Exists and younger than 30 min -> wait. Otherwise write "<name> <job> <time>", run, delete it in `finally`.
- Only delete the lock you wrote: a builder's command once ended with Remove-Item heavy.lock and deleted the checker's lock
  (restored by hand). Run a "...; Remove-Item heavy.lock" command only after the check said "free".
- queue.ps1 leaves only 1-2 s between sets, so builders miss the gap. To give a builder a slot or reprioritise: stop the queue
  tab while it waits for the lock (or between sets) and start it again with a new job file.

## Check workflow + commands (scripts in Modding Stuff/output/c2_checker/scripts/; copy to a c3_checker folder)
1. Builder messages "built <SET> <ver>" (mod in output/test_mods/<mod id>/, mod.json version).
2. Add a line to a new job file `jobsN.txt`: `<set folder>|<mods csv>` where mods = the set's `sets/<set>/_data/run_set.json`
   "with" list + its own mod id (copy an older jobs file line, e.g. jobs16.txt). `AUDIT:<set>|<mods>` = audit only; `SUITE` = suite.
3. Run in a visible tab: `& '<...>\scripts\queue.ps1' -JobFile '<...>\scripts\jobsN.txt'`
   Per set: prints mod version, check_name_parts.py (own log), then check_set.ps1 -From vgsim_coverage =
   `run_set.py SET - --only vgsim --no-legion -j 4` (vgsim_coverage, vgsim_checks = scenario + negatives + row checks, fights,
   hunt_report) and then `VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=<mods> sets/<set>/_data/audit_lines.py`.
   Logs: output/c2_checker/<set>_{vgsim,audit,name_parts}_<time>.log.
4. Read: run_set prints per step "N findings (x new, y as last run, z gone)" and the new ones. Fights: 0 crashes, unknown codes
   none. Coverage rows N/N. Negatives 0 failed. Never-completed AUTO/ACT list: compare with the last run.
5. Dig into new findings with the probes (below), then message the builder with: card code + ability index, what vgsim did, why
   (as the game would), and the fix shape. Append a row to the recheck table and a status line to the checker's team note.
6. Full suite: `suite.ps1` (log UTF-16: `iconv -f utf-16 suite_<time>.log | tail`). Run it after any change to vgsim checkers /
   players / hunt, or when the engine session says so. A new engine code without `@ti.covers` fails
   Coverage.test_every_implemented_code_has_a_test -> ask the engine session for the tag + test.

Counters / records: output/vgsim/<set>_vgsim/hunt/*.json `["probe"]["c"]["<card id>#<idx>"]` (triggered / started / completed /
"cancelled (condition false)" / "of those: step-0 cost unpayable" / "step N skipped ..."); runs/<time>/*.log; audit/*.md.

Probes (from Modding Stuff/tools, env `VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=<mods> USERPROFILE='C:\Users\finst'`, under
`capped.py --mb 3000`): rows.py CODE... (rows + spec texts), probe2.py [-s] CODE#i (force / scenario run log), neg.py CODE#i
(negatives), condspy.py CODE#i N (per-condition true/false counts over N hunt fights), callcount.py, deckhas.py (does the
hunt deck hold a card), crashes.py <set_vgsim dir>, okcheck.py (verdict "ok" rows with no evidence). Card-specific probes
(sebreeze / tabby / tleap / pegasus / doskin / cc_probe.py) show the pattern: `g = ti.game((cdb.VINTAGE,287,287))`, place cards,
push `ip.Frame(ab, owner, holder, cid, "probe")` on g.frames, optionally override ip.conditions_ok for that card, `ti.settle(g)`,
read g.log_lines. A plain g.move fires no placed events: call g._rc_placed_events(u, i, pos, origin). Cards are in db["cards"].

## Suite baseline
2026-11-20 09:13: 775 tests OK (8 skipped), 209 s (03:29 was 772). Anything less = a regression to explain before checking sets.

## vgsim checker + AI changes made during C2 (tests in tools/vgsim/tests/test_force_gguard_20261119.py unless noted)
- players.py CuriousPlayer._main: once per card per fight, an untried grade 0 unit with abilities (trigger units too, not
  sentinels) is called to an empty RC when greedy would end main. Greedy kept them as shields, so their RC rows never ran
  (G-BT05/067, /103, G-TD08/019). Test CuriousCallsGradeZero. Shifted every set's fight baseline.
- hunt.py deck generator: 4 Heal triggers first (G guardian Heal cost); G zone spare slots first give a 2nd copy to G units
  whose cost names their own card (G-CB03/Re:01 Olyvia went 0/917 -> 10/10); test SelfNameCostGUnitCopies.
  Probe.finished keeps the label "cancelled (condition false)" (6 readers: bugreport.py, force.py, scenario.py) and adds the
  sub-counter "of those: step-0 cost unpayable" (interp.run cancels the AUTO when step-0 cost can't be paid).
- scenario.py: later_part cuts a following "If ..." sentence (not "If you do") from the end-of-turn part (G-BT08/018 Maja;
  test LaterPartBranch). Negatives: a trigger-filter-915 row (placed by Time Leap) is checked as "a plain call does not trigger
  it" instead of "the printed event triggers it" (test TimeLeapControlSkipped). Earlier (c2-checker): G guardian calls by own
  311 row, _place_run on the row's own circle, bind-zone sources, hidden CONT expects nothing, Counter Blast counted from the
  "pays CB" log.
- coverage.py labels: keyword 51 Rush marker, 52 Bloom, 53 Blaze, 54 blazing marker, 55 Darkness, 56 Rescue, 57 Brave,
  58 Burst, 64 Thunderstrike, 66 Success, 67 Dark Device, 68 Shadowstitch, 69 Revelation, 203 successful marker.
- force.py / describe.py (c2-checker): G guardians stay face down in the G zone; forced 311 / 6 / 283 / 610 paths; Ritual,
  bind-zone counts; action 299 = call; [G Guardian] reminder stripped.

## Engine facts learned in C2 (useful when judging findings)
- Delayed rows (65 / 25 on another card) run on the STATUS-HOLDING card; if the holder moves (G guardian back to the G zone),
  the row is dropped -> hold it on the called rear-guard (G-BT08 Maja fix).
- Counter Charge = select zone 0x70003 number 65537, then action 6 on 0x1b0000, alone in its own (last) step. "action 6
  target 1" with no select flips nothing (12 G-BT07 rows, fixed 0.1.7/0.1.8). Super-imported rows may carry the bad shape.
- Trigger filters on one row are ANDed. Filter 915 = placed by the resolving Time Leap (g.tleap_src). Event 951 (vanguard
  becomes blazing) once per turn (blaze_turn); 952 any card bound; 953 opponent's RG to drop by effect. Action 950 = power per
  card retired this resolution. Condition 1084 + store 950 = "a card was put into damage". Zone lows 0xEE/0xEF = opponent's
  chosen grade -1/-2; 0xF7 = chosen name. Each claimed number is listed in notes/sets/g_era_engine_backlog.md.
- Many "never completed in fights" rows are rare gates that behave like the game (Duo VG only via G-FC01/021, Chronofang name on
  VG, soul >= 10): the builder marks them "ok (unverified: rare condition)" after a probe shows the row works.

## C2 final state (all checked by the tools, 0 crashes; table: output/c2_checker/recheck_20261119_night.md)
| set | last checked | fights | coverage | never completed |
|---|---|---|---|---|
| G-FC03 | 0.1.4 | 7500 | 153/153 | 3 |
| G-CB03 | 0.1.3 | 3000 | 167/167 | 12 |
| G-BT08 | 0.1.8 | 5700 | 324/324 | 9 |
| G-BT09 / G-TD10 | 0.1.3 / 0.1.0 | 5400 / 900 | final | 16 / 0 |
| G-BT07 | 0.1.9 | 6000 | 300/300 | 17 |
| G-TCB02 | 0.1.4 | 3300 | 216/216 | 8 |
| G-CB04 / G-TD09 | 0.1.4 / 0.1.1 | 3000 / 900 | 118/118 | 31 / 0 |
Earlier G sets rechecked with C2's vgsim: BT05, FC02, TCB01, BT06, TD08, SD01, SD02, LD02 (all clean).

## Known gaps / open
- DONE 09:40: G-BT07 0.1.9 checked (bt07_cost_probe.py: Chronofang 951 + Hyakko 953 work on the real rows; Hyakko
  never used by the fight AI = unverified in fights). The G release session's 6 rebuilt sets (CB01, BT04, CMB01, CB02,
  TCB01, BT06; Legion heart rows) checked clean. G-BT08 0.1.8 (Pichan 952 + Darkness 55 markers) checked 10:05:
  pichan_probe.py OK; Glanzend 007 #0 completes 88/337. ALL C2 builds checked; nothing pending. Old note: G-BT07 0.1.9 (Chronofang 010 #0 + Hyakko 104 engine pieces, user approved; c2-engine-2 row
  shapes) and G-BT08 with 104 Pichan lose-Resist. Neither built yet (test_mods: BT07 0.1.8, BT08 0.1.6). Check them with the
  workflow above (folders g_bt07_glorious_bravery_of_radiant_sword / g_bt08_absolute_judgment, mods lines in jobs15/16.txt) and
  probe the new rows directly; then the suite.
- 07:45 update: G-CB03 0.1.3 + G-BT08 0.1.7 (Counter Charge retail shape) CHECKED clean (cc_probe2.py: costs payable,
  whole log). Open for A: BT08 Darkness rows lack header keyword 55 on 002/007/017/035/075/S05 (Glanzend 007 #0 cost finds
  only 034). Engine-2 actions 951 Chronofang / 952 Pichan / 953 Hyakko: check (1) GB2 Stride with a grade 0 hand card ->
  bind face up, no event 187; (2) Pichan same-column Resist chosen this turn only; (3) after Hyakko, a CB4+SB6 VC ability
  once with empty damage / soul. Full suite rerun owed for engine-2's edits.
- (fixed 08:2x) vgsim carddb.load_db broke at 07:42 (make_tester_addon.py SETS got a starred `*([] if not TRISTEN else [...])` entry that
  check_name_parts.addon_sets can't ast.literal_eval). G release session told. Check that load_db works before any run.
- Remaining fight noise (rare gates, no action): BT08 014 #0 / S29 #1, CB03 S01 #1, BT07 089 #0 (soul >= 10), CB04 035 #0.
- G-CB04 013 / S16 Tabby: cancelled in fights (hunt VG is Bind Time Dragon, no "Chronofang" in name), probe OK -> unverified.
- G-BT07 INEXACT left: 039 #0/#1 no per-name cap; 058 GC half.
- FYI from builder A: G-FC01/021 spec name reads "PR?ISM-Duo" (not PR♥ISM): FC01's owner should check.
- engine_g_test/vgdd2_engine.c carries G-test dispatch lines mainline lacks (951-953, 947, 950, 1082-1084, 915, 0xEE/0xEF):
  keep them on any resync.
- C3 starts: copy the scripts, point `$lock` at the new team folder, run the suite first (expect >= 772 OK), and read the new
  sets' run_set.json "with" lists for the mods lines (C3 sets need all C2 mods in "with").
- Probes added 2026-11-20: cc_probe2.py (CC rows, costs payable, whole log), bt07_cost_probe.py (Stride / ACT cost pieces).
- pichan_probe.py: Resist (D-BT01/034) vs a real 0x3000e select; note select_cands needs a real zone (0x30002 chose nothing).
