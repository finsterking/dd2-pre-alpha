# Card filter: Touken Ranbu clan button + Booster Packs grouped by era (2026-11-30)

User (Tristen) 2026-11-30, CARD filter screen: "token rembu isnt in here" (Clan section) and "can we make a way to sort
the packs maybe make a catorys by era for the booster pack area".

## What the game does (read in VGDD2.exe with re/vgre.py, author 13.2.2 source)
- FilterMenu sections = layout 0x1407B6A60 (9 x {category, cols, rows, count, 4 sheet parts}); the author's deckplus.c
  copies it near the exe (`g_dp_near`, 10 entries, his Gacha section 9) and points every reader there.
- Section 8 Clan: category 11, 3 cols x 8 rows, 24 entries. Entry -> clan bit through the 24-int table 0x1407B71B0
  (clans 2..25), read at 2 places only: tile_bit 0x1401D8460 case 10 (disp32 at 0x1401D8520) and FilterMenu copy-out
  (disp32 at 0x1401D88D4). Tile picture: call 0x1401D6603 -> 0x14027C8A0 = a 26-entry local array (clan 1 = sprite 190,
  2..25 = 166..189) on sheet 9 (draw 0x14027F8B0); clan 26+ would read stack garbage.
  The card test (filter_check case 11) is just `bit (card clan) of mask +0x60`: clans 1 and 27 work with no change.
  The deck editor's "filter changed" compare 0x140365F90 case 11 walks filter.mbb section 8 rows (the 24 clans): a change
  to clan 1 / 27 alone would not count as a change -> the list would not rebuild.
- Section 4 Booster Pack: tiles = supply rows, list at FilterMenu +0x40C8 ({pack bit, sort id}), count +0x40BC, built in
  FilterMenu_build 0x1401D4E30 and qsort'ed by 0x1401D97B0 (sort id). So the grid is in sort-id order. The jumble: our
  vintage + G packs share the author's bands (boosters 10NN: BT10..BT17 then G-BT01..G-BT14 at 1018-1031; extras 11NN:
  EB06.. then G-EB01 / G-FC / G-CB / G-CHB ... at 1101-1135), so G sits inside Vintage; retail D / DZ are 1xx / 4xx-6xx.

## Plan (one new file of ours, `cardfilter.c`; no author file edited)
1. Clan: after his `install_deckplus()` (needs `g_dp_msf_on`): own near table {2..25, 1 Cray Elemental, 27 Touken Ranbu},
   the 2 disp32 readers -> it; his near layout section 8: rows 8 -> 9, count 24 -> 26; call 0x1401D6603 -> our clan draw
   (0..25 = the game's sprites, 27 = collabnat.c's Touken Ranbu flag `cn_flag_sprite(16)` on sheet 8 via 0x14027F980,
   anything else = nothing); mid hook 0x14036621C: the editor's compare reads the two clan masks whole.
   (No Touken clan logo exists in the game; the flag stands in. Collab D/DZ cards are clan 0: no button for them.)
2. Booster Pack: the qsort comparator (lea r9 at 0x1401D4EF2) -> ours: era from the supply row's code (row = pack bit,
   checked), then sort id. Eras: Vintage (BT/EB/TD/FC/PR/VINTAGE-*), G (G-), V (V-), D (D-), DZ (DZ-), other
   (D-PR-*, ORIGINAL_*, CUSTOM, unknown) last. A code `ERA-xx` would sort first in its era (room for header tiles later).
   Pure order change: pack bits are untouched, so saved filters and the card test are as before.
3. Self checks in `self_test_cardfilter()`; engine self test 0 failed.

Era labels: NOT done as tabs. A tab per era = 6 new FilterMenu sections all sharing category 8's one tile list (each
would need its own slice of it): far bigger than the Gacha section. Cheap later option: 6 filter-only "header" packs
(code ERA-VINTAGE ..., logo = the era's name, card list = the whole era) that sort first in their group, so the label
is also a "select this whole era" button. Needs pack data + 6 logos (pack tools, not engine).

## Status (2026-11-30)
User: build the clan button only ("we will need another way to orinize the sets tho the list is getting super long").
Commander: no ERA header packs / tabs; both profiles; build guard; self-test the click.
- Era sort (plan step 2): NOT built (user wants a different way to organise the pack list; open).
- Clan button: BUILT in bench_cardfilter on the author's DZ-BT13.2.3 (main's 13.2.3 make_addon_engine.py pulled in).
  - `bench_cardfilter/engine/cardfilter.c` (new, ours).
  - `bench_cardfilter/addon/make_addon_engine.py`: OUR_FILES + "cardfilter.c"; `cardfilter_files(src, V)` called right after
    `egalt_files(src, V)` (both profiles). It stops the build when his deckplus.c / collabnat.c / packfilter.c pieces it
    relies on are gone, and adds 4 lines to vgdd2_engine.c (forward decls at `static void install_collabnat(void);`,
    include after `#include "deckplus.c"`, `install_cardfilter();` after `install_deckplus();`, self test after
    `self_test_deckplus();`).
  - Self test with output/addon/selftest_exe/VGDD2.exe: tester 0 failed (11 card filter checks ok). Tristen: see below.
  - Push: `python -E -X utf8 tools/lane.py bench push cardfilter` (2 files) after the commander's OK.

## What the user should see in game
DECK BUILD -> card filter -> Clan: a 9th row under Great Nature / Neo Nectar with Cray Elemental (its clan logo) and
Touken Ranbu (the Touken Ranbu flag, the game has no Touken clan logo). Picking Touken Ranbu lists only the Touken cards
(clan 27; G-TB01 / G-TTD01 / G-TB02 / G-THD01 / G-THD02). Picking Cray Elemental lists the G Cray Elementals (Atmos etc.).
Check: the list changes right after closing the filter (the editor's compare hook), the 9th row scrolls into view.

## 2026-11-30 ~17:10 (commander helper): real Touken Ranbu clan logo
- User screenshot: the flag overflowed the cell; "make it match the other please". Now clan 27 draws its own sheet-9 logo (icon_language, 4 languages, 246x48, Murakumo pill recoloured purple, FOT-Rodin text): PNGs output/addon/touken_clan_logo (make_touken_clan_logo.py), addon_install clan_logo_step after nation_icons_step, cardfilter.c finds the first single-part 246x48 sprite past 193 (his grade icons sit at 194-200, Monster Strike reserve 201-207). Both engines self test 0 failed. install-addon.exe rebuilt 17:19.
- 1.8.36-T was packed 16:59 BEFORE this (flag version); testers 1.8.36 (packed later in the same chain) carries the logo. Tristen gets it in the next -T build. clan_logo_step has not run in a real install yet.
- bench_cardfilter is stale (flag version).
