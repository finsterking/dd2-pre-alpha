# The Super mod's CPU AI running in vgsim (2026-11-15)

Offline work only: nothing installed and nothing launched.

## How it runs
- The Super DLL builds one Lua chunk per deck: a prelude (`local A = {...}` card rows plus `AG_*` switches), then its fixed helper (0x44d3 bytes), then the main AI (0x71c24 bytes at rva 0x31f180), then `AF_DeckFix()`. It loads and runs that chunk in the AI's Lua state; the caller is at rva 0x237af0.
- `tools/vgsim/super_ai.py` runs the DLL's own chunk writer (FUN_2b60c4210) in Unicorn, with the DLL mapped at its base 0x2b5e90000 and its imports stubbed in Python (malloc, memcpy, memcmp, VirtualQuery, the UCRT vsprintf). So every row value (base numbers, analyser fields, static tags) is what the DLL itself computes. No Python port of the analyser is needed.
- Fabricated game memory, checked against VGDD2.exe:
  - The DLL's `DAT_2b7157898` is the exe image base, so the card table is `g_card_data` at exe 0x140bfd220.
  - Entry = data + 0x10 + id × 0x128. A card exists when `[E] ≠ 0` and `[E+0x10]` (the master row pointer) ≠ 0 (exe 0x140049140).
  - Name pointer at E+0x40 (card_name_of 0x140277030). Text columns 4–11 at E+0x60..0x98 (card_paragraph_count 0x140276780).
  - The master row is the 172-byte file row (+0x2c clan, +0x30 races, +0x3c type, +0x3d grade, +0x42 trigger, +0x44 trigger power). The texts are the text table's UTF-16 strings, with icons kept as U+E06E + code. English text is assumed.
- Switches: the ini reader's defaults (rva 0x233b00). `F:\DD2 Super mod\VGDD2Mod.ini` sets no AiGood*/AiPm* key, so everything is on except AiGoodTransplant (0) and AiPmLbTake (0), and AiGoodVarPct is 100.
- Ids: our card → Super card by the same id + code + name, else by code + name. Rows, `cpid` and `bp` are translated back to our ids; `kn`/`rq`/`vk` are name-keyword ids and stay as they are. In our 150 CPU decks, 3 of 2,674 distinct cards have no Super match and are left out of the DLL's list.
- After the chunk, the DLL's C code sets `AG_FinalTurn` and `AG_Formula`. Both are 0 outside its turn-limit challenge fights; they are set to 0 here, because 0 is truthy in Lua.
- **The gate (important):** `AF_DeckFix` calls `AG_Apply` (their whole main AI) only when the deck holds a unit the CPU's AI file does not know (Yuki random decks, player decks), or with `AiFixGate=0`. As shipped, a CPU playing its own deck gets only the Dominate/back-row fixes.
  - `lua+super` = as shipped (gate on).
  - `lua+superall` = gate open.
  - `lua+superall~atk~plan` = with those `AG_Sw` areas off.
- Many of their rules are Standard-only (`agStdL`: 71 gates, mostly for D-era mechanics). The core areas use `agSw` switches and run in vintage too.

## Not emulated (left null)
- `DAT_2b713e7c0`/`b8`: printing classes. In game they fold alt-art printings into one class id and fill `AG_CL`. In vgsim, rows and getters use each printing's own id, which is consistent within a deck.
- `c8`: `zr` (cards another DLL feature rewrites during a fight); 0 for stock cards.
- `d8`: Premium side; vgsim has no Premium format.
- The HHW played-order bridge (`AG_HHWPlayed`, 3 Super cards only).

## Checks
- `vgsim.tests.test_super_ai` and `test_super_tags`: 5 tests OK.
- 1,000 random Super cards: every DLL row contains `super_tags`' static text, in order, plus the right `cpid` (1,000 / 1,000).
- Smoke games: no hook errors, no crashes, no fallbacks, 0 swallowed Lua errors (`lerr`). 9 of 12 same-seed games played differently from plain `lua`, so the layer acts. A fight takes 1.7 s (0.5 s without it).

## Results

### Run 1: our CPU AI with and without their layer
Run: `vgsim.super_compare --seed 21`, 40 fights per deck and setting, in `runs/train/super_compare_21/report.md`.

The vintage FAN decks 701/702/704/705/710 do not load in vgsim (`Fan.*`, load errors on both sides), so the totals below cover the 25 decks that do load:

