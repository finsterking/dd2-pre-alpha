# Every official Energy Generator / token / Dragontree marker printing - have vs missing (2026-11-25)

Ask (user 2026-11-25): "now we need all the energy gens and tokens and makers" / "we need to find them all online".
"makers" = **Dragontree markers** (user: "no (Imaginary Gift markers but dragontree makers" -> NOT the V-era Imaginary
Gift markers). Goal: the CHANGE ACCESSORIES Energy Generator / Tokens tabs (engine egalt.c, see
egalt_accessories_20261125.md) offer every real printing. STATUS: list only, nothing built. Waiting on the user's yes.

Sources: DingDongDB card pages (every printing of a card in one page), official PNGs (JP cf-vanguard.com cardlist/<SET>/<img>.png,
EN en.cf-vanguard.com cardlist/<set lower, no dash>/<img>.png), DingDongDB CDN webp, Cardfight wiki API (samples only).
Game side = I:\Dear Days 2 Author (author db + ours), grouped by JP name (what egalt matches).
Printings were grouped by ARTWORK (image hash + checked by eye): a reprint with the same picture and frame needs no new
card (egalt already offers normal + foil of each card). Scripts + data + contact sheets: notes/tools_ports/accessory_printings_re/ (dump_acc.py, ddb.py,
fetch_all.py, getimg*.py, group.py, sheet.py, eg_sheet.png, tok_sheet.png); the downloaded scans are NOT kept (re-fetch).

## Energy Generator (JP エネルギージェネレーター, base 511 DZ-SD01/005, master type 29)

Have (7): 511 base art, 13787 D-PR/1199, 13788 D-PR/1200, 13789 D-PR/1210, 13790 D-PR/1211, 13807 D-PR/1246, 13890 D-PR/1496.

Same art as the base (no card needed): DZ-SD02..06/005, DZ-TD01..06/005EN, DZ-SS07/08/14/15/19/005 (+R), DZ-SS09/10/13/14
/005EN (+EN-R), D-PR/598EN, D-PR/886.

Missing, JP promos (24, official JP PNG found for all):
| code | what | scan |
|---|---|---|
| D-PR/851 .. 856 | Championship Deluxe 2024, 6 fighters | JP PNG dpr_851..856 |
| D-PR/907 .. 912 | 撃墜王 (Ace) gold, one per nation: DE, DS, BG, KS, ST, LM | JP PNG dpr_907..912 |
| D-PR/1552, 1553 | Championship Deluxe 2025 | JP PNG |
| D-PR/1557 .. 1562 | 撃墜王 dark, one per nation | JP PNG |
| D-PR/1671 | Championship Deluxe 2025 (VG15th, art とみながまり) | JP PNG |
| D-PR/1685, 1686 | Championship Deluxe 2025 | JP PNG |
| D-PR/1892 | リリステカップ (VG15th, art ミカガミ) | JP PNG |

Missing, English-only promos (12):
| code | what | scan |
|---|---|---|
| BCS2425/VGS08 | BCS World Finals 24/25 | EN PNG ok |
| BSF2025/02A, 02B, 05 | BSF 2025 Top 8 / Top 8 / Top 4 | EN PNG ok |
| BSF2026/VGS03a, 03b, 04a, 04b | BSF 2026 TEAMS (a) / SINGLES (b), 2 fighters | EN PNG ok |
| BCS2425/VGS03, VGS04 | BCS 24/25 | **only a wiki "Sample" (watermark)** |
| BCS2526/VGS02a, 02b | BCS 25/26 | **no scan found** |

## Dragontree marker (JP 龍樹, master type 28)

Have (2): 4401 D-BT09/T03 (base art), 8327 DZ-BT07/T03 (green field art).
Same art as 4401: D-BT10/T01, D-BT11/T01, D-BT12/T01, DZ-BT06/T02, DZ-SS22/T07, D-PR/1108EN, 1109EN, 1533, 1534 (+EN).
Same art as 8327: DZ-SS22/T08.
Missing (1): **D-PR/485** (JP) = **D-PR/230EN** (EN) - character art (will+Dress). One card, JP + EN faces.

## Tokens (master types 3 / 23 / 31)

