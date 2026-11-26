# G pieces: in-game test sheet for the user (g-engine, started 2026-11-26)

The user tests; we never launch the game. Each piece: where it ships, the engine log line that says it is ON, the line when
it fires (engine log = `vgdd2_engine.log` next to the game), the board to set up, what should happen, and what a failure looks
like. Report back per piece number; after two failed fix rounds on one piece we stop and rethink.

Pieces only reach the game through an add-on build (the G test engine itself is installed nowhere). Each section says which
add-on hunk it needs; until that hunk ships the piece cannot be tested.

---

## T1. G-BT05/040 Fiery March Colossus #1 (no engine code: retail action 101)

- Ships: data only (vintage_g_bt05 when installed); no engine piece, no log line of its own.
- What the card says: when it (your G unit on VC) attacks a vanguard, you may pay CB1 + put one of your rear-guards on the
  bottom of your deck. If you do, choose up to one of your opponent's rear-guards; they put it on the bottom of their deck,
  and until the end of THAT battle they cannot call cards of the SAME GRADE as that unit from hand to the guardian circle.
- What we built: the game's own action 101 (retail D-BT03/024's "cannot call cards with the same grade as select 0's card
  to GC"), duration "until end of that battle".
- Board: you have Fiery March Colossus ready to Stride (a heart + 3 grades of discards), 1+ counter blast open, 1+ rear-guard
  of yours; the opponent has a grade-1 rear-guard and grade-1 cards in hand (and some grade-0 / grade-2 cards in hand).
- Steps: Stride Fiery March Colossus, attack the opponent's vanguard, pay the cost, pick the opponent's GRADE 1 rear-guard.
- Expected: that rear-guard goes to the bottom of their deck; in that battle the opponent can NOT guard with grade 1 cards
  from hand, but CAN guard with grade 0 / grade 2. In the NEXT battle of the turn they can guard with grade 1 again.
- Failure looks like: grade 1 guards still allowed (the grade was read after the unit left), every grade blocked, or the
  block lasting the whole turn.

## T2. P3 "cannot be chosen by its owner's effects" / "by trigger effects" (G-TCB02/006, 035, 009)

- Ships: Tristen's pack (-T) only, with engine flag GC1_P3; the testers' pack keeps today's Pichan hook until you confirm.
- Log line at start (engine log): `mid hook cannot be chosen: P3 620 / 621 + Pichan 952 installed at ...`. If instead you see
  `cannot be chosen: status 8 (Pichan 952)`, the build does not have P3.
- Log line when it works: `P3: card <id> is not affected: its owner's / a trigger effect chose it (status 620 / 621)`.
- NOT A BUG: you can still pick it; nothing happens to it. In this game even Resist works like that (the unit is never
  greyed out; the effect just does nothing to it), and P3 copies the game. Costs are not covered: paying a cost with the unit
  (e.g. "retire one of your rear-guards" as a COST) still works.

### T2a. Darkface (G-TCB02/006) / Rosenberg (G-TCB02/035) on your OPPONENT's rear-guard
- Board: you have Merciless Mutant Deity, Darkface on VC (Dark Device: your opponent has no standing unit in its column) or
  Childhood Command, Rosenberg on RC; your opponent has a rear-guard and a card that targets their OWN rear-guard (e.g. a
  "your rear-guard gets +5000" or "retire one of your rear-guards" EFFECT, not a cost).
- Steps: use the ACT on that opponent rear-guard. On their turn, let them use the effect on that same rear-guard.
- Expected: the effect does nothing to that unit (no power, not retired), the log shows the P3 line. Your OWN effects on it
  still work (Pichan-style tests below must also still pass). After the end of their turn it is normal again.
### T2b. Arusha (G-TCB02/009) and trigger effects
- Board: Special Appointment Professor, Arusha as your vanguard with GB1 (1 face-up G zone card), a rear-guard to boost.
- Steps: attack with Arusha (its #2 gives a rear-guard +4000 and itself "cannot be chosen by trigger effects"); get a
  critical or front trigger in the drive check and try to give the power to Arusha.
- Expected: the trigger effect gives Arusha nothing (log P3 line); a rear-guard chosen instead gets the power. Next turn normal.
### T2c. Pichan still works (regression check: the hook moved)
- Board: G-BT08/104 Rain Elemental, Pichan on your RC, an opponent unit with Resist in Pichan's column.
- Steps: use Pichan's ACT (CB1), then use an effect that targets that opponent unit.
- Expected: the effect works on it (it lost Resist this turn), as before P3.

## T3. P7 "you choose the RC, your opponent puts a hand card there face down, locked" (G-BT05/007 Chaos Universe)

- Ships: Tristen's pack (-T) only, engine flag GC1_P7.
- No log line of its own at start; the place check is part of gc1.c (it runs inside the game's own circle check).
- Board: you Stride Death Star-vader, Chaos Universe with a heart card that has "Chaos" in its name, 1 counter blast open and a
  face-down Chaos Universe in your G zone; your opponent has at least one OPEN rear-guard circle and cards in hand.
- Steps: use Chaos Universe's ACT (CB1 + turn the face-down copy face up).
- Expected: (1) YOU are asked to choose one of your opponent's rear-guard circles. (2) Then your OPPONENT chooses a card from their
  hand, and it goes to exactly the circle you chose (they get no other circle to pick), face down. (3) It is locked.
- Check also: pick an OCCUPIED circle if the game lets you. Expected: nothing is called there (no unit is pushed off). If the game
  offers only open circles, that's also right; please tell us which one you saw.
- Failure looks like: the opponent can choose any circle; the card goes face up; it is not locked; a unit gets called over.

(P6 section follows when it is built.)
