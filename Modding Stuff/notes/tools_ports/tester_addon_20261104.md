# Tester add-on for the original author's package (2026-11-04)
User: "is there a way we can make an installer and zip for things we have that will add to the og owner mod so other people
can help test without me needing to wait for the og to add it", then "Build the add-on", "the addon should add anything that the
og mod does not have", "make sure it says Tristen not Finster".

Tools: `tools/addon/` (credits say Tristen).
- `make_addon_engine.py AUTHOR_PKG output/addon/engine`: the AUTHOR's engine source + only what our cards need, on THEIR
  numbering (our engine follows ModLoader numbering for shop tiles, navigator pictures and the lobby tag, so it cannot go on
  their install): unlocktarget.c, the event-242 end-phase check (our 10.6.61), eb09.c (action 226, conditions 1060/1061),
  g_extra_shop rows 64 DZ-BT12, 65 BT13, 66 BT14, 67 EB06, 68 EB09 (EXTRA_SHOP_MAX 13). Version "<theirs>+vt1". Every hunk is
  asserted, so a changed author source stops the build. Prototypes go after their declare_condition prototype (cond_hook
  uses them before current_source).
- `make_tester_addon.py AUTHOR_PKG`: our specs (only cards that are in our built mods) in their spec format into
  data/addon/cards (+ art), name parts from each mod.json onto the set's first spec (their modtool reads spec "name_parts"),
  DZ-BT12's token from mod.json into its spec, pack entries (names / descriptions read from mods/shared supply_list.mbb)
  inserted BEFORE their filter-only tiles D-PR-2025 / CUSTOM (their engine note: those must stay after every sold pack), TD13
  deck (index 131 / recipe 162, bumped if taken), addon.json (tiles from SHOP_ROWS), install/uninstall .bat,
  ADDON-README.txt, ADDON-CARDS.txt -> output/addon/VGDD2-Vintage-Addon-<ver>.zip (no top folder: extract INTO their folder).
- `addon_install.py` (shipped as source/addon_install.py): keeps their package.json as package.author.json (refreshed when a
  plain author file is found), writes the merged package.json (+ "addon" key) and data/packs/packs_addon.json, checks our packs
  land on the engine's tiles (else: "made for another author version"), runs THEIR source/fanmod_install.py install.
  remove: their package.json back, their uninstall, their install.
- `check_addon_build.py DATA SCRATCH`: builds every card of a merged package (their 1549 + ours) with our make_mod, no art,
  nothing written to the game (junctions to their cards/ and our addon/cards/ in a scratch data folder).

Numbers checked against DZ-BT11.2.1: no card id / code / name part / choice label clash (their parts 184-203, 214-244, 250-265;
ours 204-213 DZ-BT12, 270-280 BT13/BT14; their labels 151-1715, ours 2100-2223); token row 2 free (theirs 3-6).
Contents 1.0.0: 548 cards = DZ-BT12 222, BT13 + TD13 131, BT14 114, EB06 + EB09 80, DZ-BT13/088 1. Not in it (phase 2): our
fighters (Misaki Tokura, the RP fighters), CPU decks / AI, our stamp-free card faces.
Lobby: the AUTHOR's tag (user 2026-11-04: "make sure it connects to og mod lobbies not its own lobbies unless its for
vintage", then chose "share the author's lobbies"). Rooms cannot be split by format: the room search filters only gamemode 4,
app_version (the tag), dbg_matching, aging_matching (roomlist.c); standard / vintage is chosen inside the room. So add-on
players meet the author's players; a deck with add-on cards only works against another add-on player (readme warns).
Free / Ranked matchmaking per-format split was not researched (offered, not chosen).
Never run install.exe / their installer on this project's game: the dry run only merges package files and builds in memory.

