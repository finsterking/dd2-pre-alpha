# Final handoff: gfix-engine (G missing effects, 2026-11-21)

Team: gfix-engine (this), gfix-sets-a, gfix-sets-b, gfix-checker. List: `notes/sets/g_missing_effects_20261121.md` (171 cards, 176
ability rows). Full grouping: `gfix_engine_groups_20261121.md` in the team notes folder (side-session-notes/local_fc3a5f4e-...),
board `gfix_board.md` there. Nothing installed, nothing committed. Checked by the tools (vgsim + engine self test); nothing seen in game.

## What the list turned out to be
- 16 LB4-enabler rows already work by card id (bt17.c `g_bt17_lb_ids` + vgsim `LB4_ENABLERS_150/158`; the two G-TCB01 ids ship via
  `addon_gpieces.py`). The scan counted them as text only by design. Keios G-BT03/018 #1 = reminder text.
- The Super's flagged numbers, decoded from their rows (not their DLL):
  - their **909** = repeat hidden row `amount` once per (count of `target` / `amount2`; -1 = once per card, that card as reference);
  - their **905** = a later step's select count from a count (`amount` = step);
  - their 912 = our 918, 983 = our 944, 964 = our bt17.c 907, 924 = attack variants, 935 = "cannot" statuses, 938 = call deck top
    to GC, 979 = deck card onto VC as heart, 921 = lose ACTs, 922 = multi-zone costs.
  Builders port 909 / 905 by unrolling steps with native kind-5 counts or numbers 951 / 953 / 954 (no new piece).
- "Granted / scheduled row left out" = the action-88 grant step was cleared; builders restore it (mostly no engine work).

## Pieces built (G test engine `output/engines/engine_g_test`, all under DD2_G_TEST; vgsim mirror; add-on hunks)
| number | what | exe site | cards |
|---|---|---|---|
| event 954 | THIS card put into the damage zone (any cause) | PutDamageZone mid hook 0x14033332c (existing) | G-BT09/046 Machariel #0 |
| actions 955 / 956 -> statuses 592 / 593 | VC CONT on your player card: Stride-cost discards count grade +2 / +3, not bound | Chronofang's Stride-weight wrap 0x140317000 | G-BT09/024 Bahariya, G-LD01/003 Diablo (Blaster check NOT done) |
| event 955 | THIS card put into the G zone from VC (end-of-turn return) | gc1 Unstride state hook 0x1400f5e10: G unit ePosition 1 -> 18 | G-SD01/001 #3 |
| action 957 | turn the targets face down | game's card_set_face_down 0x1401196d0 | G-SD01/001 #3, G-BT09/104 Honoly #1 |
| events 958 / 959 | your card put into your soul, any cause / by a keyword-69 Revelation row | put_soul_events mid hook 0x140335682 (rdi = act, +0x14C / +0x158) | G-BT08/056, 057, 014 granted |
| event 960 | your opponent puts a card on GC during the battle THIS unit attacked | 428 re-fired to the other player in gc1_event; dispatch = holder is battle_attacker | G-BT09/079 |
| filter 916 | the card has NO row with header keyword V (printed non-hidden or granted) | card_ability_at walk, row copy +0x48 | G-CB03/001 #2 ("all in harmony") |
| filter 917 | same column as the event card (last trigger record), either side | e5_same_column | G-BT09/083 |
| action 960 | Gear Groovy: note the chosen cards' first AUTO handle; the next action-88 (status 0x2F) grants of that card this turn get it | status_add_handler entry hook 0x140113220 (15 PI bytes), status +0x58 = ability handle (card_ability_at + 8), the exe's own attach-grant path | G-CB04/003 + S02 #1 |

No piece needed (answered on the board): back-row attack = RETAIL action 21 (status 14 AttackFromBackCircle) for Ishme /
Yashabayashi / Dron Shifter; Van = event 346 + filter 1 (INEXACT); Glendios = facedown.c 902 on an opponent's deck-top select;
0xF7 in a 918 cond_zone and status 128 from a CONT = checker probes.

## Parked (reasons)
- E6 Heroic Saga / Imahd granted "beginning of the damage step": the only clean hook (0x1400d1f13 in state 4 0x1400d1eb0) is in
  the state that also settles the hit, so the granted retire would resolve too late. Needs the battle state machine traced.
- E8 Artiom #2 / Balih granted ACT: a deck card onto VC as a heart. Hearts only come from FightActStride state 4.
- Marjukka (chosen by an opponent's effect), Fenrir #1 (rewrite another card's revelation row), Dogetts (Legion cost), Kaiser
  Crimson (mate ACT), Honoly #0, Arusha granted (cannot be chosen by trigger effects), Brenda (lose ACTs).
- Per-name caps (Nine-break, Aragoto): rough stays (their 909 amount2 -1 loop would need a per-card loop with a reference).

