# G-RC01 ability checklist

hand: 75, exact: 13, approx: 1

## G-RC01/001 Holy Dragon, Sanctuary Guard Imperial (royal_paladin, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{CB:1}] If you have a heart card with "Sanctuary Guard" in its card name, choose one of your grade 1 or less rear-guards, and until end of 

## G-RC01/002 Arc Saver Dragon (royal_paladin, G4)
- [hand] #0 {AUTO}{{VC}}:[{CB:3} & {SB:3}] At the beginning of your main phase, you may pay the cost. If you do, choose up to one card each from your deck, soul, drop zone,  -- near: 'separate RC' is not enforced between the four picks (each pick chooses its own circle; the same circle twice replaces the first call), and the damage-zone card is picked after the first three were called
- [hand] #1 {CONT}:This card cannot be called to {RC}. (It cannot be superior called as well)  -- INEXACT: action 389 (status 215) stops the normal call only; a call by another card's effect (superior call) is not stopped (vgsim's exe reading, Game.can_call)

## G-RC01/003 Supremacy Black Dragon, Aurageyser Dragon (shadow_paladin, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & {SB:1} & Choose a face down card named "Supremacy Black Dragon, Aurageyser Dragon" from your G zone, turn it face up, choose two of your 

## G-RC01/004 Omniscience Regalia, Minerva (genesis, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}:[{CB:1} & {SB:3} & Choose three <<Genesis>> from your hand, and discard them] At the end of the battle that this unit attacked, you may pay t
- [hand] #1 {CONT}{{VC}}:If you have a card named "Regalia of Wisdom, Angelica" in your soul, this unit gets {POWER}2000.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/005 Dragonic Overlord the End (kagero, G3)
- [exact] #0 {CONT}{{VC}/{RC}}:If you have a non-<<Kagero>> vanguard or rear-guard, this unit gets {i:11}2000.
- [exact] #1 {CONT}{{VC}}:If you have a card named "Dragonic Overlord" in your soul, this unit gets {POWER}2000.
- [exact] #2 {AUTO}{{VC}}:[{CB:2} & Choose a card named "Dragonic Overlord the End" from your hand, and discard it] When this unit's attack hits, you may pay the cost. If yo

## G-RC01/006 Eradicator, Gauntlet Buster Dragon (narukami, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}:When your opponent's rear-guard is put into the drop zone due to an effect from one of your cards, this unit gets {POWER}3000/{CRIT}1 until e
- [hand] #1 {ACT}{{VC}}:[{CB:2}-card with "Eradicator" in its card name] Your opponent chooses one of his or her rear-guards, and retires it.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/007 Great Cosmic Hero, Grandgallop (dimension_police, G3)
- [hand] #0 {AUTO}{{VC}}{GB:2}:When this unit attacks a vanguard, if this unit's {i:11} is 22000 or greater, this unit gets drive check+1 until end of that battle.
- [hand] #1 {AUTO}{{VC}}:During your turn, when your G unit {i:30}, choose one of your vanguards, until end of turn, it gets {POWER}4000, and "{AUTO}{{VC}}:[{CB:1}] When th

