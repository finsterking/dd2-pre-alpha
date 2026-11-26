# TD12 / EB07 / EB08 ability checklist

exact: 69, hand: 24, shape: 11

## EB07/001 Hexagonal Magus (oracle_think_tank, G3)
- [hand] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):When an <<Oracle Think Tank>> rides this unit, look at three cards from the top of your dec
- [shape] #1 {CONT}{{VC}}:During your turn, if the number of cards in your hand is four or more, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB07/002 Battle Sister, Parfait (oracle_think_tank, G3)
- [exact] #0 {CONT}{{VC}}{LB:4}(This ability is active if you have four or more damage):During your turn, if the number of cards in your hand is four or more, this unit gets
- [hand] #1 {ACT}{{VC}}:[{CB:2}-card with "Battle Sister" in its card name] If the number of cards in your hand is three or less, draw a card.  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB07/003 Battle Sister, Monaka (oracle_think_tank, G3)
- [exact] #0 {ACT}{LB:4}(This ability is active if you have four or more damage):[{CB:1} & Choose a card named "Battle Sister, Monaka" from your hand, and discard it] Look a
- [hand] #1 {ACT}{{VC}}:[{CB:2}-card with "Battle Sister" in its card name] This unit gets {POWER}5000 until end of turn.  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB07/004 Stellar Magus (oracle_think_tank, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When this unit attacks a vanguard, if you have an <<Oracle Think Tank>> vanguard, you may pay the cost. If you do, declare an <<Oracl

## EB07/005 Battle Sister, Cocotte (oracle_think_tank, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}-card with "Battle Sister" in its card name] When this unit's attack hits a vanguard, if you have an <<Oracle Think Tank>> vanguard, yo  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)

## EB07/006 Briolette Magus (oracle_think_tank, G2)
- [hand] #0 {ACT}{{RC}}:[{SB:1}] If you have an <<Oracle Think Tank>> vanguard, draw a card, and put this unit on the top of your deck.  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): action 39 builds the deck-return act on its targets (0x1402ffb40, top flag 0x800)

## EB07/007 Tetra Magus (oracle_think_tank, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [exact] #1 {AUTO}:[Choose an <<Oracle Think Tank>> from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your <<

## EB07/008 Imperial Daughter (oracle_think_tank, G3)
- [exact] #0 {CONT}{{VC}/{RC}}:Restraint (This unit cannot attack.)
- [exact] #1 {ACT}{{VC}/{RC}}:[{CB:1} & Choose another of your <<Oracle Think Tank>> rear-guards, and put it into your soul] This unit loses "Restraint" until end of turn.
- [exact] #2 {CONT}{{VC}}:During your turn, if you do not have any rear-guards, this unit gets {POWER}10000/{CRIT}1 and loses "Restraint".

## EB07/009 Evil-eye Princess, Euryale (oracle_think_tank, G3)
- [exact] #0 {AUTO}:When this unit is placed on {VC} or {RC}, if the number of <<Oracle Think Tank>> in your soul is six or more, choose a card at random from your opponent'

## EB07/010 Oracle Agent, Royce (oracle_think_tank, G2)
- [shape] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When this unit's attack hits a vanguard, you may pay the cost. If you do, look at up to five cards from the top of your deck, search 

## EB07/011 Cuore Magus (oracle_think_tank, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Magus" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB07/012 Battle Sister, Macaron (oracle_think_tank, G2)
- [exact] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Battle Sister" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB07/013 Promise Daughter (oracle_think_tank, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:[Choose an <<Oracle Think Tank>> from your hand, and discard it] When this unit attacks, you may pay the cost. If you do, this unit gets {POWE

## EB07/014 Crescent Magus (oracle_think_tank, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) an <<Oracle Think Tank>> vanguard, if you have an <<Oracle Think Tank>> vanguard, declare an <<Oracle Think Tank>> c

## EB07/015 Little Witch, LuLu (oracle_think_tank, G0)
- [exact] #0 {AUTO}{Soul}:When another of your grade 3 or greater <<Oracle Think Tank>> is placed on {VC}, you may call this card to {RC}.
- [exact] #1 {AUTO}:[Choose two <<Oracle Think Tank>> from your soul, and put them into your drop zone] When this unit is placed on {RC} from your soul, if you have an <<Ora

## EB07/016 Cylindre Magus (oracle_think_tank, G3)
- [shape] #0 {AUTO}{{VC}/{RC}}:When this unit attacks a vanguard, if you have an <<Oracle Think Tank>> vanguard, this unit gets {POWER}2000 until end of that battle.

