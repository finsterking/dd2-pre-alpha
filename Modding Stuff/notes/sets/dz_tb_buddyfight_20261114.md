# Buddyfight collab (DZ-TB01 + DZ-TB03 + promos) from the Super mod (2026-11-14)

**INSTALL (2026-11-14, user: "install the buddyfight as a mod")**: `mods/dz_tb_buddyfight` 1.0.0, priority 23 (after collabs),
registered in Launch-Set-Mods.ps1 / set_mods.json / mod_folder_names.ps1 / make_ai_table.py, merge_shared.py (choice rows +
285 dlc rows = the cards are owned), engine **10.6.165** (collabnat.c: flags for nation 16+, the new-deck nation page, win
statistics; core 8575ea8a, fighters 9e56fd93, self test core only the known fan-characters line, fighters 0 failed).
- User's choices: cards + nation now, the vgsim-only mechanics stay card text in the game for now (engine pieces later);
  ids moved out of the author's 28000-32767: **11011-11149 (DZ-TB01/N = 11010+N), 11151-11289 (DZ-TB03/N = 11150+N),
  11300-11316** (promos 11300-11313, tokens 11314 / 11315, Gauge Zone 11316). 11011-11500 was DZ-BT12's before its move
  to 30001+: checked free in retail, the author's package, every mod and set spec, the shared tables, the save collection,
  library.bin and the CPU AI files.
- Choice labels 3400+ (shared table ended at 3343). Choice rows of abilities that became text-only are dropped.
- The install build drops vgsim's private numbers: rows with Arms events 485 / 491 / 492, Link Attack 476 or the Buddy
  Soul zone 0x2D (another zone in our exe) are text-only rows. 452 of 744 rows imported, 148 / 287 cards fully imported.
- Name parts 600-631 moved into the shared name_part_mod_jp.h (+ "drum" / "kiri" spellings: BT13 Raidrum / Kujikiricongo
  hold them in Japanese too); name_part_not.h: Gao/Gaon, Drum/War Drum, Phantom/Phantom Stars. check_name_parts
  --installed: 0 findings.
- common.mbb rows through mods/shared/data/text_fixes.json (build_text_fixes.py writes the shared copy + the three fighter
  mods): nation 19 name / description, nation rows 16-18 empty (no NULL row), race names 99-240 (Super's; the cards use
  104-240). nationselect_cardlist block 6 + the icon sheet with the flag / emblems ship in the mod (nation_rows.py,
  nation_icons.py, run by build_mods.py).
- The old private build is in output/_archive/test_mods_retired/dz_tb_buddyfight_0.1.8 (31xxx ids); backups of the
  shared tables / launcher / engine source in output/_archive (*before_buddyfight*, vgdd2_engine_before_10_6_165.c).
- Not seen in the game. Unverified: whether the 7th nation entry scrolls in the page's 6-line list; whether every menu
  that lists races copes with keys up to 240.

(Below: the history while it was a private vgsim test mod.)

## What the Super mod has
- Buddyfight = **DZ-TB01** (131 numbered cards + T01 token "Shinobi Scrolls") and **DZ-TB03** (139 numbered + T01 token
  "Demonic Wolf, Fenrir"), nation **19** in its pool. It also has **14 nation-19 D-PR promos** (D-PR/1411-1415, 1423,
  1472, 1760-1766) and 272 parallels (H / KR / BR / SEC / SFR) that reuse the base rows.
- **DZ-TB02 is Touken Ranbu**, not Buddyfight, so it was left out. (The DZ-TBP sets are BanG Dream / Persona.)
- Card types are all retail types: 1 unit, 2 trigger (the "Future Card Buddyfight" over trigger, 100 Million), 4 normal order,
  6 Arms items, 7 blitz order, 8 set order, 31 order-zone token, 3 unit token.
- Races 162-240 are the Worlds (Dragon World, Magic World, Darkness Dragon World ...) and attributes. Ours stop at 98, and
  the game's race table (common.mbb section 9) has no slot for them.
