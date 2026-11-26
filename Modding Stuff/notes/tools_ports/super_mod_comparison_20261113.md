# DD2 Super mod vs our mod (2026-11-13)

Read-only look at `F:\DD2 Super mod` (nothing in it was changed except the save, see the bottom).
Its deck tools live in `tools/super_deck_builder` (see `deck_import_export_decklog_20261027.md`).

## How it is built

| | Super mod | ours |
| --- | --- | --- |
| card data | baked into one rebuilt archive: `app/data.lpkg` index 152,033 entries, 55 parts, 108 GB | retail archive (50,418 entries, 33 GB) + toggleable mods through `modloader/` (overlay, `card_registry.bin`) |
| engine | `dinput8.dll` "VGDD2Mod", 5.6 MB, **MinGW/GCC build, a separate code base** (needs `libwinpthread-1.dll`); settings in `VGDD2Mod.ini` (+ `_vp`, `_eg`, `_clan` ini); log `VGDD2Mod.log` (off) | our donor-family engine (MSVC, `vgdd2_engine.log`, `EngineSelfTest` export) loaded by the mod loader |
| CPU AI | Lua AI layers compiled into the DLL (`aigood.lua` .. `aigood5_*.lua`, `PM.*` Premium AI), ~60 `AiGood*` / `AiPm*` switches | our per-card Lua tables (`vgdd2_ai_cards.txt`, trained AI, fighter versions) |
| decks | `VGDD2Mod_decks.tsv`: 11,560 lists (5,815 Standard / 5,745 Vintage; prem-* 3,865, Decklog dl-* 3,070, official JP recipes 2,533, YouTube 413 ...), used for CPU / Yuki random decks; deckpool built by "Grok Bot" | `decks/` lists + our deck library |
| deck storage | the save's own slots; `DeckLimit=200` (slots 101+ in a spare save area); **does not read `library.bin`** | `library.bin` deck library (unlimited, nation tabs) |
| graphics | ReShade (`dxgi.dll`) + texture dump/replace add-ons, 18 replaced textures in `texreplace/` | none |

Leftovers show it once ran our tester add-on: `vgdd2_engine.log` (engine 10.6.94+vt18, last written 2026-11-12 21:59), `vgdd2_ai_cards.txt`,
`vgdd2_cpu_versions.tsv`, `vgdd2_fanchars.txt` (incl. our DD2_Rp fighters 58-62). The current DLL has none of our engine's strings, so
those features are probably gone there (the game was not run to check).

## What it has that ours lacks

**Cards: about 19,900 more (28,895 vs our 9,906 incl. 3,124 mod cards).** Every Super-only card has an English and Japanese name;
about 90 % have ability text (D/DZ 10,863 of 11,906, V 3,613 of 4,027, G 3,496 of 3,741). Text says nothing about whether the
abilities are encoded right.
- Whole G era: 56 sets, 3,685 cards (G-BT01-14, G-CB01-07, G-CHB01-03, G-EB01-03, G-FC01-04, G-TD04-15, G-TCB, G-LD, G-TB, G-THD ...). Ours: G-TD01-03 only.
- Whole V era: 58 sets, 4,027 cards (V-BT01-12, V-EB01-15, V-SS01-10, V-TD01-12, V-PR 540 ...). Ours: none.
- D/DZ sets we lack: DZ-BT14-17, DZ-LBT03, DZ-SS04 / 12-19, DZ-TB01-03 (Buddyfight etc.), DZ-TBP01-02, DZ-PS01-03, D-TB01-07,
  D-TTD01-05, D-VS01-06, D-PV01, D-PS01 (6,513 cards). Plus far more promos and parallels in shared sets (D-PR 1,923 vs 470, PR 811 vs 146, DZ-BT13 288 vs 1).
- Other games / collabs: Monster Strike (MBT01, MTD01, MB, MBD1-3), Kadokawa KAD1-5, HS05-08, FC01, TD15, BCS/BSF prize cards.

