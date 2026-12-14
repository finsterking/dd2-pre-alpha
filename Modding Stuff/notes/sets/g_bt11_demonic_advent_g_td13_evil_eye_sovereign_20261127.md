# G-BT11 Demonic Advent + G-TD13 Evil Eye Sovereign (C3 builder B, 2026-11-27) - IN PROGRESS

Test builds only, checked by the tools (vgsim, `VGSIM_G_TEST=1`). Nothing installed, nothing committed.

- **G-BT11**: folder `sets/g_bt11_demonic_advent`, mod `vintage_g_bt11`, ids **25501-25604** (001-104), SP S01-S36 =
  **25621-25656**, Re:01-03 = **25661-25663** (make_sp VARIANT_IDS; a Re: of a card no G set holds is skipped).
- **G-TD13**: folder `sets/g_td13_evil_eye_sovereign`, mod `vintage_g_td13`, ids **25701-25718** (Nubatama only, no SP).
- `g_ids_free.py 25500-25799`: free. Scaffold `new_g_set.py` on the CURRENT g_bt01 template (2026-11-27).
- Template traps removed: the G-BT01 LB4 line (named G-BT11/059 + 088 and G-TD13/059 + 088), the id comments; BT11's
  make_sp / fetch_images got BT10's Re: handling. fetch_images (both): a JP img "...up" (errata face) is fetched without "up"
  (S21 / Re:03 Noroi = G-TCB01/013's errata).
- DingDongDB: 143 BT11 codes (104 main + 3 Re: + 36 SP), 18 TD13. Faces 286 + 36, 0 errors.
- Super import (template): BT11 132 imported / **37 flagged** / 26 hidden / 091 not in the Super pool; TD13 12 / **5 flagged**
  / TD13/001 "kind count differs" (whole card by hand).
- Name parts used in texts: Amon, Witch, Seal Dragon, Shiranui, Alfred, Blaster, Blaster Blade, Chronojet, Altmile, Blademaster
  (Super part 773 not in ours: check name_parts before the build lands).

## Hand pass (2026-11-27 ~04:45)
- Pieces used: their cond 369 count 4 = "during your turn" -> 1011 (G-BT12 `_YT`); event 302 = a unit dominated by you attacks
  (retail D-SS09/002#1), 300 = your G unit Strides (D-SS09/001#1), 308 = dominated attack hits; 951 blazing, 961 rested by its
  owner's ability, 958 into your soul (any cause), 63 / 83 your other unit / rear-guard attacks, 346 your rear-guard rests,
  425 opponent's unit placed on RC by an effect. Result conditions (vgsim RESULT_CONDS): 33 did not call (032), 80 put into soul
  (027), 132 stood (058), 28 put into the deck (044); "you may draw. If you do" = the optional flag 0x10000 (023).
  Cond 45 = "this ability CALLED a card", not "the step did something".
- TD13/001: make_specs `zip()` dropped the Dominate paragraph (vt.jp joined the Stride reminder onto #1) -> restored in the spec
  by hand (#2 reminder = STRIDE_TEXT, #3 = Super 16530#2).
- Text rows parked (`g_parked_abilities.json`, 11 + 4 SP copies): 002 #1 (914 by bound grades), 005 #1 (936 alt Stride
  cost), 018 #1 (982 dominate to your GC), 029 #1 (983 original power + sub-event 28), 033 / 034 / 064 (912 per opponent's
  open RC 8193 / 8194; 034 also part 773 Blademaster), 037 #0 (985 opponent's names / clans), 040 #1 (938 SC per soul),
  083 #0 (sub-event 27 stand by effect), 104 #0 (988 must be chosen).
- INEXACT (labelled): 019 #1 (63: own units only), 035 #2 (425: any card / your turn), 038 #1 (+5000 once, not per grade),
  043 #0 (958 any cause), 052 / 055 #1 (346 any rest), 053 #1 (961 own ability too); TD13/004 #1 (83).
- Row scan (`output/c3_builder_b/scripts/c3b_row_scan.py`, built rows): chooser misses 0, Super numbers left 0; Super-shape CC
  048 #1 / 049 #0 / 028 hidden #3 -> retail CC shape; 12 name checks on 0x20001 are all "a vanguard with" (the six heart texts
  already read 0x360006). Super "bind the top card" = a select on 0x190001 (grade 1 = count) picks NOTHING in vgsim ->
  096 / 098 / 099 re-shaped: look (9) + choose from 0x1A + bind (49), the "that card" check on 0x1b.
- Keyword markers (`c3b_kw_markers.py`): Darkness 55 on 009 / 010 / 022 / 041 / 042 / 093, Dominate 21 on 018, Brave 57 on 050.
- fix_texts: "[{CB:1}]‐card with" (U+2010) bracket slip (031 / 035 / 044 / 063), 048 "[Shield] ＋10000" -> {SHIELD}10000.
- name parts BEFORE the build (`c3b_parts_precheck.py`): G-TD13/002 Hermit (JP 密言忍仙) -> not-line; then 0 findings.

## Shared edits (one spot each, commander told)
- vgsim event 302: `engine.py` `_attack_events` fires it only for a dominated attacker, `dominated_attack` fires it to the
  dominating player (exe 0x1402d65f9 gates on card +0x320 bit 12 = the bit `dominate_act_update` reads). Test
  `tests/test_dominated_302_20261127.py` (2 OK); `test_interp.AttackEvents` updated (302 not on a normal attack). Suite 967 /
  6 standing failures. G-BT12/016 / 035 / 036 (builder A) need a rerun.
- `donor_modtool/modtool.py`: G-BT11/102's ILLUST path hash h1 0xD98AA8E4 = a stock file (pack 44, other h2) -> "hash
  collision" stopped the build; now an ILLUST collision only skips that texture with a WARNING (102 has no oval art).
  INSTALL BLOCKER for 102 until the archive writer can hold two entries with one h1.

## vgsim gaps found (for g-engine)
- A dominated attack is resolved at once with no battle record: cond 140 ("the attack hit a vanguard") is false there, so
  020 #2 Utsuroi (308 + 140) never returns in vgsim (exact in the row).
- Visual: S21 / Re:03 (Noroi) EN faces carry the UPDATED stamp (official EN images are the errata faces) -> real old scans
  needed (feedback: Cardfight wiki scans first).

## RELEASE REPORTS (c3-builder-b-2, 2026-11-27 ~12:00; light lanes only; checked by the tools, nothing installed)

### G-BT11 Demonic Advent 0.1.4 (output/test_mods/vintage_g_bt11)
- Build 0.1.4 (05:53, run 20261127_055305). **Collision WARNING lines (1):**
  `WARNING ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc: hash collision for new path ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc: illustration left out`
  -> INSTALL BLOCKER until bug-desk-3's archive-writer fix (two entries per h1 0xD98AA8E4 / stock pack 44).
- Audit re-run 09:36 (light) + `draft_verdicts.py --force`: 346 verdicts, **323 ok / 23 INEXACT** (labels unchanged). Changed: 099 #2
  "binds nothing" -> "looks at the top 1 ; binds Blue Dust" (the look + choose + bind re-shape works), 098 #0 text only.
- Fights re-run 11:40 (light, -j 1, run 20261127_114014), same as 06:04: name_parts 0, coverage 346/346, negatives 17 / 0 failed,
  **6000 fights 0 crashes**, never completed 15 (all parked rows), text gate PASSES (15 parked), scenario 63 findings 0 new.
  Unknown codes cond 733 x9 / 393 x4 come from other sets' cards (row scan: none in BT11). Gate line:
  `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.
- Probe `c3b_bt11_td13_probe.py` (log output/c3_builder_b/bt11_td13_probe_20261127_1124.txt): 10 checks, 9 OK. Only FAIL = U020
  dominated hit (vgsim gap: a dominated attack has no battle record, cond 140 false; the row is exact) - for g-engine.
- Faces: S21 / Re:03 wiki scans are in the source but NOT in 0.1.4 (they come with the next build).
- DZ-BT13 clash scan (`c3b_clash13_scan.py`, built rows vs his blocks events 950-999 / actions 920-969 / statuses 650-674 /
  conditions 1500-1549 / keyword 46): action 948 (gunits.c) 028 #4; event 951 071 #2; event 958 043 #0 + S26 #0; event 961 053 #1.
  -> BT11 needs a rebuild after g-engine-2's renumber. G-TD13: NONE.

### G-TD13 Evil Eye Sovereign 0.1.1 (output/test_mods/vintage_g_td13)
- Build 0.1.1 09:22 (light, run 20261127_092206): 18 specs, 0 visual findings, exe checks 0, **0 new findings**; standing (as last
  run): fix_texts 1 (001 EN 4 / JP 3 paragraphs), vgsim_shapes 1 unseen, vgsim_describe 7 strong concept mismatches, scenario 6
  flagged. **Collision WARNING lines: none.**
- 002 fix in (hand_encodings.py end): #0 text row, #1 the G guard call row (event 311 + action 299). Audit 10:16 shows 002 calling
  itself to GC and returning to the G zone face up; the 0.1.0 scenario KeyError on 002 is gone.
- Verdicts: 26, **25 ok / 1 INEXACT** (004 #1, event 83). --force had reset 001 #2 (Stride reminder) to INEXACT: restored by hand to
  ok; 013 #1 draft showed the G guardian lines first -> rewritten by hand (Matsuba pays discard 1, the vanguard cannot be hit).
- Fights 09:55 (light, run 20261127_095547): name_parts 0, coverage 26/26, negatives 2 / 0 failed, **900 fights 0 crashes**, never
  completed 1, text gate passes. Gate line as BT11.
  - Never completed: 007 #0 Genkai (302 + a Shiranui vanguard). TD13's dominators are 001 Kingoku Tenbu / 004 Jaken Myouou, never
    Shiranui, so the condition is false in these decks. Probe G007: Shiranui vanguard (005 Oboro) -> +2000 and draw; non-Shiranui ->
    nothing. Row is right.
  - Unknown code: "delayed row held by a card that moved since: not run (as the game)" 005 Shiranui "Oboro" x377 (as the game).
