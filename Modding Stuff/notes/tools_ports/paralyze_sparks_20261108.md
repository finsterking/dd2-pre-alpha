# Paralysis lightning on units that cannot stand (engine 10.6.97, 2026-11-08)

User: "Is it possible to add a little electric animation over paralyzed cards like Cardfight Vanguard ZERO had, and by
paralyzed it's the Mega Colony can't-stand-next-turn effects?" then "i want you to use the exact effect from zero if you
can". INSTALLED 2026-11-08 ~08:49 (user: "Install it", game closed); NOT seen in game yet.

Install: install_engines.py output/engines/engine_10_6_97 (core e0d5e049) + quick_install.py --changed shared at 08:47-08:49.
Another session (lobby tag, 10.6.96/97) installed ITS build of the same source at 08:48:21, with lobbytag.c line 81
fixed; my quick_install's loader rebuild came after it, so the game runs theirs: core 492e09af, fighters 54251a94
(pins OK; self test of those DLLs: 30 paralyze checks ok, fighters 0 failed, core only "fan characters"). Live cache
fight sheet = 676 sprites. set_mods.json has no BT16 / FC02. Backups before install: output/work/paralyze_sparks/backup_before_install.

## How the game stores "paralyzed"
- Action 146 ("cannot [Stand] during its owner's next stand phase") -> action_status_table 0x140802920[146] = status
  **0x45 (69)** on the unit (card+0x68 status list, records of 0x2B8: +0x1C kind, +0x38 active, +0x28 turn when made).
- The stand phase skips such units: stand_phase_query 0x14012c310 calls status_has 0x140112a30(card+0x68, 0x45, NULL, 1).
- Every retail 146 row (25x target 0x1b0000 Hell Spider, Karma Queen, Lady Bomb, Giraffa ...; Margaret 0xe000f;
  Death Warden Ant Lion 0xe000e; Cyclomatooth 0x29000e) uses duration 4 = until the end of the owner's next turn, so the
  status outlives the stand phase it acts in. The lightning therefore stops at the owner's next draw phase.
- g_game: +0x33D8 turn player (word), +0x33DC turn (goes up 1 per turn, end phase 0x1400da2ba), +0x33E0 phase
  (1 stand, 2 draw, 3 ride, 4 main, 5 battle, 6 end; slot 36 of each FightXxxPhase writes the next one).

## The ZERO effect (user's extracted copy: C:\Users\finst\Documents\Texture2D Sprite d2d.7z, a folder)
- ZERO splits effects into one-shot `@bundles/vfx/others/<name>-start` and looping `@bundles/vfx/card/<name>`; the dump
  has textures only (no prefabs / particle settings), so the timing and layout are ours.
- Paralysis = `assets/lightningbolt/lightning.png` (8 blue-purple bolt strips of 512 x 128, real alpha) +
  `vfx/others/paralyze-start/textures/paralyze-start@hit.png` (128 px star flash, black-backed additive). The user picked
  this over ZERO's white `card/lock` crackle (also used for call_restriction) from a side-by-side (output/work/paralyze_sparks/
  zero_choice.png). Other ZERO card loops seen: restraint (chain), omegalock, invalid_trigger, sealedabilities ...
- Loop frame k = two different strips across the rested card (layout in make_paralyze_sparks.py LAYOUT), 256 x 184.
  Flash: brightness -> alpha so it also works if DD2's blend is not purely additive.

## How it is drawn
- Unit draw 0x1403437f0 (from 0x14033f06d, returns early for face-down cards) calls the badge pass field_unit_badges
  0x140343fe0. Mid hook at **0x14034392c** (17 bytes, position independent) just before that call: rbx = unit view
  (+0x638 card), r15 = draw context, si = side, di = circle, [rbp-9] = the card's live position.
