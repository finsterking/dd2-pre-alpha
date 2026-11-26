# Name parts failing in game (testers, 2026-11-10): cause, fix, and why vgsim missed it

Testers' report (BT16 decks): no Deletor check worked (Oksizz's ACT cost, Egotte / Gatario's +3000), Cynric got no power under
Thing Saver, Prominence Core was "not a Bluish Flame" and "missing the Liberator tag", Prominence Glare's AUTO never worked,
Alfred Exiv was 1000 short, Thing Saver's soul Legion attached and fell back to the soul. vgsim had passed every one.

## Cause: '"X" in its card name' is matched on the JAPANESE name
- The game's name compare (0x1401257e0 / 0x140119a80) reads a card's name from its Japanese name entry. A mod name part
  is an English needle (modloader/cache/runtime/name_parts.tsv), so on a mod card with a Japanese name the stock compare
  says no, and the engine (name_parts_en.c) then looks the needle up in **name_part_mod_jp.h** (English -> Japanese) and
  searches the Japanese name for that text.
- That table was last regenerated for BT15 (engine 10.6.72). Parts added since were never put in:
  **Seeker 404, Bluish Flame 405, Deletor 406, Duo 407, Beast Tamer 408, Super Dimensional Robo Daikaiser 409, Witch 410,
  Demon World Castle 411, Myth Guard 412, Metalborg 413, Perdition 414, Raizer 415, Я 273**, and the loader's own
  **Liberator 193, Eradicator 194, Jewel Knight 192**. Five entries had a wrong spelling (Blaster Dark Revenger,
  Blaster Blade Liberator, Mordred Phantom, Vowing, Vowing Sword Dragon, Lielua).
- 74 mod cards had no Japanese name at all (DingDongDB's English record has none: BT16/002 003 004 006 008 011 012 023 034 113,
  BT11/055, 53 FC02 promos): their "name_jp" was the English name.
- vgsim matched mod parts on the ENGLISH name ("mod cards have only an English name"), which is why it passed everything.

## Fix: engine 10.6.129 + vintage_bt11 0.1.19, vintage_bt16 0.1.13, vintage_fc02 0.3.14, INSTALLED 2026-11-10 (game closed, never started)
- `name_part_mod_jp.h`: the 16 parts added, the wrong spellings corrected; a part may have several Japanese spellings
  (Beast Tamer = 獣使い and ビーストテイマー, Witch = 魔女 and ウィッチ): name_parts_en.c tries every entry.
- `tools/mod_pipeline/fill_jp_names.py`: Japanese names from DingDongDB, else the Cardfight wiki card page ("kanji"), kept in
  `sets/_jp_names.json`; nine names the wiki lacks were written by hand (unverified spellings, only their name parts matter).
- `tools/mod_pipeline/check_name_parts.py` (new, reads the BUILT mods): every part our mods declare must be in the table, and
  every card whose English name holds a part must have a Japanese name with that part's Japanese text. `quick_install.py`
  now runs it and refuses to install on a finding. Allow-listed: DZ-BT12's four Gargrex cards (no Japanese name in the built
  mod; drop the allow-list when dzbt12 is next rebuilt).
- vgsim `carddb.py` (cache version 12): a mod card with a Japanese name matches a mod part only through the engine table, a
  retail part through its Japanese text; the installed mods' Japanese names come from mods/*/data/cards.json.

## Two more BT16 bugs from the same report
- **Royal Paladin / G3 / Seeker, Thing Saver Dragon / BT16/002** #1: the Legion step ran inside the OLD vanguard's ability,
  and action 441 attaches the mate to the ability's own unit, which is in the soul by then. The row now ends after the ride +
  shuffle; the Legion is hidden row #3 (event 1 "this unit placed on VC", a Thing Saver in the soul, 1007, Blaster Blade
  Seeker from the soul: 442 + 441), so it runs as the new vanguard's ability. APPROX: a normal ride of Thing Saver over
  Thing Saver with the mate in the soul Legions too.
- **Royal Paladin / G3 / Light Source Seeker, Alfred Exiv / BT16/001** #1: action 56 counts rear-guards, so the Legion mate
  was not counted. Hidden CONT row #4: Legion and a card named Blaster Blade Seeker on VC -> +1000.

## What the user's own log showed
Engine 10.6.128 loaded cleanly on 2026-11-09 21:5x (every hook installed, "shop: 21 extra pack(s)"), so the packs are in.
No Legion / fight lines were in that log: the testers' own vgdd2_engine.log would show the Thing Saver sequence.

