# G guard by glow + pick instead of the G GUARD button: plan (2026-11-22)

Investigation only: the exe was read with vgre and our engine source was read. Nothing was built, installed or run in game.
RE = `python -E -X utf8 authors_repo/VGDD2-Fan-Mod/re/vgre.py --exe "I:/Dear Days 2 Modded/VGDD2.exe" <cmd>`.

## 0. Correction first: Twincast's drop ability is not an ACT

DZ-BT03/043 Protection: Twincast (card id 6741). Its rows, decoded with the vgsim card db:
- #1 = kind 4 order, keyword 17 (Regalis Piece). It is played from the HAND during the guard step. The guard request lists it the
  same way as a Blitz order (see 2).
- #3 = **kind 2 AUTO**, circle 9 (drop), event 111 ("your unit is attacked"), cost `[remove this card from drop]`, action 321.
  So the game shows its "activate? / pay the cost?" **AUTO prompt**. It does not use a glow-and-select ACT.
- So the drop card during the opponent's attack is the same mechanism our native G guard used: an AUTO row in another zone,
  fired by a battle event. For G guard that is circle 22 + event 311 + action 299. It is not an ACT.
- Drop-zone ACTs do exist: 90 retail rows have kind 3 with circle 9 (Monster Frank BT01/037, Fire Regalis DZ-BT06/020 #3, ...).
  The game only offers them in the **main phase** (see 1).

## 1. How the exe offers ACTs (main phase only)

- Request builder 0x1401277e0, switch case 6 (0x140127909): calls main_phase_requests 0x14012e950 and sets request type `[req+4] = 3`.
  Only this case builds the ACT list.
- ACT list 0x14012fd70 (only caller 0x14012eae1):
  - loops over every card of the fighter (0x140135970);
  - for every row whose kind is 3 (vf 0x28) and whose vf19 `ability_can_activate` 0x1400ac6d0 says yes, it sets
    `req+0x62b0 + slot*0x3a + 6 = 1` (the card's "ACT usable" flag) and `+8+row = 1`;
  - there is no zone limit, so a G zone card would pass too.
- ability_can_activate 0x1400ac6d0:
  - vf2;
  - for kind 3 only, vf15 at 0x1400ac715 = `cont_zone_check` 0x1400b03f0, which uses circle_check 0x140312ca0;
  - vf20, then step-0 conditions (vf29), then costs payable (0x1400ac100).
  - **It has no turn or phase test.** Timing comes only from WHICH request builds the list.
- Glow: user ctrl 0x14015e9e0 runs when the request type at `+0x14c` is 3.
  - It calls 0x14012e670(req, 6) to get the cards with byte 6 set, then `card_border_set` 0x14034b340 (calls at 0x14015ebca / 0x14015ed92).
  - The border goes on the card itself. Exceptions: soul 0xa → the vanguard; drop 0xb / bind 0xe → the pile's top card
    (fighter_pos_card); 0x13 → the order pile; 0x19 → skipped.
  - card_border_view 0x140341e50 plays EffectCtrl row 186 = `eff_fight_frame_0001` (blue) in view slot +0x658.
- Regalis Piece / drop ACT glow + select = this same path: byte 6 set on a drop card → the drop pile's top card glows →
  the player opens the drop list (zone button) → picks → main-phase ACT activation (FightActAbilityActivate 0x14031bd30, then
  cost payment 0x14031eaf0).

## 2. The guard step offers a PICK, not ACTs

- FightBtlGuardStep vf38 0x1400d42b0:
  - state 1 fires event 311;
  - state 2 resolves it;
  - state 4 is the guard select (request 9, 0x1400d40d0);
  - state 5 = no guard.
- The defender's guard request is built by builder case 12 → 0x14012b3d0:
  - candidates: hand (query zone 5; the Vintage branch at 0x14012b41a caps by vanguard grade) + interceptors (zone 0x1f);
  - each set is appended with 0x1401205b0(req, list): req+0x340 list, count +0x338, at most 0x48, enable byte +0x584;
  - Blitz / Regalis orders are kept only if their order row's vf19 can-activate says yes (loop at 0x14012b8e0);
  - then `[req+4] = 4` (pick), `+0x2a5 = 1` (up to), `[req+8] = -1` (any number).
- Pick-mode glow: user ctrl 0x14015e600 runs for type 4.
  - It takes the cards flagged in req+0x8c60 (0x14012e560, 2 bytes per card slot, cleared by 0x14012e910 at 0x14012b582).
  - It borders only cards in soul 0xa / drop 0xb (border on the pile card, call at 0x14015e7a0).
  - So the game already has "guard candidates outside the hand glow during the guard step". The G zone is just not one of the zones it handles.
- G zone on the field: user_ctrl_zone_button 0x14015e0e0 case 18 (0x14015e47f) = cursor zone **0x12**. For your own side it opens
  the G zone list. The pile is natively clickable.
- So an ACT row (kind 3, circle = G zone) would be listed by 0x14012fd70, but **only in your own main phase**. The guard request
  never builds ACT flags. User ctrl type 4 has no "activate" decide. FightBtlGuardStep has no result branch for an ACT.

## 3. Recommended: G guardians as glowing guard PICK candidates, then the AUTO path that already works

What the player sees:
1. In the guard step, the G zone pile glows **green**.
2. The player opens the G zone and selects a G guardian.
3. The game's "pay the cost?" prompt appears (discard a Heal trigger).
4. The G guardian is called to GC, and the guard select opens again.

The cost, the call and the prompt stay exactly as now: event 311 + circle 22 AUTO rows, import_super G_GUARD
(notes/sets/g_keywords_basics.md), action 299. Only the trigger changes from the button / G key / synthetic V to a pick.

Hooks (all in engine_g_test/gunits.c, gated like gunit_guard_hook now: off online `rp_is_online()`, off in replays
`g+0x6A0 == 8`, user side only):

| # | where | what |
|---|---|---|
| H1 | post-hook on 0x14012b3d0 (guard request) | if `gb_available(side)` and the thinker is the user: append the first face-down copy of each G guardian in G list fighter +0x74c/+0x758 via 0x1401205b0. Set its req+0x8c60 flag; RE needed: find the writer, or set slot byte `+0x8c60 + slot*2 + 1` to match 0x14012e560's read with edx = 1 |
| H2 | 0x14015e600 (pick glow) | after the game's loop, if a candidate is in zone 0x12: card_border_set(anim_mgr, G pile top card, 1). Or patch the 0xa/0xb tests at 0x14015e733 / 0x14015e741. RE needed: which G zone card has a field view (the top card, as for drop?) |
| H3 | guard step state 4 result (our hook on 0x1400d42b0) | when the pick result holds a zone-0x12 card: remember it (`gu_gguard_card`), remove it from the result. Then the existing restart: fire_empty(311), state 2, circle 22 open **only for that card** (gunit_first_face_down compares with gu_gguard_card). RE needed: where state 4 reads the think result (act_think +0x128) |
| H4 | effcolor.c | new palette "G guard green" for rows 186/187, chosen when the border's card is a G unit (master type 22) in zone 0x12, instead of the fixed card id list g_ec_cards. The call 0x14015e7a0 is already one of effcolor's redirected sites, so no new hook is needed for the colour |
| H5 | effcolor.py | new JOB `eff_fight_frame_9002` (same length) from base `eff_fight_frame_0002` (red), colours RED_FRAME → green. Take the hues from the game's green skill burst `eff_fight_skill_0003`. This writes 2 files into the archive (lcefk + lcprefab): a packaging step, not done now (merge-224 owns packs) |

Remove: DD2_GGUARD_BUTTON, the bottom-bar button + overlay, gu_key_g / pad L2 guess, gb_v_key / gb_no_guard (synthetic V).

Rough size: about 150-250 lines of C (H1-H4) plus one effcolor.py job and a vgsim mirror note.
Three short RE items before coding: the +0x8c60 writer, the G pile view, and where state 4 reads the result.

Checks by the tools (no game launch): engine self tests for H1 (candidate appended only when gb_available, user side, not online)
and H3 (G card removed from the result, circle 22 open for that card only). vgsim gguard_test is unchanged (the rows are unchanged).
The user checks the glow and the pick in game.

## 4. Not recommended: a real ACT row (kind 3, circle G zone) in the guard step

It would need all of these:
- ACT flags (0x14012fd70 or our copy) in the type-4 guard request;
- a decide path in user ctrl type 4 that opens the card menu "activate";
- a new result kind in FightBtlGuardStep state 4 that runs FightActAbilityActivate and then returns to the select;
- the same for the CPU think (Lua Guard has no ACT answer) and for network commands / replays.

That is several hundred lines across 4 exe subsystems. The result is the same cost payment + call that the AUTO row already does.

## Risks / open points
- Whether the G zone list (cursor zone 18) lets you pick a candidate during a type-4 request is likely (drop picks work the
  same way) but not proven. Check it with the self test and then in game.
- If the player picks hand cards together with a G guardian, H3 drops the hand cards (they can pick them again when the select
  reopens). shortcut: one G guardian per pick; upgrade = keep the hand cards in the result.
- The old native offer (311 at the start of the step, no button) never showed in game, and that is still unexplained. The plan
  does not rely on it: the button path that works (fire 311 again from state 5 with circle 22 open) is the trigger.
- CPU: unchanged (it never G guards today; H1 is user side only). Online / replays: off, as now.
- Green glow needs the new effect files in the archive. Without them, effcolor falls back to the game's blue border (ec_have).

## Status 2026-11-22 (built, NOT installed)
- Coordinator 2026-11-22: the pick is OPT-IN. engine_g_test default = the button (`DD2_GGUARD_BUTTON` unless /DDD2_GGUARD_PICK),
  default DLL sha1 54c7d5afe1493600af05d39c13557e9f2a8be505. The pick test engine is output/engines/gguard_pick_test/dinput8.dll
  (sha1 86c643fb011200ea325a16d8fbf8de064589171a; build_gguard_pick_test.ps1; README there = the 2 unproven points + in-game steps).
  Both configs: self test 0 failed.
- engine_g_test/gunits.c (pick build): New: gp_build_hook (0x14012b3d0), gp_glow_hook (0x14015e600), gp_take_result / gp_take_pick (think +0x128),
  gunit_guard_tick (the guard step tick, out of the GUARDED macro so the ifdefs compile), gunit_first_face_down opens circle 22
  only for gp_card. IsUser = thinker vf36 of `0x1400c6f40(g + (side+0x1C)*0x38 + 0x18)`.
- engine_g_test/effcolor.c: palette 1 "G guard green" (rows 186-189 -> frame 9002 / 9012) for any border on a card at place 0x12;
  ec_border_set falls back to the game's card_border_set when effcolor is off.
- authors_repo/VGDD2-Fan-Mod/effcolor.py: JOBS eff_fight_frame_9002 / 9012 (red frames, hue 120, `recolor: g_guard_green`).
  Checked in memory: 9 / 3 colour spots, prefab names the base twice. The files are NOT in the archive yet: the next package
  install (fanmod_install effcolor step) writes them; until then the border is the game's blue (ec_have fallback).
- Build: build_g_test.ps1, self test 0 failed (new checks: pick interception x4, G zone green x2). Log lines to look for in game:
  "G guard: N G guardian(s) added to player P's guard pick", "... glow in the G zone", "G guardian ID picked".
- Not ported to output/addon (merge-224 owns it this round). Not proven: the G zone list lets you pick a candidate in a type-4
  request; which G card's view shows the border.