- Its DLL (MinGW VGDD2Mod, not our engine family) has real Buddyfight machinery that our engine lacks: a gauge zone (their zone
  0xF2), Buddy Soul (zone 0x2D), Call Cost, Buddy Call / Buddy Monster / "becomes a Buddyfighter", Link Attack, Arms (Items
  armed to the vanguard), Soulguard, Double Attack, and orders callable to GC as guardians. These show up as DLL strings such as
  "Buddy Soul", "GaugeRaise", "Pay a gauge" and "Link Attack".
- Engine numbers: its own events, conditions and actions in the 469-499 / 580-584 / 671-675 range (table below). Some of these
  numbers mean something else in OUR engine, for example our 480 and 483. Those rows were flagged, never copied raw.
- Art: the faces live in its data.lpkg and were not extracted. The test mod uses the base cards' faces (`--no-art`).

## What was built
- `sets/dz_tb_buddyfight/` holds the specs in `cards/{dz_tb01,dz_tb03,promos}` and the tools in `_data/`:
  - `import_super.py` writes the specs, `super_rows.json` and `super_import_report.md`.
  - `build_mods.py VERSION` builds the mod.
  - `check_refs.py` and `vgsim_checks.py` run the checks.
  - `add_parts_header.py` adds the name parts to the header.
  - `flag_numbers.md` lists the flagged numbers by mechanic.
- Mod **`output/test_mods/dz_tb_buddyfight` 0.1.8**: 287 cards (131 + 139 + 14 promos + 2 tokens + Gauge Zone), 744 ability rows, priority 27.
  0.1.7+ also carries the collab nation selector rows (resources/: common.mbb x4 with row 19, nationselect_cardlist block 6; `_data/nation_rows.py`; 0.1.8 + icon sheet with the flag / emblems, `_data/nation_icons.py`; see collab_nation_selector_20261114.md).
- Numbers (none collide with collabs 18001-18141 / races 78-84 / parts 300-301 / labels 3000-3119):
  - Ids: DZ-TB01/N = **31000+N**, DZ-TB03/N = **31200+N**, promos = **31350-31363**, tokens = 31364 (TB01/T01) and 31365
    (TB03/T01). 31000-31399 was checked free with g_ids_free.py: retail, author package, mods, test mods and every set spec.
    The schedule keeps 28000-32767 "free for the author", so recheck this block before any install.
  - Name parts **600-631** (32 new: Jackknife, Drum, Gao, Tasuku, Azi Dahaka ...). They start at 600 to stay clear of the G
    run (416-455 and growing). Their spellings are in the private `output/test_mods/_test_name_part_mod_jp.h` (see above). The importer also reads the parts of the other test mods (G sets), so it never
    makes a second id for a part that already exists.
  - Choice labels: 26 choice rows, labels **9000-9056** (private test range since 0.1.1); renumber at install.
  - Nation stays **19** and races 162-240 stay raw (fine for vgsim). Both block an install: the exe's nation flag/emblem
    tables have 16 entries and no bounds check (notes/tools_ports/super_mod_nation_page_20261114.md), and the races have no
    names.
  - Tokens: the Super token-table rows are 19+, ours stop at 6, so both tokens sit in row 0.
- Base cards: a retail DZ card of the same type / trigger / grade (D- bases get a DZ `texture_base`, because the D-SD01 faces
  are DD1 LTXF). Ability table: DZ-BT01 (the archive has no DZ-TB table).
- Tool change: `tools/donor_modtool/modtool.py` RAW_STATS gained `race3` (master +0x38). Super cards carry three races.