## EB07/018 Battle Sister, Caramel (oracle_think_tank, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {VC} or {RC}, if you have an <<Oracle Think Tank>> vanguard, you may pay the cost. If you do, put the top card of yo

## EB07/019 Blue Scale Deer (oracle_think_tank, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:[{SB:2}] When this unit's attack hits a vanguard, if you have an <<Oracle Think Tank>> vanguard, you may pay the cost. If you do, draw a card.

## EB07/020 Onmyoji of the Moonlit Night (oracle_think_tank, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if the number of cards in your hand is greater than your opponent's, this unit gets {POWER}3000 until end of that batt

## EB07/022 Circle Magus (oracle_think_tank, G1)
- [exact] #0 {AUTO}:When this unit is placed on {VC} or {RC}, if you have an <<Oracle Think Tank>> vanguard, look at the top card of your deck, and put that card on top of y

## EB07/023 Battle Sister, Omelet (oracle_think_tank, G1)
- [exact] #0 {AUTO}{{RC}}:When this unit attacks, if you have an <<Oracle Think Tank>> vanguard, and you do not have any cards in your soul, this unit gets {POWER}3000 until

## EB07/024 Ripis Magus (oracle_think_tank, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Magus" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB07/025 Battle Sister, Maple (oracle_think_tank, G1)
- [exact] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if the number of cards in your hand is four or more, this unit gets {POWER}3000 until end of that battle.

## EB07/026 Petal Fairy (oracle_think_tank, G1)
- [exact] #0 {AUTO}{{RC}}:[Choose a card from your hand, and discard it] When an attack hits during the battle that this unit boosted ({i:38}), you may pay the cost. If you 

## EB07/027 Battle Sister, Lemonade (oracle_think_tank, G1)
- [hand] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, if you have an <<Oracle Think Tank>> vanguard, you may pay the cost. If you do, choose up to two cards from yo

## EB07/028 Luck Bird (oracle_think_tank, G1)
- [exact] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, if you have an <<Oracle Think Tank>> vanguard, you may pay the cost. If you do, draw a card.

## EB07/033 Battle Sister, Chai (oracle_think_tank, G0)
- [hand] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## EB07/034 Psychic Bird (oracle_think_tank, G0)
- [exact] #0 {ACT}{{RC}}:[Put this unit into your soul] If you have an <<Oracle Think Tank>> vanguard, draw up to one card.

## EB07/035 Lozenge Magus (oracle_think_tank, G0)
- [hand] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)
- [hand] #1 {AUTO}:When another <<Oracle Think Tank>> rides this unit, you may call this card to {RC}.
- [hand] #2 {AUTO}{{RC}}:When this unit boosts ({i:38}), the boosted ({i:38}) unit gets {POWER}3000 until end of that battle, and at the beginning of the end phase of that 

## EB08/001 Immortal, Asura Kaiser (nova_grappler, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit's drive check reveals a grade 3 <<Nova Grappler>>, until end of that b
- [exact] #1 {CONT}{{VC}}:If you have a card named "Asura Kaiser" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB08/002 Galaxy Blaukluger (nova_grappler, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:2} & Choose two <<Nova Grappler>> from your hand, and discard them] When your va
- [exact] #1 {CONT}{{VC}}:If you have a card named "Stern Blaukluger" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB08/003 Mond Blaukluger (nova_grappler, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When a <<Nova Grappler>> rides this unit, choose your vanguard, and until end of turn
- [shape] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Nova Grappler>>, this unit gets {POWER}2000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB08/004 Asura Kaiser (nova_grappler, G3)
- [exact] #0 {CONT}{{VC}/{RC}}:If you do not have another <<Nova Grappler>> vanguard or rear-guard, this unit gets {i:11}2000.
- [exact] #1 {AUTO}{{VC}}:When this unit's drive check reveals a grade 3 <<Nova Grappler>>, choose one of your rear-guards, and {STAND} it.

## EB08/005 Stern Blaukluger (nova_grappler, G3)
- [exact] #0 {CONT}{{VC}}:If you have a card named "Blaukluger" in your soul, this unit gets {POWER}1000.
- [exact] #1 {AUTO}{{VC}}:[{CB:2} & Choose two <<Nova Grappler>> from your hand, and discard them] When this unit's attack hits a vanguard, you may pay the cost. If you do, 

## EB08/006 Mars Blaukluger (nova_grappler, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your vanguard with "Blau" in its card name's attack hits a vanguard, you may pay the cost. If you do, {STAND} this unit, and this uni

