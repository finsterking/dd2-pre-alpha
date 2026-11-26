# Mod schedule: every release to the end of G (written 2026-11-07)

The plan for the vintage work from BT16 to the last G product, including the G products that came out after the
V series started (June 2018). Order = English release order. Products from the same release window share one mod, as
TD13 shares vintage_bt13. Every mod goes through vgsim before it goes into the game.

Sources:
- product list and dates: the official English card list, https://en.cf-vanguard.com/cardlist/;
- card counts: DingDongDB's card sitemap, English printings, read 2026-11-07.

The counts include SP / parallel printings, so a set's own card count is lower. Things to check are marked **check**.

Totals: about 530 cards left in the original series, and about 3,860 English G printings.

## Status key
done = built (most of them untested in game) | doing = being built now | next | later | optional

Already done before this schedule:
- BT10 + TD08/TD09
- BT11 + TD10/TD11
- BT12
- TD12 + EB07 + EB08
- BT13 + TD13
- BT14
- EB06 + EB09
- BT15 + TD14

## Part A: finish the original series (vintage proper, no new rules)

| # | Mod | Products (EN release) | Cards | Status / notes |
|---|-----|-----------------------|------:|----------------|
| A1 | vintage_bt16 | BT16 Legion of Dragons & Blades ver.E (Dec 2014) | 164 | **built, vgsim-checked** 2026-11-08: 0.1.6, 181 cards, 273/273 rows mirrored, 0 crashes; not in the game |
| A2 | in vintage_bt16 | TD16 Divine Judgment of the Bluish Flames (**in vintage_bt16 already**: 164 BT16 + 17 TD16), TD17 Will of the Locked Dragon (Nov 2014, **not in it yet**) | 17 + 17 | No English TD15: per the user (2026-11-07), its cards came out in English inside BT16, so vintage_bt16 already has them. Decided 2026-11-08: we follow the English releases, so BT16 keeps its cards as they are and there is NO separate Brawler of Friendship (TD15) deck / no taking cards out of BT16 |
| A3 | vintage_eb10 (+ EB11 / EB12 later) | EB10 Divas Duet (Aug 2014), EB11 Requiem at Dusk, EB12 Waltz of the Goddess (Nov 2014) | 43 + 43 + 43 | EB10 **installed** 2026-11-09 as its own mod vintage_eb10 0.1.1 (B + W prints, tile 75; notes/sets/eb10_20261109.md); EB11 / EB12 not built |
| A4 | vintage_fc02 | FC02 Fighters Collection 2014 (Nov 2014) | 35 | **built, vgsim-checked** 2026-11-08: vintage_fc02 0.1.1, 81/81 rows, 0 crashes; not in the game |
| A5 | vintage_bt17 | BT17 Blazing Perdition ver.E (Jan 2015) | 164 | the last original booster |

## Part B: groundwork before any G set (engine + vgsim, no cards for players yet)

The G-units test (removed 2026-10-31) proved the parts in game. See `notes/tools_ports/g_units_in_vintage_howto.md`; the sources are in `references/gear_gunits_archive/`.

| # | Piece | What |
|---|-------|------|
| B1 | engine: G units | bring `gunits.c` back as a real engine part: the G deck in the vintage deck builder, the native G DECK tab, Stride in vintage fights, Generation Break (keyword 15 / 16), and G guardians (circle 22, G key) |
| B2 | engine: what the test did not finish | G guardian return to the G zone; guarding one chosen unit; an on-screen G GUARD prompt; the extra turn of G-TD01/001 (no retail row); online G guard |
| B3 | CPU AI | the AI cannot Stride: add Stride + G guardian choices to the Lua scripts (`vgdd2-cpu-ai`) |
| B4 | vgsim | Stride Step, G zone, Generation Break, G guardians (the ai-training session has Stride Step on its not-done list) |
| B5 | first test | G-TD01..03 (B1-B4) in vgsim first, then in game with the user |