**2026-11-14 later: test sets are PRIVATE (user: "keep all the testing sets out of the way ... should never colide with
main stuff"). Mod rebuilt as 0.1.1:**
- Name-part spellings of ALL test sets (these 32 and the G sets' 42 lines, 416-455) moved out of the shared engine header
  into `output/test_mods/_test_name_part_mod_jp.h`. No engine compiles that file; vgsim (carddb) and check_name_parts read
  it for test-mod cards only. The shared header holds only installed parts again.
- check_name_parts judges a test mod's cards by the main header plus that mod's own parts, and never judges installed cards
  by test spellings. `--installed` reports 0 findings. The full run reports 1 lead on our own card: DZ-TB03/028 "Phantom"
  (main part) without ファントム.
- `g_new_parts.py` and `_data/add_parts_header.py` now write to the private file.
- Choice labels moved to the private range **9000-9056** (TEST_LABEL_BASE), so a test build never takes the next main
  label.
- 0.1.1 rechecked: check_refs OK, scenario 667 / 0 errors, force 0 crashes. vgsim no longer matches test parts on
  installed cards (BT13/073 Raidrum vs "Drum": no).
- Lost: G-FC01/005's second spelling of "Big Bang Knuckle" (ビック) is a test spelling of an INSTALLED part, which vgsim
  now ignores.

**2026-11-14 evening (all private): fights, faces, 376, design. Mod rebuilt as 0.1.2:**
- **Fights** (`_data/vgsim_fights.py`): 61 Buddyfight lists from the Super mod's TSV, converted to our ids into
  output/vgsim/dz_tb_buddyfight_vgsim/decks.json (NOT the shared vgsim data/super_decks.json pool). 8 mirror fights each = 488
  fights: **0 crashes, 0 NOT IMPLEMENTED**. A sample of 40 games ran 6-18 turns (avg 10); 39 ended on 6 damage, 1 on deck out.
- **Action 376** (DZ-TB01/008 #0, "cannot move to another circle" as a timed effect): vgsim's interp now handles it like
  action 62 (status "unmovable"). That is a small edit in tools/vgsim/interp.py, and no retail row uses 376 as an effect.
- **Scenario leads**: the 15 "status" leads are blitz orders whose "cannot be hit until end of that battle" is played
  outside a battle (a scenario limit; the row is right, e.g. D-PR/1413 action 13 duration 2). The other leads are untriaged.
- **Faces**: `_data/extract_faces.py` read all 286 faces (EN + JP, 572 PNGs) from the Super archive into
  sets/dz_tb_buddyfight/art. 0.1.2 is built with them. vgsim visual: 0 findings, every face matches. check_refs OK.
- **Engine design**: notes/sets/dz_tb_buddyfight_engine_design_20261114.md. Gauge first, private flag DD2_BF_TEST, built
  only into output/test_engines. Nothing is built yet.

**2026-11-14 night: gauge model (design step 1) in, mod 0.1.3 (287 cards incl. the Gauge Zone crest D-PR/1326 = 31366, 744
rows).** Imported 443 / text only 245 (+50 Call Cost lines). 488 fights 0 crashes. Details: dz_tb_buddyfight_engine_design_20261114.md
"Step 1 DONE". (The table below is the 0.1.0-0.1.2 state.)

## How exact (739 rows)
| class | rows | meaning |
|---|---|---|
| imported, exact by the numbers | 234 | the Super row as is (card ids / parts remapped); every number, zone, filter type and keyword is one our cards use |
| imported, **APPROX** | 134 | numbers are ours, but the text names a Buddyfight mechanic our exe lacks (gauge, Buddy Soul, Soulguard, Double Attack, an order called to GC ...). The row runs in vgsim, but on our meaning of that zone, or without the rule |
| imported, **INEXACT** | 5 | the row grants a hidden row that became text-only (DZ-TB03/005 #2, /009 #3, /019 #5, /034 #1, /039 #0) |
| text only, **INEXACT** | 315 | the Super row uses numbers we lack or that clash with ours, so a no-effect CONT row (D-BT05/039#1, keyword 0) keeps the text |
| text only, no Super row | 49 | "Call Cost [...]" paragraphs: the Super engine reads Call Cost outside the rows |
| extra | 2 | paragraphs with no row, merged into the last row's text |

- Cards whose every row is imported: 110 of 286 (APPROX rows included). Many orders and set orders do **nothing** in vgsim,
  because their play row pays a gauge (zone 0xF2).
- Hidden rows keep their own index (granted rows stay right). check_refs: **OK**.
- Rerun of the number check against RETAIL / donor rows only (our mods' own codes left out, as the clash rule): no row
  changed class.

## vgsim results (VGSIM_EXTRA_MODS=dz_tb_buddyfight; output/vgsim/dz_tb_buddyfight_vgsim/)
- **check_refs**: ability references OK.
- **force** (667 abilities): **0 crashes**. 140 resolved, 23 applied, 42 conditions false, 460 not read (circle-less CONT rows:
  339 of them are the text-only rows). One vgsim gap: **action 376 NOT IMPLEMENTED** (DZ-TB01/008 #0).
- **scenario** (667 abilities; vintage-only filter bypassed, these are standard-era cards): **0 errors**. Of the imported rows
  not marked APPROX (counted before the 5 grant rows moved to INEXACT), 49 show missing outcomes (`scenario_imported_missing.txt`): status 15, to hand 8, power / shield 5000 12,
  4 Super rows that are empty placeholders (DZ-TB01/013 #1, /030 #3, /043 #2 ...: "when this unit would leave RC, discard"
  / "when it would attack, bind": their engine does it). The rest are board-dependent leads that have not been triaged.
- **describe**: 329 concept mismatches, 81 strong. Only 4 strong ones are on imported rows: DZ-TB03/038 #2 has no "cannot
  stand by Double Attack" (a Super gap), and DZ-TB03/034 #1, /009 #2 and /010 #5 are leads. The rest sit on text-only rows,
  as expected.
- First scenario run found a real gap: the new parts did not match in vgsim until they were in `name_part_mod_jp.h`. That
  is fixed, and the cache was rebuilt.
- Not run: hunt / fights (no Buddyfight decks generated beyond scenario boards), `super_check --tsv` over the 37 nation-19
  lists, exe oracle, shapes, visual.

## Engine work this would need (backlog, nothing built; engine 10.6.160 is NOT claimed)
Grouped from `_data/flag_numbers.md` (row counts):
1. **Gauge zone** (their zone 0xF2): 124 rows, the biggest gap. "Pay a gauge" costs, "put into gauge", gauge counts. Without
   it most orders cannot be played.
2. **Super-only filter type 9 values** (108 rows: order zone 26, gauge 17, Buddy Soul 16) and 27 card-id filters that carry
   Super-only values.
3. **Call Cost + Buddy Call** (hidden rows cond 403 / 395 / action 471 / event 487 on 25 unit cards, plus actions 473 / 474 /
   475 / 479 and cond 404): calling with a cost, "on top of a unit", "becomes a Buddyfighter". The 49 Call Cost text lines.
4. **Buddy Soul** (zone 0x2D, 22 rows; actions 484 / 485 / 671): cards under a unit, Soulguard.
5. **Buddy Monster / Buddyfighter** (event 480 + action 470 on 11 rows; zone 0x26). Our event / action 480 means something
   else.
6. **Arms / Items** (cond 584 / 583 / 399, action 675 / 514, events 485 / 492 / 489).
7. **Double Attack** (cond 397, 10 rows), **Link Attack** (event 491), **gauge-based costs** (cond 396 + actions 472 / 483:
   our 483 is legion.c).
8. **Order called to GC as a guardian** (CONT rows on blitz orders; imported APPROX: shield 15000 on GC, but no permission to
   call them there).
9. Smaller ones: event 499 (their event catalogue), events 469 / 482 / 488 / 490 / 493 / 495-497, conds 382 / 398 / 400-402 /
   405 / 406 / 580 / 581, actions 411 / 435 / 476-478 / 481 / 482 / 486 / 488 / 498, zone hi 0x4 / 0x8 / 0xA / 0x1C / 0x1D /
   0x7A.
10. vgsim: action 376 (DZ-TB01/008).

## Before any install (the user must OK it)
Pick the nation (19 needs flags plus a nation-page entry), give races 162-240 slots or map them to existing ones, extract
faces (Super data.lpkg: the user has the OK), recheck the id block against the author, renumber the labels, rebuild the
engine for parts 600-631, build Buddyfight decks. DZ sets are the author's side of the split; they may ship their own numbers.