## EB08/007 Flower Ray Leprechaun (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your vanguard with "Blau" in its card name's attack hits a vanguard, you may pay the cost. If you do, {STAND} this unit, and this uni

## EB08/008 Blau Dunkelheit (nova_grappler, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [exact] #1 {AUTO}:[Choose a <<Nova Grappler>> from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your <<Nova 

## EB08/009 Armored Heavy Gunner (nova_grappler, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit attacks a vanguard, this unit gets {POWER}5000 until end of that battl
- [shape] #1 {AUTO}{{RC}}:When this unit attacks a vanguard, if you have a <<Nova Grappler>> vanguard, this unit gets {POWER}2000 until end of that battle.

## EB08/010 Brutal Jack (nova_grappler, G2)
- [exact] #0 {CONT}{{VC}/{RC}}:Restraint (This unit cannot attack.)
- [exact] #1 {ACT}{{VC}/{RC}}:[{CB:1}] Until end of turn, this unit loses "Restraint".
- [exact] #2 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Nova Grappler>>, this unit gets {POWER}5000 until end of that battle.

## EB08/012 Grosse Baer (nova_grappler, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Blau" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB08/013 Daredevil Samurai (nova_grappler, G2)
- [hand] #0 {AUTO}{{RC}}:During your battle phase, when your <<Nova Grappler>> becomes {STAND}, if you have a vanguard with "Asura" in its card name, this unit gets {POWER}  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): event 369 = your unit stands in your battle phase (turn + phase checks); the clan is a trigger filter on that unit (record_filter_pairs)

## EB08/014 Blaukluger (nova_grappler, G2)
- [exact] #0 {CONT}{{VC}}:If you have a card named "Blaupanzer" in your soul, this unit gets {POWER}1000.
- [exact] #1 {AUTO}{{VC}}:When this unit's attack hits a vanguard, choose a card from your damage zone, and turn it face up.

## EB08/015 Polar Stern (nova_grappler, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Blau" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB08/016 Morgenrot (nova_grappler, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[{CB:1}] When your vanguard with "Blau" in its card name's attack hits a vanguard, you may pay the cost. If you do, look at up to three cards from 

## EB08/017 Pluto Blaukluger (nova_grappler, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit attacks a vanguard, this unit gets {POWER}5000 until end of that battl
- [hand] #1 {AUTO}{{VC}}:[{CB:3}] When this unit's attack hits a vanguard, you may pay the cost. If you do, choose up to two of your <<Nova Grappler>> rear-guards, and {STA

## EB08/018 Muscle Hercules (nova_grappler, G3)
- [exact] #0 {AUTO}:When this unit is placed on {VC} or {RC}, if you have a <<Nova Grappler>> vanguard, choose a card from your damage zone, and turn it face up.

## EB08/019 Eisenkugel (nova_grappler, G2)
- [exact] #0 {CONT}{{VC}/{RC}}:If you do not have a unit named "Stern Blaukluger" or a unit named "Blaukluger" on your {VC}, this unit gets {i:11}5000.
- [exact] #1 {AUTO}{{VC}/{RC}}:When this unit attacks, this unit gets {POWER}2000 until end of that battle.

## EB08/020 Hungry Dumpty (nova_grappler, G2)
- [exact] #0 {AUTO}:When this unit is placed on {RC}, if you have a <<Nova Grappler>> vanguard, choose a card from your damage zone, and turn it face up.

## EB08/022 Oasis Girl (nova_grappler, G1)
- [exact] #0 {ACT}{{VC}/{RC}}:[{CB:1}] This unit gets {POWER}1000 until end of turn.

## EB08/023 Clay-doll Mechanic (nova_grappler, G1)
- [exact] #0 {AUTO}:When this unit is placed on {RC}, if you have a <<Nova Grappler>> vanguard, choose a card from your damage zone, and turn it face up.

## EB08/024 Bear Down Samurai (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:During your battle phase, when your <<Nova Grappler>> becomes {STAND}, if you have a vanguard with "Asura" in its card name, this unit gets {POWER}  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): event 369 = your unit stands in your battle phase (turn + phase checks); the clan is a trigger filter on that unit (record_filter_pairs)

## EB08/025 Almighty Reporter (nova_grappler, G1)
- [exact] #0 {AUTO}{{RC}}:When an attack hits a vanguard during the battle that this unit boosted ({i:38}) a <<Nova Grappler>>, you may return this unit to your hand.