| setting | ours wins | + Super (gate open) | lost→won | won→lost | z |
|---|---|---|---|---|---|
| vs greedy (same deck) | 681 / 1000 | 677 | 97 | 101 | −0.28 |
| vs other vintage CPU decks | 592 / 1000 | 570 | 85 | 107 | −1.59 |

- Their whole layer does not make our trained CPUs better.
  - Clearly worse: 130 Royal Paladin (−2.84 / −3.00) and 290 (−3.16 vs greedy).
  - Better: 296 (+2.33 vs greedy) only.
- Blunder rates per fight barely move: attack below target power 0.30 → 0.33 vs greedy and 0.45 → 0.45 vs CPU; lethal hit taken 0.16 → 0.15.
- Deck 130 (corrected the same day: it is NOT their deck fix; `AF_Added` stays nil): AI 0110's own `IsSkill_1` (Gancelot ACT #0) reads `DeckCardTbl[eCardName.Gunsrod].id`. 0110 has no `Gunsrod` name, so with Blaster Blade in the soul the main-phase decision errors. Their layer only plays into that state more often (11 errors in 2 fights). Fix candidate: `ai_patches/gunsrod_fix.lua`. See `ai_file_bugs_20261115.md`.
- Their counters are almost all `shieldwrap` (trigger orders guard with their shield) plus `vinnoride`; the call-position counters (`cp*`) fire about 200 times in 1,000 fights.
- Health: 0 crashes, 0 swallowed Lua errors, no host gaps.

### Run 2: leave-one-out of their rule areas
Run: `lua+superall~<area>` vs `lua+superall`, 12 areas, 25 decks, 80 fights per area and setting, in `runs/train/super_compare_21/report_lua_superall.md`.
- **0 flipped games in 24,000**, except `~sac` with 1. Switching an area off does take effect (`~cpos` removes the `cp*` counters), but in vintage those rules almost never change a decision.
- So the whole effect of their layer on our CPUs comes from its always-on parts: `agRows` (their AI-table numbers overwrite ComPrioList), the shield wrapper (`shieldwrap`), vintage no-ride, and the `GetKillPrio` wrapper. **No rule area is worth porting.**
### Run 3: their table numbers vs ours for cards the AI does not know
Run: `lua+srows` vs `lua` on 100 random vintage Super-pool lists (AI 0099 + deck fix), 20 fights per setting, in `runs/train/super_compare_51`. `lua+srows` is our deck fix filled with the DLL's base row numbers instead of `card_tags.values`.

| setting | ours wins | their numbers | lost→won | won→lost | z |
|---|---|---|---|---|---|
| vs greedy | 996 / 2000 | 801 | 206 | 401 | **−7.91** |
| vs CPU decks | 775 / 2000 | 629 | 207 | 353 | **−6.17** |

### Run 4: their whole AI vs ours on decks the AI does not know (same 100 lists and seeds)
`lua+super` (AI 0099 + their chunk, gate as shipped, their `AF_DeckFix` instead of ours) vs `lua` (AI 0099 + our deck fix):

| setting | ours wins | theirs | lost→won | won→lost | z |
|---|---|---|---|---|---|
| vs greedy | 996 / 2000 | **1203** | 411 | 204 | **+8.35** |
| vs CPU decks | 775 / 2000 | **956** | 399 | 218 | **+7.29** |

- Their side: 0 errors, 0 swallowed errors.
- **Their AI is much better than ours where the AI does not know the deck** (our generic AI 0099 and anything it plays). It is neutral to slightly worse on our trained CPU decks (run 1). That is the case it was built for.
- Run 5 (cheap version, 4,000 fights): their AI with **every** `AG_Sw` switch off vs their full AI, on the same lists and seeds: vs greedy 1203 → 1201 (z −0.15), vs CPU decks 956 → 975 (z +1.34). **The whole gain comes from their always-on parts**: `agRows` reworking the table rows during play on top of their `AF_DeckFix`, plus the shield and kill-priority wrappers. Their switchable rules add nothing. Their raw row numbers alone lose (run 3), so it is the reworking, not the numbers. The per-area leave-one-out (44,000 fights) was stopped as pointless.

- Our `card_tags` rows are clearly better than their raw base numbers. Their numbers are meant to be adjusted during play by their layer (`agRows`), so the fair test is their whole AI. `lua+super` on Super-pool decks now skips our deck fix (their `AF_DeckFix` writes the rows, as in their mod). Run 4 is queued on the same 100 lists and seeds.
