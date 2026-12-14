# active-memory handoff: g-engine-2 (C3 engine writer) — DZ-BT13.1.0 port + C3 pieces

**Handoff #1** · 2026-11-28 · Lineage: #1 (2026-11-28): g-engine-2 ported our engine onto the author's DZ-BT13.0.5 (pushed), applied the +1000 renumber, did AUTO_KNOWN 950 + G guardian package + C3 add-on pieces, re-ported everything onto DZ-BT13.1.0 in the bench; push waits on adopt-13's 1.8.28-T RESULT.

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** be **g-engine-2**, the ONLY engine writer of the C3 team (VGDD2 fan mod, `I:\Dear Days 2 Modded`): keep our dinput8 engine pieces on the author's newest package (now DZ-BT13.1.0, his engine 10.6.241) and build the C3 engine pieces.
- **Done looks like (current job):** push our 13.1.0 bench to main after adopt-13's 1.8.28-T RESULT: self test 0 on both profiles, the 3 gate strings, both sha1s, suite by name, gate fix `v in (968, 1968)`; then phase-2 queue.
- **Why:** user order "13.1.0 before C3"; then ALL of C3 in Tristen's pack on I:.

## 2. About the user (as relevant to this work)
- Owner of the VGDD2 (Cardfight Vanguard Dear Days 2) fan-mod project; plays/tests in game on I: ("Tristen's Pack"); testers get H: zips.
- Work is run by a team of Claude sessions; commander session approves pushes. Credit shared packages as "Tristen".

## 3. Style & communication
- **Language:** English.
- **Tone:** direct, plain words; short sentences.
- **Reply length:** short; lead with the result/sha1/status.
- **Formatting:** bullets/tables; exact numbers and paths; code in backticks.
- **Working style:** smallest complete change (ponytail mode); bench first; report to commander via SendMessage; long jobs in a visible Terminal tab.
- **Avoid:** blind build loops, vague "done" claims, touching main without OK.

## 4. Hard rules (word for word where given)
1. "Never launch the game." (Say "checked by the tools", not "no game launched".)
2. Only the commander edits the board `notes/sets/g_era_status.md`.
3. "The author's numbers always win clashes; ours get renumbered. The user's decks and saves are kept."
4. "Heavy jobs go through `tools/lane.py` (2 heavy 6 GB + 2 light 1.5 GB) in a visible Terminal panel tab." Commander: use the SECOND heavy lane only while adopt-13 holds the other.
5. "No python3 in Bash. No Japanese in PowerShell args. Deletes go to the Recycle Bin. At most 6 zips in Tester Pack."
6. "Commit nothing unless the commander says so."
7. Push approval needs: bench fights (engine-C-only changes: accepted without), self test 0 failed, sha1 (both profiles), main suite compared BY NAME vs baseline (967 tests, the same 6 standing failures by name, 0 errors).
8. Anything outward (PR to the author, Discord) needs the user's yes, asked through the commander.
9. "Don't touch tools/addon or main until adopt-13's 1.8.28-T RESULT is in."
10. "If the P3 hook clashes with his hooks twice, stop and report; no blind loops." (general: stop after 2 failed build cycles)
11. Every I: DLL (incl. G in-game test DLLs, sheet T1-T5) comes from the add-on build path (make_addon_engine) with all pieces.
12. Don't add git auto-fill to make_addon_engine (commander).
13. Never use the folder `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.0.5` as 13.0.5: it was overwritten with 13.1.0. Clean 13.0.5 = `Tester Pack\_clean_base_DZ-BT13.0.5`.
14. G pieces behind DD2_G_TEST + own flag; GC1_KW_GATE never in the add-on (his ms3_kw_active owns that jump).
15. Never sed -i CRLF files (use python bytes / Edit).

## 5. Corrections log
| # | Claude did | The user / commander wanted |
|---|---|---|
| 1 | Proposed renumber to 2000+ | +1000: 9NN -> 19NN, history 370 -> 1370 (commander FINAL) |
| 2 | Proposed full drop of buddyfight.c | Leave it compiled but unreachable; don't spend 10 more hunks |
| 3 | Suggested adopt-13 point AUTHOR_PACKAGE_DIR at bench `pkg1310` | No: its data junction goes to the PARTIAL update package; 1.8.29-T builds on `Tester Pack\_clean_base_DZ-BT13.1.0` (13.0.5 clean + 13.1.0 update on top) |
| 4 | Offered git auto-fill of missing .c in make_addon_engine | Don't add it |
| 5 | Planned shop tiles 103-112 without G-RC01 | G-RC01 now has art: tile 103, others 104-113 |
| 6 | Ported first onto 13.0.3 | Port onto 13.0.5, then re-port onto 13.1.0 (user order "13.1.0 before C3") |
| 7 | Bench vgsim was stale | Never push a stale bench vgsim: park it, recreate fresh (`lane.py bench new genginee vgsim`) |

