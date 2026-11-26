# Handoff: c2-checker (C2 G-era set checking + vgsim checkers), 2026-11-19 ~21:50

Role: the checker in the 4-session C2 team (builders c2-sets-a, c2-sets-b; c2-engine = G test engine + vgsim engine.py / interp.py).
I run every heavy job (vgsim pass, line audit, fights, suite) ONE AT A TIME under heavy.lock, in a visible Terminal tab, and
report findings to the builders. I own vgsim's CHECKERS: scenario.py, force.py, describe.py, coverage.py, hunt.py (deck
generator), the audit/hunt tools. c2-engine owns engine.py / interp.py (message it before touching those).

## Hard rules (user + memory)
Never launch the game; install / commit nothing without the user's OK; test mods only in Modding Stuff/output/test_mods;
never touch E:\...\VGDD2 or I:\Dear Days 2 Author; Python only via tools/capped.py (-j 4, --mb 5000 heavy / 3000 probes);
no python3 in Bash (use `python -E -X utf8`); every build/fight/suite/audit in a visible Terminal tab, linked in the reply;
vgsim-only rules don't count as done (tests must model the real game); say "checked by the tools".
Team notes folder: C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\
(team_plan_20261119.md = lock order + requests; c2-checker_20261119.md = my status table; heavy.lock = the lock file).

## Tools (durable copies: Modding Stuff/output/c2_checker/scripts/)
- suite.ps1: waits for heavy.lock, takes it, runs `python -X utf8 capped.py --mb 5000 -- python -E -X utf8 -m unittest
  discover -s vgsim/tests -t .` in Modding Stuff/tools, log output/c2_checker/suite_<time>.log (UTF-16: read with iconv -f utf-16).
- check_set.ps1 <set folder> <mods csv> [-From step] [-AuditOnly] [-NoAudit]: waits/takes the lock; run_set.py SET - --only
  vgsim --no-legion -j 4 under capped.py, then VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=<mods> sets/<set>/_data/audit_lines.py;
  logs output/c2_checker/<set>_{vgsim,audit}_<time>.log; removes the lock in `finally`.
- queue.ps1 -JobFile <file>: lines "set|mods" (prints mod.json version, name-part check, then check_set -From vgsim_coverage),
  "AUDIT:set|mods" (audit only), "SUITE". jobs6.txt = the pending recheck queue (below). Mods list = the set's
  _data/run_set.json "with" + its own mod id (built by a small python one-liner; see jobs6.txt).
- Probes (run from Modding Stuff/tools with VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=<mod> USERPROFILE=C:\Users\finst, under capped.py
  --mb 3000): rows.py CODE... (dump rows + spec texts), probe2.py [-s] CODE#i... (force.run_one / scenario.run_one log),
  neg.py CODE#i (scenario.negatives), crashes.py <set_vgsim dir> (group hunt crashes), okcheck.py (verdict "ok" rows with no
  effect in the audit; second pass = never completed in fights; run from Modding Stuff).
