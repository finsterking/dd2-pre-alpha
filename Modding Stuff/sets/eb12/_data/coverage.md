# EB12 ability checklist

hand: 31, shape: 8, exact: 6, approx: 4

## EB12/001 Cosmic Regalia, CEO Yggdrasil (genesis, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Regalia of Fate, Norn" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your dec
- [hand] #1 {AUTO}{{VC}}:[{SB:6}] When this unit attacks a vanguard, if this unit is Legion, you may pay the cost. If you do, until end of that battle, this unit gets {CRIT
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## EB12/002 White Snake Witch, Mint (genesis, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Black Snake Witch, Chicory" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into you
- [hand] #1 {AUTO}{{VC}}:[{SB:6}] When this unit attacks a vanguard, if this unit is Legion, you may pay the cost. If you do, until end of turn, this unit gets {POWER}10000
- [hand] #2 {ACT}{{VC}}:[{CB:1}] If you have another unit with "Witch" in its card name in your middle column, {SC:3}. This ability cannot be used for the rest of that turn

## EB12/003 Regalia of Wisdom and Courage, Brynhildr (genesis, G3)
- [approx] #0 {ACT}{{VC}}{LB:5}(This ability is active if you have five or more damage):[{CB:4} & {SB:6}] Choose up to three of your opponent's rear-guards, retire them, and   -- APPROX: 'up to three' always retires while the opponent has rear-guards (no stopping early)
- [shape] #1 {CONT}{{VC}}:If you have a card named "Regalia of Wisdom, Angelica" in your soul, this unit gets {POWER}2000.

## EB12/004 Witch of Eagles, Fennel (genesis, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Witch of Golden Eagles, Jasmine" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone int
- [hand] #1 {AUTO}{{VC}}:[{SB:3}] During the turn that this unit Legion, at the end of the battle that this unit attacked a vanguard, you may pay the cost. If you do, look 
- [hand] #2 {AUTO}:[{CB:1}] When this unit is placed on {VC}, you may pay the cost. If you do, {SC:3}.

## EB12/005 Midnight Regalia, Nyx (genesis, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Midday Regalia, Hemera" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your de
- [approx] #1 {AUTO}{{VC}}:When a card with the same card name as a unit on your {VC} is put into the drop zone from your soul, if this unit is Legion, this unit gets {POWER}  -- APPROX: 'with the same card name as a unit on your VC' is not checked (any card from your soul)
- [hand] #2 {ACT}{{VC}}:[{SB:3}] If the number of cards in your hand is three or less, draw a card. This ability cannot be used for the rest of that turn.

## EB12/006 Midday Regalia, Hemera (genesis, G2)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, choose up to three cards with "Regalia" in its card name from your drop zone, and put them into your soul.

## EB12/007 Witch of Strawberries, Framboise (genesis, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your units that is being 

## EB12/008 Cold Blast Regalia, Svalinn (genesis, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## EB12/009 Wisdom Keeper, Metis (genesis, G3)
- [hand] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):[{CB:1}] When a <<Genesis>> rides this unit, you may pay the cost. If you do, draw a card, 
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, {SC:1}, this unit gets {POWER}1000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## EB12/010 Myth Guard, Procyon (genesis, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{SB:6}] When this unit attacks a vanguard, you may pay the cost. If you do, {STAND} 
- [approx] #1 {ACT}{{VC}}:[{CB:3}] Search your deck for up to 6 cards with different card name with "Myth Guard" in its card name, put them into your soul, and shuffle your d  -- APPROX: 'with different card names' is not enforced

## EB12/011 Witch of Golden Eagles, Jasmine (genesis, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, if you have a vanguard with "Witch" in its card name, you may pay the cost. If you do, {SC:3}, and this unit g

## EB12/012 Regalia of Fate, Norn (genesis, G2)
- [hand] #0 {AUTO}:When this card is put into the drop zone from your soul, choose one of your vanguards with "Regalia" in its card name, and that unit gets {POWER}5000 unt

## EB12/013 Black Snake Witch, Chicory (genesis, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Witch" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB12/014 Goddess of Trees, Jupiter (genesis, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Regalia" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB12/015 Regalia of Fertility, Freyja (genesis, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your vanguard Legion, you may pay the cost. If you do, {SC:3}, and this unit gets {POWER}5000 until end of turn.

## EB12/016 Regalia of Prayers, Pray Angel (genesis, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul] If your vanguard is Legion, {SC:3}, choose your vanguard, and that unit gets {POWER}5000 until end of turn.

## EB12/017 Regalia of Love, Cypris (genesis, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Regalia of Beauty, Venus" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your 
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle

## EB12/019 Witch of Ravens, Chamomile (genesis, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this card is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, you may pay the cost. If you do, call this card to 

## EB12/020 Myth Guard, Orion (genesis, G2)
- [shape] #0 {CONT}{{VC}/{RC}}:During your turn, if you have a card named "Myth Guard, Sirius" in your soul, this unit gets {POWER}3000.

## EB12/021 Witch of Frogs, Melissa (genesis, G1)
- [hand] #0 {AUTO}:[{CB:1}] When this card is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, you may pay the cost. If you do, call this card to 

## EB12/022 Purification Regalia, Pure Angel (genesis, G1)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose one of your vanguards with "Regalia" in its card name, until end of tu

## EB12/023 Exorcism Regalia, Shiny Angel (genesis, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, choose up to three cards with "Regalia" in its card name from your drop zone, and put them into your soul.

## EB12/024 Goddess of Union, Yuno (genesis, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Regalia" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB12/025 Witch of Peaches, Bellini (genesis, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Witch" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB12/026 Regalia of Well-wishes, Preach Angel (genesis, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## EB12/027 Myth Guard, Sirius (genesis, G1)
- [shape] #0 {CONT}{{VC}/{RC}}:During your turn, if you have a card named "Myth Guard, Orion" in your soul, this unit gets {POWER}3000.

## EB12/028 Witch of Mice, Koroha (genesis, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul] Choose one of your units, and that unit gets {POWER}3000 until end of turn.

## EB12/032 Regalia of Compassion, Eir (genesis, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## EB12/033 Battle Maiden, Kukurihime (genesis, G0)
- [shape] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose up to one of your <<Genesis>>, and that unit gets {POWER}3000 until end of turn.

## EB12/034 Regalia of Foredoom, Lot Angel (genesis, G0)
- [hand] #0 {AUTO}:When this unit is placed on {GC}, you may {SC:1}.

## EB12/035 Mirror Regalia, Achlis (genesis, G0)
- [hand] #0 {AUTO}:When this card is put into the drop zone from your soul, choose one of your vanguards with "Regalia" in its card name, and that unit gets {POWER}5000 unt
