# active-memory handoff: VGDD2 vintage mods, APPROX audit, add-on 1.6.5, vgsim rulings

**Handoff #1** · 2026-11-12 · Lineage: #1 (2026-11-12): Maddan/Brutus fixes, APPROX audit rounds 1-2 (engine 10.6.137-138), add-on 1.6.5, Danielle report review, vgsim rulings tool

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** keep the Cardfight!! Vanguard Dear Days 2 (VGDD2) vintage card mods exact, using vgsim (own rules engine) and the engine DLL; ship the tester add-on; make vgsim catch bugs before testers do (and train the CPU AI).
- **Done looks like:** testers report no card bugs that vgsim could have caught; every official ruling for our cards that could differ from our rows is a passing vgsim test.
- **Context:** the user is the modder (credit Tristen in shared packages); testers play the AUTHOR's package (Shonagon-Sei/VGDD2-Fan-Mod, DZ-LBT02.2.0) plus our add-on. The original author's package is theirs; our sets are vintage ones.

## 2. About the user (as relevant to this work)
- Modder of VGDD2 vintage sets and tools in `I:\Dear Days 2 Modded\Modding Stuff` (workbench). Works with testers over Discord; relays their bug reports with screenshots.
- Plays/tests on the I: install (ModLoader). Testers use the author's package with our add-on (E: installs etc.). Never touch the real Steam copy.

## 3. Style & communication
- **Language:** English. Short, plain, direct; user types casually with typos, read intent.
- **Reply length:** short; lead with the answer, say what was verified and what was NOT.
- **Formatting:** markdown links for files (relative to `I:\Dear Days 2 Modded\Modding Stuff`), bold lead-ins for each item, no heavy tables in chat.
- **Working style (ponytail ULTRA is active):** push back on any part of a request the need does not justify BEFORE building; smallest complete change; end every coding reply with one or two lines "what I skipped / risk". Use update_plan + wrap_up (Claude Code desktop app) for work turns; no wrap_up when nothing changed.
- **Avoid:** building before checking the report; claiming "works" without saying vgsim only; relaunching the game; surprise engine installs without checking `tasklist` for VGDD2.exe.

