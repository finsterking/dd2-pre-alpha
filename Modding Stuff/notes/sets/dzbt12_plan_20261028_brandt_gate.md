# DZ-BT12 Brandt Gate encoding (2026-10-28): 20/20 encoded, dry-run clean (+ Re04 is the game card D-PR/388)

Data file: sets/dzbt12/_data/abilities_brandt_gate.py. Order of work: make_specs.py --force, then
apply_abilities.py dragon_empire, dark_states, no_nation, brandt_gate.

Names (all in the game): 94 Armed Arms, 95 Silhouette, 68 Avantgarda, 72 Blue Deathster, 56 Monster, 70 Masques,
89 Griphogila. Cards: 4946 Machineries Factory (D-BT11/047; 008's cost = Soul Blast 1 "Machineries Factory", read
from the JP text because the EN text is garbled), 4377 Sora Period, 4635 Masque of Hydragrum, crest 343 Alter Ego Messiah.

Values found: zone 0x780001 / 0x790001 = locked cards (DZ-BT06 unlock-all), event 38 = beginning of your battle phase,
target 0xc0001 = all of your units, 0x30007 = your front row rear-guards (select), event 69 = this unit stood by the
ability of your vanguard with X, event 216 = put into soul from the order zone, events 150/244 = your vanguard with X
attacks / is attacked (grade in the high half when wanted).

GUESSES to test: 028 (attached StrongLeft + StrongRight = zone 0x620001), 029/053 ("any player has a locked card" =
your locked cards 0x780001; opponent's bind zone = 0x90013), 092 (face-up damage = 0x70002).
Close (see each spec "_close"): 009#2, 010#0 (no EB3 option), 031#0, 051#0 (only the draw option), 055#3 (event 69),
087 (no "cannot be retired by your opponent"), 090 (attacks a vanguard while not boosted), 091.
Exact/identical: 008#1/#2, 009#0/#1/#3, 030, 032, 094 and most of the rest.
