# Collab nation selector (2026-11-14)

**2026-11-16, engine 10.6.182 BUILT (not installed), user: "prep the rest of the colabs nation select even if we dont have
cards for them yet":** every collab nation of the Super mod, in its numbering (checked on its card table: 7 BanG Dream!,
8 Monster Strike, 9 SHAMAN KING, 10 Record of Ragnarok, 16 Touken Ranbu, 17 CoroCoro, 18 VSPO!, 19 Buddyfight, 20 Inazuma
Eleven, 21 Persona Series; retail's JP placeholder row 7 = Touken Ranbu is overwritten).
- collabnat.c g_cn_ext: all ten, page order 7-10, 16-21 (6 + 10 = CN_MAX_ITEMS 16, full). Sprites: 19 = 199-202 (as before),
  then 7, 8, 9, 10, 16, 17, 18, 20, 21 = 203 + 4k (flag, emblem v0-v2). Flag / emblem lookups try the ext entry first
  (7-10 too) when the loaded sheet has the sprite, else retail. Showcase {0} for all but Buddyfight = never listed (the
  0x8B gate). **To make a nation live: put 4 of OUR card ids of that nation into its showcase and rebuild the engine.**
- nation_icons.py: all ten (pages flagNN_mod_8888 = Super icon_nation2 crops, nationNN_4444 = Super BC7 emblem pages);
  mods/shared/resources icon sheet now 239 sprites, 22 MB tpc.
- nation_rows.py fetch / text-fixes: names + descriptions for all ten, 4 languages (rows 7-10 carry their retail "old"),
  _why prefix "collab nations (...)"; the 16-18 "" placeholders are gone. build_text_fixes accepts a "" placeholder where
  old is null (fighter mods' copies).
- vgsim CollabNation tests updated (2 OK); self test core only fan characters, fighters 0 failed, 30 collab checks.
- Add-on: collabnat.c copied to output/addon/engine/src, make_tester_addon ships all 648 text fixes + 20 pages.
- Upstream PR (user: "we were asked to open a PR for all the flags"): branch collab-nation-flags, see notes/upstream.
- INSTALLED 2026-11-16 (user "Install it"): engine 10.6.182 core d6b6fe02 / fighters 02d82f0b, quick_install --changed shared fighters dd2_rp_fighters ex_fighters, pins OK. Not seen in game yet; if the title screen hangs, see the revert recipe below.

**INSTALLED 2026-11-14 with mods/dz_tb_buddyfight** (user: "install the buddyfight as a mod"): collabnat.c is in the shared
engine source, ungated, engine **10.6.165** (core 8575ea8a, fighters 9e56fd93; install_engines + quick_install, pins OK).
Changes against the private build below: Buddyfight ids are now 11011+ (showcase 11011 / 11012 / 11019 / 11022); the
common.mbb rows go through mods/shared/data/text_fixes.json (shared + all three fighter mods), the card list block and the
icon sheet ship in the mod; extra nations' sprites are drawn only when the loaded icon sheet has them (cn_sheet_has: GTSH
sprite count, as cpubutton.c), so with the mod off nation 19 draws nothing. Checked before installing: the 19-entry table
0x14027d0e0 / 0x14027d1d0 is fed by the bounded mapper 0x14027e0b0 (> 15 -> 0), fight music reads its nation row through
a NULL-checked getter, ranked.c bounds its names, and the Super DLL's site table names nothing else. Not seen in the game.
The private build (output/test_engines/collab_nations) is kept as history.

