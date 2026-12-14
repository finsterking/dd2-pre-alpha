# Handoff: vgsim lead (2026-12-02, from session ea745e90 / local_41cee2f4 at status red)

You are the vgsim lead of the 2026-12-01 reset team. User (Tristen) goal: "vgsim mirrors everything, like playing the real game
without it open", and (2026-12-02) "keep working, make sure as many bugs are caught as possible". Team:
- commander local_d0f49b41-903a-46e0-8a43-ec1b9ecd9de2 (started this team; questions go to it, not the user, during team work)
- card-fixer-2 local_146d3be0-e733-406d-8111-aa42c6e3500f (only engine / card-row writer; the first card fixer session is gone)
- migration lead local_acef5326-9191-40b8-93d4-1ac35ff9824b; deck-trainer local_e0469a5d-120e-4e70-afd8-a8337b0ebcd6
You own tools/vgsim/** only.

## Standing rules
Never launch the game. Heavy runs: `python -E -X utf8 lane.py run heavy|light --who vgsim-lead -- ...` (RAM cap); in Bash always
`python -E -X utf8`, never python3; no Japanese in PowerShell args; commit nothing; nothing outward; deletes only to the Recycle Bin
on the user's yes; credit "Tristen"; keep the user's email private. Card-fixer / engine work is theirs: send findings, do not edit
sets/ or engine/. Long runs in the background; a full oracle pass takes 3-5 min, the full suite ~5 min (heavy lane).

## Shared notes (read first)
C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d\
- phase1_status.md = the morning summary (keep current; per-bug table, guards, commands)
- phase2_oracle_status.md = replay oracle history + every finding (updates 2026-12-02 morning / ~12:45)
- text_numbers_findings_20261202.md = 116 text-vs-row findings (sent to card-fixer-2)
- bug_*_exe_verdict.md, vgsim_replay_rng_gv_20261201.md (RNG + GV format), overlay_and_guard_20261201.md

## Commands (Modding Stuff/tools)
    VGSIM_POOL=author VGSIM_G_TEST=1 python -E -X utf8 lane.py run light --who vgsim-lead -- python -E -X utf8 -m vgsim.oracle_replay --all "C:/Users/finst/Saved Games/VGDD2/Replays"
    ... -m unittest vgsim.tests.test_user_bugs_20261201 vgsim.tests.test_name_part_guard_20261201 vgsim.tests.test_grant_shape_20261202 vgsim.tests.test_race_guard_20261202 vgsim.tests.test_text_numbers_guard_20261202
    full suite (plain pool): python -E -X utf8 lane.py run heavy --who vgsim-lead -- python -E -X utf8 -W ignore -m unittest discover -s vgsim/tests -t .
Built sets before install: VGSIM_EXTRA_MODS="vintage_g_bt07,..." (overlay as the add-on ships them); a pack engine: VGSIM_ENGINE_DLL.
Debug a replay: oracle_replay.replay(path, upto=N) returns the game before decision N (scratchpad scripts or_dbg3.py / bug3.py are
in the old session's scratchpad H:\claude\claude\f8bf8e44a78c3aa1\ea745e90-8825-47b8-b62a-19748772ac27\scratchpad, may be gone).
RE: authors_repo/VGDD2-Fan-Mod/re/vgre.py func|dis|callers|switch ADDR --exe "I:/Dear Days 2 Author/VGDD2.exe"; names.txt.

## State (2026-12-02 ~17:00)
I: = 1.8.39-T (vt101, installed 2026-12-02 02:27). 2026-12-01 recordings ran on vt99 (backup I:\Dear Days 2 Author\
dinput8.vt99_draw_only.bak.dll): oracle OLD_ENGINE uses it automatically; OLD_PACK_DEAD declines Spearhead Unicorn's granted AUTO
(bug 4) for older recordings. Card rows still come from today's I: (no 1.8.38-T archive copy).
Full suite: 1073 tests, the same 6 old failures (4 x test_engine_parity old build folders, test_interp Coverage, test_fc02_new Ciao).
Author-mode only known failure: test_g_gaps_bt14 test_035_muspell_three (option select needs an installed choice row).
Bug tests: 13 green on I: (1.8.39-T). Bugs 3 (no soul, not a card bug) and 8 (engine gave +0; card fixer's trace decides) answered.

Oracle (6 of 21 to the end): 062504, 071216, 074907, 090037 (191), 160411, 172709. First differences:
- 092501 #47 (turn / hand), 093458 #55 (game main, vgsim ab_select), 094710 #38 (req 17 card left unused), 102152 #82 (= bug 8)
- 104543 #31 request 27 (numbered choice) at vgsim's G assist: unmapped
- 125541 Story fight (kind 3): not handled (hands 0)
- Standard (reg 1) fights: 142441 #12, 152204 #13, 160452 #15, 161532 #13, 164137 #9, 171055 #15, 172947 #19
- 20261202-142903 #25 (today, vintage), 20261202-165019 (locked while the user played: rerun)
NEXT (was in progress): the waiting-AUTO ORDER at a Standard ride. 164137 #7-#9: the game's list had the Energy Generator LAST
(index 3 of 4) and Pypis=Mulchie's "rode upon" (event 5) before Tiglatt's "placed" (event 4); index 2 at #8 = Tiglatt (its cost
#9 = reveal a grade-3 "Liael" from the ride deck = record 50). vgsim: EG standby appended at the ride before fire(246)/fire(4), and
event 5 fired after event 4 -> different list order. When no .vgx A line names the started ability, respond() falls back to the
index -> wrong pick. Fix: queue the EG entry after the ride's other events (engine ride code near "Energy Generator: When you
ride") and check the exe's event order for 5 vs 4 before reordering.

## What changed in tools/vgsim tonight (all uncommitted; comments in code cite the exe address / replay)
engine.py: Lord (interp lo 0x95: holder clan = last entry, unit clan list incl. 382 extra clans; extra_clans reads the first CONT
pass inside the CONT pass, 2nd pass when "clan" flags exist); G guard by pick (Game.gguard_pick = human players; "gguard" guard
move; 311 with only the picked row open; CPU keeps the 311 offer); waiting-AUTO live check includes step-0 cost payability;
hand-written abilities may carry .live (Biscotti gc_or_ride_discard_draw: CB1 or EB3 payable); in oracle mode (ask_single) the
full list is shown when exactly one entry is live (171055 #8); Stride cost declined -> back to the Stride select (cap 10/turn);
action 18 grant of an AUTO row = dead (CONT path + interp effect path; exe action_status_table 0x140802920: 18 -> status 11
AppendContAbility, 88 -> 47); Energy Generator "when you ride" = a hand-written waiting AUTO (hardcoded.ENERGY_GENERATOR_ENTER,
pl.eg_waiting).
oracle_replay.py: G deck record base n+2; Standard decks (flat_ride +0x10+0xf0, starter = ride grade 0, records deck then ride);
request 6 (ride deck cost) merged into request 5; request 16 mapped by the .vgx A line (started ability), EG picks skipped;
read-ahead cost cards (forced_pay / forced_used); cost options answered by cards (_option_of); later-step selects wait; empty
ride answer; "no guard" + select again = G zone opened; draw-trigger hand shim; OLD_ENGINE / OLD_PACK_DEAD; --all per-file crash.
exe_fightrand.py: flat_ride, REQ 6. hardcoded.py: ENERGY_GENERATOR_ENTER, _alt_cost_live.
New tests: test_grant_shape_20261202 (9 rows: 7 fixed by card fixer in rebuilds; MB/069 + PR/0583 in pr06 sent to the commander),
test_race_guard_20261202 (I: 164 findings = the card fixer's race audit; their rebuilt sets clean; races 127-133 via add-on
G_RACES), test_text_numbers_guard_20261202 (side agent; 116 findings on I:). Tests adjusted: test_user_bugs bug 2 race 127,
test_g_gaps_bt14 swaps the rows' ZTB race, test_g_bt07_lower blaze mock events=().

## Open ideas to catch more bugs (user asked: as many as possible)
- Finish the oracle stops above (each stop = a vgsim gap or a real game bug).
- More guards: choice rows for every option select of ours (exists implicitly), Soul Charge / Counter Charge amounts in the text
  guard, official Q&A -> tests (user example G-CB04/003 Gear Groovy), pre-install gate running all guards with the overlay.
- When card-fixer-2's rebuilds finish: rerun all guards with VGSIM_EXTRA_MODS = every rebuilt set, report what is still red.
- Plain pool still on the frozen cache (migration lead asks to be told if it moves; not done, a project of its own).
