# Fan fighters in the normal package: EX fighters, Misaki, Reverse Kai, outfits, CPUs (Tristen)

Your package ships fighters 47-56. This puts the 46 EX / Reverse fighters of `chars/ex_fighters` (PR #9), Misaki Tokura 57
and Reverse Kai 61, their 13 second outfits (engine `skins.c`, PR #8) and four CPU decks into the **normal** build and
installer: `fanchars.py build`, `make_package.py` and `install.exe` take them like the other fan fighters. No new big
binaries: the sets are images + WAVs (LFS), everything else is built from your own unmodded game, as for the DD1 fighters.

## What changes

- **`fanpages.py` (new): `"source": "pages"`.** A set folder `chars/<group>/<key>/` = `fighter.json` + finished texture pages
  drawn on a retail fighter's layout (`layout_from`, Yuki 1). The layout's `.gtx` sheets come from your unmodded game and are
  renamed to the fighter's number (CHR129-style names past 99 rebuild the LCAL blocks); pages without a PNG are filled from
  `main.png`; voices are the set's staged WAVs. Port of my `make_custom_fighter.py`. Lip-sync rows use my fitted
  `lipsync_row` (2254 retail lines, mean error 1.45) and read 24-bit WAVs; yours (`fanchars.lipsync_row`) is untouched, so
  your DD1 fighters do not change. It could serve them too, if you like.
- **`fanchars.py`**: page sets join `load_specs` (numbers 47-99 / 110-199, `fan_number`); `char_paths` / `our_paths` know
  their extra pictures and the outfit files (remove takes them out); `updates()` / `export()` add the outfits; `export()`
  stores identical files once (EX and Reverse sets share voice folders) and puts the outfit list in `chars.json` ("skins");
  `write_engine_list(..., skins=)` also writes / deletes `vgdd2_skins.tsv`. Limits as real edits (they were run-time
  patches in my add-on): navigator menu 58 -> 256 rows, empty achievement rows before a fighter past a gap (58-60,
  100-109, ...), voice rows in 12 always-loaded groups (115, 105, 113, ...) and then new groups 116-127.
  `fanchars.py build` now writes each built file to the mod pack at once (`modtool.Spill`) instead of holding ~7 GB.
- **Hidden outfits**: `chars/outfits.json` lists the 13 Reverse sets worn as a second outfit (66/116, 67/110, 69/95, 70/111,
  73/97, 75/98, 76/114, 81/112, 82/117, 83/99, 65/151, 72/113, and Kai 49 / Reverse Kai 61). Those Reverse fighters stay
  fighters (CPU list, the outfit draws their pictures) but leave the navigator lists (`navigator: false`, and `skins.c`
  keeps them off the deck Fighter list).
- **Engine v10.6.128** (`engine/vgdd2_engine.c`, `navpic.c`, new `navlimit.c`, `voicegroups.c`): FAN_LAST 199 / FAN_MAX 160 /
  FAN_NUMBER_OK (100-109 are story characters), no menu-voice slot past 57, a missing fighter is drawn as character 1, the
  navigator lists hold 256 entries, sound groups 116-127 load at start, navigator pictures up to 199. These are the same
  hunks as my tester add-on engine (`make_addon_engine.fan_hunks`). Built + self test: **3189 ok, 0 failed**. Source only:
  please rebuild `dinput8.dll` with your package as usual. Renumber freely if 10.6.128 is taken.
- **`installer`** (`package/fanmod_install.py`): writes `vgdd2_skins.tsv` from the package's `chars.json`; remove deletes
  it with `vgdd2_fanchars.txt`. `make_package.py` ships `fanpages.py` (SOURCES + PyInstaller hidden import).
- **Navigator pictures** 57, 61, 63-151 in `icons/` + `icons.json`; `modtool.load_nav_pictures` / `atlas.add_nav_pictures`
  take 47-199. `navpics.py` keeps entries it does not make.
- **CPUs** (`packs/cpus/misaki.json`, `kai.json`, `reverse_kai.json`, `tristen_ai/`): Misaki 57 Normal 292 + Easy 173,
  Kai 49 Easy (deck 271), Reverse Kai 61 Normal 290, vintage, the same way as Ren (AI 0099 + my trained changes, AI
  9000 + my recipe; checked: your `cpus.py` builds each one and it equals my installed AI). `cpus.MAX_CHARACTER` 57 -> 199.
  **Misaki's Hard deck (Yggdrasil 296) is left out: it needs EB12 cards this repo does not have.** AI 9173 ends in 3 on
  purpose (easy Misaki gets no triggers, as in my game). Kai / Reverse Kai are two separate CPU rows here (my game links
  them as versions through `cpuversion.c`, which this engine does not have).
- `chars/ex_fighters/rv_kamui_katsuragi`: two face pages updated (my newer ones; PR #9 had the older).
- Left out: Link Joker Aichi 152 and the role-play fighters (Matt, Tristen, Hao, Harvey).

## Before you package (on your dev game)

1. Rebuild and install the engine (`engine\build.bat`, then as usual), it must be v10.6.128+.
2. `python -E fanchars.py build` (game closed): builds and installs all fan fighters, outfits and the CPU decks, writes
   `vgdd2_fanchars.txt` + `vgdd2_skins.tsv`. Your package refuses fighters that differ from the game's, so this comes first.
3. `python -E modtool.py build-icons` (navigator pictures), then `make_package.py` as usual.
4. Lobby tag: bump it (new fighters and tables; players without this package cannot match).

Size: the fan fighters' `chars.bin` grows by 6.9 GB raw (identical files stored once: 0.65 GB saved; 1.5 GB of it are the outfits).
xz-packed it should be close to my fighter pack with the same files, 375 MB.

## Proof (no game launched, nothing installed)

Built with this branch's own code against a read-only copy of the game archive in a scratch home:
- `fanchars.export()` of all 48 page sets + 13 outfits: **9957 files, every one byte-identical (sha256) to my tester
  add-on's fighter pack 1.1.2 / add-on 1.8.4**, lip-sync rows identical too (Kai 49's outfit, 122 more files, checked the
  same way set by set). `vgdd2_skins.tsv` = the pack's list, same order, minus the role-play fighters' `l` rows, plus
  `v 57 0 136-140`: Misaki's own lines for the engine's voice moments (my game lists those only for the EX sets).
- `fanchars.table_updates` with your 10 DD1 specs + the page sets + packs/cpus: no error; 45 navigators (58 page / DD1 fighters minus the 13
  outfit-only Reverse fighters), 47 empty achievement rows, every voice row in the game's always-loaded groups (115, 105, 113,
  110, 107, 103, 100, 97, 94, 91; the new groups 116-127 are not needed yet), CPU rows for 49 / 57 / 61 on the vintage list.
- Navigator picture sheet with all 58 pictures: 58 pictures (47-151), the fight menu sheet rebuilt.

## After a merge (note for me)

My tester add-on's `merged_chars` appends its own fighter pack to your `chars.json`; once your package carries these
fighters the same paths would come twice. The add-on is not changed in this PR; I will drop the pack from it then.

Fan contribution by Tristen.