- Fight counters: output/vgsim/<set>_vgsim/hunt/*.json probe.c["<card id>#<idx>"]. Results: runs/<time>/{vgsim_checks,
  vgsim_coverage,hunt_report}.log; audit records output/vgsim/<set>_vgsim/audit/*.md.
- Terminal tab used: "c2-checker: suite" (tab id c1). Scratchpad originals were in H:\claude\...\scratchpad (may be cleared).

## Suite baseline
21:37 suite = 756 tests OK (8 skipped). Afterwards c2-engine added interp.EVENTS[139] (one-line) and I added the scenario
Counter-Blast-log check (targeted tests test_bt13 / test_g_bt02_fixes / test_force_gguard_20261119 / test_gadriel: 20 OK).
Rerun the full suite first thing.

## Every C2 set: version checked + result (all 0 crashes at the versions below)
| set | checked | fights / crashes | never completed | negatives | verdicts (builder) |
|---|---|---|---|---|---|
| G-FC03 | 0.1.3 | 7500 / 0 | 3 | 0 | 148 ok (3 unverified) / 5 INEXACT |
| G-CB03 | 0.1.2 (audit; fights at 0.1.0) | 3000 / 0 | 11 | 0 | 152 ok / 15 INEXACT |
| G-BT08 | 0.1.3 (0.1.4 NOT yet checked) | 5700 / 0 | 9 | 0 | 283 ok (20 unverified) / 35 INEXACT |
| G-BT09 | 0.1.3 | 5400 / 0 | 16 | 0 | 250 ok / 31 INEXACT (final) |
| G-TD10 | 0.1.0 | 900 / 0 | 0 | 0 | 23 / 0 |
| G-BT07 | 0.1.3 | 5700 / 0 | 17 | 0 | 286 / 11 |
| G-TCB02 | 0.1.2 (0.1.3 to build) | 3300 / 0 | 8 | 0 | 192 / 19 |
| G-CB04 | 0.1.2 | 3000 / 0 | 30 | 0 | 102 / 17 |
| G-TD09 | 0.1.1 | 900 / 0 | 0 | 0 | 22 / 1 |
Board (notes/sets/g_era_status.md rows 40-48): the builders keep their own rows up to date; counts match.

## Open per builder
- c2-sets-a: BT08 0.1.4 BUILT 21:44 (018 #1 Maja + S10: action 65 -> 0x210000, was 0x230000 = G unit "this card", lost in
  game per G-BT02/033). CHECK IT: Maja is a G guardian that returns to the G zone at end of battle, so the delayed row's holder
  (0x21 = Maja) MOVES before end of turn -> vgsim/exe drop the row ("delayed row held by a card that moved since"). If that shows
  in the BT08 0.1.4 hunt counters for 22688#2 / 22790#2, tell A to use the fallback: hold it on the called rear-guard (65 on
  the call result 0x1f/0x6b and the row on 0x210000 — the exe runs a delayed row on the STATUS-HOLDING card, see below).
  BT08 0.1.4 run was started 21:45 and STOPPED partway (runs/20261119_214557 is partial): rerun it.
- c2-sets-b: TCB02 0.1.3 staged (058 #0 step 2 action 146 duration 5 -> 4); B builds when the lock is free, then check it.
  CB04 / TD09 / BT07 verdicts final.
- Both: verdicts use "ok (unverified: rare condition ...)" for rows with no evidence in the forced audit AND never completed in
  fights; keep that honest when spot-checking (okcheck.py).

## vgsim checker edits I made today (all with tests in tools/vgsim/tests/test_force_gguard_20261119.py unless noted)
- force.py: G guardians (card with a circle-22 row) stay face down in the G zone, never strided; event 311 forced = opponent's VC
  attacks yours; event 6 on a G guardian = the same path with its call row's Heal cost met; cost filter 17 (trigger type) puts a
  matching card in place; forerunner (5/330) = a real same-clan ride; 283/610/6 from hand = a real guard; Ritual N (keyword 22 /
  23 extra) = grade 1 cards in the drop + keyword 23's GB value counted; "N cards in a bind zone" (0x9000e/0x90001, compare >=)
  filled.
- scenario.py: _guard_with lets a G guardian be called by its own 311 row; _place_run calls to the row's own circle (15 = FL);
  "from your bind zone" (195/243/260) known; trigger filter 907 not used to pick the non-matching unit; kind-0 condition no
  "not set up" note; hidden CONT (empty spec text) expects nothing; the "printed AUTO but CONT" check skips empty-spec rows;
  Counter Blast also counted from the "<card>#<i> pays CB" log (Rescue heals the flipped card).
  NOTE: card_text itself must keep `_SPEC.get(..) or codebook` (an earlier change broke test_bt13 / test_g_bt02_fixes).
- describe.py: action 299 = call; [G Guardian] reminder stripped (test_describe.GGuardian).
- coverage.py: keywords 52 Bloom, 53 Blaze, 54 blazing marker, 55 Darkness, 56 Rescue, 57 Brave, 58 Burst, 64 Thunderstrike,
  66 Success, 67 Dark Device, 68 Shadowstitch, 69 Revelation, 203 successful marker labelled.
- hunt.py deck generator: 4 Heal triggers first (G guardian Heal cost was never payable). Shifts every set's fight baseline.

## c2-engine answers / state (all landed in vgsim)
G guardian gate (both VG grade 3+, <=3 face up) = engine.gguard_available; event 45 fired + named; delayed rows (65/25 on another
card) run on the STATUS-HOLDING card (exe-confirmed: ability_is_original 0x140118e30); zone 0x25 + low 0xE = opponent's attacked
units; action 330 (status 180, BC attacks VC, inferred); filter 33 (no description yet -> coverage lists it); filter 914 keyed
on card + turn (survives a call); event 139 fired + named; 0xE7 described; CONT action 146; Legion heart pick 948 (+ I:
Tester Pack 1.8.15 installed by c2-engine with the user's OK). End-of-battle AUTOs resolve before the battle reset (exe and vgsim).
Open with c2-engine: filter 33 description (cosmetic).

## Exact next steps
1. Rerun the suite (suite.ps1) in a visible tab; expect >= 756 OK.
2. Run the recheck queue: `& '...\output\c2_checker\scripts\queue.ps1' -JobFile '...\output\c2_checker\scripts\jobs6.txt'`
   = BT08 0.1.4, then the earlier C2 sets with today's vgsim (BT05, FC02, TCB01, BT06, TD08, SD01, SD02, LD02: vgsim half +
   audit records), then the suite (~90 min). Post it in team_plan first; pause between sets if a builder needs a build slot
   (TCB02 0.1.3 from B). Compare each earlier set's new run with its last run (run_set prints new / gone findings): report new
   crashes / negatives / never-completed rows to the owning session (earlier C2 sets: the coordinator / user).
3. BT08 0.1.4: check Maja 018 #1 / S10 hidden #2 as described above; tell A.
4. TCB02 0.1.3 when B builds it.
5. Write the short C2 summary into notes/sets/g_era_status.md (Log section): all 12 C2 products checked, 0 crashes, verdict
   counts, the vgsim checker changes above, open items. Update memory g-era-sets-run.md if the user wants.
