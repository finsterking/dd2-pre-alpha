# DZ-BT12 Dark States, batch 3 (2026-10-28): 19/20 + token T01 encoded, dry-run clean

(continues dzbt12_plan_20261028_dark_states.md)

- 006 Welkaina / 024 Clockwork Dragon: DZ-DD2/005#0 "this card gets all of the following" (CONT; action 88 grants a
  hidden AUTO/ACT row, 18 a hidden CONT row; granted rows kind 0). 024's condition = Chronojet crest (zone 0x480001,
  card 313). Welkaina #3 grants row #4 until end of battle (88 duration 2).
- 025 Razzly: event 341 + trigger filters (name part + grade >= 3), circles soul + drop; choice (labels 1106/1107).
- 086 Breeding Mandragora (GUESSES): action 314 straight on the top two deck cards; "this card's gauge" = select zone
  0xF00001 (engine undercover-gauge zone); event 9 + action 20 (this card -> drop).
- T01 Idealize Queen's Fort: order-zone ACT (cost rest this card), choice labels 1108/1109; the encoding lives in
  abilities_dark_states.py and abilities_no_nation.py reuses it (`apply_abilities.py no_nation`).
  Token table: mods/dzbt12/mod.json "tokens" row 2 (Dark States; rows = nations, row 0 common), count 1, kind 0.
- apply_abilities.py: EXTRA rows may carry "_choices" (their row index = after the visible rows).
- Choice labels used so far: 1100-1113 (Dragon Empire 1100-1103, Dark States 1104-1113).
- Event 186 = your G unit strides during your turn (DZ-BT06/FFR17).
- Order of work: make_specs.py --force, then apply_abilities.py dragon_empire, dark_states, no_nation.

## Arma Arms (026 #1/#2): needs ENGINE work (DZ-BT11 mechanic, not in the game)
Rules: [Arma Arms] AUTO on RC: when your unit with "Lielua" is placed on another RC in this unit's column during your
battle phase, you may put THIS unit face up as that unit's Arma gauge; "when this card is put in the gauge zone by
Arma Arms" then gives the Lielua unit (until the end of your opponent's next turn) "cannot be chosen by your
opponent's card effects" and +1000 (+2000 vs a grade 3+ vanguard) per soul card.
Existing pieces: event 295 (your unit with name part X placed on another RC in this unit's column, D-LBT04/074),
gauge cards under a unit (undercover gauge action 314, the DZ-BT10 plant gauges in engine E3), granting a CONT to
another unit (action 18).
Missing: moving a UNIT from RC into another unit's gauge face up, an event "put into the gauge zone by Arma Arms",
and the duration "until the end of your opponent's next turn".
Plan: a new engine action that attaches the source unit as a face-up gauge card of the triggering unit (reuse the
E3 plant-gauge list), fire a new event for the attached card, and grant row #2's effect with a two-turn duration.
Needs RE on the gauge list and a test fight. The installed fighters engine is still the donor's own DLL (32db4c17),
so an engine change also means building the fighters variant from source (no DD2_DISABLE_FIGHTERS) and pinning both.
