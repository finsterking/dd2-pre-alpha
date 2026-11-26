# How the Super mod shows many nation flags when you start a new deck (read 2026-11-14, offline, F:\DD2 Super mod)

User: "the super mod had a lot of different clan select flags when selecting to build a deck: find out how that is done".
Screen = menu::NationSelect (vtable 0x140833000), the page where a new deck picks its nation. Retail shows 6 (D-era nations).

## Answer (user confirmed 2026-11-14: it is the NATION PAGE): two parts. (1) NEW ART in the icon sheet ui/common/icon/icon (ui
## sheet id 8, the one the flag / emblem helpers draw from), (2) their DLL (MinGW "VGDD2Mod", feature "Nations") patches the exe.
Read from the DLL's own description strings + a file comparison of both archives:
- N1 "flag/emblem helpers": the exe draws a nation's flag / emblem through 4 helpers with tables built on the stack
  (flag draw 0x14027d6c0 (ctx, nation, pos, colour) and flag size 0x14027e570: 16-int table, no bounds check; emblem draw
  0x14027d720 (ctx, nation, variant 0-2, pos, colour) and size 0x14027e5e0: 16x3 table, constants at 0x1407f4e30..0x1407f5140).
  They call the icon-atlas sprite draw 0x14027f980 / size 0x14027fdd0. CHECKED in the exe (table constants dumped
  2026-11-14): flag sprite per nation 0..15 = 52, 46-51 (D nations 1-6), -1 x4 (collab nations 7-10: NO flag), then 49 48 47 51 50
  (V nations 11-15 REUSE the D flags); emblem (3 variants) = 80-85 / 68-73 / 74-79 for nations 1-6, -1 for 7-10, the D ones again
  for 11-15. So retail has only 6 real flags; the Super mod's new ones are in its icon sheet (above).
- N2 "nation page": NationSelect init has the item count 6 hard-coded (mov dword [rbp-0x49],6), a reserve(this+0x45d8, 6), and
  two .data int[6] arrays: nation per page item {1..6} (0x140bcefd8) and nation_chr portrait sprite base {0,2,4,6,8,10}
  (0x140bceff0); the detail panel / confirm / portrait rows use idx+1. They patch 12 sites (stubs in a code page near the exe) so
  the page lists "nations with cards" from the card database (card record +0x1c nation u32[3], GetNation 0x140276f00), in
  display order. A nation without a name in common.mbb or without N1 is left off.
- Showcase cards: table/menu/deck_menu/nationselect_cardlist = one block per page entry, 4 card ids each (shown behind the
  page). Retail 6 blocks (240 bytes), Super 16 blocks (592 bytes; blocks 6-15 = cards like 6352 / 23201 / 25600 / 26200 /
  9635 / 10100 = their V / collab nations). Missing block -> block 0.
- N3: win statistics would bump other nations' counters for nations 7-10: guarded (counts 0..6 and 11..15 only).
- N4: shop pack lists sorted by the same nation order.
- THE FLAGS (checked 2026-11-14): ui/common/icon/icon.gtx 18760 -> 23944 bytes, icon.tpc 17.5 -> 24.9 MB, sprites 199 -> 259.
  New pages: icon_nation2_8888 (1024x1024, 10 flags: nations 7-10 + 16-21), nation07-10_4444 and nation16-21_4444 (512x512 emblem
  pages, like retail nation01-06), icon_rarity2_8888 (their rarity marks). Sprites 199-258 = flags (Monster Strike, Shaman King,
  Record of Ragnarok, Touken Ranbu, CoroCoro, the V logo, Buddyfight Ace, Inazuma Eleven, BanG Dream!) in 3 sizes / colours + the
  rarity marks. Their N1 helper copies point nations 7-21 at these sprites. Picture: output/super_mod_nation_flags_20261114.png.
  (Retail flag table: 46-52 for nations 0-6, -1 for 7-10, nations 11-15 reuse the D flags.)
- Other art: icon_language.gtx/.tpc only 4 sprites added (194-197: clan plates 26-28 + grade 5), nationlist,
  nation_chr, decklist_icon, intro nation logos are byte-equal to ours. texreplace/ (ReShade addon, 18 PNGs) = sleeves and
  tokens, not flags.
- Open: nation_chr has only 12 sprites (portraits of the 6 D nations): what the page shows as portrait for nations 7-15 was
  not read (needs the screen or their stub code).

## The other candidate: their CLAN SELECTOR (likely what the user means by "clan select flags")
DLL strings: "[ClanFight] Searchable Clan Selector hooks installed (10 sites on stub page)", "Clan Selector opened: %d clans
listed", "confirmed: slot=%d clan=%d", hooked on the NationSelect screen; their CpuFightModes "Standard -> Extreme Fight -> Clan
Fight" and "Clan Fight player deck filter". A clan list would draw CLAN icons (icon_language page icon_clan_language: 96 sprites,
one per clan, retail art), which fits "a lot of different clan flags" better than the nation page. Not read further; asked the
user for a screenshot / which mode. VGDD2Mod.ini has no NationPage key (its default not read).

## For us
Our deckfilter.c draws nation / vintage flag tabs on the DECK LIST (vintage_flags.tpc); what our new-deck page does for vintage was not checked here. The Super route would let the
game's own page list every nation with cards and use the retail V-era flags. To copy it: an engine module (patches at the 12 N2
sites + N1 tables + N3 guard + nationselect_cardlist blocks in a mod), checked in the exe oracle; their DLL is a separate MinGW
build, its code is not ours to link (we have the user's OK to use their data, 2026-11-13). Not started.
