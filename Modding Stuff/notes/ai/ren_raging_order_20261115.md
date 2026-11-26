# Ren's AI: attack order with Raging Form Dragon (2026-11-15)

Tester report (via the user): "on RFD, they swung with a rear then van, but to superior ride they retire their entire front
row, they didn't attack with their other rear". Ren = character 50, deck 170 (Mordred Phantom / Raging Form), own AI 6170;
his FAN AI version is 701 / AI 9701 (author's brain.lua over 6170).

## What was wrong

Revenger, Raging Form Dragon (BT12/001, BT12/S01) #0: at the end of the vanguard's battle, retire three Revenger rear-guards,
ride a Raging Form from hand as stand, +10000. The CPU attacked with its vanguard while front rear-guards were still
standing, then the cost retired them, so they never attacked.

vgsim, deck 170 vs greedy, seed 31:
- vanguard attacked with Raging Form ready and a front rear-guard still able to attack: 7 of 7 times (30 fights)
- new recorder check "cost used a front rear-guard that had not attacked": CPU 16 times in 60 fights

## Fix: ai_patches/raging_order.lua

- Attacker: while Raging Form is ready (Raging Form on VC, 4+ damage, one in hand, 3+ rear-guards), every rear-guard
  that can attack gets a higher weight than the vanguard, so the vanguard swings last.
- Cost: retire rested (already attacked) rear-guards first, then standing back row, front row last.
- The Super mod's AI does the same thing (`agAttackOrder` "rear-guards the pending restand will hit attack first", vanguard
  weight 1); its card tags can't be extracted, so the rule is written by hand for this card.

After: both counts 0 (60 fights, seed 31). Paired win test, 200 mirror fights vs greedy per seed: seed 31 150 -> 151
(+3 / -2), seed 37 164 -> 169 (+6 / -1). Built 6170 (`VGSIM_MOD_SOURCE=1`) = tested patch, 60 / 60 fights identical.
plan.json vintage files "6170" += raging_order. INSTALLED 2026-11-15 (own_ai.py build on, make_updated_fighters.py,
quick_install --changed own_cpu_ai updated_fighters; pins OK). Tester add-on NOT rebuilt (waits for Buddyfight), so
testers still have the old AI.

**Not covered: Ren's FAN AI version (701, AI 9701).** brain.lua installs its own `Attacker` and `Cost` decisions
(`ours("Attacker", ...)`, `ours("Cost", ...)`, brain.lua 1179 / 1184) over 6170, so raging_order does not decide there.
vgsim cannot load it (no Fan.* mirror: `errors: load 1`). Its brain does model restands, but nobody has checked it orders
attacks for Raging Form. Ask which version the testers fought.

## vgsim

`train.Recorder` now counts "cost used a front rear-guard that had not attacked" for every deck (battle phase, own turn,
a standing, unlocked front rear-guard without cant_attack in a paid cost). It shows in train / learn reports.

Trap seen: `vgsim train --out X` reuses an existing X/fights.jsonl; delete the folder before re-measuring a changed patch.

## Learn loop on the over-guarding decks (later 2026-11-15)

`vgsim.learn --games 40 --jobs 6` on the four decks with the most "over-guard >= 10000" in the sweep (each AI file is used by
that one vintage deck only):

| deck | AI | kept | base -> with (200 paired) | z / confirm z |
|---|---|---|---|---|
| 142 Vortex Dragon | 1510 | guard_enough5 | 120 -> 130 (+11 / -1) | 2.89 / 3.61 |
| 139 Maiden of Trailing Rose | 1010 | guard_enough5 | 129 -> 138 (+9 / -0) | 3.0 / 1.89 |
| 134 Evil Armor General, Giraffa | 0510 | guard_enough5 | 154 -> 163 | 3.0 / 2.24 |
| 145 Dragonic Overlord the End | 1710 | nothing (guard_enough5 143 -> 142, no_reride3 z -5.3) | | |