## 6. Decisions
| Decision | Why |
|---|---|
| Our engine numbers in his DZ-BT13 blocks +1000 (actions/events 9NN->19NN, history 370->1370); Buddyfight 922-943 not mapped | author first; ids-sprites owns the map json |
| KW_OPEN = ((50, 99), (146, 255)); Harmony 46->146, marker 47->147 | his 46 Fantome Skill, 47 Rebirth (13.1.0 vgr_flip) |
| Buddyfight row dispatch cut (BUDDYFIGHT = False, 23 lines asserted), file stays compiled | parked set, no rows use it |
| exfmt.c + legion.c are HIS files now (+ our vr_write_key line; + his dzbt11_e4 perx line in our G copy) | his v10.6.221 ranked ban / v10.6.212 voice claim were being dropped |
| HIS_REVIEWED pin guard on every whole-file copy | port trap |
| Guard `our_numbers_outside_his_blocks` (parses "Numbers of " headers) + `selftest_lists_pieces` (csleeve/egalt/pr04/speed) | commander |
| gc1.c cost hook chained behind his E5 detour on 0x1402dbad0 | both are post-call wrappers |
| SHOP_ROWS ours from 76; C3 Tristen tiles 103-113 | his 75 = DZ-BT13; C3 English release order |
| Badge: our source writes {i:60}, mapped by name -> 64 on 13.0.5, 65 on 13.1.0 (his 64 = Rebirth) | our_badge_code |
| "Merge the G fork" = build-time combine is enough; engine_g_test left as is | commander |
| G guardian package rides along in the next push (FC04 needs it) | commander |
| Keep tile 113 (G-BT13); adopt-13's make_tester_addon drops tiles of C3 packs not handed over (VGDD2_ADDON_C3_READY) | adopt-13 |

## 7. Changed / rejected
- Renumber target 2000+ → +1000 (19NN / 1370)
- Base 13.0.3 → 13.0.5 → 13.1.0
- Commander #4 `local_550abfd4-...` → #5 `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4`
- C3 tiles 103-112 (no RC01) → 103-113 (RC01 first)
- ❌ full Buddyfight removal (too many hunks)
- ❌ git auto-fill in make_addon_engine
- ❌ pkg1310 as adopt-13's package dir
- KW_OPEN (46,99),(200,255) → (50,99),(146,255)

## 8. Data & facts (exact)
**Current bench builds (13.1.0, his 10.6.241):**
| Profile | ADDON_VERSION | sha1 | self test |
|---|---|---|---|
| tristen | vt78 | c063e9b370b64ec238d622700f6e39a2c837bce4 | 0 failed, 3 gate strings |
| tester | vt79 | 778cea1b6362f96a470a6a46484f29c7eb1e3868 | 0 failed |
- Gate strings in tristen dll: "913 IS:", "963: two for each", "968: FightActStride built".
- Bench suite (vgsim): 978 ran, same 6 failures + 1 bench-only path error (test_donor_recheck BoardFile wants scenario/scenario.py).
- Standing 6 failures BY NAME: engine_parity built_addon_dlls_self_test / every_build_has_every_piece / marker_check_bites / tristen_pieces; fc02_new Ciao returned_by_a_rear_guard_effect; interp Coverage every_implemented_code_has_a_test.

**Already PUSHED to main (2026-11-28 ~01:30, 13.0.5 port + renumber):** make_addon_engine.py sha1 ba7dc532af523c3049c6e3f082542a714d58e88b, addon_gpieces.py 0fbcf744; donor_bt10_111 declare.c/gunits.c/pr04.c/vgdd2_engine.c; engine_g_test gc1.c/gunits.c/vgdd2_engine.c (backup bench_genginee/engine_g_test_main_before_renumber13); test_engine_parity marker GU_ACT_HEART_BOTTOM 1965. adopt-13 later bumped main to vt78/vt79, TESTER_VERSION 1.8.28-T / 1.8.28.

