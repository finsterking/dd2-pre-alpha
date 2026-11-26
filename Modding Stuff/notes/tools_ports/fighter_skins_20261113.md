# Fighter skins (outfits picked in the launcher), trial 2026-11-13

Trial scope: the ex_fighters fighters that also have a Reverse fighter. The normal fighter gets a second outfit = the Reverse art.
The separate Reverse fighters stay as they are. Voices are not part of a skin (each Reverse fighter uses the normal one's voices today;
Christopher 120 and 94 both use zero:117).

| Normal | Reverse | | Normal | Reverse |
|---|---|---|---|---|
| Tetsu 66 | 116 | | Shingo 76 | 114 |
| Asaka 67 | 110 | | Kourin 81 | 112 |
| Leon 69 | 95 | | Suiko 82 | 117 |
| Gouki 70 | 111 | | Rekka 83 | 99 |
| Miwa 73 | 97 | | Christopher 120 (ZERO) | 94 |
| Naoki 75 | 98 | | | |

Left out: Misaki 57 / 96 and Kai 49 / Reverse Kai 61 (their art is in mod `fighters`, not `ex_fighters`).

## How it works
- `tools/mod_pipeline/build_skins.py build`: for each pair, the 10 art files of the NORMAL number (make_custom_fighter.art_files:
  adv / status_face / cutin_face / cutin_chara pages, vs_char, chr_acce, chr_picture, chara_mini, intro, intro_up) as packages
  - `mods/skins/lib/NNN_default/` = those rows copied from mods/ex_fighters (byte-equal),
  - `mods/skins/lib/NNN_reverse/` = art_files() on `sets/fighters/rv_*` at number NNN (the rv sets' pages are named 57, so no re-slice),
  - `mods/skins/skins.json` = the launcher's list, `mods/ex_fighters/assets.lpkg.skins` = ex_fighters' index without those 110 rows
    (index only; the 9.5 GB payload keeps dead bytes). Takes about a minute. lib = 2.3 GB.
- `build_skins.py install` (game closed): backs up ex_fighters' index to output/backups/before_skins_*, fills `mods/skins/active/NNN`
  from modloader/skins.json (default where unset), swaps in the stripped index, runs `quick_install --changed ex_fighters`.
- `build_presets.py`: when ex_fighters is on, mounts every `mods/skins/active/*/assets.lpkg` (runtime.bin + runtime.json "mod": "skins").
  Stops if the index is stripped but active/ is empty. mods/skins has NO mod.json on purpose (groups() would make it a mod switch).
- `build_ex_fighters.py` runs `build_skins.py build` + `strip` after make_custom_fighter (a rebuild brings the art rows back);
  strip does nothing until installed. `make_cpu_plate.py` reads skinned numbers' vs_char from lib/*_default.
- Launcher `modloader/Launch-Set-Mods.ps1`: "S. Skins" (shown while ex_fighters is ON): pick a fighter to cycle its outfit; L / A
  apply = copy lib/NNN_<outfit> over active/NNN (payload first, index last, via .tmp; outfit.txt skips unchanged). Choices in
  modloader/skins.json. `-Skin 66=reverse,67=default` does the same without the menu. Only fighters with an active/ folder are copied.

## In-game switching (user 2026-11-13: "i wanna be able to it in game"; picked: pick-list button AND an Options entry; hide the
## separate Reverse fighters later, asked again first). Three phases, each checked in game by the user.
- Phase 1, engine v10.6.151 `skins.c` (BUILT output/engines/engine_10_6_151, core 294faa8e, fighters 6671e45e; self test fighters
  0 failed, core only the known "fan characters" line; INSTALLED 2026-11-13 ~15:20 with quick_install, live cache mix_601fcd2f99c92849 mounts mods/skins/reverse + runtime/skins.tsv 110 rows; USER CONFIRMED 2026-11-13: "works!"): path_hash 0x1403b03b0(path, &full, &stem) is hooked
  (callers: archive size 0x1403af4f0 / exists 0x1403af5d0 / open 0x1403af730; output layout checked in the exe oracle against
  make_mod.path_hash on 3 paths). A file of a skinned fighter whose outfit in modloader/skins.txt ("66 1") is not 0 gets the full
  hash of "skins/reverse/<path>" (same stem). mods/skins/reverse/assets.lpkg holds all 110 Reverse files at those paths (1.2 GB,
  byte-equal to lib/*_reverse); build_presets mounts it and copies mods/skins/skins.tsv to runtime/skins.tsv (rows: outfit,
  fighter, full, stem, outfit full). Engine reads both files once at start. Launcher S menu / -Skin now only writes skins.txt;
  active/ stays on Default (fallback, and the plate builder's source).
- Phase 2a, engine v10.6.153 (BUILT output/engines/engine_10_6_153, core 7f086eab, fighters 17cf7042; fighters 0 failed; carries
  the G-BT01 session's 10.6.152 gbt01.c): F6 on the navigator list (Fighter's Note > Avatar, menu::FightersNoteAvatar, update =
  vtable 0x1407b9488 slot 28 = 0x1401e0c80 wrapped) flips the highlighted skinned fighter, saves skins.txt, plays the decide SE.
  Cursor -> character as the game's state 1 does (+0x588 picks (+0x598 + +0x5a4) * +0x538 + +0x59c or the transposed form; ids
  +0x8498). Navigator voice 0x1402c8670 is silent past character 57, so no voice feedback. Pad button: not yet (needs a live
  read of a free button); what the navigator screen redraws after F6 is unknown until the user tries it.
- Phase 2 rest: the deck Fighter list; the navigator face is the shared plate sheet (stays Default), so
  the switch needs visible feedback there. Phase 3: Options entry (ask the user how it should look).
- Open question phase 1 answers: whether textures are cached by page name (alt package pages keep names like vs_char_66.dds).

## Checked offline (2026-11-13)
- art_files on ex_tetsu_shinjou at 66 = the installed rows, 10 of 10 byte-equal (so the Reverse outfits use the proven path).
- All 22 lib packages read back; defaults byte-equal to mods/ex_fighters; default and reverse hold the same 10 paths each.
- One preset built to scratch with active/066: runtime.bin and runtime.json list mods/skins/active/066/assets.lpkg (29 mounts).
- Launcher on a scratch copy of the tree: -Skin switch both ways, skip when unchanged, bad outfit refused, menu S / pick / B.
- Preview of Default vs Reverse (VS art + deck tile) for 66, 73, 120 looked right.

## Not done / limits
- INSTALLED 2026-11-13 14:07 (all 11 on Default, live cache mix_601fcd2f99c92849 mounts the 11 active packages; backup output/backups/before_skins_20261113_135746). Untested in game.
- 11 more mounted packages (~40 total): no cap found in the loader (it loops over the list), untested in game.
- CPU-list plate face + navigator picture are one shared sheet (make_cpu_plate.py): they keep the default outfit.
- No in-game picker yet; a skin is per fighter, so both players see the same outfit.
- Undo (game closed): rename mods/ex_fighters/assets.lpkg.full over assets.lpkg (strip() writes it each time, so it always matches
  the current payload; the output/backups copy matches only until the next build_ex_fighters run), delete mods/skins/active,
  quick_install --changed ex_fighters.
- install order: active/ -> quick_install -> strip, so a failed quick_install leaves ex_fighters whole.

## 2026-11-13 ~15:50: engine 10.6.153 INSTALLED (F6 on the navigator list), untested in game
- First quick_install after install_engines stopped at the name-part check: 20 mods/*/mod.json had their Japanese name parts
  garbled (UTF-8 read as Windows-1252; dzbt09 + vintage_bt10 twice). Cause: Launch-Set-Mods.ps1 Apply-Selection read mod.json
  with `Get-Content -Raw` (PowerShell 5.1 = ANSI for a file without BOM) and wrote it back; some tool had saved those files
  without a BOM. Fixed: `-Encoding UTF8` on that read; files repaired by reversing the garbling (backup
  output/backups/mod_json_mojibake_20261113_153230). Second quick_install: name part check 0 findings, pins OK, mod.json clean.

## Engine 10.6.154 (INSTALLED 2026-11-13 ~16:35, output/engines/engine_10_6_154, core edfc1284, fighters 2d84ca8c; fighters 0 failed; untested in game): navigator like the CPU version switch
- User 2026-11-13: "like how we have it for the fighter select screen: press the button, it shows the different skins"; picked
  the navigator list, buttons as the CPU version switch (F7, L1 previous, R1 next). F6 is gone.
- Instant picture: the navigator draw (vtable slot 31, 0x1401e01c0) draws every face (g_common_chara_res 0x14006a910) and the
  highlighted fighter's big picture (0x14027fe60) by ids[]; the wrapper swaps the ids of fighters in outfit 1 for their Reverse
  character (skins.tsv "a <fighter> 1 <character>", written by build_skins from PAIRS) during the draw only, then restores them,
  so the update (which saves the navigator) keeps 66. Unknown until seen: whether L1 / R1 also do something there in the game,
  and whether the name under the picture shows "Reverse ..." (it is drawn from the same id if it is drawn there).

## Engine 10.6.155 (INSTALLED 2026-11-13 ~16:50 with the 129-row navigator list, untested in game; output/engines/engine_10_6_155, core 390903a9, fighters 48466cb5; fighters 0 failed) + Reverse fighters hidden
- User tested 10.6.154: F7 did nothing on Leon 69 / Tetsu 66. Cause: the navigator update's switch (0x1401e0d3d) is on state - 1,
  so vgre's "case 1" (the grid, buttons 0x65 / 0x144) is state 2; 153 / 154 checked state 1. ("Tristen" on the right panel is the
  user's player name, not a bug.)
- build_skins.py hide (also in build_ex_fighters.py after friends_last): the 11 paired Reverse fighters' rows leave
  mods/ex_fighters fighters_note (140 -> 129 rows; backup output/backups/before_skins_hide_20261113_161405). 96 / 113 / 115 stay.
- Asked by the user, not built yet: an on-screen button under ACHIEVEMENT in Fighter's Note for the outfit switch.

## 10.6.155 test (user 2026-11-13): F7 still nothing; a fight start CRASHED (0xc0000005 at VGDD2.exe+0x3c6660)
- Wrong class: the live game has NO menu::FightersNoteAvatar object. Navigator Change is a page of menu::FightersNoteMenu
  (vtable 0x140835e98; update slot 28 0x1401e3780 -> 0x1401e6d90, draw slot 31 0x1401e2c10 -> grid 0x1401e4dc0). Its list is the
  navlimit "second list": vector count +0x4d40, data +0x4d48 (seen live: 129 ids, the hidden rows gone); page +0x4d28 (1 here);
  decide = save_set_navigator(data[scroll_list_selected(*(menu+0x4a90) + 0x320)]) at 0x1401e7077; faces 0x1402c5e50(.., .., data[i]);
  the check mark = save navigator == data[i]. scroll_list_selected 0x140194a40 is pure (no imports): callable from the engine.
- Deck screen Change Accessories > Fighter = menu::AccessoryCustom (vtable 0x140833290; update slot 28 0x1401c8150, draw slot 31
  0x1401c9d20 -> 0x1401c9ea0). Per kind an entry of 0x28 at +0x4390 + kind * 0x28 (+0xC a position, +0x18 data = int ids);
  current kind = +0x8fa8 (+1 when >= 2 and +0x4380 == 2, deck_accessory_pick 0x1401c95f0); faces 0x1402c5e50 at 0x1401caf8e from
  data[i]. Its list's cursor: not read yet (needs a live read).
- Crash: ui_chunk_load 0x1403c6600 walked past a UI file's chunks (mov esi,[rbx] at 0x1403c6660) during the fight load. All skin
  choices were 0 and the 11 active packages are byte-equal to lib defaults; deck Fighter was Tetsu 66 (EX fighters 64-150 had not
  been in a fight before). Open: which opponent; does Katsumi 63 crash the same way.
- User asks next: the outfit button on BOTH Navigator Change and the deck Fighter list; Reverse Kai as a Kai outfit; "a lot of
  them are broken" (pictures with the card / hand cut off?).

## Live reads 2026-11-13 + engine 10.6.156 (INSTALLED ~17:20 with patch_fighter_ui (160 rows) + skins rebuild, untested in game; output/engines/engine_10_6_156, core 212ebe83, fighters 8ee2e597; fighters 0 failed)
- NAVIGATOR CHANGE on Leon: FightersNoteMenu page +0x4d28 1, state +0x14c 2, scroll_list_selected(*(+0x4a90)+0x320) = 64 -> 69.
- CHANGE ACCESSORIES > Fighter on Tetsu: AccessoryCustom kind +0x8fa8 7, entry 7 (+0xC count 140, +0x18 records {id, index, id}
  12 bytes, ids 1..150 by number: friends 58-62 in the middle, Reverse 94-117 still listed), scroll_list_selected(*(+0x8578)+0x190)
  = 65 -> 66. Deck list order comes from the numbers, not fighters_note: reordering it (friends last, paired Reverse out) is an
  engine job on these records (asked by the user, not done).
- 10.6.156 skins.c: F7 / L1 / R1 on both screens (shared sk_button), draw wrappers alias the ids (FightersNoteMenu data[],
  AccessoryCustom record first int). FightersNoteAvatar hooks removed.
- CRASH cause found: make_custom_fighter.renamed made CHR<number> one byte longer for fighters 100+ (CHR129 vs CHR01): 4 UI files
  per fighter 110-150 grew (cutin_face gtx 1760 vs 1756), the fight's ui_chunk_load read past the end. Fix: chr_tag() keeps the
  layout's CHRnn for 100+ (the game finds parts by ANID_* names; exe strings), assert on equal length; checked 129 rebuilt = layout
  lengths. patch_fighter_ui.py appends the 41 fighters' fixed files to mods/ex_fighters and repoints its index (+ .full);
  build_skins.py build now makes the default outfit with art_files (120 default was copied from the broken rows).

## HAND-OVER 2026-11-13 ~17:30 (user: "start in a new chat"): read this section first
State: engine 10.6.156 INSTALLED (quick_install OK), game closed. modloader/skins.txt all 0.
Confirmed in game: launcher S. Skins -> skins.txt -> path-hash redirect shows the Reverse outfit ("works!", 10.6.151).
STILL FAILING (3rd report): F7 / L1 / R1 do nothing on NAVIGATOR CHANGE and on CHANGE ACCESSORIES > Fighter.
Evidence from mods/fighters/native/vgdd2_engine.log of that run: "engine v10.6.156 loaded", "F7 / L1 / R1 on NAVIGATOR CHANGE on,
on CHANGE ACCESSORIES > Fighter on" (both vtable slots wrapped), and NOT ONE "fighter skins: N -> outfit" line: sk_flip never ran,
and no GUARD fault. So one of: (1) the wrapped slot 28 is not what the game calls per frame for these screens (both classes also
have their own slot 20: FightersNoteMenu 0x1401e3770, AccessoryCustom 0x1401c8100; or the object is driven through a parent);
(2) sk_button never sees a press (GetForegroundWindow() != df_hwnd: df_hwnd is set only once deckfilter's overlay starts,
deckfilter.c:2405; cpuversion's F7 comes through replay.c's WM_KEYDOWN handler instead, line ~2109, and "return 1" there may eat
F7 when rp_menu_visible()); (3) sk_nav_character / sk_acc_character return -1 (state / page / kind check).
RULE (memory feedback-no-blind-build-loops): NO fourth blind build. First add one elog per frame-edge in sk_nav_update /
sk_acc_update (called? step? character?) in a build the user runs ONCE, or read live with the scratch readers (pattern:
scratchpad navwatch5.py: OpenProcess 0x0410, find the object by vtable, read fields), then fix.
Not yet tested by the user: fight with Jaime 129 after patch_fighter_ui (crash fix).
Queue (user's words): outfit button on BOTH screens; paired Reverse fighters OFF the Change Accessories list and friends
(58, 59, 60, 62) LAST there (that list = AccessoryCustom entry 7 records {id, index, id} in number order: reorder / drop in the
engine, the decide reads the record so real ids must stay); Reverse Kai 61 as an outfit of Kai 49 (both in mod fighters, DD1
layout); "a lot of them are broken" pictures (user has not said which: two screenshots showed a card cut off at the hand);
on-screen button under ACHIEVEMENT; Options entry. Next free engine number 10.6.157 (claims: shared notes folder
engine_version_claims.md). Other session (G-BT01, local_a3fe2979...) keeps vintage_g_bt01 in output/test_mods, never in mods/.

## Engine 10.6.157 (BUILT 2026-11-13 ~17:15, output/engines/engine_10_6_157, core c090de71, fighters a4fedb58; fighters 0 failed, core only the known line; INSTALLED 17:39 with quick_install --changed ex_fighters: pins OK, live cache mix_601fcd2f99c92849, runtime skins.tsv has the l rows; untested in game)
Why F7 never reached sk_flip in 10.6.156, found by reading (no fourth blind build; this build logs every press):
- Ruled out: slot 28 IS the per-frame update of both classes (state switch + browse code are in it; mainrow / onlinefps / fastfwd wrap slot 28 too);
  no fault lines; replay.c's WM_KEYDOWN cannot eat GetAsyncKeyState.
- Cause 1 (NAVIGATOR CHANGE): sk_button asked GetForegroundWindow() == df_hwnd, and df_hwnd stays NULL until the deck list or the
  CPU FIGHT overlay was drawn once (deckfilter.c df_frame). Fighter's Note opened before those = F7 dead. Now: foreground window's
  process id (as gunits.c gu_key_g).
- Cause 2 (CHANGE ACCESSORIES): the Fighter list is ENTRY 7, entry = kind + (kind >= 2 && +0x4380 == 2). skins.c wanted kind == 7,
  so on a screen with +0x4380 == 2 (Fighter = kind 6) nobody was found. (The live read of 2026-11-13 had kind 7, the other mode.)
  Now k == 7. Also new: the cursor must be on the items (+0x8658 == 1, the game's decide 0x1401c989f wants the same).
- Browse on that screen is state +0x118 == 1 (deck_accessory_pick); state 2 is the big preview, where the GAME uses L1 / R1 itself
  (0x14027f720 -> 0x1403a6930 moves the cursor): unknown until tested whether L1 / R1 there also flip the outfit (F7 is safe).
- Log lines (vgdd2_engine.log): "fighter skins: Fighter's Note update reached" / "CHANGE ACCESSORIES update reached" (once each),
  "fighter skins: button N on ..., page / state / kind / mode / focus, fighter N" per press, then sk_flip's "N -> outfit N".
Deck Fighter list (queue item, same build): filled in AccessoryCustom init slot 13 0x1401c7c20: per kind, every number 0..count-1
that passes the unlock check 0x1401c8ef0 becomes {character, running index, sort key (kind 7: the character)}, then qsort
(cmp 0x1401c95e0: key, then first int). Draw, decide (0x1401c98e9 -> deck_set_fighter(first int)) and 0x1401cb380 / 0x1401cb890
read only the first int by place; the list widget's size comes from the count when the page opens.
- Hidden: acc_unlock_hook answers 0 for kind 7 + sk_hidden(character) = any skins.tsv alias target (94 95 97 98 99 110 111 112
  114 116 117). A deck that already has one as Fighter keeps it (no check mark on the list).
- Friends last: skins.tsv rows "l <character>" (build_skins.build from dd2_rp_fighters characters.json: 58 59 60 62; added by hand
  to mods/skins/skins.tsv too); the init wrapper moves their records behind the rest, order kept. Only while skins.tsv is mounted
  (ex_fighters on).

## 10.6.157 test (user 2026-11-13 ~17:50): F7 WORKS; slow black screen at start; 100+ fighters' fight faces wrong
- F7 confirmed by the user and by the log (CHANGE ACCESSORIES: kind 7 mode 1 focus 1 state 1; 66 / 67 / 69 / 70 flipped).
  skins.txt after the test: 73 75 76 81 82 83 120 on outfit 1. Deck Fighter list order / hidden Reverse: user has not said.
- Black screen: the game was started twice (17:41:56 and 17:42:43, two VGDD2.exe at once); freeze log "still no frame after
  99 s" then "frames again after 58.2 s (a long wait, not a hang)": main thread in the package file reads at start (20 s on
  other days), slower right after quick_install rewrote the caches and with two copies loading. Not a hang, no fault.
- Jaime 129 fight: NO crash (the 100+ crash fix holds), but Jaime's status face is blank and a face shows at the opponent
  (Yuki Ichidoji). Cause: the game asks for "ANID_FIGHT_STATUS_FACE_CHR%02d_..." / "ANID_FIGHT_CUTIN_FACE_CHR%02d_..." with the
  fighter number (exe 0x14006c1d0), so CHR129; chr_tag() had kept the layout's CHR01 for 100+, so the names were not found and
  all 41 fighters 100+ shared the page names status_face_CHR01_8888 / CHR01_8888 / cutinchr_CHR01_8888.
- Fix in make_custom_fighter (NOT applied to the mod yet, needs the user's OK + game closed): chr_tag() = CHR<number> again;
  renamed_gtx() renames properly: GFUV page names are fixed 0x24 fields, every other CHR name is in the LCAL blocks after GFAN /
  GTMA (magic, size, "0.01", count, count + 1 ints, names), rebuilt by renamed_lcal with new offsets and size; the tail blocks
  are walked by size. Below 100 = byte-equal to the old replace. Check: tools/mod_pipeline/check_fighter_gtx.py (all ok:
  status 5860 -> 5872, cface 1756 -> 1756, cchara 12772 -> 12780).
- To apply: patch_fighter_ui.py (appends the 41 fighters' 4 files, backs the index up), build_skins.py build (120's outfits),
  quick_install.py --changed ex_fighters.
- Heads-up: build_ex_fighters.FIGHTERS source paths point at "B:\...\Vanguard ZERO Textures\Characters\NNN Name"; the user
  reorganised ZERO into "B:\...\Vanguard ZERO\Characters\NNN Name\{Skins,Voices,Birthday}" on 2026-11-13: source_art will need
  the new paths before the next full build_ex_fighters run (patch_fighter_ui / build_skins read sets/fighters, not B:).
- User also said: "people are missing some of their skins" (not yet clear which: ask) and "kai is still separate" (queue item:
  Reverse Kai 61 as an outfit of Kai 49, mod fighters). ZERO voices for the fan fighters: wanted next.

## Missing Reverse outfits (user 2026-11-13, pasted the anime's list of Reversed fighters, named Kamui first)
- Reverse art we have (B:\...\Hd Cardfight logos\Reverse Fighter Skins HD, 15 pictures): the 11 pairs + Kai (kai_reverse, fighter 61),
  Misaki season 3 (96), Koutei = Kenji Mitsusada (113; normal Kenji = ex 72: can be paired like the 11), Takuto (115).
- On the user's list with NO picture in that folder: Kamui (ex 65), Maki Nagashiro (ex 79), Yuri Usui, Lee Shenlon, the Chen
  sisters (zero_gillian_chen / zero_sharlene_chen exist), Jun Mutsuki.
- ZERO folder (new layout, Characters\NNN Name\Skins\Skin NNN\{Bust-up, Full body, Win / Lose pose, Icons and faces, Voices}):
  Reverse skins with their own voice lines seem to be there for Kai (Skin 006 / 007), Kamui (Skin 005: red eyes, seen; Bust-up
  only 512 px), Ren (004), Tetsu (003), Christopher (004), Rekka (005), Miwa (007), Kourin (007), Suiko (004), Shingo (002),
  "Other unnamed\118" (002 / 003). Guessed from voice-line file names, only Kamui's picture was looked at.
- Asked the user: ZERO skin as the source for the missing ones, or HD pictures like the rest. Not built.

## ZERO Reverse skins, looked at (2026-11-13; user: "look in the zero folder, kamui is 006")
Contact sheets of every ZERO skin's Bust-up: Modding Stuff/output/zero_skin_sheets/zero_skins_NN.png (tools/zero_skin_sheets.py OUTDIR).
Reverse skin = red marks under the eyes. Full body / Win / Lose pose are 1024 px, Bust-up 512 px; each skin has its own Voices.
| ZERO character | Reverse skin | our fighter | HD picture too |
|---|---|---|---|
| 102 Toshiki Kai | 007 (006 same pose without marks) | Kai 49 (mod fighters) | yes |
| 104 Kamui Katsuragi | 006 (user) | ex 65 | NO: ZERO is the only source |
| 111 Kenji Mitsusada | 004 | ex 72 (Reverse Koutei 113) | yes |
| 113 Tetsu Shinjou | 004 | 66 | yes |
| 114 Asaka Narumi | 004 | 67 | yes |
| 119 Rekka Tatsunagi | 005 (004 same pose: check full size) | 83 | yes |
| 202 Taishi Miwa | 007 | 73 | yes |
| 203 Kourin Tatsunagi | 007 | 81 | yes |
| 204 Suiko Tatsunagi | 005 | 82 | yes |
| 215 Shingo Komoi | 002 | 76 | yes |
| Other unnamed\109 (Gouki) | 003 | 70 | yes |
| Other unnamed\118 (Takuto) | 003 (Link Joker mark) | Reverse Takuto 115 | yes |
| 117 Christopher Lo | 004 has Reverse VOICES only, no picture | 120 | yes |
| 116 Leon (002 dark coat?), 214 Naoki (002?) | not sure at thumbnail size | 69 / 75 | yes |
None found in ZERO: Ren, the Chen sisters (209 / 210 / 211), Yuri Usui (Other unnamed\115, two normal skins), Maki, Jun, Lee.

## More outfits prepared (2026-11-13 evening; NOTHING applied to mods/ yet, waits for the user's OK)
- User: Kamui's Reverse = ZERO skin 006; "also add aichi skin 009 that is his link joker version".
- tools/mod_pipeline/zero_skin_set.py CHARACTER SKIN KEY NAME [MASK_SKIN]: a ZERO skin (Full body.png + Full body mask.png, largest
  mask piece only) -> sets/fighters/KEY through source_art's png route. Eye detection fails on these 1024 px pictures
  (scale 0.2 / 0.38 = tiny figure): set fighter.json "source_eyes" by hand, then rerun (scale ~1.0).
  - sets/fighters/rv_kamui_katsuragi: "104 Kamui Katsuragi" 6, mask from skin 5 (006 has no full-body mask, same pose),
    source_eyes [[440,378],[513,352]]. Preview looked right.
  - sets/fighters/lj_aichi_sendou: "101 Aichi Sendou" 9, source_eyes [[548,356],[622,370]]. Preview looked right.
- build_skins.INGAME = in-game-only outfits (no lib / active / strip; rows + skins/reverse files only; alias row only when the
  Reverse set has a fighter number): Kamui 65 <- rv_kamui_katsuragi (no alias: the list face changes only when the list is
  reopened), Kenji 72 <- rv_koutei (alias 113: flips at once, 113 leaves the deck list via sk_hidden and the navigator via hide()).
- NOT yet possible without an engine change: Kai 49 <- kai_reverse (61) and Aichi 48 <- lj_aichi_sendou. Both are DD1 ports in
  mod fighters: their 6 art paths are the same (adv, status, cface, cchara, vs, acce: checked in the index), so the redirect
  would work, but the engine draws them with their own DD1 layout line (characters.json "layout": scale_b240 0.9 ..., offsets),
  while the outfit files use layout 1: portraits / cut-ins would sit wrong. Needs: while the outfit is on, the layout line of a
  layout-1 character (the alias 61 for Kai; Aichi has no alias character: make LJ Aichi a hidden fighter or add a "layout" row
  to skins.tsv). Next engine number 10.6.158.
- To apply (game closed): patch_fighter_ui.py; build_skins.py build; build_skins.py hide; quick_install.py --changed ex_fighters.

## ZERO face art in use (user 2026-11-13: "we have all their face art, why are you not using it?")
- Each ZERO skin's "Icons and faces": <id>_00 = the head without a face (about 200 x 270), _01 / _07-_12 = seven 128 px faces
  (neutral, smirk, happy, troubled, gritted, shout, eyes closed), _90 / _91 = head / face masks. The masks are WHITE pictures
  whose ALPHA is the shape. Some skins have only _00 / _01 (Leon 004, Naoki 005).
- The head is drawn front-on, not in the full-body pose, so it cannot be blended into the figure. zero_skin_set.head_art builds
  art_src/head_main.png + head_face_<name>.png (face placed by matching the face mask to the head mask's hole, eyes found from
  faces 01 vs 12, drawn so the eyes sit at EYE_AT / EYE_GAP: x1.44) and fighter.json "head_art"; slice_art_src builds the pages
  named there (status_face_CHR57_8888 = the fight's status face, CHR57_8888 = the cut-in face) from that head. The story figure,
  cut-in body, VS and tile keep the full-body picture's one face.
- DD2 expression <- ZERO face: main 01, smile 07, laugh / blink / closed 12, sad / surprised 09, angry 10, shout 11.
- Done for rv_kamui_katsuragi and lj_aichi_sendou (previews: 9 status faces with real expressions). Not done: the existing ZERO
  fighters (source_art "zero" route, one face) and the 11 Reverse outfits made from HD pictures; they could get the same head
  from their ZERO skin (table above) in a batch. Untested in game: how a head without shoulders sits in the status circle.

## APPLIED 2026-11-13 18:35-18:50 (user OK "Yes, apply"; untested in game)
- patch_fighter_ui.py: 160 index rows (40 fighters 100+ x 4 UI files) now point at the rebuilt files with CHR<number> names
  (backup output/backups/before_patch_fighter_ui_20261113_1835*); build_skins.py build: 130 files in mods/skins/reverse (13 outfits:
  the 11 + Kamui 65 + Kenji 72); hide: 113 off the navigator list; quick_install --changed ex_fighters: name parts 0 findings,
  pins OK, live cache mix_601fcd2f99c92849, runtime skins.tsv 146 lines (a 72 1 113 added). Engine still 10.6.157.
- To test: Jaime 129 fight faces; F7 on Kamui (list face changes after reopening the list) and Kenji; status face expressions of
  Reverse Kamui in a fight.
## Outfit voices (user 2026-11-13: "make sure all their voices are in too"), code written, NOT built / installed
- tools/voices/apply_zero_vomap.py now reads the regrouped ZERO folder (Characters/<name>/Skins/Skin NNN/Voices/**/<cue> - <text>.ogg;
  the old "Vanguard ZERO Audio/Voices" is gone, so build_ex_fighters' "zero:" voices were broken until this) and has own_only.
- build_skins.OUTFIT_VOICES: Reverse set -> (ZERO character, skin): the skin's own lines (about 100 DD2 lines each) go to
  skins/reverse/sound/vo/... with a skins.tsv row each, so the path redirect plays them while the outfit is on; other lines stay
  the fighter's. Rows: about 1230 of the engine's 2048 (SK_MAX_ROWS; raise it in 10.6.158 before Kai / Aichi are added).
- CAREFUL: a skin's VOICE folder number is not always its PICTURE number. Suiko: Reverse picture = Skin 005, Reverse voice lines
  = Skin 004 (005's voice says "Trick or treat", the costume that is picture 004). Check each pair by the line texts before building.

## User test 2026-11-13 ~19:00: "kenji works, kamui don't"
- Log: F7 on Kamui DID flip (65 -> outfit 1 / 0, eight presses), Kenji 72 flipped too. Kamui only LOOKS dead: no alias character,
  so the navigator / deck list keeps the face it loaded (as predicted). Kenji has alias 113.
- An outfit without its own fighter number is not acceptable to the user. Ways out: (a) make Reverse Kamui / LJ Aichi real hidden
  fighters like 94-117 (then alias + layout line come for free) = a full build_ex_fighters run, which is BLOCKED: FIGHTERS' 40
  "zero" source paths point at "Vanguard ZERO Textures\Characters\..." (gone since the user's regroup; source_art.zero_source
  reads Full body\skinbu*.png there); (b) engine: reload the list's face texture of that id after a flip (g_common_chara_res
  0x140bff150, not reverse-engineered).
- Reverse VOICE skins, checked by greeting / win lines (2026-11-13): Kamui 006, Kenji 004, Tetsu 004, Asaka 004, Christopher 004,
  Rekka 005, Miwa 007, Kourin 007, Suiko 004 (picture 005), Shingo 002, Gouki (Other unnamed\109) 003, Leon 002, Naoki 002;
  for later: Kai 007, Link Joker Aichi 009. All 13 are in build_skins.OUTFIT_VOICES. Still not built or installed.

## Hidden fighters (user 2026-11-13 ~19:10: "hidden fighters"); full build STARTED ~19:15, result below when known
- build_ex_fighters.py: a set that is already built (fighter.json number + mod ex_fighters, main.png) is KEPT, not made again
  from its source (the 40 "zero" source paths point at the old ZERO Textures folder, gone); `--resource` forces the old way and
  would need those paths + source_art.zero_source moved to the new layout first. All 78 old sets pass the check.
- New FIGHTERS rows, game "set" (made by zero_skin_set.py): rv_kamui_katsuragi 151 (voices zero:104 Kamui Katsuragi:006) and
  lj_aichi_sendou 152 (zero:101 Aichi Sendou:009). Fan fighters 94 -> 96 (engine FAN_MAX 160; voice groups hold about 128).
- With a number, build_skins writes "a 65 1 151" (Kamui flips at once), hide() takes 151 off the navigator and the engine off the
  deck list. Link Joker Aichi 152 stays a visible fighter until Aichi 48's outfit exists (engine 10.6.158: layout line).
- The same run builds the outfit voices (OUTFIT_VOICES, 13 outfits) into mods/skins/reverse.
- Backup of mods/ex_fighters (14 GB) + skins.tsv/json: output/backups/before_hidden_fighters_20261113_19*.
- Build result 19:06-19:19: 80 fighters packed (151 Reverse Kamui, 152 Link Joker Aichi), hide: 13 Reverse off the navigator
  (151 too), outfit voices 100 lines x 13, mods/skins/reverse 1430 files (engine cap 2048 rows). quick_install STOPPED at the
  name-part check: 2 findings in output/test_mods/vintage_g_fc01 (another chat's test set, G-FC01/005 + /038, written 19:18).
  Fix: check_name_parts.py --installed (mods/* only), used by quick_install; the plain check still reports test sets.
  quick_install rerun started 19:21.
- quick_install rerun OK 19:33: no dangling reference, name parts 0 findings, pins OK, live cache mix_601fcd2f99c92849, loader
  rebuilt; runtime skins.tsv 1430 file rows + "a 65 1 151". INSTALLED, untested in game. Engine still 10.6.157.
- To test: F7 on Kamui flips at once; Reverse voices in a fight with an outfit on; Jaime 129 faces; Link Joker Aichi 152 as a
  fighter (navigator / deck Fighter); status-face expressions of Reverse Kamui / LJ Aichi.

## "Cut off parts" on the story / navigator picture (user 2026-11-13 ~19:40, screenshot of Link Joker Aichi: raised hand ends at a straight edge)
= the "a lot of them are broken" item of the queue. Cause: layout 1's story sheet (ui/adv/ch/01) draws the figure only inside its
boxes: head box 77 (864,145 180x171), strips 76 / 78 (75 and 59 wide), eye box (864,316 180x97), mouth (907,413 70x34), strips
79/80/85/86, and from y 447 one of six body boxes 81-84/87/88 (about 700x781, x 557..1319). Above y 447 only x 789..1103 is
drawn: a raised hand, a card beside the head, tall or wide hair are lost; below, arms wider than the body box.
tools/mod_pipeline/check_story_cut.py lists sets whose art leaves the body span sideways (7 sets); the head-height cut is not
in that count.
- Fix written (NOT applied to any mod): slice_fighter_pages.wide_story_gtx: same box numbers, eye / mouth boxes untouched; 76 ->
  (104,0 760x447), 78 -> (1044,0 760x447), 77 -> (864,0 180x316), all six bodies -> (104,447 1700x781) sharing one picture in
  the page's empty band (x 656+, y 784-1571; part records are {page, box, x, y, w, h}, rects 4 x uint16 at GFUV+52+8*box).
  Opt-in per set: fighter.json "story_wide": true (not with pose pictures: hao, harvey, matt, tristen, kai_reverse, misaki_tokura,
  toshiki_kai, kouji_ibuki_neon_messiah have them). slice_art_src (only_story option), source_art preview and
  make_custom_fighter.art_files use it. Offline composition of lj_aichi_sendou (sprite 79 + eyes + mouth): whole hand and card.
- Unknown until seen in game: whether the game draws parts this much bigger than retail's (sprite header keeps its two shorts
  952, 686). So: trial on ONE fighter first: `patch_fighter_ui.py 152` (now takes numbers) + quick_install, then all sets.
- TRIAL INSTALLED 20:08-20:21 (user OK "Yes, try on Aichi"): patch_fighter_ui.py 152 (4 files, wide story sheet for Link Joker
  Aichi only, set lj_aichi_sendou "story_wide": true) + quick_install OK (name parts 0, pins OK). Untested in game. If the picture
  is whole and nothing else breaks: set "story_wide" on every one-pose set, slice_art_src.build(key, only_story=True) each,
  then build_ex_fighters.py.
- USER CONFIRMED 2026-11-13 ~20:30 (screenshot): Link Joker Aichi's hand and card are whole with the wide story sheet, face in
  place ("way better"). Roll-out started: tools/mod_pipeline/widen_story_sets.py (story_wide + story page re-cut for the 80 sets
  of build_ex_fighters.FIGHTERS; sets only), then build_ex_fighters.py with the game closed.
- widen_story_sets.py finished 20:27: all 80 sets have "story_wide" and a re-cut story page (sets only). The mod still has the
  old pages except 152. Next: build_ex_fighters.py (game closed, user's OK asked, not given yet); it also rewrites the ZERO
  voices with the 13 new lines (notes/tools_ports/zero_voice_lines_20261113.md).
- INSTALLED 2026-11-13 20:45-21:31 (user: "its closed"): build_ex_fighters.py, 80 fighters with the wide story sheet, ZERO voices
  rewritten (114 lines per fighter, was 101), outfits 1518 files in mods/skins/reverse (engine cap 2048), quick_install OK
  (name parts 0, pins OK, live cache mix_601fcd2f99c92849). Untested in game. Engine still 10.6.157.

## STATE AT SHUTDOWN 2026-11-13 ~21:45 (user: "i will think about it and return in the morning")
- Installed and waiting for the user's test: engine 10.6.157; 80 ex_fighters with the wide story sheet; 13 outfits with Reverse
  voices; hidden fighter Reverse Kamui 151; Link Joker Aichi 152 (visible); face fix for fighters 100+; 114 ZERO lines per
  ZERO-voiced fighter. Unconfirmed by the user: Jaime 129 faces, Kamui flipping at once, Reverse voices, deck Fighter list order.
- Open question to the user: start the next engine build (Kai 49 / Aichi 48 outfits via the outfit character's layout line,
  SK_MAX_ROWS up from 2048 (1518 used), new voice events) or test first.
- Engine number: the G sets chat claimed 10.6.158; this work takes 10.6.160 (user 2026-11-14: the source is already 10.6.159).

## Engine 10.6.160 (BUILT 2026-11-14, output/engines/engine_10_6_160, core 56356248, fighters 49efcbfc; fighters 0 failed, core only the known "fan characters" line; NOT installed)
- Kai 49 / Aichi 48 outfits: build_skins.CROSS = (49, Toshiki Kai, kai_reverse), (48, Aichi Sendou, lj_aichi_sendou): in-game
  outfits like INGAME, art_files of the outfit set at 49 / 48 (layout 1 sheets) -> skins/reverse/<path> + "a 49 1 61", "a 48 1 152".
  The ports are drawn with their own DD1 layout line; engine skins.c sk_dressed() + vgdd2_engine.c fan_char_drawn(): the fan
  cut-in scale / offset / portrait offset mid hooks (fan_float_slot, fan_pair_slot, fan_oaf_cb) use the OUTFIT character's line
  while the outfit is on (61 "61 1" / 152). Portrait paths, voice keys and the deck unlock stay on the real id (the redirect rows
  match 49's paths). mods/fighters has no chr_picture / chara_mini / intro files for 48 / 49: the redirect runs on the path hash, so
  the outfit's copies are found anyway (build prints them as "outfit only").
- Outfit voices: Kai 49 = ZERO "102 Toshiki Kai" skin 007 ("I acquired a new power"), Aichi 48 = "101 Aichi Sendou" skin 009
  ("With the power of the Dark Invincible"). Their other lines stay the DD1 ones.
- Hidden (user 2026-11-14: "Yes, hide 61"): Reverse Kai 61 and Link Joker Aichi 152: deck Fighter list by the engine (alias rows),
  navigator list by build_skins.hide() (ex_fighters' note, the one in use, holds 61 too; mod fighters' own note keeps him, so with
  ex_fighters off, when there are no outfits, Reverse Kai is still a fighter).
- SK_MAX_ROWS / ENGINE_ROWS 2048 -> 4096.
- New voice moments (notes/tools_ports/zero_voice_lines_20261113.md): skins.c sk_say(side, file line) calls the game's
  fight_say 0x14016c400(side, index = line - 1, alt 1). Lines: 136 Legion (legion.c legion_fire, after events 483 / 908), 138 Soul
  Charge (hook on 0x140300a30, the maker of FightActSoulCharge: (parent, side, effect record, count), once per act, count > 0),
  139 / 140 = the game's drive check line (index 59 / 60, trigger_check_update 0x1400cbb66) replaced on the 2nd / 3rd check of a
  battle (drive_checks_done battle +0xC48 is counted in drive_step state 2, before state 3 speaks; read from the code, not seen live).
  Only for a fan fighter that HAS the line: skins.tsv "v <fighter> <outfit> <file line>" rows (build_skins.voice_rows(): sets with a
  real VO_*_FIGHT_136-147 file; outfit lines from OUTFIT_VOICES). Without one: Legion / Soul Charge silent, drive check the game's.
  Game characters 1-46 never get our lines: sk_say looks the speaker up first (fighter_of + 0x140133da0, as fight_say does), since
  fight_say stores side / line for the mouth timing before the voice hook runs. The self test never calls the real fight_say. apply_zero_vomap FIGHT 136 sk07000, 138 sk02000, 139 fv07200, 140 fv07300 (every ZERO
  character has all four in skin 001). Presentation only: no vgsim mirror needed.
- To install (game closed, user OK): build_ex_fighters.py --no-install (rewrites the 36 ZERO voice sets with the new lines,
  hide, build_skins build; ~45 min), install_engines.py engine_10_6_160, quick_install.py --changed ex_fighters.
- To test: F7 on Kai / Aichi (portrait, cut-ins sit right), 61 / 152 gone from both lists, Legion / Soul Charge / 2nd + 3rd check
  lines with a ZERO-voiced fighter (log: "fighter voices: player N, line L").
- 2026-11-14 (user OK "Yes, install now"): build_ex_fighters.py --no-install OK (log output/build_ex_fighters_20261114_160.log):
  15 Reverse fighters hidden incl. 61 / 152, outfits 49 (Kai 007) / 48 (Aichi 009), 1808 files in mods/skins/reverse (engine cap
  4096). Found after it: EX sets stage ALL lines 1-147, 136+ as all-zero placeholders (4844 bytes, peak 0), so build_skins.silent()
  now keeps them out of the "v" rows (34 ZERO fighters x 136/138/139/140 + 60 outfit rows); skins.tsv's v rows patched in place.
  install_engines.py engine_10_6_160 (core 56356248, fighters 49efcbfc), then quick_install.py --changed ex_fighters
  (log output/quick_install_20261114_160.log). Untested in game.
- 2026-11-14 ~08:40: quick_install STOPPED at the name-part check (nothing installed by it): the Buddyfight test-mod chat
  (local_a25bf61c) added parts Drum 600 / Gao 602 / Kiri 625 to name_part_mod_jp.h at 08:32, after this engine was built (08:12);
  they clash with installed BT13/073, BT13/002 + S02, BT16/117, BT16/112. Engine 10.6.160 IS installed, the loader is NOT rebuilt:
  the game loads NO mods until `quick_install.py --changed ex_fighters` passes. Asked that chat to fix its parts; then rerun it.
- 2026-11-14 ~08:55: the Buddyfight chat removed its parts (check 0 findings); quick_install.py --changed ex_fighters OK
  (log output/quick_install_20261114_160b.log): pins OK, live cache mix_601fcd2f99c92849, loader rebuilt; runtime skins.tsv has
  "a 49 1 61", "a 48 1 152" and 196 v rows. 10.6.160 fully INSTALLED, untested in game.