## 4. Hard rules (word for word)
1. "never launch the game for tests" / vgsim only; the user does the final in-game test (memory: feedback-vgsim-only-no-game).
2. Never touch E:\...\steamapps\common\VGDD2 (the real game); never edit game files in place; mods live in `mods/` (source) → `modloader/cache`.
3. "we both need to revwer bug reports more closly": before any fix: list the card's conditions, ask what the screenshot shows (phase, zones, face up/down), ask WHICH INSTALL (author's package, add-on version, I: ModLoader), ask whether a prompt appeared, only then reproduce in vgsim on BOTH turns.
4. "also dont forget to update the engion for vgsim and always keep improving it to help find more bugs early andnfor ai training": every engine number (action/condition/zone low/filter/marker/event) gets an interp.py mirror + test + COVERED entry the same turn; each game bug that slips past vgsim gets a vgsim rule.
5. "we also need vgsim to check cards agest ruelings as well": a ruling = an executable test with the source (Q number) in its docstring.
6. Credit Tristen (not Finster) in shared packages / add-on readmes.
7. Never overwrite in-game edited decks (tools add only). Never cd into `mods/<mod>` before a rebuild (Windows lock emptied mods/vintage_fc02 once; stub mod.json `{"version": "x.y.z"}` recovers; then run tools/mod_pipeline/mod_folder_names.ps1).
8. After 2 failed engine build/launch cycles on one problem: stop and report.
9. Engine install: check `tasklist` for VGDD2.exe; run `quick_install` right after `install_engines.py`.
10. Bug classes first, cards second: when a game bug gets past vgsim, add the rule that would have caught it.

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Energy Seeker, Maddan (BT16/013) counted other Seeker rear-guards only (action 55) | "+1000 for each of your other units": per-unit action 107 (vanguard + Legion mate + rear-guards) |
| 2 | vgsim passed Maddan and Brutus (cost "Counter-Blast 1" written as words) | "thats another bug vgsim dint pick up": vgsim must detect those classes (done: visual "cost written out", describe per-unit vs per-rear-guard) |
| 3 | Spent ~2 hours reworking Danielle (BT13/009) without reviewing the tester's report | "we spent 2 hours bug fixing a card that may have already bin working so we both need to revwer bug reports more closly" |
| 4 | Said the screenshot "shows nothing" about the turn | "it says in the text box what your wish to guard with so its op battle phase as that is the only time the player is given the choice to guard" (it was the OPPONENT's battle phase) |
| 5 | Treated the report as from the I: install | "A tester's game" (tester runs the author's package + add-on, so it was the AUTHOR's Danielle until add-on 1.6.5 replaced it) |
| 6 | Said vgsim "works" for Danielle | vgsim's Counter Blast ignored "another card" (she could pay with herself); also user wants rulings checked ("check cards agest ruelings") |

## 6. Decisions
| Decision | Why |
|---|---|
| Danielle reworked to a TRIGGER filter 3 (different name from her own id) instead of step condition zone 0x2e0006 (vintage_bt13 0.1.21) | retail trigger-filter shape; no retail row uses the 0x2e0006 condition |
| Read the official JP Q&A set by set, test only rulings that could differ from our rows | the user asked "I read the whole thing set by set once it finishes?" → yes |
| Rulings live as tests, e.g. `vgsim/tests/test_danielle.py` (class OfficialQA = Q480-Q484) | user's call |
| Knuckle Buster chooses THREE rear-guards (+ the attack's own target = four) via status 513 + turn slot 3 | the author's 513 hook only adds RC units |
| Squirm Deletor: grant stays duration 1 but the hidden row needs condition 1070 (battle slot 2) | cannot tell whether the game removes a battle-length grant before the end-of-battle trigger |

## 7. Changed / rejected
- Danielle step condition `0x2e0006` → trigger filter 3 (done, installed).
- Danielle CB cost zone 6 (+ name filter) and header circle 19 AUTO: KEPT although unproven (no retail AUTO lives in the damage zone); removing zone 6 would let her pay with herself.
- ❌ Trace/logging engine build for Danielle: user chose the rework; still not built (offered again if she still fails).
- ❌ Building a generic "ruling database" framework: rejected as unjustified; instead `vgsim.rulings` downloads the official Q&A and a report lists Q&A no test mentions.
- ❌ Guessing a ruling from memory: web search found no card ruling; the JP site JSON endpoint has them.
- EB08/001 (Nova Grappler, same battle-grant pattern with duration 2) left as is.

## 8. Data & facts (exact)
**Installed now (I: ModLoader):** engine **10.6.138** (core sha 1b7f8145…, fighters 5c345a1f…); vintage_bt13 0.1.21, vintage_bt15 0.1.23, vintage_bt16 0.1.17, vintage_bt17 0.1.10, vintage_eb07_eb08_td12 0.1.11, vintage_fc02 0.3.19, vintage_eb06_eb09 0.1.13, vintage_eb10 0.1.2, vintage_eb11 0.1.6, vintage_eb12 0.1.6.
**Add-on 1.6.5** (for DZ-LBT02.2.0, engine vt17 = author's 10.6.82 + ours; AUTHOR_PKG `references/donor_dzlbt02_2_0`): `output/addon/VGDD2-Vintage-Addon-1.6.5.zip` (432 MB) + `VGDD2-Vintage-Addon-update-1.6.4-to-1.6.5.zip` (1.2 MB, 101 files); 1173 cards; Danielle BT13/009 in REPLACE. Previous engine kept in `output/addon/engine_1_6_4`. Not run through the author's installer; fighter-art check not run.
**Our engine numbers (approxfix.c, engine 10.6.137-138):** action 909 (turn slot; slot 3 = multi battle for Knuckle Buster); conditions 1068 (turn slot free), 1069 (used by this card), 1070 (battle slot marked in THIS battle); zone lows 0xE0 (same name as a VC unit or its Legion mate), 0xE1 (opponent's, not attacker/booster/attacked: mid hook 0x14011d3e5); filters 901 (Legion mate), 902 (column of the RC noted by marker 0x104); trigger marker 0x104 (your turn + opponent's card left a front-row RC 3/4). Free: actions 910+, conditions 1071+, filters 903+, markers 0x105+, zone lows 0xE2+. Earlier: oncebattle 904/1063, delete 905/1065/event 909, bt17 906-908/1067, filter 900.
**Official Q&A for BT13/009 Danielle (JP site cf-vanguard.com, 2013-09-12):** Q484 crit-2 hit: she can be called only if she was placed FIRST (another card must arrive after her); Q483 turned face down after the trigger, before resolution → still callable (same card); Q482 face down in the damage zone → does NOT trigger; Q481 called to the attacked rear-guard's circle: battle proceeds, no hit, nobody retired; Q480 put into damage with other Angel Feather cards by a cost (Metatron) → she can still call. All four testable ones pass in vgsim (`vgsim.tests.test_danielle`).
**Her ability (JP):** AUTO damage zone: [CB1 - another card with 守護天使 (Celestial)] when another card of yours is put into the damage zone, if you have an Angel Feather vanguard, may pay; call this card to RC, put the top card of the deck into the damage zone.
**vgsim results today:** 518 tests OK; force 5125 abilities, 0 crashes; hunt 430 decks / 33,640 fights, 0 crashes; textcheck 588 findings (mostly old); visual 0 findings on all vintage mods; dzbt12 8 visual findings (official-source typos, e.g. T01 "[Rest]").
**Text bugs found and fixed:** BT15/001 + S01 (`{AUTO}[{VC}]:` → `{{VC}}`), BT17/052 (`{AUTO}{Drop Zone}:[{CB:1}]`), EB08/027 (missing `[{SB:1}]`).
**Endpoint:** `https://cf-vanguard.com/manage/card-list-user/detail?expansion=1&cardno=BT13%2F009&defer_nav=1` returns JSON with "faqs" (expansion id ignored; the visible card page is JS-rendered). Code numbers agree with ours only for some sets, so a card is kept only when the JP name equals our name_jp.

## 9. People, terms & names
- **People:** the user = modder; testers on Discord; the original author = Shonagon-Sei (private repo Shonagon-Sei/VGDD2-Fan-Mod, user has write; clone in `Modding Stuff/authors_repo`).
- **Terms:** APPROX = a card row marked `_close: "APPROX..."` (known inexact); vgsim = our rules engine `Modding Stuff/tools/vgsim`; add-on = tester zip on top of the author's package; mate = Legion/D-Legion attached unit; slot = our per-player turn/battle flags; "ovs" in the user's message = "the op's (opponent's) turn".
- **Names in use:** `tools/vgsim/rulings.py` (`python -E -X utf8 -m vgsim.rulings fetch|report [SET..]`), `references/rulings_jp/<set>.json`, `sets/<set>/_data/hand_encodings.py` (fix cards here, not in the specs), `mods/shared/native/donor_bt10_111/approxfix.c` (engine source), `tools/addon/make_addon_engine.py` / `make_tester_addon.py` / `make_addon_update.py`, `notes/vgsim/approx_audit_20261111.md`, `notes/vgsim/danielle_20261111.md`, `notes/tools_ports/tester_addon_20261104.md`.
- **Build commands:** per set `cd sets/<set>/_data && python -E -X utf8 quick_fix.py` (env `QUICK_FIX_NO_INSTALL=1` skips the install for bt16/bt17/eb11/eb12/fc02/bt11); then `tools/mod_pipeline/make_shared_assets.py`, `quick_install.py --changed MODS... shared`, `python -E -X utf8 -m vgsim build-db`. Engine: `tools/mod_pipeline/build_engines.ps1 -OutputDirectory output/engines/engine_10_6_NNN`, self test with `selftest.exe core|fighters dinput8.dll I:\Dear Days 2 Modded\VGDD2.exe log` (core's only failure "fan characters: all hooks installed" is known), then `install_engines.py DIR "why"` + quick_install. After BT16 rebuild re-run `tools/vcc/patch_mod_faces.py vintage_bt16 output/faces/new_faces_20261109/bt16.json` (L03 face). Add-on build: `python -E -X utf8 tools/addon/make_tester_addon.py references/donor_dzlbt02_2_0` (folder `output/addon/VGDD2-Vintage-Addon-<v>` must not exist).

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| Maddan + cost icons | installed | bt14-bt17, eb06, eb12, fc02 | per-unit action 107 |
| APPROX audit rounds 1-2 | installed | notes/vgsim/approx_audit_20261111.md | Blaster Joker immediate unattach (action 908 + game action 264) UNTESTED in game; Knuckle Buster, Haoka/Dracokid, Squirm Deletor done; Deletor/Nyx/Cruel Dragon/Etain/Astro-reaper/Babysaurus/Twin Thunder/Reit/Tester Fox/Kuzunoha/Gloria/Johnny done |
| Danielle BT13/009 | reworked, installed, in add-on 1.6.5 | vintage_bt13 0.1.21 | cause of the tester's failure UNKNOWN; vgsim works on both turns; vgsim lint still flags her AUTO-in-damage-zone header as UNSEEN |
| Add-on 1.6.5 | built, not distributed | output/addon | engine vt17 self test 0 failed |
| vgsim | tests 518 OK | tools/vgsim | Counter Blast "another card" (zone low 6) fixed; shape lint also checks ability headers; textcheck 'duration' reads condition 1070 |
| `vgsim.rulings` | written; fetch running in background when this chat ended | references/rulings_jp | only BT13.json confirmed (102 cards, 84 Q&A); rerun `fetch` if other set files are missing; `report` lists Q&A no test mentions |
| DZ-BT12 text typos | open | 8 visual findings | official-source typos, cosmetic |

## 11. Next steps
1. **Next action:** check `references/rulings_jp/` has a JSON per set (BT10-BT17, EB06-EB12, FC02, TD10-TD17); if not rerun `python -E -X utf8 -m vgsim.rulings fetch`; then read the Q&A SET BY SET (user's decision), for each set list the rulings that could differ from our rows and turn only those into tests (Q number in the docstring), reporting per set what was clean.
2. Get the tester's answers on Danielle (which install, was she face up, another face-up Celestial, did a prompt appear). If she still fails after add-on 1.6.5: build a logging engine for card 14839 (disp_hook event 391, like the 325 log).
3. Blaster Joker (BT17/009) immediate unattach needs an in-game test; if it misbehaves drop the action 264 effect (the end-phase fallback of 908 stays).
4. Optionally fix the 8 DZ-BT12 markup typos; keep the new fetch in run_set so new cards get their Q&A read once.

## 12. Open questions ⚠️
- Which install did the tester's Danielle screenshot come from, and was she face up with another face-up Celestial available? (unanswered)
- Did the Q&A download finish for all sets (only BT13 confirmed)? Check the files.

## 13. Re-attach checklist
- [ ] This file (`Modding Stuff/handoff-vgdd2-rulings-and-approx-audit.md`) and optionally `notes/vgsim/approx_audit_20261111.md` + `notes/vgsim/danielle_20261111.md`: full detail of the audit and the Danielle review.
- Memory (auto-loaded): MEMORY.md index incl. feedback-review-bug-reports-first, feedback-keep-improving-vgsim, vgdd2-engine-dll, vgdd2-tester-addon, vgsim-four-checks.

---
<sub>Audit: 13/13 sections · 10 rules · 6 corrections · 40+ data points · secrets removed: none found · generated by active-memory</sub>
