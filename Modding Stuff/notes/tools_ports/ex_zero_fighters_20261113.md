# Vanguard EX / ZERO characters as fighters 63-99 (2026-11-13)

Personal use only: EX and ZERO art never goes into the add-on or a shared package (addon_fighters.py refuses a set whose
fighter.json "source" is a dict, which only source_art.py writes).

## Tools (tools/mod_pipeline)
- `source_art.py ex N KEY` / `source_art.py zero "<ZERO Characters folder>" KEY` [--out DIR] [--number N] [--mod MOD] [--voice-dir DIR]:
  art_src + fighter.json + the four pages (slice_art_src.build) + preview.png.
  - EX: Ch_NN_pk.cmp layout from F:\eden\user\dump\01009B600B9AA000\romfs\App\Graphic2D\Adv\Ch on the extracted Ch_NN.png page.
    Sprite 1 = full body; sprites whose head part sits on sprite 2's head spot = expressions (duplicates on other bodies dropped).
    Picks by measurement: surprised (eyes wide + mouth open), shout (widest mouth), laugh (eyes shut + mouth open), closed (eyes
    shut, mouth closed; else laugh), angry (teeth). sad / smile = main. fighter.json "source_faces" {"smile": 4} overrides.
  - ZERO: Full body/skinbu<id>01.png + _mask.png alpha, Chibi thumbnail. One face. Art ends at the knees.
  - Both: eyes found from the eye whites; scaled so the eye midpoint is (1010, 285), 76 px apart (the other fighters' convention);
    masks from the eyes (EX mouth mask from where the heads differ); plate_crop for the CPU plate (eyes ~62 px apart, VS shift 100).
  - Examples: output/fighter_examples/katsumi_morikawa_ex, christopher_lo_zero (preview.png each).
- `make_custom_fighter.py`: CHAIN = dd2_rp_fighters (base fighters) -> ex_fighters (base dd2_rp_fighters). A chained mod's tables are a
  copy of its base's + its fighters, remade every run; several keys at once for one chained mod; numbers 47-99. Voices staged under
  another number (old slot-57 packages: VO_057_*) are taken by line.
- `make_cpu_plate.py --mod ex_fighters`: faces of fighters + rp + ex; sheet now 2048x2048 (5 columns x 14 = 70 faces).
- `build_ex_fighters.py [--no-install]`: FIGHTERS list (key, game, source, number, voices) -> everything -> quick_install --changed ex_fighters.
  **Re-run it after build_rp_fighters.py** (its tables start from rp's).
- build_presets.py: fighter_tables(on) = last of ex_fighters / dd2_rp_fighters / fighters that is on; all_selections honours each mod's
  "requires". quick_install.py: chain order check + one target per fighter mod switched off. Launcher (modloader/Launch-Set-Mods.ps1):
  ex_fighters group, default off, switching it on turns fighters + rp on, switching those off turns it off.

## Engine 10.6.146 (INSTALLED 2026-11-13 11:33: output/engines/engine_10_6_146, core 8bdef2aa, fighters 9012b53a)
- FAN_LAST 99 (100+ are story extras in common.mbb), FAN_MAX 64 (a dropped entry is logged).
- navlimit.c: navigator lists 100: ids[100] +0x8498, flags[100] +0x8628, object 0x8690; the ids memset (0x1401e21b8) now clears ids AND
  flags (the constructor's own flag clears cover only 58 bytes: flags 58-63 were uninitialised since 10.6.58).
- navpic.c: log flags per character (the 32-bit mask was undefined past 63); plates 63-99 = sprites 0xF8-0x11C.
- mods/ex_fighters/fanchars.txt read while set_mods.json has "ex_fighters": true (loop over dd2_rp_fighters, ex_fighters).
- Self test: fighters 0 failed, core 1 (the known "fan characters: all hooks installed").
- Voice room: always-loaded groups 113 (2 more after 63) and 110/107/103/100/97/94/91/88/85 (6 each) = ~56 fighters.
- Fighter 63 confirmed in game 2026-11-13 (with 62 as opponent). 64-99 untested, same code path.

## State
- mods/ex_fighters built with Katsumi Morikawa (EX 15) = 63, EX voices from sets/fighters/katsumi_morikawa/voices/DD2. INSTALLED 2026-11-13
  (set_mods.json ex_fighters true, quick_install --changed ex_fighters, live cache mix_601fcd2f99c92849); save backup
  output/backups/save_before_ex_fighters_20261113 (+ set_mods.json.before).
  USER CONFIRMED 2026-11-13: "all that works" (navigator, deck Fighter, fight HUD face + name; screenshot Katsumi vs Harvey 62,
  so fighters past 57 work in a fight too).
- Next after the user's in-game check of 63: the other new-to-DD2 EX characters (and ZERO-only ones) into FIGHTERS, 64+.

## ZERO voices + HD pictures (2026-11-13)
- ZERO audio: B:\Cardfight Vanguard\Cardfight Vanguard Zero\Vanguard ZERO Audio\Voices\<NNN Name>\Skin NNN\{1 Home,2 Fight,3 Other} lines\<cue>.ogg.
  Cues mean the same for every character (fv06000 attack VG, fv07000 drive check, fv09x00 triggers, sk10000 Stride, fv02001+ signature
  rides, fe win / lose, em final turn ...). Transcripts zero_101 / 102 / 112 in output/work/voice_text/text.json (transcribe_voices.py zero_NNN).
- tools/voices/apply_zero_vomap.py FOLDER OUT [--skin N]: DD2 line -> cue list by meaning (FIGHT / COM dicts); Christopher Lo 101 lines.
  build_ex_fighters.py voices "zero:<folder name>[:skin]" fills sets/fighters/KEY/voices/DD2 first.
- source_art.py png PICTURE KEY: one transparent picture (B:\Cardfight Vanguard\Hd Cardfight logos\Reverse Fighter Skins HD, 15 Reverse
  skins, 2048, cut at the hips): one face. Reverse Tetsu example output/fighter_examples/reverse_tetsu_png (his face is mid-shout).
- Not done: which ZERO skin folder holds each Reverse version's own lines (skin 001 is the default).

## Past 99: engine 10.6.148 (INSTALLED 2026-11-13 with all 78 fighters, unseen in game; save backup output/backups/save_before_ex_fighters_148_20261113: output/engines/engine_10_6_148, core 3bfdd038, fighters 4b9adc63)
- 10.6.147 was taken by another session (donor DZ-LBT02.3.1 merge, main-menu REPLAY row); ours is 10.6.148 on top of it.
- Fighter numbers 47-99 and 110-199 (FAN_NUMBER_OK; 100-109 and 200+ are story characters in common.mbb sec 1), FAN_MAX 160.
- navlimit.c: ids[256] +0x8498, flags[256] +0x8898, object 0x8998; both guards "cmp count, 0xFF ; jae" (was imm8 ; jge) = never full.
- voicegroups.c: 0x1400775c0 (always-loaded voice groups: 16 calls of 0x1403bdc40(&(0x2000000|g)), then 0x1403bd8f0 -> [0x140bff1d4])
  replaced by the same 16 + groups 116-127 (absent ones answer 0). Loaded-group slots: static array of 96 x 0x210008 at 0x140d198c8.
- Plate sprites 0xF2 + n - 57 (110 = 0x127, 199 = 0x180); plate sheet 4096x2048 (10 columns, 140 faces).
- Tools: make_custom_fighter fan_number() + appends voice groups 116+ when the always-loaded ones are full; make_mod.AssetStream writes a
  package one file at a time (ex_fighters ~120 MB per fighter); make_cpu_art.LazyPackage reads one lazily (make_cpu_plate chain lookups).
- build_ex_fighters.py FIGHTERS: 78 = Katsumi 63, EX 64-93, Reverse HD 94-99 + 110-117, ZERO-only 118-150; 6th field = fighter.json values
  set first (name, source_eyes checked by hand on grid crops for 37). Picking sheet: output/fighter_examples/batch/picking_sheet.png.

- Navigator order: build_ex_fighters.friends_last() puts dd2_rp_fighters' numbers last in fighters_note (the navigator pairs row i with achievement
  CPU-list row i for unlocks; checked that every row from 46 on is an empty standard row). The deck Fighter list goes by number (count only).
