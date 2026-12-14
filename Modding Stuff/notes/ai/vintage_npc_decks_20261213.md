# Vintage story NPCs: the user's real decks + AI (started 2026-12-13)

Brief: F:\MV\Morphy Vault\Dear Days 2\Vintage NPC training brief.md (who gets which deck; spare-deck pairs marked "proposed").
Work folder: output/vintage_npc_20261213/ (decks/*.txt = lists read from the photos, replay_decks.txt = exact lists from replays).

Facts found:
- Story NPCs load vintage recipes 130-146 (replay NPC decks match them 50/50). USER 2026-12-13: do NOT replace story decks;
  the real decks are EXTRA CPU FIGHT decks: story NPCs 742-755 (Yuki 742 ... Roh 755) in a free column (7-9) of the NPC's
  vintage row (130-146 sit in column 10 = Easy); Kenji 734, Kamui 735, Katsumi 736, Rekka 737, Ibuki 738, Aichi 739/740, Misaki 96 741.
  Route = addon_fighters.ADDON_EXTRA (fill_columns merges into the shipped row), own AI 6734-6755.
- .vgr header holds both full decks: exe_fightrand.read_vgr + flat_deck; ids carry a flag bit 0x80000000 (mask it).
- Reit and TRUE dai lists are exact from the replays; TRUE dai needs PR/0163 (32079, author pool only: VGSIM_POOL=author).
- User picks: Masaru = DUDLEY, blue flame -> Katsumi, Otowa gets Aqua Force TETRA BURST, blaster joker -> Aichi 48 (152 not in I:).
- Kenji = EX 72, Kamui = EX 65 (already fighters): "new NPC" = CPU rows + own AI via add_cpu_anime route (cpu_deck_ideas_20261118.md).
- Helpers: sheet.py CLAN [GRADE] = labelled face sheet from the game's faces (many BT13-BT16 / EB08 / PR faces missing in the cache).

Plan: confirm lists + pairs -> baseline vgsim (lists 844) per deck -> research pilots (replays user side, guides, videos) ->
rules (ride_grade, stand_rested, guard_fit ... screen, then deck rules) -> own AI per deck -> report -> ask "you or me?" to install.
