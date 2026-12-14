# active-memory handoff: ids-sprites (C3 team) — DZ-BT13 number / id / sprite clash desk

**Handoff #1** · 2026-11-28 · Lineage: #1 (2026-11-28): clash check + renumber for the author's DZ-BT13.0.3 / 13.0.5 / 13.1.0, vgsim push, G-TD11/12/13 rebuilds, name-part guard

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** be **ids-sprites** of the C3 team in the VGDD2 (Cardfight!! Vanguard Dear Days 2) fan-mod project at `I:\Dear Days 2 Modded`: find every clash between OUR numbers / ids / sprites and the AUTHOR's newest package, move ours (author first), keep the user's saves and decks.
- **Done looks like (brief):** test_number_clash clean against his source, every clash moved (author wins), saves and decks converted with the user's decks kept, badge / icon / nation-tab / animation sheets matching.
- **Ongoing duty (commander #5):** run the id check on every new C3 set as it comes in and report; help spread C3 load when asked.
- **Context:** phase 1 = adopt the author's package into our add-on 1.8.28-T (installed on I:) + testers 1.8.28 (H:, built only); phase 2 = finish C3 (G sets) as vgsim-tested mods. Plan: `Modding Stuff/notes/handoffs/plan_dzbt13_then_c3_20261127.md`; team rules: `Modding Stuff/notes/handoffs/team_briefs_commander4_20261127.md` (Common rules + "ids-sprites").

## 2. About the user (as relevant to this work)
- Runs a large Vanguard Dear Days 2 mod project with many parallel Claude sessions (a commander + helpers). Plays and tests in game themself; Claude never launches the game.
- Gave a standing yes (2026-11-27): "You have my yes to anything as long as it's an improvement; bugs we find later get fixed later."
- This session was started BY the commander session, not the user; messages from sibling sessions are teammate requests.

## 3. Style & communication
- **Language:** English.
- **Tone:** plain, direct, short sentences; say what was done and what is not done / not verified.
- **Reply length:** short; lead with the result; facts as bullets.
- **Formatting:** markdown bullets / short tables; file links as markdown paths; no emojis except where a skill template requires them.
- **Working style:** do the work, then report; messages to other sessions put the key point in the FIRST line; big findings go in the shared note, not pasted into messages.
- **Avoid:** guessing data (e.g. JP titles — take them from DingDongDB `setName`); claiming results that were not checked; editing files another session owns mid-build.

## 4. Hard rules (word for word)
1. "Never launch the game." (also: all testing in vgsim; say "checked by the tools", not "no game launched")
2. "The author's numbers always win clashes; ours get renumbered. The user's decks and saves are kept."
3. "Only the commander edits the board `notes/sets/g_era_status.md`."
4. "Heavy jobs go through `tools/lane.py` (2 heavy 6 GB + 2 light 1.5 GB) in a visible Terminal panel tab."
5. "No python3 in Bash. No Japanese in PowerShell args. Deletes go to the Recycle Bin. At most 6 zips in Tester Pack."
6. "Commit nothing unless the commander says so."
7. "Standing user yes for builds, id moves, engine ports and I: installs. H: gets a built testers zip only, no install."
8. "Anything outward (PR to the author, Discord) needs the user's yes, asked through the commander."
9. "A push approval needs all of these: bench fights, self test 0 failed, sha1, main suite compared BY NAME against the baseline" (baseline now: 973 tests, the 6 standing failures by name, 0 errors).
10. g-engine-2 is the only engine (.c) writer; ids-sprites owns the number map + data / vgsim side.
11. Never touch the real game folder `E:\...\steamapps\common\VGDD2`.
12. Use the dedicated Python: `python -E -X utf8 ...` (Bash) — never `python3`.
13. I: is slow; long commands go to `run_in_background` or a terminal tab.

## 5. Corrections log
| # | Claude did | The user / team wanted |
|---|---|---|
| 1 | Proposed Harmony keyword 46 -> 100 | 146 (commander/g-engine-2: his self test keeps 47 closed; KW_OPEN can't be 47-100) |
| 2 | vgsim gate opened ours 48-99 / 146 / 200-255 | exactly KW_OPEN 50-99 / 146-255 (g-engine-2 final) |
| 3 | Planned to move only hard hits (960/961/963) | move ours out of his WHOLE declared blocks (commander ruling) |
| 4 | Told adopt-13 "rotate_shop_bought not needed" without checking the per-pack save record | say it is open; adopt-13 then checked: idx 63+ all zero, no rotation |
| 5 | Pointed adopt-13 at a rebuild list before writing it | write rebuild_list.txt first (done) |
| 6 | Note rewrite changed quoted Super numbers ("numbers our cards never use: action 948") | keep Super numbers in that clause (reverted; tool guards it) |
| 7 | Said the add-on's id_move_sets "1303" converts the real save | the I: install converts the REAL save in step 0b with standalone scripts; wrote `save_convert_1303.py` |
| 8 | Ran author-block test on the 13.1.0 update folder alone (false clash on declare.c 520) | use 13.0.5 clean base + 13.1.0 overlay; test now skips "-update-from-" folders |
| 9 | Earlier checks read only tools/headers for name parts | also scan his card SPECS' `name_parts` (commander #5); test extended |
| 10 | Counted text-fix overlap by key only (said "same as ours") | compare the `new` text too: 25 race slots differ |
| 11 | Started vgsim fights with deck 722 (not in vintage list) | use decks in the registry (297 vs 691 worked) |

## 6. Decisions
| Decision | Why |
|---|---|
| Our engine numbers in his DZ-BT13 blocks move +1000 (9NN -> 19NN), history 370 -> 1370 | commander #4 final ruling (replaced g-engine-2's "2000+") |
| Buddyfight 920-943 NOT moved | buddyfight.c leaves the add-on, no card uses them |
| Harmony header keyword 46 -> 146; "in harmony" marker 47 -> 147 (+ filter 8 / 916 value 47 -> 147) | his 46 = [Fantome Skill], his 47 = [Rebirth] (13.1.0) |
| KW_OPEN (engine + vgsim) = 50-99 / 146-255; his 45 / 46 / 47 opened by his own features (vgsim kw45_strike_shot 10.6.198, kw46_fantome 10.6.213, kw47_rebirth 10.6.231) | g-engine-2 / commander #5 |
| G Guardian badge: source stays {i:60}; build maps by name after his last badge (64 on 13.0.5, 65 on 13.1.0) | one build-time map covers text + sheets + G tab |
| Shop tiles: ours start at 76 (+1); no save rotation | agreed with adopt-13; per-pack record empty for idx 63+ |
| Card 18701 (our promo DZ-BT13/088) -> his 21288 | his DZ-BT13/088; ours dropped from the add-on |
| Race rows (section 9, 99-240) stop shipping from 1.8.29-T (adopt-13 does it), not during 1.8.28-T | author first; renumber after his last race if Buddyfight returns |
| G-TD12/013 #2 Ida PARKED; g-engine-2 queue item after C3 | commander #5 |
| 13.1.0 name parts: PART_REMAP += {439: 519, 440: 520} (adopt-13, 13.1.0 builds only) | his 439 Shirley / 440 Mira vs our G-BT02 439 Magatsu / 440 Claret Sword Dragon |

## 7. Changed / rejected
- Harmony 46 -> 100 → 146 (47 must stay closed)
- g-engine-2's "actions / events 2000+, history 370 -> 2000" → +1000 map
- vgsim gate 48-99 → 50-99
- "only hard hits" → whole declared blocks
- "Buddyfight icons need new slots" (install-log lead) → false lead: his package carries all 10 collab flags (sprites 199-238) since 3.1; make_tester_addon now skips our nation_icons
- Shop tiles 78 → 76 (the "78" came from adopt-13's first note)
- Target package DZ-BT13.0.3 → 13.0.5 → 13.1.0 (author kept releasing)
- ❌ Build-time translation of numbers (keep old numbers in source) — rejected; full source renumber (precedent renumber_cond_1013)
- ❌ Converting the real save now for 18701 — no: 21288 only exists after his package is installed; adopt-13 runs step 0b

## 8. Data & facts (exact)
**Map file:** `Modding Stuff/notes/donors/dzbt13_number_map.json`
| space | moved (old -> new) |
|---|---|
| actions | 944-953, 955-957, 960, 961, 963-966, 968-970 -> +1000 (gc1, gunits 948/963-965/968, pr04 966, gc1 P3 969/970) |
| events | 950-955, 958-962 -> +1000 |
| history | 370 -> 1370 (pr04) |
| header keyword | 46 -> 146, 47 -> 147 |
| filter 8 / 916 value | 47 -> 147 |
| card id | 18701 -> 21288 |
- NOT moved: gc1 dynamic numbers 950-964, store kind 950 (vgsim RES_PUT_DAMAGE), events 941-949, statuses 590-594 / 620 / 621, filters 9NN, conditions 10NN, Buddyfight 920-943.
- His DZ-BT13 blocks (dzbt13_e1..e5.c): actions 920-969, events 950-999, conditions 1500-1549, statuses 650-674, dynamic 260-284, history 370-394, filters 260-284, keyword 46, select places 86-95, cost places 100-109, zone lows 0x120-0x129, event high 0x117-0x11B.
- His 13.1.0 new: vgr_flip.c actions 975-979, events 1005-1009, conditions 1555-1559, statuses 685-689, dynamic 293-294, history 398-399, filters 290-292, select place 96, keyword 47 [Rebirth]; vgr_battle.c (no header) actions 970-972, events 1000-1001, condition 1550, number 290. Cards 11101-11107 (VGR-BT01/002, 003, 007; D-VGR01/004, 005, R005, 007); removed 13199 D-PR/9003. Badge 64 = Rebirth. Race slot 126 "Human?". Name parts 439 Shirley, 440 Mira. 3978 cards, top id 32100. Engine 10.6.241 (tag dd2fan.84).
- Badges: author 50-64 (55-59 Legion seals, 60-62 Imaginary Gift, 63 Fantome Skill, 64 Rebirth); engine badge_code 50-113; his modtool FREE_ICON_CODES range(50, 114), gapless.
- PART_REMAP (make_tester_addon): 410-423 -> 488-501; 430-438 -> 510-518; to add for 13.1.0: 439 -> 519, 440 -> 520. Our max part 509; his max 440.
- Card-id rule: ours below 32768; avoid 20000-20999 and 30000-30999. G-BT13 planned ids 25800-25999: FREE (rechecked after moves and vs 13.1.0).
- Real save (C:\Users\finst\Saved Games\VGDD2\SAVELOAD), 18701 dry run: slot 0 = 1 collection record, 4 deck cards, library 4 cards; slot 1 nothing; slot 2 = 1 / 4 / 4.
- Main vgsim suite after push (2026-11-28 00:40): Ran 973, failures=6, errors=0. Standing six: test_built_addon_dlls_self_test, test_every_build_has_every_piece, test_marker_check_bites, test_tristen_pieces, Ciao test_returned_by_a_rear_guard_effect, Coverage (condition 1093).
- C3 hand-offs: vintage_g_td11 0.1.3 (1200 fights 0 crashes, 24/24); vintage_g_td12 0.1.2 (900 / 0, 24/24, Ida parked); vintage_g_td13 0.1.2 (900 / 0, 26/26; 007 Genkai never completes, known).
- Titles (DDB): [G-TD11] Divine Knight of Heavenly Decree / 【G-TD11】「天命の聖騎士」; [G-TD12] Flower Princess of Abundant Blooming / 【G-TD12】「繚乱の花乙姫」; [G-TD13] Evil Eye Sovereign / 【G-TD13】「邪眼の支配者」. (pack_step.py titles are wrong template text "Generation Stride".)

## 9. People, terms & names
- **Sessions (ids for SendMessage):** c3-commander-5 `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4` (current commander; #4 `local_550abfd4...` is gone); adopt-13 `local_3cd7e95e-b999-46c3-8013-9a1cb5053921`; g-engine-2 `local_52f6300e-1136-4467-988b-bdfc882f702d`; c3-builder-a-2 `local_3bc6ee29-6d6d-4478-966e-82bf55584aee`; c3-builder-b-2 `local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4`; bug-desk-3 `local_ab66152d-b6a6-4730-92c3-927f9f1281f2`.
- **Terms:** "the author / his" = upstream fan-mod author; "ours" = our add-on/sets; "author first"; C3 = third batch of G sets; "-T" = Tristen's pack (I:); testers pack (H:); bench = private copy via lane.py; "Numbers of" = his worker-file header declaring number blocks.
- **Paths:** author packages `I:\Dear Days 2 Author Package\` — 13.1.0 = `VGDD2-Fan-Mod-DZ-BT13.1.0-update-from-DZ-BT12.1.0` (UPDATE package, lacks 21 unchanged .c incl. declare.c); old side `Tester Pack\_clean_base_DZ-BT13.0.5`; the `VGDD2-Fan-Mod-DZ-BT13.0.5` folder was OVERWRITTEN with 13.1.0 — never use it as 13.0.5.
- Shared notes folder: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf\` — my note `ids-sprites_clash_13_0_3_20261127.md` (full history).

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| Data renumber | final, on main | `tools/mod_pipeline/renumber_author_1303.py`; backups `output/backups/renumber_author_1303_20261127_152516` (+ `rebuild_list.txt`), `_161226`, `_210605` | dry run = nothing left |
| vgsim renumber + gate | pushed to main | `tools/mod_pipeline/renumber_author_1303_vgsim.py`; bench `bench_idsprites` | kw47_rebirth also pushed |
| g_grants heart row | done | `tools/mod_pipeline/g_grants.py` 948 -> 1948 | self check ok |
| make_tester_addon | edited | nation_icons skipped if his collab_nations; id_move_sets tag "1303" {18701: 21288} unfiltered | adopt-13 owns the file now |
| save convert 18701 | written, dry-run only | `tools/mod_pipeline/save_convert_1303.py` | adopt-13 runs it as install step 0b |
| Author-block guard | done | `tools/vgsim/tests/test_number_clash_author_20261127.py` (numbers + spec name_parts; AUTHOR_ENGINE_SRC / AUTHOR_PKG="base;update") | red on 439/440 for 13.1.0 until PART_REMAP lands |
| Ours-vs-ours guard | widened | `tests/test_number_clash_20261127.py` 4 digits + 1900-1999 | pushed |
| Parked list | 1 line added | `notes/sets/g_parked_abilities.json` "G-TD12/013#2" | backup `output/backups/g_parked_abilities_before_td12_20261128.json` |
| Merged 13.1.0 engine source (scratch) | temp | scratchpad `src_13_1_0` | recreate: copy 13.0.5 clean-base source/engine, overlay 13.1.0 |
| Memory | updated | `renumber-author-1303.md`, `text-badge-codes.md`, MEMORY.md | |

## 11. Next steps
1. **Next action:** wait for / check the next new C3 set (adopt-13 or builders send its name) and run the id + name-part check vs 13.1.0 (base 13.0.5 + 13.1.0 overlay); report to commander #5 + adopt-13.
2. When adopt-13 confirms PART_REMAP {439: 519, 440: 520} is in, rerun `test_number_clash_author_20261127.py` with `AUTHOR_PKG="I:\Dear Days 2 Author Package\Tester Pack\_clean_base_DZ-BT13.0.5;I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.1.0-update-from-DZ-BT12.1.0"` and the merged AUTHOR_ENGINE_SRC; report green.
3. After g-engine-2's 13.1.0 port lands: one main vgsim suite by name (973 / 6 standing / 0 errors) if asked.

## 12. Open questions ⚠️
- None blocking. Pending confirmations from others: PART_REMAP 439/440 (adopt-13); g-engine-2's 13.1.0 port; whether my last pre-handoff messages were read (all were "queued").

## 13. Re-attach checklist
- Nothing to attach: everything lives in `I:\Dear Days 2 Modded` and the shared notes folder named in section 9.

---
<sub>Audit: 13/13 sections · 13 rules · 11 corrections · 40 data points · secrets removed: none found · generated by active-memory</sub>
