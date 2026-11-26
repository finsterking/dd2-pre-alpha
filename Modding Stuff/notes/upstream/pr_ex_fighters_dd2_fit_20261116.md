# EX fighters fit Dear Days 2: VS / fight face / cut-in pictures, full ZERO voices, unit ride lines, Christopher Lo + Takuto (Tristen)

Branch `ex-fighters-dd2-fit`, on top of PR #11 (voices at retail loudness): **please merge #11 first**. Engine v10.6.142
(v10.6.141 is PR #12's; renumber freely).

The EX / Reverse fighters of PR #9 / #10 now look and sound like DD2's own: same picture sizes and framing as the retail
fighters (original EX pixels only: cropped, scaled down, aligned; nothing generated, nothing scaled up), every line the
character has in Vanguard ZERO, and card-specific ride lines.

## What changes

- **`chars/ex_fighters`** (refreshed from my sets):
  - VS picture `art_src/vs.png` (the EX bust at 1:1, framed like the retail VS pictures), fighter list picture
    `art_src/portrait.png`, big cut-in `art_src/cutin.png` (pose capped at 1:1), new fight face pages (status face) for
    the whole head at the EX art's size, new cut-in / story pages, `preview.png`.
  - Voices: all ZERO lines per character (fill of the missing cues; files now `VO_000_*`, the old `VO_057_*` copies are
    gone: the build takes either name). Reverse sets' `voices/zero_outfit` updated.
  - **New fighters: Christopher Lo 120 (`zero_christopher_lo`) and Takuto Tatsunagi 153 (`zero_takuto_tatsunagi`)**, the
    normal versions of Reverse Christopher Lo 94 / Reverse Takuto 115.
  - `fighter.json`: `status_wide` / `status_slots`, `fight_lines` / `ace_lines` (below).
  - `art_src/pose.png` / `head_*.png`: the cut sources (not read by the build).
- **`chars/outfits.json`**: 3 more outfits: Christopher Lo 120 / 94, Takuto 153 / 115, Misaki Tokura 57 / Season 3 Misaki 96.
  So Reverse Christopher Lo, Reverse Takuto and Season 3 Misaki leave the navigator lists (worn as outfits).
- **`fanpages.py`**: `wide_status_gtx` (layout 1's fight face with a wide head box, every box packed again; `status_slots`
  move the eye / mouth / body rows for a shorter face) for `"status_wide"` sets; the VS picture from `art_src/vs.png` when a
  set has one; voice files up to the set's `fight_lines`; `spec_of` carries `fight_lines` / `ace_lines`.
- **`fanchars.py`: unit ("ace") ride lines.** A fighter can have fight lines 148+ (`fight_lines`, at most 199: menu keys
  start at 200): sound rows, lip-sync rows and paths follow it. `ace_lines` = [event kind 13 ride / 49 stride, card ids,
  lines] become `fight_cardlink.tbb` section 2 rows (UniqueVoice: character, kind, -1, 5 card ids, 4 voice ids; new in
  `TABLES`, rebuilt from the unmodded game like the others): ride that card, the fighter says the ZERO line naming it. Voice
  id = 0x0F000000 + (n - 47) * 0x100 + line - 1 (the engine's fight key less the 0x1000000 the game adds back, exe
  0x140114510). Fighters whose set has none get theirs from **`chars/ace_lines/`** (`ace_lines.json` + WAVs): your DD1 ports
  Chrono 47 / Aichi 48 / Kai 49 / Ren 50, Misaki 57 and Reverse Kai 61, leveled on their own so their 147 lines do not
  change. `export()` puts the extra files and lines in `chars.json` / `chars.bin`, so `export_updates` builds the same tables
  on players' machines.
- **Engine v10.6.142** (`engine/skins.c`, `engine/vgdd2_engine.c`):
  - fight line 141 = "First check!" on the 1st drive check of an attacker that drives 2+ (a `v` row in
    `vgdd2_skins.tsv` names it, as for 136-140; a single drive keeps "Drive check!");
  - the fight voice base getter (0x14016c050) reads slot 1 (character 1's base) for characters 58+ (cmovb at 0x14016c12a),
    so the card voice rows (these ride lines) and the premium ride / ability link cut-in voices of every fan fighter 58+
    played nothing: slot 1 of the call's own table now gets the fighter's key. New self test "fight voice base 72".
  - Built + self test: **3338 ok, 0 failed**. Source only: please rebuild `dinput8.dll` as usual.

Left out as before: Link Joker Aichi 152 and the role-play fighters (Matt, Tristen, Hao, Harvey).

## Before you package (on your dev game)

1. Rebuild + install the engine (v10.6.142+). Without it the ride lines of fighters 58+ stay silent (47-57 work anyway).
2. `python -E fanchars.py build` (game closed), `modtool.py build-icons`, then `make_package.py` as usual.
3. Lobby tag: bump it (tables and fighter files change).

## Proof (no game launched, nothing installed)

Built with this branch's own code (`fanpages.art_files` / `voice_files`, `fanchars.add_ace_lines`, `table_updates`) against
a read-only copy of the game archive in a scratch home, compared with my pipeline (`make_custom_fighter.py`, what my game
and the tester pack install) from the same archive:
- all 48 `chars/ex_fighters` fighters: **9037 files byte-identical (sha256), 7446 lip-sync rows identical**; the ride lines
  of 47-50 / 57 / 61 (151 files + lip rows) identical too.
- `fight_cardlink.tbb`: **396 ride rows for 38 fighters, the same multiset as my installed table** (mine has 41 more: the
  role-play fighter Tristen 59 and Link Joker Aichi 152, both left out here).
- `snddata_win.tbb`: every fan fighter's voice rows (60 fighters, 10561 rows) = my installed rows. All fit the game's
  always-loaded groups (85-115); no new group needed. Lip-sync table: 153 sections.

Size: about 3600 changed files, but **~440 MB of new LFS objects** (1396): most voice files are renames (`VO_057_*` ->
`VO_000_*`) of objects the repo already has.

Fan contribution by Tristen.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
