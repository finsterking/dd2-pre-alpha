# active-memory handoff: VGDD2 CPU AI improvement + vgsim + Super mod AI

**Handoff #1** · 2026-11-15 · Lineage: #1 (2026-11-15): Ren Raging Form fix, learn rounds on all vintage CPU decks, vgsim fixes (multi-guard, learn test folders, verify), Super deck lists sorted, Super DLL tag table located

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** Make the Vanguard Dear Days 2 (VGDD2) CPU AIs play smarter (testers mocked them: "our ais are makeing bad moves and are playing dum", "people are makeing fun of our ai's and how there not smart"), and improve vgsim (our own Vanguard simulator) while doing it. Use the "Super" mod's AI and deck lists where they help.
- **Done looks like:** fewer visible blunders, measurable vgsim win gains (paired tests vs greedy AND vs the CPU decks), the Super mod AI's card-tag table extracted and their AI measurable in vgsim.
- **Context:** Project root `I:\Dear Days 2 Modded`; work folder `I:\Dear Days 2 Modded\Modding Stuff` (tools in `Modding Stuff/tools`, vgsim in `tools/vgsim`). Persistent memory in `C:\Users\finst\.claude\projects\I--Dear-Days-2-Modded\memory\` (MEMORY.md index; see `ren-raging-order.md`).

## 2. About the user (as relevant to this work)
- Modder of VGDD2 (fan mod, vintage sets); credits as Tristen in shared packages. Has testers playing the tester add-on. Writes informally, many typos; gives short directives.
- Has RE tools in `E:\ReverseEngineering` (Ghidra 12.1.3, IDA Pro 9.1, x64dbg, Cutter, ProcessMonitor, devkitPro).
- Plays a separate Super mod install at `F:\DD2 Super mod`; has OK to use everything from it (cards, decks, AI, art).

## 3. Style & communication
- **Language:** English.
- **Tone:** direct, plain, explain results with numbers (paired wins up/down, z).
- **Reply length:** short status lines while working; end with what changed, what's not done/verified.
- **Formatting:** markdown, tables for results; file paths as links.
- **Working style:** do the work, test in vgsim, report; ask before installs. Run heavy vgsim jobs in background, one heavy job at a time.
- **Avoid:** installing or launching anything without the user's OK; claiming untested things work.

## 4. Hard rules (word for word)
1. "do more ai work wity out installing anything ro the game till i give an ok" + 2026-11-15 "do not install anything unless i tell u too this should be all offline work" (still in force: NO installs, NO quick_install, NO install_engines until the user says ok).
2. "ok u stop for now" (was a pause; superseded by later "keep testing").
3. Memory rules (from project memory): never launch the game for tests (vgsim only); Python via `python -E -X utf8` (no `python3`); RAM: learn `--jobs 6` max, one heavy job at a time; never two quick_installs at once (check other processes' command lines first); real Steam game at `E:\...\steamapps\common\VGDD2` is off limits.
4. User on Super mod: "if we need to we will decompile the super mod to get to there "ai"" and "since about 180 depend on a data table locked inside its DLL; then decomple and reverse engerare there dll".
5. "well its doing that sort the deck lists way better please" (done: sorted by clan/nation, see section 10).

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Planned to test only vs greedy | Changes must be checked vs CPU decks too (learned this session: guard_more won vs greedy, lost vs CPUs) |
| 2 | Labeled Super deck files by guessed nation names | Plain numbers / verified names only (their nation 7 = BanG Dream, not Touken Ranbu); then "sort the deck lists way better" → clan/nation folders, tier-first |
| 3 | Ran quick_install while the Buddyfight session was rebuilding | Never race another session's builds; check processes first |

## 6. Decisions
| Decision | Why |
|---|---|
| `raging_order.lua` in AI 6170 (Ren deck 170) | rears attack before a Raging-Form-ready vanguard; retire cost takes rested units first; +3/-2 (seed 31), +6/-1 (seed 37) |
| guard_enough5 added to AI 1510 (142), 1010 (139), 0510 (134) | learn kept, z ~3 |
| guard_enough5 added to AI 0210 (131), 0610 (135), 1110 (140), 1210 (141), 1610 (143); rule act_no BT01/078 #1 on 0310 (132) | learn kept; also win vs CPU decks (132: 82→118 of 180) |
| Install order when user OKs | `install_engines` 10.6.178 FIRST (Buddyfight 1.0.7 uses filter 921), then `quick_install.py --changed shared dz_tb_buddyfight` |
| guard_more NOT in plan | won vs greedy but artefact of a vgsim bug; worse vs CPUs |

## 7. Changed / rejected
- ❌ trigger_hit.lua (lost on 9 decks, 146 z -3.4); removed from learn.HABITS
- ❌ guard_at4.lua (never kept; stays a learn candidate)
- ❌ guard_more.lua (BLOOD gains were a vgsim multi-guard artefact)
- ❌ call_front.lua (fires almost never, z 1.3)
- ❌ guard_lethal.lua (its cases were multi-target attacks = vgsim artefact)
- ❌ no_guard_budget (turning guard_budget4 off loses, z -4.2)
- ❌ "battle ended with attackers left" as a misplay (skipped attackers can't hit; new check found 0)
- "BLOOD decks under-guard" → was vgsim using the Guard hook for multi-target attacks; fixed

## 8. Data & facts (exact)
- Ren = character 50, deck 170, own AI 6170; FAN AI version recipe 701 / AI 9701 (author's brain.lua over 6170; it replaces Attacker + Cost decisions, so raging_order does not apply there; vgsim can't load Fan.*).
- Raging Form Dragon ids 14201 (BT12/001), 14401 (BT12/S01).
- Install state: the live cache already holds the new shared AI files, but the live `card_registry.bin` is NOT pinned since 14:20 (Buddyfight rebuilds raced the install). Don't launch the game until the full install runs.
- Buddyfight mod now 1.0.7; filter 921 only in engine 10.6.178 (built `Modding Stuff/output/engines/engine_10_6_178`, not installed). mods/shared also has the Buddyfight session's merge_shared choice rows (labels 3414-3421) + pack_step art.
- Super DLL: copy `Modding Stuff/output/super_dll_re/super_dinput8.dll`; Ghidra image base 0x2b5e90000; writer FUN_2b60c4210 (rva 0x234210) builds `local A` rows: `{%u,"%s",%d×12` + `,ty,tr,sh,pw,ab,pf,nk,pk,gs,tf,ca,ba,ox,du,mt={` + `,mu` `,sx,sr` `,uc` `,ru,cr` `,dv` `,ak={` `,lk,lr,lg` etc.
- Static tag table DAT_2b63124a0 (rva ~0x4824a0): 0x50-byte records, sorted by card id, binary search over 0x178c = 6028 rows. Known offsets: +0 id, +4 mu, +5 sx, +6 uc, +0x10 sr (short). Second table DAT_2b626bc20: 0x2538 ushort pairs, searched by card id.
- Super deck DB: 11,560 lists (Standard 5,815, Vintage 5,745).
- Blunder rates (2400 mirror fights, CPU | greedy per fight): attack below target power 0.42 | 0.17; lethal hit taken with shield 0.18 | 0.06; calls over a unit 0.10 | 0.02 (deck 140 Tachikaze, intended).

## 9. People, terms & names
- **People:** testers (play the tester add-on); "the author" / Buddyfight session = other Claude sessions; Super mod author's AI ("aigood*", PM.*).
- **Terms:** greedy = vgsim's simple player; mirror = same deck both sides; learn = `vgsim.learn` self-training loop; coach = look-ahead player's findings; paired test = same shuffles with/without, z = (up-down)/sqrt(up+down); keep needs z ≥ 2 and confirm z ≥ 1.5.
- **Names in use:** `tools/vgsim/ai_patches/plan.json`, `ai_training.py build|verify`, `own_ai.py build on`, `make_updated_fighters.py`, `quick_install.py`, `vgsim train --pairs mirror|cross --decks cpu`, `vgsim.learn --deck N --games 40 --jobs 6`.

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| Ren fix raging_order.lua | installed earlier (before the race) in 6170 | `tools/vgsim/ai_patches/raging_order.lua` | testers need add-on rebuild |
| 8 shared AI changes | built + verified, NOT pinned/installed | `mods/shared` | needs full install with user OK |
| vgsim multi-guard (`lua_ai._multi_guard`) | done, INFERRED from Lua | `tools/vgsim/lua_ai.py` | exe call site not traced |
| learn test-folder fix | done | `tools/vgsim/learn.py` | per opponent + AI signature |
| ai_training verify fix | done | `tools/mod_pipeline/ai_training.py` | reference = retail + plan |
| Recorder checks | done | `tools/vgsim/train.py` | "cost used a front rear-guard…", "battle ended with a hitting attacker left" |
| Super deck lists sorted | done | `F:\DD2 Super Mod Data\features\decks\readable` (+INDEX.md) | `python -E -X utf8 -m vgsim.super_deck_text` |
| Super DLL decompile | writer found | `Modding Stuff/output/super_dll_re/out/root.c` (+ `root_typed.c`, `valdec.c`) | offsets mapped |
| Super static tags | DONE 2026-11-15 | `tools/vgsim/super_tags.py` → `output/super_dll_re/super_tags.json/.lua` | 20,557 Super ids, 0 bad blobs, test OK; notes `notes/ai/super_dll_tags_20261115.md` |
| Notes | current | `Modding Stuff/notes/ai/ren_raging_order_20261115.md` | full story |

## 11. Next steps
1. ~~Map offsets + extractor~~ DONE (static part, `vgsim.super_tags`). **Next action:** build the DYNAMIC row part in vgsim from the Super card DB (12 base numbers + ty..du from card fields; mt/dr/rf from the analyser in `out/tag_analyser.c`), so `local A` is complete.
2. Load their AI Lua (dumped from the DLL: ~9,700 lines, from 0x31df80 + helper AF_DeckFix at 0x38fbc0) with that prelude in vgsim (VGSIM_POOL=super) and measure it vs our AIs.
3. Port rules that win in paired tests (vs greedy AND vs CPU decks) into plan.json, still without installing.
4. When the user OKs: engine 10.6.178 install, then quick_install --changed shared dz_tb_buddyfight; check pins.

## 12. Open questions ⚠️
- Install OK? Still pending (engine 10.6.178 + quick_install), coordinated with the Buddyfight session.
- ~~Which Ren?~~ ANSWERED: main Ren (deck 170 / AI 6170); testers don't have FAN AI 701.

## 13. Re-attach checklist
- Nothing to attach. The Super AI Lua dump is on disk: `F:\DD2 Super Mod Dataeatures\cpu_ai_lua\dll_0031df80.lua` + `dll_0038fbc0.lua`.

---
<sub>Audit: 13/13 sections · 5 rules · 3 corrections · 20 data points · secrets removed: none found · generated by active-memory</sub>
