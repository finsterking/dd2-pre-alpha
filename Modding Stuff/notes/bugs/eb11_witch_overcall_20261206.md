# EB11 Witch overcall (user bug via commander, 2026-12-06) — card-fixer

Cards (Shadow Paladin): EB11/001 Mesmerizing Witch, Fianna #1 (+ EB11/S01), EB11/004 Cultus Witch, Rias #2, and found by the
new text check: EB11/006 Inspection Witch, Deirdre #0, EB11/014 Witch of Precious Stones, Dana #0. All are the author's since
DZ-BT13.3.4 (our PR #24, same ids); source sets/eb11.

## Bug
Text: choose the opponent's RC(s) with a rear-guard; the opponent REVEALS X, MUST choose grade 0s (one per chosen RC) and
calls them OVER those RCs, then shuffles (006 / 014: one grade 0 from their drop, called to that RC).
Rows (opp_top_calls / opp_drop_calls): retire the chosen rear-guard first (action 15), look (action 9), "up to" pick
(chooser 0x101), call to ANY RC (place 0 / 1).

## Why vgsim missed it
Confirmed the commander's guess: vgsim plays every row as built (retire, look, optional pick, any circle are all modelled
right), and nothing compared the row with the card text ("reveals", "chooses" with no "up to", "calls it to that RC").

## Fix (no engine piece)
The author's own G-FC02/028 / PR/0209 shape:
- action 8 reveals;
- action 174 stores the chosen rear-guard in slot `amount`. Exe case 174 is at 0x1402f59f3: it clears slot [amount], then
  stores the targets.
- The select uses place 20 + N, meaning "the RC of the first unit stored in slot N". This is his place_hook in
  vgdd2_engine.c, which his DZ-BT09/012 also uses. It falls back to place 1 (an open RC) only when the slot is empty. If the
  stored unit has moved, the call finds no legal circle; it does NOT pick an open RC (cold review, place_hook +0xD0 live
  pointer).
- chooser 1 is the opponent, with a mandatory pick.

Fianna's second circle:
- a second 174 (amount 1) on zone 0x3F, which is slot 0 minus the card that moved (store_card_mode_check mode 2);
- then place 21.

Each call step needs a stored unit still there (kind 7 on 0x3F >= 1), so no call ever lands on an open RC.

- sets/eb11/_data/hand_encodings.py: opp_reveal_overcall (replaces opp_top_calls); opp_drop_calls stores + place 20.
- vgsim: no engine mirror needed (174 slots + places 20-29 were already mirrored).
- Tests:
  - tools/vgsim/tests/test_eb11_witch_overcall_20261206.py: 5 tests with a hostile opponent. They were red on the old
    rows and are green on the new build.
  - tools/vgsim/tests/test_text_call_shape_20261206.py: the class check (reveal / chosen RC / forced pick against the
    text). It was red on the old Fianna / Rias / S01 / 006 / 014.
- Add-on (1.8.48): make_tester_addon REPLACE kind "ability", which is his spec with our ability at that index. It keeps his
  texts and his name-part numbers (our Witch 410 = his 488), plus his Legion heart row.
- PR: tools/mod_pipeline/make_upstream_eb11_witch.py, branch eb11-witch-overcall off his 42c56cee. The allow list is
  notes/upstream/pr_eb11_witch_allow_20261206.json.

## Cold review (fresh agent, 2026-12-06)
- It rebuilt the rows with his modtool. All edge cases are fine: 0 / 1 / 2 circles, no grade 0, and the reveal zone
  persisting across steps (D-BT02/100).
- Fixed after the review:
  - "choose one" is now mandatory (chooser 0) on Rias / 006 / 014;
  - the 006 / 014 note had the wrong zone (it should say 0x60009);
  - the place 20 wording, above.
- Left as a risk: the opponent picks from the 0x1E list of a reveal of their own deck. The same shape is in his G-FC02/028 /
  PR/0209, but no retail row does it, so one real test in game is the proof.

## Text check over everything (VGSIM_POOL=author + the new EB11 build)
- Ours, fixed: EB11/001, S01, 004, 006, 014.
- Ours, G-CB03/008 #2 + S08: FIXED with place 39 (commander OK 2026-12-06; G sets never go in an author PR).
  - The row:
    - step 0: mode 0x15 picks your RC, and action 174 stores its unit (zone 0x4A);
    - step 1, the RC is empty (kind 7 on 0x4A == 0): call up to one hand card with place 39 (gc1.c GC1_P7, already in the
      add-on engine via addon_gpieces.C3_FLAGS);
    - step 2, a unit was stored (0x3F >= 1): return it to hand.
  - The option choice and the spec "choices" for ability 2 are removed. Build: test_mods vintage_g_cb03 0.1.18.
  - Test: tools/vgsim/tests/test_cb03_liddy_chosen_rc_20261206.py, 2 tests with a hostile circle pick. Red before, green now.
  - The old test_g_gaps_rough_cb03 Liddy "as built" test is skipped: it recorded the old bug.
  - Lauris (G-CB03/001) failures in that same file are not from this change: they test the rough rows directly, not the
    build.
  - vgsim_checks: "008 #2 resolved missing=['call']". Its scenario picked an occupied RC, so the unit is returned and nothing
    is called, which is what the text says.
  - The text check is now clean over every card.
- Author / retail: none left after narrowing the reveal rule. Retail itself looks (action 9) for "you reveal" texts
  (D-BT05/051 etc.), so that rule only checks "your opponent reveals".

## Lauris (G-CB03/001 + S01, G-CB05/S44): failing test_g_gaps_rough_cb03 (commander: own it, next round)
- Cause, in OUR rows: each spec had a stale printed ability with no text at index 3 (a copy of "super:31282#4" left by an old
  hand run; apply_hand drops only _hidden rows, so it stayed).
  - In game, Lauris had an extra printed AUTO.
  - It also moved the hidden rows to 4 / 5, so #2's "grant row #4" gave the "in harmony" marker instead of the attack AUTO.
- Fix: removed the stale row in the 3 specs. Built test_mods vintage_g_cb03 0.1.19 and vintage_g_cb05 0.1.10.
- test_g_gaps_rough_cb03: 9/9 OK, 1 skipped (Liddy "as built", obsolete). The Lauris "as built" test now expects the exact
  behaviour.
- Class check: tools/vgsim/tests/test_spec_stale_rows_20261206.py (textless printed row before hidden rows, every set):
  clean now. Before the fix it would have listed exactly these 3.
- NOT in 1.8.48-T (commander: next round). 1.8.48-T ships G-CB03 0.1.18 at best, with the stale row and the Liddy fix.
