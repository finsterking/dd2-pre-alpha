# BT17 ability checklist

hand: 154, exact: 31, approx: 14, shape: 9, TEXT ONLY: 4

## BT17/001 Perdition Emperor Dragon, Dragonic Overlord the Great (kagero, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Perdition Dragon, Dragonic Neoflame" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & Choose two cards from your hand, and discard them] At the end of the battle that this unit attacked a rear-guard, if this unit is Legion,
- [approx] #2 {AUTO}{{VC}}:[Choose one of your rear-guards with the same card name as a unit on your {VC}, and retire it] When this unit's attack hits, you may pay the cost.   -- APPROX: 'same card name as a unit on your VC' = this card or its mate by name (the mate counts before Legion too)

## BT17/002 Perdition Dragon, Pain Laser Dragon (kagero, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Perdition Dragon, Menace Laser Dragon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zo
- [approx] #1 {AUTO}{{VC}}:[{CB:1}] When this unit Legion, you may pay the cost. If you do, choose one of your opponent's rear-guards, and retire all of your opponent's rear-  -- APPROX: the player chooses the column, not a rear-guard in it (the same units are retired)
- [hand] #2 {AUTO}{{VC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/003 Perdition Dragon, Vortex Dragonewt (kagero, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Perdition Dragon, Whirlwind Dragon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone 
- [hand] #1 {ACT}{{VC}}:[{CB:2} & Choose a card with the same card name as a unit on your {VC} from your hand, and discard it] If this unit is Legion, choose up to two of y
- [hand] #2 {AUTO}{{VC}}:During your main phase, when your opponent's rear-guard is put into the drop zone, this unit gets {POWER}3000 until end of turn.

## BT17/004 Ultimate Raizer Mega-flare (nova_grappler, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Ultimate Raizer Dual-flare" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into you
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, and the number of {REST} units you have is four or more, this unit gets {CRIT}1 until en  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 4 sets query flag +0x5ff, which query_flag_checks tests with card_is_rest (0x14011d253), as low 5 does with card_is_stand
- [hand] #2 {AUTO}{{VC}}:When this unit's attack hits a vanguard, if you have another card with "Raizer" in its card name in your middle column, choose one of your rear-gua

## BT17/005 Metalborg, Sin Buster (dimension_police, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Metalborg, Ur Buster" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your deck
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, and this unit's {i:11} is 30000 or greater, until end of that battle, your opponent cann
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit's {i:11} is 20000 or greater, until end of that battle, this unit gets "{AUTO}{{VC}}:When this unit

## BT17/006 Star-vader, Imaginary Plane Dragon (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Flash Gun Star-vader, Osmium" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into y
- [hand] #1 {ACT}{{VC}}:[{CB:2}] If this unit is Legion, for each unit in your middle column with "Star-vader" in its card name, choose up to one of your opponent's rear-gu
- [exact] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## BT17/007 Star-vader, Venom Dancer (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Star-vader, Sword Viper" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your d
- [hand] #1 {AUTO}{{VC}}:[{CB:1}] At the end of the battle that this unit attacked a vanguard, if this unit is Legion, you may pay the cost. If you do, for each of your opp
- [hand] #2 {ACT}{{VC}}:[{CB:1}-card with "Star-vader" in its card name] If you have another unit in your middle column, choose one of your opponent's rear-guards in the ba

## BT17/008 Star-vader, Dark Zodiac (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Star-vader, Astro-reaper" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your 
- [hand] #1 {AUTO}{{VC}}:[{CB:1}] When this unit Legion, you may pay the cost. If you do, all of your opponent's locked cards cannot be unlocked during his or her next end 
- [approx] #2 {ACT}{{VC}}:[Choose a card with the same card name as a unit on your {VC} from your hand, and discard it] Choose a rear-guard in your opponent's front row and b  -- APPROX: 'same card name as a unit on your VC' = this card or its mate by name

