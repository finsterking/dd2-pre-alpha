# Finding the bugs vgsim missed (2026-11-09)

User: "so why dint vgsim catch all these bugs before?" -> "can we improve it so it can find bugs like those" -> "Yes, build them".
The four BT16 misses: Menprius' grade filter on a select variant the game ignores (an exe-table gap), Thing Saver's step 2 running
without a ride (encoding, marked GUESS), the soul Legion lost to act timing (not modelled), delete face-down ("Not done" in
delete.c). Three tools, all in tools/vgsim:

1. `python -E -X utf8 -m vgsim shapes --cards-json ../../mods/<mod>/data/cards.json` (shapes.py): every select / condition /
   effect / cost of the set reduced to the fields it uses; shapes that no card OUTSIDE the set uses (retail or the sets already
   played) are printed as UNSEEN with examples. run_set.py runs it as step `vgsim_shapes` after check_refs; its run-to-run diff
   marks the shapes a build introduced. Not pass/fail (--strict is). data/shape_allow.json = known-good shapes with a reason.
   Residue now: BT16 23 shapes, EB10 4, FC02 52 (PR promos mostly). First suspects, same class as Menprius (a filter on the
   look-at select zone 0x1A0000 instead of low 9): BT16's ten "look at five, choose a <name part>" selects (TD16/001 #1,
   TD16/006 #0, BT16/003 #2, ...) and the two with no filter at all (BT16/035, 077) - test in game whether the name-part
   filter is honoured there.
2. Known-gap list (gaps.py) at the end of every hunt report (sets/{bt16,eb10,fc02}/_data/vgsim_hunt_report.py): the GUESS /
   APPROX / TODO lines of hand_encodings.py per card + every "Not done" in the engine sources, headed "test these first".
   Now: BT16 13 APPROX, EB10 1 APPROX, FC02 2 GUESS (Kasumi Rogue FC02/013, Ciao FC02/023) + 3 APPROX.
3. `python -E -X utf8 -m vgsim gamelog [LOG]` (gamelog.py): digest of mods/fighters/native/vgdd2_engine.log (default) or
   .prev.log: each "cost paid" of a card ability with the card's name and the engine lines that followed until the next cost.
   The game logs none of its own effects, so "0 lines after" = none of OUR hooks ran. On the user's fight (.prev.log, 25 paid
   costs) it shows Thing Saver's two activations as described in notes/sets/bt16_20261107.md.

Not built: a text-vs-row phrase lint ("grade N or greater" needs a grade filter, "ride it as stand ... and" needs condition
148, ...) - next when the phrases recur. Act timing stays a game-only check (the gamelog digest is the detector).
