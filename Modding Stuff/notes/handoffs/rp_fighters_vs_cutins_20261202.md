# RP fighters: Stride cut-ins, VS pictures and VS lines, done the author's way (2026-12-02/03, rp-fighters)

The user said: "u dint do the new npcs like the auther did there are alot of mistakes in there animanions when they stide and there vs
pictures and they dont have vs lines". In the screenshots:
- Stride cut-in: the whole ZERO figure sits small in the middle of the field, with a flat bottom edge.
- VS screen: the figures end in hard horizontal cuts.

The fighters are Matt 58 (ZERO 510), Tristen 59 (509), Hao 60 (531) and Harvey 62 (535). The reference is the author's
ZERO fan fighter Takuto 153, built the same zero_skin way as ours, with Christopher Lo 120 as a second check. Both are in
`_clean_base_DZ-BT13.2.4` and in his repo at commit 04d5f4e1.

**Where it stands:**
- Everything is in our source and builder files.
- The RP DLC was dry-built into the scratchpad only. Nothing was installed, nothing was zipped into the Tester Pack, and
  nothing was committed.
- Backups are in `output/backups/rp_fighters_before_vs_20261202/`: the 4 set folders, addon_fighters.py,
  make_tester_addon.py, slice_art_src.py, build_rp_dlc.py, and the faceplate / zero_full_body hashes.

## Root causes
1. **Matt and Tristen were drawn at the wrong scale.**
   - Auto eye detection missed them (glasses, open mouth). Their source scale was 0.3647 and 0.5955, against 0.97 for
     Hao / Harvey and 0.88 for his 153.
   - So every picture made from main.png was tiny: the cut-in, VS, story, shop and mini pictures.
   - His 153 has hand-measured `source_eyes`. Ours had none.
2. **The cut-in body came from our old make_custom_fighter.art_files.**
   - It was cut at 0.79 on Yuki's eye box. His 13.2.4 cutinfit.py uses x1.5 with the eyes near (1330, 440).
   - The game kept swaying Yuki's hair boxes and drawing her eye / mouth frames. On a page set those boxes are copies of
     the face, so the face bent during the Stride. In the built sheet this showed as 16 moving hair keys plus the eye /
     mouth copies being drawn; his 153 has 0 of each (13.2.3 fanpages.cutin_body).
   - Also missing: the seam bleed, close_status_gap, and the story_fit / wide status / cface_head layouts.
3. **Old AI-art pictures were still in art_src after the 2026-12-01 ZERO switch:** pose_1-6, portrait and chibi.
   - FIGHTERS NOTE and the navigator showed the ZERO head on the old AI body, because pose_N fills the story body boxes.
   - The shop and mini pictures were AI art.
4. **VS picture.** His ZERO sets have no art_src/vs.png: their VS picture is main.png moved down 100 px and fitted to
   2048. That shows the ZERO picture's flat lower edge mid-screen, on his 153 too. His EX fighters get the framed look from
   vsfit.py.
5. **VS lines are blocked in the exe; our data is not missing them.**
   - The VS screen collects COM 12 / 13 / 14 of both fighters (CommonFightReady; sub_140050c00, near 0x14004f650).
   - It reads them through sub_1402c8530 / sub_1402c8570 / sub_1402c8670 from the 58-slot menu voice table at 0x140bcd2d0,
     behind `cmp edx, 0x39; ja -> 0`.
   - So every fighter past 57 is silent there, including all of the author's fan fighters (61, 63-153).
   - Our DLC already ships COM 005 / 010-020 at -21.5 dBFS: the same 12 lines his 120 / 153 ship. Our engine source says
     the same in vgdd2_engine.c fan_apply_tables.

## What changed

### Set folders (`sets/fighters/<key>/`)
- **Matt and Tristen, fighter.json `source_eyes`** (pupils on zero_full_body.png):
  - Matt [[467.2, 283.3], [530.1, 271.0]]
  - Tristen [[492.4, 301.2], [565.7, 321.6]]
  - Then only `source_art.build("png", ...)` was re-run. zero_skin_set was not re-run, so zero_full_body.png and
    faceplate.png are unchanged (hashes checked).
- **All 4, his cutinfit** (fit / canvas_at / pages_from called on our folders): new cutinchr_CHR57_8888.png + _4444.png and
  fighter.json `cutin_fit`.
- **All 4, story page.** Rebuilt without the AI poses, then his storyfit.fit_set, which writes `story_fit`. Matt also gets
  `story_wide` because his hair was cut by the narrow boxes; his 120 has story_wide too.
- **All 4, `status_wide: true`.** The fight face is cut for the wide layout. Our wide layout is identical to his
  `wide_status_gtx(margin=0)` (checked).