**10.6.166 (2026-11-14, user: "i dont see buddyfight on the nation select")**: 10.6.165 built the entry list in a detour of
the init vf13 0x140377640. The game calls that init every frame until its load check (0x1404ea780) passes, so on the call
that builds the list the tables were not loaded yet: every row check failed, the count stayed 6 (the log had no "nation page
has N entries" line). Now a mid hook at the item-count instruction 0x14037777f (`mov dword [rbp-0x49],6` + lea rcx + mov
[rbp-0x29],r12, done in C) builds the list after the load check and writes the count into the init's stack config; the
Super mod patches the same place (its site 0x140377762, 0x29 bytes). Every extra nation's checks are logged when they
change ("collab nations: nation 19 as page entry 7: description .., name .., detail .., showcase rows .. -> listed / not
listed"). Core 7f7c40aa, fighters 72d10f62; install_engines + quick_install --changed shared fighters, pins OK. Not seen in
the game yet.

**10.6.167 (2026-11-14, user: "still not scrolling and its not showing up")**: the 10.6.166 log said
`nation 19 as page entry 7: description 1, name 1, detail 1, showcase rows 0 -> not listed`. nationselect_cardlist is read
where the loader's file overrides are never asked (like the shop rate files), so the mod's block 6 is invisible. collabnat.c
now replaces the table getters 0x140280150 / 0x1402800b0 (as the Super mod does): table 0x8B at an entry the real table has
no block for answers with the extra nation's 4 showcase cards from g_cn_ext (Buddyfight 11011 / 11012 / 11019 / 11022).
The mod's own block file stays (harmless). "Not scrolling" = still 6 entries; whether 7 entries scroll is open. Built
(core e42d69b2, fighters 3f3cf9bf, self test core only the fan-characters line, fighters 0 failed, 27 collab checks);
first install attempt hit the running game (core put back to 10.6.166 meanwhile); INSTALLED 2026-11-14 after the user
said "close the game then install" (game closed with taskkill, install_engines + quick_install --changed shared fighters,
pins OK). Not seen in the game yet.

**CONFIRMED IN GAME 2026-11-14 (user: "Flag shows"): Buddyfight on the nation page with name, description, showcase card and flag; the list scrolls; no title-screen hang.**

**Flag (2026-11-14, screenshot: Buddyfight listed with its text and showcase card, list scrolls, flag tile blank)**: a card
mod's resources/ folder is never served: build_presets.py serves only SHARED_ORDER (mods/shared/resources), FIGHTERS_ORDER
and the updated / own-AI lists. So neither the mod's icon sheet nor its nationselect_cardlist ever reached the game (the
"async loader" guess for the card list was wrong; the engine fallback stays). nation_icons.py now writes the sheet into
mods/shared/resources and SHARED_ORDER serves icon.gtx + icon.tpc as a PAIR (2026-11-07 a lone icon.tpc with extra pages
hung the title screen; deckfilter.c reads its own runtime vintage_flags.tpc, unaffected). The mod's unserved resources/ are
in output/_archive/dz_tb_buddyfight_unserved_resources. quick_install --changed shared dz_tb_buddyfight, pins OK. If the
title screen hangs: drop the two SHARED_ORDER lines + mods/shared/resources/ui/common/icon and quick_install again.

## History: the private framework

User: "can u also prep the framework for the collab nation selector". This is the new-deck nation page (menu::NationSelect).
The retail page lists nations 1-6. The goal is that it lists every nation that has cards, so a Buddyfight deck (nation 19,
test mod dz_tb_buddyfight) can be made. How the Super mod does it: [super_mod_nation_page_20261114.md](../tools_ports/super_mod_nation_page_20261114.md).

**Private:** the only collab-nation cards we have are the Buddyfight test cards. Mushiking, Quintuplets and Love and Berry
(mod `collabs`) are in nations 1-5. So none of this is in the shared engine source, the installed engine or mods/.

## What is built
- `output/test_engines/collab_nations/collabnat.c`: N1 (flag / emblem helpers), N2 (the page), N3 (win statistics).
- `build_test_engine.py` in the same folder:
  - copies `mods/shared/native/donor_bt10_111` to a temp folder and adds collabnat.c there behind `DD2_COLLAB_TEST`
    (include after geb01.c, install after install_namesel, self test after self_test_gbt01);
  - builds `output/test_engines/collab_nations/dinput8.dll` and runs the self test on the install's VGDD2.exe (mapped,
    not run).
  - names itself `<shared version>-cn` (keep it short: ranked.c `strcpy_s`es the version into char[16]).
  - 2026-11-14 run: engine source 10.6.164 -> "10.6.164-cn", **0 failed**, 21 collab-nation checks, DLL sha256
    74539965....
    Never installed. Nothing was written into the install or Saved Games (checked).
- N1 replaces the 4 flag / emblem helpers whole (entry detour; the trampoline is unused because the prologues are
  rip-relative). Each one looks its sprite up in a 16-entry stack table with **no bounds check**, so nation 19 would read
  stack garbage. The replacements give:
  - nations 0-15: the retail tables (copied from .rdata, all 15 constants byte-checked at install, else not installed);
  - nations 16-31: from `g_cn_ext`;
  - anything else, or emblem variant > 2: nothing (size 0).

  Buddyfight 19 uses sprites 199-202 (see the art section below); nations 16-18, 20 and 21 have no row and draw nothing. One difference from retail: flag_draw with -1 (nations
  7-10) now draws nothing; retail passes -1 to the sprite draw. No card is in 7-10.

