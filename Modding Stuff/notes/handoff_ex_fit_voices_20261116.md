# Handoff 2026-11-16: EX fighters "fit DD2" + voices + Codex helper

User goal: every Vanguard EX fighter should look like it BELONGS in Dear Days 2 (size, framing, real expressions; NOT shading
or art style), voices + lip sync right, later card-specific "unit" ride lines. Images: ORIGINAL PIXELS ONLY (crop, scale down,
align, mask, paste). No AI generation, no AI upscaling, no stretching the drawing. Never launch the game; install only with the
game closed (check `tasklist` for VGDD2.exe) and only when the user wants it.

## Done (installed 2026-11-16, quick_install pins OK)
- Voices: `tools/voices/voice_meaning.py` picks reaction lines by their words (power plus "Alright!" etc.; the old "Lock!" came
  from FALLBACK 75-78 -> EX line 39 "ロック!"). Wired into `tools/voices/apply_zero_vomap.py` (build/fill + FALLBACK fix).
  Review CSVs `output/voice_review/<ZERO name>.csv`, overrides `tools/voices/voice_overrides.json`. 1493 old fills in EX voice
  folders were cleared and re-filled. Lip sync checked on the installed table: 6405 lines, 0 stale, 0 silent mouths.
- Wide fight face: `slice_fighter_pages.WIDE_STATUS` + `wide_status_gtx` (fighter.json `status_wide: true`, also in
  make_custom_fighter + slice_art_src), `art.zoom` per page. `tools/mod_pipeline/fit_ex_faces.py` (FIT picks, ZOOM 1.39,
  head_size / cut_by_boxes). Pilots Tetsu 66 / Kamui 65 / Asaka 67 INSTALLED, user has NOT tested yet.
- Backups: `output/backups/ex_sets_before_dd2_fit_20261116/`, `output/backups/ex_emi_sendou_before_face_sheet_20261116/`.

## Open
1. Emi 84: built from user's `Emi_Face.png`/`Emi_Portrait.png` via `tools/mod_pipeline/parts_head.py` (head_art, open eyes as
   main, zoom 1.5), NOT installed (game was open). The user's Codex app then rebuilt her from the sharp EX `Ch_26.png`
   (report `output/codex_tasks/emi_sharp_report.md`, picture `emi_sharp_result.png`, backup
   `output/backups/ex_emi_sendou_before_codex_20261116/`): good match, but it STRETCHED her ~10 % vertically to fit the fixed
   eye/mouth slots. Fix: no stretch; move her eye/mouth box screen positions in the wide layout instead (or a per-fighter
   offset), then show the user a before/after grid (head-grid style, retail Yuki beside) before installing.
2. Expression picks for 26 EX fighters: sheets `output/codex_tasks/heads/<key>.png`, brief `output/codex_tasks/ex_picks_brief.md`
   -> `output/codex_tasks/ex_picks.json`. The user runs it in the CODEX APP (to watch it). Check every pick against the sheets,
   put them in fit_ex_faces.FIT, run `fit_ex_faces.py`, grid before/after, then build_ex_fighters.py + quick_install
   --changed ex_fighters (~30 min, game closed). Minami has no art (dummy face): skip.
3. Unit lines: ZERO `fv02001+` ride lines naming one unit -> card id -> engine plays it when that card is ridden (plan in
   `notes/tools_ports/zero_voice_lines_20261113.md`, "Signature card lines"); also opponent greetings (gt1xxxx, EX lines 50-57)
   and skill calls. Engine work, user tests in game.
4. Add-on / fighter pack not rebuilt with any of this.

