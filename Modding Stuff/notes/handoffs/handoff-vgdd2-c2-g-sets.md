# active-memory handoff: VGDD2 C2 G-era sets + vgsim

**Handoff #1** · 2026-11-18 · Lineage: #1 (2026-11-18): C2.3 (G-BT06 / G-TD08 / G-SD01) built; C1 sets re-tested; many vgsim checker + Lua-AI host fixes; 3 of 6 G-BT06 INEXACT rows made exact; engine pieces E16-E21 left

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** keep building the C2 (G 2016) G-era sets of Cardfight!! Vanguard Dear Days 2 as vgsim-only TEST mods, in English release order, and improve vgsim (the project's own rules engine / bug finder) at the same time.
- **Done looks like:** each set built, vgsim-checked (coverage, scenario, negatives, fights, hunt), line-by-line audited with every row "ok" or an honest INEXACT label; nothing installed until the user says so.
- **Context:** project root `I:\Dear Days 2 Modded`, workbench `I:\Dear Days 2 Modded\Modding Stuff`. Full persistent memory is in `C:\Users\finst\.claude\projects\I--Dear-Days-2-Modded\memory\MEMORY.md` (loaded automatically each session).

## 2. About the user (as relevant to this work)
- Modder of Vanguard Dear Days 2 (PC); plays and tests in game themselves; Claude never starts the game.
- Works with several Claude sessions at once (a CPU-AI session "AI deck brainstorming and setup", a bug-hunting session) that share vgsim; user: "all of you should be working together and building on each other".
- Sometimes on Remote Control (phone): keep closing messages self-contained.

## 3. Style & communication
- **Language:** English.
- **Tone:** direct, plain words; Ponytail mode ULTRA is active ("lazy senior developer": smallest complete change; question parts of a request the need does not justify; end replies with what was skipped / not checked and any risk).
- **Reply length:** short-to-medium; tables for findings; say what is verified vs not.
- **Formatting:** markdown, tables for per-set results; no emojis needed.
- **Working style:** keep going on the task without stopping for permission on routine steps; one heavy job (fights) at a time; give short progress lines during long runs.
- **Avoid:** guessing (label INFERRED / INEXACT honestly), touching the real game, installing, big rewrites of shared vgsim files.

## 4. Hard rules (word for word)
1. Never touch the real game folder `E:\...\steamapps\common\VGDD2` (read-only use of `I:\Dear Days 2 Author\VGDD2.exe` for engine self tests is fine).
2. Never launch the game for tests; all testing in vgsim. Say "checked by the tools", not "no game launched".
3. Test mods stay in `Modding Stuff/output/test_mods/` (never `mods/`); G engine test pieces only behind `#ifdef DD2_G_TEST` (engine at `output/engines/engine_g_test`); install nothing without the user's OK.
4. Release pipeline when the user OKs an install: `I:\Dear Days 2 Author` (Tristen's pack, alpha) -> `H:\DD2 Tester pack` -> GitHub PR; "everything we add goes in order of english release"; sets and RP fighters DLC-style.
5. User 2026-11-18: "as you work on sets u run them tho vgsim and impove vg sim at the same time".
6. User: "Keep improving vgsim bug finding is the other one useing it" -> small exact edits only in shared vgsim files (`tools/vgsim/*.py`); other sessions use vgsim.
7. RAM: heavy Python via `tools/capped.py --mb N` (5000 for builds/fights), workers -j 4, one heavy job at a time.
8. No `python3` in Bash (Windows Store stub hangs); use `python -E -X utf8`. Use `cmd.exe` with full path for .bat (bare `cmd` hits msys2).
9. Old printed text wins over errata (DingDongDB "Updated:" text -> printed text from scans / original JP face).
10. Do not spawn subagents unless asked.

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Said G-BT06 had 7 INEXACT rows | It had 6 (016, 048, 077, 079 #0, 083, 090) |
| 2 | Left 6 G-BT06 rows INEXACT and moved on | "7 INEXACT u need to do those then": make them exact (engine pieces if needed) |
| 3 | Treated vgsim fixes as separate work | Run every set through vgsim and improve vgsim at the same time |
| 4 | Used the official G-BT06/015 EN face (has a big "UPDATED" stamp) | User supplied a clean face (G-EB03/Re:01EN print, same art + old text); now used |
| 5 | Read vgsim coverage "zone low 60 / 72" as hex | They are decimal: 0x3C and 0x48 |

## 6. Decisions
| Decision | Why |
|---|---|
| C2.3 = G-BT06 + G-TD08 + G-SD01, built as test mods 0.1.0 | schedule C2.3 (Mar 2016) |
| G-BT06/015 Break-pass text = original JP face gbt06_015.png: no "grade 3 or greater", "choose up to one", shield 10000, no damage-check draw | original printing found |
| TD08/001 Bandit Rum old text = scan #22 + JP face gtd08_001 (not gtd08_001up) | DDB "...up" image = errata face |
| G-SD01 is EN-only: rows via POOL_ALIAS to reprints / promos (PR/0440, PR/0281, PR/0271); JP names/text from the reprinted card | no JP printing |
| Importer maps (all 23 `sets/g_*/_data/import_super.py` copies): Bloom sub-event 3 -> event 64 + filter 1 own id; Super cost type 3 on deck (0x19) -> type 12; "gets {ACT}" grants 88 -> 363; save every raw row of a matched card; FLAG any select place not in 0-15/20-35 and any zone low no card of ours uses | Super-only meanings were passing silently |
| vgsim: rows given with action 363 are usable ACTs (Engine._act_row); action 254 (status 128 AllBattleVCAndSelectRCUnit) implemented; glint check L8 (ACT given with 88) | exe-backed by retail rows |
| Nemuel G-CB01/014 #1 searches deck zone 0x5004D (same name as the triggering card, exe case 77) instead of 174 + 0x7F | 0x7F reads the select list; nothing was chosen |

## 7. Changed / rejected
- G-BT06/015 "choose one of your vanguards" (from BT07/BT08 scans) -> "choose up to one" (original BT06 JP face)
- G-SD01/001 #3 / G-BT06 rows: "text-only, move on" -> make exact with engine pieces (user)
- Hoop Master place 40 / Flying Peryton place 43: passed as-is -> exe place 2 / 3
- ❌ Skipping the BT06 SR04/SR05 SP prints (as G-BT05 skipped SR02) -> make_sp now finds mains in vintage sets (EB11/002, EB11/003)
- ❌ Exact replay of the CPU-AI session's failing fights (vgsim changed; not deterministic) -> hunt the same matchups instead

## 8. Data & facts (exact)
| Set | Folder (sets/) | Ids | Status |
|---|---|---|---|
| G-BT06 Transcension of Blade & Blossom | g_bt06_transcension_of_blade_and_blossom | 22321-22424, SP 22441-22465 (SR04/SR05 = 22464/22465 from EB11/002/003) | built 0.1.0; 7,800 fights 0 crashes; coverage 246/250; NOT rebuilt since today's 048/077/090/018 fixes |
| G-TD08 Vampire Princess of the Nether Hour | g_td08_vampire_princess_of_the_nether_hour | 22471-22489 | 0.1.0, audit 27 ok / 0 INEXACT, 600 fights 0 crashes |
| G-SD01 Odyssey of the Interspatial Dragon | g_sd01_odyssey_of_the_interspatial_dragon | 22491-22506 | 0.1.0, 19/19 rows, 600 fights 0 crashes; 001 #3 text only (E14) |
- New name parts: Diablo 474, Ghostie 475, Barcgal 476, Flogal 477 (next free G part 478).
- G-BT06 Super-pool ids used: Llew 26166, Red-leaf 26340, Lizbeth 26401, Hoop Master 12521 / S10 26411, Signal Snake 26379, Artilleryman 26377, Mephisto 26163, Nightstorm 26381, Headstart 26388.
- Our ids: Blaster Blade (BT01/002) 15001; Beast Deity part 162; Victor part 419; Dream-spinning Ranunculus Ahsha G-BT04/010 = 20750 (S08 = 20868); Shadow Army token D-BT01/T01 = 1120, DZ-BT07/T02 = 8326.
- New G-test engine condition: 1079 "this unit is NOT hollowed" (gc1.c; route `kind >= 1071 && kind <= 1079` in vgdd2_engine.c line ~1398); self test 0 failed vs `I:\Dear Days 2 Author\VGDD2.exe`.
- Build G test engine: PowerShell `$env:CL = "/DDD2_G_TEST"; & "$env:SystemRoot\System32\cmd.exe" /c "\"<engine_g_test>\build.bat\" test"` then `.\build\selftest.exe "$PWD\dinput8.dll" "I:\Dear Days 2 Author\VGDD2.exe" "$PWD\build\selftest.log"`.
- G-BT06 INEXACT now: 016 Mephisto, 079 #0 Artilleryman, 083 Nightstorm (+ 018/S10 Hoop Master "open front RC only"). Text-only: 001/099 hidden (CONT 912), 007/S05 hidden (443), 021 Thuria, 058, 079 #1 (983), 081 Signal Snake (flagged low 0x48), 104 Twitterun.
- vgsim full suite: 714 tests OK (2 skipped) after today's edits.
- C1 re-test (G-LD01..G-TD07, 9 folders): ~11,000 fights 0 crashes; after checker fixes all negatives pass.

## 9. People, terms & names
- **People:** Tristen = credit name for shared packages; "the author" = upstream VGDD2 fan mod author (private repo Shonagon-Sei/VGDD2-Fan-Mod); CPU-AI session = local_dce46582-a2ed-4785-8d44-e496288455ed ("AI deck brainstorming and setup").
- **Terms:** Super mod = DD2 Super mod (source of draft rows, `super:<id>#<n>`); INEXACT = row works but not exactly as printed; text-only = text row, no effect; board = `notes/sets/g_era_status.md`; backlog = `notes/sets/g_era_engine_backlog.md`.
- **Names in use:** `tools/mod_pipeline/run_set.py SET 0.1.0 --no-legion [--only build|vgsim] -j 4`; `tools/mod_pipeline/g_grants.py` (end-of-turn rows given to called units); `tools/mod_pipeline/g_new_parts.py`; `sets/<set>/_data/{make_specs,import_super,hand_encodings,fix_texts,make_sp,audit_lines}.py`; audit needs `VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=<mod>`.

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| G-BT06 hand rows | 048, 077, 090, 018/S10 fixed today | sets/g_bt06_.../_data/hand_encodings.py | rebuild + rerun vgsim + audit verdicts (audit_verdicts.json not written yet) |
| G-BT05/037 Flying Peryton | place 43 -> 3 | sets/g_bt05_.../_data/hand_encodings.py | rebuild G-BT05 |
| G-FC02/028 Dehtail | flagged (place 44) | — | engine piece E21 |
| G-CB01 | rebuilt; Nemuel verified (2 to hand) | output/test_mods/vintage_g_cb01 | new select zone 0x5004D is "unseen" in retail (exe-reading only) |
| G-BT04 | rebuilt (ACT grants 363; 036 text colon fix) | output/test_mods/vintage_g_bt04 | — |
| Engine pieces E16-E21 | not started | notes/sets/g_era_engine_backlog.md | see section 11 |
| vgsim edits today | done, suite 714 OK | tools/vgsim/{engine,interp,scenario,lua_ai,glint}.py, tests/test_act_grants_20261118.py | — |
| Board rows C2.3 | partly updated | notes/sets/g_era_status.md | update after rebuild |
| Memory | g-era-sets-run.md updated with today's lessons | memory folder | add 1079 / E16-E21 / Super-only place+low flagging |

## 11. Next steps
1. **Next action:** build engine piece E20 (Mephisto G-BT06/016 "one card for every two face-up magia" = a numbers-hook dynamic value: face-up G zone cards with keyword 28 / 2) in `output/engines/engine_g_test` (DD2_G_TEST) with a self test + vgsim mirror; then E16+E17 (Artilleryman: any rear-guard into soul event; zone low "same grade as the triggering card" via 0x1400b1de0, dzbt11_e5.c pattern), E18 (Signal Snake: same grade as revealed card), E19 (Nightstorm: RC this unit is not on, place hook), E21 (FC02/028).
2. Rebuild G-BT06 and G-BT05 (`run_set.py ... 0.1.0 --no-legion -j 4` under capped.py), rerun vgsim, write G-BT06 audit_verdicts.json.
3. Update board + memory; then C2.4 (G-SD02 + G-LD02, folders exist).

## 12. Open questions ⚠️
- G-FC02/028 place 44 ("your opponent's RC with a rear-guard"): map to exe place 14 on the opponent side, or build E21? (unresolved)
- Token printing rule (vgsim `interp.token_print`: same-named token from the calling card's set) is INFERRED, not exe-confirmed.

## 13. Re-attach checklist
- [ ] Nothing required: all files are on disk (this handoff: `Modding Stuff/notes/handoffs/handoff-vgdd2-c2-g-sets.md`; clean Break-pass face already saved as `sets/g_bt06_.../art/printed/G-BT06_015_en.png`).

---
<sub>Audit: 13/13 sections · 10 rules · 5 corrections · 40 data points · secrets removed: none found · generated by active-memory</sub>

## Update 2026-11-18 evening (session 2: read this after the file above; it replaces sections 10-12)
- DONE (G test engine only, self test 0 failed; vgsim mirrors + tests/test_g_magia_count_20261118.py 8 OK): E16 event 916,
  E17 zone low 0xE5, E18 zone low 0xE6, E19 place 37, E20 dynamic number 950, E21 = place 20 + action 174 (no new piece),
  plus condition 1080 (this ability put a card into the drop) and place 38 (any front RC). Backlog rows updated.
- G-BT06 rows now all exact: 016, 018/S10, 079 #0, 081, 083, 090 (090 restructured: entry cond 321 on step 0, step 1 = 1079).
  Probed in vgsim: Artilleryman retires the same-grade opponent RG, Signal Snake calls the same-grade soul card, Nightstorm
  calls to an RC it is not on, Headstart both branches.
- vgsim fixes: "you may" (mode 0x20) yes = option 0 (no unit was ever hollowed before, retail DZ-SS03 too); action 20 off the
  field writes result type 4; select_cands treats G_REF_LOWS as dynamic; places 20-29 mirrored (action 174 slot = amount).
- Built test mods: vintage_g_bt06 0.1.2 (build only; its vgsim half was running at shutdown), vintage_g_bt05 0.1.3,
  vintage_g_fc02 0.1.1 (both full run: 7,200 fights each, 0 crashes). Suite: 707 tests, only error was test_1080 (fixed after).
- NEXT: (1) rerun `run_set.py g_bt06_transcension_of_blade_and_blossom - --only vgsim --no-legion -j 4` + the full suite
  (another session changed lua_ai.py pick_one meanwhile); (2) rerun audit_lines.py and write G-BT06 audit_verdicts.json
  (not written yet); (3) the "you may"=option 0 fix touches every set: recheck C1/C2 hunts for hollow / mode-0x20 rows;
  (4) board + memory (memory g-era-sets-run.md already has the numbers); then C2.4 (G-SD02 + G-LD02).
- Still text only: G-BT06/079 #1 (power + original power of the soul card; needs a +orig-power action like geb01 913).
- 22:10 result: G-BT06 0.1.2 vgsim rerun done: 7,800 fights 0 crashes, never-completed 18 -> 15; ONE new scenario error:
  "G-BT06/079 #0 error AssertionError: no vanguard" (scenario harness forcing event 916; likely the forced subject is the VC
  holder itself - check vgsim scenario's subject pick for event 916 first). The suite error in that log is the old test_1080
  (fixed and passing after).
