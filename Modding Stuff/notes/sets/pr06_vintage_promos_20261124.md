# VINTAGE-PR06 — G-era promos (pr06-promos session, 2026-11-24)

Set folder `sets/pr06_vintage_promos`, mod `vintage_pr06` (priority 21), TEST BUILD ONLY in `output/test_mods/vintage_pr06`.
Source list: the user's "G" rows of `notes/sets/promo_list_user_20261124.tsv` (158 names).

## Counts (build 0.1.3, 2026-11-24)
- 158 names: 143 specs built, 14 list-only (already ours / retail), 1 parked (Mikazuki).
- 143 cards: 128 normal units, 12 G units, 3 triggers. Faces 143/143 (official JP PNGs; EN = JP face where no EN printing).
- Abilities (coverage.md): hand 165, approx 1 (MB/047: +1000 even if it could not move), TEXT ONLY 35 (all 35 with a reason in
  _data/parked.json, the g_parked_abilities.json format: the coordinator can merge it; the shared file is not edited here).
  PR/0394 Soniccgal #0 went back to text only in 0.1.3: the Super mod's own row for it is another card's (intercept +10000 shield).
  0.1.0 had 47 text-only; hand rows since: Time Leap x3 (MB/052, PR/0479, PR/0486: time_leap.py grant; 0479/0486 call to
  this unit's RC = action 174 + place 20), PR/0703, MB/082, MB/075, MB/078, PR/0443 (Harmony), PR/0445 (place 3), MB/047 (approx);
  text fixes let MB/083, PR/0703, MB/044, PR/0749 pair with their Super rows (G guardian header = icon {i:60}).

## Pipeline (all in sets/pr06_vintage_promos/_data)
1. `fetch_pages.py` -> ddb_pages.json (DingDongDB page per name via Super's code; HAND_PAGE for the 7 no-Super names).
2. `pick_codes.py` -> codes.json (PR printing: JP plain, else EN; else product code MB/0xx). Clash check vs carddb + mods +
   test_mods + every set spec: 0 clashes.
3. `make_specs.py` -> cards/<clan>/*.json; ids pinned in ids.json (27301+ in list order, append-only).
4. `fetch_images.py` faces; `import_super.py` drafts (cd tools); then `tools/mod_pipeline/run_set.py pr06_vintage_promos VER`.

## Codes found by hand (no Super data)
Leizbau MB/062, Knight of Corruption Keabar MB/083, Knight of Heavy Strike Dibatere PR/0588, Pirate King of the Roseate
Twilight Nightrose PR/0686, Imbrian Dragon PR/0703, Chouchou Parral PR/0704, Mousu PR/0751 (DingDongDB's official EN name is
"Demon Stealth Beast of Reckless Hunger, Mousu"; = D-PV01/084).

## Errata'd cards: printed (old) text
PR/0354 Lost Age Dragon (old: Stride + one AUTO, no ACT/CONT), PR/0739 Hopping Balloon, PR/0740 Dewey (shield 10000, not 15000):
text from the HD old-text scans B:\Cardfight Vanguard\Hd Cardfight logos\Updated Removed Erratas\PR (PR-0152EN / 0452EN / 0449EN),
which are also their EN faces; JP faces = the original printing (DingDongDB img without "up").

## List only (not rebuilt)
PR/0269, 0299, 0300, 0301, 0302, 0312, 0316, 0318, 0319, 0321, 0326, 0337 (sets/pr_vintage_promos, vintage_pr);
Stealth Fiend Lake Diver G-TCB02/048 (booster card, vintage_g_tcb02); Dragon Undead Skull Dragon PR/0021 (retail).

## Open questions
1. Mikazuki Munechika (Grade 2) = PR/0320, a vanilla Touken Ranbu grade 2 (10000 / 5000). Our game has no Touken Ranbu clan:
   PARKED (make_specs.PARKED). Build it when a Touken Ranbu clan exists, or as clan-less?
2. Mousu: the user's name "of Tyranny" vs the official "of Reckless Hunger": the spec uses the official name.
3. Shop tile for VINTAGE-PR06: after the author's 3.0 tiles 72-76 (donor_3_0_id_move.md) the add-on tiles shift: coordinator.
4. EN faces: JP-only promos show the JP face in EN; real EN scans (Cardfight wiki API) for the ones with EN printings
   (e.g. PR/0345 = PR/0231EN, PR/0526 = PR/0278EN: DingDongDB only had 125 px EN images) are a later pass.

## TEXT ONLY rows left (34) - need new engine pieces or their Super numbers decoded (not done here: no engine edits)
- MB/037 #0 (filter 9 value 0x2f800000 is not a card id (a Super-only meaning: G sentinels' 0x2000002))
- MB/051 #1 (numbers our cards never use: action 935)
- MB/063 #0 (event 499 with filter 9 0x7800031d: no mapping (EV499; sub-event 0); filter 9 value 0x7800031d is not a card 
- MB/064 #1 (action 905 amount 131073 / None: no mapping)
- MB/068 #0 (action 905 amount 1 / 1: no mapping; action 905 amount 2 / 1: no mapping; action 905 amount 3 / 1: no mapping
- MB/071 #0 (numbers our cards never use: event 472)
- MB/077 #0 (action 912 in a CONT: amount 4097 per 0 cond_kind 0x10007: no mapping)
- MB/080 #1 (filter 9 value 0x37000000 is not a card id (a Super-only meaning: G sentinels' 0x2000002); numbers our cards 
- MB/084 #1 (numbers our cards never use: action 1203)
- PR/0270 #0 (steps[2].effects[0].cond_grade = 6000 is a Super G card id)
- PR/0335 #1 (event 499 with filter 9 0x780002fa: no mapping (EV499; sub-event 2); filter 9 value 0x780002fa is not a card 
- PR/0372 #0 (numbers our cards never use: action 911)
- PR/0396 #0 (numbers our cards never use: action 914)
- PR/0397 #1 (numbers our cards never use: action 938)
- PR/0480 #0 (action 905 amount 1 / -7: no mapping)
- PR/0480 #1 (numbers our cards never use: action 935)
- PR/0576 #0 (numbers our cards never use: action 1302)
- PR/0578 #2 (numbers our cards never use: cond 1331)
- PR/0582 #1 (numbers our cards never use: action 1302)
- PR/0651 #0 (numbers our cards never use: action 1301)
- PR/0660 #0 (numbers our cards never use: action 1304)
- PR/0661 #0 (numbers our cards never use: action 1315)
- PR/0662 #0 (numbers our cards never use: action 1311)
- PR/0662 #1 (numbers our cards never use: action 1312)
- PR/0685 #1 (numbers our cards never use: action 1318)
- PR/0686 #1 (cond 808 subject_value 4 count 3 cmp 1: no mapping; numbers our cards never use: action 1317)
- PR/0686 #2 (numbers our cards never use: action 1327)
- PR/0692 #0 (event 499 with filter 9 0x78000219: no mapping (EV499; sub-event 0); filter 9 value 0x78000219 is not a card 
- PR/0694 #0 (numbers our cards never use: action 1207)
- PR/0713 #1 (numbers our cards never use: action 1203)
- PR/0739 #0 (event 499 with filter 9 0x78000203: no mapping (EV499; sub-event 0); filter 9 value 0x78000203 is not a card 
- PR/0740 #0 (event 499 with filter 9 0x78000203: no mapping (EV499; sub-event 0); filter 9 value 0x78000203 is not a card 
- PR/0750 #1 (numbers our cards never use: action 1371)
- PR/0750 #2 (numbers our cards never use: action 1373)

Groups: their newer keyword actions 1203 / 1207 / 1301-1327 / 1371-1373 (G-BT10+ era, none of our G sets uses them yet:
Ritual-call, deck-top look, gift-like effects, G guardian alt costs); heal-trigger "discarded for a G guardian" (0x78000203:
PR/0739 / PR/0740) and "removed for G assist" (PR/0335) have no event of ours; "cannot be locked" / "cannot be called to RC"
(their 935) have no native status found; MB/037 / MB/080 use their keyword filters (Eradicator cost, Wave / Resist).

## vgsim (0.1.3, final run 2026-11-24 20:37, tab "pr06: build 0.1.3")
- check_refs OK, visual 0, name parts 0, scenario 204 abilities / 0 negatives failed, 3100 + 3100 fights 0 crashes,
  39 of 236 AUTO / ACT never completed. vgsim_coverage (now this mod's 143 cards only): 234 / 236 row codes mirrored; not
  mirrored: MB/055 Learning Angel cost 16, PR/0672 Scope Sailor filter 0 (vgsim gaps, the rows came from the Super mod).
## vgsim (0.1.1 / 0.1.2)
- check_refs OK; visual 0 findings; name parts 0; scenario 204 abilities: 0 negatives failed; 26 "missing" effects on forced
  boards (list in output/vgsim/pr06_vintage_promos_vgsim/runs/<latest>/vgsim_checks.log) - leads for the next pass, several are
  scenario-board limits (no target), not proven bugs.
- PR/0392 #1 "from drop" flagged by the row check: false positive (filter 908 = previous position, gc1.c test build).
- MB/052 ACT set once per turn (flags 1) so check_refs accepts the 0x6B grant; no play change (its cost binds this unit).
- Fights 0.1.2: 31 generated decks (gen_vintage_pr06_*; no printed PR06 lists), 3100 + 3100 Legion-pass fights, 0 crashes;
  40 of 236 AUTO / ACT never completed (hunt_report.log: mostly LB / vanguard gates the generated decks never meet).
- Fight note "delayed row held by a card that moved since: not run (as the game)" on PR/0392 / MB/039 / MB/065: all three are
  Hollow's "retire it at the end of turn"; when the unit already left the RC there is nothing to retire: correct, not a bug.
- describe: 29 STRONG lines on encoded rows; spot-checked: most pair a word in the trigger / cost ("retired from RC", "deck bottom"
  as a cost, "turn face up" G zone costs) - quirks; PR/0394 was real (fixed above). Not every STRONG line was opened.
- Of the four checks: describe + visual ran (run_set); autoplay diff needs the game's effect logs (never run here: no game);
  oracle not run.

## G test engine pieces these rows use (DD2_G_TEST / test-build numbers; the pack needs the G test engine or Tristen's pack)
action 914 + filter 905 (tleap.c: MB/052, PR/0479, PR/0486), event 918 / action 918 / 919 (gc1.c), condition 1077 (gc1.c, not
hit), filter 908 (gc1.c previous position), filter 912 (REST / STAND), event 946, event 913 (gbt01.c), condition 1000 / 1011
(installed mod engine) - scan of the built rows, 0.1.2.

## Faces
JP: official cf-vanguard.com PNGs (350x510) for all 143. EN: HD English scans for PR/0660 + PR/0661 (user's folder
B:\Cardfight Vanguard\Hd Cardfight logos\Cards\Vintage PRs), old-text scans for PR/0354 / 0739 / 0740, the JP face for the rest.