Each G set below may add its own new keyword (for example Ultimate Stride in G-BT13). Check every set's new
keywords against the engine before it is built, the way the BT14 / BT15 engine parts were done.

## Part C: G series, in release order

### C1. G 2015
| # | Mod | Products (EN release) | Cards |
|---|-----|-----------------------|------:|
| C1.1 | g_td01_td03 | G-TD01 Awakening of the Interdimensional Dragon, G-TD02 Divine Swordsman of the Shiny Star, G-TD03 Flower Maiden of Purity (Feb 2015) | 19 x 3 | **built, vgsim only** 2026-11-12: mod vintage_g_td01_td03 0.1.0, ids 20001-20059, printed deck lists; not in the game (notes/sets/g_td01_td03_20261112.md) |
| C1.2 | g_bt01 | G-BT01 Generation Stride (Mar 2015) | 115 | **built, vgsim only** 2026-11-13: mod vintage_g_bt01 0.1.0, ids 20101-20215, drafts from the Super mod's rows, placeholder faces (notes/sets/g_bt01_20261113.md) |
| C1.3 | g_eb01_cosmic_roar + g_td04_blue_cavalry_of_the_divine_marine_spirits (split 2026-11-13: one folder / mod per release) | G-EB01 Cosmic Roar + G-TD04 Blue Cavalry of the Divine Marine Spirits (Apr 2015) | 39 + 19 | G-EB01 **built, vgsim only** 2026-11-13: vintage_g_eb01 0.1.0 in output/test_mods, audit clean (notes/sets/g_eb01_cosmic_roar_20261113.md); G-TD04 **built, vgsim only** 2026-11-13: vintage_g_td04 0.1.0 |
| C1.4 | g_bt02_soaring_ascent_of_gale_and_blossom | G-BT02 Soaring Ascent of Gale & Blossom (May 2015) | 115 | **built, vgsim only** 2026-11-13: vintage_g_bt02 0.1.0 in output/test_mods (notes/sets/g_bt02_..._20261113.md) |
| C1.5 | g_jun2015 | G-TD05 Fateful Star Messiah, G-LD01 The Dark "Ren Suzugamori", G-FC01 G Fighters Collection 2015 (Jun 2015) | 19 + 15 + 50  **built, vgsim only** 2026-11-13 as three mods vintage_g_td05 / vintage_g_ld01 / vintage_g_fc01 (one folder each) |
| C1.6 | g_bt03_sovereign_star_dragon | G-BT03 Sovereign Star Dragon (Jul 2015) | 116 | **built, vgsim only** 2026-11-13: vintage_g_bt03 0.1.0 |
| C1.7 | g_cb01_academy_of_divas | G-CB01 Academy of Divas (Aug 2015) | 44 + 6 B/W pairs | **built, vgsim only** 2026-11-14: vintage_g_cb01 0.1.0 (notes/sets/g_cb01_academy_of_divas_20261114.md) |
| C1.8 | g_bt04_soul_strike_against_the_supreme | G-BT04 Soul Strike Against The Supreme (Oct 2015) | 122 | **built, vgsim only** 2026-11-14: vintage_g_bt04 0.1.0 (notes/sets/g_bt04_..._20261114.md) |
| C1.9 | g_cmb01_vanguard_and_deletor | G-CMB01 Vanguard and Deletor (Nov 2015) | 51 | **built, vgsim only** 2026-11-14: vintage_g_cmb01 0.1.0 (notes/sets/g_cmb01_..._20261114.md) |
| C1.10 | g_cb02_commander_of_the_incessant_waves | G-CB02 Commander of the Incessant Waves (Dec 2015) | 46 | **built, vgsim only** 2026-11-14: vintage_g_cb02 0.1.0 (notes/sets/g_cb02_..._20261114.md) |
| C1.11 | g_td06_... + g_td07_... (one folder / mod each) | G-TD06 Rallying Call of the Interspectral Dragon, G-TD07 Illusionist of the Crescent Moon (Dec 2015) | 19 x 2 | **built, vgsim only** 2026-11-14: vintage_g_td06 / vintage_g_td07 0.1.0 (TD06: Time Leap text only) |