**Engine / rules features (from its ini and the ~630 setting names in the DLL)**
- "Premium" (its name for Vintage): D/DZ cards allowed in Vintage decks, and old-era mechanics as rules: Lord, Delete, Limit Break enablers,
  Legion, Stride as a rule, G zone abilities, G guardians, Ultimate Stride, heart cards, Imaginary Gifts (Force/Accel/Protect, I/II),
  markers, V tokens, tickets in the token zone, over-trigger cap. Ours does Vintage per set with card-specific engine code.
- Card-mechanic extensions for its collab sets: win-the-game op, back-row-left/right zones, booster end timing, Ave Mujica "unlocked",
  attack redirect, vanguard trigger copy, Monster Strike "Monster BOX", Shaman / Touken / CoroCoro / Mushiking extensions.
- CPU Fight: Standard / Extreme Fight / Clan Fight toggle, 46 NPCs unlocked, Yuki plays random decks from your decks + CPU decks,
  random fighter / deck options, CPU "final turn" music, era selector, AI fix that teaches the CPU cards its recipe lacks.
- Quality of life: smooth high-refresh rendering at 144 with 60 logic ticks (also in fights), window size kept, phase skip without
  the yes/no prompt, yes/no text for mod-card prompts, skip splash, Fight opens CPU Fight, deck editor Auto Fill, deck copy key,
  200 deck slots, VP bonus (daily first win, streaks), Energy Generator / token art choice per deck, UI rarity marks and nation flags.
- Performance: Lua GC / allocator tuning, texture pool, thread-affinity fix, fast locks.

## What ours has that it lacks (or that its current DLL dropped)

- **Online play**: it sets `DisableOnline=1` (Steam reported offline: no world/room/ranked fights). Ours keeps rooms, lobby tag, spectating.
- Unlimited deck library with nation tabs (it is capped at 200 save slots).
- Replays (.vgr), autoplay, freeze recorder, paralyze sparks, D-Legion handling, our fan fighters 47-63 + fighter versions /
  linked fighters (only in the leftover add-on files; not checked with the new DLL).
- Our own sets and fan cards: D-IB01 (Bomb markers) and our vintage set builds (BT16 164 vs 124 cards, BT17 164 vs 121,
  EB07-09 / EB11 / TD12 / FC02 have more printings with us). Toggleable mods and presets instead of one baked archive.
- vgsim (rules simulator, exe oracle) and the trained CPU AI pipeline; the Decklog importer (now copied for it).

## Watch out

- Same `Saved Games\VGDD2` folder as ours (SV_000, library.bin), but different card ids (2,211 ids are other cards, ~19,900 exist
  only there). Decks or cards written for one install show up in the other.
- 2026-11-12 we wrote 4 Decklog decks into SV_000 slots 3-6 for it (backup `output/backups/super_save_before_deck_*`).
- It ships CreamAPI (`cream_api.ini`, replaced `steam_api64.dll`), like our install.

## Their CPU AI (looked at 2026-11-13)

- ~9,700 lines of Lua stored as text inside `dinput8.dll` (three blocks: `aigood*.lua` rules ~5,400 lines, per-card / Premium
  `PM.*` wrappers ~4,000, accel-circle helpers ~400). It wraps the game's own fight_ai functions and replaces chosen decisions
  (ride, call position, main phase order, attack, guard, cost, target, lock/unlock, Music, gifts, G assist, mulligan).
- Hand-written rules over a per-card tag table `A` (grade, power, shield, trigger, keywords, "finisher" groups `rq`, restand `sx`,
  lock data ...), with ~60 `AiGood*` / `AiPm*` switches in the ini. No search or simulation: e.g. `agNeedForGuard` = keep
  10000 / 20000 / 25000 of shield at 3 / 4 / 5 damage (a sentinel counts 15000); `agPlan` = the deck's highest-grade card with
  a restand + named groups, `agReach` = can its groups stand this turn. Deck-specific bodies for named cards (Fantome, Astral,
  Gab, Charm ...).
- Not measured against ours: different engines and no shared test bench. Ours = per-card retail tables + trained patches chosen
  by paired vgsim games (vintage CPU vs greedy 62 -> 69 %).

## Reuse for vgsim (measured 2026-11-13; user has the OK to use everything)

