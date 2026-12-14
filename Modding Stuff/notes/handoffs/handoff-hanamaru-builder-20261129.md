# Hand-off: hanamaru-builder, Touken Ranbu -Hanamaru- deck sets G-THD01 / G-THD02 (2026-11-29 / 30)

Test builds only (`output/test_mods`), checked by the tools. Nothing installed, nothing committed, nothing sent out; no edit to
`tools/addon/*.py`, `notes/sets/g_parked_abilities.json`, engine sources or main vgsim. The user asked for these Japan-only deck
sets on 2026-11-29 after getting English proxy faces.

## Hand-off lines
- `G-THD01 0.1.2 HANDED`: mod `output/test_mods/vintage_g_thd01`, folder `sets/g_thd01_touken_ranbu_hanamaru`, 23 cards, vgsim
  **4 decks / 1,200 fights / 0 crashes**, unknown codes none, text gate 0 unparked, name parts 0 findings, exe checks 0, 0 visual
  findings, **1 INEXACT + parked** (018 #0, park file below). Never completed in fights: 022 #0 (Forerunner; Urashima is an extra card, not in a
  printed deck: generated decks mix clans).
- `G-THD02 0.1.0 HANDED`: mod `output/test_mods/vintage_g_thd02`, folder `sets/g_thd02_touken_ranbu_hanamaru_2`, 24 cards, vgsim
  **4 decks / 1,200 fights / 0 crashes**, every AUTO / ACT completed, text gate 0 unparked, name parts 0, exe checks 0, 0 visual,
  **1 INEXACT + parked** (018 #0).
- Forced probe `output/hanamaru/probes/hanamaru_probe.py` on the real built cards: **0 failed** (K Kogitsunemaru hand / bottom / top,
  S Yasusada SC -> soul -> CC with yes/yes, yes/no and no, H Hasebe +3000 only in the first battle, attacking and boosting).
- Rebuild: `& 'output\hanamaru\scripts\chain_all.ps1' -V1 <thd01> -V2 <thd02> [-Only thd01,thd02] [-SkipChecks]` (records + specs +
  import on the light lane, build + audit + vgsim on the heavy lane). Checks only: `output\hanamaru\scripts\checks.ps1`.

## Ids (g_ids_free.py 2026-11-29: free against retail, author packages, all mods / test mods / specs; author 13.1.2 has none there)
- G-THD01/NNN = 28400 + N (28401-28423); G-THD02/NNN = 28430 + N (28431-28454). No SP printings. Block 28400-28459 claimed.
- Nation 16, clan 27, Vintage regulation, races 43-49, rarity TD (7): same marks as touken-builder's three sets.

## Sources (DingDongDB has NO G-THD card: not in its sitemap)
| what | source |
|---|---|
| JP text, JP names, kana, stats check | official card list, `https://cf-vanguard.com/cardlist/?cardno=G-THD01/001` (user found it; the page loads `/manage/card-list-user/detail?cardno=...` JSON): `output/hanamaru/official.json` (47/47, `scripts/fetch_official.py`, 1 req/s). JP text through `tools/vintage_text.py jp()` as DDB txtJa (same official format) + bare icons 【カウンターブラスト】/【ソウルチャージ】/【カウンターチャージ】 -> {i:8}/{i:13}/{i:18} |
| JP faces | official PNGs `images/cardlist/G-THD0102/thd0N_NNN.png` (350x510, `output/hanamaru/official_faces/`) |
| EN faces | the user's proxies `B:\Cardfight Vanguard\Hd Cardfight logos\Cards\Card Images\001-047.jpg`, resized to 350x510 RGB PNG (`scripts/hanamaru_faces.py`) |
| EN text | read off the proxies (`output/hanamaru/texts_src.py` -> `texts.json`, 41 cards; the 6 vanilla triggers have none), in game markup |
| stats / rows | DD2 Super mod (`F:\DD2 Super Mod Data\sets\2_G_era\G-THD0N ...`), cross-checked: Super vs official **0 stat diffs**, vs wiki CardTables (one wiki slip: G-THD02/013 shield 5000, card and official say 0) |
| printed deck lists | Super deck DB `prem-P12-G-THD01` / `-G-THD02` via `g_trial_deck.py`: 50 main + 16 G each (wiki: 66 cards per deck). The wiki lists G-THD01/008 Yamabushi x4, but its counts then add up to 51 main cards; the Super says x3 (= 50), kept |
How the pipeline takes them: `scripts/build_ddb.py` writes a DingDongDB-shaped `_data/dingdongdb.json` per set (EN record + JP record,
`_en_p` / `_jp_p` = markup paragraphs); `make_specs.py` of both folders has a 3-line patch reading those (marked hanamaru-builder).
Proxy mapping: `output/hanamaru/proxy_map.json` (47/47, read off the printed codes; 011 = G-THD02/005, 015 = G-THD01/005 also by
name). Every card has a proxy; no proxy unplaced. Not built: the RRR/signed prints in the wiki gallery (G-THD01/003, G-THD02/005;
no proxy, same card).
Proxy text slips (EN text kept from the proxy except where the effect differs): G-THD01/006 prints its two paragraphs the other way
round with the first-battle one labelled AUTO; the card (official JP) and the rows have CONT first, then AUTO, so that order + {CONT}
is used. Race brackets written <<...>> as the other Touken sets.

## What the commander has to add (pack tools)
These are deck sets only (no booster): `SETS` entries + two shop decks after G-TTD01.
```python
# SETS (Tristen's pack as the other Touken sets; JP release 2017-10-06, both the same day)
("G-THD01", ["g_thd01_touken_ranbu_hanamaru"], "vintage_g_thd01", None),
("G-THD02", ["g_thd02_touken_ranbu_hanamaru_2"], "vintage_g_thd02", None),
```
```python
# shop decks right after the G-TTD01 block (same shape as yours; recipes 200 / 201: author 13.1.2 uses up to 183, ours 184-199,
# 200 / 201 appear nowhere in make_tester_addon.py). The user's box pictures: B:/.../Decks/trh-1.png / trh-2.png -> pack/ below
for _code, _folder, _rec, _t, _tj in (
        ("G-THD01", "g_thd01_touken_ranbu_hanamaru", 200, "Touken Ranbu -Hanamaru- Deck Set 1", "「刀剣乱舞-花丸-デッキセット 第1弾」"),
        ("G-THD02", "g_thd02_touken_ranbu_hanamaru_2", 201, "Touken Ranbu -Hanamaru- Deck Set 2", "「刀剣乱舞-花丸-デッキセット 第2弾」")):
    if any(_folder in folders for _, folders, _, _ in SETS):
        G_DECKS_AFTER_MT01.append((_code, _folder, _folder, 27, "刀剣乱舞", G_DECKS_AFTER_MT01[-1][5] + 1, _rec, _t, _tj))
        # clan = the number 27 (commander 2026-11-30: his modtool.CLANS has no "touken ranbu")
```
- **First shop recipes with a 16-card G zone** (G-TTD01 has 4; each printed Hanamaru deck has 4 x 4 G units). Check the pack build
  takes a 16-card G zone in the recipe (deck_recipe G list) and the shop shows it.
- JP titles from the official card list's product line 「刀剣乱舞-花丸-デッキセット 第1弾/第2弾」 (G-THD01/02, 2017-10-06); EN titles =
  the wiki / Super names.
- Deck lists: `sets/g_thd01_touken_ranbu_hanamaru/decks/g_thd01_touken_ranbu_hanamaru.txt`,
  `sets/g_thd02_touken_ranbu_hanamaru_2/decks/g_thd02_touken_ranbu_hanamaru_2.txt` (first vanguard 014 each, Forerunner).
- Tile art staged unchanged: `sets/g_thd01_touken_ranbu_hanamaru/pack/g-thd01_deck.png` (= `B:\...\Decks\trh-1.png`),
  `sets/g_thd02_touken_ranbu_hanamaru_2/pack/g-thd02_deck.png` (= `trh-2.png`). NOTE: these are 1254x1254 square box pictures;
  G-TTD01's trtd-1.png is 600x1090. Check the tile tool fits / crops them.
- **Decision for the commander / user**: the "extra" cards are in no printed deck (G-THD01/019-023, G-THD02/019-024: Taroutachi /
  Jiroutachi / Nagasone / Urashima / Hachisuka, Kousetsu / Souza / Sayo / Yagen / Maeda / Midare). With no booster they are only
  reachable by the free-cards route or by putting them in some pack. Say which.
- Name parts (g_new_parts.py, in sets/g_era_parts.json + output/test_mods/_test_name_part_mod_jp.h; move to the shared header at
  install): **531 Hanamaru = 花丸** (vintage_g_thd01), **532 Gokotai = 五虎退**, **533 Nakigitsune = 鳴狐** (vintage_g_thd02).
  G-THD02 reads 531 too, so it needs G-THD01's part (install both). name_part_not: none needed (check 0 findings).

## Engine piece for g-gaps-3 (proposal, NOT built; park file `output/hanamaru/hanamaru_parked_20261130.json`, 2 keys)
G-THD01/018 Mutsunokami Yoshiyuki + G-THD02/018 Hirano Toushirou: "{CONT}{Hand}: If you have a face up card in your G zone, while
paying the cost for Stride of a G unit with "Hanamaru" in its card name, you may discard this card as a grade 3." Built now as retail
206 amount 3 (DZ-SS02/009 #0's effect) + their face-up G card condition: **INEXACT**, works for ANY G unit's Stride. Same gap as
G-CB06/027 / 029 (Star-vader / Deletor, already INEXACT). Wanted: the hand card's own 206 limited by the Stride request's G unit name
part: a new action (NOT 1972 / 623: g-gaps P2 took them on 2026-11-30 for its alternative Stride cost; take the next free pair)
with amount = absolute grade, replace_value = name part (531 / CB06's 217 / 406): in gc1.c's Stride weight hook (where 1971 reads
`g_gc1_stride_req.id`), a hand card holding that status counts as `amount` only when the requested G unit's name has part
`replace_value`, else its grade; vgsim mirror in `stride_grade`. Then the four rows change `steps[0].effects[0].action` 206 -> the
new action + replace_value. I did NOT build it in a bench: g-gaps is editing the same Stride-cost code (P2) right now and is the
only engine writer; it fits next to its P2 work. Merge the park file into notes/sets/g_parked_abilities.json until it lands.

## vgsim note (observed vgsim behaviour, exe unverified; NO built row depends on it)
`tools/vgsim/interp.py` `_do_select`, mode 0x20 ("you may" with no labels): on "no" it sets `f.done = True` but leaves `f.option` at an
EARLIER step's "yes" (0), so the same step's effects gated by cond_kind 18 == 0 still run. What the exe does with two option-setting
selects in one row is not verified (retail DZ-SS01/009 #0 only shows that the step goes on after "no"). G-THD01/014 #1 was rebuilt
(0.1.2) with ONE option-setting select, so nothing here depends on it. Possible patch if the exe is found to reset the option:
```python
        if take_answer(f) != ("yes",):
            f.done = True
            f.option = None                               # hanamaru-builder: a "no" is not option 0 (an earlier yes stays otherwise)
```
Found by G-THD01/014 #1's first shape (two "you may" selects in a row). The probe now runs on plain main vgsim.

## Hand rows (hand_encodings.py of each folder, block ABOVE `HAND = {}`, each with its reason)
- G-THD01: 006 #0 (CONT "during the first battle of your turn" built as AUTO on 176 your RG attacks OR 25 your VG attacks + 53 == 1,
  +3000 until end of that battle: same result, the exe has no "battle in progress" condition for their 0x100000 duration); 012 #0
  (attacks or boosts vs a vanguard: kind 5 on 0x25000e + filter 907 = 2, as G-BT08/032); 014 #1 (two "you may": 0x10020 selects kept,
  their 808 results -> 0.1.2: the row is "you may" (flags 0x10000, BT03/047 shape) and soul-charges in step 0 with no select, step
  1 keeps ONE 0x10020 select for the soul move, step 2 = condition 18 count 0); 018 #0 (INEXACT, above); 004 #0 G guardian reminder = text row.
- G-THD02: 001 #2 (hand, then bottom (41); the third stays on top); 005 #0 ("called 3+" = kind 7 count >= 3 on 0x1f0000); 010 #0
  (their event 0x50096 -> 25 + trigger filters Hanamaru + grade >= 4); 011 #0 (as THD01/012); 018 #0 (INEXACT); 019 #2 (count the
  other rear-guards BEFORE the return: step 1 3+ -> return + 10000, step 2 2 or fewer -> return; filter 913 = not the chosen one);
  004 #0 text row.
- `_g_units()` changed in both folders: the -Hanamaru- G guardians print a "(G Units cannot be in your main deck...)" reminder first,
  so the G-guardian test looks at every paragraph (else they got a Stride row).
- Super imports confirmed against the audit: their 912 -> our 918 (per-count power), Nihongou's granted row = action 74 + duration
  0x20000 (both exe-known), Hotarumaru drive -1 (official text says ドライブ－１; the proxy says Drive-1).

## Scenario flags read (test board content, not row faults)
G-THD01: 001 / 002 / 019 #1 (the Stride text paragraph, a text row as every G unit), 020 #0 (needs a face-up Taroutachi + no face-up
damage). G-THD02: 001 / 003 / 019 #1 (Stride text), 003 #2 (status needs a battle), 004 #2 (CC only if all damage face down), 012 #0
(needs a Toushirou in the drop). The describe check's "face up" lines are the heuristic (G zone wording).

## Files
`output/hanamaru/`: proxy_map.json, official.json, official_faces/, jp_scans/ (wiki scans, used first, replaced by the official PNGs),
wiki_cardtables.json, wiki_jp_images.json, texts_src.py / texts.json, textcrops/, scripts/ (build_ddb, fetch_official, hanamaru_faces,
insert_hand, check_stats, chain_all / prep_specs / set_build / set_check / checks / lane_run), probes/hanamaru_probe.py, logs/.
Shared files written through the sanctioned tools only: sets/g_era_parts.json + output/test_mods/_test_name_part_mod_jp.h
(g_new_parts.py).

## Not seen in the game
Everything (test builds). First in-game looks to ask for: a Hanamaru shop deck (tile + list), Kogitsunemaru's ACT (hand / top /
bottom), Yasusada's double "you may", Kousetsu Samonji's mass return with 3+ / 2- other rear-guards, Hasebe +3000 only in battle 1.
