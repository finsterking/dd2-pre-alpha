# Commander hand-over 2026-12-04 (old commander -> new commander), with the user's priority plan

The user asked for a NEW commander and a NEW plan: what is important and comes first, and what can wait. Old commander's
detailed log: `handoff-commander-20261202.md` (same folder). Shared notes folder of the team:
`C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d`.

## FIRST: the user said "tell everyone to stop what they're doing and save it"
The old commander's stop messages were cut off; none is confirmed delivered. Send each team session ONE message: stop now (let
a build finish only if stopping would leave a half-written set), start nothing new, write state + next steps into its hand-off
note, commit / delete / push nothing, reply one line when saved. Team (address by id with SendMessage):
- card-fixer-1203b `local_4f7bfc0e-755c-41af-b527-c6145342942d` (cards; note `notes/handoffs/handoff-card-fixer-20261203.md`)
- vgsim-lead-2 `local_8c0eb8a0-4f0f-4049-b431-d66e594dadbf` (vgsim + replay oracle; notes `phase1_status.md` in the shared folder)
- rp-watch-pass `local_a6764ead-e8af-4b58-ab98-ac2b134f83f6` (CPU AI rules; `notes/handoffs/handoff-rp-decks-watch-20261203.md`)
- sleeves-decknames `local_02dfbbb4-266d-4d49-9f6f-49ea67a80b27` (engine features; `notes/handoffs/sleeves_decknames_20261203.md`)
- old: card-fixer-2 `local_146d3be0` (red, idle, replaced), deck-trainer `local_e0469a5d` (red, idle, replaced): archive only on the user's yes.
Then show the user the plan below and let them change it before re-tasking anyone.

## Where things stand (2026-12-04 morning)
- I: (`I:\Dear Days 2 Author`, the user's play install) = author's DZ-BT13.3.1 + Tristen's **1.8.43-T** (engine vt107 6C63F603,
  fingerprint 1911-5E78), installed 03:19, all checks green (16/16 vgsim bug tests, 8705 cards, RP CPU rows 4 decks per fighter).
  Report `notes/handoffs/pack_1_8_43_T_20261204.md`. Backup zips: 1.8.42-T. Testers' 1.8.43 built + `SEND-NOTE-1.8.43.txt`
  (the user sends zips himself; Claude has no channel). Tester Pack holds 6 zips.
- **OPEN CRASH (08:58)**: the user played vs Matt 58's Kouen deck (AI 6728). Turn 8, drive step, a stand trigger (Dragon Dancer,
  Vianne) went to Mighty Bolt Dragoon, then the engine's freeze watch logged "STALL: the CPU has had decision kind 14 open for
  60 s", then "autoplay: access violation at 140313ab9 (read 0)". Everything saved in `output/crash_20261204_0858/` (recording
  20261204-085333_CPU.vgr/.vgx, engine / freeze / AI / battle logs, screenshot). Suspects: the 1.8.43-T AI rules on 6728
  (column_call4, column_floor11, selfkill5, gassist_keep, upto_pick [VBUSTER 24756 = "power"], stride_nozero, save_pg). The user
  chose WAIT (no rollback); fix = rebuild the AI without the guilty rule and hot-write only the AI files into I:.
- Built but NOT shipped (for the next pack):
  - card-fixer-1203b, in the source, NOT built: PR/0343 Koralia, BT17/015 + S05 Tyrannoquake, G-BT14/048 Pulsar, G-BT14/049 Merry
    Block, G-BT14/007 Dragabyss (keeps kw 22, active_kind 1), G-BT12/007 + S05 Sigma + /077 Dokukakuji, G-FC01/008 Epoch-maker.
    Queue: rebuild_race_d.ps1 -Queue 9 (g_fc01 0.1.14, pr06 0.1.11, g_bt14 0.1.12, g_bt12 0.1.10), then bt17 0.1.16.
  - vgsim-lead-2 changed the SHARED `tools/vgsim/ai_patches/stride.lua` in place (no overpaid Stride cost, no unpayable Stride
    attempts). Not measured by the watch pass yet; it would ship with the next AI build.
  - rp-watch-pass: Leon 6721 deck_r721 + aqua_order (multi-attack, the user's ask) accepted; round 19 (Super mod rules ride_keep,
    gd_trim, guard_take) results not handed over.
  - sleeves-decknames: custom SUB sleeves (Standard decks) + CPU deck-name labels built + self-tested in `bench_sdn` (push with
    `lane.py bench push sdn`); working on a Vintage Sub Sleeves tab (G zone backs, user: "set it up for when they do").