**Number map** `Modding Stuff/output/backups/renumber_author_1303_20261127_152516/number_map.json` (keyword entries in `notes/donors/dzbt13_number_map.json`):
- actions 944-953, 955-957, 960, 961, 963-966, 968-970 -> +1000; events 950-955, 958-962 -> +1000 (941-949 stay); history 370 -> 1370.
- NOT moved: gc1 dynamic numbers 950-964, store kind 950, statuses 590-594/620/621, filters, conditions.

**His DZ-BT13 blocks:** actions 920-969, events 950-999, statuses 650-674, conditions 1500-1549, dynamic 260-284, history 370-394, filters 260-284, select places 86-95, cost places 100-109, zone lows 0x120-0x129, event high 0x117-0x11B, keyword 46.
**His 13.1.0 new:** vgr_battle actions 970-972, events 1000/1001, cond 1550, number 290; vgr_flip (worker B) events 1005-1009, cond 1555-1559, actions 975-979, statuses 685-689, dynamic 293-294, history 398-399, filters 290-292, place 96, header keyword 47 [Rebirth].

**Our new numbers:** event 1963 (G guardian discard cost), filter 919 (is a G guardian = no Stride row); action 1963 = gunits Artiom (different space).

**C3 Tristen SHOP_ROWS (tile, code, VP, tab):** 103 G-RC01 200 10; 104 G-CHB01 200 10; 105 G-CHB02 200 10; 106 G-BT10 200 9; 107 G-CHB03 200 10; 108 G-FC04 200 10; 109 G-CB05 200 10; 110 G-BT11 200 9; 111 G-BT12 200 9; 112 G-CB06 200 10; 113 G-BT13 200 9. No TD11-15 / LD03 tiles. adopt-13 confirmed match.

**C3_FLAGS (Tristen):** GC1_P3, GC1_P7, GU_ULTIMATE, GC1_913_IS, GC1_GZ_COUNTS, GU_STRIDE_EFFECT.

**13.1.0 source facts:** update folder `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.1.0-update-from-DZ-BT12.1.0\source\engine` is PARTIAL (117 files; 26 .c missing e.g. packfilter.c, declare.c). Full = upstream commit 54d4a3bc (authors_repo `Modding Stuff/authors_repo/VGDD2-Fan-Mod`), 155 files. Method "13.0.5 clean + update on top" = git: 148/148 source files equal, only generated headers bigrooms_sites.h / searchfold_table.h absent (make_addon_engine fetches them: bigrooms 29e8b4c, searchfold 3299818b).

## 9. People, terms & names
- **People / sessions:**
  - Commander #5 = c3-commander-5 `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4` (report here; approves pushes)
  - adopt-13 `local_3cd7e95e-b999-46c3-8013-9a1cb5053921` (packs 1.8.28-T / 1.8.29-T, installs on I:)
  - ids-sprites `local_bfafc52e-a69f-40d7-be2a-272494a7b065` (number map owner, vgsim map side, badges)
  - bug-desk-3 `local_ab66152d-b6a6-4730-92c3-927f9f1281f2` (declare.c Magus fix, merged into my bench)
  - c3-builder-b-2 `local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4` (FC04, G-BT11; waits for G guardian package)
  - c3-builder-a-2 `local_3bc6ee29-6d6d-4478-966e-82bf55584aee`
  - Tristen = the user's credit name.
