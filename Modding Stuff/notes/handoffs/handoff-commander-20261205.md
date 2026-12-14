# Commander hand-over 2026-12-05 (red chat -> new commander)

Previous: `handoff-commander-20261204.md` (same folder). The user follows over Remote Control; keep replies short and plain.

## Team rules (user, 2026-12-05) - brief every session with them
1. One worker owns each fix from start to finish: find, fix, test, install.
2. Small fixes go into I: as soon as they pass, not saved for a pack.
3. Short work steps, so messages get read in minutes, not hours.
4. Fewer sessions, and nothing urgent on slow background helpers.
Standing: never launch the game, never touch E:; installs on I: (`I:\Dear Days 2 Author`) only with the game closed (tasklist);
standing yes for builds and I: installs; nothing outward (PRs, Discord) without the user's yes; the author's numbers win clashes;
the author's cards are not ours unless the user asks; commit nothing unless asked; credit "Tristen"; keep the user's email private.
Python = `C:\Python314\python.exe` (bare python = broken devkitPro; python3 hangs). Git = `C:\Program Files\Git\cmd\git.exe`.
User 2026-12-05: NO CPU AI work for now (ai-lead stopped); the rest is more important.

## Team now (SendMessage by id)
- card-fixer `local_058a42b3-d22a-434e-9bde-d365f042d578`: queue 9 built (G-FC01 0.1.14, pr06 0.1.11, G-BT14 0.1.12, G-BT12 0.1.10,
  all exit 0); open: BT17/015 rebuild (OSError on a Japanese path) -> vintage_bt17 0.1.16, the 3 new user bugs (Chronojet Z
  drop-bind Stride cost, Silvest PR/0076 CONT removal, Ideal Ego Messiah G-EB03/009), vgsim checks on the 4 builds; then (user: "sure
  if it thinks it will find useful things") triage `notes/upstream/super_fixes_20261205.md`. Asked to tell the commander when 0.1.16 is built.
- sleeves `local_6e4d8dae-cb1c-4653-bd99-85f86d83ca4d`: Token makers / Energy Generator picks not holding (Discord): cause = the game
  rewrites the deck's +0x1F0 stamp on CHANGE ACCESSORIES close / editor save; fix = bench_sdn round 2. It INSTALLED the bench_sdn
  tristen DLL 659FDB83 (vt107 + all sdn: Sub sleeves, CPU deck names, vintage Sub Sleeves tab) on I:, backup dinput8.vt107.bak.dll.
  Next: the author PR for the picks fix (into his egalt.c; show the commander the summary first; user asked for the PR). Its
  `git worktree add ... wt-egalt-picks` was stuck on LFS since 13:28 (told it: GIT_LFS_SKIP_SMUDGE=1). Asked whether the picks fix
  should ride in the Legion PR or its own PR.
- adopt-1332 `local_26b79e29-bf4d-4684-bbb4-6193c49084be`: adopt the author's DZ-BT13.3.2 (`I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-
  DZ-BT13.3.2-update-from-DZ-BT13.0.0`), build 1.8.44-T on it + testers zip (G-guard system matching I:, promo sets updated), install
  on I:. Told it: (a) CLASH his DZ-SS13/14 decks index 148/149 recipe 190/191 = our G shop decks (148-156 / 190-198): move ours;
  (b) run `lane.py bench push sdn` + `push heart` BEFORE building its engine, else sleeves' I: install is undone; (c) the commander
  wants its 13.3.2 TESTERS add-on output folder for the Legion PR cards. Stride change is OUT (failed round 20).
- vgsim-lead `local_c5981195-eb92-43fc-83a6-931f3916dbc6`: vgsim one to one with the exe (scoreboard
  `notes/vgsim/vgsim_one_to_one_20261204.md`). Never writes to I:. Closed 165938 #86 (choose-all empty answer, ChooseAllEmptyAnswer
  test) and removed the strict 50-Stride-reopen FREEZE (the game closes the step). Open stops: 164553 #230, 165938 #87, 085416 #144, 111835 #78.

## Done today
- Kouen 6728 stand-trigger crash fix: all 16 Kouen-era AI files on I: equal a fresh build from current source (checked ~07:15);
  ai-lead's vgsim run: 862 fights clean. Not tested in game. `crashfix_20261204.py build` overwrote its old/ + new/ folders
  (backup/ intact).
- Round 20 (stride vs no stride; no pre-change stride.lua exists): FAIL, t_fenrir z -2.8, h_bluish z -3.8 -> stride NOT shipped.

## The commander's own job: Legion PR to the author (user asked; push only after the user sees the summary and says yes)
Working note with every finding: `notes/upstream/pr_legion_rest_20261205.md`. In short:
- Scope: EB11 (9501-9582), EB12 (9701-9782), BT17 ver.E + TD17 (12661-12876; needs card-fixer's 0.1.16), PR Vintage Vol.4
  (sets/pr04_vintage_promos, 27101-27135), PR Vol.5 = Legion promos (pr05, 27201-27229). All faces EN + JP present. Promos
  PR/0116/0117/0121/0122/0211 are already his (fc02_pr): pack lists use his codes. No card-id clashes. TD17 index 137 / recipe 165 free.
  Shop: his rows 72-79, CUSTOM 80 -> ours from 80.
- User chose "All our add-on engine": engine = `tools/addon/make_addon_engine.py` (VGDD2_ADDON_PROFILE=tester) on his 10.6.307. Test
  build input in the old chat's scratch `pkg13332` (git archive origin/main engine + 13.3.0 data/cards + 13.3.2 data/icons/icons.json);
  output was going to `pr_engine` there (first run failed only on the missing icons.json; second run was still running at hand-over:
  RE-RUN it in your own scratch). Trim g_extra_shop to the PR's packs; self-test (selftest.exe as make_upstream_bt16.check_engine).
  UPDATE: the second run FINISHED: "add-on engine 10.6.307+vt110", self test's only FAIL line = the network room-link probe (expected,
  as PR 18). Saved to `output/upstream_legion_engine/` (src/, dinput8.dll, selftest_pieces.log). No need to re-run unless the
  sleeves / heart benches get pushed into engine/src first (then rebuild so the PR carries them). g_extra_shop still lists ALL tester
  packs: trim it to the PR's packs.
- Cards: take them from adopt-1332's 13.3.2 testers add-on output (conversions done there); don't run make_tester_addon into
  output/addon yourself (shared). Heart rows (action 1948) also go on HIS Legion leaders TD14/BT16/TD16/FC02: say so in the PR.
- Worktree READY: `Modding Stuff/authors_repo/wt-legion`, branch `vintage-legion-rest` off his origin/main c3e474ad (13.3.2), clean,
  LFS faces not smudged (GIT_LFS_SKIP_SMUDGE). Template: `tools/mod_pipeline/make_upstream_bt16.py` (old paths mods/ + app: repoint).
- Proof before the summary: his build_ability == our rows; engine self test; his package + the PR WITHOUT our add-on through vgsim
  (VGSIM_POOL=author or VGSIM_EXTRA_MODS); PR text: "80% tested in game by alpha testers" (user's words).