## Files
- `output/engines/engine_g_test/gc1.c` (all new code; search "gfix"), `vgdd2_engine.c` (dispatch lines, prototypes in the gc1 block).
- vgsim: `interp.py` (filters 916 / 917, actions 957 / 960 / 88 hook, stride_grade, EVENTS / tables), `engine.py` (move: 954 / 958 /
  959, _stride_end 955, fire 428 -> 960, CONT 955 / 956). Test: `vgsim/tests/test_gfix_engine_20261121.py` (10 tests).
- Add-on: `tools/addon/addon_gpieces.py` three new PIECES (Tristen's pack only; gc1.c's hooks come with the gc1.c copy).
  ADDON_VERSION not bumped (the coordinator decides the vt number and which sets ship).

Also built after the review: **event 961** = THIS unit {REST}s while an ability of its owner resolves (346 re-fired in gc1_event;
346 alone also fires on an attack). G-BT08/061 Van #1. Shortcut: a REST cost of your own ability counts.

Builder answers that need no piece (verified): Glendios = facedown.c 902 exactly as BT15/031 Cold Death Dragon (174 on 0x19000E,
select 0x3F0000 chooser 1, 902 + 4, 242 on 0x1F0000); event 954 fires at the same point as native 391, so its timing is the game's.
Gear Groovy row recipe: 960 on the chosen face-up Gear Dragons, then two action-88 grants (end of turn, this unit) of a HIDDEN
kind-0 placeholder row with a never-firing event.

Final statuses of the rest: E9 Upheaval Pegasus / Crossorigin's opponent call PARKED; Thavas, "deck top to GC N times"
(Elsie, Estelle, Ilya, Chanomai, Bisham) and Obtirandus = builder tries (native pieces named on the board), else PARKED; Liddy,
Raindear, Progress Second, Brenda PARKED.

