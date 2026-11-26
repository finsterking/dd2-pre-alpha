# Fix the Dear Days 2 custom fighter packages

Fix the 37 packages in `Modding Stuff/sets/fighters/<name>/`. Keep each package's `main.png` and `fighter.json`. Rebuild its five art pages so they assemble correctly. Work on one package first, check it, then do the rest. Do not install or launch anything. The game must be closed for any import.

## What is wrong
The game stacks boxes at fixed positions to make one sprite. When stacked they must look like one finished picture.
1. Battle face and cut-in face pages hold isolated features: eyes with no skin, mouths with no face, thin hair arcs, a face base with holes. Stacked, they are 12-32% filled in the face area with up to 39% of rows empty. Retail Yuki is 95-100% filled with none empty.
2. Story page: `headless_art` erases `head_box` from the body boxes. That box runs far below the chin, so shoulders and chest are missing. Body boxes start below the chin, at y=447, so nothing needs erasing.
3. The cause is `component_page`, `feature_piece`, `hair_piece` and `headless_art` in `tools/mod_pipeline/slice_fighter_pages.py`.

## The rule for every box
Place `main.png` once per layout. Eye centre `eyes` in main.png goes on the eye anchor below. Scale = `story_scale` (0.92) x eye box width / 180. Each box holds exactly what lies under its sprite rectangle at that placement, then is resized to its atlas rectangle. Eye and mouth boxes hold the whole rectangle: skin, hair and all, not just the feature. Everything outside the figure stays transparent. No erasing, no masks, no colour filtering, no whole pictures inside a box.

Sprite rectangles are x, y, width, height on that sprite's own canvas. Atlas rectangles are read from the game's layout with `fanchars.gfuv_rects`; never hard-code them.

### Story portrait `ch_057_8888.png`, 4096x2048, 89 boxes
- Eye anchor (954, 364).
- Head 77 (864,145,180,171). Hair 76 (789,175,75,238) and 78 (1044,208,59,205).
- Eyes: every 180x97 box, at (864,316). Mouths: every 70x34 box, at (907,413).
- Beside the mouth: 79 and 85 (820,413,87,34); 80 and 86 (977,413,115,34).
- Bodies, each from y=447, 781 tall: 81 x589 w726, 82 x557 w736, 83 x621 w672, 84 x615 w704, 87 x567 w705, 88 x617 w655.

### Battle face `status_face_CHR57_8888.png`, 512x512, 34 boxes
- Eye anchor (122.5, 116.5).
- Head 30 (73,6,99,84). Hair 31 (38,26,35,149) and 32 (172,36,35,137). Torso 33 (0,175,254,79).
- Eyes: every 99x53 box, at (73,90). Mouths: every 99x32 box, at (73,143).

### Cut-in face `CHR57_8888.png`, 1024x1024, 12 boxes
- Eye anchor (519, 412).
- Eyes 0, 1, 2 (390,356,258,112). Mouths 3, 4, 5 (470,468,90,73).
- Top of head 7 (266,79,482,277). Lower part 8 (0,541,938,483). Sides 9 (264,356,126,185) and 10 (648,356,102,185). Beside the mouth 11 (560,468,88,73) and 12 (390,468,80,73).

### Cut-in body `cutinchr_CHR57_8888.png`, 2048x2048, 15 boxes
- Eye anchor (1407, 409).
- Hair and head layers 1 (1197,184,398,359), 2 (1482,225,125,274), 3 (1169,156,417,400), 5 (1288,211,224,218), 6 (1243,220,133,367), 7 (1424,215,129,353), 8 (1368,214,102,210), 9 (1214,159,173,61).
- Body 4 (205,218,1635,1362).
- Eyes 10, 11 (1317,356,181,106), 12 (1318,356,178,106). Mouths 13 (1387,471,47,21), 14 (1387,471,49,26), 15 (1387,467,49,35).

### Cut-in flash `cutinchr_CHR57_4444.png`, 1024x1024
One white silhouette of the cut-in figure in box (1,1,794,705), with the same alpha shape, on transparent. Every RGB value 255.

## Limits
- Story art above y=447 only shows inside the head and hair boxes. A raised hand beside the head gets cut off, so choose poses that keep arms below the chin, or accept the cut.
- This gives one pose and one expression. All eye boxes may hold the same crop. To add expressions later, redraw only an eye or mouth box as a full band matching its neighbours at the edges.
- Slot 57 is one fighter at a time. Do not change slot numbers.

## Everything each package must contain
- `main.png`: square, 2048x2048 or larger, RGBA, transparent background, head not cut off by the top edge, full figure.
- `fighter.json`: name en and jp, cv en and jp, `face_box` and `head_box` [left, top, right, bottom] inside main, `eyes` [x, y] inside face_box, `story_scale`, 7 hex `color` values, `layout_from` 1, `navigator`, `opponent`, `recipes`.
- The five pages above, at those exact sizes.
- Editable `.ora` sources are optional and must be rebuilt from the fixed pages if kept.
- `dd2_import.json`, `README.txt`, `Import to DD2.cmd`.
- `artist/`: the original art.
- Voices: optional. If used, `voice_dir` holds 167 WAV files named `VO_057_FIGHT_001-147` and `VO_057_COM_001-020`, mono, 16-bit, 48 kHz. Without them the tool writes silence.

## How to check it worked
1. Stack sprites as the game does and look at them: story 79+0+3, battle 30+0+3, cut-in face 6+0+3. Each must look like the same finished picture, with no second head, no blank band, no holes, no floating features.
2. Run `python -E -X utf8 tools/mod_pipeline/audit_custom_fighters.py` and read the contact sheets it writes to `output/`.
3. Stacked battle and cut-in faces must have no empty rows and be about as filled as retail Yuki (95-100% in the middle of the face). Compare her pages in `analysis/extracted/Dear Days 2 images/characters/01 Yuki Ichidoji`.
4. Report any package that fails instead of hiding it. An in-game check by the user is still the final test.
