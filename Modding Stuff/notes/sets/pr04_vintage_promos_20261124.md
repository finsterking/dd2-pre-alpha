# VINTAGE-PR04: Origins / Limit Break / Break Ride promos (2026-11-24)

The set is `sets/pr04_vintage_promos`, mod `vintage_pr04` 0.1.2, built only into `output/test_mods/vintage_pr04` (never mods/).
It uses ids 27101-27134 (checked free with g_ids_free.py). Card list: `_data/codes.py`. Pack list + ADDON_LINES: `_data/pack_step.py` docstring.

## Cards
- **34 new cards.** 30 come from the user's list. 4 are promo printings of cards we already have (user 2026-11-24: "Yes, add promo prints"): Crimson Witch, Radish PR/0117, Knight of Entropy PR/0079EN, Egg Juggler PR/0183, Dimensional Robo, Daimagnum PR/0159JP. Their encodings are copied from BT11/055, BT13/033, G-TD07/013 and BT13/032, so they behave the same.
- **Blaster Blade (No Ability) = PR/0001.** The user confirmed "PR/0001EN and jap PR/0001". It has no abilities, its base is the vanilla BT01/021, and its flavour is read off the scan.
- **Codes are real printings, none invented.**
  - JP numbers stay plain. Products with no PR printing keep their own code: FC01/001, 003, 004, 007; MB/004, MB/007; VZ/001.
  - Nine JP numbers are already taken in the game by FC02's English Legion Campaign promos, which FC02 writes without "EN": PR/0132-0137, 0139, 0140, 0159. The gap file's "in ours" flag on those was wrong for the same reason.
  - Those cards take their English promo code from the Cardfight wiki: Candy PR/0067EN, Graphite Cannon PR/0071EN, Dark Band PR/0077EN, Entropy PR/0079EN, Carlos PR/0085EN, Succubus PR/0110EN, Richard PR/0111EN. Diarmuid uses its second JP promo number, PR/0170.
  - **Daimagnum = PR/0159JP** (coordinator 2026-11-24). It is printed as PR/0159, which is FC02 Victoria's plain EN code; the JP suffix only avoids that clash (spec `_code_note`). Its face is the real PR/0159 scan.