- Scripts for the next pack: copy `output/addon/make_scripts_1_8_43.py` (builds read `_build_base_DZ-BT13.3.1`; the user installs by
  unzipping into `_clean_base_DZ-BT13.3.1`). AI ports: `output/rp_vintage_decks_20261202/port/port_1_8_43*.py`.

## PRIORITY PLAN (proposal; the user decides)
**Now (blocks play):**
1. The 1.8.43-T lock-up / crash: replay the recording (vgsim oracle), find decision kind 14 + the AI's answer + what is null at
   0x140313ab9; hot-fix I: (AI files only) the moment the cause is known. Until then: avoid Matt's Kouen deck.
**Next (the next pack, 1.8.44-T, one build only after 1 is fixed):**
2. Card-fixer's 8 card fixes (built + vgsim-green first).
3. stride.lua change measured by the watch pass on all 15 stacks (ship only if no stack loses, z > -2) + Leon 6721 multi-attack.
4. Sub sleeves + deck-name labels from bench_sdn.
**Then (keep going, no rush):**
5. vgsim: oracle 13 of 29 recordings to the end; the hand-count stops; the exe C++ cards (224, Blazing Warcry / Liael first).
6. The 97 parked abilities (Claret Sword Dragon Revolt G-BT12/014 first: Matt's Claret deck needs it); Vicreau-type 199 + 34 double
   rows (7 of ours: keep 199, drop 34).
7. Super mod: AI rules round 19; engine items (op 65 delayed snapshots, Touken clan 27 emblem table overrun) after proof.
**Can wait / come back to:**
8. Legion heart pick for the player (user said YES; port of the Super mod's FIX44-1, replaces our stopgap) - after sleeves.
9. Vintage Sub Sleeves tab, RP fighters' VS lines (needs a new engine hook), H: tester install (only on the user's yes),
   system PATH fix (user runs `output/tools_fix/fix_path_devkitpro.ps1` as admin), frozen-cache clean-up, G audit report.

## The user's standing rules (memory has each)
- Never launch the game; the user tests in game. Never touch the real Steam folder (E:).
- Nothing outward (PRs, Discord, sends) without the user's yes. **The author's cards are NOT ours: we touch them ONLY when the
  user asks** (memory feedback-author-cards-not-ours). The author's numbers win every clash.
- Deletes only to the Recycle Bin; the 6-zip rule in Tester Pack is standing. Commit nothing unless asked.
- CPU AI must play like a PLAYER: player-like rules ship unless the paired lists test gives z < -2 (feedback-ai-plays-like-a-player).
- Standing yes for builds and I: installs (only with the game closed; check `tasklist` first). Heavy jobs through `tools/lane.py`
  (2 heavy + 2 light slots), in a visible Terminal tab. Keep RAM low. Python = `C:\Python314\python.exe` (a bare `python` is
  devkitPro's broken msys2 copy).
- Short, plain replies; the user follows over Remote Control. Credit "Tristen". Keep the user's email private.
- Lessons from this round: one build at a time, and only once every hand-in for it is in (no mid-build restarts); a hand-made
  lock left by a dead job blocks lanes (lane.py now clears dead pids and matches only targets=); never claim/read I: during an
  install; check a hand-over's numbers yourself before shipping (the 1.8.41-T RP rows bug came from unchecked wiring).

## AGREED 2026-12-04 afternoon (new commander, user: "rebuild the team, goal = speed and accuracy")
- Gone from the app: card-fixer-1203b, card-fixer-2, vgsim-lead-2 (notes on disk are the record). rp-watch-pass saved + closed
  (crash cause + round 19 in `output/rp_vintage_decks_20261202/port/HANDOVER_1844.md`). Super mod session saved (its STATE file in
  `F:\DD2 Super Mod Data\00_comparison\STATE_AND_NEXT_STEPS.md`).
- Crash cause: retail Common_StandTrigger throws (function_trigger.lua:736 SetWeight nil); our stand_rested.lua (since 1.8.42)
  calls cur() bare -> kind 14 asked forever -> hang. Not a 1.8.43 rule.
- Team: ai-lead `local_017dbcf3` (1. crash hot-fix -> AI files only into I:, 2. round 20 + 1.8.44 AI port list);
  card-fixer `local_bea0c283` (new user bugs: Chronojet Z drop-bind Stride cost, Luard Ritual X dead, Silvest PR/0076 CONT
  removal (G errata, user asked), Ideal Ego Messiah G-EB03/009 Super FIX55-3; then the 8 queued builds; owns sets/source/
  test_mods/engine/src + tools/vgsim core); sleeves-decknames `local_02dfbbb4` (freeze bench_sdn, PACK-READY, then Legion heart
  pick). No vgsim lead for now (oracle / C++ cards wait). Commander packs 1.8.44-T once ALL hand-ins are in, then installs on I:.
- sleeves-decknames saved 12-04: bench_sdn round 2 built (vintage Sub Sleeves tab + EG/token/sleeve picks follow a re-saved deck), self-test 0 failed (tristen 659FDB83, tester 87293ECD); not pushed, vt not bumped. Rides in 1.8.44-T.

## 1.8.44-T hand-ins (commander pushes/builds only when ALL are in)
- [IN 12-04] sleeves-decknames bench_sdn: csleevesub.c (new), cpudecknames.c (new), cpuversion.c; addon make_addon_engine.py
  (hunks into his egalt.c / skins.c / vgdd2_engine.c), addon_fighters.py. Push at pack time: `lane.py bench push sdn` (both kinds
  must say "pushed"; main's 3 files unchanged since bench base). Self-test 0 failed both profiles, 35 new checks; vt bump changes
  sha1 (bench 659FDB83 / 87293ECD). Log lines: "csleeve: art picks follow a saved deck on; vintage decks' Sub Sleeves tab on",
  "csleeve: custom SUB sleeves: ... entries on, fights on", "cpu deck names: ...". 7 in-game checks in sleeves_decknames_20261203.md.
- [WAIT] ai-lead: crash hot-fix (I: AI files) + round 20 port list.
- [WAIT] card-fixer: 4 new bugs + 8 queued builds, PACK-READY per set.
- [OPEN] vgsim-lead (user: 'vgsim must be one to one with our exe'): start was refused over Remote Control; brief ready in notes/handoffs/brief_vgsim_lead_20261204.md. Until it runs, card-fixer holds vgsim core (lua_ai.py = ai-lead).
- [IN 12-04 ~22:00] sleeves-decknames bench_heart = Legion heart pick (FIX44-1 port): gunits.c only, TWO trees: engine/src via
  `lane.py bench push heart`; output/engines/engine_g_test/gunits.c = copy bench_heart/gtest/gunits.c if main still equals
  bench_heart/.base_gtest/gunits.c, else merge (5 pieces, sleeves note section 4). Self-test 0 failed, 10 new "heart pick:" checks.
  Stopgap patch_legion_heart_pick_auto_20261122.py OBSOLETE (never re-run). Log: "the heart select (2 hearts) opens the card list",
  "player 0 picked heart N ... (action 1948)". vgsim mirror: sleeves does it in its bench (hand-in), commander pushes.
- Deadline moved: user extended to 06:00; hand-ins by 01:00, one build after. Author big patch checklist: author_patch_ready_20261204.md.
- 12-05 01:15 decision (commander): 1.8.44-T ships WITHOUT Luard Ritual X (G-BT14/008), Gehourakan (G-BT11/018), Mukuro
  (G-BT12/002) = new engine work, first in the next pack. card-fixer gc1.c (engine_g_test): Chronojet P2 vs Heartblaze + action
  918 player arg (all "+N for each X" rows dead in game: Great Flash Iseult, Abd Salam, Thunderstrike, Thavas) IN if green.
  New cut-off: PACK-READY 03:00, build 03:00-04:30, install before 05:00.

## TEAM RULES (user, 2026-12-05 morning)
1. One worker owns each fix from start to finish: find, fix, test, install.
2. Small fixes go into I: as soon as they pass, not saved for a pack.
3. Short work steps, so messages get read in minutes, not hours.
4. Fewer sessions, and nothing urgent on slow background helpers.
