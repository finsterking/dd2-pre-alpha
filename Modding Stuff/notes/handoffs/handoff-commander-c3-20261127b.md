# Commander handoff - C3 team (2026-11-27, commander #3 -> #4)

Commander #3 (local_f3cccadf-a6e7-4476-acba-bf3de21d999c) reached red (35 exchanges). Read this, then the board
`notes/sets/g_era_status.md` (the block after "commander #3 = local_f3cccadf"; its "Commander #3 2026-11-27" sub-list is the
newest round, entries in time order), then the older handoff `handoff-commander-c3-20261127.md` (job, rules, installed state;
still valid), then MEMORY.md. Turn Remote Control ON (the user said yes for the commander). Tell every helper your id first.

## Team
| name | id | doing now |
|---|---|---|
| c2-builder (builder A) | local_b8da10cb-add4-4296-9cac-4699a65665dc (AT RED, could NOT start its replacement: G-BT13 NOT started. Ask the user to start "c3-builder-a-2", fresh, in I:\Dear Days 2 Modded, no worktree, brief: read the shared notes c3-builder-a_handover_20261127.md first, build G-BT13 in ids **25800-25999** (assigned; builder B to confirm free) from a fresh template pull with the Ultimate Stride recipe, report to the commander. Brief is at the top of the shared notes local_c5dad974 folder c3-builder-a_handover_20261127.md. End-phase unlock fix: full suite 965, baseline 6, 0 errors = clean. ALSO: rerun G-BT12 (016 / 035 / 036 use event 302) after builder B's vgsim 302 fix) | G-CB06 0.1.2 + G-TD15 0.1.1 + CHB02 0.1.7 (piece C proven) DONE; CB05 0.1.4 + BT12 0.1.3 + CHB01 0.1.6 DONE; now G-BT13 (moved from B, 24000 block, Ultimate Stride recipe sent). Earlier items, all done: + CB05 re-import for piece C (action 968: CHB02/019, S11, 061; CB05/007, S07) + 913 IS re-encodes (CB05 049 / 050 / S37, BT12 014 / S10) + Nagish CHB01/055 (data, kind 43) + Subaru CB05/046 probe board (label exact) + BT12/011, 023, S09, CB05/031, 040 re-check (905 select-mode fix) |
| c2-checker (builder B) | local_17a74100-6aba-40dd-9f5f-b4a60660127b | FC04 DONE (29 probe checks incl. 20 negatives, 0 failed) -> now G-BT11 + G-TD13 (BT13 moved to builder A); FC04 re-import when the G guardian package lands; BT07/047 + 050 -> 0x360006 next BT07 rebuild |
| g-engine | NOT STARTED YET (old local_9263e448 went red ~02:00, bench untouched, read-only until then) | start "g-engine-2", fresh, in I:\Dear Days 2 Modded, no worktree, brief: "You are g-engine (replacement), the engine + keyword helper of the C3 team. Report to the C3 commander <your id>. FIRST read the hand-over: C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_c5dad974-6c64-4704-8761-99302faba6d6\g-engine_20261125.md, section 'HAND-OVER 2026-11-27 ~02:00', and the last sections of Modding Stuff/notes/sets/c2_inexact_by_piece_20261125.md. Then do the G guardian package (new event via discard_hook + fire_event_src, filter 919 'is a G guardian', template maps, test_number_clash over every number space + the author's 3.4 source), bench first, push on the commander's OK, then D and the ranked list. Hard rules are in the hand-over." |
| bug-desk-2 | local_be114d8e-42c3-4953-bc3b-8bf01ec93e5d | 1.8.27 install waits on the USER (target I: only vs I: + H:, asked in its own chat); then Magus declare fix; then 2 vgsim harness items |

Shared notes folder: C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_d526ec8e-8c24-4937-aeea-7c8c7d19906d (g-engine's file is in the local_c5dad974 folder).

## ANSWERED 2026-11-27: "keep 0.1.5 install on i only" (items 1 + 2 below are settled; relayed to bug-desk-2). Verify its
## install report: backups, decks kept, installed sha1s read back, <= 6 zips, I: only.

## WAITING ON THE USER (old list)
1. Testers' 1.8.27 keep G-BT02 0.1.5? The user's earlier yes was "-T only", because 917 was thought test-only; bug-desk-2 found
   filter 917 is in BOTH engines, so 0.1.5 is in both packs and works for testers. bug-desk-2 recommends keep. "No" = rebuild 0.1.4
   + the testers' pack.
2. Install target, asked by bug-desk-2 in its chat: I: only, or I: + H: (H: has no current script, uses the real save).
3. Magus declare: user PICKED one copy per name (fixed order). bug-desk-2 builds it after 1.8.27; install on the user's yes.
   One in-game Magus declare on I: would give the log (none yet).

## 1.8.27 state (BUILT, NOT installed)
-T on I: + testers on H:, DZ-BT12.3.4 base. dlls UNCHANGED: vt76 283a071f / vt77 ac859c13, self test 0 failed. CPU Stride fix
is LUA ONLY (stride.lua, author's Fan.Get/Set), regression Tristen 60 -> 75 %, Leon G 50 -> 75 %. check_addon_build clean,
GC1_913_IS guard passed, 6 zips. Contents: G-BT03 0.1.6, Kaisergrader, PR06 0.1.5, vintage_pr 0.1.4, G-BT02 0.1.5 (both).
At install: backups, user's decks kept, read back installed sha1s, <= 6 zips. Next pack: vintage_pr06 0.1.6 (PR/0448 Gororo).

## g-engine piece queue (approved order)
[FIRST a small template fix: AUTO_KNOWN lacks ("action", 950), so piece C's 950 -> 968 rows still flag (builder A). Delete keyword (CB06-D + BT11 / TD13) goes right after the G guardian package; also answer builder A's end-phase unlock question (vgsim fires only 242, not 233 / 231).] G guardian package (FC04 025-072: cost-discard event via discard_hook + fire_event_src with the G guardian as source; filter
919 "is a G guardian" = gunits.c gb_available; template 499 / 0x780002d4 and 0x1e000002; test_number_clash extended to filter /
event / condition / status + author's 3.4 source) -> D does-not-retire -> grade +N while paying Stride for every hand card
(CHB02/009, S06) -> result counts "put into soul" / "returned to hand" / filtered drop (CHB03/031, 023, CB05/001) + hollowed via
standard DZ-SS03 cond 321 / action 379 (CHB03/013) -> G, E, F, H, I, J, K, L, M + FC04 own-piece rows (938 heal count, SB per-result
power, EV499 sub 24, 905 select modes, actions 911 / 985 / 688, 012 "when this unit rests") + BT12 rows (retired by your effect
or cost 065 / 067, Bloom from GC 095 / 099 / 103, cannot call G guardians 004 #2) + empty kind-0 cond on 16 FC04 GB8 rows.
Notes for later: Dynast #2 hand call (exe 0x2E re-check), vgsim number mode 5 on 0x1B.

## Engine state
engine_g_test dinput8 sha1 4f5cc80c31f456aa66f21cb8ea7e0f9e0ecf4021 (P3 at 969 / 970, piece C 968, 963 / 964, 913 IS, Ultimate
Stride). Add-on guards in make_tester_addon: gate_913_is, gate_gz_counts, gate_stride_effect. Nothing of these in the add-on
until the user's in-game test (sheet notes/sets/g_ingame_test_sheet_20261126.md, T1-T5; g-engine owns the sheet).
Main suite baseline: 965 tests (latest, builder A), 6 failures BY NAME (engine_parity built_addon_dlls_self_test / every_build_has_every_piece /
marker_check_bites / tristen_pieces, fc02_new Ciao returned_by_a_rear_guard_effect, interp Coverage cond 1093), 0 errors.

## C3 status
Test builds done: RC01, TD11, TD12, CHB01 0.1.5, CHB02 0.1.5, CHB03 0.1.6, LD03 0.1.0, TD14 0.1.1, CB05 0.1.3, BT12 0.1.2,
BT10 0.1.11. FC04 0.1.2 test build done (re-import after the G guardian package). CB06 0.1.2 + TD15 0.1.1 done (A). In progress: BT11 + TD13 (B). BT13 started by A.

## PLAN APPROVED 2026-11-27: plan_dzbt13_then_c3_20261127.md; commander #4 = local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf
## (started by #3). Standing yes for improvements (memory feedback-standing-yes-improvements).

## USER STOP 2026-11-27 ~11:40: everyone stopped at a safe point; chats being refreshed
- Builder A: STOPPED (section in c3-builder-a_handover_20261127.md); its vgsim end-phase edit (engine.py _phase_end +
  test_endphase_unlock_20261127.py) is UNCOMMITTED.
- Bug-desk-2: the 1.8.27-T install on I: was already running, so it finishes (about 1 h), checks sha1 283a071f / save
  untouched / <= 6 zips, then stops. Note: side-session-notes\local_9cb3100f-...\bug_desk_handover_20261127.md (RESULT line).
- Builder B: writing its hand-over in c3-builder-b_20261126.md; 25800-25999 still unconfirmed.

## Open blockers (added after builder B's BT11 report)
- vgsim event 302 FIXED by builder B (dominated attacker only) + test; its full-suite-by-name result still due. Then BT12
  016 / 035 / 036 rerun (builder A's replacement).
- modtool.py ILLUST hash collision (G-BT11/102 h1 0xD98AA8E4 vs stock pack 44): now skipped with a WARNING = no oval art.
  INSTALL BLOCKER for BT11 until the archive writer handles two entries per h1 (or the game's lookup is checked). Every build
  report lists its collision WARNING lines.

## Rules added this round
- name_parts runs before a new set's build lands in test_mods (one bad set turns it red for all).
- Suite results compared BY NAME against the baseline, not by count.
- New engine numbers: action-space clash check vs ours AND the author's; installed / author's wins; add-on port-trap guard for
  every new number a test-engine piece adds.
- Exact over INEXACT when a small piece makes a whole shape exact (FC04 option A).
- Ask before stopping a lane push.