### C2. G 2016
| # | Mod | Products (EN release) | Cards |
|---|-----|-----------------------|------:|
| C2.1 | g_bt05_fc02 | G-BT05 Moonlit Dragonfang + G-FC02 G Fighters Collection 2015 Winter (Jan 2016) | 121 + 48 |
| C2.2 | g_tcb01 | G-TCB01 The RECKLESS RAMPAGE (Feb 2016) | 87 |
| C2.3 | g_bt06 | G-BT06 Transcension of Blade & Blossom + G-TD08 Vampire Princess of the Nether Hour + G-SD01 Odyssey of the Interspatial Dragon (Mar 2016) | 121 + 19 + 16 |
| C2.4 | g_apr2016 | G-SD02 Knight of the Sun + G-LD02 The Overlord blaze "Toshiki Kai" (Apr 2016) | 19 + 16 |
| C2.5 | g_fc03 | G-FC03 G Fighters Collection 2016 (May 2016) | 51 |
| C2.6 | g_bt07 | G-BT07 Glorious Bravery of Radiant Sword (Jun 2016) | 139 |
| C2.7 | g_cb03 | G-CB03 Blessing of Divas (Jul 2016) | 55 |
| C2.8 | g_tcb02 | G-TCB02 The GENIUS STRATEGY (Aug 2016) | 87 |
| C2.9 | g_bt08 | G-BT08 Absolute Judgment (2016; **check** the date, the official page copies G-BT06's) | 141 |
| C2.10 | g_cb04_td09 | G-CB04 Gear of Fate + G-TD09 True Zodiac Time Beasts (Nov 2016) | 62 + 19 |
| C2.11 | g_bt09_td10 | G-BT09 Divine Dragon Caper + G-TD10 Ritual of Dragon Sorcery (Dec 2016) | 135 + 18 |

### C3. G 2017
| # | Mod | Products (EN release) | Cards |
|---|-----|-----------------------|------:|
| C3.1 | g_rc01 | G-RC01 Revival Collection (Jan 2017) | 62 |
| C3.2 | g_td11_td12 | G-TD11 Divine Knight of Heavenly Decree, G-TD12 Flower Princess of Abundant Blooming (Feb 2017) | 18 x 2 |
| C3.3 | g_chb01_chb02 | G-CHB01 TRY3 NEXT + G-CHB02 We Are!!! Trinity Dragon (Mar 2017) | 96 + 106 |
| C3.4 | g_bt10 | G-BT10 Raging Clash of the Blade Fangs (Apr 2017) | 129 |
| C3.5 | g_may2017 | G-CHB03 Rummy Labyrinth Under the Moonlight + G-LD03 The Blaster "Aichi Sendou" (May 2017) | 74 + 18 |
| C3.6 | g_fc04 | G-FC04 G Fighters Collection 2017 (Jun 2017) | 75 |
| C3.7 | g_cb05_td14 | G-CB05 Prismatic Divas + G-TD14 Debut of the Divas (Jul 2017) | 106 + 20 |
| C3.8 | g_bt11_td13 | G-BT11 Demonic Advent + G-TD13 Evil Eye Sovereign (Sep 2017) | 143 + 18 |
| C3.9 | g_bt12 | G-BT12 Dragon King's Awakening (Oct 2017) | 118 |
| C3.10 | g_cb06_td15 | G-CB06 Rondeau of Chaos and Salvation + G-TD15 (Dec 2017) | 57 + 18 |
| C3.11 | g_bt13 | G-BT13 Ultimate Stride (Dec 2017): Ultimate Stride / Zeroth Dragons need their own engine part | 127 |

### C4. G 2018 (the last G sets before V starts in June 2018)
| # | Mod | Products (EN release) | Cards |
|---|-----|-----------------------|------:|
| C4.1 | g_eb02 | G-EB02 The AWAKENING ZOO (Jan 2018) | 91 |
| C4.2 | g_eb03 | G-EB03 The GALAXY STAR GATE (Feb 2018) | 91 |
| C4.3 | g_bt14 | G-BT14 Divine Dragon Apocrypha (Mar 2018) | 121 |
| C4.4 | g_cb07 | G-CB07 Divas' Festa (Apr 2018) | 59 |

## Part D: G products after the V series started

| # | Mod | Products (EN release) | Cards | Notes |
|---|-----|-----------------------|------:|-------|
| D1 | g_rc02 | G-RC02 Revival Collection (Apr 2019) | 79 | upgraded reprints of earlier cards |
| D2 | g_premium_2019 | V-SS01 Special Series 01 "Premium Collection 2019" (Jun 2019) | 60 | the evolved G units for every clan, made for Premium |
| D3 | g_premium_2020 | V-SS05 Special Series 05 "Premium Collection 2020" (Aug 2020) | 82 | **check** which of its cards are G units / G-era cards; take only those |
| D4 | g_promos | G-era promo cards (PR/ sets, BWC2015 / BWC2016) | **check** | sort the 483 PR codes by era; last, after every set they support |

## Optional: Touken Ranbu (licensed collab clan, not a Cray clan)
G-TB01 Touken Ranbu -ONLINE- (Nov 2015, 47), G-TTD01 trial deck + G-TB02 Touken Ranbu -ONLINE- 2 (Feb 2017, 16 + 51).
These need a new clan in the game and use their own deck rules. Do them only if the user wants them.

## How each mod is done (same as BT13-BT16)
1. Fetch the cards with `tools/fetch_dingdongdb.py`, then build them as a toggleable mod in `mods/<id>` following `vgdd2-start-here`. Take the next free ids, name parts, labels and tile; ours are actions 900+ and name parts 400+.
2. Run `check_refs_all.py`. Then run vgsim: ability-row coverage, the card bug hunt, and check-mode fights with the set's decks.
   One command for the set's whole rebuild + vgsim check, short printout (2026-11-07, to save session tokens):
   `tools/mod_pipeline/run_set.py SET VERSION` (copy the vgsim_*.py scripts from sets/fc02/_data first; logs in output/vgsim/SET_vgsim/runs/).
3. Do not put the mod in the game until the user says so. Then run quick_install, and the user tests it in game.
4. Make the contribution zip for the original author (cards only, no NPCs) and the upstream PR, only when the user asks.

## Budget checks before starting Part C
- Pack tiles: ours are at 72 and the limit is 255, so there is room for every product above as its own tile. Trial decks and small sets can share a mod and still have their own shop tile.
- Card ids: plan one id block per year (C1-C4, D) before C1.1 so the blocks never clash with the author's numbers.
  **Plan (2026-11-12):** ids must stay below 0x8000 (dd2_card_registry, deckname.c); nothing was used above 18702. C1 = 20000-21999,
  C2 = 22000-23999, C3 = 24000-25999, C4 = 26000-26999, D = 27000-27999; 18703-19999 and 28000-32767 stay free for the author.
  **Corrected 2026-11-13:** the RETAIL game already uses 19000-19033, 19100-19132, 19200-19240, 19300-19313, 19400-19413 and
  21000-21092 ("nothing above 18702" was wrong), so C1 = 20000-20999 + 21100-21999. The author's 3.0 collabs took 18001-18141;
  our FC02 + DZ-BT12 moved to 30001-30610 (notes/donors/donor_lbt02_3_0_adopted_20261113.md). Before using any block, check it
  against retail + the author's package + our mods (renumber_fc02_dzbt12.check_free does all three).
  Old-text rule: a DingDongDB text starting "Updated:" is an errata; use the printed text (notes/sets/g_errata_scans_map_20261112.md).
- **Not checked:** whether the retail game or the author's package is missing original-series products from before BT10 (for example FC01 Fighters Collection 2013). Check that once, then add any gaps to Part A.