| token (JP) | have | missing (distinct art) |
|---|---|---|
| Shadow Army 夜影兵 | 1120 D-BT01/T01, 8326 DZ-BT07/T02 | **D-PR/1240** (character art) |
| Plant プラント | 2890 D-BT05/T02 (= 10622 DZ-BT10/T02 same art), 11654 DZ-BT11/EX34 (Frieren) | **D-PR/1438** (character); **D-PR/516** (= D-PR/248EN) sunflower; **D-PR/517** (= 249EN) same sunflower, other text box; **DZ-SS08/T02** (+T02R, DZ-SS10/T02EN) tree; **DZ-PS03/T02** (+EN) rose (= V-EB03/T01, V-EB10/T01); V-era: **V-EB03/T02** (= V-TD12/T02) red bud, **V-EB10/T02** (= V-EB14/T02) flower box |
| SYSTEM CODE: X-ceed | 7532 DZ-BT04/T02 | **D-PR/1677** (character) |
| Destined Timepiece 時辰儀・宿命之翼 | 7836 DZ-BT05/T02 | **D-PR/1408** (character) |
| Stride crests (type 23): Chronojet 313, Alter Ego Messiah 343, Shiranui "Oboro" 463, Luard 493, Harri 703, Nightrose 733 | base art | **"R" printings in the retro G frame** (same picture, other frame): D-SS03/T03R, D-SS04/T01R, D-SS09/T01R, D-SS10/T01R, DZ-SS02/T01R, DZ-SS03/T01R (+EN-R) |
| Momokke, Noblesserose, Blast, Gripho Eschatologui, Brave Knights Assemble!, Soul-Stirring Clash, Rosarossa, A Silly But Fun Journey, Idealize Queen's Fort, Mushiking, Quintuplets' Memories, Love and Berry | all | none (only one art each; EN versions are the same art) |

Not asked / left out: Infinity Eyes 無限鱗粉 marker (7533 have; **D-PR/1241** character art missing) - include only if the
user wants other markers too. Imaginary Gift markers (V-GM): user said no. Monster BOX: DingDongDB has no page.

## Total to add (on a yes)

- Energy Generator 32 with clean scans (24 JP + 8 EN) + 4 EN without a clean scan (wiki sample / none) = 36
- Dragontree 1, Shadow Army 1, Plant 7 (3 of them V-era art), X-ceed 1, Destined Timepiece 1, Stride crest R frames 6
- (+ Infinity Eyes 1 if wanted)

## Engine findings that block "user sees every printing" (fix in the same round)

1. **egalt token detection misses markers**: it accepts 「name」 / name+トークン, but the cards say 龍樹マーカー (101 cards name
   Dragontree, only 14 detected - via 「龍樹」) and 無限鱗粉マーカー (0 of 39). So most Dragontree decks get NO Tokens tab
   today. Fix: also accept name+マーカー (egalt.c matcher + egalt_re/jpmatch.py).
2. **New Energy Generator ids need prprint**: the crest ability is hard-coded by id; prprint.c (author's engine) maps only
   13787-13790/13807/13890 to 511's factory. A new printing swapped in by egalt would have NO ability in the fight.
   Fix: map by "type 29 + JP name = エネルギージェネレーター" instead of a fixed list (or add each id). prprint.c is the
   AUTHOR's file: ship it in our add-on as an edit through make_addon_engine.py (like egalt_files() edits their skins.c)
   AND as a PR item to the author (a PR must work without our add-on: feedback-pr-must-be-complete).
3. **Same-name real units show up as printings**: Chronojet Dragon crest 313 also lists 300 / 8021 / 21163 / 23540 / 31002
   (real units, same JP name). The fight swap refuses them (ability rows differ) but the picker offers them. Fix: only
   list printings with the base's master type (eg_printings matches the JP name only).
4. **Printing cap**: egalt.c EG_PMAX = 24 printings per card. Energy Generator goes to 7 + 36 = 43 -> raise to 64
   (EG list = 1 + 2 x 43 = 87 items, under EG_IMAX 256).
5. **The game knows Dragontree only as id 4401** (checked in I:'s VGDD2.exe): `cmp eax, 0x1131` after the card id getter
   0x1402768c0 at 0x140126d75 (Dragontree count on a circle, also the badge), 0x140127461 (circle has a Dragontree = place 12)
   and 0x1400ee825. A marker made as another printing (8327 today, or a new one) counts as NO Dragontree: placement rules,
   counts and the badge break in fights. Today egalt slice C would swap it if 8327's rows equal 4401's. Fix: at those 3 sites
   count every Dragontree printing as 4401 (same trick as the cut-in's 511 test; hook the cmp sites, NOT 0x140126d00's
   entry, which the author's markers.c already detours), or keep markers out of the fight swap (picker only). Until then:
   keep markers out of the swap. Same check needed for Infinity Eyes (7533) if it is added.

## User decisions 2026-11-25 ("Yes, build it"; no install on I: until a yes)

- 4 EN Energy Generators without a clean scan (BCS2425/VGS03, VGS04, BCS2526/VGS02a, 02b): SKIP.
- V-era Plant arts: ADD all 3. Extras: ADD Infinity Eyes D-PR/1241, D-PR/517 Plant, the 6 Stride crest R frames.
- Build list = 51: EG 32, Dragontree 1, Infinity Eyes 1, Shadow Army 1, Plant 7, X-ceed 1, Destined Timepiece 1, Stride R 6.

## Build plan (after the yes)

- New set folder (e.g. sets/accessory_printings) through run_set.py; specs copy the base card (name, stats, type, nation,
  ability rows / text), art_jp = JP PNG, art = EN PNG (JP-only promos: JP face for every language).
- Ids < 32768, free in BOTH the author db and ours; author first on any clash.
- Name parts: none new (same names as the bases).
- egalt fixes 1-5 in bench_egalt, self tests, Tristen build + add-on port; install to I: only on the user's yes.