## Result (2026-11-10)
Engine 10.6.129 (output/engines/engine_10_6_129, core d4831568, fighters 4465f686, self test 0 failed; source backup
output/backups/engine_src_before_10_6_129). check_name_parts: 0 findings on the built mods. BT16 0.1.13 in vgsim with the
new name rule: 279 / 279 rows, 22,200 fights, 0 crashes; Oksizz's ACT completed 800 times, Egotte's +3000 1,119, Thing
Saver's ride 123 and its hidden Legion row 83. BT16/L03's user face was patched in again after the rebuild.
24 other presets are stale. Nothing seen in game yet; the tester add-on must be rebuilt for testers to get any of this.

## 2026-11-10 later: "Raizer" never matched Phoenixraizer in THIS game -> engine 10.6.132 INSTALLED
- User (in game): Phoenixraizer Flame-wing BT17/037 on RC got no +3000 with Phoenixraizer Drill-wing BT17/017 as vanguard.
- The "Japanese name" rule above is true for the AUTHOR'S INSTALLER (the tester add-on): it writes Japanese names. This
  game's ModLoader registers mod cards with their English name only (modloader/cache/runtime/card_registry.bin holds
  "Phoenixraizer Drill-wing" and no Japanese name), card_name_of 0x140277030 (info+0x40) returns that, and both the stock
  compare and name_parts_en.c search it case sensitively: "Raizer" is not in "Phoenixraizer".
- Fix: name_part_mod_jp.h gets {"Raizer", "raizer"} (an entry is just another spelling to look for) and {"Lulu", "LuLu"}
  (EB07/015). 16 cards were affected: 15 of BT17 (Phoenixraizer x2, Shieldraizer, Energyraizer, Marineraizer x2, Wingraizer,
  Rapidraizer, Cannonraizer, Tankraizer, Carvingraizer, Reserveraizer, Meteoraizer ...) and BT13/063 Gattlingraizer.
- check_name_parts.py: new CASE rule (a part that is in the English name only in another case, while the Japanese name has
  it): 16 findings on the old header, 0 now. vgsim carddb.has_name_part: a mod part must match in BOTH installs (Japanese
  name through the table AND English name through the needle or a table spelling).
- Engine 10.6.132 (output/engines/engine_10_6_132, core fdb0cae9, fighters b5ff4dee; self test fighters 0 failed, core the known one),
  installed with quick_install --changed shared, pins OK. vgsim: 34 BT17 decks x 30 fights, 0 crashes, Flame-wing #0
  completed 38 times. Not seen in game.
- Open leads from that run (not looked at): Energyraizer BT17/038 #1 never met its condition in 343 triggers (needs Legion,
  1013), Tankraizer BT17/093 #0 never applied.
- The tester add-on was NOT rebuilt for this: the author's installer writes Japanese names, where ライザー matches.

## 2026-11-10 evening: a part inside another word matched in THIS game -> engine 10.6.134 BUILT, NOT INSTALLED
- Read from the files (no game look): the ModLoader install has English card names and English needles
  (`modloader/cache/runtime/name_parts.tsv`), so the stock contains-compare also says yes by accident:
  EB08/034 Starker Wind = "Stark" (238), BT14/044 Mystical Hermit = "Hermit" (257), D-PR/1234 Phantom Aria Demonic
  Lady, Flauros = "Phantom" (403), BT17/051 Witch Doctor of the Dead Sea + D-PR/1364 WitchingVibrato = "Witch" (410);
  through name_parts_en.c's English text for retail parts: EB07/025 Battle Sister, Maple = "Maple" (11), BT12/018 + S10
  Miracle Pop, Eva = "Eva" (25), D-PR/1283 / 1284 Verticalong Sorceress = "Vert" (135). The add-on install (Japanese
  names) never matched them.
- Fix: new `name_part_not.h` ({part, text that holds it without being it}) and `part_by_accident` / `name_part_fix` in
  name_parts_en.c: a "contains" match that came through English text (a mod part the stock compare found, or the hook's
  own upgrade) is taken back when the part is in the card's name ONLY inside the listed texts. Both hooks (candidate
  compare 0x1401257e0, trigger compare 0x140119a80). A retail card matched on its Japanese name is never touched.
  Shortcut (comment in the code): only the card's own name is tested, not a Legion mate's.
- The list is the single source: `check_name_parts.py` (NOT_THE_PART) and vgsim `carddb.by_accident` read the header.
  A new coincidence = one line in name_part_not.h + an engine build.
- Engine 10.6.134: `output/engines/engine_10_6_134` (core a166f970, fighters 83568cac; self test fighters 0 failed, core the
  known "fan characters" one; 5 new checks). NOT installed: needs the game closed, then
  `python -E tools/mod_pipeline/install_engines.py output/engines/engine_10_6_134 "..."` and `quick_install.py --changed shared`.
- Left alone: D-PR/1514 Card Labo Regular, Rarami counts as "Rarami" (13) in this game; the Japanese name is ららみ,
  not ララミ, so the add-on does not match it. Which is right is a ruling, not a spelling accident.