- First AI rule ported (`vgsim/ai_patches/keep_guard_shield.lua`, their agNeedForGuard): 66.2 -> 66.4 % vs greedy over all
  vintage CPU decks, seeds 31 + 37, 40 fights each; 41 of 44 runs identical. No gain, not installed.
- Their archive has 48,012 ability rows (ours 15,922). Of the 17,370 Super-only cards with abilities, 11,022 (63.5 %) use
  only event / condition / cost / action numbers that our own cards already use; 3,316 more are blocked by one new number
  (event 499: 477 cards, cond 699: 267, action 1108: 131, action 833: 108 ...). Caveat: their extension numbers may mean
  something else than ours in our custom ranges (our actions 430+, conditions 1000+, events 470+ / 900+): check before trusting.
- Their 11,560 deck lists (VGDD2Mod_decks.tsv) can be matched to card codes for vgsim training / test decks.

## Super pool in vgsim (built 2026-11-13)

- `VGSIM_POOL=super` (carddb.build_super_db) builds `vgsim/cache/carddb_super.pkl` from the Super mod's archive only: 28,895
  cards, 25,351 with abilities, 230 CPU recipes. The normal cache is untouched. In that pool vgsim plays retail rules:
  `engine_at_least` is off (none of our engine hooks), and our-engine card ids are switched off (LB4_ENABLERS,
  NOUVELLE_VAGUE, BOMB_ID, GRANT_BIND: other cards at those ids there).
- `python -E -X utf8 -m vgsim.super_check [--tsv]`: greedy vs greedy over its 230 CPU recipes / 11,560 deck lists; report in
  `vgsim/runs/super_check[_tsv]/report.md`. "Clean" = no NOT IMPLEMENTED and no number only our engine defines; it does
  NOT prove the card does what its text says.
- Deck lists run: 11,560 fights, 34 crashes (all the greedy player attacking a missing vanguard, `g.vg(op)` None), every
  fight finished. 13,353 of the 25,351 cards with abilities were in a deck; 11,069 clean (82 %): D/DZ 88 %, old vintage 93 %,
  G 74 %, V 65 %. 588 cards in the pool use a number only our engine defines (233 of them in the decks).
- Biggest gaps by cards affected: condition 699 (277 cards), action 848 (148), condition 369 (123), 392 (88), 393 (84),
  808 (53), 748 (48), action 1108 (46), condition 584 (43).

## Measuring their AI (2026-11-13): not possible faithfully

- Their AI = the main Lua (9,353 lines, from 0x31df80 in dinput8.dll) + a 393-line helper (`AF_DeckFix`, 0x38fbc0) + a prelude
  the DLL writes per deck: `local A = {...}` card tags, `AG_Sw` switches from the ini, `AG_CL`, `AG_Hash`, Premium live state.
- A-table positions 6-13 are their own replacements for the game's per-card AI rows (ComPrioList, written into the live
  table by agRows); `nk`, `rq`, `sx`, `vk`, `mu`, `lk` ... gate most rules. All come from a C analyser spread over one large
  function (row printer at dll rva 0x2351df-0x237494, values in locals) - not extracted. The log never dumps the table.
- A run with guessed tags would measure a crippled AI, so no head-to-head was run. Only exact route: read the prelude text
  from the running Super mod's memory during one CPU fight (user launches it; then measure in VGSIM_POOL=super).

## Their exe fix "AutoPickPos" - also missing in ours

- Exe 0x14013de80 maps the Lua AI's AUTO answer to the ability; at 0x14013dfa5 the no-flag branch does `cmp r9d,[rax]`
  (44 3B 08: ability index vs the list position in the weight entry). The flag branch compares `r11d` (position). Their patch:
  44 3B 08 -> 44 3B 18 (`cmp r11d,[rax]`). Their log text: without it the CPU never uses optional AUTOs of cards whose
  first listed AUTO is not ability 0. Same bytes in our exe (file 0x13d394 pattern); no patch in our engine / loader.