| helper | address | args | retail table (nation 0..15) |
|---|---|---|---|
| flag draw | 0x14027d6c0 | ctx, nation, pos, colour* -> sprite_draw 0x14027f980(ctx, sprite, pos, colour*) | 52 46 47 48 49 50 51 -1 -1 -1 -1 49 48 47 51 50 (.rdata 0x1407f4de0 / f5100 / f4df0 / f4e00) |
| flag size | 0x14027e570 | out float[2], nation -> sprite_size 0x14027fdd0; -1 -> {0,0} | same |
| emblem draw | 0x14027d720 | ctx, nation, variant 0-2, pos, colour* (5th, stack) | rows {v0,v1,v2}: 0 none, 1 80/68/74, 2 81/69/75, 3 82/70/76, 4 83/71/77, 5 84/72/78, 6 85/73/79, 7-10 none, 11 = 4, 12 = 3, 13 = 2, 14 = 6, 15 = 5 |
| emblem size | 0x14027e5e0 | out, nation, variant | same |

Callers:
- the nation page: 0x1403791eb, 0x140379782 (flag), 0x1403796eb (flag size), 0x1403798c5 (emblem), 0x14037981a (emblem size);
- elsewhere: 0x1401ed7be / 0x1401ed84e (near CpuFight 0x1401eb7d0) and 0x140047134 / 0x1400471f5.

vgsim: `carddb.nations_with_cards(db, reg)` lists every nation >= 1 with cards. That is [1..6] normally and adds 19 with
`VGSIM_EXTRA_MODS=dz_tb_buddyfight`. Test `CollabNation` is in vgsim/tests/test_buddyfight.py (13 tests OK). The Gauge
Zone D-PR/1326, DZ-TB01/020 and DZ-TB03/020 are nation 0 (as in the Super mod). vgsim keeps only one `nation` per card;
the exe card has three (+0x1c), so a multi-nation card could differ (none in the test mod). The engine's N2 gate reads text
rows, not cards.

## N2: the page (BUILT, test engine only)
NationSelect vtable 0x140833000 (vf13 0x140377640 = init, only that vtable points at it). Its list widget sits at page
+0x138; the config is copied to list +8 by 0x14006f8a0: list+8 = item count (`mov [rbp-0x49],6` 0x14037777f), list+0xC =
lines shown (`mov [rbp-0x45],6` 0x140377768, left at 6), list+0x10 = items per line (1). The cursor index is
`(+0x1ac+1)*(+0x194)+(+0x198)` (-1 with no cursor) and appears 7 times on the page. The same sites are in the Super mod's
DLL site table (dinput8.dll offsets 0x520520 / 0x521300-0x521514), which confirms the list.

| site | what it does with the item index | handled |
|---|---|---|
| 0x14037777f imm, 0x140377876 imm | item count 6, reserve(page+0x45d8, 6) | written with our count at every page open (vf13 detour) |
| 0x140378dfb `lea rbx` int[6] 0x140bcefd8 | nation per item -> flag_draw | lea points at our near table |
| 0x1403786e1 / 0x140378992 `lea rcx` int[6] 0x140bceff0 | nation_chr portrait base per item (< 0 = none) | lea points at our near table (-1 for extra nations) |
| 0x14037827d confirm (state 4) | idx+1 = nation -> deck editor 0x140376ce0 (0 = cancel) | mid hook 0x14037826f: nation from our list |
| 0x1403786b4, 0x1403794be, 0x14037a3cd | idx+1 -> text 0x8A section 0x10 row = nation (description; NULL if missing and read anyway); 0x1403794be's r14 then feeds flag / emblem / name 0x1402800d0(n) / text 0x8E/5/n / colour 0x14028c950(n) (table 0x91, 0 if missing) | mid hooks: nation from our list (stolen bytes done in C, resume after; 0x14037a3cd also makes the text call) |
| 0x140379b82, 0x14037a0f4, 0x14037a512 | text 0x8B (nationselect_cardlist) section = item index, row read without a NULL check | unchanged: an extra nation is listed only when the block at its position exists |
| 0x14037920b | highlight (cursor == item) | unchanged |

