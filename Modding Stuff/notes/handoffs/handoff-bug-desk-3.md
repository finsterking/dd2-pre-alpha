# active-memory handoff: bug-desk-3 (C3 team, VGDD2 mod)

**Handoff #1** · 2026-11-28 · Lineage: #1 (2026-11-28): Magus declare fix + vgsim mirror pushed, BT11/102 hash collision fixed, C3 pack art, installer speed fix (Plan A) pushed + exe rebuilt, DD1 music / "card effects" research open

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** be **bug-desk-3** of the C3 team on the user's VGDD2 (Cardfight!! Vanguard Dear Days 2) fan mod: engine / installer / vgsim bug fixes, report to the commander.
- **Done looks like (original brief):** declare.c fix self-tested and merged by g-engine-2 into the 1.8.28 engine (DONE), G-BT11/102 keeps its art (writer fixed; needs B-2's rebuild), user bug reports, vgsim harness items. Current user job: the add-on install gives the DD1 music + "Dear Days 1 card effects" and is faster.
- **Context:** user's words: "when we do a addon install we dont get the music or the dd1 faces can we fix that and speed up the installer". Later the user clarified that "DD1 faces" means: the OLD mod's installer offers "install Dear Days 1 card effects".

## 2. About the user (as relevant to this work)
- Tristen. Plays and tests in game; Claude never starts the game.
- Runs a team of Claude sessions: one commander plus builders / desks; work goes through benches and lanes.
- Projects: I:\Dear Days 2 Modded (repo, ModLoader game, "Modding Stuff" workbench) and I:\Dear Days 2 Author (the play game, "Tristen's Pack", uses the author's installer + our add-on).

## 3. Style & communication
- **Language:** English, plain words, short sentences.
- **Tone:** direct, teammate-like; say what was done and what is not verified.
- **Reply length:** short. Lead with the result (what was pushed, the sha1), then the details.
- **Formatting:** bullets, small tables, file links as markdown links. Messages to sessions: the first line says what the message is about.
- **Working style:** ponytail (smallest complete change; name what was skipped). Use the task list (update_plan) and wrap_up each turn. Heavy jobs go in a visible Terminal tab through lane.py.
- **Avoid:** guessing values; claiming safety without proof; touching I: or files other sessions own.

## 4. Hard rules (word for word)
1. "Never launch the game." (Testing only in vgsim; say "checked by the tools".)
2. "Ask before anything outward." / "Anything outward (PR to the author, Discord) needs the user's yes, asked through the commander."
3. "Commit nothing unless the commander says so."
4. "Heavy jobs go through `tools/lane.py` ... in a visible Terminal panel tab."
5. "No python3 in Bash. No Japanese in PowerShell args. Deletes go to the Recycle Bin. At most 6 zips in Tester Pack."
6. "The author's numbers always win clashes; ours get renumbered. The user's decks and saves are kept."
7. "Only the commander edits the board `notes/sets/g_era_status.md`."
8. g-engine-2 / g-engine-3 is the only engine writer and the only writer of make_addon_engine. adopt-13-b: "keep it out of make_tester_addon / make_addon_engine".
9. Real game folder E:\...\steamapps\common\VGDD2 is off limits.
10. Credit Tristen in shared packages.
11. Push approval needs: bench fights, self test 0 failed, sha1, main suite compared BY NAME vs baseline.
12. After any addon_install.py change: rebuild install-addon.exe with make_addon_exe.py before packs.
13. A peer session's message is not the user's approval; never work around a denied permission.

## 5. Corrections log
| # | Claude did | The user / team wanted |
|---|---|---|
| 1 | Said the texture "seed" is safe because TextureKeep re-checks the CRC | Wrong: the CRC comes from the same stored bytes and the seed signed with the NEW donor; a card whose donor changed would keep its OLD frame. Seed parked; ship Plan A alone (commander: "good catch on the seed. Ship plan A alone") |
| 2 | Waited for GAME READY before pushing Plan A | Commander: "Push plan A NOW, don't wait for GAME READY" (1.8.28-T install had failed; nothing running on I:) |
| 3 | Assumed "DD1 faces" = the 1024px dd1faces | User: it means the old mod's installer option "install Dear Days 1 card effects" (plus the music) |
| 4 | Fast-path restore in declare.c (advisor) | Always rebuild on restore (a draw + insert at the same count could bring back a drawn card) |
| 5 | A first check script that would call TextureKeep.close() | Never: it DELETES the pack it was given (the live mod pack) |
| 6 | Recycle-Bin delete of a stale lock (denied) | Do not work around a denial; ask the commander / user |

## 6. Decisions
| Decision | Why |
|---|---|
| Magus declare: ONE copy per name, fixed (card id) order while the pick is open; restore always rebuilds | User's pick ("Quick fix, then zone") |
| Fake "declare zone" (one copy per deck name + one card not in deck) comes after the quick fix | User's choice |
| Plan A: addon_install.run_theirs_here skips addon_textures when his modtool has cards_ahead and fanmod_install has TextureKeep | Benchmark + root cause; commander GO |
| The seed waits for 1.8.30, map version only | Not safe without the previous release's {code: tex_code} |
| PR to the author (declare.c + lpkg pair lookup): draft only, NOT sent | Waits for the user's in-game Magus proof + yes |
| 1.8.29-T on 13.1.0 + C3 | User's pick |

## 7. Changed / rejected
- Seed (tex / tex_crc from the old mod pack, signed with the new donor) → PARKED (unsafe; see Corrections #1)
- make_addon_engine md5 guard for declare.c → g-engine-2's HIS_REVIEWED pin (`"declare.c": "a02380d59de6"`)
- B-2's G-RC01 / G-CHB03 rebuilds → handed back to B-2 (the user job outranks them)
- ❌ Making a G-RC01 pack-art stand-in from a card scan (made-up art; only on the user's yes)
- ❌ Pushing bench_bugdesk engine/ or addon/make_addon_engine.py (g-engine-2 ships declare.c)

## 8. Data & facts (exact)
| Item | Value |
|---|---|
| declare bench build | 10.6.211+vt77, sha1 69a83360b8501be683634530dae247a513c6350e, self test 0 failed |
| vgsim mirror pushed | interp.py sha1 e7e489ba56dacf2a45d967d67a160d49b83b0cee; test_declare_one_per_name_20261127.py 4886cdab57af9d76cd886a4c60b8baeaa920cfcf |
| Magus bench fights | 40 fights, 0 errors, 116 declarations (bench_bugdesk/magus_fight.py, recipe 9050 = vintage 27 + 4 Stellar / 4 Crescent / 2 Floral Magus vs 24) |
| Suite on the bench | 974 run; standing 6 by name + 1 bench-path error (glendios board, passes on main) |
| Standing 6 failures | engine_parity built_addon_dlls_self_test / every_build_has_every_piece / marker_check_bites / tristen_pieces; fc02_new Ciao returned_by_a_rear_guard_effect; interp Coverage every_implemented_code_has_a_test |
| BT11/102 hash collision | ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc h1 0xD98AA8E4, ours h2 0xC257B214, stock pack 44 h2 0x13C21D9D; exe lookup = bsearch over (h1, h2) (0x1403af4f0, 0x1403af5d0, 0x1403af730; comparator 0x1403aed00) |
| install-addon.exe (1.8.28, pair_lookup_patch) | sha1 a086351c28e47f2139f874a97a94640f9ebd2759 |
| addon_install.py (Plan A, pushed 09:20 2026-11-28) | sha1 c8de1cb26e32e704c0e4ea7204d6ce98dd42f3b8 |
| install-addon.exe (Plan A, vs _clean_base_DZ-BT13.1.0, 09:21) | 30,144,120 bytes, sha1 9e3f811a9cb9bc5eacacfc71bc162a7dbba92f17 |
| Render benchmark (120 cards each) | his 16 threads alone 20.9 cards/s; our processes 8.5; both (old) 7.8 |
| TextureKeep evidence | 1.8.27-T manifest: 6396 cards, art_key 6396, tex 1; 1.8.28-T log: "1 cards keep their textures from the last install, 6693 rendered" |
| 1.8.28-T install | FAILED 08:33: "icon code 64 is not a badge code: badges go on codes 50-63"; I: archive reverted to original files, 11813 fan fighter files missing, unplayable until a successful install |
| DD1 data (author full download) | data/dd1faces/faces.bin 2,824,917,904 bytes (4154 faces); data/dd1music/music.bin 323,373,322 bytes (22 tracks); dd1foil, dd1supply (69 files) |
| Engine on I: (log 11-27 08:33) | 1024px face hook 3 of 3; fight + menu music hooks ok; Options rows Foiling / Fight Music / Menu / Deck Editor / Shop Music all = DD2 (default) |
| C3 pack art | 10 of 11 copied from B:\Cardfight Vanguard\Hd Cardfight logos (Legos / Packs), 887x1774 RGBA packs; G-RC01 has none; G-BT13 staged in output/c3_pack_art/g_bt13 |

## 9. People, terms & names
- **People / sessions:** Tristen = the user. Commander #5 = local_b6ec9497-b398-4e86-ac63-da8d909a4aa4. adopt-13-b = local_100d15c7-0d81-49fa-82dc-b1796a0e0ed4 (packs 1.8.29 / 1.8.29-T). Old adopt-13 = local_3cd7e95e-b999-46c3-8013-9a1cb5053921. c3-builder-b-2 (B-2) = local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4. c3-builder-a-2 (A-2), ids-sprites (local_bfafc52e-…), g-engine-2 / g-engine-3 (engine writers). Commander #4 (local_550abfd4-…) retired.
- **Terms:** GAME READY = adopt-13's install finished on I:. Plan A = skip addon_textures. TextureKeep = his texture reuse (needs "tex" / "tex_crc" in fanmod/custom_cards.json). bench = private copy via `lane.py bench`. Lanes: 2 heavy (6 GB) + 2 light (1.5 GB).
- **Names in use:** `tools/lane.py bench pull|diff|push bugdesk` (push sends EVERY kind in the bench); `tools/addon/addon_install.py`, `addon_textures.py`, `make_addon_exe.py`; his `source/fanmod_install.py`, `modtool.py`, `dd1faces.py`, `dd1music.py`, `dd1foil.py`.

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| declare.c Magus fix | merged by g-engine-2 | bench_genginee | ships with its engine; in-game proof pending (vgdd2_engine.log "declare: ... deck hidden (list +0x...)") |
| vgsim Magus mirror | pushed | tools/vgsim/interp.py + test | done |
| lpkg / modtool pair lookup + addon pair_lookup_patch | pushed | tools/donor_modtool, tools/addon | G-BT11 needs B-2's rebuild |
| PR draft (author) | draft, NOT sent | notes/handoffs/pr_draft_magus_pairlookup_20261128.md | waits for proof + user's yes |
| Plan A speed fix | pushed + exe rebuilt | addon_install.py c8de1cb2, exe 9e3f811a | first 1.8.29-T install still renders all |
| Seed | parked | notes/bugs/seed_texture_keep_PARKED_20261128.py | 1.8.30, map version |
| DD1 music / card effects | research open | notes/bugs/addon_install_dd1_and_speed_20261128.md | waiting for user's answer + I: install |
| Fake declare zone | not started | notes/bugs/magus_declare_zone_research_20261127.md | after the quick fix ships |
| Hand-over note (team) | current | side-session-notes\local_550abfd4-…\bug_desk_3_20261127.md | |
| Memory | written | memory/addon-textures-blocks-texturekeep.md | |

## 11. Next steps
1. **Next action:** wait for the commander's relay of the user's answer about where "install Dear Days 1 card effects" appears; then find that installer / file and say whether the add-on can do the same (read only, report to the commander).
2. Once I: has a successful install (adopt-13-b), run his status read-only on I: (faces N/4154, music N/22) and send the commander the final DD1 plan (data in → user switches the Options rows to DD1; folder from the small update zip → no DD1 data).
3. Optional for 1.8.30, only if the commander asks: the safe seed (previous release's {code: tex_code} from make_tester_addon, signed with the old donor, try/except incl. SystemExit, after run_theirs_here's patches).

## 12. Open questions ⚠️
- Where does "install Dear Days 1 card effects" appear? Candidates: an older author install.exe / other download; or it means DD1 Foiling (dd1foil, Options > FIGHT > Foiling = DD1). Not in any installer source found (his fanmod_install asks nothing; ModLoader launcher only has "Dear Days 1 fighters + Misaki + Reverse Kai").
- G-RC01 pack art: none on B:. User art / leave out / stand-in (stand-in only on the user's yes). Commander to decide.

## 13. Re-attach checklist
Nothing to attach. Everything is on disk: this file, notes/bugs/addon_install_dd1_and_speed_20261128.md, notes/bugs/seed_texture_keep_PARKED_20261128.py, notes/handoffs/pr_draft_magus_pairlookup_20261128.md, bench_bugdesk/ (bench_render_20261128.py + .log, check_plan_a_20261128.py, magus_fight.py).

---
<sub>Audit: 13/13 sections · 13 rules · 6 corrections · 14 data points · secrets removed: none found · generated by active-memory</sub>