- **Matt and Tristen, cut-in face and fight face now from main.png alone**: `head_art.pages = []`, the old list kept as
  `pages_before_20261202`.
  - At the corrected figure scale, the front-on ZERO head over the tilted figure left a hard seam at the old `cut` line
    (435 / 440), across hair, arm and shoulders. The cut-free variants left ghost chins and mouths. Crops were checked
    at 3x.
  - This is exactly what he did for 153 (cfacefix / widestatus).
  - Matt's cut-in face then went through his cfacefix, which writes `cface_head [146, 61, 792, 480]` so his wide hair is
    no longer cut by layout-1 boxes.
  - Hao and Harvey keep the ZERO head-art expressions: no seam, no double hair at 1:1.
- **All 4, `vs_fit`** {base 45, eyes, chin on main.png} and **art_src/vs.png**, from the new
  tools/mod_pipeline/zero_vs_fit.py.
- **AI leftovers moved, not deleted**, to `output/backups/rp_fighters_before_vs_20261202/ai_art_leftovers/<key>/` (there is a
  README). To undo, copy them back.

### Builders
- **tools/addon/addon_fighters.py:** for `rp=True` and a Vanguard ZERO set (`is_zero_set`), the art comes from
  `author_art_files()`. That is the author's own `fanpages.set_art` from `<author package>/source`, run in its own process
  by the new **tools/addon/author_set_art.py**, because his fanchars / modtool clash with donor_modtool's older copies.
  Voices, lips, CPU, ace and navigator pictures are unchanged. The commander's RP_EXTRA deck lines in the same file are
  untouched.
- **tools/mod_pipeline/zero_vs_fit.py (new):** the author's vsfit.fit rule with main.png as the source:
  - eye-to-chin equal to retail base 45
  - eyes placed on the base's eyes
  - a 96 px fade on any cut that would show on screen
- **tools/mod_pipeline/slice_art_src.py:**
  - honours `cutin_fit` on reruns
  - new `pages=` filter
  - warns when it rewrites a page made by storyfit (`story_fit`) or cfacefix (`cface_head`)
- **output/rp_zero_20261201/build_rp_dlc.py:** the author base is now `_clean_base_DZ-BT13.2.4`. The 13.2.3 base no longer
  exists, and set_art needs his 13.2.4 source.

## Per-fighter pieces: his way (153) against ours, before -> after

| piece | author 153 | Matt 58 | Tristen 59 | Hao 60 | Harvey 62 |
|---|---|---|---|---|---|
| figure scale (main.png) | x0.88, hand-measured `source_eyes` | x0.3647 -> **x1.1858** (hand-measured eyes) | x0.5955 -> **x0.9989** (hand-measured eyes) | x0.978 (kept) | x0.970 (kept) |
| Stride cut-in body pages | cutinfit x1.5, eyes (1330, 440) | x0.79 tiny -> **x1.5, eyes (1082, 562)** (the fit moved it down for the wide hair) | x0.79 -> **x1.5 (1330, 440)** | x0.79 -> **x1.5 (1330, 440)** | x0.79 -> **x1.5 (1330, 440)** |
| cut-in body motion | hair still, no eye / mouth copies | swaying copies -> **same as 153** | same as 153 | same as 153 | same as 153 |
| cut-in face | main.png only, cface_head (cfacefix) | head art on a tiny body -> **main only + cface_head (cfacefix)** | head art -> **main only** (no cface_head needed) | head art (kept) | head art (kept) |
| fight (HUD) face | status_wide, main only | blocky retail boxes -> **status_wide, main only** | -> **status_wide, main only** | -> status_wide, head art | -> status_wide, head art |
| story / navigator | story_fit k1.5 dy80 | AI body -> **ZERO body, story_wide + story_fit k1.1024** | AI body -> **ZERO, k1.3711** | AI body -> **ZERO, k1.4202** | AI body -> **ZERO, k1.5 dy50 + fade** |
| shop picture / mini | main.png | AI portrait / chibi -> **main.png** | same | same | same |
| VS picture | main fitted (flat cut shows) | tiny -> **retail-framed vs.png, x1.319** | waist cut on screen -> **x1.708, cut off screen** | leg cut -> **x2.065** | leg cut -> **x2.121** |
| VS lines (COM 12-14) | files shipped, exe silent past 57 | files shipped (unchanged), exe silent | same | same | same |
| fight voices / level | 89-91 real, -21.5 dBFS | 123 real, cut -9.5 dB (unchanged) | 123, -11.9 dB | 123, -9.5 dB | 123, -7.9 dB |
| unit ride lines 148+ | yes | 2 rows (unchanged) | **none** (note 1) | 1 row | 1 row |
| faceplate / nav picture | n/a | unchanged (hash checked) | unchanged | unchanged | unchanged |