## BT17/009 Star-vader, Blaster Joker (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Companion Star Star-vader, Photon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone i
- [hand] #1 {ACT}{{VC}}:[{CB:2} & {SB:2} & Choose one of your rear-guards with "Star-vader" in its card name, and lock it] If this unit is Legion, lock all of your opponent  -- exact since engine 10.6.138: the mate leaves at once through the game's unattach act (its destination is the drop zone, the unattach hooks of bt17.c); no retire event fires for it (untested in game)
- [approx] #2 {AUTO}{{VC}}:[Choose a card with the same card name as a unit on your {VC} from your hand, and put it into your soul] When this unit attacks a vanguard, you may  -- APPROX: 'same card name as a unit on your VC' = this card or its mate by name

## BT17/010 Lycoris Musketeer, Vera (neo_nectar, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Lycoris Musketeer, Saul" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your d
- [hand] #1 {CONT}{{VC}}:During the turn where this unit Legion, all of your units with "Musketeer" in its card name get {POWER}3000.
- [hand] #2 {ACT}{{VC}}:[Choose one of your rear-guards with "Musketeer" in its card name, and retire it] Look at five cards from the top of your deck, search for up to one

## BT17/011 Perdition Dragon, Dragonic Neoflame (kagero, G2)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, until end of turn, this unit gets "{AUTO}{{RC}}:[{CB:1}] When your opponent's rear-guard in the same column as this uni

## BT17/012 Perdition Dragon, Menace Laser Dragon (kagero, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, if you have a vanguard with "Perdition" in its card name, you may pay the cost. If you do, choose one of your 

## BT17/013 Perdition Dragon Knight, Sattar (kagero, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/014 Perdition Dragon, Rampart Dragon (kagero, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your units that is being 

## BT17/015 Ancient Dragon, Tyrannoquake (tachikaze, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Ancient Dragon, Tyrannobite" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into yo
- [hand] #1 {AUTO}{{VC}}:During your battle phase, when your rear-guard with the same card name as a unit on your {VC} is put into the drop zone, if this unit is Legion, th
- [hand] #2 {AUTO}{{VC}}:[Choose one of your rear-guards, and retire it] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}5000 unti