- Matrix: the game's badge matrix 0x140342d90(_, &out, &pos, &rot, &scale, 0); last arg 0 = rot.x + 270 = lies flat on
  the field (the game's badges use 1 = upright). Draw: field_badge_draw 0x140342540(params, ctx, sheet, sprite, &m, -1, 1)
  like the Hollow badge (params {0, 0, sx, sy, 0, opacity, 0, -1}; 1 = overlay flags 0x18000).
- Sprites: fight sheet ui/fight/fight **667-674 loop, 675 flash** (after the author's 665 [Mental Pollution] / 666 Stray
  Garden), page FightSparkMod_8888 1024x1024, centred parts (pivot 0,0), part byte +0x31 = 1 / +0x32 = 1 = the blend the
  sheet's own glowing circuit lines use (sprites 294-298, 444-448). Part +0x10/+0x11 = flip x/y, +0x2C colour record.
- Loop frame = clock / 70 ms + circle*3 + side*5 (mod 8); opacity flickers 0.8-1.0. Flash: the first time a card +
  status record is drawn (24 notes, cleared in engine_fight_reset), 350 ms, scale 0.7 -> 1.4, opacity 1 -> 0.
  PZ_SCALE 0.75 -> 1.92 x 1.38 field units over a rested card (~1.7 x 1.2; Hollow's badge sits 0.85 from the card
  centre). Tune PZ_SCALE from a screenshot.
- Display only: works the same for both players, CPU, online (no desync), spectating, replays.

## Files
- `mods/shared/native/donor_bt10_111/paralyze.c` (new) + vgdd2_engine.c (include, install, prototypes, self test,
  engine_fight_reset line, ENGINE_VERSION 10.6.97, header line) + README.md section. Pre-edit copy:
  output/work/paralyze_sparks/vgdd2_engine.c.before_10_6_97.
- `Modding Stuff/tools/mod_pipeline/make_paralyze_sparks.py art | sheet` (reads ZERO's two textures from the user's
  folder; `sheet` rebuilds from the 667-sprite backup when our sprites are already there). Frames, flash, preview.gif in
  output/work/paralyze_sparks.
- `mods/shared/resources/ui/fight/fight.gtx/.tpc` now have 676 sprites (backup output/work/paralyze_sparks/backup_before_sparks
  = 667). Harmless with older engines. A future donor adoption that rebuilds this sheet from the author's icons
  (add_unit_badges wants the unmodded 665) drops them: rerun `make_paralyze_sparks.py sheet` after it.
- Sharing: the tester add-on / packages would carry ZERO's art if this sheet goes in them; the user's call.

## Build / self test
- output/engines/engine_10_6_97: core e0d5e049..., fighters 9006cee6... (build_engines-equivalent: /Brepro, core with
  DD2_DISABLE_FIGHTERS), built from the real source 2026-11-08 ~08:55. 30 paralyze checks ok in both; fighters 0 failed,
  core only the known "fan characters: all hooks installed".
- Not mine, seen on the way: lobbytag.c (10.6.96, another session) line 81 still has single backslashes in
  "%smodloader\cache\runtime\lobby_tag.txt" (`\r` = carriage return), so the lobby_tag.txt file is never found; it
  compiles (warnings C4129). Bash heredocs here collapse `\\` to `\`: write C with the Write tool or chr(92).

## To put it in the game (game closed, user's OK)
1. (Fix lobbytag.c line 81 first, then rebuild.) `install_engines.py "Modding Stuff/output/engines/engine_10_6_97" "10.6.97
   paralyze lightning"` then `quick_install.py` RIGHT AFTER (else no mods). Installing 10.6.97 also brings 10.6.95 (BT16
   engine numbers, inert without the BT16 cards, set_mods.json untouched) and 10.6.96 (donor DZ-LBT02.1.0 merge + lobby tag).
2. User checks with a Mega Colony deck: hit a unit with "cannot stand": flash, then lightning on it through the
   opponent's turn and the owner's stand phase, gone at the draw phase. vgdd2_engine.log: `v10.6.97 paralyze sparks: on`,
   `paralyze sparks: card N (side, circle) frame ...`.