plan.json vintage files 1510 / 1010 / 0510 += guard_enough5; `ai_training.py build` + `verify` OK (every file = its patches).
**INSTALLED 12:53 (user: "install both")** together with dz_tb_buddyfight. Before that, `quick_install --changed shared` stopped at the pin check ("two presets have the same card and ability
counts"). Cause: mods/dz_tb_buddyfight was rebuilt at 12:39 during the run (not by this work), so the two rebuilt core presets
(mix_1a75d8dc6efffcfa and the all-mods one without fighters, 3628 cards / 7061 abilities) carry new Buddyfight card data while
the manifest and loader pins still hold the old hashes. The installer stopped before it touched the manifest, the loader and the
live cache, so the game still loads the earlier install (Ren fix in). Those two preset folders no longer match their pins until
the next install. Finish: once the Buddyfight work is done, `quick_install.py --changed shared dz_tb_buddyfight` (game closed).

Install (12:49-12:54): my `quick_install --changed shared dz_tb_buddyfight` collided with the Buddyfight session's own
`quick_install --changed dz_tb_buddyfight shared` started the same minute (Permission denied / file not found while copying the
live cache). Theirs finished; checked after: pins unique, every core preset on its pin, live cache = mix_e3897424d2c6c55f
262 / 262 files identical, live 1510 / 1010 / 0510 / 6170 = the built files, loader rebuilt 12:53. Lesson: before an install,
check no other quick_install / build_presets is running (Get-CimInstance Win32_Process command lines).

## Round 2: learn on every untrained vintage CPU deck (later 2026-11-15)

New vgsim pieces:
- `train.Recorder` "battle ended with a hitting attacker left" (an attacker left whose power + boost >= the opponent
  vanguard's). 0 in 600 fights: the CPU's skipped attacks are weak units that could not hit, so "battle ended with
  attackers left" (~1 / fight) is not a misplay.
- Patches `trigger_hit.lua` (trigger power to the attacker when it turns a miss into a hit, counting drive checks left)
  and `guard_at4.lua` (at 4+ damage with 5+ cards, add the smallest guard that stops a hit). Both from the costliest
  unfixed coach notes. **Both rejected**: trigger_hit lost on 9 decks (146: 156 -> 143, z -3.4), guard_at4 neutral to
  slightly positive (691 92 -> 102 z 2.4, confirm 0.8). The coach's "power to the attacker" / "should have guarded"
  advice does not hold up in paired fights. trigger_hit is out of learn.HABITS; guard_at4 stays as a candidate.
- **learn bug fixed:** test folders were reused across opponents and AI-file versions (run_jobs resumes old fights,
  paired() matched deck + player only), so 691's base mixed Super-pool games with greedy ones from an older AI. Test
  folders are now per opponent + AI signature, and paired() is given only that opponent's rows. Earlier 691 / 291 / 293
  / 296 results of this round were cleared and rerun.
- **ai_training.py verify fixed:** its reference was the INSTALLED file + plan patches; ability_rules keeps the first
  rules table, so a new per-card rule (0310) looked like a bad build. Reference = retail file + plan now; checked 0310
  by hand (retail + plan = built, 6 / 6).

Kept (all shared AI files, built + verify OK):

| deck | AI | change | base -> with (200) | z / confirm |
|---|---|---|---|---|
| 135 | 0610 | guard_enough5 | 132 -> 138 | 2.12 / 1.63 |
| 132 | 0310 | act_no BT01/078 #1 | 118 -> 138 | 2.36 / 4.3 |
| 143 | 1610 | guard_enough5 | 132 -> 138 | 2.12 / 2.14 |
| 140 | 1110 | guard_enough5 | 156 -> 162 | 2.12 / 2.33 |
| 131 | 0210 | guard_enough5 | 167 -> 174 | 2.33 / 2.53 |
| 141 | 1210 | guard_enough5 | 162 -> 168 | 2.45 / 2.12 |

Nothing kept for 137, 138, 144, 130, 133, 136, 146, 30, 691, 291, 293, 296.

**Install NOT finished:** two `quick_install --changed shared` runs (14:12, 14:16) raced the Buddyfight session's
rebuilds of mods/dz_tb_buddyfight (14:13, 14:19). The loader was rebuilt ~14:15 but the live cache's card_registry.bin
is not pinned. The Buddyfight session was told; its next `quick_install --changed shared dz_tb_buddyfight` ships these
AI changes and fixes the pins.
Buddyfight session reply (14:25): it stopped writing mods/ and will not install without the user's OK. mods/dz_tb_buddyfight is now
1.0.7 with rows using filter 921, which only engine 10.6.178 has (built in output/engines/engine_10_6_178, NOT installed);
mods/shared also holds its merge_shared choice rows (labels 3414-3421) + pack_step art. So the finishing install must be:
install_engines 10.6.178, THEN quick_install --changed shared dz_tb_buddyfight. A shared-only install would ship filter-921
rows on an engine without it.

## Round 3 (no installs, user: "do more ai work without installing anything till i give an ok")

- **Today's six kept changes vs the CPU decks** (cross, each deck vs all vintage CPU decks on their own AI, seed 71, 6
  per pair, the change switched off by a test patch since the live cache already holds the new files): 132 82 -> 118
  (z 5.3), 131 100 -> 112 (z 2.8), 140 84 -> 90 (z 2.5), 141 103 -> 106, 143 115 -> 117, 135 130 -> 131. None worse:
  safe to install with the pending engine 10.6.178 + quick_install.
- `call_front.lua` (call a grade 2+ attacker to an empty front circle when ending the main phase): fires almost never
  (3 of 142 main-phase ends had an empty front circle + a grade 2+ unit in hand); all decks 22 up / 14 down (z 1.3).
  Not kept. The coach's "call to front" cases are mostly late turns with small hands.
- `no_guard_budget.lua` (test: guard_budget4 off): all decks 2 up / 23 down (z -4.2): guard_budget4 is right, stays.
- **BLOOD decks (291 / 691) lose the greedy mirror (~46 %)**: on the same deck the CPU placed 502 guardians and 27
  perfect guards in 80 fights, greedy 891 and 94. `guard_more.lua` (guard_at4 widened: 3+ damage, 4+ cards, perfect
  guard from 4 damage when two shields can't): held-out seeds 53 / 59 / 61 x 100: 291 46 -> 57 % (z 3.9), 691 47 -> 58 %
  (z 4.0). BUT vs the CPU decks 291 went 168 -> 156 of 240 (z -1.9), and across all decks in mirrors it loses (z -3.6).
  Greedy attacks with everything, so guarding more pays against it and not against CPU AIs. NOT in plan.json; a real
  human opponent is the open question (in-game feel would decide).
- Lesson for learn: it only measures vs the greedy mirror (or the Super pool with --vs). A kept change should also be
  checked vs the CPU decks (cross) before an install, as done above.

## Round 4: visible blunders, a vgsim guard fix, Super mod (2026-11-15 evening, no installs)

- Visible-blunder rates (2400 mirror fights, CPU | greedy per fight): attack below the target's power 0.42 | 0.17 (mostly
  vanguards attacking for the drive check = normal play), lethal hit taken with enough shield 0.18 | 0.06, calls over a
  unit 0.10 | 0.02 (almost all deck 140 Tachikaze, on purpose).
- **vgsim fix (lua_ai._multi_guard):** an attack on several units ("battles all front units": THE BLOOD, Vermillion's
  ACT) is answered in the game through FightLuaUpdate_MultiGuard_Target (AI 0097 / 0099 -> MultiGuardTargetSelect:
  every unit's prio is zeroed first, the vanguard gets +10000 when a hit loses, 0 when the attack can't hit it) and then
  FightLuaUpdate_MultiGuard_Guardian (Common_GuardStep, like Guard). vgsim used the Guard hook with the first target.
  Modelled INFERRED from the Lua (highest weight wins; all 0 = no guard; both asked again after each placement); the exe
  call site was not traced (hook names sit in many copied Lua-state blocks, no direct code reference found).
  After the fix: BLOOD 291 vs greedy 14 / 20 (was ~46 %), lethal hits with shield 25 -> 0. **The "BLOOD under-guards"
  finding and guard_more.lua's gains were a vgsim artefact** (good that guard_more never went in). Our guard patches
  wrap only FightLuaUpdate_Guard, so in the game they never ran on multi-target attacks either.
- `guard_lethal.lua` (add guards only on a losing hit): its cases were all the multi-target ones above; not kept.
- Super mod deck lists: all 11,560 now readable (vgsim/super_deck_text.py -> F:\DD2 Super Mod Data\features\decks\readable,
  one file per format + their nation number, code + name per card, 0 unknown ids).
- Super mod AI: Ghidra headless decompile of their dinput8.dll card-tag analyser started (output/super_dll_re).

### Super mod DLL: where their AI's card tags come from (Ghidra, 2026-11-15)

- Ghidra 12.1.3 headless (E:\ReverseEngineering), project + script in output/super_dll_re (copy of F:\DD2 Super mod\dinput8.dll;
  scripts/DumpTagAnalyser.java). Output out/tag_analyser.c; root.c = FUN_2b60c4210 (rva 0x234210, Ghidra image base
  0x2b5e90000), the prelude WRITER: "local A" rows {%u,"%s",...} + ",ty=..,tr=..,sh=..,pw=..,ab=..,pf=..,nk=..,pk=..,gs=..,
  tf=..,ca=..,ba=..,ox=..,du=..,mt={" + ",sx=%d,sr=%d" ",mu" ",uc" ",ru,cr" ",dv" ",ak={" ",lk,lr,lg" ... and AG_Sw / AG_Hash.
- Most tags are a STATIC table in the DLL: DAT_2b63124a0 (rva ~0x4824a0), 0x50-byte records sorted by card id (binary search
  over 0x178c = 6028 rows): +0 id, +4 mu, +5 sx, +6 uc, +0x10 sr (short), more fields per the later printf calls. A second
  table DAT_2b626bc20 (0x2538 ushort pairs) is searched by card id too. The base fields come from the live card record.
- Next: map every record offset to its tag name from root.c's printf calls, extract both tables from the DLL file, rebuild
  `local A` for any deck in vgsim (Super pool ids), then run their brain Lua (scratchpad super_ai.lua dump) in vgsim and
  measure it; port rules that win into our AIs. No game launch needed.

### Super deck library organised (user: "do all of that")
`vgsim/super_deck_text.py` -> F:\DD2 Super Mod Data\features\decks\readable: <Format>/<clan or nation>/<era>/<boss>/<tier> - <name>
[<id>] - <playable | missing N>.txt. Era = newest card (original split Early BT01-03 / Limit Break BT04-08 / Break Ride BT09-11 /
Legion BT12-17; PR doesn't date), boss folders (<3 lists -> "Other bosses"), identical lists merged (12; ~340 same-main lists
differ in G zone), files in our deck-import format (our codes when playable: 3,888 of 11,548), index.html (filters, links) +
INDEX.csv. Collab nations 7+ named after their top boss (their numbering differs from ours above 6).
Deck page with card images (user: "when u click on the deck it shows card images and numbers"): `vgsim/super_deck_art.py`
makes readable/img/<Super id>.jpg (132 px; our cards from the game via art.Art, Super-only cards from the extracted faces):
15,906 of 15,961 cards, 55 without a face. index.html (8 MB) embeds every list's cards; clicking a deck opens the grid
(count badges, grade order, first vanguard, G zone, missing cards outlined orange, sources). Rebuilding the library keeps img/.
Preview: launch.json "super-decks" (http://localhost:8767), or open index.html directly.

## 2026-11-18: Tristen's pack had the bug (author's AI 9170)

User: "ren also sacks units that could of attacked for rageing forms stand skill". In Tristen's pack (I:\Dear Days 2 Author) Ren 50
is the AUTHOR's row (recipe 270, AI 9170 = our 2026-11-12 PR training, built from his packs/cpus/tristen_ai/ren_logic.lua), which
never got raging_order. vgsim with `VGSIM_POOL=author` (reads AI files from his archive), deck 270 vs greedy, 120 fights seed 43:
before 87 wins, "cost used a front rear-guard that had not attacked" 64; after 94 wins (+7 / -0 paired), 0.
Fix (user: "Patch 9170 in pack"): new `tools/addon/fix_pack_ai.py 9170 raging_order` wraps his installed file with our patches
(vintage only). His AI files are Lua TEXT, so the wrapper loads with mode "bt" (ai_training.compile_wrapper's "b" gave 120 load
errors on the first try; rewrapped). Rerunning recovers his original from the wrapper and rewraps. A reinstall of his package
undoes it; the lasting fix is raging_order in ren_logic.lua through an upstream PR (user's OK first).
