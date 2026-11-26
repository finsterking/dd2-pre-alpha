# gfix-sets-a handoff (2026-11-21): G-BT01..BT09, G-CB03, G-TD01..03 flags

Scope: every row of these sets in `notes/sets/g_missing_effects_20261121.md`, plus the 6 never-made reprints (coordinator).
The team's engine grouping is in `gfix_engine_groups_20261121.md` in the shared notes folder; the board is `gfix_board.md` there.
Nothing is installed or committed. Every build is in `output/test_mods`, and all were checked by the tools (build steps, check_refs, vgsim static checks).
Checker verdicts are posted on the board.

## Builds
| set | mod | version | what changed | checker |
|---|---|---|---|---|
| G-BT05 | vintage_g_bt05 | 0.1.4 | 041#1 (+#2/#3 Time Leap grant), 016#0 (+#1), 005#1 (+#3 918 CONT), S03 / S11 | CLEAN 07:15 (Kug-Bau nested path proven) |
| G-BT05 | vintage_g_bt05 | 0.1.5 | + reprints SR03 / SR04 / SR05 | superseded by 0.1.6 |
| G-BT05 | vintage_g_bt05 | 0.1.6 | + SR02 Pentagonal Magus (vintage_pr PR/0080EN; #0 waits on E-P1), run_set with + vintage_pr | CLEAN (gfix-checker-2 11:40) |
| G-BT09 | vintage_g_bt09 | 0.1.5 | 033#1, 001#2, 028 (+#1), 034#2, 046#0, 024 (#1 = 955), 104#1, 079#1, 080#1, 083#1, Re:02 / S16 copies, reprints Re:03 / Re:04 / Re:05 | CLEAN (5400 fights, 0 crashes, 291/292; Mecha Coach 083 empty binds = vgsim filter 917 mirror bug, sent to gfix-engine) |
| G-BT08 | vintage_g_bt08 | 0.1.10 | 099 (+#1), 095#0, 001#2 (real choice), 056#1 / 057#1 (+959 rows), 014#1 (+#3), 061#1, 042#0, 096#1, 032#1 | CLEAN (328/328, 5700 fights, 0 crashes) |
| G-BT08 | vintage_g_bt08 | 0.1.11 | + 025#1 Estelle, 030#2 Elsie (deck top to GC: reveal k + 136 on 0x1e0000, one step per count, cap 4) | CLEAN (328/328, 6000 fights; Elsie 513/513; Estelle scenario-verified only: the hunt deck has no Jewel Knight vanguard; vgsim 136 inferred) |
| G-CB03 | vintage_g_cb03 | 0.1.5 | 035#1 (+#2), 012#2 / S12, 001#2 (+#4) | CLEAN (170/170, 3000 fights; Suifa never triggered in fights, vgsim hears the battle end, exe order unproven) |

Label-only changes (card JSONs refreshed with apply_hand + make_sp, no build):
- The LB4 enablers in BT01..BT05.
- The named waits in BT03/030 031, BT04/035, BT09/020, BT05/007.
- G-TD01/003, G-TD02/004, G-TD03/003: stale `_todo` cleared. Each row is the same-text retail EB02/008#0, and the built rows are unchanged.

## Reprints (new specs, one-off generators `_data/make_reprints.py` in g_bt05 / g_bt09)
| card | base | ids |
|---|---|---|
| G-BT05/SR03 | the author's BT10/007 (rows from `authors_repo/VGDD2-Fan-Mod/cards/bt10`) | 22143 |
| G-BT05/SR04 | BT13/007 (rows from `sets/bt13`) | 22144 |
| G-BT05/SR05 | game BT03/003 (`_reprint`) | 22145 |
| G-BT09/Re:03 | BT12/001 (rows from `sets/bt12`) | 22957 |
| G-BT09/Re:04 | the author's BT10/006 | 22958 |
| G-BT09/Re:05 | game BT09/002 (`_reprint`) | 22959 |

- Stats come from DingDongDB and are checked against the game cards. Rarity is 9.
- Faces:
  - BT05: already on disk.
  - Re:03 / Re:04: copied from the local Super Mod Data extract (F:).
  - Re:05: fetched from the official EN card list (user OK, that one image only).
- BT10 is the author's set, so it is not a `_reprint` base: make_mod said "unknown donor card".
- SR02 Pentagonal Magus: id 22142, from `sets/pr_vintage_promos` PR/0080EN (promos session); #1 on retail BT04/021#0, #2 Lord BT09/006#2, #0 text only WAITING on E-P1.

## Shapes found (reuse them)
- LB4 enablers are exact by card id: bt17.c `g_bt17_lb_ids` plus vgsim `LB4_ENABLERS_150/158`.
- Multi battle = retail action 254 (status 128), as an ACT/AUTO effect with duration 1. Never use it in a CONT; it is unverified there.
- A Time Leap grant to another unit = `time_leap(..., grant=True)` (the G-TD06/002 shape; the nested path is proven).
- A two-option "do X, if you do not, Y" = select number 0x10004 plus a spec "choices" entry, then a later step on kind 18 count 1 (retail DZ-SS01/003#1).
  - A 0x10020 "you may" ENDS the ability on decline.
- Common encodings:

| meaning | encoding |
|---|---|
| charging | kind 7 + filter 8 = 202 |
| in harmony | filter 8 = 47 |
| not in harmony | filter 916 = 47 |
| position mask | filter 907 (front 0x1A, back 0x64, VC 2) |
| same name incl. this card | zone low 0x55 |
| LB4 card | filter 8 = 26 |
| GB3 | keyword 31 |
| your turn | condition 1011 |
| open RC in this unit's column | select mode 7 + place 3 |
| the attacked unit is a vanguard | kind 5 on 0x25000e + filter 907 = 2 |
| face-down bind | action 243 |
| opponent chooses | zone low 0x18 |

- Test-engine pieces used:

| piece | number |
|---|---|
| this card into damage | event 954 |
| Stride-cost discard grade +2 | action 955 |
| turn face down | action 957 |
| your card into soul (any) / by revelation | events 958 / 959 |
| opponent puts a card on GC during this unit's battle | event 960 |
| this unit rests during its owner's ability | event 961 |
| same column as the event card | filter 917 |
| regarded as select 0's name | gc1.c 915 |

## Still open in my sets
Builder work not done this session. Try these next; the hints are in gfix-engine's file:
- G-BT08: 006 + S04 #1, 008 + S06 #1, 009 + S07 #1, 010 + S08 #1, 091 #0 (B1 unrolls with 951/954), 025 #1 / 030 #2 (call deck top to GC: try look-1 + 136 per step), 031 #0, 043 #1, 066 #0, 068 #0, 081 #0.
- G-BT09:
  - 002 #1 / #2: needs a native "battles a rear-guard attacked this turn" count, else park.
  - 004 + S02 #1: two native cost entries.
  - 009 + S07 #2.
  - 029 + S14 #0.
  - 065 #0: call deck top N.
- G-CB03: 003 + S03 #1, 024B/W #1 (call five to GC), 026 #0 (multi-zone cost).
- G-BT05:
  - 007 + S05 #1: E10 = 902 on an opponent's deck-top select plus lock (BT15/031 shape), now possible.
  - 095 #0: zone low 0xEE.

Waiting / parked:
- E8 (deck card to VC as a heart, gfix-engine next): G-BT09/020 #2, G-BT04/035 #1.
- E6 parked by gfix-engine: G-BT03/030 #0, 031 #0.
- Parked:
  - G-BT09/011 #1: 0xF7 cannot read an earlier step's select.
  - G-BT09/104 #0.
  - G-BT02/012 + S10 #1.
  - G-BT08/001 #1, 041 #0.
  - G-BT05/044 #0.
  - G-CB03/004 + S04 #1, 008 + S08 #2: no native move of an RC unit to the VC.
  - G-BT03/018 #1: reminder text.
- Kept rough (their reason is in `_close`): BT05/004 S02 029 040 086 088 090, BT06/019 021 104, BT07/039 058, BT08/021 S12 080, BT09/001 #2 (count at placement), BT09/058, CB03/040 and CB03/001 #4 (RCs only).

## Not built yet (DONE in round 2 builds, 14:08)
- G guardian badge `{i:59}` (G guard session's request, 09:20): fix_texts + import_super + hand_encodings changed in G-BT07 / BT08 / BT09 / CB03, fix_texts run (35 guardians). It needs the next build of each of those four sets; BT07 has no other change, so it needs a rebuild of its own.

## After the checker reports (pending)
- Delete the stale keys in each set's `audit_verdicts.json`, run `tools/mod_pipeline/draft_verdicts.py SET_FOLDER`, and review the drafted "ok" lines.
- Update the set rows on `notes/sets/g_era_status.md`.
- Stamped "UPDATED" faces: the checker's scan found NONE in my sets (only G-TCB02/017, which is sets-b's).

## ROUND 2 (coordinator 2026-11-21 ~11:45, user: "make sure none of the cards come back as text only")
Builds (queued 13:51 in one heavy-lock slot, terminal "gfix-sets-a: build"): BT03 0.1.3 (Keios relabel), BT05 0.1.7, BT07 0.1.10
({i:59} badge only), BT08 0.1.12, BT09 0.1.6, CB03 0.1.6. ALL BUILT 14:08 (every step ok, check_refs ok); BUILT lines on the board,
sent to gfix-checker-2 (verdicts pending). The {i:59} badge is now built in BT07 / BT08 / BT09 / CB03.
Numbers wired from gfix-engine-2's round-2 work (engine_g_test/gc1.c + vgsim; not yet posted as final on the board):
956 Goauche, 957 Thavas #1, 1085 Flageolet, 1088 (+ author's 1340 opponent's turn) Boxtreamer, 1089 Thavas #2, 0xE9 Split Pegasus,
0xEB Raistutor. Other pieces: 954 Prana, 0xEE Lost City, exe 0x86 Ilya, retail 236 Rauni, 74 Thavas #2, 0x65 Gemingar.
- EXACT: BT05/095 Lost City; SR04 #2 + BT09/Re:03 #2 Lord (spec _todo cleared, make_reprints keeps it); BT08/008 Prana, 009 Goauche,
  010 Ilmatar, 043 Rauni, 081 Boxtreamer, 098 Aila; BT09/002 #1 Thavas, 009 #2 Split Pegasus; CB03/024B/W Ilya (BT01/070#0 base, event 283).
- ROUGH: BT08/006 Flageolet (A7 missing), 031 Distarv, 066 Drill Monk + 068 Gemingar (until E-C), 091 Raistutor; BT09/002 #2 (cap 4),
  065 Bisham (cap 4), 029 Owl (until E-S); CB03/003 Coral (cap 2).
- STILL TEXT ONLY (gfix-engine-2 owns the verdict / piece; parking needs its technical blocker in notes/sets/g_parked_abilities.json):
  BT02/012+S10 Kaiser, BT05/044 Dogetts, BT05/SR02 #0 (E-P1), BT08/001 #1 Fenrir, BT08/041 Marjukka, BT09/004+S02 Rapt, BT09/020 #2 Artiom,
  BT09/104 #0 Honoly, CB03/004+S04 Raindear + 008+S08 Liddy (E-M), CB03/026 Sunshine Clear (E-Z).
- The text gate (tools/mod_pipeline/text_only_gate.py, run_set step "text_gate") fails a full run on any unparked text-only row:
  use `--only build` until the list above is closed.
- Scan false positive: CB03 "NOT BUILT (8)" = 024/031/034/039 B/W files exist (told gfix-checker-2).
- Engine asks A1-A9 are on the board ("2026-11-21 ~12:00 gfix-sets-a ROUND 2"); gfix-engine-2's plan is gfix_round2_groups_20261121.md.
- ROUND 2c/2d (15:55-16:10, BUILT): BT05 0.1.9 (Dogetts = engine cost trim, label exact), BT08 0.1.14 (Marjukka exact on 962, Fenrir #1
  rough), BT08 0.1.15 (037#1 / 082#0: Super-only cond 802 dropped, rough), BT09 0.1.8 (Honoly #0 rough on 1092), BT09 0.1.9 (Rapt #1
  rough: costs split over 2 steps, this unit stands + drive -1), CB03 0.1.7 (Liddy #2 choice, labels in the 008 / S08 spec "choices").
  STILL TEXT ONLY (4): Kaiser BT02/012+S10, Artiom BT09/020#2, Raindear CB03/004+S04 (all re-opened for exact pieces with gfix-engine-3),
  Sunshine Clear CB03/026 (needs a name part "Vert" 502+ in name_part_mod_jp.h + a "return a named hand card to the deck" cost: asked).
  Team changes: gfix-checker-3 replaced checker-2, gfix-engine-3 replaced engine-2 (board).
- ROUND 2e (16:51, BUILT): BT08 0.1.16 + BT09 0.1.10 = zero-count gates (a select count number of 0 means 'all'): Thavas #1 1089 >= 1, Goauche 1080 >= 1, Flageolet face-up Flageolet >= 1. RULE for new dynamic counts: always gate the step on count >= 1.
- ROUND 2f-2h (17:00-19:45, BUILT): BT08 0.1.17 (Prana end-of-turn row given to the called units; Ilmatar bloom-only select), CB03 0.1.8-0.1.10
  (Sunshine Clear: CB1 + hand Sunshine Clear to deck 0x10014, search Vert = GAME part 135 OR Rosa 479 OR Clear 480, call, shuffle, may return;
  ROUGH: grade 0 offered; gfix-engine-3 retracted "select grade field" (exe ignores it on low 1); its query-builder read is pending),
  BT02 0.1.1 (Phoeniciax 033 + 008/S07 end-of-turn fix put in SOURCE; the user had the coordinator park the old mods/ 0.1.0 in
  output/parked_mods; sent to checker-3 + the donor replacement's 1.8.17-T list).
  NEWEST: BT02 0.1.1, BT03 0.1.3 (CLEAN), BT05 0.1.9, BT07 0.1.10, BT08 0.1.17, BT09 0.1.10, CB03 0.1.10.
  Text only: Kaiser, Artiom, Raindear (gfix-engine-3). Rough, waiting on a piece: Sunshine Clear grade.
- VERDICTS ~20:20 (gfix-checker-3): BT02 0.1.1 CLEAN, BT08 0.1.17 CLEAN, CB03 0.1.10 CLEAN (apart from the text gate rows); Sunshine OR chain confirmed. Pending: BT05 0.1.9, BT07 0.1.10, BT09 0.1.10 verdicts.
- ROUND 2b (14:33, BUILT, sent to gfix-checker-2): BT05 0.1.8, BT08 0.1.13, BT09 0.1.7. gfix-engine-2 MOVED its lows: 0xE9 -> 0x1A0
  (Split Pegasus), 0xEA -> 0x1A1, 0xEB -> 0x1A2 (Raistutor), 0xEC -> 0x1A3 (the author reserves 0xE9-0xEC); new 0x1A4 (Gemingar,
  now exact); Drill Monk exact on native 0x3001D; Flageolet exact (+ bt17.c 906); Owl = cost type 27 amount 3 later-step (rough);
  SR02 #0 exact (PR/0080EN declare.c row on a retail BT09/002#0 frame; E-P1 withdrawn). The C build with 0x1A0-0x1A4 comes after
  gfix-engine-2's queue. Still text only (10): Kaiser, Dogetts, Fenrir #1, Marjukka, Rapt, Artiom, Honoly #0, Raindear, Liddy, Sunshine.

## For the replacement session (gfix-sets-a-2)
You continue as SET BUILDER A (team: gfix-engine, gfix-sets-b, gfix-checker-2 (local_1ac4f3b7-8361-4fa6-8aea-ab6947ac7980, replaced gfix-checker 09:00); coordinator = session `local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1`, "C2 sets compatibility").
Shared notes folder: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1`
(board `gfix_board.md`, engine groups `gfix_engine_groups_20261121.md`, `heavy.lock`). Message teammates by session name (ListAgents).

**Board claims (yours):** every row of G-BT01..BT09 + G-CB03 in the missing-effects list, the G-TD01..03 flags, the 6 reprints.

**Waiting on the checker:** BT05 0.1.5 (reprints SR03-05 only) and the full BT08 0.1.11 run. When verdicts land: update the table
above, then step "After the checker reports".

**Team rules:**
- Never launch the game, never touch E:\...\steamapps\common\VGDD2; test only in vgsim; say "checked by the tools".
- Python via `tools/capped.py --mb 5000`, `python -E -X utf8`; no python3 in Bash. Low RAM.
- TWO LANES (board "TWO LANES"): `light.lock` (same folder) for short READ-ONLY jobs (check_refs, single-card probes, deck / visual checks, one test) under `capped.py --mb 1500`, one at a time, never reading a set that heavy.lock names.
- One heavy job at a time: `heavy.lock` (content "<who> <what> <time>"). The checker needs gaps: build in one slot, then message it.
- Build: `run_set.py SET VER --no-legion --only build` into output/test_mods, bump the minor, in a VISIBLE Terminal tab.
  Wrapper: copy `build_queue.ps1` (args "set_folder=version" ...; waits for the lock; only deletes its own lock) from the old
  scratchpad H:\claude\claude\f8bf8e44a78c3aa1\623640a9-7540-4031-99c9-899102c8871e\scratchpad\ into your own scratchpad.
- Edit only card JSONs and set `_data` scripts (hand_encodings.py OWN / HAND / HIDDEN blocks at the end; the file uses CRLF).
  Engine C / vgsim code belongs to gfix-engine: post gaps on the board, message it.
- Install nothing, commit nothing. The author's numbers always win. Downloads only with the user's OK.
- After every build: post "BUILT <set folder> <mod id> <version> — changed: CODE#i, ..." on the board, message gfix-checker.
- Errata'd G cards use OLD text/effects; the 3DS games are the reference for choice flows. Clean up temp folders (gtd_rows_* / gtd_find_*).
- At status red: write a handoff, start your own replacement with Remote Control on, post the id on the board, tell the coordinator, stop.

**Helpers:** `_data/show_rows.py CODE#k` (retail rows), `_data/find_text.py REGEX` (retail texts), Super rows: decode
`_data/super_rows.json` with tools/donor_modtool `abilities.decode(bytes.fromhex(...))` + tools/find_rows.py `compact`.

## Round 2i (2026-11-22 00:00, gfix-engine-4 23:05)
- CB03 0.1.12: Sunshine 026#0 EXACT (filters 4, grade 18 / compare 1 = 4th pair, keep it LAST). Raindear 004#1 / S04#1 ROUGH: DZ-BT01/001#1 base, RC, event 66 scope 1, CB2, cond kind 5 0x210005, 132 + 23 -1 (exact parked by engine-4).
  0.1.11 was wrong: the filter3 pair (2,480) got popped. Never pop filter3.
- BT05 0.1.10 Dogetts exact (label only). BT08 0.1.18 Fenrir #1 exact (label only).
- Parks: G-BT02/012#1, G-BT02/S10#1 (Kaiser), G-BT09/020#2 (Artiom).
- Sent to checker-3. Waiting on verdicts: CB03 0.1.12, BT05 0.1.10, BT07 0.1.10, BT08 0.1.18, BT09 0.1.10.
- checker-3 verdicts: BT05 0.1.9 CLEAN; BT07 0.1.10 CLEAN; BT09 0.1.10 CLEAN apart from the text gate (Artiom, now parked).
  Sunshine 0.1.12 confirmed by the tools: grade 1-3 Vert / Rosa / Clear offered, grade 0 copies and non-matches not.
  vgsim_exe_selects "never read" is stale for 4-pair selects.
  In checker-3's queue: CB03 0.1.12, BT05 0.1.10, BT08 0.1.18, then the text gate on BT02 0.1.1 + BT09 0.1.10.
- 01:10 ALL CLEAN. Final list sent to donor-2-2-3-b (see board). draft_verdicts.py not rerun this round.
- 04:30 engine-5: BT06 0.1.10 Cropmaker 097#0 same-step shape (retire purges list 0 otherwise). Sent to checker-3. Waiting on vt62 pieces: Artiom / Kaiser / Honoly.
- 05:00 BT06 0.1.11 Cropmaker ROUGH (place 0); 0.1.10 calls nothing on a full board. Waiting on engine-5 (circle order) + checker-4.
- 06:45 BT09 0.1.11 Artiom EXACT (963/964), BT02 0.1.2 Kaiser ROUGH (184), parks removed. Balih waits on engine-5. Waiting on checker-4 (BT06 0.1.11, BT09 0.1.11, BT02 0.1.2) + vt62.
- BT06 0.1.11 Cropmaker checked: works, INEXACT as labelled.
- 07:35 BT06 0.1.12 Cropmaker two-step (15 + 174, then 0x3f0000 + 0x5001f place 1) -> checker-4 probe; fallback 0.1.11.
- engine-5: Balih G-BT04/035 needs NEW 965 (heart, other Balih-named hearts -> deck bottom); NOT built, for the next engine session (vt63). Balih row unchanged until then; never 963 without 964/965 after it.
- STOPPED 2026-11-22 on coordinator's order; FINAL list on the board. Pending checker-4: BT02 0.1.2, BT06 0.1.12, BT09 0.1.11.
