# vgsim scenario: given rows are now fired (2026-11-10)

Why: BT13/020 Chatnoir drew but did not retire in game. The scenario tester only recorded `"grant": true` for #0 and
never fired the given row, so the bug got past vgsim.

## What changed (`tools/vgsim/scenario.py`)

- `run_one` notes every row the ability gives (actions 18 / 88 on units, on the player, and CONT grants) and calls
  `_with_given`: one check per unit that got it and per quote, each on a copy of the board.
- `run_given`: runs `meet` for the given row (Nth battle, LB, costs), fires its event as for printed rows
  (`natural_fire`, else `_event_place`, else the standby queue; end-of-turn rows 70 / 35 wait for the end phase),
  then plays on to the end of that turn. Everything the card's hidden rows do while they resolve (rows it schedules or
  gives as well) is recorded and compared with the quoted text in the printed ability, including the
  "at the end of that turn / battle" part (`expected(text, later=True)`).
- `given_text`: all quoted abilities in the printed text (BT13/019 gives two), ending at `."` / `)"` / `".`, so an
  inner quote (TD12/001 `"cannot be hit" is nullified`) does not cut it short.
- Hidden rows have kind 0: a row with an event is fired by that event (BT16/003 #3 is a CONT quote encoded as an
  AUTO on attack); `{ACT}` quotes are played; event-less `{CONT}` rows are read with `cont_effect`.
- Seen now: {STAND} / lock / face up (a snapshot around each hidden row), player statuses (`p[i].effects`), the
  battle flag of action 73 ("cannot call to GC"), a guardian retired from {GC}.
- Results: `r["given"]` (row, unit, text, expected, observed, result); what did not happen also goes into
  `r["missing"]` as `given #N: ...`, so the usual summary counts it.
- Test: `tests/test_bt13.py` `test_scenario_fires_the_given_row_to_the_end_of_the_turn` — the current Chatnoir row
  passes; the old encoding (scheduled row, retire target 0x86) is reported as `given #3: retire`.

## Test board limits fixed (printed rows benefit too)

- `natural_fire` attacks a rear-guard for events 49 / 268 (end of the battle that it attacked a rear-guard / hits a
  rear-guard): BT15/004, BT15/S04, EB09/004 now fire.
- When the text is about the opponent's guardians, the opponent keeps a card and calls one guardian
  (`g.force_guard`, `_choose`): TD12/001 now retires one.
- "During the battle that this unit attacks" CONTs are read in a battle of that unit (EB09/001 #2, EB09/S01 #2 and
  the given BT16/003 #3): nothing is left as "CONT not checked".
- `expected` no longer reads `effects with "..." is nullified` as a status it gives.

## Fresh run: `python -E -X utf8 -m vgsim scenario --all`

2439 abilities: resolved 1810, CONT 540, cancelled 61, did not start 10, no row 10, not playable 8;
52 with a printed effect that did not happen (53 before this work; did not start 13 -> 10).

69 given checks: resolved 57, CONT 12, **0 mismatches**. No suspected card bugs among the given rows.

## Left open

- TD12/001's nullify half ("cannot be hit" on the guardian) is not exercised: the board has no such guardian.
- BT16/045 #2 is forced onto the standby queue with a made-up subject ("not your opponent's card"); it resolves.
- The 52 printed-row mismatches are unchanged by this work (see `runs/scenario.json`).