- **Listed in the pack only, no new spec:** PR/0154-0157 and PR/0235 (vintage_pr), D-PR/1347 Kaisergrader (the author's), and FC02's PR/0089EN, 0098EN, 0101EN, 0119EN, 0126EN.
- **Left out of the pack:** Pentagonal Magus PR/0080EN stays in FC02, per the user on 2026-11-23.

## Abilities (coverage.md)
50 printed abilities. **exact 11** (a retail card prints the same text, so its row is used). **hand 38** (Super mod rows that passed the importer's number checks, plus hand edits). **approx 1**. **TEXT ONLY 0** (since 0.1.2, user 2026-11-24: "fix the text only or not exact cards").
- PR/0153 Thousand Name Wyvern Knight: Super row, with gc1.c action 915 in place of their 902 ("regarded as the chosen vanguard's card", as in G-BT04/042).
- PR/0076 Silvest #1: Super row 21104#1, which the importer skipped. #0 is the deck-building date rule: **approx**, because nothing happens in a fight and the deck builder does not check dates.
- **The two former TEXT ONLY rows now use two new engine pieces** (ours, `pr04.c`, in bench_pr04; numbers claimed in pr04_claims.md, free in ours, engine_g_test, the author's 3.0 engine, vgsim and both card pools):
  - VZ/001 Blaster Blade Burst #1: **action 966** = the targets get [Power] + the ORIGINAL power of your front-row units (FL/FR, not locked) of clan `replace_value` (2 = Royal Paladin), handed to the game as action 1 (like Buddyfight's 939). Row: Super 873#1 frame, effect 966 on this unit until end of that battle.
  - PR/0236 Dandelion Musketeer, Mirkka: **history type 370** = "your deck was shuffled by your card's effect", written from aibridge.c's existing shuffle detour (no new hook); row: Super 4275#0 with condition 1000 subject 370 for their 817.
  - Engine: bench build 10.6.196+vt75 against the author's 3.0 package, self test 0 failed (9 new checks: front-row sum, other clan, locked card, any clan; 370 for your card, not another zone, not the opponent's card, not a rule shuffle). Add-on hunks for his vgdd2_engine.c + aibridge.c in bench_pr04/addon (make_addon_engine.py, pr04.c in OUR_FILES).
  - vgsim: mirrored in bench_pr04/vgsim (interp action 966, Game.shuffle history 370, game_features p4_front_orig / p4_shuffle_hist = None until a shipped engine has pr04.c), 4 tests in tests/test_pr04_engine_20261124.py pass.
  - **Pushed to main 2026-11-24 with the commander's OK:** engine pr04.c + vgdd2_engine.c + aibridge.c (mods/shared/native/donor_bt10_111), vgsim engine.py / interp.py / game_features.py / tests/test_pr04_engine_20261124.py, tools/addon/make_addon_engine.py (OUR_FILES + hunks). Not built into a shipped engine or installed yet (the user's yes): until then both rows do nothing in the game, and main vgsim treats them as "vgsim only" (VGSIM_PRIVATE=1 runs them).
  - Loader main engine: pr04.c is in the bench copy of mods/shared/native too, so a loader engine build after the push has it as well.
- Fixed in the copied pipeline: apply_hand no longer lets a Super draft overwrite a retail same-text row. coverage.py now counts the importer's text-only fallbacks as TEXT ONLY (they used to show as "hand").

## Faces
All 68 are real scans; none was made in VCC.
- JP faces: official cf-vanguard.com.
- EN-numbered cards: the wiki's or DingDongDB's English scan.
- JP-only printings: the JP face is used for EN too, as sets/pr_vintage_promos does.
- PR/0001: the English scan of PR/0001EN plus the JP scan of PR/0001.

## Checks (vgsim; the game was not started)
- visual: 0 findings over 34 cards (0.1.1), worst face match 0.01.
- describe: 5 mismatches. 2 are the TEXT ONLY rows above. 3 are false positives:
  - PR/0121: retail action 146 "cannot stand".
  - PR/0067EN: the hidden end-of-turn row returns a damage card to the deck and shuffles.
  - PR/0236: the same TEXT ONLY row as above.
- force: all 48 new abilities ran, with no gap, flag or crash.
  - "condition false" results are boards that did not meet the condition.
  - PR/0153 never got its Narukami "Noble" vanguard in the generated deck, so action 915 was not exercised there.
- fights (`_data/vgsim_fights.py --legion`, the CuriousPlayer, which uses every ACT): 19 generated gen_vintage_pr04 decks × 60 fights, 0 crashes.
  - 40 abilities completed at least once. The CONTs that never applied are Lord checks in one-clan decks, which is correct.
  - Never seen: the 3 text rows, plus PR/0111EN Richard (never called from the deck) and PR/0153 (no Narukami "Noble" vanguard).
  - An eager pass on those two: 0 crashes. Richard never triggered. PR/0153 "condition or cost not met". **Both are still unproven in play.**
- 0.1.2 with the bench vgsim (VGSIM_PRIVATE=1, so 966 / 370 run): force on VZ/001, PR/0236, PR/0159JP: VZ/001 #1 "power +13000 (original power of the front-row units)"; Mirkka cancelled on the forced board (no shuffle yet, correct). Fights: 19 gen_vintage_pr04 decks × 40 (`vgsim hunt`), 0 crashes; VZ/001 #1 completed 46× (79× CB2 unpayable), Mirkka completed 1× (after a shuffle by your card), Daimagnum #0 / #1 80× each.
- Bench vgsim suite: 882 tests, 5 failures + 2 errors, none from pr04 (bench lacks scenario/ and text_only_gate; deleted output/addon/engine_vt54-62 folders; condition 1093 has no test).
- Engine numbers: besides the new 966 / 370, the only non-retail number in the built rows is action 915 (PR/0153, gc1.c).
  - It is dispatched in both add-on engines (addon_gpieces: testers vt50+ and Tristen's).
  - It is NOT in the loader's main engine (mods/shared/native gc1.c is compiled only with DD2_G_TEST). If vintage_pr04 ever ships through the loader, PR/0153 does nothing there.
- Mirkka: the exe notes (vgdd2-engine-conditions, eFightTurnDataKind) list no known "deck shuffled this turn" history type, so it needs engine work.

## Open questions
1. (settled) Daimagnum = PR/0159JP.
2. The author's 3.0 FC02 pack (data/packs/packs.json) lists EN promos by exact code, so none of ours get in. But it also takes the prefixes "PR/013"-"PR/016", so PR/0153, PR/0158 and the kept PR/0154-0157 appear in his FC02 pack as well as PR04. His rule wins. None of our 33 codes is in his CARDS.txt.
3. Should the FC02 EN promos also be listed in PR04 (FC02_LISTED in pack_step), or sit in one pack only?
4. Engine pieces 966 / 370 are in main; they reach the game with the next engine / add-on build + install (the user's yes).
5. (settled, user 2026-11-24) Pentagonal Magus PR/0080EN stays in FC02; not in PR04.
6. (settled, user 2026-11-25: "leave it playable") Silvest PR/0076 #0, the deck-date rule, is not enforced; the card stays playable (approx).
7. build_mods declares every name part of encode_lib.EXTRA_PARTS, the same behaviour as vintage_pr; the rows themselves use only a few of them.
