# Touken Ranbu bugs from the alpha tester (2026-12-06, "Touken Ranbu Error Report.docx", 24 screenshots)

Source: C:\Users\finst\Downloads\Touken Ranbu Error Report.docx (screenshots matched to the notes by order in the file).

| # | Card(s) | Report | Status |
|---|---------|--------|--------|
| B1 | Horikawa Kunihiro Toku G-TB02/016 (+S04), Horikawa Kunihiro -Hanamaru- G-THD01/011, Urashima Kotetsu G-TB02/027 | Nitou Kaigan fires when it boosts ANY unit (should be <<Touken Danshi - Uchigatana>> only) | open |
| B2 | Mutsunokami Yoshiyuki Toku G-TB02/025 (+S05) | CONT Shinken Hissatsu "can attack from the back row" does not work | open |
| B3 | Yamanbagiri Kunihiro Toku G-TB02/026 | confirm box has no text (box works) | open |
| B4 | Yagen Toushirou Toku G-TB02/041 | Shinken Hissatsu boost AUTO fires when boosting a unit WITHOUT Shinken Hissatsu | open |
| B5 | Jiroutachi G-TB01/015 | 2nd CONT (cards in hand grade +2 while paying Stride for a "Taroutachi" G unit) does nothing | open |
| B6 | Tsurumaru Kuninaga Toku G-TB02/005 (+S02) | ACT pays the cost but calls nothing | open |
| B7 | Hizamaru G-TB02/015 | +2000 works, the granted AUTO (stand on a grade 3 drive check) does not | open |
| B8 | Nihongou G-TB02/006 | no power from the skill; the no-sentinel guard restriction works | check: GB gate, may be fixed by 1095 (1.8.46) |
| B9 | Hirano Toushirou -Hanamaru- G-THD02/018, Mutsunokami Yoshiyuki -Hanamaru- G-THD01/018 | hand CONT "grade 3 for a Hanamaru Stride" works for ANY Stride | open |
| B10 | Jiroutachi Toku G-TB02/012, Taroutachi Toku G-TB02/013 | as Legion mate the "when this unit attacks" skill does not work | likely NOT a bug: the mate does not attack (only the leader does) |
| B11 | Namazuo Toushirou -Hanamaru- G-THD02/013 | choice CC1 / SC1: only SC1 works; menu shows words, not icons | open |
| B12 | Akashi Kuniyuki -Hanamaru- G-THD02/004 (G guardian) | on place: no shield, no counter charge | open |
| B13 | Yamatonokami Yasusada -Hanamaru- G-THD01/014 | blank confirm screen (put into soul); skill works | open |
| B14 | Iwatooshi -Hanamaru- G-THD01/004 (G guardian) | on place: pays the cost, no shield | open |
| B15 | Tsurumaru Kuninaga -Hanamaru- G-THD01/002 | ACT pays, the chosen rear-guard gets no power | open |
| B16 | Jiroutachi -Hanamaru- G-THD01/020 | AUTO: no power with a face-up "Taroutachi -Hanamaru-" on VC / in the G zone | open |

## Findings (card-fixer, 2026-12-06)
- B1 / B4 (and Yamanbagiri Toku G-TB02/026): "when this unit boosts a <race / keyword> unit" was imported as a step-0 CONDITION
  kind 5 on zone 0x2b0000 (the boosted unit) + filter (7 race 43 Uchigatana / 8 keyword). In game it passes on ANY boost.
  vgsim filters the boosted unit (interp _zone_cards hi 0x2B, "inferred") so it never saw this. Likely the exe appends the
  boosted unit after the query, like target_collect case 32 does for the attacker (ATTACKER_HI): filters never tested. Not yet
  confirmed in the exe. Retail never does this: "boosts a X" = a TRIGGER filter on the event-7 trigger (D-BT02/018 filter 1
  card id, D-BT11/099 filter 2 name part). Same shape in ~18 of our G rows: G-BT05/087, G-BT08/048, G-TD12/009, G-CHB02/058,
  G-BT12/054, G-BT13/058, G-BT13/097, G-CB04/037, G-CB05/036, G-CB06/037, G-CHB01/068, G-TCB02/041, PR/0489 + the Touken four.
- B10: likely correct play (a Legion mate does not attack).
- Every bug here = a vgsim test that is red the way the game is + a "why vgsim missed it" line (vgsim-lead owns vgsim).

## B1 / B4 fix (card-fixer 2026-12-06 ~05:30) - data done, NOT built yet
- vgsim-lead confirmed: target_collect hi 0x2B -> 0x1400b34de (booster exists -> attacker) appended after the query, unfiltered.
  Red test: vgsim.tests.test_touken_alpha_20261206 (VGSIM_POOL=author), 41 cards on I:.
- scratchpad patch_boost_2b.py (--write): 39 super_hand.json rows + G-TD12/009 hidden row by hand. Step-0 0x2B condition ->
  its filter pairs on triggers[0] (retail way: trigger filters test the boosted unit for events 7 21 28 41 43 121 160), slot ->
  kind 0. G-BT13/089: filter cleared only (trigger has "Yasuie"). Effect / step-1 checks of the boosted unit -> zone 0x1000B
  (your other unit in this column; retail uses it 56x): G-TB02/016 + S04 effects[1], G-BT13/097 steps[1].conditions[0].