3. If nothing shows: try the upright path (last matrix arg 1) or the other face (rot.x 180) - a culled back face is
   the likeliest cause. If too big/small: PZ_SCALE.

## First in-game test (2026-11-08, user: "its not playing when i did the br on it")
Cyclomatooth (Megacolony ride, LB4: opponent's units cannot stand) and Machining Spark Hercules. mods/fighters/native/
vgdd2_engine.log (the engine log lives next to the loaded DLL, here the fighters mod) showed the draw running on three
paralyzed units (side 1, circles 1/3/4; VC (0, 0.33, -1.59), RC (+-1.92, 0.25, -1.59)) -> the status rule works, the
sprite was not visible. The renderer culls per draw (rasterizer desc built by 0x14046c120: arg 0 = cull NONE, 1 = BACK,
2 = FRONT), so the flat quad most likely faced the table. Fix: both faces drawn (rot.x 0 -> 270 and 180 -> 90; culling
keeps the one facing the camera), lift 0.08 (was 0.02), log prints card id (+0x18) and matrix depth. 31 checks ok.
Installed ~09:15 with quick_install: engine output/engines/engine_10_6_97_faces, core 827389ff, fighters ef9ecf53 (pins match).
If still invisible: suspect draw order / depth (try the upright badge path, matrix arg 1, as a test) or the new page not
loading (FightSparkMod_8888; the author's 665/666 on FightBaseMod_8888 were never confirmed in game either).

## Second test (user screenshot: a thin blue bolt line up-left of the paralyzed card, "way off and not working")
Log: drawn on card 15840 (side 1, circle 4), matrix stack depth -1. The visible line was one of ZERO's bolt strips:
(1) position: [rbp-9] is the power number's anchor (card + 0.05 y + 0x140355ee0's side offset, e.g. side 1 (?, 0.13,
-0.29)), not the card -> now the card model's own position view +0x188 / +0x18C / +0x190 + 0.03 y; (2) size: from the
screenshot RC columns (1.92 apart) = 275 px and a rested card = 145 x 95 px, so a rested card is ~1.0 x 0.66 units ->
PZ_SCALE 0.45 (was 0.75: twice the card). The rotation builder 0x140059560 takes degrees (x 0x1406adcd0 = pi/180).
User: "it should use the same logic as lock does in dd2 with the dark rings": lock is NOT a separate effect - FightActLock
/ FightAnimActLock / FightAnimActPutLock only move the card view into a motion pose (sub_14033f860(view, 0x1a / 0x1c, ...),
kind -> motion table row 0x14010a800: +0x108 frames, +0x10c duration; sub_14033f130 gives 0x1c for card_is_locked
0x1401189e0 = card+0x5C bit 0x400) and play sounds 0x100018a / 0x1000171; the look comes with the card model in that pose.
Lua enum eUnitCircleKind: 0 None, 1 Vanguard, 2 Rearguard, 3 Guardian, 4 Lock. Following lock's logic here = drawing on the
card model's own position. User also asked for YELLOW lightning: make_paralyze_sparks.py tint() (brightness kept, cores
white, glow (255, 200, 30)); the flash stays white.
Installed ~09:50: engine output/engines/engine_10_6_97_pos (core 0c72e61d, fighters c00315c4), yellow sheet, quick_install; 31 checks.

