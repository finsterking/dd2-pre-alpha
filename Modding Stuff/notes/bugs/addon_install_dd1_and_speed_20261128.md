# Add-on install: DD1 music / faces + installer speed (bug-desk-3, 2026-11-28, READ ONLY research)

User (Tristen, via commander #5): "when we do a addon install we dont get the music or the dd1 faces can we fix that and
speed up the installer".

## 1. Installer speed: ROOT CAUSE is ours (tools/addon/addon_textures.py)

His installer (13.0.5) already avoids re-rendering unchanged cards on a full build:
- `TextureKeep` (fanmod_install.py 455-545) sets the last install's mod pack aside and hands each card its old textures
  when the manifest (`fanmod/custom_cards.json`) records a signature `tex` + CRC `tex_crc` for it and the bytes still match.
- `cards_ahead` / `render_ahead` (modtool.py 680-715) render the next cards on RENDER_THREADS = 16 threads.

What breaks it: our `addon_textures.install` (since add-on 1.6.3, older than his TextureKeep / cards_ahead) wraps
`modtool.build_card` and passes textures from our own process pool as `args.textures`. In his build_card:

    ready = kept(tex_code, todo) if kept is not None and prebuilt is None and not SAVE_PREVIEWS else None

With `prebuilt` set, `kept()` never runs, and `kept()` is the only place that records `keep.sigs[code]`. So the manifest is
saved without `tex` for every card we pre-rendered. Measured on I: after 1.8.27-T: `custom_cards.json` 6396 cards,
`art_key` 6396, **`tex` 1, `tex_crc` 1**. So every later full build (any release that adds a card) renders all ~6700 cards.

Second waste: his `cards_ahead` has already started `render_ahead` for the same card on his 16 threads before our wrapper
runs, so each card is rendered twice (16 threads + 15 processes on a 16-core PC), and his result is thrown away.

1.8.28-T now: full build, 6694 cards, ~2.7 cards/s (4056 cards 07:52-08:17), so ~40 min. His own install.log confirms:
"art 1 cards keep their textures from the last install, 6693 rendered".

**1.8.28-T install STOPPED at 08:33** right after "Building cards: 6694/6694": "icon code 64 is not a badge code: badges go
on codes 50-63" (his 13.0.5 load_icons; our G Guardian ships as 64, valid only from his 13.1.0). No commit, no DD1 steps.
adopt-13 + commander told 08:40.

### Fix plan (ours only, no edit of his files)
- **A (recommended, ~3 lines in addon_install.run_theirs_here):** do not start addon_textures when his modtool has
  `cards_ahead` and `fanmod_install.TextureKeep` (13.0.x has both). His 16 threads render, nothing twice, `kept()` runs for
  every card, the manifest gets `tex` / `tex_crc`, and the NEXT full build renders only new / changed cards (298 new
  cards ~ 2-4 min instead of ~40-70). Needs a short benchmark first (his threads alone vs today's mix) on a scratch copy.
  Then make_addon_exe.py rebuild (memory addon-exe-freezes-installer).
- **B (if his threads alone are much slower, ~25 lines in addon_textures.py):** keep our pool but (1) skip queuing cards
  whose manifest has `tex` (TextureKeep likely takes them), (2) before using our textures call
  `args.kept_textures(tex_code, todo)` (via `modtool.texture_plan`) so the signature is recorded (and kept textures win),
  (3) wrap `modtool.render_ahead` to return None for cards our pool renders (no double render).
- **Seed (optional, ~60 lines, one-time win):** 1.8.28-T's manifest has no `tex`, so even with A or B the first 1.8.29-T
  install still renders everything. A pre-step could compute `tex` / `tex_crc` for unchanged cards from the 1.8.28 mod pack
  (same formula as TextureKeep.hook / built). Safe: TextureKeep re-checks the CRC of the bytes it reads, so a wrong seed only
  means "rendered, as today".
- PR item for the author (only on the user's yes, not needed for the fix): record the signature even when textures come
  prebuilt (move the `sigs` line out of `kept()`).

### Result (2026-11-28 ~09:10)
- Benchmark (bench_bugdesk/bench_render_20261128.py, heavy lane, read only, retail archive of the ModLoader game, 120 cards
  each): his 16 threads alone 20.9 cards/s, our processes alone 8.5, both on the same cards (today) 7.8.
- Plan A written in bench_bugdesk/addon/addon_install.py (run_theirs_here: `own = hasattr(modtool, 'cards_ahead') and
  hasattr(fanmod_install, 'TextureKeep')`). Self check bench_bugdesk/check_plan_a_20261128.py: 13.1.0 / 13.0.5 / 12.3.4 /
  12.3.1 all skip addon_textures; his build_card records the signature only without prebuilt textures.
- PUSHED 09:20 (commander #5 GO): tools/addon/addon_install.py sha1 c8de1cb2. install-addon.exe rebuilt vs
  _clean_base_DZ-BT13.1.0 09:21, 30,144,120 bytes, sha1 9e3f811a9cb9bc5eacacfc71bc162a7dbba92f17 (frozen run_theirs_here
  checked: has the Plan A test). adopt-13-b + commander told. Seed waits for 1.8.30 (map version).
- Seed PARKED (notes/bugs/seed_texture_keep_PARKED_20261128.py): NOT safe as first written. It signs with the NEW donor and the
  CRC comes from the same stored bytes, so a card whose donor changed but whose art did not would keep its old frame. Needs
  the previous release's {code: tex_code} from make_tester_addon.
- The "install Dear Days 1 card effects" prompt is in none of our installers (his fanmod_install asks nothing; the
  ModLoader launcher only has "Dear Days 1 fighters + Misaki + Reverse Kai"). Best guess: DD1 Foiling (dd1foil). Asked the
  user (via the commander) for the exact installer.

## 2. DD1 music / faces

Where they come from (his installer, fanmod_install.py 1126-1140): `data/dd1faces/faces.bin` (2.8 GB) + `faces.json`,
`data/dd1music/music.bin` (323 MB) + `music.json`. Full download only; his small update zips do not carry them, and then
the installer says "Sharper card pictures: not in this folder (they come with the full download only)".

Checked:
- Our merged package.json (addon_install.cmd_install: `merged = dict(pkg)`) keeps the `dd1faces` / `dd1music` keys.
- Our install folders on I: (Tristen's / Testers Install, _clean_base_DZ-BT13.0.5) carry faces.bin / music.bin of the right size.
- 1.8.22-T on I: status: faces 4154/4154, music 22/22. 1.8.27-T log: "Adding the sharper card pictures (Dear Days 1 faces)".
  1.8.13 (folder from the update zip): "not in this folder".
- Engine on I: (vgdd2_engine.log 11-27 08:33): 1024px face hook 3 of 3; fight + menu music hooks ok; our optrows.c keeps his
  5 rows. BUT every row reads **DD2** (Foiling, Fight Music, Menu / Deck Editor / Shop Music): DD2 is the default (save byte
  0), DD1 music only plays after switching each row to DD1 in Options.
- ace_step rewrites snddata_win.tbb but dd1music only adds new BGM_DD1_*.wav paths (rows are added in memory): no clash.

Open (after GAME READY, read only): his `status` on I: for "Sharper card pictures N/4154" and "Dear Days 1 music N/22".

Likely causes by install route:
1. Folder made from his small update zip (testers who update by zip into a new folder): no dd1 data at all.
2. Data in: music is there but set to DD2 by default (the old ModLoader route played DD1 music without a switch?).