- Checked 2026-11-13: card +0x9c / +0xa8 is the card's FULL ability list in row order (card_ability_at 0x1401156b0, as our
  dzbt11_e4.c / lbt02_e4.c use it), so position == ability index whenever a card's indices run 0..n-1 without gaps. ALL
  9,039 of our cards with abilities do; the Super pool has 779 cards with gaps (its own rows, e.g. DZ-TB01/003 = 1-6), which
  is why the Super mod needs the patch. For our cards the bug cannot fire: no engine patch, no vgsim change (vgsim already
  plays what the game does), and our trained AUTO "yes" rules on index > 0 do act in game. Unverified corner: an ability
  GRANTED onto a card, if the game appends it to that list with its source index - none of our rules depend on it.
  If we ever ship a card whose ability indices have a gap, add their patch (44 3B 08 -> 44 3B 18 at 0x14013dfa5, memcmp-checked).

## Their decks we can play with our cards (2026-11-13)

- Matching each card by code (parallels to their base number) with the same name, else by name in the same format:
  3,752 of the 11,560 lists use only cards we have - 2,900 Standard, 852 Vintage (31 more Vintage lists dropped: they mix in
  D cards, which only their "Premium" rules allow). Sources: official JP recipes 1,387, Decklog 911, their Vintage recipes
  355 + Premium 316 + vin 153, YouTube 305, game decks 151.
- 648 lists miss only one card, 401 two. Most often missing: G-FC01, PR, V-SS01, G-TB01, D-BT10 parallels/EX, G-BT14.
- The count grows as we add sets: rerun the match after each set.

## Deck pool in vgsim (built 2026-11-13)

- `python -E -X utf8 -m vgsim.super_decks build` -> `vgsim/data/super_decks.json`: 3,752 lists in OUR card ids (2,900 Standard,
  852 Vintage). Rerun after each new set (needs `vgsim/cache/carddb_super.pkl`; the normal card cache must be current).
- train / learn: `sd:<their deck id>` for one list, `--decks` / `--vs super | super-std | super-vin` for the pool. Pool decks play
  AI 0099. That AI has rows only for its CPU decks' cards, so `super_decks.deck_fix` adds rows (make_ai_table.rows_for values)
  before every think and again after every TableSetInit (the AI rebuilds its tables inside thinks; a reload puts its own
  TableSetInit back, so the wrapper is checked by identity). Without it the pool side errored ~1,500 times per 350 fights.
- Checks: 3,752 greedy fights, 0 crashes; our Vintage CPU decks vs 10 pool decks each (lua vs lua, 357 fights): our decks win
  203 (57 %), 0 Lua errors either side; Standard (149 fights): our decks win 97, 0 crashes (AbilityCall_Position errors on both
  sides = existing vgsim gap).
- Example: `python -E -X utf8 -m vgsim train --pairs cross --decks cpu --vs super-vin --per 20 --p1 lua --p2 lua -n 4`

## First training run against the pool (2026-11-13)

- `vgsim.learn --vs super-vin --p2 lua`: each game meets a different Super pool deck (learn.opponent, fixed shuffle by game
  number so paired tests stay paired). 8 own-AI vintage decks, 40 new games each, changes tested on 200 paired fights x 2 seeds.
- First run crashed on 7 decks: card 18073 left our cache when mods were installed (registry 08:59); super_decks.pool() now
  skips decks with cards the cache lacks; pool rebuilt = 3,797 (Standard 2,945, Vintage 852).
- KEPT (vgsim/ai_patches/plan.json; INSTALLED 2026-11-13 via own_ai.py build on + quick_install --changed own_cpu_ai, checked in the installed 6291 VGFIX_RULES.no and 6173 VGFIX_PICK): 6291 THE BLOOD (Vermillion) rule `no BT08/099 #0` (never pay Dragon Monk,
  Ginkaku's CB1) 157 -> 171 of 200, confirm z 3.27; 6173 Tsukuyomi pick `BT03/038 #0 best` (Godhawk, Ichibyoshi's search)
  117 -> 126, confirm z 4.04. Nothing kept for 170, 290, 292, 293, 296, 691. no_reride3 lost again everywhere (z -3 to -6).
- Install: mod_pipeline/own_ai.py build on, then quick_install.py --changed own_cpu_ai with the game closed.