## Fifth test (user screenshot ~15:46, "still no effect in game") -> engine 10.6.102
Log (10.6.101): drawn on card 15821 (side 1, circle 3, rested) at (1.92, 0.08, -1.30). The game's own badges
(field_unit_badges: Hollow 0x1b7 etc.) use the SAME draw path and params ({0,0,1,1,0,1,0,-1}, overlay 1) but sit at the
power anchor = card + 0.20 y; ours at card + 0.03 was under the card's surface (test 2 at the anchor DID show a bolt).
Badge matrix 0x140342d90: first arg unused; upright byte != 0 -> no rotation at all, 0 -> rot.x + 270.0 (0x140746e28).
10.6.102: PZ_LIFT 0.20, PZ_TOWARD +0.11 z (toward the camera, keeps it on the card on screen), log also prints every new
paralysis (up to 12 lines). Built output/engines/engine_10_6_102 (core 00a6598d, fighters 435a5a7a; 37 paralyze checks ok, core
only "fan characters"), installed + quick_install ~16:00. If STILL invisible: draw order (card drawn after the pass) ->
try drawing after field_unit_badges returns, or the upright path (arg 1) like the badges.
FC02 on in set_mods.json since 09:15: the user turned it on (confirmed 2026-11-08), leave it.

## Sixth test (user crop: a thin horizontal yellow line left of a rested 7000 unit, its right end hidden by the card) -> 10.6.103
The line = the frame seen EDGE-ON: badge sprites face the camera with no rotation (every game badge passes upright 1),
so the flat path (rot.x + 270) turns ours side-on; and the field/cards are drawn first with depth (FightAnimCard slot
31 = card model via 0x14050d650, slot 32 = this unit overlay pass via 0x14050d6e0), so whatever is not in front of
the card is hidden. Power anchor = card + 0.05 y + side offset 0x14082f7d0: side 0 (0, 0.15, 0.41), side 1 (0, 0.13, -0.29).
Game badge parts have offsets 0,0; ours are centred (-w/2, -h/2).
10.6.103: one draw, rot.x 90 (+270 = full turn = facing the camera), standing -> rot.z 90; moved along the view ray
d = 0.40 (camera ~63 deg down): +0.36 y, +0.18 z; PZ_SCALE 0.40. Built output/engines/engine_10_6_103 (core 2b7f59a9, fighters
32d7e5e5, self tests ok but core "fan characters"), installed + quick_install. If off-centre now: tune PZ_LIFT/TOWARD/SCALE.

## Seventh test (10.6.103: only a small yellow piece just BELOW the paralyzed standing card) -> 10.6.105
Log: card 15825 (side 1, circle 2, standing) at (0, 0.41, -2.32). In every test only the parts of the frame beside the
card showed: the unit overlay pass (pass 0x7959b869: framework vf +0x128 -> FightAnimCard vf +0x100) is covered by the
cards. 0x140507f30 then runs pass 0xaef7b37a: framework vf +0x138 = 0x140507ef0 -> 0x14050d650 -> FightAnimCard vf +0xF8
(0x14033ee90, rdx = that pass's draw context). 10.6.105 (10.6.104 was taken by the author-update session): vtable slot
0x14082ce30 -> pz_card_pass2 (game's function first, then the lightning; side = view +0x144, circle = +0x146); the
mid hook at 0x14034392c is gone. Geometry unchanged from 10.6.103. Built output/engines/engine_10_6_105 (core 673bc5ca,
fighters 2d1f6145; includes the other session's 10.6.104 dzbt11_e5.c), installed + quick_install ~16:30.
If pass 2 turns out to be screen space (lightning somewhere odd / huge): log matrix depth there and rethink.

## Eighth test (10.6.105: drawn ON the field at last, squashed and half a frame down-left of the card; "look bad") -> 10.6.106
In the second pass the matrix is a real world one: no rotation = standing quad seen squashed from above. And the game
draws sprites centred on their position (its badge parts have offsets 0, 0): our -w/2, -h/2 shifted it half a frame.
10.6.106: rot.x 0 (+270 = flat on the card), standing -> rot.y 90, PZ_LIFT 0.04, PZ_TOWARD 0; sheet part offsets 0, 0;
art: no dark outline, thin yellow line + white core + soft glow, two strips per frame. Built output/engines/engine_10_6_106
(core a05e45d6, fighters b0882ab9; self tests ok but core "fan characters"); sheet rebuilt in mods/shared.
Installed + quick_install after the user closed the game (user: "Game closed, install").