## Build / test results (2026-11-21, checked by the tools)
- vgsim: `vgsim.tests.test_gfix_engine_20261121` 11 tests OK (focused run; the full suite and its Coverage test are the checker's).
- G test engine: compiles; all gfix self-test checks ok; both new hooks installed.
- Add-on test build, Tristen profile: `output/addon/engine_gfix_test` (script `output/addon/build_engine_gfix_test.ps1`; vt52 / vt53
  untouched). Builds; `src/gpieces.txt` lists the three gfix pieces.
- Self test totals: G test "15 failed", add-on test "16 failed". All of them are call-stub patches (save slots, rooms, DLC popups, perf,
  collab nations, cut-ins) logging "no memory near the game", before any gfix hook installs. The UNTOUCHED shipped vt52 DLL gives
  the same 16 failures today (0 on 2026-11-20 22:00). So it is the machine's memory layout today: re-run all self tests after a
  reboot before any install.
- Number check against the author's DZ-BT12.1.7 engine (vt52 source): no clash for actions 955-957 / 960, events 954-961, filters
  916 / 917, statuses 592 / 593. No other hook sits at 0x140113220, 0x140335682 or 0x14033332c.

## Next
1. Builders wire the rows (board posts 06:50 / 07:02 / 07:05 / 07:12), and the checker probes them in vgsim.
2. After a reboot, rebuild + self test to confirm 0 failed. Then the coordinator picks the vt number, asks the user, and rebuilds
   the real add-on with `build_engine_1_8_16.ps1 tristen`.
3. Still INFERRED in the exe: the Gear Groovy +0x58 patch timing; the 954 / 955 / 958 holder timing; the 961 resolving-ability fields.
   Each needs an in-game look by the user.

## 2026-11-21 07:45: URGENT Legion stride fix (user bug on I: 1.8.16-T / vt52)
- Bug: "it dint let me select the heart the mate went in to soul and at the end of the turn i became gr 2". Cause: the Stride's
  unattach of the old vanguard's attached cards (vgdd2_engine.c unattach_dest_cb + unattach_hook) sent EVERY D-Legion mate to the
  soul, also one that gunits.c gu_lg_hearts had just made a heart (flag 0x8000). In vt52 and vt53, mainline and engine_g_test alike.
- Fix: unattach_hook state 0 clears act+0x278 for a heart mate (FightActUnattach state 0 then skips card_unlink_pair and the move
  and ends the act); unattach_dest_cb still gives it the soul destination (no call prompt). Log marker "Legion heart mate kept";
  the "to soul" log ends with "; leader %u heart %d". Self test "Legion stride: a heart mate is not unattached".
- Built: output/addon/engine_vt54 (Tristen, sha1 8565e359e0be) / engine_vt55 (testers, 514dd80c361f) via
  output/addon/build_engine_vt54.ps1; ADDON_VERSION now vt54 / vt55. NOT installed (the coordinator installs after the user's OK).
  Mainline donor_bt10_111/vgdd2_engine.c patched, not rebuilt.
- vt54 / vt55 ship no new behaviour besides this: the gfix hooks / fires are behind `DD2_GFIX`, set only by build_g_test.ps1.
- Self test: 16 failed in both = the same call-stub list as the untouched vt52 today (memory layout); re-run after a reboot.

## 2026-11-21 08:10 update
- Diablo 956 (G-LD01/003) now checks the striding G unit: gc1.c's cost-request wrapper notes the Stride row's card id (row copy +0x48:
  id, kind 8) with its request, and 593 gives +3 only for that request when the card is a Blaster G unit (ids 20451, 22324, 22442).
  vgsim: stride_grade reads "Blaster" in f.holder's name (pflags stride_p2 / stride_p3_blaster). Test StridePlus955.
- Self tests clean: engine_g_test 0 failed; vt54 / vt55 re-run 0 failed (selftest_vt5x_rerun.log). The earlier 15/16 failures
  were this PC's memory state at the time ("no memory near the game"), now gone.
- TCB02/002 "opponent cannot call to RC" PARKED: statuses 30 / 45 (actions 60 / 78) are per-card, not player-wide.

## Installed
- 2026-11-21 07:5x the coordinator installed vt54 on I: (user OK): engine-only swap, sha1 8565e359e0be in I:\Dear Days 2 Author\dinput8.dll and the 1.8.16-T dataddonngine; vt52 backup output/addon/engine_vt52_installed_backup. vt55 (testers) built, not shipped.

## For the replacement gfix-engine session (2026-11-21, red-chat handoff)
**Role:** the ONLY session that edits engine C files (output/engines/engine_g_test, mainline mods/shared/native/donor_bt10_111),
tools/addon/make_addon_engine.py + addon_gpieces.py, and vgsim engine code (tools/vgsim/interp.py, engine.py). Builders edit card
JSONs / set _data only; gfix-checker edits vgsim tests / tools only. Exception agreed today: the "Better G guard system" session
(local_96fb4ad6-...) edits engine_g_test/gunits.c (G guard part) and set ADDON_VERSION to "vt56" if TRISTEN else "vt55".

**Team rules (binding):** never launch the game, never touch E:\...\VGDD2 or H:. Python only via tools/capped.py, no python3 in Bash.
One heavy job at a time under heavy.lock in the team notes folder (side-session-notes/local_fc3a5f4e-.../heavy.lock; wait while it
exists and is < 30 min old; delete only your own). Run builds in a visible Terminal tab. Test set builds -> output/test_mods.
Install / commit nothing: the coordinator (C2 sets compatibility, local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1) asks the user.
Report with "checked by the tools". The author's numbers win on any clash. Don't save interp.py / engine.py while a "gfix-checker
suite" lock line is up (inspect.getsource tests break). After 2 failed build cycles on one problem, stop and post it. Mirror every
exe behaviour you learn in vgsim the same turn (user: "update vgsim as we go so it catchs more bugs"). New codes need
@ti.covers in a test + an EVENTS / table entry.

**Build:** `powershell -NoProfile -ExecutionPolicy Bypass -File 'I:\Dear Days 2 Modded\Modding Stuff\output\engines\engine_g_test\build_g_test.ps1'`
(sets /DDD2_G_TEST /DDD2_GFIX; self test should be 0 failed). Add-on: output/addon/build_engine_vt54.ps1 tristen|tester writes
engine_vt54 / engine_vt55 (now the version names come from ADDON_VERSION, vt56 / vt55 after the G guard edit: check the script's
output folder before building so you don't overwrite the installed vt54). vgsim tests: `cd "Modding Stuff/tools" && python -E -X utf8
capped.py --mb 3000 -- python -E -X utf8 -m unittest vgsim.tests.test_gfix_engine_20261121` (11 OK).

**State now:** I: runs vt54 (Legion stride fix; sha1 8565e359e0be; vt52 backup output/addon/engine_vt52_installed_backup). vt55 testers'
twin built, not shipped. gfix pieces 954-961 / 916 / 917 / 955-957 / 960 / Diablo Blaster check are in engine_g_test (DD2_GFIX) +
vgsim + addon_gpieces.py (Tristen profile; their hooks are OFF in add-on builds until DD2_GFIX is defined there: turning them on
for a release is the coordinator's / user's call).

**Board claims (gfix_board.md):** my posts 06:50 .. 08:10 (PIECE / ANS / CORRECTION lines). Open items waiting on me:
- next engine batch candidates (parked now): "cannot be chosen by its OWNER's effects + costs" (TCB02/035, 006, S03) and "by
  trigger effects" (TCB02/009 + S06): a new status read in the "cannot be chosen" test 0x140117d60 (Pichan's mid hook 0x140117dac
  is already there); TCB02/002 player-wide "cannot call to RC"; Gear Groovy "choose which AUTO"; REPEAT (their 909) for Holy Flame;
  per-name cap for Nine-break / Aragoto; E6 damage-step event; E8 heart from deck; E9 opponent calls N deck-top.
- checker parked question: does a Legion heart mate (0x2000 + 0x8000) count as "your units" in the exe (query_zone_match
  0x14011bee0 case 1)? Needs an oracle run; vgsim keeps hearts out.
- VMAX 254 from a CONT: unverified (sets-a reshaping to the retail ACT / AUTO shape).
- Part 410 "Witch" JP alias ウィッチ in the add-on name-part table: data, routed to the coordinator.
- Respond to builder REQ / gap posts on the board; checker probes for 0xF7-in-918 (Anafiel) and Lauris 916 come with BT09 / CB03 0.1.5.
