# Magus declare: why it is always the top card (2026-11-29, magus session)

User (Tristen) 2026-11-29: "magus is still cheating its still always the top card". Wanted: a fake "name zone".

## Cause (found before building)

`declare.c` `decl_deck_list()` NEVER finds the deck list, so the 1.8.28 one-card-per-name fix has never run in game.

- It scans the fighter from +0x400 to +0xA00 in **0x20** steps for a list `{+0xC count, +0x18 data}` whose cards are
  all in the deck (zone 8) of that player.
- The real zone lists are `fighter + 0x470 + position * 0x28` (0x140133b60: `lea rax,[rax+rax*4]; lea rax,[rax+0x8e];
  lea rax,[rcx+rax*8]`; collab_qq.c self-tests those bytes).
- The 0x20 grid only lands on positions p = 2, 6, 10, 14 ... (0x70 + 0x28p = 0 mod 0x20 only when p = 2 mod 4).
  The deck (position 8) is at **+0x5B0**, which the scan steps over (0x5A0, 0x5C0).
- Proof, `I:\Dear Days 2 Author\vgdd2_engine.log` (2026-11-29): every 1050 logs
  `declare: deck list of player 0 not found, the order is not hidden`, then `declared X, revealed X: right` 7 of 9 times.
- So the pick (select zone 0x50001 = deck, number 1) shows the deck in its REAL order, top card first: picking the
  first card is always the top card.
- Why the tests missed it: the self test handed the list straight to `decl_hide_list` (no game object for the scan),
  and vgsim modelled the hiding directly. Nothing ever exercised the scan.

## The fix (this session)

1. Lookup: the deck list is taken from the real grid (fighter + 0x470 + 8 * 0x28), content-checked as before; self
   test goes through the lookup with a fake fighter (decoy list on the old grid, deck at +0x5B0).
2. The user's name zone (see below / the rest of this note when built).

## 2026-11-29 ~20:30 (commander): session ended, cleaned up
- The magus session was stopped by the user and is gone. Its ONLY delivered work: the declare.c lookup fix (main sha1 b63ae69c, in mods/shared/native/donor_bt10_111), untested in game; ships in testers 1.8.33 and Tristen 1.8.34-T (or the vt92 swap) with an "untested" note.
- The full name zone (user design) was NOT started: no file of it exists. bench_magus was equal to main and was dropped.
- PR to the author: not sent (user: leave it for now).

## 2026-11-30 (commander): TESTED + in PR 20
- User tested the lookup fix in game: "i also tested the magus fix and it worked". 1.8.36 scripts no longer add the untested note.
- User: "Add to PR 20". Pushed commit ae4ff211 (our declare.c, same header as his) to engine-egalt-sleeves-vrules, PR description updated: https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/20. His engine + this file built in scratch: self test 0 failed (declare checks ok).
- Full name zone (user design): still not started.