**Gate:** extra nation n joins as the next item only when the game has text 0x8A/0x10/n, the name (common.mbb section 4
row n), text 0x8E/5/n and a 0x8B block at its item position (rows > 0). Otherwise the page stays the retail six, with the
retail tables byte for byte.

**Table ids** (registry 0x140AC5330, 0x78 per table; the name string at +8 of entry t belongs to table t+1). A table id
covers its `.mbb` sections first and then its `.tbb` sections:
- 0x8A = deck_menu: mbb sections 0-13, then tbb sections 0-3 = ids 0xE-0x11. 0x10 is tbb section 2: 41 rows of 8 u16,
  row n = {portrait count, ids}; rows 1-6 are filled and row 19 is zeros (0 portraits). 0x11 is clanfmt's clan table.
- 0x8B = nationselect_cardlist.tbb: 6 sections of 4 u32 card ids.
- 0x8E = common.mbb: section 4 = nation names (16 rows), section 5 = descriptions (lines split by U+E001).
- 0x91 = chara_color (colour lookup 0x14028c950; 0 if missing).

**Buddyfight rows (written 2026-11-14):** `sets/dz_tb_buddyfight/_data/nation_rows.py`.
- `fetch` copies the Super mod's rows into nation_rows.json: name バディファイト / Buddyfight, plus its description. The
  Super mod's zh rows are its English text.
- `apply` writes whole tables into the test mod's resources/. build_mods.py calls it, so test mod 0.1.7 has them:
  - common.mbb x4 = the copy ex_fighters serves (the fighter mods serve this file) + section 4/5 row 19;
  - nationselect_cardlist.tbb = retail + block 6 = 31001 / 31002 / 31009 / 31012 (DZ-TB01/001 /002 /009 /012, the Super
    mod's Buddyfight block).
- deck_menu.tbb row 19 already exists in retail.
- Checked by vgsim test `CollabNation.test_page_rows_ready` (14 tests OK).
- If this is ever installed, the rows must go onto the common.mbb that is active then; the copy here is a snapshot.

**Buddyfight flag + emblems (2026-11-14):** `sets/dz_tb_buddyfight/_data/nation_icons.py`, also run by build_mods.py
(test mod 0.1.8).
- Our icon sheet `ui/common/icon/icon` (retail, 199 sprites) gets 2 pages: `bfflag_mod_8888` (the Super mod's
  icon_nation2_8888 rect 7 cropped, 266x176 RGBA) and `nation19_4444` (its BC7 page as is).
- It also gets 4 sprites, each a copy of nation 1's own sprite with the page swapped:
  - 199 = flag (like 47);
  - 200 / 201 / 202 = emblem variants 0 / 1 / 2 (like 80 / 68 / 74, colour records kept).
- The test engine's `g_cn_ext` = {19, flag 199, emblems 200-202}.
- In the Super sheet nation 19 is flag sprite 206 and emblems 214 / 222 / 230; their numbers are not ours.
- The engine draws those sprite ids without checking the sheet's size, so this engine must only ever run with this icon
  sheet.
- Installing would also need the sheet in the game's COMP bundles (the game preloads the icon sheet from them; see
  modtool.icon_updates).

Not tested in the game: whether a 7th item scrolls in the 6-line list. The Super mod's 16-entry page suggests it does.

## N3: win statistics (BUILT, test engine only)
0x140041300(nation), whose only caller is 0x14018c434, bumps save counters nation+5 and nation+13 through stat_bump
0x1402cc9b0(save 0x1402d1180(), id). The id is clamped to -1..0x35, so there is no overrun, but nation 19 would count
into stats 24 and 32. It is replaced whole: nations 0-6 and 11-15 count as before, and the rest are not counted (the
Super mod's rule). Found through the Super DLL's N3 site entries (0x140041300 / 0x1402d1180 / 0x1402cc9b0).

## Not built
- N4 shop sort.
- Deck-list tabs for nation 19 (deckfilter.c).
- Portraits for 7+ (nation_chr has 12 sprites).
- 0x14027d0e0 / 0x14027d1d0: another unbounded 19-entry table, indexed by an argument chosen on r8 == 2. Probably a
  clan, not the nation. Not checked further.

## Next (each needs the user's go before any install)
1. Done: Buddyfight rows (above).
2. Done: art (above).
3. Installing the test engine, or un-gating it, needs the user's ok.