## Fighters (same day; user: "add all the cpu fighters that are not rp so only Tristen, Matt and hao should be left out", and
## Reverse Kai as his own fighter in slot 58)
`tools/addon/addon_fighters.py` (called by make_tester_addon): Misaki Tokura 57 and Reverse Kai 58 (61 here; the author's
engine/tools stop at 57 and 47-56 are theirs) in THEIR character export format: data/addon/chars/chars_addon.json + .bin (art
pages by make_custom_fighter.art_files at the new number, our staged voice wavs renamed, lip-sync rows from them), "source"
custom, layout_from 1, cpu false (their recipe rows would point the AI at file N*100). List pictures nav_57/58.png = the
plate crop (380x136, anchor 190). CPU: data/addon/cpu/cpu.json = our recipe rows (raw; Reverse Kai's character fields 4, 8, 15,
16 -> 58) + decks, achievement rows exactly as ours (47 standard row gets 247 hard; vintage rows 50: 170 hard, 57: 173 easy,
58: 290 normal / 291 easy), and our AI fight_ai_0099 + var (StandTrigger fix, deck rules).
addon_install.py: joins their chars.bin + ours into data/addon/chars/chars.bin (~860 MB, once per version, stamp file),
icons_addon.json next to theirs, runs THEIR installer IN-PROCESS with modtool.load_nav_pictures allowing 58, then cpu_step
(their modtool: recipe rows + decks appended, achievement rows set/appended, Lua files replaced, bundle_updates, commit).
remove deletes the joined files.
Engine 10.6.54+vt2: FAN_MAX 12, fan range 47-58, menu-voice table skip for 58, navpic.c v <= 58. Their navpic.c already
hooks the CPU-list picture site 0x1401ed656, so fan fighters on the CPU list draw their own pictures (the cause of their old
"scroll to the end crashed" note).
Checks: check_addon_build.py built all 2097 cards (3829 rows); check_addon_fighters.py ran THEIR table_updates with 12 fighter
specs (achievement rows 56/57, navigator rows 56/57 = 58 entries, recipes free, engine list "57 1" "58 1"); the installer's
merge on a scratch copy (their install + CPU step stubbed): tag dd2fan.44 kept, 2097 cards, joined bin hashes OK.
Card art now JPEG q92 (user OK'd the size): zip 167.7 MB (was 499 MB without fighters).
Not tested in a real install: never run their installer here. Untested in game: everything.

Patch 1.0.1 (same day): the user's real install stopped at atlas.add_nav_pictures ("characters 47-57"): their atlas.py checks
the range a second time (my dry run never ran the sheet step). addon_install.raise_atlas_limit recompiles that function from its
own source with 57 -> 58 (asserted). Checked in memory: their nav_picture_updates with all 12 pictures (47-58) OK.
output/addon/VGDD2-Vintage-Addon-patch-1.0.1.zip (5 KB: source/addon_install.py + PATCH-README.txt); the full 1.0.0 zip was
rebuilt with the fixed file. Note: their installer restores pristine BEFORE building, so a failed run can leave the game unmodded.
Patch 1.0.2 (same day): a tester's install-addon.bat stopped with "No module named 'PIL'": the author's install.exe carries
Pillow, a plain Python does not (their tools need only Pillow; numpy is optional). addon_install.ensure_pillow installs it with
pip --user (ensurepip first if pip is missing) and adds the user site to sys.path. output/addon/VGDD2-Vintage-Addon-patch-1.0.2.zip
(includes the 1.0.1 fix); full zip refreshed. The drag-and-drop loader package was considered and dropped (user: too big; mods/
is 16 GB of prebuilt textures, about 6 GB as 7z).

Add-on 1.0.3 (2026-11-05) for the author's DZ-BT11.2.2 (tag dd2fan.45): output/addon/VGDD2-Vintage-Addon-1.0.3.zip (167.7 MB). Engine 10.6.56+vt3 = theirs + our hunks + condition 1062 (unlocktarget.c, Chaos Breaker skips a re-locked unit; BT13 0.1.10 uses it), self test 0 failed. Same 548 cards and fighters. The installer keeps their package.json tag, so add-on players meet dd2fan.45 players. Testers on 1.0.0 need this full zip: 1.0.0 was made for 11.2.1 and its packs would not match. Not run through check_addon_build.py this time; untested in game.

Add-on 1.0.4 (2026-11-06, user: "make the updated addon patch") for the author's DZ-BT11.2.3 (tag dd2fan.46; the user's
Downloads\VGDD2-Fan-Mod-DZ-BT11.2.2\VGDD2-Fan-Mod-DZ-BT11.2.2 folder has the update applied, package.json 11.2.3).
- Cards: + BT15 + TD14 (132) = 680 (DZ-BT12 222, BT13 + TD13 131, BT14 114, EB06 + EB09 80, BT15 + TD14 132, DZ-BT13/088).
  The other sets come as they are now (BT14 Caria fix, the Я units' hidden "also Link Joker under Glendios / Cradle" rows).
  The author's BT12 Я units (theirs, not in the add-on) do not get those rows: an upstream change.
- Packs: BT15 = tile 69 (SHOP_ROWS), D-PR-2025 / CUSTOM move to 70 / 71; trial decks TD13 131/162, TD14 132/163 (HD box art).
- Engine 10.6.61+vt4 (make_addon_engine.py): + legion.c (event 483 fired from their dl_mate_placed, dispatched BEFORE their
  E1 range 480-489; condition 1013; their self_test_dlegion fakes fire_event), + nounlock.c (action 560, their unlock act
  0x1400eae30 hooked), + g_extra_shop {69, "BT15"} (EXTRA_SHOP_MAX 14). Self test on the game exe: 0 failed.
  Left out ON PURPOSE (would change how the author's own cards play -> desync against plain players in shared lobbies):
  lord.c (10.6.76) and the Look-zone "placed on RC from your deck" fix (10.6.77). Readme says so (Zorron does not trigger
  off Zenith / Alfred in the add-on).
- Zips: output/addon/VGDD2-Vintage-Addon-1.0.4.zip (199 MB, full) and VGDD2-Vintage-Addon-update-1.0.3-to-1.0.4.zip (73 MB:
  new tools/addon/make_addon_update.py = files new or changed vs the 1.0.3 build; chars_addon.bin differs in lip-sync rows).
- Checks: a scratch merge (addon_install.merged_packs) gave 1549 + 680 = 2229 cards, tiles 64-69 ours, decks 131/132;
  check_addon_build.py over the merged package: built 2229 of 2229 cards, 4072 ability rows. Not run through their
  installer; untested in game.

Add-on 1.0.5 (2026-11-06, tester screenshot: TD14 Seeker, Sacred Wingal showed a blue "5" where the Legion seal goes) for
the same DZ-BT11.2.3 / dd2fan.46. Cause: our Legion seals {i:54}-{i:58} live only in OUR icon sheet (build_text_icons.py ->
mods/shared); the add-on never handed them to the author's installer, which builds its sheet from their icons.json badges
(50-53 only). Fix: make_tester_addon.py ships sets/td14/icons/legion_*.png in data/addon/icons + addon.json "badges";
addon_install.merged_icons appends them to their icons.json (stops if the author's codes ever reach 54). Checked: their
load_icons on the merged json gives 50-58 and icon_updates rebuilds cardtxticon. Their engine maps codes 50-113, so no engine
change (still 10.6.61+vt4). Build against references/donor_dzbt11_2_3, NOT the Downloads copy (that one has the add-on
merged in -> 680 "already in the author's package"). Zips: VGDD2-Vintage-Addon-1.0.5.zip (199 MB) and
VGDD2-Vintage-Addon-update-1.0.4-to-1.0.5.zip (0.1 MB: icons, addon.json, installer, readme, AI 99 card list). Untested in game.
Any new {i:NN} badge of ours must go into build_text_icons.BADGES (the add-on picks it up from there).

Add-on 1.0.6 (2026-11-06, user: "Rebuild it" after donor DZ-BT11.2.4 / dd2fan.47 was adopted).
- Built against `references/donor_dzbt11_2_4` (clean: 11.2.4 source + package.json; data/cards / icons / packs from 11.2.3's
  reference, since 11.2.4 changed no data; packs/packs.json copied from the Downloads folder, which the add-on never edits).
- Engine 10.6.64+vt4: their 10.6.62-64 (miqdard.c, deckname.c, legiondrive.c) + our unchanged hunks (all applied as asserted);
  self test on the game exe: 0 failed.
- Same 680 cards (DZ-BT12 222, BT13 + TD13 131, BT14 114, EB06 + EB09 80, BT15 + TD14 132, DZ-BT13/088), 6 packs + TD13 / TD14,
  Misaki 57 + Reverse Kai 58 (new HD art -> chars_addon.bin and nav_58.png changed).
- Zips: output/addon/VGDD2-Vintage-Addon-1.0.6.zip (199.0 MB, full) and VGDD2-Vintage-Addon-update-1.0.5-to-1.0.6.zip (41.8 MB:
  addon.json, engine, chars_addon.bin/.json, nav_58.png, readme).
- Check: scratch merge like addon_install (1549 + 680 = 2229, none already in the author's; tiles 64-69 match the engine);
  check_addon_build.py over it: built 2229 of 2229 cards, 4072 ability rows (same as 1.0.4; its last step, packing the card
  faces into an asset file, ran out of memory after the rows were written: the art is not what it checks). Not run through
  their installer; untested in game.

Add-on 1.1.0 (2026-11-07) for the author's DZ-LBT02.0.0 / dd2fan.49 (user: "include everything this time ... the new ai
frames rp fighters"; lobby: user chose "author's lobby, fixes in"). output/addon/VGDD2-Vintage-Addon-1.1.0.zip, 300 MB, full
zip only (their DZ-LBT02 took tile 64: ours are 65-70, their D-PR-2025 / CUSTOM 71 / 72). Build with
AUTHOR_PKG = references/donor_dzlbt02_0_0 (complete package incl. source/engine); the fighter check needs the author's
data/chars, i.e. the Downloads folder.
- Engine 10.6.68+vt5 (make_addon_engine.py rewritten): + winaction / facedown / redirect (actions 900-903; nounlock now 900),
  lord.c, OUR markers.c (look-zone + face-down) and replay.c (VERSION button) whole, cpuversion.c (list falls back to
  vgdd2_cpu_versions.tsv next to VGDD2.exe), navlimit.c, FAN_LAST 62 / FAN_MAX 16, their navpic range to 62. Self test 0 failed.
- Fighters at THIS project's numbers: Misaki 57, Matt 58, Tristen 59, Hao 60, Reverse Kai 61 (was 58 in 1.0.x), Harvey 62.
- CPU data derived from our live preset against retail (addon_fighters.py): 27 CPU-list rows (12 fields; "append" for a second
  row of a fighter = a version), 11 recipes (170, 173, 247-249, 290, 293-295, 432, 691), AI 0099 + 5032 (+ var), versions tsv.
- addon_install.py: fighter limits 62, navigator menu 64 rows (fanchars.table_updates recompiled), voices over the always-loaded
  sound groups of make_custom_fighter.ALWAYS_LOADED (their 115 + 105 hold only 12 fan fighters: "no room ... for tristen, hao,
  kai_reverse, harvey"), CPU step writes 12-field rows + vgdd2_cpu_versions.tsv.
- check_addon_fighters.py with THEIR fanchars on 16 fighters: OK (navigator rows 46-61, recipes free, rows as in our game).
- README: Reverse Kai renumber, both rules fixes and the desync warning against plain author players.
Not run: check_addon_build.py (all cards built by their modtool) and a real install of the author's package. Untested in game.
1.1.0 rebuilt the same day (301.8 MB) after the user's "fix all of it ... rebuild the tester mod with everything we have":
+ REPLACE (make_tester_addon.py; addon.json "replace", addon_install swaps the spec of the author's card): our fixes to 9
of the AUTHOR's cards, found by building their specs and comparing ability rows with ours (everything else of theirs builds
our rows): BT12/003, 007, 008 + S03 / S07 / S08 (Reverse units' hidden "also Link Joker" rows), D-PR/1441 + 1442
(Daicrawler), BT10/092 Riot Horn (their spec + our patch_rows fields as "set" of ability #1). + shop texts in the game's style
(mods/shared/data/shop_texts.json, tools/mod_pipeline/shop_texts.py; TD13 / TD14 deck texts in make_tester_addon).
Checks: check_addon_build.py on the merged package with the replacements: 2442 / 2442 cards, 4520 ability rows (= our live
preset); the 9 replaced cards build exactly our rows. check_addon_fighters OK (16 fan fighters). Not run on a real author install.
1.1.1 (2026-11-07), user screenshot of 1.1.0: the CPU FIGHT plates of Misaki, Reverse Kai, Harvey (all six add-on fighters) were cut off at the eyes. addon_fighters.nav_picture cropped main.png with fighter.json plate_crop; it now takes each fighter's reviewed sets/fighters/KEY/faceplate.png through make_cpu_plate.custom_pictures (same source check), the picture our own game's plates use. The add-on ships no fightmenu.gtx (the author's atlas.add_nav_pictures builds it and keeps the colour offsets right), so the CPU Fight tile bug of our game does not apply. README: FIXED line + "coming from 1.1.0: the update zip". Update zip via make_addon_update.py 1.1.0 1.1.1.
1.1.1 then rebuilt the same day WITH the other session's card fixes (user: "Yes, add them"): BT13/035 Selenium, BT13/050 Kokujyo (trigger event 900), BT14/003 + S03 Grand Ezel Scissors (zone 0x10064), BT14/004 + S04 Yatagarasu (condition 1063 + action 904), BT15/016 Freezeray. Engine 10.6.68+vt6: make_addon_engine.py copies our oppbind.c + oncebattle.c (v10.6.91) and adds their hunks (prototypes, cond 1063, action 904, event range 900-909 after their 630 range, install_oppbind right after their install_dzbt11_e1 = the bind listener, fight resets, self tests). Self test 0 failed (run selftest.exe on the GAME FOLDER's VGDD2.exe: a copy elsewhere fails the deck-filter archive check). make_tester_addon.shop_texts now applies shop_texts.json (shop_texts.apply) on top of mods/shared: set rebuilds write their old "(fan-made)" pack texts into mods/shared (BT13 / BT14 / BT15 at 09:48), the game's presets do not show them. 1.1.1 vs 1.1.0: README, addon.json (engine sha, vt6), 7 card specs, dinput8.dll, nav_57-62 only; update zip 16 files, 0.9 MB. check_addon_fighters OK (pictures 57-62 380x136). check_addon_build needs the Downloads author data (the references copy lacks some of their card art; its package.author.json is a stale DZ-BT11.2.3).
1.1.1 final (2026-11-07 ~11:30, user: "fine fix them"): + BT14/056 Dolgal (event 905), BT14/069 + 072 Myth Guards (907), BT15/078 Upright Lion (906); add-on engine 10.6.68+vt7 (+ otherev.c; markers.c is copied whole and now calls otherev_event, so otherev.c must stay in OUR_FILES). vs 1.1.0: README, addon.json (engine sha, vt7), 11 card specs, dinput8.dll, nav_57-62. Checks: add-on engine self test 0 failed; check_addon_fighters OK; check_addon_build on a scratch merge (Downloads author data, junctions cards/ + addon/ so ../../cards/art resolves) 2442 / 2442 cards, 4520 rows. check_addon_build's make_mod then packs a 16 GB assets.lpkg.0: stop it once out/data/cards.json exists. Update zip 20 files, 0.9 MB. Not handed out yet; untested in game.

Add-on 1.1.2 (2026-11-07, user: "ok that works push eveything to the testing build"; 1.1.2 rather than another 1.1.1 because
1.1.1 may already be with testers). Same author package DZ-LBT02.0.0 (references/donor_dzlbt02_0_0).
- Engine 10.6.68+vt8 (make_addon_engine.py): unlocktarget.c with our 10.6.94 action 174 (Chaos Breaker / Palladium: choose
  the unlocked unit), + diffnames.c (condition 1064) and namesel.c (zone low 0xF6) of our 10.6.93, + OUR dzbt11_e5.c (= theirs
  + zone low 0xFD of our 10.6.86: Venus Luquier BT15/007 / S07, which the add-on engine never had since 1.1.0), zone-low range
  0xF9-0xFD and 0xF6 in their zonehigh_hook, self_test_unlocktarget. Self test on the game folder's VGDD2.exe: 0 failed.
  Harmless warning: diffnames.c redefines DN_MAX after deckname.c's last use of its own DN_MAX (our engine has the same).
- Code check: every event / condition / action / zone low / filter / place / cost type used by the 680 add-on cards and by no
  retail or author row is handled by the add-on engine (actions 900-904, conditions 1013 1060-1064, events 483 900 905-907,
  zone lows 0xF6 0xFD; filter 0x1000F = the game's AND join, target 0x29 = retail VC + RC).
- Cards: 25 changed rows vs 1.1.1 (43 more specs changed notes only): BT13/007 + S07 + 081 (choose), BT13/009 015 080 083,
  BT14/003 + S03 019 042 046 063 089, BT15/003 + S03 027 028 033 070 072, EB06/027, EB09/001 + S01 006 (the 2026-11-07
  exe-check fixes, notes/vgsim/vgsim_exe_verify_20261107.md).
- CPU: 130 AI files (1.1.1: 4) = the trained AI (126 wrappers of retail fight_ai files + 0099 with the patch block); the
  author's installer never writes AI files, so nothing of theirs is replaced.
- Checks: dry merge in a scratch folder (packs on tiles 65-70 as the engine expects, TD13 131/162, TD14 132/163, 1762 author
  cards + 680, no clash, 9 replaced); check_addon_fighters OK (needs the Downloads folder's nested package dir).
  check_addon_build not run (16 GB asset step). Not run through their installer; untested in game.
- Zips: output/addon/VGDD2-Vintage-Addon-1.1.2.zip (303.8 MB), update-1.1.1-to-1.1.2 (2.7 MB), update-1.1.0-to-1.1.2 (3.1 MB).

- 1.1.2 build check (2026-11-07 ~16:20, user: "Run the check"): scratch merge of references/donor_dzlbt02_0_0 + the 1.1.2
  data/addon (cards + replace; the reference has no card art, so data/cards/art came from the Downloads DZ-LBT02.0.0 copy:
  some author specs load a custom face even with no_art), then check_addon_build.py: built 2442 of 2442 cards, 4520 ability
  rows (= 1.1.0's count), exit 0. Script: scratchpad merge_addon_check.py (copy addon/ minus chars). Still not run through the
  author's installer; untested in game.

Add-on 1.2.0 (2026-11-08, user: "set up a tester pack" with FC02, the Legion Campaign promos, the fixes and the paralysis animation),
for the author's DZ-LBT02.1.0 / dd2fan.51 (references/donor_dzlbt02_1_0). output/addon/VGDD2-Vintage-Addon-1.2.0.zip (318 MB) +
update-1.1.3-to-1.2.0 (15.6 MB). 738 cards: + FC02 + promos (58, set "FC02 + Legion Campaign promos", mod vintage_fc02), FC02 pack on tile 71
(Extra Booster tab; pack list prefixes FC02/ PR/013-016), D-PR-2025 / CUSTOM move to 72 / 73. Engine 10.6.72+vt10 (self test 0 failed):
+ otherev.c event 910, + paralyze.c, + the shop pack list capacity 0x80 (a 72-pack shop crashed ours). Halcion's hidden rows ride in the
BT13-BT15 specs and the BT12 REPLACE specs. addon.json "sparks": data/addon/sparks/frame_0-7 + flash -> sparks_step appends fight sheet
sprites 667-675 after the author's two unit badges (simulated in memory: 676 sprites, same as ours). Not run through the author's
installer; untested in game. Updates only from 1.1.3 (the 1.1.2 folder / zip were gone).

## 1.6.3 (2026-11-10 21:50): the install stopped "around 2000 cards" -> fixed, + faster installs
- Tester: pink/red text, instant exit around card 2000 (1.6.1/1.6.2; a clean game reinstall did not help).
- Reproduced without the game: scratchpad sandbox runs the AUTHOR'S install loop (modtool.build_card per card, their
  LABEL_REUSE_IDS) over the merged package against our retail app archive (I:\Dear Days 2 Modded\app is pristine; data.lpkg
  Apr 16), textures stubbed through modtool's own pre-rendered `args.textures` hook. Result: KeyError 'from' at card
  2039/3066 = DZ-BT12/FR39 (Deep Forest Respite; also SR38): the printing specs in sets/dzbt12/cards/printings keep only a
  text stub (`_join_next` + text, `_printing_of` DZ-BT12/041); our own mod pipeline builds them anyway, the author's
  installer needs "from" on every ability. 1.6.0 died earlier (card 2002, choice label 1200), so this was hidden.
- make_tester_addon.convert: a printing with an ability without "from" takes its source card's abilities; any ability still
  without "from" is now a build problem (aborts the build). Same check on REPLACE specs.
- Faster: (1) the first install's "Indexing COMP bundles" (~9 min here) is skipped: the add-on ships the retail 1.7.2
  index (tools/addon/retail_bundle_map_1_7_2.json -> data/addon/bundle_map.json; addon_install.seed_bundle_map copies it
  right after their set_home, only when every bundle it names is in the player's game). (2) card pictures (93% of the
  install: 150 cards 102 s with pictures, 7 s without) render in worker processes (tools/addon/addon_textures.py, wraps
  modtool.build_card, feeds args.textures; fan-card bases, keep_art and worker errors fall back to theirs): 150 cards 20 s
  on 16 threads; 40 cards byte-identical to their rendering. Full installs only. install-addon.exe rebuilt
  (multiprocessing.freeze_support for the workers).
- Zips: VGDD2-Vintage-Addon-1.6.3.zip (432 MB) + update 1.6.2-to-1.6.3 (17.7 MB). Not run through a real install.

## 1.6.5 (2026-11-11 night, user: "u rebuild testers pack")
- Engine vt17 (add-on engine = the author's 10.6.82 + ours): + approxfix.c (our 10.6.137-138): action 909, conditions 1068-1070,
  zone lows 0xE0 / 0xE1 (one mid hook at 0x14011d3e5), filters 901 / 902, trigger marker 0x104; make_addon_engine.py got every hunk
  (prototypes, cond / effect / zone low / marker / filter hooks, include, install, fight reset, self test) and one hunk on THEIR
  dzbt11_e3.c attack-list line (Knuckle Buster, status 513 also for the card noted in slot 3). Self test 0 failed. Previous engine
  kept in output/addon/engine_1_6_4.
- Cards: everything since 1.6.4: Maddan (BT16/013 per-unit +1000), cost icons on 45 abilities (bt14-bt17, eb06, eb12, fc02), the
  APPROX audit rows (see notes/vgsim/approx_audit_20261111.md rounds 1 + 2), Danielle BT13/009 as a REPLACE of the author's card, and
  three text fixes the vgsim textcheck found (BT15/001 + S01 circle markup, BT17/052 cost brackets, EB08/027 missing cost).
- Build: python -E -X utf8 tools/addon/make_tester_addon.py references/donor_dzlbt02_2_0 (the folder output/addon/VGDD2-Vintage-Addon-1.6.5
  must not exist; a leftover half-removed folder made a build fail with "Device or resource busy").
- Not run through the author's installer; untested in game.

## 1.6.6 (2026-11-12, for the author's DZ-LBT02.2.1 / 2.2.2) - BUILT, not shared
- Base: references/donor_dzlbt02_2_1 for cards; the ENGINE needs the full author source: the 2.2.1 zip is an update zip (45
  engine files, no navpic.c ...), so `git archive origin/main engine` of authors_repo/VGDD2-Fan-Mod (2.2.2 = the same 45 files + the
  rest) into a scratch package/source/engine, then `make_addon_engine.py <that package> output/addon/engine`. Engine 10.6.94+vt18:
  our hunks on markers 0x110 / 0x111 (theirs 0x103 / 0x104 since 2.2.1); self test 0 failed. Previous vt17 kept as
  output/addon/engine_1_6_5. NOTE: make_tester_addon.py ships whatever output/addon/engine holds: rebuild the engine FIRST
  (the first 1.6.6 build took the 2.2.0 vt17 engine).
- Cards: REPLACE list now only BT12 Reverse rows, D-PR/1441-1442, BT13 Reverse rows and BT13/010 Kabukicongo (2.2.1 fixed
  Danielle / Chatnoir / Riot Horn itself); all fixes since 1.6.4 (1.6.5 never shared).
- CPU: + the FAN AI versions (recipes 700-710, AI 9700-9710, notes/ai/fan_ai_versions_20261112.md); testers' vgdd2_ai_cards.txt
  comes from the author's installer (it runs after all cards, ours included).
- README: first installs need the author's 2.2.2 (2.2.1's installer stopped at its fan AI on a fresh folder).
- Zip output/addon/VGDD2-Vintage-Addon-1.6.6.zip 433.1 MB, 3489 entries. No update zip: the 1.6.4 build folder is gone.
- Not run through the author's installer; not played. The author's Chatnoir (now used by testers) never run in vgsim.

## 1.7.0 (2026-11-13) for the author's DZ-LBT02.3.0 (lobby dd2fan.57)
- Engine 10.6.96+vt21: their 3.0 source already has our PR 4 (eb09.c, oncebattle.c, otherev.c, namesel.c, approxfix.c turn
  slots: prototypes, conditions 1060 / 1063 / 1068-1070, actions 226 / 904 / 909, events 905-907 / 910, includes, installs,
  resets, self tests), so make_addon_engine.py dropped those hunks. Still added: condition 1061 (theirs is unwired),
  install_approxfix() in place of their `(void)install_approxfix;` (zone lows 0xE0 / 0xE1 for our BT16-BT17 rows), zone low
  0xE3 (Venus Luquier; collab_mk.c owns 0xFD), and everything else as before. Shop rows 69-76 (their 66-68 = BT14 / EB06 / EB09,
  EXTRA_SHOP_MAX 19 + 8). Self test 0 failed (run selftest.exe from PowerShell: Git Bash splits the path at spaces; it needs the
  log path as 3rd argument; copy selftest.exe from output/engines/engine_10_6_145).
- Cards: BT14 and EB06 + EB09 left (the author's now); FC02 + DZ-BT12 at their new ids 30001-30610; REPLACE: BT13/048 Gadriel
  left (their 3.0 = our encoding), + BT14/001 006 015 018 S01 S06 S11 S12 from sets/author_vintage (their spec + our hidden
  rows naming 17600 / 17606 / 30018). 1036 cards, 27 replaced, 8 packs, TD14 / TD16 / TD17 / G-TD01-03.
- CPU AI card tables: the renumber missed the compiled Lua tables (fight_ai_var_0099 + 21 per-fighter copies in own_cpu_ai /
  updated_fighters): DZ-BT12/008 / 028 / 051 sat at 18108 / 18128 / 18151 = the author's Love and Berry ids. Patched in place
  (string "Card<id>" + Lua 5.3 integer constant 0x13 + int64, both same length; backup output/backups/ai_tables_renumber_*),
  quick_install --changed shared own_cpu_ai updated_fighters. A future renumber must cover these files.
- AI patch sources with card ids (tools/vgsim/ai_patches/*.lua) fixed too; recipe 294's 6294 rebuilt.
- Upgrade path: 1.6.x -> 1.7.0 is a FULL build (install_mode: manifest ids differ). The tester's "id 18001 already belongs to
  FC02/001" = the author's install.exe updating in place over a 1.6.6 game (modtool.build_card checks the game's master table);
  README says run install-addon.bat, not install.exe.
- README: testers' saves are NOT converted: FC02 / DZ-BT12 cards owned on 1.6.x keep the old ids (= collab cards now).
- Merge check: scratchpad addon_merge_check.py (cmd_install's merge, absolute spec paths, tile check 69-76 OK) + check_addon_build.
- Zip output/addon/VGDD2-Vintage-Addon-1.7.0.zip 399.5 MB. Not run through the author's installer; not played.
- 2026-11-13 later: the first dry build FROZE the user's PC (check_addon_build renders every new card's faces and keeps
  them all: ~4 MB x 1036). check_addon_build now stubs modtool.encode (rows only); runs go through tools/capped.py (6 GB).
  Capped dry build: 3213 / 3213 cards, 5866 ability rows. Zip rebuilt capped (399.5 MB): AI tables 0 old ids, Card30108 x22;
  README has the 1.6.x upgrade steps.


## 1.7.1 (2026-11-13) for the author's DZ-LBT02.3.1 (lobby dd2fan.58)
- Engine 10.6.101+vt22: make_addon_engine.py on references/donor_dzlbt02_3_1, no hunk changes needed (our replay.c / exfmt.c
  copied whole are the 10.6.147 merged ones: their story replays + ROOM SETTINGS hooks kept). Self test 0 failed.
- Same 1036 cards as 1.7.0. CPU AI = the G3 NCall rebuild (fight_ai_var_0099 + own_cpu_ai, 2026-11-13 11:37).
- installer exe reused (their source imports unchanged 3.0 -> 3.1). Merged dry build (check_addon_build) skipped: no add-on
  card changed and 1.7.0's passed 3213 / 3213.
- Zips output/addon/VGDD2-Vintage-Addon-1.7.1.zip (399.5 MB) + update 1.7.0-to-1.7.1 (1.0 MB, 17 files: engine, AI, readme).
  Not run through the author's installer; not shared. See notes/donors/donor_lbt02_3_1_adopted_20261113.md.

## 1.7.2 (2026-11-13) for the author's DZ-LBT02.3.1 (lobby dd2fan.58)
- Engine 10.6.101+vt23: our gunits.c (engine 10.6.150 fixes: a 5th copy of a vintage G unit beeps instead of the ride deck
  popup; vintage recipes keep their G units, so bought G-TD decks and CPU vintage decks get their G deck) + extraturn.c
  (action 910, now in OUR_FILES and the hunks) for G-TD01/001 Mystery-flare's extra turn. Self test 0 failed.
- Same 1036 cards; only G-TD01/001's row changed (action 910).
- Zips output/addon/VGDD2-Vintage-Addon-1.7.2.zip (399.5 MB) + updates 1.7.1-to-1.7.2 (0.9 MB, 4 files) and 1.7.0-to-1.7.2
  (1.0 MB, 18 files: 1.7.1 was never shared). Not run through the author's installer.


## 1.7.3 (2026-11-14) for the author's DZ-LBT02.3.2 (lobby dd2fan.59)
- Engine 10.6.113+vt24 on references/donor_dzlbt02_3_2 (their package lacks bigrooms_sites.h: make_addon_engine takes it from
  upstream 29e8b4c). Our paralyze.c / replay.c copied whole are the 10.6.159 merged ones. Self test 0 failed.
- Paralysis sparks now fight sheet 668-676: the author's SweetLink badge is 667 (addon.json sparks first_sprite 668).
- Cards: BT15/044 Rukea grade 1 or less (filter 19 + text); BT15/006 / S06 / 018 / S11 power icon in the text (0.1.26). Otherwise the same 1036 cards. Update zip 9 files.
- Zips output/addon/VGDD2-Vintage-Addon-1.7.3.zip (399.6 MB) + update 1.7.2-to-1.7.3 (1.0 MB). Not run through the author's
  installer; not shared. See notes/donors/donor_lbt02_3_2_adopted_20261114.md.

## 1.8.5 (2026-11-15) for the author's DZ-BT12.1.2 (dd2fan.63): + G-BT01 + Buddyfight (user: "jsust do the buddyfight port")
- AUTHOR_PKG = references/donor_dzbt12_1_2 (clean, 2525 cards). Engine 10.6.127+vt31: vt30 + Buddyfight (our 10.6.165-178):
  OUR_FILES + buddyfight.c, bf_buddy_ids.h, collabnat.c, abilitypool.c, dzbt10_e3.c (theirs + E3Paid cards/ncards for Link
  Attack); hunks: filters 920-924 (3 places), actions 922/924/925/927/928, events 920/921/923/929/931/932, fire hook ev
  3/11/98 (bf_arms_fire), includes + install_collabnat/buddyfight/abilitypool AFTER sealed.c / install_sealed (else
  "Energy Generator skip OFF"), bf_fight_reset, self tests; sealed.c bf_tok_choose branch, dzbt11_e2.c bf_play_blocked line.
  Shop rows 78 DZ-TB01 / 79 DZ-TB03 (300 VP, tab 6). Self test 0 failed.
- 'super:' rows (G-BT01 + Buddyfight, 660 refs): make_tester_addon writes data/addon/super_rows.json, addon_install
  super_rows_patch wraps their find_ability (check_addon_build uses the same wrapper).
- Buddyfight data: text_fixes_addon.json (our 600 "old": null rows: nation 16-19 name/description, races 99-240, 4 languages)
  merged into theirs (merged_text_fixes -> addon/text_fixes_merged.json); token row 19 (token_rows_patch wraps their
  load_table: an empty row for each addon.json "token_rows" the table lacks); nation_icons_step: flag 199 + emblems
  200-202 into the icon sheet, built separately for the COMP bundle copies (.gtx and .tpc in two bundles; built from their
  own members so the author's vintage flag pages never reach the bundled .tpc) and the standalone pair.
- verify (scratchpad verify_185.py, their modtool on our game files, read only): text fixes 669 -> 19 files, token row 19
  x3 tokens, 660 super refs resolve, icon step 4 files (bundle gtx 203 sprites, tpc has our 2 pages only).
- Not run through a real install; Buddyfight never played on an add-on install.
- Also fixed: KEEP lacked "texture_base" (their modtool reads it): DZ-TB01/016 + /043 (base D-BT04/001, DD1 faces) would stop
  the install. check_addon_build now uses the install's super_rows_patch + token_rows_patch: 3628 / 3628 cards, 6990 rows.
- Zip output/addon/VGDD2-Vintage-Addon-1.8.5.zip (349.6 MB, 1103 cards: + G-BT01 115, Buddyfight 287), engine vt31 sha =
  addon.json, install-addon.exe rebuilt (bundles addon_install). Fighter pack 1.1.2 unchanged. No update zip (base moved
  12.1.1 -> 12.1.2: full install). Not run through a real install; Buddyfight never played on an add-on install.

## 1.8.7 (2026-11-16, for DZ-BT12.1.3)
- Engine 10.6.140+vt34 = vt33 (Buddyfight 933 / 934 / 935 / 936, bf_cost_setup) + a window title hunk in THEIR deckfilter.c
  (df_wndproc, window thread, once: " Tester add-on <TESTER_VERSION>" after the lobby tag; the exe's tag stays). TESTER_VERSION
  lives in make_addon_engine.py; make_tester_addon.ADDON_VERSION takes it. Self test 0 failed (selftest.exe from
  output/engines/engine_10_6_173, args: dll, I:\Dear Days 2 Modded\VGDD2.exe, log).
- Voice updates: the fighters are the author's since 12.1.3, so addon_fighters.export_voice_updates ships only voice files whose
  bytes differ from their chars.json (same paths, their case) + lip rows: 6608 files (voice_level.py quieter levels = same
  size; Emi Sendou 84 = ZERO voice, 144 files other size), 171 MB packed. addon_install.merged_chars adds chars_voices last and
  keeps one entry per path (the last); their installer writes files whose bytes differ, also in place.
- addon_install.steam_appid_step: steam_appid.txt (2457540) next to VGDD2.exe for a game outside steamapps (H: copy was closed
  by Steam, which started the E: install instead).
- Buddyfight rows from mods/dz_tb_buddyfight as of ~10:18 incl. the other session's Final Phase cards (action 500, unseen in game).
- Zip output/addon/VGDD2-Vintage-Addon-1.8.7.zip 507.8 MB, 1103 cards. Checks: zip contents, engine sha, merged_chars override
  self test. check_addon_build not run (card side = 1.8.6 + Buddyfight rows). Not installed anywhere, not shared.

## 1.8.8 (2026-11-16, for DZ-BT12.1.3)
- + MT01 Rise to Royalty: SETS row "MT01" (sets/mt01_rise_to_royalty, mod vintage_mt01) = the 7 cards the game lacked (ids
  29901-29913, 'super:' rows), shop deck MT01 index 138 / recipe 169 (right after G-TD03 137 / 168: their installer wants
  index = 100 + recipe row); the 10 reprints are listed by their retail / BT10 codes (their installer looks codes up in every
  installed card). Box art = the user's B:\Cardfight Vanguard\Hd Cardfight logos\Decks\MT01.png.
- Engine 10.6.140+vt35 = vt34 + the 1.8.8 window title only (TESTER_VERSION). 1110 cards.
- Also in it from other sessions since 1.8.7: voice files re-packed (6660 differ), nation_icons for collab nations 7-10/16-21
  (make_tester_addon loop over nation_icons.NATIONS; was the Buddyfight flag only).
- check_addon_build on the merged package (scratch, junctions to the author's cards + our addon): 3635 / 3635 cards, 7000 rows.
- Zips output/addon/VGDD2-Vintage-Addon-1.8.8.zip (507.8 MB) + update 1.8.7-to-1.8.8 (180.8 MB, mostly voices). Local only,
  not run through a real install, MT01 deck purchase unseen.

## 1.8.9 + Fighter Pack 1.1.3, merged (2026-11-16 evening, user: "make the tester pack with everything ... and the buddyfight stuff",
## "merge the fighter pack and addon pack")
- Engine 10.6.140+vt36 (title only), self test 0 failed. Add-on 1.8.9: 1110 cards incl. Buddyfight 287 (rows as of this build).
- Fighter Pack 1.1.3 from sets (export_pack): the EX fighters' new VS busts / CPU plates / fighter pictures / 1:1 CardLink cut-ins /
  expression picks / Emi, voices incl. ZERO fills, line 141 and 148+ files; outfits incl. Season 3 Misaki (skins.tsv = installed).
- One zip: output/addon/VGDD2-Vintage-Addon-1.8.9-with-Fighter-Pack-1.1.3.zip (962 MB, 3350 files, no duplicate paths; the
  installer already reads data/addon/fighter_pack/ when the pack is extracted over the add-on). Separate zips kept beside it.
- Not on tester installs (their installer: lines 1-147 only): ace ride lines (sound + lip rows 148+, fight_cardlink rows) and the
  "First check!" engine line. For the git / upstream version. Not run through a real install; local only.
- 2026-11-16 later (user: "ship all the images and voice work"): engine vt37 = + "First check!" line 141 hunk in THEIR skins.c
  (make_addon_engine, self test 0 failed); pack 1.1.3 + ace/ace.json (export_ace: 36 fighters, 514 lines, 373 rows, lip rows, the
  author's 47-50 / 57 / 61 line files); addon_install.ace_step (after skins_step): sound rows 148+ bank 16, lip rows, fight_cardlink
  fan rows replaced, extra files. Tristen 59 / LJ Aichi 152 not in the pack's ace data (friends' mod / PACK_SKIP).
- Pack skip REMOVED (user: install said "fighter pack left out"): fighter_pack() no longer drops the pack when the author's package
  has its fighters; merged_chars lets the pack's files override theirs. install-addon.exe REBUILT 20:40 (make_addon_exe.py: always
  rebuild it after an addon_install.py change, make_tester_addon only copies output/addon/exe/install-addon.exe).
- Final zip: output/addon/VGDD2-Vintage-Addon-1.8.9-with-Fighter-Pack-1.1.3.zip (1048 MB, 3502 files). Not run through a real
  install by me; user's H: copy uses CreamAPI (declined to troubleshoot); test on the Steam install.
- FLAC voices (user: "whatever will gain the best"; WebP on textures skipped: size test 2026-11-15 = no gain, 7x slower):
  addon_pack.flac_encode (in pack_bin) stores every 16-bit PCM WAV as FLAC in <base>.flac (header/trailer kept, sample-exact
  check), json rows offset -1 + "flac" list; addon_install.flac_restore rebuilds <base>_flac.bin/.json (sha256 per file) and
  merged_chars lays it after its source. install-addon.exe bundles soundfile (make_addon_exe --collect-all soundfile; exe_venv
  + build Python got soundfile 0.14.0). Ace WAVs of 47-50 / 57 / 61 now inside chars_pack (export_ace).
- Sizes: pack 253.3 MB, add-on 340.1 MB, merged 593.3 MB (0.553 GiB). Restore check: 7944 voice files, 0 not byte-exact.
  Not run through a real install.

## 1.8.11 (2026-11-17, for DZ-BT12.1.4): Buddyfight PARKED (user: "move anything buddyfight related in to storage i will leave it
## for the other team" + "once u do that rebuild the tester pack")
- make_tester_addon: the Buddyfight set and its packs DZ-TB01 / DZ-TB03 out; make_addon_engine SHOP_ROWS 78 / 79 out,
  vt40 (our collabnat.c, copied over theirs: nation 19 showcase {0} = not listed), TESTER_VERSION 1.8.11. buddyfight.c stays
  in the engine (inert without the cards). Text fixes / nation icon steps unchanged (collab nations; harmless).
- Engine 10.6.148+vt40 self test 0 failed. Add-on 823 cards (1110 - 287), zip 263.1 MB. Fighter Pack 1.1.4 unchanged
  (needs_addon 1.8.4). Merged zip = union (scratchpad merge_zips.py). install-addon.exe not rebuilt (addon_install unchanged).
- check_addon_build (scratch merge, scratchpad merge_addon_check.py): 3348 / 3348 cards, 6090 rows. Not run through a real install.

## 1.8.14 (2026-11-19, for DZ-BT12.1.6.1): G-LD01 + G-FC01 + G-BT03 (user: "check over all of these and install"; I: only)
- Sets (English release order, after G-TD05): G-LD01 (vintage_g_ld01 0.1.2, 15 cards), G-FC01 (vintage_g_fc01 0.1.4, 50),
  G-BT03 (vintage_g_bt03 0.1.2, 116). They stay in output/test_mods (NOT mods/: the loader builds presets from mods/, and
  build_mods --to-mods refuses while any VGDD2.exe runs): make_tester_addon.mod_dir() and check_name_parts.addon_part_text()
  fall back to output/test_mods. Their build_mods.py now declares only the name parts the rows use + the set's own new parts
  (the test builds declared every G part 404-473, so the add-on check matched "Rising" / "Infinite" against BT16/106 etc.).
- Packs: G-FC01 sort 1114 (extra 11NN, tab 10, rates BT09) and G-BT03 sort 1020 (tab 9); no mods/shared shop row, so their
  name / description are inline (PACK_TEXTS) and PACKS takes tile None. SHOP_ROWS + (80, G-FC01), (81, G-BT03). G-FC01 logo =
  B:\Cardfight Vanguard\Hd Cardfight logos\Legos\gfc01_logo.png (as G-BT02's), copied into sets/g_fc01*/pack.
- Deck: G-LD01 legend deck (50 + 4 G units, "G legend deck" text) = G_DECKS_AFTER_MT01, index 141 / recipe 172. TRAP (first
  install stopped after removing the old version): the author's modtool numbers recipe rows in DECK-LIST ORDER and demands
  index = 100 + row, so a deck numbered after MT01 must also be appended after MT01.
- Engine vt48 = ours 10.6.199 pieces: tleap.c (action 914 / filter 905, G-FC01/008) in OUR_FILES + hunks; condition 1076
  (gc1_live.c, G-FC01/009) and event 913 (gbt01.c, G-BT03/016) via the copied files + a dispatch hunk each. Self test vs
  vt47 on the same VGDD2.exe copy: both 1 failed = "deck filter: icon.tpc read from its pack" (the copy is outside a game
  folder); vt48 +10 ok (914 / 905 / 913 / 1076). Build log Tester Pack\logs\build_engine_vt48.log, selftest_vt48.log.
- check_name_parts KNOWN: ADDON G-BT03/067 Pharmacy Witch (ウィッチ, no 魔女) and G-FC01/005 Turbo (printed ビック), as G-BT01/065.
- Add-on 1196 cards (287.7 MB), RP Fighters 1.8.14 (113.1 MB, unchanged content). Install folder
  `Tester Pack\Install - DZ-BT12.1.6.1 + Tester Pack 1.8.14` = 1.8.13's copied + the two packs laid over (data/addon cards,
  packs, replace, engine, cpu, icons, nation_icons replaced). Script output/addon/install_i_1_8_14.ps1.
- INSTALLED 2026-11-19 on I:\Dear Days 2 Author only (sandbox USERPROFILE + --save-dir its SAVELOAD; switches all on + RP on),
  full build 1015 s. Status: 3721/3721 cards, 64/64 fighters, 7796/7796 package files, faces 4154/4154, recoloured effects
  10/12 (as 1.8.13), fingerprint 7484-C337 (install printed 0E75-4C5C before the CPU steps). dinput8.dll in the game = vt48.
  check_addon_build: 3721 / 3721 cards, 6710 rows. Real Saved Games\VGDD2: 364 files hashed before / after, identical (also
  after the first, stopped try). Backup output/addon/author_state_before_1_8_14. Logs Tester Pack\logs\*_1_8_14.log (+ _try1).
  NOT on H:\DD2 Tester pack (waits for the user's yes). Checked by the tools.
- **H:\DD2 Tester pack INSTALLED 2026-11-19** (user, asked in this session: "Yes, install to H:"; game closed) from the same
  install folder, real profile / save as 1.8.13, script output/addon/install_h_1_8_14.ps1, visible tab: rc 0, full build
  (181 new cards) 391 s. Status: 3721/3721 cards, 64/64 fighters, 7796/7796 files, faces 4154/4154, fingerprint 2B8F-FCA5,
  dinput8.dll = vt48. Real save: only SAVELOAD\SV_000.dat / .dat2 changed (the full build's "Collection: 3710 fan cards in
  save slot 0"; 1.8.13's in-place update left it alone). Backups: output/save_backups/20261119_before_H_1_8_14 (whole
  Saved Games\VGDD2 + the replaced game files) and the installer's H:\DD2 Tester pack\fanmod\backup\save.
