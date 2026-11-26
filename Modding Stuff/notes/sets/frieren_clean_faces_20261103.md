# Frieren collab (DZ-BT11 EX) English faces from the user's clean scans, 2026-11-03

The user supplied 20 clean (no SAMPLE stamp) 350x509 scans of DZ-BT11/EX17-EX34 and EXS02/EXS03. Everything is
built in `output/faces/frieren_clean/` and waits only for `patch_mod_faces.py` (the game was running, so the patch
refused; it must be run with the game closed):

    python -E tools/vcc/patch_mod_faces.py dzbt11 output/faces/frieren_clean/faces_install.json

- `scans/` the 20 scans named `DZ-BT11_<num>.png` (become the JP faces and, for portrait cards, the illustration).
- `portrait/` 9 portrait cards (EX17-22, EX34, EXS02, EXS03): `make_vcc_cards.py --mod ... None <vcc dir> scans`
  (new optional ART_DIR argument = clean scan instead of the mod's face) + `render_vcc.py`. Same accepted style as
  the 2026-11-03 morning install, now without stamps.
- `landscape/` 11 landscape orders (EX23-EX33): NEW `tools/vcc/render_landscape.py` (VCC is portrait only; its
  "landscape" assets are only for proxy sheets). Upright at 4x, finds the Japanese text boxes (dark glyphs on a
  light box, biggest row cluster, grown up or down to fit the English, header line included) and the flavor
  band (lines of white glyphs whose glass between the glyphs is dark, median < 135), inpaints the Japanese,
  frosted panel + English text in VCC's fonts/icons (columbia-serial-bold, Impact name with shear, Bodrum nation,
  Columbia race/flavor), name/tag/nation/race bars refilled from their left edge. Output sideways 1400x2036.
  Layout varies per card (boxes at the top on EX25/27/29/31/33, flavor at the bottom there).
- `faces_install.json` by `tools/vcc/frieren_clean_faces.py`: landscape cards also get `illust` (upright scan) +
  `illust_crop` [y0, y1] = tallest art stretch free of panel and band; `patch_mod_faces.py` now accepts both
  (a two-value crop is a row range, width from the illustration mask's aspect).
- `preview/` = dry-run of all 100 textures (checked: EN faces English, JP faces clean, illustrations upright).
- vccexport had vanished from the VCC app folder; rebuilt from tools/vcc/vccexport (HintPaths now point at
  %LOCALAPPDATA%/VanguardCardCreator/current) and copied back (vccexport.dll/.deps.json/.runtimeconfig.json).

Not done: EX35 Silly but Fun Journey (no scan supplied) stays Japanese; EX01-EX16/EXS01 keep the stamped faces
from the morning install. Faces live outside the set build: a dzbt11 rebuild drops them, rerun both
faces_install.json patches (output/faces/vcc_frieren and output/faces/frieren_clean, the latter last).

## DZ-BT09 collab (Bravern) cleaned faces, same session

The user also supplied `C:\Users\finst\Downloads\VGDD2_SAMPLE_cards\dzbt09\cleaned\{en,jp}\DZ-BT09_<num>_{en,jp}.png`
(39 cards: EX01-EX33, EXS01-EXS06, 350x509, no SAMPLE stamp; the EN ones are the real English printings, coded
DZ-BT11/EXnnEN). `output/faces/bt09_clean/faces_install.json` (absolute paths into Downloads) -> en face = _en, jp face
and illustration = _jp (default top-65% crop, the same framing the current illustrations have).
`output/faces/bt09_clean/preview/` = dry run of all 195 textures, checked for EX01/EX25/EXS01.

Install both (game closed):

    python -E tools/vcc/patch_mod_faces.py dzbt11 output/faces/frieren_clean/faces_install.json
    python -E tools/vcc/patch_mod_faces.py dzbt09 output/faces/bt09_clean/faces_install.json

## Installed 2026-11-03 12:27

Both patches applied with the game closed: dzbt11 100 textures, dzbt09 195 textures, all byte-identical to the
dry-run previews. Backups: output/backups/before_face_patch_dzbt11_20261103_122657 and _dzbt09_20261103_122700.
Not yet checked in game.