## EB08/026 Blaupanzer (nova_grappler, G1)
- [exact] #0 {CONT}{{VC}}:If you have a card named "Blaujunger" in your soul, this unit gets {POWER}2000.
- [exact] #1 {AUTO}:[Choose a grade 3 <<Nova Grappler>> from your hand, and discard it] When this unit is placed on {RC}, you may pay the cost. If you do, search your deck f

## EB08/027 Blade Arm Leprechaun (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:[{SB:1}] When this unit boosts a unit with "Blau" in its card name, you may pay the cost. If you do, the boosted ({i:38}) unit gets {POWER}6000 unt  -- the source text has no cost; SB1 kept, as every card of this shape prints

## EB08/028 Blaujunger (nova_grappler, G0)
- [exact] #0 {AUTO}:When a card named "Blaupanzer" rides this unit, search your deck for up to one card named "Blaukluger", reveal it to your opponent, put it into your hand

## EB08/033 Regenbogen (nova_grappler, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## EB08/034 Starker Wind (nova_grappler, G0)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Blau" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB08/035 Battleraizer (nova_grappler, G0)
- [exact] #0 {AUTO}:When another <<Nova Grappler>> rides this unit, you may call this card to {RC}.
- [exact] #1 {AUTO}{{RC}}:When this unit boosts, the boosted unit gets {POWER}3000 until end of that battle, and at the beginning of the end phase of that turn, return this 

## TD12/001 Super Dimensional Robo, Daikaiser (dimension_police, G3)
- [exact] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):[{CB:1}] When a <<Dimension Police>> rides this unit, you may pay the cost. If you do, choo
- [shape] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Dimension Police>>, this unit gets {POWER}2000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## TD12/002 Super Dimensional Robo, Daiyusha (dimension_police, G3)
- [exact] #0 {AUTO}{{VC}}:At the beginning of your attack step, if this unit's {i:11} is 14000 or greater, this unit gets {CRIT}1 until end of that battle.

## TD12/003 Electro-star Combination, Cosmogreat (dimension_police, G3)
- [exact] #0 {AUTO}:[{CB:2}] When this unit is placed on {RC}, you may pay the cost. If you do, choose another of your <<Dimension Police>>, and that unit gets {POWER}4000 u

## TD12/005 Dimensional Robo, Daidragon (dimension_police, G2)
- [exact] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Dimensional Robo" in its card name, this unit gets {POWER}3000 until end of that battle.

## TD12/006 Dimensional Robo, Kaizard (dimension_police, G2)
- [hand] #0 {AUTO}:When a <<Dimension Police>> rides this unit, choose your vanguard, and that unit gets {POWER}5000 until end of turn.

## TD12/007 Super Dimensional Robo, Dailady (dimension_police, G2)
- [exact] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your <<Dimension Police>>, and that unit gets {POWER}3000 until end of turn.

## TD12/008 Dimensional Robo, Daidriller (dimension_police, G2)
- [exact] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose another of your units with "Dimensional Robo" in its card name, and th

## TD12/010 Dimensional Robo, Daitiger (dimension_police, G1)
- [exact] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Dimensional Robo" in its card name, this unit gets {POWER}3000 until end of that battle.

## TD12/011 Dimensional Robo, Daibrave (dimension_police, G1)
- [hand] #0 {ACT}{Soul}:[Put this card into your drop zone] Choose up to one of your <<Dimension Police>> vanguards, and until end of turn, that unit gets "{AUTO}{{VC}}:[{C

## TD12/012 Dimensional Robo, Daimariner (dimension_police, G1)
- [exact] #0 {ACT}{Soul}:[Put this card into your drop zone] Choose one of your <<Dimension Police>> vanguards, and that unit gets {POWER}3000 until end of turn.

## TD12/013 Dimensional Robo, Goyusha (dimension_police, G0)
- [exact] #0 {AUTO}:When another <<Dimension Police>> rides this unit, you may call this card to {RC}.
- [exact] #1 {ACT}{{RC}}:[Choose four of your rear-guards with "Dimensional Robo" in its card name, and put them into your soul] If you have a grade 2 or greater vanguard wi

## TD12/014 Dimensional Robo, Daibattles (dimension_police, G0)
- [exact] #0 {ACT}{Soul}:[Put this card into your drop zone] Choose one of your <<Dimension Police>> vanguards, and that unit gets {POWER}3000 until end of turn.

## TD12/017 Dimensional Robo, Gorescue (dimension_police, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)
