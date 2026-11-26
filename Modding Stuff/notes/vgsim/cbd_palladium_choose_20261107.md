# Chaos Breaker / Palladium: you choose the unit (2026-11-07)

User: "ask the player what unit they want to retire with cbd and relock with pall".

## What changed

- **Engine 10.6.94** (installed, then quick_install): `unlocktarget.c` handles action 174 ("remember") on the event card
  (0x2e0000). It now remembers every opponent unit that this card's unlock trigger noted this turn and that can still be
  reached (same circle, same card, not locked again). Before, only the oldest unit was taken, one per trigger.
- **vintage_bt13 0.1.17** (installed): Star-vader, Chaos Breaker Dragon (BT13/007 and BT13/S07) and Prison Gate
  Star-vader, Palladium (BT13/081):
  - step 0: "pay?" + the cost, then remember the unlocked units;
  - step 1: you choose 1 of the remembered units (select zone 0x3F, choose 1, chooser = you, copied from
    DZ-BT03/035#1), then Chaos Breaker retires it and draws, Palladium locks it.
  - First try used D-SS09/001#0's select: that one is "choose a circle and call" (number mode 2). check_refs refused the
    build, so nothing broken was installed.
- **vgsim** mirrors it: `Game.unlock_notes`, `interp.unlock_noted`, action 174 / condition 1062; test
  `TestChooseUnlocked` (214 tests OK).

## Checks done

- Real rows on a set-up board (opponent has 2 locked rear-guards that unlock):
  - Chaos Breaker: offered both, retired the chosen one + drew; the second trigger then took the other one.
  - Palladium: offered both, relocked the chosen one; it is in the soul afterwards, so the second trigger ends.
- `vgsim scenario` for the 3 cards: 0 printed effects missing.
- 60 Chaos Breaker mirror fights (recipe 290) with state checks: no errors.

## Check in game (not seen yet)

1. Vintage fight, your vanguard Chaos Breaker Dragon with Limit Break 4 and a Star-vader in the soul.
2. Lock **two or more** of the opponent's rear-guards, let them unlock at the end of their turn.
3. Expected: "Use the ability?" -> pay Soul Blast 1 -> a choice of the unlocked units -> the one you pick is retired, you
   draw 1. Then the next trigger asks again for the units left.
4. Same with Palladium on a rear-guard circle (Link Joker vanguard): pay CB 1 + Palladium to soul -> choose -> that unit
   is locked again.
5. If the choice shows no unit or a wrong one, send `vgdd2_engine.log` (lines "unlock remember: ...").

Undo: engine backup `output/backups/engine_src_before_10_6_94/`, specs backup
`output/backups/hand_encodings_bt13_before_choose_unlocked.py`.