- G-RC01/032 = copy of MB/041 (pr06): rebuild pr06 before g_rc01. G-BT12/040 #0 CONT ("during the battle this unit boosted a
  thunderstrike unit") PARKED: no trigger to carry the filter.
- Rebuild: output/addon/rebuild_boost2b_sets.py (21 sets, g_rc01 last) under lane heavy, after the testers' 1.8.46 rebuild.
- B2 FIXED in data: G-TB02/025 #0 + S05 #0 action 54 (status 26 can INTERCEPT from back row) -> 21 (can attack from the back row;
  retail CONT 21 on 0x210000: D-BT05/T01, D-LBT04/006, DZ-BT06/044). Only these two of ours had 54 on "attack" text.
- B8 / B12 / B14 / B15 / B16: vgsim-lead: all fail only on their action-918 part = the 918-dead engine before vt109 (12-05 15:33).
  If the tester's pack is older than 1.8.45, they are already fixed. Asked the user which pack the tester played.
- User 2026-12-06: the tester played 1.8.45 or newer -> B8/12/14/15/16 are REAL (918 fix was in). vgsim-lead digging.
- B3 / B13 (blank confirm box): select mode 0x20 = Yes/No check window; its text comes ONLY from check_window_card_msg
  0x1400c0430 (hard-coded card id switch -> fight_msg(fight_res(), 0xd, line); default returns 0 = empty panel). 78 rows / 73 of
  our cards (G-CHB03 16, G-BT11 9, G-BT08 8, G-BT06 7, MB 5 ...) show an empty box. PLAN (engine, after bf-removal lands): detour
  0x1400c0430 (sole caller check_window_open+0xe8 at 0x1400c0e58): original != 0 -> keep; else return fight_msg(.., 0xd, a
  generic line) -- pick the line from fight_common_msg section 8 texts. Alternative per card: 0x10004 two-option choice + spec
  "choices" (D-SS11/SEC06#0 shape), 78 rows of labels.
- B9: Hanamaru triggers (G-THD01/018, G-THD02/018) = CONT(hand) action 206 amount 3 replace_value 531 (name part "Hanamaru").
  The exe's 206 evidently ignores replace_value -> any Stride. Needs an engine piece like 1971 (name part 531 on the striding G
  unit's request) -> engine round after bf-removal lands. vgsim must ignore replace_value on 206 too (vgsim-lead).
- B5: Jiroutachi G-TB01/015 #1 = gc1.c 1971 (status 622), in the installed vt113, self test green, id list {29008} matches
  G-TB01/008 on I:. Cause NOT found yet (vgsim-lead digging). Extra gap found: Taroutachi -Hanamaru- G-THD01/019 (28419) is a
  "Taroutachi" G unit and is NOT in g_gc1_taroutachi_gunits -> add it in the same engine round.

## Round 2 (card-fixer 2026-12-06 ~08:00) - data done, rebuild running (rebuild_boost2b_sets.py, 25 sets)
vgsim-lead red tests: B5, B7, B9, B11 (shared notes local_53a7c664.../touken_alpha_vgsim_20261206.md). scratchpad
patch_b7_b9_b11_gb.py --write = 67 rows in super_hand.json (3 nested hidden rows by their "from"):
- B7: RC rows "your drive check reveals" on event 269 (THIS unit's drive check) -> 303, high half kept: G-TB02/015 #1 (+S05?),
  G-CB03/022 #1, /030 #0, /035 #1, G-CB05/S34 #1.
- B9: action 206 + name -> 1973 replace 2 (gc1.c g-gaps-5, already in the engine): G-CB06/027, /029, G-THD01/018, G-THD02/018.
- B11: CC on target 1 (exe ignores the amount -> nothing) -> select 0x70003 N<<16|1 + CC on 0x1B0000+s (28 rows, G-BT13 / BT14 /
  CB07 / EB02 / THD02).
- NEW, same class: 30 GB rows (kw 15/16/31) still had the extra "face-up G zone >= N" condition on I: (one short of GB):
  G-BT10 x9, G-BT12/004, G-BT14 x11, G-CHB02 x6, G-TD15/008, MB/075 -> kind 0.
ROOT CAUSE of B11 + the GB rows: donor_modtool.build_ability applies _gb_single_gate + _cc_on_selected (ours), the author's
installer modtool has neither, and the add-on ships specs -> like the EOT miss. Data now carries the result; a real fix =
make_tester_addon mirrors donor_modtool's build rules (follow-up).
- B5 (Taroutachi -Hanamaru- 28419 into gc1.c g_gc1_taroutachi_gunits + interp.TAROUTACHI_GUNITS) = engine round after bf-removal.
- B6 open (vgsim gap). B8/12/14/15/16: need a DD2_TRACE_WAKA build + one play of B15 (user's call).

## Engine round vt117 / vt118 = 1.8.47(-T) (card-fixer 2026-12-06 ~09:00) - vt117 BUILT, self test 0 failed, NOT installed
- On bf-removal's vt115 (Buddyfight removed). make_addon_engine.py: vt117 / vt118, 1.8.47(-T).
- gc1.c install_gc1_check_window: detour check_window_card_msg 0x1400c0430 (14 bytes). Original text kept; request text of its
  own kept (+0x278, or (+0x14,+0x16) with line > 0); else fight_common_msg sec 8 line 3 'Apply the ability of "<card>"?' with the
  name as argument 0x1e (card_deck_name(card+0x18) -> sub_1402ba480(0x1e, name), as the exe's D-LBT01/118 line 2); no card ->
  line 5 'Paying the cost?'. Fixes B3 / B13 and the other 71 cards with a mode-0x20 confirm. 5 self-test lines.
- gc1.c g_gc1_taroutachi_gunits += 28419 (B5) + self-test line. vgsim interp.TAROUTACHI_GUNITS += 28419 DONE (test_b5 green;
  bf-removal lands tools/vgsim).
- vt117 sha1 c29e9d4bbc4eae0855d6d00eaccb6d43e2c5eb2b, 0 "buddy" strings. User said "Not now" to the 918 trace (B8 group parked).
- Next: set rebuild (25 sets, tab c3) -> 1.8.47 scripts (copy make_scripts_1_8_46.py) -> pack + I: install (ask AI lead /
  bf-removal first) -> bugtests incl. test_touken_alpha_20261206 + test_gb_shape -> testers' 1.8.47.
- B8 group, no-game route (user 2026-12-06: "dont wanna open the game"): vt117 rebuilt (sha1 769f6902...) with gc1.c 918 player =
  OWNER(source record c), a only as fallback (was: required OWNER(c) == a), mismatch logged; the "918: nothing (...)" note is
  ALWAYS on (30 lines/session, no WAKA build) so normal play names the failing check. Self-test marker for vgsim AZ918_CTX_MARK
  kept. NOT proven to fix it (if a == owner == 0 the cause is elsewhere: c NULL at effect index 0, or the count query). Asked
  vgsim-lead to run vf42 -> effect_dispatcher in the Unicorn exe oracle for B15 (player 0) = the real no-game trace.
- Commander's Buddyfight leftovers (2026-12-06), in for 1.8.47, not built: make_tester_addon drops nation 19's 8 text rows (72 collab
  rows stay, assert 72); addon_install race3 line dropped (no card uses it), nation_icons_step KEPT (all 10 collab flags, sprite
  index order used by his collabnat.c); name_part_mod_jp.h 32 dz_tb_buddyfight lines out (both trees). The 1.8.47 chain rebuilds
  the engine + install-addon.exe (memory addon-exe-freezes-installer).
- 09:10 set rebuild DONE (25 sets). New finding PR/0489: moved trigger filter 0x20008/22 + 8/23 = "keyword 22 OR 23" (join 2) ANDed
  on a trigger -> two trigger records (join 2, index 1; DZ-BT08/038 Cephis), pr06 rebuilt again.
- 1.8.47(-T) BUILD + I: INSTALL handed to adopt-1333 (local_871077f6), who moves the packs onto the author's DZ-BT13.3.3: one
  install. Bugtests to add: test_touken_alpha_20261206, test_gb_shape_20261206, test_gb_cond_1095 (VGSIM_POOL=author).

## 2026-12-06 afternoon: 1.8.47-T on I: still red (4 of 12 tests) — why, and the fix for 1.8.48
- On I: (VGSIM_POOL=author): B1/B4 6 cards, B9 4, B11 CC 16, GB gate 27 still wrong. The super_hand.json patch only reached rows
  whose final ability comes from super_hand: 10 rows come from hand_encodings.py / g_gaps_rows.py (they win), and the CC / GB rows
  were only fixed by donor_modtool's _cc_on_selected / _gb_single_gate in OUR build. The add-on ships specs, and the author's
  installer has neither rule.
- Fix 1 (bench_ccgb/addon, NOT pushed yet): make_tester_addon.pin_rule_fields copies the rule fields of our built row into the
  shipped spec's "set"; gate_rules_mirrored stops the build when donor_modtool.build_ability calls a rule not in MIRRORED_RULES.
  Gate on a built add-on: output/addon/check_ccgb_1_8_48.py <add-on folder> (1.8.47-T: 562 of 597 unpinned, all 12 sampled bad
  rows flagged; with the pin on the 1.8.47-T specs: 0 unpinned, 0 misaligned).
- Fix 2 (source, done): B9 -> action 1973 replace 2 (531 / 217 / 406) in g_thd01, g_thd02, g_cb06 hand_encodings.py;
  B1/B4 -> trigger filter + condition true in g_bt09, g_td14, g_thd01 hand_encodings.py and g_bt14 / g_eb02 g_gaps_rows.py.
  G-BT12/040 CONT still parked.
- Next: after the 13.3.4 session's make_tester_addon set lists: bench push, rebuild g_bt09 g_bt14 g_cb06 g_eb02 g_td14 g_thd01
  g_thd02 (+ reprint sets), then tell adopt-1334 (local_d3233319) to build the testers' 1.8.48 once.