## Codex
- Mailbox `agent_mail/` (README = rules for both). Codex -> Claude: `agent_mail/to_claude/*.md` (watch with Monitor).
- Launch from Claude: `codex exec -m gpt-6.1-sol -s danger-full-access --skip-git-repo-check -C "<Modding Stuff>" "..."`
  (CLI 0.169.0; config model gpt-6-luna is refused; the user's elevated Windows sandbox stalls Codex's shell, so the user
  OK'd danger-full-access). Exec chats do not show in the Codex app; the user prefers running briefs in the app to watch.
- agent-talk / retalk removed at the user's request.

## Update 2026-11-16 (side session): Emi unstretched
- Stretch removed: parts_head.py renders her at ONE scale (0.526) and writes fighter.json "status_slots" {eye_y 66, mouth_y 121,
  body_y 158}; slice_fighter_pages.wide_status_gtx(gtx, slots) moves head box / eye row / mouth row / strips / body per fighter
  (slots None = byte-identical stock wide sheet, so Tetsu / Kamui / Asaka are untouched). Every page_gtx caller passes the slots.
- Checks: composed main frame = one uniform render (max diff 7, no seams); every expression changes pixels only inside its new row.
- Grid: output/emi_unstretch_before_after.png (before stretched / after / retail Yuki). Backup of the stretched state:
  output/backups/ex_emi_sendou_before_unstretch_20261116. BUILT, NOT installed (waits for the user's OK, game closed).

## Update 2026-11-16 ~16:40: Codex expression picks applied (26 EX fighters)
- Picks `output/codex_tasks/ex_picks.json` (made via the Frenemy ask_codex tool in the main session) are in fit_ex_faces.FIT;
  Kourin closed/blink set to None (her only shut-eye heads are winks). fit_ex_faces.py ran for all 26: zoom 1.39 each, wide face.
- Backup (no voice folders): output/backups/ex_faces_before_picks_20261116. Grids: output/ex_picks_grid/<key>.png (before / after /
  Yuki) + _overview_after.png. BUILT, NOT installed (needs the user's OK, game closed).
- Still small next to Yuki at the 1.39 cap: Gouki 0.47, Shiyuri 0.44, Tatewaki 0.44 (head width share; retail ~0.65). Idea: per-fighter
  zoom by eye distance instead of one ZOOM (check it stays a downscale of native EX pixels).
- Emi 84 unstretched INSTALLED 2026-11-16 ~16:00 (build_ex_fighters exit 0, pins OK).

## Update 2026-11-16 evening (side session, read this first)
INSTALLED (game closed, user OK): 26 EX expression picks, Emi unstretched, engine 10.6.187 (line 141 "First check!"), ace ride
lines for 27 EX/ZERO fighters (fight_cardlink UniqueVoice rows, see notes/tools_ports/unit_ride_lines_plan_20261116.md and memory
ace-ride-lines). Codex = ART ONLY (user rule).
BUILT, NOT INSTALLED (needs build_ex_fighters.py + quick_install.py --changed ex_fighters, game closed):
- ZERO twins found: Katsumi = Other unnamed/201, Reverse Takuto 115 = Other unnamed/118 skin 003 (FIGHTERS row now zero:...),
  Gouki 109 now gets ace lines (unit_ride_lines.ZERO_ALIAS). Not in ZERO at all: Izuru, Nagisa, Tatewaki, Itsuki, Maki, Eru, Souma,
  Shiyuri, Nayuta, Shigi, Minami (115 = Emi's friend, 207 / 526 / 542 / 951-958 = ZERO's own characters).
- tools/mod_pipeline/ex_action_pose.py: EX CardLink action pose (romfs F:\eden\user\dump\...\Graphic2D\CardLink\Char\CharNNN
  CardLink.gtx + extracted sheet, page picked by name) -> art_src/pose.png + portrait.png (fixes chr_picture's loose pieces);
  VS picture art_src/vs.png = EX Fight_BustUp at 1:1 (retail head size; the CardLink pose is ~half size and must not be enlarged),
  head at retail Yuki's x 990, bottom edge below the VS window (577,140,1530,1225 = what the screen shows, from the user's
  screenshot); plate_crop (CPU plate) from the eyes. make_custom_fighter uses vs.png. Grids: output/ex_vs_ingame_window.png
  ("thats way better"), output/ex_cpu_plate_preview.png. Shigi / Shin: EX's CardLink 35/36 are Izuru's copies (not used).
QUEUE (user, in order): (1) big cut-in (cutinchr page) from the pose/bust, DD2 size (pose is half size: bust may be the answer);
(2) Reverse fighters' lines: ace lines from their OWN ZERO skin (unit_ride_lines reads skin 001 except 118); (3) Season 3 Misaki
(96, rv_misaki_tokura_season_3) -> a skin/outfit of Misaki 57 instead of her own fighter, both skins with voices (build_skins
OUTFIT_VOICES); (4) friends' RP fighters (58-62, build_rp_fighters.py) more voice lines from the characters they are based on;
(5) ace lines for 47-50 / 57 / 61 (fighters mod): plan = ex_fighters carries their files + sound/lip rows (make_custom_fighter
other_fighters_lines(): NOT written, an edit was interrupted, file clean); (6) Gouki/Shiyuri/Tatewaki small fight faces.
- 2026-11-16 later: plate faces cut (user) -> ex_action_pose.EYE_Y hand eye lines for Itsuki / Kouji / Leon / Kourin / Eru
  (preview output/ex_plate_fixes.png, all faces whole). VS + plates + chr_picture still NOT installed.

## Update 2026-11-16 night: audio queue CODED, nothing built / installed (hand-over to a new session)
- Reverse ace lines: unit_ride_lines.reverse_skins() (from build_skins.OUTFIT_VOICES) adds each character's Reverse skin; same unit
  = one row with both recordings (max 4). Link Joker Aichi 152 mapped. 37 fighters have ace lines; Kai 49 reaches line 188 (<= 199).
- Season 3 Misaki: build_skins.CROSS += (57, "Misaki Tokura", "rv_misaki_tokura_season_3") -> outfit of 57, hidden from the list,
  "a 57 1 96" row; both speak Misaki's lines (shared voice folder).
- Friends: build_rp_fighters.rp_voices(): Matt fills from ZERO Katsumi (Other unnamed/201), Tristen from ZERO Leon 116 + 14 ace
  lines (Leon incl. Reverse); ace_table("dd2_rp_fighters"); build_skins.voice_rows now also for mod dd2_rp_fighters (v rows 136-141).
  Hao / Harvey = retail full sets (nothing to add).
- 47-50 / 57 / 61 ace lines: build_ex_fighters.ace_voices() stages them in sets/fighters/_ace_others (+ ace_others.json with lines
  and rows); make_custom_fighter.other_fighters_lines() (ex_fighters only) packs the files and adds sound + lip rows;
  ace_table() adds their rows. append_sound_rows() helper split out of add_tables.
- A test run of B.ace_voices() was converting when this session ended (it is safe to re-run).
NEXT: (1) game closed: python -E -X utf8 build_rp_fighters.py --no-install, THEN build_ex_fighters.py --no-install (ex copies rp's
tables), then check: scratchpad-style check of fight_cardlink rows (every voice id -> sound row + lip row, incl. 47-50/57/61/59),
(2) install with the user's OK: quick_install.py --changed shared fighters dd2_rp_fighters ex_fighters (engine 10.6.187 already in).
(3) wait for Codex's VS framing mail (agent_mail/to_claude), check output/ex_vs_and_plate_check.png; (4) big cut-ins (cutinchr) next.

## 2026-11-16 ~19:45 INSTALLED (user OK, game closed): quick_install --changed shared fighters dd2_rp_fighters ex_fighters, pins OK
- Cut-ins: Codex's ex_action_cutin.py (approved look) CAPPED at scale 1.0 (user: "cap at 1:1"; Codex had up to 1.67x enlargement);
  it now reruns parts_head for Emi (the generic slicer had overwritten her head pages). Preview output/ex_cutin_capped_preview.png.
- ex_action_pose: exact-pixel VS paste (no mask), no-pose fighters drop the raw CardLink portrait. Codex framing (vs_offset /
  plate_eye_y) included. Rebuild order: ex_action_pose.py -> ex_action_cutin.py -> build_rp_fighters.py -> build_ex_fighters.py.
- Ace lines: 414 UniqueVoice rows / 38 fighters, 0 bad (incl. 47-50 / 57 / 61 carried by ex_fighters, bank 16, and Tristen 59).
- Untested in game. Open: Minami has only EX's "dummy" art; chara_mini uses standing figures (DD2 uses chibi); add-on not rebuilt.

## Tester pack 2026-11-16 (user: "make the tester pack with everything ... after the test we need to ship it to git")
- Add-on 1.8.9 (engine vt36 = title only) + EX Fighter Pack 1.1.3 (export_pack from sets: new VS / plates / pictures / cut-ins /
  faces, voices incl. line 141 files and 148+ files, outfits incl. Season 3 Misaki). Built against references/donor_dzbt12_1_3.
- NOT carried by the tester pack (the author's installer knows lines 1-147 only) -> do these in the git / upstream version:
  1. sound rows for fight lines 148+ (bank 16) and lip rows 148+ (their fanchars FIGHT_LINES / table_updates; ours: spec fight_lines)
  2. fight_cardlink.tbb UniqueVoice rows (build_ex_fighters.ace_table / mods/ex_fighters resources) - their tables never get them
  3. engine 10.6.187 skins.c "First check!" line 141 (their skins.c came from our PR #8; needs a PR / make_addon_engine hunk)
  So on a tester install: no ace ride lines and no "First check!", everything else yes.

## 2026-11-16 night: tester build slimmed + cleanup
- Pack 1.1.3 keeps only files that differ from the author's chars.json (addon_fighters.keep_changed: 7391 ours, 2431 identical left
  out); add-on voice updates skip pack fighters (14 files left: Kai 49 / Misaki 57). Sizes: add-on 335.6 MB, pack 392.3 MB,
  merged output/addon/VGDD2-Vintage-Addon-1.8.9-with-Fighter-Pack-1.1.3.zip 727.8 MB. Ace check 0 problems.
- Possible next shrink (not done, user asked): fighter pictures as lossless WebP and voices as FLAC, rebuilt at install.
- Cleanup: today's grids / logs in output/_archive/ex_fighters_20261116/ (paths above that said output/<file> are there now);
  add-on 1.8.6-1.8.8, pack 1.1.2, update 1.8.7->1.8.8 in output/_archive/addon_old_versions/. Nothing deleted.

## 2026-11-16 late: engine 10.6.188 + normal Chris / Takuto INSTALLED (user OK, game closed)
- Bug (user: Kenji / Christopher Lo silent): the voice base getter 0x14016c050 reads slot 1 (Yuki's base) for characters 58+
  (cmovb at 0x14016c12a), so card voice rows (ace ride lines) and premium ride / ability link cut-in voices of every fighter 58+
  played nothing. fan_fight_base_cb now writes the fighter's key into slot 1 of the call's stack table for 58+. Self test check
  "fight voice base 72". Add-on engine port = vt38 (make_addon_engine hunk on their vgdd2_engine.c), NOT rebuilt yet.
- Normal Christopher Lo 120 back from the parked sets; normal Takuto 153 = zero_skin_set.py "Other unnamed/118" 2 (eyes by hand,
  zero_skin_set now passes out=folder); PAIRS: Reverse Chris 94 / Reverse Takuto 115 are their outfits (hidden);
  OUTFIT_VOICES rv_takuto 118 skin 003; unit_ride_lines SKIN 118 = 002 (+ 003 via reverse_skins). 437 ace rows / 39 fighters, 0 bad.
- NEXT: tester pack (add-on vt38 + pack with 120 / 153) and the upstream PR (worktree authors_repo/wt-ex-dd2-fit, branch
  ex-fighters-dd2-fit on top of PR 11) are NOT rebuilt / not started. Still the known gap: navigator / menu voices for 58+.

## 2026-11-16 night: Takuto crash FIXED; Chrono ace line NOT playing in game (open)
- Navigator Change crash on normal Takuto 153 (WER: VGDD2.exe +0x25e6e4 = 0x14025e6e4, texture-by-name returned NULL): 153 had no
  mods/skins/active/153, and build_skins strips skinned numbers from ex_fighters, so none of his art was mounted. Fixed:
  activate(153, default) + quick_install (live preset mounts skins/active/153); build_skins.build() now activates every lib-packaged
  outfit fighter that has no active copy.
- Chrono 47 rode Chronojet Dragon 20002 (replay 20261116-232643_CPU.vgr: player fighter 47, deck 4x 20002, CPU Reverse Kai 61) and
  NO ace line played. Verified on paper (all fine): row 47 kind 13 cards 300/313/8021/20002 voices 0xf000093-95; sound rows
  0x10000093-95 inside always-loaded group 115; WAVs VO_047_FIGHT_148-150 in ex_fighters (PCM 48k mono 16-bit, same as 147);
  base getter slot 47 written after the zero stores, mid hook keeps flags; sk_voice_line leaves 147; card id compare = raw id.
  Chain: 0x140107250 (kind 13 normal ride / 16 if [+0x138] / 51 if [+0x178]; card = view_card id) -> 0x140113e60 (no filter) ->
  0x140114510 (side list obj+0x60 from loader 0x1401140b0, called by fight_ui_create) -> 0x14016c400 -> fight_voice_hook.
  Retail has NO kind-13 rows (its kinds: 0 padding, 19 Fated One rides, 49 G4, 15, 38, 51 ...): kind 13 is unproven in game.
- Ask the user: on that ride did Chrono say his normal "Ride!" line (= no row matched: kind / empty side list) or nothing
  (= matched, playback failed)? Has ANY fan ace line ever played (Kenji / Chris after 10.6.188)?
- Next: ONE log-only engine build (not in the add-on), game closed + user's OK: log at 0x1401073ba (side, card, kind, default),
  at the tail of 0x140114510 (line handed to 0x14016c400), and after the loader (each side's chara + row count). One ride, read log.
