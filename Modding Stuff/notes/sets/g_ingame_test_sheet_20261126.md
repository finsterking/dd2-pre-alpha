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
- 2026-11-27: P3's card rows now use engine actions 969 / 970 (were 966 / 967; 966 belongs to the PR04 piece already in your
  pack). Test with G-TCB02 0.1.17 or later; the log lines and statuses (620 / 621) are unchanged.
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

## T4. Ultimate Stride (G-BT13/001 Drachma, /002 Megiddo: the "Zeroth Dragons")

- Ships: Tristen's pack (-T) first, engine flag GU_ULTIMATE, once G-BT13 is built (builder B). Testers get nothing yet.
- Log line when it holds the card back: `Ultimate Stride: card <id> needs more face-up G zone cards: not offered`.
- Board: a Zeroth Dragon face down in your G zone, a card with the SAME name as your vanguard in hand, both vanguards grade 3.
- Steps: (1) with 0-2 face-up cards in your G zone, go to the Stride step; (2) get 3 face-up cards in your G zone (Stride other
  G units / Generation Break effects on later turns) and go to the Stride step again.
- Expected: (1) the Zeroth Dragon is NOT offered (other G units are); (2) it IS offered, and its cost asks you to discard one card
  with the same name as your vanguard (not a grade-sum discard). At the end of that turn, when it goes back to the G zone, your
  whole G zone is removed from the game.
- Failure looks like: offered with fewer than 3 face-up cards; the grade-sum cost; the G zone stays after it returns.

## T5 Stride by an effect (gunits.c action 968, flag GU_STRIDE_EFFECT) - g-engine 2026-11-27, built in the bench
- Ships: Tristen's pack (-T) first, once a set that uses it is imported (G-CHB02 019 / S11 / 061, G-CB05 007 / S07). Testers get
  nothing yet.
- Log lines: at start `Stride by an effect (968): the Stride step's act construction matches` (if it says DIFFER, 968 is off);
  when it runs `stride by effect 968: card <id> strides (FightActStride ...)`.
- Board (G-CHB02/019 Omniscience Dragon's ride ability): ride the card from 'Honorary Professor, Chatnoir' with a face-down
  'Omniscience Dragon, Cath Palug' or 'Immortality Professor, Brahmananda' in your G zone and a grade 3 'Honorary Professor'
  card in hand for the cost.
- Expected: you choose the face-down G unit and it strides on your VC at once (no Stride cost; your old vanguard is its heart,
  the Stride animation plays, its 'when this unit strides' abilities trigger). Afterwards the Stride step offers nothing this
  turn ('cannot Stride until end of turn'). At the end of the turn it goes back to the G zone face up like any G unit.
- Failure looks like: nothing happens after choosing; the game freezes or closes when the act starts (send vgdd2_engine.log);
  the G unit appears without a heart; you can still Stride later that turn.

## T6 G-CB06 Delete rows on retail numbers (no engine piece) - g-engine-3 2026-11-28, vgsim-proven, ride 1.8.30-T
- Ships: Tristen's pack (-T) once c3-builder-b-2 unparks them in vintage_g_cb06 (after the 1.8.29-T pack). Testers get nothing.
- Probe: bench_genginee/vgsim/tests/test_cb06_delete_probes_20261128.py (8 / 8 in vgsim). No real card does these three
  exactly, so only the game can prove them:
- T6a 016 Remove Deletor, Igalga (vanish delete): Igalga in your DROP; delete your opponent's vanguard (e.g. a Deletor's
  delete ability). Expected: you are asked to pay "bind this card face down"; if you do, Igalga goes face down into your bind
  zone and a chosen Deletor unit gets +4000. Failure: no prompt, Igalga stays in the drop, or it binds face up.
- T6b 020 Confront Deletor, Jagwokk: with your opponent's vanguard deleted, call Jagwokk to RC and pay CB1. Expected: you call
  your top card, then your opponent calls THEIR top card to THEIR RC; if the two grades add up to 3 or more, Jagwokk gets
  +5000. Check a case where only the SUM reaches 3 (e.g. your grade 1 + their grade 2). Failure: +5000 only from your card
  (the opponent's called unit not counted), the opponent's card lands on your side, or the opponent gets no choice of circle.
- T6c 019 Blaming Deletor, Ibiores (G guardian): with a Deletor vanguard, call Ibiores to GC and pay CB1 + SB1, choose your
  opponent's front row units. Expected: each gets -1000 for every Deletor on your VC, RC and face-up G zone (count them).
  Failure: power goes UP, nothing changes, or it counts your opponent's Deletors.

(P6 section follows when it is built.)