## BT17/016 Ancient Dragon, Rockmine (tachikaze, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/017 Phoenixraizer Drill-wing (nova_grappler, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Phoenixraizer Flame-wing" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your 
- [hand] #1 {AUTO}{{VC}}:[{CB:2}] When this unit attacks a vanguard, if this unit is Legion, you may pay the cost. If you do so, choose up to two rear-guards in your front 
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/018 Shieldraizer (nova_grappler, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/019 Metalborg, Drion (dimension_police, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Metalborg, Lionetter" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your deck
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, and this unit's {i:11} is 30000 or greater, this unit gets {CRIT}1 until end of that bat
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/020 Metalborg, Bryknuckle (dimension_police, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/021 Infinitesimal Star-vader, Mayoron (link_joker, G1)
- [hand] #0 {ACT}{{RC}}:[{REST} this unit] If your vanguard is Legion, choose a card named "Star-vader, Blaster Joker" on your {VC}, and it gets {POWER}10000 until end of t

## BT17/022 Star-vader, Rejection Dragon (link_joker, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/023 Young Pirate Noble, Pinot Noir (granblue, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Pirate Belle, Pinot Blanc" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your
- [approx] #1 {AUTO}{{VC}}:[Put three cards from the top of your deck into your drop zone] When this unit Legion, you may pay the cost. If you do, choose a card from your dro  -- APPROX: the three cards are an effect step, not a cost (no retail 'top of deck into drop' cost type was found)
- [hand] #2 {AUTO}{{VC}}:[Choose one of your rear-guards, and retire it] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}5000 unti

## BT17/024 Reef Banshee (granblue, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/025 Peony Musketeer, Martina (neo_nectar, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Peony Musketeer, Toure" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your de
- [hand] #1 {ACT}{{VC}}:[{CB:1} & Choose five normal units with "Musketeer" in its card name from your drop zone, and put them on the bottom of your deck in any order] If t
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/026 Phalaenopsis Musketeer, Kirstie (neo_nectar, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## BT17/027 Perdition Dragon, Break Down Dragon (kagero, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Perdition Dragon Knight, Tarayev" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone in
- [approx] #1 {ACT}{{VC}}:[{CB:3}] If this unit is Legion, choose one of your opponent's rear-guards, and retire all of your opponent's rear-guards in the same column as that  -- APPROX: the player chooses the column, not a rear-guard in it (as BT17/002)
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/028 Perdition Dragon Knight, Ilham (kagero, G2)
- [hand] #0 {AUTO}{{RC}}:When your vanguard Legion, choose one of your opponent's rear-guards in the same column as this unit, and retire it.

## BT17/029 Perdition Dragon Knight, Tarayev (kagero, G2)
- [hand] #0 {AUTO}{{RC}}:When your opponent's rear-guard in the same column as this unit is put into the drop zone, if your vanguard is Legion, this unit gains {POWER}5000 

## BT17/030 Perdition Dragon, Whirlwind Dragon (kagero, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Perdition" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/031 Perdition Dragon, Tinder Spear Dracokid (kagero, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[{CB:1}] When an attack hits a vanguard during the battle this unit boosted ({i:38}), if your vanguard is Legion, you may pay the cost. If you do, 

## BT17/032 Perdition Dragon, Petal Flare Dracokid (kagero, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When your vanguard Legion, you may pay the cost. If you do, choose one of your vanguards, until end of turn, it gain

## BT17/033 Ancient Dragon, Magmaarmor (tachikaze, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Ancient Dragon, Knightarmor" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into yo
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & {SB:1}] During your battle phase, when your rear-guard is put into the drop zone, if this unit is Legion, you may pay the cost. If you do
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/034 Ancient Dragon, Tyrannobite (tachikaze, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is put into the drop zone from {RC}, if you have a vanguard with "Ancient Dragon" in its card name, you may pay the cost. If you 

## BT17/035 Ancient Dragon, Knightarmor (tachikaze, G2)
- [hand] #0 {AUTO}{{RC}}:[Choose another of your rear-guards with "Ancient Dragon" in its card name, and retire it] When this unit attacks a vanguard, if your vanguard is L

## BT17/036 Ultimate Raizer Dual-flare (nova_grappler, G2)
- [hand] #0 {AUTO}{{RC}}:During the turn that your vanguard Legion, when your vanguard attacks, {STAND} this unit, and this unit gets {POWER}5000 until end of turn. This ab

## BT17/037 Phoenixraizer Flame-wing (nova_grappler, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Raizer" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/038 Energyraizer (nova_grappler, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[{CB:1} & Put this unit into your soul] When an attack hits a vanguard during the battle that this unit boosted ({i:38}), if your vanguard is Legio

## BT17/039 Metalborg, Ur Buster (dimension_police, G2)
- [hand] #0 {AUTO}{{RC}}:When your vanguard Legion, choose one of your vanguards, and until end of turn, that unit gets {POWER}4000 and "{AUTO}{{VC}}:When this unit's attac

## BT17/040 Metalborg, Lionetter (dimension_police, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Metalborg" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/041 Metalborg, Yunbot (dimension_police, G1)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose one of your vanguards, and until end of turn, that unit gets "{AUTO}{{

## BT17/042 Metalborg, Blackboi (dimension_police, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [approx] #1 {ACT}{{RC}}:[{CB:2} & Choose four of your rear-guards with "Metalborg" in its card name, and put them into your soul] Search your deck for up to one card that c  -- APPROX: any grade 3 Metalborg can be chosen for the ride (the text: one that can Legion with the grade 2 on your VC); the Legion happens only if its mate is in the soul

## BT17/043 Ionization Star-vader, Hafnium (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Unrivaled Star-vader, Radon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into yo
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, choose units equal to the number of your opponent's locked cards from among your units, 
- [hand] #2 {ACT}{{VC}}:[{CB:2}] Choose one of your opponent's rear-guards in the back row, and lock it. (The locked card is turned face down, and cannot do anything. It tu

## BT17/044 Star-vader, Astro-reaper (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:[{SB:1}] When this unit's attack hits a vanguard, you may pay the cost. If you do, look at five cards from the top of your deck, search for up to o  -- exact: zone low 0xE0 (approxfix.c) matches the vanguard's and the Legion mate's names

## BT17/045 Star-vader, Sword Viper (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, if your vanguard is Legion, if your opponent has a locked card, choose one of your opponent's rear-guards,

## BT17/046 Flash Gun Star-vader, Osmium (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your opponent's locked cards, and that card cannot be unlocked during his or her next end ph

## BT17/047 Star-vader of Silence, Dilaton (link_joker, G2)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, if your vanguard is Legion, and the number of locked cards your opponent has is two or more, search your deck for up to

## BT17/048 Star-vader, Volt Line (link_joker, G1)
- [hand] #0 {AUTO}{{RC}}:When an attack hits a vanguard during the battle this unit boosted ({i:38}), choose one of your opponent's locked cards, and that card cannot be un

## BT17/049 Star-vader, Bravefang (link_joker, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When an attack hits a vanguard during the battle this unit boosted ({i:38}), if your vanguard is Legion, you may pay

## BT17/050 Star-vader, Robin Knight (link_joker, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[{CB:1} & Put this unit into your soul] If your vanguard is Legion, and your opponent has a locked card, choose a rear-guard in your opponent's fron

## BT17/051 Witch Doctor of the Dead Sea, Negrobolt (granblue, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Dragon Undead, Ghoul Dragon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into yo
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & Choose one of your rear-guards, and retire it] When this unit attacks a vanguard, if this unit is Legion, you may pay the cost. If you do
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## BT17/052 Pirate Belle, Pinot Blanc (granblue, G2)
- [hand] #0 {AUTO}{Drop Zone}:[{CB:1}] When your vanguard Legion, you may pay the cost. If you do, call this unit to {RC}.  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): retail drop-zone AUTOs have this shape (D-BT04/110#0: circle 9, select 0x230000, call; D-BT06/008#1 with [CB1]); event 908 goes out through the game's own fire_event, which reaches the drop zone as for those rows

## BT17/053 Dragon Undead, Ghoul Dragon (granblue, G2)
- [hand] #0 {AUTO}:When this unit is placed on {RC} from your drop zone, until end of turn, this unit gets "{AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one

## BT17/054 Peony Musketeer, Toure (neo_nectar, G2)
- [hand] #0 {AUTO}:[Choose another of your rear-guards with "Musketeer" in its card name, and retire it] When this unit is placed on {RC}, if your vanguard is Legion, you m

## BT17/055 Lycoris Musketeer, Saul (neo_nectar, G2)
- [hand] #0 {AUTO}{{RC}}:[Choose three normal units with "Musketeer" in its card name from your drop zone, and put them on the bottom of your deck in any order] During the 

## BT17/056 Camellia Musketeer, Tamara (neo_nectar, G1)
- [hand] #0 {AUTO}:[{CB:1}-card with "Musketeer in its card name] When this unit is placed on {RC}, you may pay the cost. If you do, choose one of your rear-guards, look at  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 0x1f (0x1400b60fe) takes the LIVE card of the last record chosen in select 0 and adds a same-name criterion to the query, whatever the zone high; the choice is in an earlier step, as the exe needs

## BT17/057 Perdition Berserker, Jaratkaru (kagero, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Perdition Mage, Asticah" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your d
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## BT17/058 Perdition Dancer, Eulalia (kagero, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1} & {SB:1}] When this unit attacks, you may pay the cost. If you do so, this unit gets {POWER}5000 until end of that battle.

## BT17/059 Perdition Dragon Knight, Jamileh (kagero, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/060 Perdition Dragon, Heat Wing Dragon (kagero, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When your vanguard's drive check reveals a grade 3 card, you may pay the cost. If you do, choose one of your opponent's rear-guards i  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): event 303 is dispatcher case 0x1402d52f0 'your card (this one too)', so it also fires for this unit on VC; the exe trigger check honours the grade

## BT17/062 Embodiment of Perdition, Sahr (kagero, G2)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {VC} or {RC}, if your opponent does not have any rear-guards in the same column as this unit, you may pay the cost. 

## BT17/063 Perdition Dragon Knight, Sabha (kagero, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:When this unit attacks a vanguard, if your opponent does not have any rear-guards in the same column as this unit, this unit gets {POWER}3000 

## BT17/064 Perdition Berserker, Manasa (kagero, G2)
- [hand] #0 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}10000 until end of turn.

## BT17/065 Perdition Wyvern, Boom (kagero, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## BT17/066 Seal Dragon Sprite, Mulciber (kagero, G1)
- [TEXT ONLY] #0 {CONT}{{RC}}:Your vanguard's "{LB:4}" is active even when you have three or less damage.

## BT17/067 Perdition Battler, Maleikoh (kagero, G1)
- [hand] #0 {AUTO}{{RC}}:[{SB:1}] During your main phase, when your opponent's rear-guard in the same column as this unit is put into the drop zone, if you have a vanguard 

## BT17/068 Perdition Battler, Maleisei (kagero, G1)
- [hand] #0 {AUTO}{{RC}}:During your main phase, when your opponent's rear-guard in the same column as this unit is put into the drop zone, this unit gets {POWER}3000 until

## BT17/069 Embodiment of Perdition, Majid (kagero, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {VC} or {RC}, if your opponent does not have any rear-guards in the same column as this unit, you may pay the cost. 

## BT17/070 Perdition Dragon Knight, Gia (kagero, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Perdition" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/071 Perdition Wyvern, Grue (kagero, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/072 Perdition Wyvern, Zekar (kagero, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}), if your opponent does not have any rear-guards in the same column as this unit, the boosted ({i:38}) unit gets {POW

## BT17/073 Perdition Dragon Knight, Sahar (kagero, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}5000 until end of turn.

## BT17/079 Perdition Dancer, Agafia (kagero, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT17/080 Perdition Cleric, Hakkai (kagero, G0)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Perdition" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/081 Ancient Dragon Twin Axe Warrior (tachikaze, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## BT17/082 Ancient Dragon, Tyrannoblaze (tachikaze, G1)
- [TEXT ONLY] #0 {CONT}{{RC}}:Your vanguard's "{LB:4}" is active even when you have three or less damage.

## BT17/083 Ancient Dragon, Crestrunner (tachikaze, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/084 Ancient Dragon, Babysaurus (tachikaze, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}:[{CB:1}] When this unit is put into the drop zone from {RC}, if your vanguard is Legion, you may pay the cost. If you do, search your deck for up to one   -- exact: zone low 0xE0 (approxfix.c) matches the vanguard's and the Legion mate's names

## BT17/086 Ancient Dragon, Chaoticbird (tachikaze, G0)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is put into the drop zone from {RC}, if you have a vanguard with "Ancient Dragon" in its card name, you may pay the cost. If you 

## BT17/087 Nobody from Olmeca (nova_grappler, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/088 Marineraizer Anchor-arm (nova_grappler, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Marineraizer High-torpedo" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## BT17/090 Wingraizer (nova_grappler, G2)
- [hand] #0 {CONT}{{VC}/{RC}}:During your turn, if you have another unit with "Raizer" in its card name in the same column as this unit, this unit gets {POWER}2000.

## BT17/091 Rapidraizer (nova_grappler, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## BT17/092 Cannonraizer (nova_grappler, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Raizer" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/093 Tankraizer (nova_grappler, G1)
- [hand] #0 {CONT}{{RC}}: If you have another unit with "Raizer" in its card name in the same column as this unit, this unit cannot be retired by card effects.

## BT17/094 Carvingraizer (nova_grappler, G1)
- [hand] #0 {CONT}{{RC}}:During your turn, all of your other units with "Raizer" in its card name in the same column as this unit get {POWER}2000.

## BT17/095 Reserveraizer (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/096 Space Bit (nova_grappler, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose another of your units, and that unit gets {POWER}5000 until end of tur

## BT17/097 Raizer Pilot, Huey (nova_grappler, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}5000 until end of turn.

## BT17/100 Raizer Girl, Kate (nova_grappler, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT17/101 Subliminal Gray (nova_grappler, G0)
- [hand] #0 {ACT}{{RC}}:[{SB:1} & Put this unit on the bottom of your deck] Draw a card, and shuffle your deck.

## BT17/102 Metalborg, Sandstorm (dimension_police, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/103 Metalborg, Scissorion (dimension_police, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Metalborg, Diggerion" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your deck
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## BT17/105 Metalborg, Russell Blizzard (dimension_police, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, choose up to two units on your {VC}, and those units get {POWER}3000 u

## BT17/106 Metalborg, Bulldump (dimension_police, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## BT17/107 Metalborg, X Blaise (dimension_police, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Metalborg" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT17/108 Metalborg, Mist Ghost (dimension_police, G1)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose up to two units on your {VC}, and those units get {POWER}4000 until en

## BT17/109 Metalborg, Black Doctor (dimension_police, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/110 Metalborg, Death Blade (dimension_police, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose another of your units, and that unit gets {POWER}5000 until end of tur

## BT17/111 Metalborg, Mec Rogue (dimension_police, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}5000 until end of turn.

## BT17/114 Metalborg, Black Nurse (dimension_police, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT17/115 Metalborg Operator, Kilika (dimension_police, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose up to two units on your {VC}, and those units get {POWER}3000 until end of turn.

## BT17/116 Star-vader, Metal Griffin (link_joker, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/117 Star-vader, Railstar Dragon (link_joker, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1} & {SB:1}] When this unit attacks, you may pay the cost. If you do so, this unit gets {POWER}5000 until end of that battle.

## BT17/118 Emission Line Star-vader, Antimony (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if the number of locked cards your opponent has is two or more, this unit gets {POWER}3000 until end of that battle.

## BT17/119 Bullet-mark Star-vader, Rhenium (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}10000 until end of turn.

## BT17/120 Ray Star-vader, Samarium (link_joker, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if the number of locked cards your opponent has is two or more, this unit gets {POWER}3000 until end of that battle.

## BT17/121 Eclipse Star-vader, Charcoal (link_joker, G1)
- [TEXT ONLY] #0 {CONT}{{RC}}:Your vanguard's "{LB:4}" is active even when you have three or less damage.

## BT17/122 Deception Star-vader, Nickel (link_joker, G1)
- [hand] #0 {AUTO}{{RC}}:[Choose a card from your hand, and discard it] When your opponent's rear-guard is locked due to an effect from one of your cards, if you have a van

## BT17/123 Star-vader, Grand Baboon (link_joker, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{SB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## BT17/124 Star-vader, Turndown Dragon (link_joker, G1)
- [hand] #0 {AUTO}:When this unit is placed on {GC}, if the number of locked cards your opponent has is two or more, this unit gets {SHIELD}10000 until end of that battle.

## BT17/125 Star-vader, Atom Router (link_joker, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC}, you may pay the cost. If you do, choose another of your units, and that unit gets {POWER}5000 until end of tur

## BT17/126 Star-vader, Archfox (link_joker, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[{SB:1}] When this unit boosts ({i:38}) a vanguard, you may pay the cost. If you do, the boosted ({i:38}) unit gets {POWER}3000 until end of that b

## BT17/127 Star-vader, Butterfly Effect (link_joker, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When your vanguard Legion, this unit gets {POWER}5000 until end of turn.

## BT17/129 Shockwave Star-vader, Dysprosium (link_joker, G0)
- [hand] #0 {AUTO}{{RC}}:[{CB:1} & Put this unit into your soul] During your opponent's end phase, when an opponent's locked card is unlocked, you may pay the cost. If you   -- the choice is the player's per activation (see BT13/007#0)

## BT17/130 Boatswain, Arman (granblue, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC} from your drop zone, this unit gets {POWER}3000 until end of turn.

## BT17/131 Brutal Shade (granblue, G1)
- [TEXT ONLY] #0 {CONT}{{RC}}:Your vanguard's "{LB:4}" is active even when you have three or less damage.

## BT17/132 Cleaving Shade (granblue, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/133 Fledgling Pirate, Pinot Gris (granblue, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When your vanguard Legion, you may pay the cost. If you do, choose a card from your drop zone, and call it to {RC}.

## BT17/136 Performing Zombie (granblue, G0)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, look at ten cards from the top of your deck, search for up to one card from among them, put it into your drop zone, and

## BT17/137 Carnation Musketeer, Rikhard (neo_nectar, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Carnation Musketeer, Pertti" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into yo
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## BT17/139 Platycodon Musketeer, Evelina (neo_nectar, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if you have another unit with the same card name as this unit, this unit gets {POWER}3000 until end of that battle.

## BT17/140 Narcissus Musketeer, Joachim (neo_nectar, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## BT17/141 Hydrangea Musketeer, Ivar (neo_nectar, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## BT17/142 Anemone Musketeer, Susanna (neo_nectar, G1)
- [hand] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, you may pay the cost. If you do, choose up to two cards from your damage zone, and turn them face up.

## BT17/143 Gypsophila Musketeer, Raisa (neo_nectar, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}:[{CB:1}] When this unit is put into the drop zone from {RC}, if your vanguard is Legion, you may pay the cost. If you do, look at four cards from the top

## TD17/001 Star-vader, Garnet Star Dragon (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Companion Star Star-vader, Photon" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone i
- [hand] #1 {AUTO}{{VC}}:When this unit Legion, choose a rear-guard in your opponent's front row and back row, and lock them. (The locked card is turned face down, and cann
- [exact] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## TD17/002 Star-vader, Graviton (link_joker, G3)
- [exact] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When this unit attacks, you may pay the cost. If you do, this unit gets {POWER}3000 until end of that battle.

## TD17/003 Heavy Blast Star-vader, Berkelium (link_joker, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Bomber Star-vader, Magnesium" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into y
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## TD17/005 Companion Star Star-vader, Photon (link_joker, G2)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, if you have a vanguard with "Star-vader" in its card name and your opponent has a locked card, choose one of your oppon

## TD17/006 Unrivaled Star-vader, Radon (link_joker, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Star-vader" in its card name, this unit gets {POWER}3000 until end of that battle.

## TD17/007 Star-vader, Sinister Eagle (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit attacks, if your vanguard is Legion, this unit gets {POWER}4000 until end of that battle.

## TD17/008 Star-vader, Stronghold (link_joker, G2)
- [hand] #0 {AUTO}:When this unit intercepts ({i:37}), this unit gets {SHIELD}5000 until end of that battle.

## TD17/009 Star-vader, Satellite Mirage (link_joker, G1)
- [hand] #0 {AUTO}{{RC}}:[Choose a card from your hand, and discard it] When this unit is placed on {RC}, if the number of locked cards your opponent has is two or more, yo

## TD17/010 Throwing Star-vader, Thorium (link_joker, G1)
- [exact] #0 {ACT}{{VC}/{RC}}:[{CB:1}] This unit gets {POWER}1000 until end of turn.

## TD17/011 Mana Shot Star-vader, Neon (link_joker, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Star-vader" in its card name, this unit gets {POWER}3000 until end of that battle.

## TD17/012 Star-vader, Crumble Mare (link_joker, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a vanguard, if your vanguard is Legion, the boosted ({i:38}) unit gets {POWER}4000 until end of that battle.

## TD17/013 Aperture Star-vader, Quantum (link_joker, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When this unit boosts ({i:38}), if the number of locked cards your opponent has is two or more, during this battle, the boosted ({i:38}) unit gets 

## TD17/017 Star-vader, Pixie Powder (link_joker, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)