## G-RC01/008 Star-vader, Chaos Breaker Dragon (link_joker, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}:[{SB:1}-card with "Star-vader" in its card name] During your opponent's end phase, when an opponent's locked card is unlocked, you may pay th  -- the choice is the player's per activation; by the rules each activation is tied to one unlocked unit, and the player orders the activations, which comes to the same choice
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{CB:1} & Choose a card with "Star-vader" in its card name from your hand, and discard it] Choose one of your opponent's rear-guards, and lo
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/009 Abominable One, Gilles de Rais (dark_irregulars, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[Choose a face down card named "Abominable One, Gilles de Rais" from your G zone, and turn it face up] If the number of cards in your soul i

## G-RC01/010 Nightmare Doll, Alice (pale_moon, G3)
- [exact] #0 {AUTO}{{RC}}:[{CB:1} & Put this unit into your soul] When this unit's attack hits, if you have a <<Pale Moon>> vanguard, you may pay the cost. If you do, choose

## G-RC01/011 Lord of the Seven Seas, Nightmist (granblue, G3)
- [hand] #0 {AUTO}{LB:4}:When a <<Granblue>> rides this unit, choose your vanguard, and until end of turn, that unit gets {POWER}10000 and choose up to two <<Granblue>> fro  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): 0x6b = this turn's Call history by the source card (target_collect 0x1400b2e39, delayed: the granting card), so the end-of-turn row finds them
- [hand] #1 {CONT}{{VC}}:During your turn, if the number of <<Granblue>> rear-guards you have is four or more, this unit gets {POWER}2000.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/012 Marine General of Heavenly Silk, Lambros (aqua_force, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:[Choose a face down card named "Marine General of Heavenly Silk, Lambros" from your G zone, and turn it face up] When this unit attacks a vanguard,

## G-RC01/013 Sanctuary Guard Arc (royal_paladin, G3)
- [hand] #0 {CONT}{{VC}}{GB:2}:During your turn, all of your grade 1 or less units get {POWER}5000.
- [hand] #1 {AUTO}{{VC}}:[Choose a card from your hand, and discard it] During your turn, when your unit with "Sanctuary Guard" in its original card name {i:30}, you may pa

## G-RC01/014 Excite Battle Sister, Gelato (oracle_think_tank, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}:[{SB:1}] When this unit is placed on {VC}, if you have a heart card with "Battle Sister" in its card name, you may pay the cost. If you do, look at the s

## G-RC01/015 Black-winged Swordbreaker (shadow_paladin, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC} from your deck, if you have a <<Shadow Paladin>> vanguard, you may pay the cost. If you do, draw a card.

## G-RC01/016 Salvation Lion, Grand Ezel Scissors (gold_paladin, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}:[{CB:2} & {SB:2}] Unlock all of your locked cards, if the number of <<Gold Paladin>> rear-guards you have is five, until end of turn, this uni
- [hand] #1 {CONT}{{VC}}:During your turn, this unit gets {POWER}1000 for each of your <<Gold Paladin>> rear-guards.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/017 Raven-haired Ezel (gold_paladin, G3)
- [hand] #0 {AUTO}{LB:5}:When this unit is placed on {VC} by riding from a grade 3 or greater unit with "Ezel" in its card name, until end of turn, this unit gets {POWER}10  -- near: 'from a grade 3+ Ezel' is read as 'rode from a grade 3+' AND 'a grade 3+ Ezel is in your soul' (the ride event only tells the grade): wrong only when you ride from a non-Ezel grade 3 with another grade 3 Ezel deeper in the soul

## G-RC01/018 Great Angel, Doom Brace (genesis, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{SB:3}] Choose up to two of your rear-guards, they get {POWER}5000 until end of turn, and if the number of cards in your soul is two or les

## G-RC01/019 Dueling Dragon, ZANBAKU (murakumo, G3)
- [exact] #0 {CONT}{{VC}/{RC}}:If you have a non-<<Murakumo>> vanguard or rear-guard, this unit gets {i:11}2000.
- [exact] #1 {AUTO}{{VC}}:At the beginning of your opponent's ride phase, if your opponent has a grade 3 or greater vanguard, your opponent may choose a card from his or her

## G-RC01/020 Fantasy Petal Storm, Shirayuki (murakumo, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}:[{CB:1} & Choose a card named "Fantasy Petal Storm, Shirayuki" from your hand, and discard it] At the beginning of the guard step of the batt
- [exact] #1 {CONT}{{VC}/{RC}}:Lord

## G-RC01/021 Beast Deity, Ethics Buster (nova_grappler, G3)
- [hand] #0 {AUTO}{LB:4}:When a <<Nova Grappler>> rides this unit, choose your vanguard, and until end of turn, that unit gets {POWER}10000 and "{AUTO}{{VC}}:When this unit
- [hand] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Nova Grappler>>, this unit gets {POWER}2000 until end of that battle.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/022 Bad End Dragger (spike_brothers, G3)
- [hand] #0 {AUTO}{LB:4}:When a <<Spike Brothers>> rides this unit, choose your vanguard, and until end of turn, that unit gets {POWER}10000 and "{AUTO}{{VC}}:When one of y
- [hand] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Spike Brothers>>, this unit gets {POWER}2000 until end of that battle.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/023 Blade Wing Reijy (dark_irregulars, G3)
- [exact] #0 {CONT}{{VC}}:If the number of <<Dark Irregulars>> in your soul is fifteen or more, this unit gets {CRIT}2.
- [exact] #1 {AUTO}:When this unit is placed on {VC}, choose one of your <<Dark Irregulars>> rear-guards, search your deck for up to three cards with the same name as that c

## G-RC01/024 Gadget Maiden Maki (gear_chronicle, G1)
- [hand] #0 {AUTO}:When this unit is placed on {VC} or {RC}, {SC:1}.

## G-RC01/025 Steam Maiden, Melem (gear_chronicle, G1)
- [hand] #0 {AUTO}{{RC}}{GB:1}:When this unit attacks a vanguard, you may have this unit get {POWER}4000 until end of that battle. If you do, at the end of that battle, ret

## G-RC01/026 Mike the Shipwright (granblue, G1)
- [hand] #0 {CONT}:You may have up to sixteen "Mike the Shipwright" in your deck.  -- exact: deck_limit 16
- [hand] #1 {ACT}{{VC}/{RC}}:[Choose one of your other "Mike the Shipwright" on {RC}, and put it into your soul] Increase this unit's {i:11} by this unit's {i:11} until end

## G-RC01/027 Unrivaled Blade Rogue, Cyclomatooth (megacolony, G3)
- [hand] #0 {AUTO}{LB:4}:When a <<Megacolony>> rides this unit, choose your vanguard, and until end of turn, that unit gets {POWER}10000, {REST} all of your opponent's unit  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): zone high 0x29 (VC + RC) is a zone_high_resolve zone; low 0xe = the opponent's
- [hand] #1 {CONT}{{VC}}:During your turn, if all of your opponent's vanguards and rear-guards are {REST}, this unit gets {POWER}2000.
- [hand] #2 {CONT}{{VC}/{RC}}:Lord

## G-RC01/028 Binoculus Tiger (great_nature, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:When this unit attacks a vanguard, choose another of your <<Great Nature>> rear-guards, and you may have that unit get {POWER}4000 until end o

## G-RC01/029 Sage of Transition, Lyron (royal_paladin, G1)
- [hand] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, you may pay the cost. If you do, draw a card.

## G-RC01/030 Hidden Edge Crow (shadow_paladin, G1)
- [hand] #0 {AUTO}{{RC}}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone): When this unit boosts ({i:38}), if the number of rear-guards

## G-RC01/031 Knight of Oblique Sundown, Radion (gold_paladin, G2)
- [hand] #0 {ACT}{{RC}} Unite (Active if you have called two or more cards to {RC} or {GC} during this turn):[{CB:1}] This unit gets {POWER}3000 until end of turn.

## G-RC01/032 Dragon Knight, Fallel (kagero, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:Blaze (At the beginning of each of your attacks, if you have more rear-guards than your opponent, your vanguard becomes blazing until end of t
- [hand] #1 {AUTO}{{RC}}{GB:1}:When this unit boosts ({i:38}) a vanguard with the blaze ability, the boosted ({i:38}) unit gets {POWER}5000 until end of that battle. Then, 

## G-RC01/033 Dragon Knight, Rulen (kagero, G2)
- [hand] #0 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit intercepts, choose one of your vanguards, and until   -- INEXACT: the granted / scheduled row is left out (its Super row was flagged)

## G-RC01/034 Detonix Drill Dragon (narukami, G3)
- [hand] #0 {AUTO}{LB:4}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, retire all rear-guards of all fighters.
- [hand] #1 {CONT}{{VC}}:During your turn, if your opponent has no rear-guards, this unit gets {POWER}10000.

## G-RC01/035 Ancient Dragon, Geoconda (tachikaze, G1)
- [hand] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, you may pay the cost. If you do, choose up to two cards in your damage zone, and turn them face up.

## G-RC01/036 Shading Star-vader, Sulfur (link_joker, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1} & Put this unit into your soul] When your opponent's locked card is unlocked during your opponent's end phase, you may pay the cost. If you  -- exact (same row as BT17/129)

## G-RC01/037 Acrobat Bear (pale_moon, G1)
- [hand] #0 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit is placed on {RC}, look at three cards from the top 

## G-RC01/038 Beginner Juggler Dracokid (pale_moon, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, put the top card of your deck into your soul, and if that card is a grade 3, until end of turn, this unit gets "{AUTO}{

## G-RC01/039 Steam Maiden, Kullasina (gear_chronicle, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, all fighters choose a card from their drop zone, and they may return that card to their deck. If they do, they shuffle 

## G-RC01/040 Zippy Zippy Worker (gear_chronicle, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, you may have this unit get grade -1 until end of turn.
- [hand] #1 {AUTO}:When this unit is placed on {RC}, you may have this unit get grade +1 until end of turn.

## G-RC01/041 Swordmaster Mimic (granblue, G1)
- [hand] #0 {AUTO} Hollow (When this unit is placed on {RC}, you may have it become hollowed. If you do, retire it at the end of turn)
- [hand] #1 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit is placed on {RC} from your drop zone, this unit get

## G-RC01/042 Sea Strolling Banshee (granblue, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC} from your drop zone, if you have a <<Granblue>> vanguard, you may pay the cost. If you do, draw a card.

## G-RC01/043 Ring Arpeggio, Mikoto (bermuda_triangle, G3)
- [hand] #0 {AUTO}{GB:1}:When this unit is placed on {RC}, choose up to one grade 1 or less card from your hand, and call it to a {RC} in the same column as this unit.  -- exact (place 3 as G-BT05/037)
- [hand] #1 {AUTO}:[{CB:1}] When this unit is returned to your hand from {RC}, you may pay the cost. If you do, choose a unit in your back row, and return it to your hand.

## G-RC01/044 Invite Roaring, Inray (bermuda_triangle, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:Harmony (When your other unit is placed in the same column as this unit, both units become in harmony until end of turn)
- [approx] #1 {ACT}{{RC}}:[{CB:1}] Choose one of your open {RC}, and move this unit to that {RC}. If you moved it, this unit gets {POWER}1000 until end of turn.  -- APPROX: +1000 even if it did not move (no open RC); a native 'it moved' condition is not known

## G-RC01/045 Dreaming Idol, Karen (bermuda_triangle, G2)
- [hand] #0 {AUTO}:[{CB:1} & {SB:1}] When this unit is returned to your hand from {RC}, you may pay the cost. If you do, draw a card.

## G-RC01/046 Mini Recital, Nakuru (bermuda_triangle, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:Harmony (When your other unit is placed in the same column as this unit, both units become in harmony until end of turn)  -- ok (Harmony pieces as G-CB01; their action-1065 step dropped)
- [hand] #1 {ACT}{{VC}/{RC}}:[{CB:1}] If this unit is in harmony, this unit gets {POWER}2000 until end of turn.

## G-RC01/047 Tidal Assault (aqua_force, G2)
- [hand] #0 {AUTO}{{RC}}{1/TURN}: At the end of the battle that this unit attacked a vanguard, if you have an <<Aqua Force>> vanguard, {STAND} this unit, and this unit gets

## G-RC01/048 Evil Armor General, Giraffa (megacolony, G3)
- [exact] #0 {CONT}{{VC}}:If you have a card named "Elite Mutant, Giraffa" in your soul, this unit gets {POWER}1000.
- [exact] #1 {AUTO}{{VC}}:[{CB:2} & Choose two of your <<Megacolony>> rear-guards, and retire them] When this unit's attack hits a vanguard, you may pay the cost. If you do,

## G-RC01/049 Black-spotted Flash Gun, Papilrae (megacolony, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, choose one of your other units in the same column as this unit, and it gets {POWER}2000 until end of turn. Then, if tha

## G-RC01/050 Dandelion Musketeer, Mirkka (neo_nectar, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a <<Neo Nectar>>, if you have a <<Neo Nectar>> vanguard, and your deck had been shuffled due to an effect from one o  -- exact (engine pr04.c history 370; add-on engines only, from the engine build that ships pr04.c)
