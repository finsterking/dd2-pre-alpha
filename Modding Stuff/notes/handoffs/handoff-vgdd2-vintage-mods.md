# active-memory handoff: VGDD2 vintage mods (BT16 / FC02 / EB10 / graphify)

**Handoff #1** · 2026-11-09 · Lineage: #1 (2026-11-09): FC02 faces, BT16 + EB10 installed for testing, Hao AI, DZ-LBT02.1.1, graphify run

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** Build vintage Cardfight!! Vanguard Dear Days 2 mods as toggleable mods in `I:\Dear Days 2 Modded` (work in `Modding Stuff`), check each in vgsim, then install for the user to test.
- **Done looks like:** each set runs in vgsim with 0 crashes, installs without a black screen, and the user confirms the cards in game.
- **Context:** the user does vintage sets for the original author (who does standard). Plan: `Modding Stuff/notes/tools_ports/mod_schedule_to_end_of_G_20261107.md`.

## 2. About the user (as relevant to this work)
- Mod author/tester of VGDD2 and friends' fan mods; credited as "Tristen" in shared packages. Gives terse feedback, judges by comparing to real in-game cards. Memory index lives in `C:\Users\finst\.claude\projects\I--Dear-Days-2-Modded\memory\MEMORY.md`.

## 3. Style & communication
- **Language:** English.
- **Tone:** plain, direct.
- **Reply length:** short; lead with the outcome.
- **Formatting:** markdown links for files; shell commands in their own bash fenced block.
- **Working style:** do vgsim first, do not put in game until asked; warn before launching the game.
- **Avoid:** surprise game launches; touching the real game; pronouns guessed for people (use they/them).

## 4. Hard rules (word for word)
1. Real game `E:\Program Files\Steam\steamapps\common\VGDD2` is never touched.
2. Downloads packages are reference only; never run their `install.exe`.
3. Dear Days 1 (`E:\...\VGDD`) is read-only.
4. Keep user-edited decks (add only; replacing needs an explicit flag).
5. Do not launch the game unannounced; the game must be closed to install.
6. Shared packages credit "Tristen", not Finster.
7. Ask before any push / PR / issue on the upstream repo (Shonagon-Sei/VGDD2-Fan-Mod, private).
8. 3DS games are the reference for choice flows.
9. All work goes in `I:\Dear Days 2 Modded\Modding Stuff`; never rename mod folders.
10. Engine install must be followed by quick_install.
11. Real scans (Cardfight wiki API) before VCC for card faces.

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | FC02 faces from low-quality wiki scans | "they dont match the style of the rest of the cards ... all the wiki scans are so lq they dont work" |
| 2 | Rebuilt faces with small icons, no Legion icon | bigger icons, Legion icon present, look like a real card |
| 3 | Rebuilds still looked off | compare to real in-game cards; final answer "Clean JP scans" then "Install" |
| 4 | Planned a separate TD15 / TD deck | "no we wont do the td we keep with english relase on cards" |

## 6. Decisions
| Decision | Why |
|---|---|
| FC02 faces = 23 clean JP scans + 8 English rebuilds, installed (155 textures) | user's call |
| No separate TD15 / Brawler of Friendship deck; BT16 keeps its cards | follow English releases |
| TD17 on hold ("Later") | user's call |
| BT16 installed for testing, tile 74, TD16 recipe 289 | user asked to activate after vgsim |
| EB10 installed as own mod `vintage_eb10` 0.1.1, tile 75, engine 10.6.109 | built by child session |
| graphify scope = `Modding Stuff/tools` excluding vgsim | user's choice |

## 7. Changed / rejected
- Wiki-scan and VCC/Zero-art rebuilds of FC02 faces → clean JP scans (+8 English rebuilds)
- ❌ Separate TD15 / Brawler of Friendship deck
- Black screen after EB10 install → was slow first load, game works now

## 8. Data & facts (exact)
- Engine DLL 10.6.109 (EB10); BT16 mod `vintage_bt16` 0.1.8; FC02 `vintage_fc02` 0.3.9; EB10 `vintage_eb10` 0.1.1.
- Shop tiles: BT16 74, EB10 75, FC02 73. Hao AI: recipe 295, AI 6295 (74→84% vgsim).
- EB10: 86 cards, 128/128 ability rows, 8,400 vgsim fights, 0 crashes; ids B 16800+N / W 16900+N.
- Graphify: 161 files, 1,738 nodes, 3,208 edges, 129 communities; outputs `I:\Dear Days 2 Modded\graphify-out\` (graph.html, GRAPH_REPORT.md, graph.json). God nodes: Archive 41, build_card() 32, esc() 26.
- Our numbers: actions 900+, name parts 400+.
- Face patch tool: `patch_mod_faces.py`; a mod rebuild drops patched faces (rerun the patch).

## 9. People, terms & names
- **People:** user (finsterking, "Tristen" in credits); original author (upstream owner).
- **Terms:** vgsim = own rules engine in `Modding Stuff/tools/vgsim`; quick_install = loader install step; tile = shop pack slot.
- **Names in use:** `run_set.py SET VERSION`, `modtool.py status`, `check_refs_all.py`, notes `notes/sets/eb10_20261109.md`, `notes/sets/fc02_20261107.md`.

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| BT16 + TD16 | installed, untested in game | mods/vintage_bt16 | 7 test decks in library |
| FC02 faces | installed, untested | output/faces/fc02_final_faces | known sliver blemish on JP-scan cards |
| EB10 | installed, game loads (slow first start) | mods/vintage_eb10 | BT16 session waits on a yes/no re ACT-ability gap in vgsim check |
| DZ-LBT02.1.1 | adopted/installed | engine 10.6.104+ | tester add-on needs rebuild |
| Paralysis lightning | built, awaiting retest | engine paralyze.c | Cyclomatooth/Hercules |
| Tester add-on | blocked | tools/addon | paralyze.c pz_draw compile error |
| graphify | done | graphify-out/ | 1000 dangling-endpoint edges noted |

## 11. Next steps
1. **Next action:** wait for the user's feedback from game testing (FC02 faces, BT16/TD16, EB10 pack, Hao AI, paralysis lightning, DZ-LBT02.1.1 fixes).
2. Answer the BT16 session's ACT-ability-gap question for EB10 (session local_8010a85d-7e3c-48d5-abcb-01546153e97c).
3. Only on request: EB11, EB12, BT17, TD17, tester add-on rebuild, trace `markup()` in the graph.

## 12. Open questions ⚠️
- Should the EB10 ACT-ability gap in the vgsim check be fixed? (yes / no; asked by the BT16 session)

## 13. Re-attach checklist
- [ ] Nothing to attach; read `Modding Stuff/notes/tools_ports/mod_schedule_to_end_of_G_20261107.md` and the memory index when needed.

---
<sub>Audit: 13/13 sections · 11 rules · 4 corrections · 12 data points · secrets removed: none found · generated by active-memory</sub>
