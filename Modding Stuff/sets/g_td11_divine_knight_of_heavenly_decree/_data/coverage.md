# G-TD11 ability checklist

hand: 21, exact: 1

## G-TD11/001 Divine Knight of Lore, Selfes (royal_paladin, G4)
- [hand] #0 (This card cannot be in your main deck)
- [hand] #1 {i:30}(Released when both players' vanguards are grade 3 or greater!)-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from  -- exact: Stride works from the #0 row (engine gunits.c, user-confirmed 2026-10-30 on G-TD01/001)
- [hand] #2 {AUTO}{{VC}}:[{SB:1}] When this unit attacks, you may pay the cost. If you do, choose any number of cards from your hand, bind them face down, choose one of you  -- exact (G-BT06/049 shape; probe c3b_td11_td12_probe.py)

## G-TD11/002 Conspicuous Knight, Concianus (royal_paladin, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}Brave (Active when you have three or less cards in your hand):[{CB:1}] When this unit attacks a vanguard, you may pay the cost. If you do, this

## G-TD11/003 Blue Sky Knight, Altmile (royal_paladin, G3)
- [hand] #0 {CONT}{{VC}}{GB:2}(Active if you have two or more face up G units in total on your {VC} or G zone):During your turn, all of the units in your front row get {POW  -- exact (G-TD02/002 #0's encoding)
- [hand] #1 {AUTO}{{VC}}:[{CB:1}] During your turn, when your G unit {i:30}, you may pay the cost. If you do, choose up to two cards from your hand, call them to separate {  -- exact (G-TD02/002 #1's encoding): 'call them to separate RC' = place 0 in call mode

## G-TD11/004 Devout Falx Dragon (royal_paladin, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When your other grade 2 or greater unit is placed on {RC  -- exact (event 64 = your other unit placed on RC; filter 18 grade >= 2)

## G-TD11/006 Flying Swallow Knight, Claus (royal_paladin, G2)
- [hand] #0 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit is placed on {RC}, if you have a vanguard with "Altm
- [hand] #1 {AUTO}{{RC}}Brave (Active when you have three or less cards in your hand):When this unit's attack hits a vanguard, you may return this unit to your hand.

## G-TD11/007 Knight of Honesty, Carausius (royal_paladin, G2)
- [hand] #0 {AUTO}{{RC}}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):[{CB:2}] When this unit attacks, you may pay the cost. If you

## G-TD11/008 Knight of Resilience, Baldus (royal_paladin, G2)
- [hand] #0 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit intercepts ({i:37}), this unit gets {SHIELD}10000 un

## G-TD11/009 Knight of Respect, Diotius (royal_paladin, G1)
- [hand] #0 {AUTO}{{RC}}:[{CB:1} & Retire this unit] When an attack hits a vanguard during the battle that this unit boosted ({i:38}) a unit with the brave ability, you may

## G-TD11/010 Support Sorcerer of Damascus (royal_paladin, G1)
- [hand] #0 {AUTO}{{RC}}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone)Brave (Active when you have three or less cards in your hand):

## G-TD11/011 Knight of Tomahawk (royal_paladin, G1)
- [hand] #0 {AUTO}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):When this unit is placed on {RC}, this unit gets {POWER}2000 until 
- [hand] #1 {CONT}(Deck)Brave (Active when you have three or less cards in your hand):This card gets grade +1.

## G-TD11/012 Walgal (royal_paladin, G1)
- [hand] #0 {CONT}:Sentinel(You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your units that is being   -- exact

## G-TD11/013 Knight of Discipline, Alectos (royal_paladin, G0)
- [hand] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}{GB:1}(Active if you have one or more face up G units in total on your {VC} or G zone):[{CB:1} & Put this unit into your soul] At the beginning of e  -- INEXACT: 'the brave abilities of your cards are active until end of turn' is not done (needs a g-engine piece: a turn flag the brave hand-count condition ORs with); event 38 is only YOUR battle phase (text: each battle phase)
- [hand] #2 {ACT}{{RC}}Brave (Active when you have three or less cards in your hand):[{REST} this unit] Choose one of your units, and it gets {POWER}3000 until end of turn.

## G-TD11/017 Knight of Pretty Sword (royal_paladin, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## G-TD11/018 Gliding Eagle (royal_paladin, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose one of your units, and until end of turn, it gets {POWER}3000.
