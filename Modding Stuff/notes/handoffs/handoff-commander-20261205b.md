# Commander hand-over 2026-12-05 evening (red chat -> new commander)

Previous: `handoff-commander-20261205.md` (same folder). The user follows over Remote Control: short, plain replies.

## Team rules (user, 2026-12-05) - brief every session with them
1. One worker owns each fix from start to finish: find, fix, test, install.
2. Small fixes go into I: as soon as they pass, not saved for a pack.
3. Short work steps, so messages get read in minutes, not hours.
4. Fewer sessions, and nothing urgent on slow background helpers.
Standing: never launch the game, never touch E:; installs on I: (`I:\Dear Days 2 Author`) only with the game closed (tasklist);
standing yes for builds and I: installs; nothing outward (PRs, Discord) without the user's yes; the author's numbers win clashes;
the author's cards are not ours unless the user asks; commit nothing unless asked; credit "Tristen"; keep the user's email private.
NO CPU AI work for now (user). Python = `C:\Python314\python.exe`; Git = `C:\Program Files\Git\cmd\git.exe`.
"A bug in both packs gets fixed in the testers' zip too" (engine-only refresh is fine).

## Team now (SendMessage by id; tell each your new id first)
- card-fixer `local_058a42b3-d22a-434e-9bde-d365f042d578`: Delete + Stride fix DONE (gunits.c gu_delete_heart, on I: 16:05,
  testers zip refreshed). NEXT (assigned): delayed-retire bug = "at the end of that turn, retire that unit" drawbacks never retire in
  game (vgsim-lead rule DelayedRowRetiresNothing, narrowed by card-fixer's retail count: 0x86, or 0x21 held by another card); 2 of 24
  bug tests fail on it. Then Ideal Ego Messiah G-EB03/009 (needs exe RE). Unverified by me: Chronojet Z alt Stride cost and action 918
  (Sankalpa / Balaurl) in today's engine - ask card-fixer.
  OPEN question to the user (asked, no answer yet): should card-fixer check which of the ~150 row-less, no-native-class cards
  (vgsim-lead's list) are ours, after the retire bug?
- adopt-1332 `local_26b79e29-bf4d-4684-bbb4-6193c49084be`: DZ-BT13.3.2 adopted. 1.8.44-T INSTALLED on I: 15:45 (vt109; then card-fixer's
  16:05 DLL). Testers 1.8.44 at `I:\Dear Days 2 Author Package\Tester Pack\Testers Install\VGDD2-Vintage-Addon-1.8.44` + zip, engine
  refreshed with the delete fix: vt110 sha1 CBA19E2F..., sha256 a0b617f27912... (I checked: matches addon.json, "loses the delete"
  self test string in the DLL). Not sent to testers yet (user's call). Keep I:\Dear Days 2 Author\dinput8.vt107.bak.dll (vgsim oracle).
- vgsim-lead `local_c5981195-eb92-43fc-83a6-931f3916dbc6`: vgsim one to one with the exe (scoreboard notes/vgsim/vgsim_one_to_one_20261204.md,
  notes in its shared folder vgsim_lead_20261205.md). Today: softness 1, 2, 3, 6, 6a, 7a, 8 (partly) closed; delayed-retire rule; 4 of 8
  recordings replay to the end; 6 old suite failures. Now: softness 9 = 84 native (C++) card codes, 79 do nothing in vgsim
  (notes/vgsim/native_cards_20261205.md); DZ-SS01/004 done. Will replay the user's 163818 fight. Parked: 165938 #166, 085416 #111;
  softness 4/5 need the exe AI API list. AI note parked (no AI work): deck 282 Reguregnus / AI 9102 hits strict 60 main-phase actions.
  vgsim is NOT 100% (told the user: 4 of 8 replays, 79 native cards, known gaps, timing bugs like Success are invisible).
- sleeves: SESSION GONE. Its picks fix is in the I: engine (vt109+) and as author PR #22 (see below). bench_sdn csleevesub.c guard push
  to engine/src is still pending (engine/src/csleevesub.c has no `#ifndef EG_STORE_FN`; bench_sdn/engine/csleevesub.c has it). Harmless
  until the author merges PR 22; whoever touches csleevesub.c next should push the guarded copy.

## Author PRs (both open, Shonagon-Sei/VGDD2-Fan-Mod)
- PR #22 (sleeves, user's yes): picks follow a saved deck, egalt.c, engine v10.6.308, branch egalt-picks-follow-saved-deck.
- PR #23 (mine, user's yes 2026-12-05): https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/23, branch vintage-legion-rest, commit 8dbbb581
  on his c3e474ad (DZ-BT13.3.2). 310 cards (EB11, EB12, BT17 ver.E + TD17, PR Vol.4; PR Vol.5 OUT - user: "they dont have strides yet"),
  112 BT17 JP scans added, heart rows on 39 of his Legion leaders, modtool super: rows, engine v10.6.309 = whole tester add-on engine
  incl. the Delete + Stride fix. Proof 0 rows differ; engine self test 0 failed. Both PRs touch egalt.c: second merge may need a rebase
  (do it on our branch if he asks). Builder: tools/mod_pipeline/make_upstream_legion.py ADDON ENGINE_SRC; full log in
  notes/upstream/pr_legion_rest_20261205.md. Worktree authors_repo/wt-legion is clean on the pushed commit.

## Still open (whole team)
- delayed-retire bug (card-fixer, next); Ideal Ego Messiah; the ~150 dead cards question; vgsim coverage (vgsim-lead).
- Older open items from handoff-commander-20261205.md not touched today: vgsim stops 164553 #230 / 085416 #144 (vgsim-lead's list).