Note 1: Tristen's ZERO character 509 has one named ride line, "Deep Sea Beast Fenrir", and it matches no card in the
pool; his Stride chants name no unit. The new deck_fenrir.txt may make a link possible.

Pictures, before / after:
- [vs_before_after.png](rp_fighters_vs_cutins_20261202/vs_before_after.png): VS screen mock-ups, each fighter on the left
  against the author's 153 on the right.
- [cutin_before_after.png](rp_fighters_vs_cutins_20261202/cutin_before_after.png): the Stride cut-in body as drawn, in three
  columns: before, after, author 153.
- [all_pages_before_after.png](rp_fighters_vs_cutins_20261202/all_pages_before_after.png): base sprites of the cut-in body,
  cut-in face, fight face and story page for all four, plus 153. The grey boxes are the eye / mouth sprites, which are
  not drawn in this view.

## Checks done
- **Dry build.** make_tester_addon.rp_dlc with author = the 13.2.4 base, written to the scratchpad as
  `dry_rp_dlc/VGDD2-RP-Fighters-1.8.40-T` (87.5 MB zip). Matt's story_wide page came last and was checked through
  author_set_art.py directly.
- **Against the shipped 1.8.40-T:**
  - the same 708 paths
  - specs, lips, dlc.json, cpu, ace and nav pictures are byte-identical
  - only art files changed: story, status, cut-in face / body, VS, shop, mini and intro
- **Built cut-in sheets:** 0 moving hair keys, and the eye / mouth parts are on page -1. Same as his 153.
- **check_addon_fighters.py** ran clean, through a junction to the DLC folder. It uses the author's table_updates with
  his specs plus ours. Sound rows: matt / tristen / hao / harvey 167 each, in always-loaded group 113.
- **Order after his rows.** None of 58 / 59 / 60 / 62 is an author id (his are 47-57, 61, 63-99, 110-120, 151 and 153).
  The DLC's chars specs and dlc.json are byte-identical to the shipped ones, and addon_install.friends_last_step is
  unchanged, so it still moves exactly those 4 after every author row.

## Rerun order
After any zero_skin_set or source_art run on one of these sets, redo these steps in this order:
1. Check `source_eyes`.
2. Run his storyfit; slice_art_src warns.
3. Run his cfacefix (Matt); slice_art_src warns.
4. Run zero_vs_fit.

cutin_fit placement is kept automatically. The helper scripts that called his tools on our folders (run_cutinfit,
run_storyfit, run_cfacefix) were scratch shims; the steps are: import his module from the 13.2.4 source plus repo tools,
call fit_set / build on our folder, and write the page and the fighter.json key.

## Open: decisions for the commander and user
- **VS lines need an engine hook.** It is a separate item and cannot ship in the DLC:
  - Hook sub_1402c8530 (key getter), sub_1402c8570 (menu line player) and sub_1402c8670 (random COM 12-14 player).
  - For a chara in 58..FAN_LAST with a g_fans entry, use `g_fans[].com_key + line`. Chara 0 means the navigator from
    the save, so resolve it first.
  - Play the line with play_voice_alt (0x1400777f0) on channel 0, as the exe's own fan-range path does.
  - This also gives 58+ navigators their menu lines. It helps all of his fan fighters, so it belongs upstream too.
- **VS framing goes beyond his ZERO way on purpose.**
  - It follows his EX / vsfit rule, because his ZERO way shows the same flat cut the user complained about.
  - The 1024 px ZERO art is upscaled about 2x, so it is a little soft.
- **Matt and Tristen faces no longer blink or lip-sync.** Their cut-in face and fight face are main.png only, like his
  153. The user asked for the ZERO face art on 2026-11-13. To go back, restore `head_art.pages` from
  `pages_before_20261202` and choose a new `cut`, and accept a seam or ghost.
- **The AI-art leftovers were removed from the sets** (moved into the backup, not deleted). Please confirm.

## For the user to check in game (after the combined build is installed)
- **Stride with each of the 4:**
  - The figure should be big, upper right, and still while talking.
  - Check whether the flat waist / leg edge shows during the slide-in. His 153 has the same edge at a similar height.
- **VS screen, with each fighter on the left and then on the right:** a big retail-style bust with no hard cuts.
- **FIGHTERS NOTE and navigator:** the ZERO body, not the old outfit. Shop / supply picture and mini icon: ZERO art.
- **Fight HUD face and cut-in face:** Matt's hair should be whole. Matt / Tristen keep one expression; Hao / Harvey still
  change expression.
- **Matt's deck / opponent tile (chr_acce):** his hair reaches the tile's right edge. If it spills over the Deck Menu box,
  add `acce_fade_x` (the author's option, which none of his sets use yet).
- **Proof that the VS-line gap is in the exe:** in one CPU fight, Misaki 57 should speak on the VS screen and Takuto 153
  should not. Our 4 stay silent there until the engine hook exists.
