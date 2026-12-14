# icons-6 hand-off (2026-11-28): GB8 icon, G Guardian badge, Ultimate Stride badge -> 1.8.30-T

**Kind: data / text only.** No exe, engine or DLL change, no install-addon.exe rebuild (addon_install.py untouched). Rides in
with the normal 1.8.30-T `make_tester_addon` run (testers' zip too: same builder).

## Root causes (from the data)
1. **GB8 = circled (2).** Our `{GB:N}` ships as U+E07C + chr(N). The exe text replacer (switch at 0x1402bac48, tag 24 = U+E07C)
   draws sprite **N + 74** (small mode N + 155). The game's sheet has GB1/GB2/GB3 at sprites 75-77, bare "GB" at 78, LB4/LB5 79-80;
   N = 8 -> sprite 82 = 2nd copy's sprite 1 = the circled "2" count digit (sprites 0-9 = circled 1-10, used by CB counts).
   Affected: {GB:8} 48 texts, {GB:4} 4 texts (drew the bare GB). GB1-3 were always right.
2. **"[G Guardian]" as words.** G-BT07 ... G-CB03 `fix_texts.py` turned "[G Guardian]" / 【Ｇガーディアン】 into {i:60}; the later
   sets' builders lost that step: 66 cards in 14 sets (G-BT10..13, CB05, CB06, CHB01-03, FC04 (25), LD03, TD13-15) kept words.

## Fix (shared build, covers C4 sets tonight without builder changes)
- `tools/mod_pipeline/build_text_icons.py` BADGES += 61 Ultimate Stride (`sets/g_bt13_ultimate_stride/icons/ultimate_stride.png`,
  the user's 66x20 picture), 62 Generation Break 4, 63 Generation Break 8 (`sets/g_bt07_.../icons/generation_break_{4,8}.png`,
  the game's own GB3 sprite at 75x38 with the digit redrawn).
- `tools/addon/make_tester_addon.py` convert(): `GB_BADGES = {4: 62, 8: 63}` ({GB:4}/{GB:8} -> {i:62}/{i:63}; GB1-3 stay
  U+E07C + N) and `BADGE_WORDS`: a text opening with "[G Guardian]" / 【Ｇガーディアン】 -> {i:60}, "Ultimate {i:30}" / 【究極超越】
  -> {i:61}. shift_badges (unchanged) maps by name after his last badge.
- **Shipped on 13.1.0: 65 G Guardian, 66 Ultimate Stride, 67 GB4, 68 GB8** (his last = 64 Rebirth). His 13.1.0 modtool
  FREE_ICON_CODES = range(50, 114), gapless check OK. BADGE_PX: addon_install's existing loop fills it from the images
  (65 = 134, 66 = 117, 67 = 70, 68 = 70). Engine G tab badge stays 65 (our_badge_code(60)).
- Source specs NOT edited (no clash with builders' files).

## Checked by the tools
- Full scan of every `sets/*/cards/**/*.json` through convert + shift_badges with the 13.1.0 badge map: 363 badge uses on 65-68,
  0 texts left with badge words or a GB that has no picture.
- New test `tools/vgsim/tests/test_text_badges_20261128.py`: 2 tests OK (whole-set scan + FC04/018 / 029 samples).
- `build_text_icons.py --dry-run`: 50-63 gapless, sheet builds.
- Not checked: the in-game look (user checks in game), the pack build itself (pack-lead-6). vgsim: no rule change (text only;
  vgsim/describe.py already reads both "[G Guardian]" and {i:60}).

## Update 2 (commander approval: GB pictures in the game's own style)
- GB4 / GB8 pictures redone from the game's own glyphs (no font): the base is the game's GB3 sprite (largest copy, 75x38). The 4
  is the white fill of the game's LB4 "4". The 8 is the game's GB "3" straightened, ORed with its mirror, then slanted again. The
  outline width is measured from the GB3's own black outline (re-rendering the 3 this way: mean error 2.9/255). Generator:
  `output/badges/make_gb_badges_20261128.py` (+ `dump_sprites_20261128.py`); preview `output/badges/gb_badges_preview.png`.
- vgsim: nothing to mirror. vgsim reads the source specs (unchanged), and describe.py already strips both "[G Guardian]" and
  {i:60}. GB / Ultimate Stride are rows, not text.
- Cards whose shipped text changes (per set): G-BT10 GG 3; G-BT11 GG 8; G-BT12 GB4 2, GG 4; G-BT13 GG 4, US 2; G-BT14 GB4 1,
  GG 6, US 7; G-CB05 GG 4; G-CB06 GG 2; G-CB07 GG 3, US 1; G-CHB01 GG 6; G-CHB02 GG 4; G-CHB03 GG 2; G-EB02 GB4 1, GG 3, US 1;
  G-EB03 GG 3, US 1; G-FC04 GB8 24, GG 25; G-LD03 GG 1; G-TD13/14/15 GG 1 each; pr06_vintage_promos GG 2
  (GG = G Guardian 65, US = Ultimate Stride 66, GB4 = 67, GB8 = 68).

## For pack-lead-6
- Expect `badges: ours {... 60: 65, 61: 66, 62: 67, 63: 68}` in the make_tester_addon log and 4 more files in data/addon/icons.
- Read-back after install: G-FC04/018 text has E06E + chr(68) after the 1/Turn icon; G-FC04/029 opens with E06E + chr(65).