- **Terms:** "his/he/the author" = original mod author (Shonagon-Sei, VGDD2-Fan-Mod); vt = add-on engine version; Tristen profile = I: pack (VGDD2_ADDON_PROFILE=tristen), tester profile = H: testers; bench = `Modding Stuff/bench_genginee`; RESULT = adopt-13's install result line; C3 = G sets of 2017.
- **Names in use:**
  - `tools/addon/make_addon_engine.py`, `tools/addon/addon_gpieces.py`, `tools/addon/make_tester_addon.py` (gates gate_913_is / gate_gz_counts / gate_stride_effect)
  - bench copies: `bench_genginee/addon`, `bench_genginee/engine` (= mods/shared/native/donor_bt10_111), `bench_genginee/engine_g` (= output/engines/engine_g_test), `bench_genginee/vgsim` (fresh)
  - `bench_genginee/port13_dry.ps1` (builds both profiles into `bench_genginee/out13/{tristen,tester}` + self test + sha1; heavy lane; pkg = bench_genginee/pkg1310)
  - `bench_genginee/run_bench_suite.ps1`, `bench_genginee/run_main_suite.ps1`, `bench_genginee/apply_engine_map.py`, `bench_genginee/scan_kw47.py`, `bench_genginee/check_950_real_rows.py`, `bench_genginee/peek_fc04.py`
  - env: DD2_ENGINE_SRC, DD2_GTEST_SRC (my new override in addon_gpieces), VGDD2_ADDON_PROFILE, AUTHOR_ENGINE_SRC
  - Template (I'm its only writer): `sets/g_bt01/_data/import_super.py`
  - Shared notes: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf\g-engine-2_port13_20261127.md`

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| 13.0.5 port + renumber | PUSHED | main (make_addon_engine ba7dc532) | done |
| 13.1.0 re-port (all pieces + C3 + G guardian + tiles 103-113) | built, bench only | bench_genginee (addon/engine/engine_g/vgsim) | push after RESULT |
| C3 add-on pieces (flags + hunks 958-964, 1968, 1969/1970, P7 place 39) | built, bench | bench addon_gpieces.py | in the push |
| G guardian package (event 1963 + filter 919) | built, bench; template part on main | bench engine_g gc1.c, addon_gpieces, vgsim engine.py/interp.py + tests/test_gguard_package_20261127.py; main sets/g_bt01/_data/import_super.py | in the push; B-2 then copies template into g_fc04 copy + re-imports FC04/025-072 |
| AUTO_KNOWN 950 fix | done in template (main) | import_super.unknown_numbers + test | 11 C3 set copies still old (OK'd to patch: g_bt10, g_bt11, g_bt12, g_cb05, g_cb06, g_chb02, g_chb03, g_fc04, g_td13, g_td14, g_td15) |
| make_tester_addon gate_stride_effect | NOT done | main tools/addon | change `v == 968` to `v in (968, 1968)` after RESULT |
| _clean_base_DZ-BT13.1.0 file check | waiting | adopt-13 sends path | compare its source/engine to bench_genginee/pkg1310 (git 54d4a3bc) |
| Stale vgsim bench | parked | bench_genginee/_vgsim_stale_20261127 (+ _base_vgsim_stale_20261127) | can be removed later (junctions inside: rmdir junctions first) |

## 11. Next steps
1. **Next action:** wait for adopt-13's 1.8.28-T RESULT message (also check `_clean_base_DZ-BT13.1.0` source/engine vs `bench_genginee/pkg1310/source/engine` when adopt-13 sends the path).
2. After RESULT: `lane.py bench pull genginee` (3-way, check no conflicts), rebuild with `port13_dry.ps1` (pkg should then be adopt-13's `_clean_base_DZ-BT13.1.0`), confirm self test 0 both + 3 gate strings.
3. Edit main `tools/addon/make_tester_addon.py` gate_stride_effect: `v in (968, 1968)`.
4. Send push request to commander #5: both sha1s, self test 0, suite by name (run_bench_suite / main), what goes to main (engine + addon + vgsim + engine_g -> engine_g_test copy with backup).
5. On OK: `lane.py bench push genginee`, copy bench engine_g gc1.c/vgdd2_engine.c (+gunits.c if changed) -> output/engines/engine_g_test with backup; run main suite by name; reply "PUSHED" + main make_addon_engine sha1; ping c3-builder-b-2 that the G guardian package landed (FC04 re-import).
6. Patch the 11 C3 import_super copies with unknown_numbers (OK'd).
7. Phase-2 queue: Delete keyword → answer builder A's end-phase question (does the end-phase path skip state 5 / 231?) → D does-not-retire (CHB02/037) → ranked list → vgsim Dominate gaps (dominated_attack resolves battle before 302 triggers; no battle record so cond 140 false; test tests/test_dominated_302_20261127.py) → G-TD12/013 #2 Augury Maiden, Ida (two chosen units carry each other's card name until end of turn; Super action 908).
8. Own the G in-game test sheet `notes/sets/g_ingame_test_sheet_20261126.md` (T1-T5).

## 12. Open questions ⚠️
- Which package dir to use for the final build: adopt-13's `_clean_base_DZ-BT13.1.0` (once it exists) — commander wants that, not pkg1310. Until it exists, bench builds use pkg1310.
- None else.

## 13. Re-attach checklist
- Nothing to attach: all files live under `I:\Dear Days 2 Modded`. Read the shared note `side-session-notes\local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf\g-engine-2_port13_20261127.md` and `Modding Stuff/notes/handoffs/team_briefs_commander4_20261127.md` (Common rules + g-engine-2 section).

---
<sub>Audit: 13/13 sections · 15 rules · 7 corrections · 60 data points · secrets removed: none found · generated by active-memory</sub>
