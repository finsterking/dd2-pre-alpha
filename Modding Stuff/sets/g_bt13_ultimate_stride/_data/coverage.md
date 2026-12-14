# G-BT13 ability checklist

hand: 203

## G-BT13/001 Zeroth Dragon of Inferno, Drachma (zeroth_dragon, G4)
- [hand] #0 Ultimate {i:30}(Released when the number of face up cards in your G zone is three or more! When it returns to the G zone, remove your G zone!)-Stride Step-[Choo  -- exact: the gate and cost here; 'when it returns to the G zone, remove your G zone' = the hidden REMOVE_GZONE row (event 1955 on circle 23 + action 164 on 0x470001; g-gaps 2026-11-29)
- [hand] #1 {AUTO}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, retire all of your opponent's units, bind them face up, your opponent chooses  -- INEXACT (shortcut): rear-guards are bound straight from RC (no 'retired' events); the old vanguard goes to soul by ride, not bind zone; with no hand card nothing is ridden

## G-BT13/002 Zeroth Dragon of Distant Sea, Megiddo (zeroth_dragon, G4)
- [hand] #0 Ultimate {i:30}(Released when the number of face up cards in your G zone is three or more! When it returns to the G zone, remove your G zone!)-Stride Step-[Choo  -- exact: the gate and cost here; 'when it returns to the G zone, remove your G zone' = the hidden REMOVE_GZONE row (event 1955 on circle 23 + action 164 on 0x470001; g-gaps 2026-11-29)
- [hand] #1 {AUTO}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, choose up to five cards in total from your hand or drop zone, call them to se  -- exact (zone high 0x33 hand + drop; forced test Megiddo)

## G-BT13/003 Supreme Heavenly Emperor Dragon, Dragonic Overlord "The Purge" (kagero, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[Choose a face down card from your G zone, turn it face up, choose a card with "Overlord" in its card name from your hand, and put it into y
- [hand] #2 {CONT}{{VC}}{GB:3}:This unit has the same number of drive as the number of cards in your opponent's damage zone.  -- near: the -3 is the printed drive; another drive change (e.g. drive -1 by an effect) is added on top instead of being overridden

## G-BT13/004 Marshal General of Surging Seas, Alexandros (aqua_force, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}Wave-2nd or 3rd time (Active during the specified battles of each turn):[{CB:1} & Choose a face down card from your G zone, and turn it face up] At 

## G-BT13/005 Fanatic Seraph, Gavrail Eden (angel_feather, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 Rescue 1-{ACT}{{VC}}{1/TURN}:[{SB:1} & Choose a face down card with the same card name as this unit from your G zone, and turn it face up] Choose a card from yo
- [hand] #2 {AUTO}{{VC}}:When this unit attacks, choose up to the same number of cards from your damage zone as the number of face up cards in your G zone, call them to sep

## G-BT13/006 Black Shock, Gavrail Prim (angel_feather, G3)
- [hand] #0 Rescue 1-{AUTO}{{VC}}:[Choose a card from your hand, and put it into your damage zone face up] When your G unit {i:30}, you may pay the cost. If you do, choose 
- [hand] #1 {CONT}{{VC}}{GB:2}:You may pay "{CB:1}-card with the rescue ability" as the cost for {i:30} of your G unit with the rescue ability.  -- exact (gc1.c P2 1972 / 623: the Stride asks which cost to pay; checked by the tools, not seen in game)

## G-BT13/007 Master Swordsman of First Light, Gurguit Helios (gold_paladin, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}Unite (Active if you have called two or more cards during this turn):[Choose a face down card with the same card name as this unit from your 
- [hand] #2 {CONT}{{VC}}{GB:3}:This unit gets {POWER}5000 for each of your rear-guards, and your opponent cannot call grade 1 or greater cards from hand to {GC} during the 

## G-BT13/008 Dragonic Overlord "The Destiny" (kagero, G3)
- [hand] #0 {AUTO}{{VC}}:[{SB:1}] When this unit is placed on {VC} from hand, or at the beginning of your ride phase, you may pay the cost. If you do, choose any circle oth  -- near: a circle is chosen through the card on it, so a locked card (not a unit) cannot be chosen and an empty circle cannot be chosen (which would do nothing)
- [hand] #1 {AUTO}{{VC}}:[{CB:1}] When your G unit {i:30}, you may pay the cost. If you do, choose one of your opponent's rear-guards, retire it, look at seven cards from t

## G-BT13/009 New Destruction Emperor, Gaia Devastate (tachikaze, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:Engorge
- [hand] #2 {AUTO}{{VC}}:[{CB:1} & Choose a face down card with the same card name as this unit from your G zone, and turn it face up] When this unit becomes engorged, you   -- near: a circle is chosen through the card on it, so locked cards cannot be chosen

## G-BT13/010 Dharma Deity of the Five Precepts, Yasuie Genma (murakumo, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{SB:1} & Choose a face down card with the same card name as this unit from your G zone, and turn it face up] Choose a card from your {RC} o
- [hand] #2 Shadowstitch-{AUTO}{{VC}}{GB:3}:At the end of the battle that this unit attacked a vanguard, if that attack did not hit, choose up to five of your units, and th

## G-BT13/011 Blue Wave Marshal Dragon, Flood Hazard Dragon (aqua_force, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & Choose a face down card with the same card name as this unit from your G zone, turn it face up, choose two cards from your hand, and disc
- [hand] #2 {CONT}{{VC}}{GB:3}:This unit gets drive +1, and all of your rear-guards in your front row with "Blue Wave" in their card names get {POWER}2000.

## G-BT13/012 Supreme Ruler of the Storm, Thavas (aqua_force, G3)
- [hand] #0 {AUTO}{{VC}}:When your G unit {i:30}, choose up to one card from your hand, call it to {RC}, choose one of your rear-guards, until end of turn, it gets "{CONT}{
- [hand] #1 {AUTO}{{RC}}{1/TURN}{GB:2} Wave-1st or 4th time (Active during the specified battles of each turn):[{CB:1}] At the end of the battle that this unit attacked, yo

## G-BT13/013 Blue Wave Marshal, Valeos (aqua_force, G3)
- [hand] #0 {AUTO}{{VC}}:[{CB:1}] At the beginning of your ride phase, you may pay the cost. If you do, choose up to one card with "Blue Wave" in its card name from your ha
- [hand] #1 {AUTO}{{VC}}:[{SB:1}]‐card with "Blue Wave" in its card name] When your G unit with "Blue Wave" in its original card name {i:30}, you may pay the cost. If you d  -- INEXACT (shortcut): 'original card name' = name part filter 2 (as every G row with event 186); a Legion vanguard keeps its mate's base power (0x1401163a0 adds it); a later base-power change by another effect wins. Checked by the tools, not seen in game

## G-BT13/014 Black Prepare, Arakiba (angel_feather, G1)
- [hand] #0 {CONT}:Sentinel
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC} from hand, you may pay the cost. If you do, choose one of your units, and
- [hand] #2 Rescue 1-{AUTO}(Damage zone):At the beginning of the guard step that your unit with the rescue ability is attacked, you may "call this face up card to your {GC}

## G-BT13/015 Eradicate Celestial, Raviel (angel_feather, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/016 Flash Fang Liberator, Garmore Excel (gold_paladin, G3)
- [hand] #0 {AUTO}{{VC}}:[{CB:1}] When your G unit with "Liberator" or "Garmore" in its original card name {i:30}, you may pay the cost. If you do, look at three cards from  -- INEXACT: a G unit named Garmore but not Liberator does not trigger it (the exe ANDs a second trigger filter)
- [hand] #1 {AUTO}{{VC}}{GB:1}:[Choose two of your rear-guards with "Liberator" in their card names, and put them on the top or bottom of your deck in any order] At the end

## G-BT13/017 Liberator, Shaggy Rabbit (gold_paladin, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/018 Dragon Dancer, Tara (kagero, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/019 Convalesce Aunis (tachikaze, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/020 Stealth Fiend, Tamayuki (murakumo, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/021 Black Horn King, Bullpower Agrias (spike_brothers, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:[{CB:1} & Choose a face down card with the same card name as this unit from your G zone, and turn it face up] When this unit attacks, you may pay t

## G-BT13/022 Giant, Rising Great Star (spike_brothers, G3)
- [hand] #0 {AUTO}{{RC}}:Charge
- [hand] #1 {AUTO}:[{CB:1} & Choose a card from your hand, and put it into your soul] When this unit is placed on {VC} or {RC}, you may pay the cost. If you do, search your
- [hand] #2 {AUTO}{{VC}}{GB:2}:At the end of each turn, if the number of your rear-guards is two or less, choose one of your rear-guards, and you may put it into your soul.

## G-BT13/023 Dudley Cheers, Linsey (spike_brothers, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/024 Blue Storm Breaking Dragon, Engulf Maelstrom (aqua_force, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {CONT}{{VC}}Wave-4th time only:Your opponent cannot call cards from his or her hand or G zone to {GC} with grade less than the number of cards with "Maelstrom"   -- near: with five or more Maelstrom cards in your soul the grade 4 cards (G guardians from the G zone) are not stopped (281 is hand only, four steps)
- [hand] #2 {ACT}{{VC}}{1/TURN}:[Choose a face down card from your G zone, and turn it face up] If the number of face up cards with "Maelstrom" in their card names in your 

## G-BT13/025 Blue Storm Supreme Dragon, Lordly Maelstrom (aqua_force, G3)
- [hand] #0 {AUTO}{{VC}}:[{CB:1}] When your G unit with "Maelstrom" in its original card name {i:30}, you may pay the cost. If you do, choose a card from your drop zone, pu
- [hand] #1 {AUTO}{{VC}}{GB:2}:{CB:1} At the end of your turn, if you attacked four or more times this turn, you may pay the cost. If you do, draw a card, your opponent cho

## G-BT13/026 Blue Wave Shield General, Yorgos (aqua_force, G1)
- [hand] #0 {CONT}:Sentinel
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC} from hand, you may pay the cost. If you do, choose one of your units with
- [hand] #2 {ACT}(Drop zone){GB:1}:[Bind this card face up] Choose one of your rear-guards with "Blue Wave" in its card name, and until end of turn, it gets "{CONT}{{RC}}:T

## G-BT13/027 Blue Wave Engineer, Refit Sailor (aqua_force, G0)
- [hand] #0 {AUTO}:[Bind this card face up & Choose another card with "{i:4}Heal" from your drop zone, and bind it face up] When this card is discarded for the cost of call  -- exact (event 1963, gc1.c G guardian package)

## G-BT13/028 Holy Celestial, Raguel (angel_feather, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:[Choose a card from your hand, and put it into your damage zone face up] When this unit attacks, if you have a heart card with "Celestial" in its c  -- INEXACT: text only (905 on zone 0x10001 with amount2 -6: a select mode, not a count, by hand)

## G-BT13/029 Holy Seraph, Parashel (angel_feather, G4)
- [hand] #0 [G Guardian](Usable when both fighters' vanguards are grade 3 or greater, and the number of face up G guardians in your G zone is three or less)-Opponent Turn's
- [hand] #1 {CONT}{{GC}}:During the battle that your opponent's vanguard attacked, if the number of face down cards in your damage zone is two or more, this unit gets {SHIE

## G-BT13/030 Grafting Celestial, Jhudiel (angel_feather, G3)
- [hand] #0 {AUTO}{{VC}}:[{CB:1}]‐card with the same card name as any of your units and "Celestial" in its card name] At the beginning of your ride phase, you may pay the c
- [hand] #1 {AUTO}{{VC}}:[{SB:1}] When your G unit with "Celestial" in its original card name {i:30}, you may pay the cost. If you do, search for one card from your deck, p

## G-BT13/031 Black Carve, Ezezel (angel_feather, G2)
- [hand] #0 Rescue 1-{AUTO}(Damage zone){GB:1}:{CB:1} When your unit with the rescue ability attacks, you may pay the cost. If you do, call this face up card to {RC}. If yo

## G-BT13/032 Black Call, Nakir (angel_feather, G1)
- [hand] #0 {AUTO}:[Choose a grade 3 card from your hand, and reveal it] When this unit is placed on {RC} from hand, you may pay the cost. If you do, search your deck for u
- [hand] #1 {CONT}{Hand}:While you are paying the cost for {i:30}, this card gets grade +2.  -- exact: grade 1 + 2 = the retail row's 'as a grade 3'

## G-BT13/033 Shining True Liberator, Solemn Glitter (gold_paladin, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{CB:1}] If you have a heart card with "Liberator" in its card name, look at three cards from the top of your deck, call up to two cards wit

## G-BT13/034 Knight of Sunny Day, Salonius (gold_paladin, G2)
- [hand] #0 {CONT}{{RC}}Unite (Active if you have called two or more cards during this turn):If you have a grade 4 vanguard with "Gurguit" in its card name, all of your uni
- [hand] #1 {AUTO}{{RC}}:At the beginning of the guard step that your vanguard with "Gurguit" in its card name is attacked, you may put this card into your soul. If you do,

## G-BT13/035 Liberator, Improve Falcon (gold_paladin, G1)
- [hand] #0 {CONT}:Sentinel
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC} from hand, you may pay the cost. If you do, choose one of your units, and
- [hand] #2 {ACT}(Drop zone):[Choose another card from your drop zone with the same card name as this card, and bind it face up] Choose up to two cards in any of your circl

## G-BT13/036 Supreme Heavenly Emperor Dragon, Accend Grave Dragon (kagero, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {AUTO}{{VC}}:Blaze (At the beginning of each of your attacks, if you have more rear-guards than your opponent, your vanguard becomes blazing until end of turn)
- [hand] #2 {ACT}{{VC}}{1/TURN}:[{CB:1} & Choose a face down card from your G zone, and turn it face up] Until end of turn, this unit gets "{AUTO}{{VC}}:When this blazing u

## G-BT13/037 Glow Heater Dragon (kagero, G2)
- [hand] #0 {AUTO}:When this unit is placed on {VC} or {RC}, choose up to one card from your hand, reveal it, and if neither that card nor your vanguard is a card with "Ove
- [hand] #1 {CONT}{{RC}}:If you have a grade 4 vanguard with "Overlord" in its original card name, this unit gets {POWER}2000 for each card in your opponent's damage zone.

## G-BT13/038 Light Wave Dragon, Chasmolukes (tachikaze, G2)
- [hand] #0 {AUTO}:When this unit is placed on {VC} or {RC}, choose up to one card from your hand, reveal it, and if neither that card nor your vanguard is a card with "Gai
- [hand] #1 {CONT}{{RC}}:If you have a grade 4 vanguard with "Gaia" in its card name, this unit gets {POWER}3000 for each face up card with the engorge ability in your G zo

## G-BT13/039 Heavy Bullet Dragon, Diablocannon (tachikaze, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:Engorge (When this unit attacks, you may retire one or more of your other rear-guards. If you do, it is engorged until end of turn)
- [hand] #1 {CONT}{{RC}}:If you have a vanguard with "Gaia" in its card name, this unit gets {POWER}2000.
- [hand] #2 {AUTO}{GB:1}:[Choose a card from your hand, and discard it] When this engorged unit is retired from {RC} for the effect or cost of your vanguard with the engorg  -- INEXACT: text only (cond 802 sub-condition 16: no mapping; numbers our cards never use: cond 1338)

## G-BT13/040 Prism Bird (tachikaze, G1)
- [hand] #0 {AUTO}:[Choose a grade 3 card from your hand, and reveal it] When this unit is placed on {RC} from hand, you may pay the cost. If you do, search your deck for u
- [hand] #1 {CONT}{Hand}:While you are paying the cost for {i:30}, this card gets grade +2.  -- exact: grade 1 + 2 = the retail row's 'as a grade 3'

## G-BT13/041 Sweetly Smiling Ice Petal, Shirayuki (murakumo, G4)
- [hand] #0 {i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] {i:30} this card on your {VC} fro
- [hand] #1 {ACT}{{VC}}{1/TURN}:[{CB:1} & Choose a face down card with "Shirayuki" in its card name from your G zone, and turn it face up] If you have a heart card with "Sh
- [hand] #2 {CONT}{{VC}}{GB:3}:All of your rear-guards with "Shirayuki" in their card names can attack from the back row.

## G-BT13/042 Six Flowers of Phantasms, Shirayuki (murakumo, G3)
- [hand] #0 {CONT}Deck/Hand:This card is also regarded as "Fantasy Petal Storm, Shirayuki".
- [hand] #1 {AUTO}{{VC}}:[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] When this unit attacks or is attacked, 

## G-BT13/043 Stealth Rogue of Revenge, Ooboshi (murakumo, G2)
- [hand] #0 {AUTO}{{RC}}:When this unit is chosen due to the effects of your opponent's card, choose up to two of your cards in your circles other than {VC} and {GC}, and r
- [hand] #1 Shadowstitch-{AUTO}{{RC}}{1/TURN}{GB:2}:At the end of the battle that your other unit attacked a vanguard, and that attack did not hit, if you have a vanguard w

## G-BT13/044 Gateway Stealth Rogue, Ataka (murakumo, G1)
- [hand] #0 {AUTO}:[Choose a grade 3 card from your hand, and reveal it] When this unit is placed on {RC} from hand, you may pay the cost. If you do, search your deck for u
- [hand] #1 {CONT}{Hand}:While you are paying the cost for {i:30}, this card gets grade +2.  -- exact: grade 1 + 2 = the retail row's 'as a grade 3'

## G-BT13/045 Durable Barrier, Hecaton Gyace (spike_brothers, G4)
- [hand] #0 [G Guardian](Usable when both fighters' vanguards are grade 3 or greater, and the number of face up G guardians in your G zone is three or less)-Opponent Turn's
- [hand] #1 {AUTO}:When this unit is placed on {GC}, choose up to three cards from your drop zone or soul with different grades, and put them on the bottom of your deck in 

## G-BT13/046 Cold-blooded Advisor, Cunning Brain (spike_brothers, G1)
- [hand] #0 {CONT}:Sentinel
- [hand] #1 {AUTO}{{RC}}:Charge
- [hand] #2 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC} from hand, you may pay the cost. If you do, choose one of your units, and
- [hand] #3 {AUTO}:When this unit is put into your deck from {RC}, choose up to three cards from your drop zone, bind them face up, choose a unit, and it gets {POWER}10000 

## G-BT13/047 Blue Wave Armor General, Galfilia (aqua_force, G4)
- [hand] #0 [G Guardian](Usable when both fighters' vanguards are grade 3 or greater, and the number of face up G guardians in your G zone is three or less)-Opponent Turn's
- [hand] #1 {CONT}{{GC}}Wave-2nd or 3rd time (Active during the specified battles of each turn):This unit gets {SHIELD}5000.
- [hand] #2 {ACT}G zone:[{SB:1} & Turn this card face down] Choose a card on your circle or in your damage zone, and turn it face up.  -- INEXACT: text only (numbers our cards never use: action 1306)

## G-BT13/048 Blue Storm Soldier, Eldermoss (aqua_force, G2)
- [hand] #0 {AUTO}:When this unit is placed on {VC} or {RC}, choose up to one card from your hand, reveal it, and if neither that card nor your vanguard is a card with "Mae
- [hand] #1 {ACT}{{RC}}{1/TURN}:[{CB:1} & Choose a card with "Maelstrom" in its card name from your drop zone, and put it into your soul] Until end of turn, this unit can a

## G-BT13/049 Blue Wave Marine General, Galleass (aqua_force, G2)
- [hand] #0 {AUTO}{{RC}}{1/TURN}{GB:1}:[{CB:1} & Choose a card with "Blue Wave" in its card name from your hand, and discard it] When this unit attacks, if you have a vangu

## G-BT13/050 Blue Wave Marine General, Foivos (aqua_force, G2)
- [hand] #0 {AUTO}{{RC}}Wave-3rd time only (This ability is active during the specified battles of each turn):[{CB:1}] When this unit attacks a vanguard, if you have a vang

## G-BT13/051 Kelpie Rider, Nikki (aqua_force, G1)
- [hand] #0 {AUTO}:[Choose a grade 3 card from your hand, and reveal it] When this unit is placed on {RC} from hand, you may pay the cost. If you do, search your deck for u
- [hand] #1 {CONT}{Hand}:While you are paying the cost for {i:30}, this card gets grade +2.  -- exact: grade 1 + 2 = the retail row's 'as a grade 3'

## G-BT13/052 Mixed Element, Colburn (cray_elemental, G4)
- [hand] #0 [G Guardian](Usable when both fighters' vanguards are grade 3 or greater, and the number of face up G guardians in your G zone is three or less)-Opponent Turn's
- [hand] #1 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {GC} during the battle that your opponent's vanguard attacked, you may pay the

## G-BT13/053 Black Wisdom, Sraosha (angel_feather, G3)
- [hand] #0 Rescue 1-{ACT}{{RC}}{1/TURN}{GB:1}:{CB:1} Choose a card from your damage zone, heal it, choose one of your vanguards, and deal one damage. (Perform a damage che
- [hand] #1 {AUTO}{{RC}}{1/TURN}{GB:1}:[{CB:1} & {SB:1}] When your card with the rescue ability is put into your damage zone, you may pay the cost. If you do, put the top c

## G-BT13/054 Antibody Pegasus (angel_feather, G2)
- [hand] #0 {CONT}{{VC}/{RC}}/{GC}:Resist (This unit cannot be chosen by the effects of your opponent's cards)
- [hand] #1 {AUTO}{{RC}}{GB:1}:[{CB:1} & {SB:1}] When your card is put into the drop zone from your damage zone during your turn, if you have a vanguard with "Gavrail" in i

## G-BT13/055 Thermic Shot Nurse (angel_feather, G2)
- [hand] #0 {AUTO}{GB:1}:When this card is put into the drop zone from your damage zone, {SC:1}, if it is due to the effect of your card with the rescue ability, you may ca

## G-BT13/056 Kind Care, Sartael (angel_feather, G1)
- [hand] #0 {AUTO}{{RC}}{GB:1}:[Put this unit on the bottom of your deck] When your card is put into your damage zone during your turn, you may pay the cost. If you do, {SC

## G-BT13/057 Black Talent, Lyla (angel_feather, G1)
- [hand] #0 {CONT}{{RC}}:During the turn that your card is put into the drop zone from your damage zone, this unit gets {POWER}6000.  -- INEXACT: text only (numbers our cards never use: cond 1341)
- [hand] #1 Rescue 1-{AUTO}{GB:2}:{SB:1} When this unit is placed on {RC} from your damage zone, you may pay the cost. If you do, choose a card from your damage zone, heal 

## G-BT13/058 Doctoroid Doritas (angel_feather, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a unit with the rescue ability, this unit gets {POWER}2000 until end of that battle.
- [hand] #1 Rescue 1-{AUTO}{{RC}}{GB:1}:{CB:1} When an attack hits a vanguard during the battle that this unit boosted ({i:38}), you may pay the cost. If you do, choose a c

## G-BT13/059 Initial Celestial, Ruhiel (angel_feather, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When your unit with "Celestial" in its card name is placed on {VC}, you may pay the cost. If you do, {CC:1}. If you   -- INEXACT: text only (event 499 with filter 9 0x780002fa in slot 2: no mapping (sub-event 8); filter 9 value 0x780002fa is not a card id (a Super-only meaning: G sentinels' 0x2000002)

## G-BT13/060 Black Curse, Muriel (angel_feather, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {ACT}{{RC}}{GB:1}:[{CB:1} & Put this unit into your soul] Put the top card of your deck into your damage zone face up, choose a face up card from your damage zo

## G-BT13/062 Nutrient Angel (angel_feather, G0)
- [hand] #0 {ACT}{{RC}}{GB:1}:[{CB:1} & Put this unit into your soul] Choose up to two cards in total on your circle or in your damage zone, and turn them face up.

## G-BT13/063 Doctoroid Radlas (angel_feather, G0)
- [hand] #0 {ACT}(Damage zone):[Turn this card face down] Choose one of your units, and it gets {POWER}3000 until end of turn.

## G-BT13/064 Militant Act Dragon (gold_paladin, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When your G unit {i:30}, you may pay the cost. If you do, put all of the cards in your other circles other than {VC} on the bottom of

## G-BT13/065 Ajargal Liberator (gold_paladin, G2)
- [hand] #0 {AUTO}{GB:1}:[{CB:1} & {SB:1}] When this unit is placed on {RC} from your deck due to the effect of your card with "Liberator" in its original card name, you ma  -- INEXACT: text only (their cond 1061 (by the effect of your card with <part> in its original name): the number is ours with another meaning, by hand; numbers our cards never use: co)

## G-BT13/066 Easgal Liberator (gold_paladin, G1)
- [hand] #0 {ACT}{{RC}}/Hand:[Bind this card face up] Choose one of your units or locked cards, unlock it, and it gets {POWER}2000 until end of turn.
- [hand] #1 {AUTO}{{RC}}:[Put this unit on the bottom of your deck] At the beginning of your ride phase, if you have a vanguard with "Liberator" in its card name, you may p  -- INEXACT: text only (numbers our cards never use: action 936)

## G-BT13/067 Knight of Insolation, Carinus (gold_paladin, G1)
- [hand] #0 {CONT}{{RC}}:If you have a vanguard with the unite ability, this unit gets "{CONT}{{RC}}:Resist".
- [hand] #1 {ACT}{{RC}}{GB:1} Unite (Active if you have called two or more cards during this turn):[{REST} this unit] Choose one of your units, and it gets {POWER}4000 unti

## G-BT13/068 Liberator, Board Andalusian (gold_paladin, G1)
- [hand] #0 {AUTO}{{RC}}{1/TURN}{GB:1}:When your other unit is placed on {RC}, if you have a vanguard with "Liberator" in its card name, this unit gets {POWER}7000 until en

## G-BT13/069 Young Lion Liberator, Romanus (gold_paladin, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {ACT}{{RC}}{GB:1}:[{CB:1} & Retire this unit] If you have a vanguard with "Liberator" in its card name, choose up to two of your units with "Liberator" in their

## G-BT13/071 Dragon Knight, Ysaar (kagero, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:Blaze (At the beginning of each of your attacks, if you have more rear-guards than your opponent, your vanguard becomes blazing until end of t
- [hand] #1 {AUTO}{{RC}}{GB:2}:{SB:1} When this unit attacks, if you have a blazing vanguard with "Blademaster" in its card name, you may pay the cost. If you do, until end  -- exact (Blademaster part 534, G test engine)

## G-BT13/072 Burning Horn Evolute (kagero, G2)
- [hand] #0 {AUTO}:[{SB:1} & Choose a card with "Overlord" in its card name from your hand, and reveal it] When this unit is placed on {RC}, you may pay the cost. If you do
- [hand] #1 {CONT}{{RC}}:If you have a grade 4 vanguard with "Overlord" in its original card name, this unit gets {POWER}2000 for each card in your opponent's damage zone.

## G-BT13/073 Doom Bringer High Flame (kagero, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, choose up to two cards with "Overlord" in their card names from your drop zone, return them to your deck, and if you re
- [hand] #1 {AUTO}{{RC}}:[Retire this unit] At the beginning of your ride phase, you may pay the cost. If you do, until end of turn, you may {i:30} without paying the cost   -- exact with the engine's free-Stride piece (only an 'Overlord' G unit's next Stride is free); checked by the tools, not seen in game

## G-BT13/074 Dragon Knight, Naim (kagero, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:Blaze (At the beginning of each of your attacks, if you have more rear-guards than your opponent, your vanguard becomes blazing until end of t
- [hand] #1 {AUTO}{{RC}}{GB:1}:When this unit attacks or boosts ({i:38}), if you have a blazing vanguard with "Blademaster" in its card name, you may have this unit get {PO  -- exact (Blademaster part 534, G test engine)

## G-BT13/075 Recuperate Dracokid (kagero, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{{RC}}:[{CB:1}] When this unit attacks or boosts ({i:38}), if you have a vanguard with the blaze ability, you may pay the cost. If you do, this unit gets 

## G-BT13/076 Lizard Attacker, Conroe (kagero, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {ACT}{{RC}}:[{CB:1} & Put this unit into your soul & Choose a card with "Overlord" in its card name from your hand, and reveal it] Look at seven cards from the 

## G-BT13/077 Fire Chase Dragon (kagero, G0)
- [hand] #0 {AUTO}{{RC}}{GB:1}:[Retire this unit] When your opponent's unit in the same column as this unit is retired during your turn, you may pay the cost. If you do, re  -- exact (event 226 retail; filter 917 test engine)

## G-BT13/078 Great Cannon Dragon, Heavy Arzene (tachikaze, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}:Engorge (When this unit attacks, you may retire one or more of your other rear-guards. If you do, it is engorged until end of turn)
- [hand] #1 {AUTO}{GB:1}:{CB:1} When this engorged unit is retired from {RC} for the effect or cost of your vanguard with the engorge ability, you may pay the cost. If you   -- near: fires on any retire by your Engorge vanguard (effect or cost), engorged or not (the marker does not survive the move)

## G-BT13/079 Savage Ranger (tachikaze, G2)
- [hand] #0 {AUTO}{{RC}}{GB:1}:[{SB:2} & Retire this unit] When your vanguard becomes engorged, you may pay the cost. If you do, draw a card, {CC:2}, choose up to two of yo  -- exact (test engine: 915 + 0x103 dispatch g-gaps-9)

## G-BT13/080 Gliding Dragon, Dimorglide (tachikaze, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:Engorge (When this unit attacks, you may retire one or more of your other rear-guards. If you do, it is engorged until end of turn)
- [hand] #1 {AUTO}:[{SB:1} & Put this unit on the bottom of your deck] When this unit is retired from {RC} due to the effect of your unit's engorge ability, you may pay the

## G-BT13/081 Buckshot Dragon, Spread Amarga (tachikaze, G1)
- [hand] #0 {AUTO}{GB:1}:{CB:1} When this unit is retired from {RC} for the effect or cost of any card during your turn, you may pay the cost. If you do, draw a card, choos

## G-BT13/082 Black Wing Dragon, Raven Ptera (tachikaze, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:Engorge (When this unit attacks, you may retire one or more of your other rear-guards. If you do, it is engorged until end of turn)
- [hand] #1 {AUTO}{GB:1}:{SB:1} When this unit is retired from {RC} for the effect or cost of your vanguard with the engorge ability, you may pay the cost. If you do, call 

## G-BT13/083 Savage Conjurer (tachikaze, G1)
- [hand] #0 {AUTO}{GB:1}:[{SB:1} & Bind this card face up & Choose a sentinel from your drop zone, and bind it face up] When this unit is retired from {GC}, if the attack d

## G-BT13/084 Child Dragon, Little Tyranno (tachikaze, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{GB:1}:[{CB:1} & Put this card into your soul] When this unit is retired from {RC} for the effect or cost of your vanguard with the engorge ability, you m

## G-BT13/085 Furious Hair Stealth Rogue, Ikkaku (murakumo, G3)
- [hand] #0 {AUTO}:When this unit is placed on {VC} or {RC}, choose a card in your circle other than {VC}, and you may put it on the bottom of your deck. If you do, this un
- [hand] #1 Shadowstitch-{AUTO}{{VC}/{RC}}{GB:1}:{CB:1} At the end of the battle that this unit attacked a vanguard, if that attack did not hit, you may pay the cost. If yo

## G-BT13/086 Stealth Rogue of Enmity, Sodehagi (murakumo, G2)
- [hand] #0 Shadowstitch-{AUTO}{{RC}}{1/TURN}{GB:2}:[{CB:1} & Choose one of your other "Stealth Rogue of Enmity, Sodehagi" from your {RC}, and put it on the bottom of your 

## G-BT13/087 Stealth Beast, Instant Swapper (murakumo, G2)
- [hand] #0 Shadowstitch-{AUTO}{{RC}}{GB:1}:[{CB:1} & Retire this unit] At the end of the battle that this unit attacked a vanguard, if that attack did not hit, you may pay

## G-BT13/088 Stealth Rogue of Entertainment, Senbei (murakumo, G1)
- [hand] #0 {ACT}{{RC}}{1/TURN}:[{CB:1} & Choose a card from your drop zone, and put it on the bottom of your deck] Choose two of your units, and until end of turn, one uni
- [hand] #1 {ACT}(Hand){GB:1}:[{SB:1} & Discard this card] Choose a card in your circle other than {VC}, and put it on the bottom of your deck. If you do, draw two cards.

## G-BT13/089 Stealth Beast, Siren Fox (murakumo, G1)
- [hand] #0 Shadowstitch-{AUTO}{{RC}}{GB:1}:[{CB:1} & Put this unit into your soul] At the end of the battle that your unit with "Yasuie" in its card name attacked a vangua  -- exact (action 914 + approxfix slot 2 + always-on event 35 row in soul/drop)

## G-BT13/090 Disciple Stealth Rogue, Minosuke (murakumo, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When an attack hits a vanguard during the battle that this unit boosted ({i:38}) a unit with the shadowstitch abilit

## G-BT13/091 Stealth Rogue of Unhappiness, Shirasagi (murakumo, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose one of your units, and it gets {POWER}3000 until end of turn.

## G-BT13/092 Power Flicker (spike_brothers, G3)
- [hand] #0 {AUTO}{{VC}/{RC}}{GB:1}:{CB:1} At the end of the battle that this unit attacked, you may pay the cost. If you do, choose up to one card from your hand, call it 

## G-BT13/093 Prompt Cheetah (spike_brothers, G2)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {AUTO}{{RC}}{GB:1}:{SB:1} When this charging unit attacks a vanguard, this unit gets {POWER}5000 until end of that battle, and at the end of that battle, you ma

## G-BT13/094 Laser Blackguard (spike_brothers, G2)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {CONT}{{RC}}{GB:1}:If this unit is charging, this unit gets {POWER}5000.
- [hand] #2 {AUTO}{GB:1}:[{CB:1} & Choose a card from your hand, and put it into your soul] When this charging unit is put into your deck from {RC}, you may pay the cost. I  -- near: fires on any put into your deck from RC, charging or not (the charging marker does not survive the move; Charge's own end-of-battle deck bottom is the usual way); may call to the RC it left

## G-BT13/095 Jet Power Dusty (spike_brothers, G2)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {AUTO}{{RC}}{GB:1}:When this unit is boosted ({i:38}), if this unit is charging, this unit gets {POWER}5000 until end of that battle. Then, if it was boosted ({

## G-BT13/096 Fake Bomber (spike_brothers, G1)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {CONT}{{RC}}:If this unit is charging, this unit gets {POWER}5000, and "{AUTO}{{RC}}{GB:1}:{SB:2} When this unit boosts ({i:38}), if you have a vanguard with "R

## G-BT13/097 Jet Motor Dosty (spike_brothers, G1)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {AUTO}{{RC}}{GB:1}:When this unit boosts ({i:38}) a rear-guard with the charge ability, this unit gets {POWER}3000 until end of that battle, and if the boosted 

## G-BT13/098 Prospective Starkie (spike_brothers, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #2 {CONT}{{RC}}:If this unit is charging, all of your charging units get {POWER}2000, and this unit gets "{AUTO}:When this unit is put into your deck from {RC}, {C  -- INEXACT: the granted / scheduled row is left out (its Super row was flagged)

## G-BT13/100 Dudley Schemer (spike_brothers, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose one of your units, and it gets {POWER}3000 until end of turn.

## G-BT13/101 Mecha Instructor (spike_brothers, G0)
- [hand] #0 {AUTO}{{RC}}:Charge (During the turn this unit is placed on {RC} due to an effect, you may have it become charging. If you do, put it on the bottom of your deck
- [hand] #1 {AUTO}{GB:1}:[Choose a card from your hand, and put it into your soul] When this unit is put into your deck from {RC}, you may pay the cost. If you do, choose o

## G-BT13/102 Blue Wave Dragon, Arsenal Fleet Dragon (aqua_force, G3)
- [hand] #0 {AUTO}{{RC}}{1/TURN}{GB:1}:{CB:1}‐card with "Blue Wave" in its card name] When this unit attacks, you may pay the cost. If you do, until end of turn, this unit 
- [hand] #1 {AUTO}(Drop zone):[{SB:1}] When your vanguard with "Blue Wave" in its card name {STAND} due to the effect of your card, you may pay the cost. If you do, return   -- near: an opponent's effect that {STAND}s your Blue Wave vanguard would trigger it too (no such card in the pool)

## G-BT13/103 Battle Siren, Cipla (aqua_force, G2)
- [hand] #0 {CONT}{{RC}}:If you have a vanguard with "Thavas" in its card name, this unit gets {POWER}2000, and "{CONT}{{RC}}:Resist".
- [hand] #1 {AUTO}{{RC}}{GB:1} Wave-2nd to 4th time (Active during the specified battles of each turn):[{CB:1}] When this unit attacks a vanguard, if you have a vanguard wi

## G-BT13/104 Blue Wave Marine General, Medla (aqua_force, G2)
- [hand] #0 {CONT}{{RC}}:Resist (This unit cannot be chosen by the effects of your opponent's cards)
- [hand] #1 {CONT}{{RC}}{GB:1}:If you have a vanguard with "Blue Wave" in its card name, this unit gets "{CONT}{{RC}}:This unit can attack from the back row." and "{AUTO}{{

## G-BT13/105 Blue Wave Soldier Senior, Beragios (aqua_force, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC} from hand, look at seven cards from the top of your deck, reveal up to one "Blue Wave Marshal, Valeos" from among them,   -- INEXACT: text only (action 905 amount 8388610 / 3: no mapping)
- [hand] #1 {AUTO}{{RC}}:When your vanguard with "Blue Wave" in its card name {STAND}, {STAND} this unit.

## G-BT13/106 Dragon Rider, Dinos (aqua_force, G1)
- [hand] #0 {CONT}{{RC}}:If you have a vanguard with "Thavas" in its card name, this unit gets "{CONT}{{RC}}:Resist".
- [hand] #1 {AUTO}{{RC}}{GB:1} Wave-1st or 4th time (Active during the specified battles of each turn):[{SB:1}] When this unit boosts ({i:38}), if you have a vanguard with 

## G-BT13/107 Blue Wave Recruit, Kosty (aqua_force, G0)
- [hand] #0 {AUTO}:Forerunner
- [hand] #1 {AUTO}{{RC}}:[{CB:1} & Retire this unit] At the end of the battle that this unit boosted ({i:38}) a rear-guard with "Blue Wave" in its card name, you may pay th

## G-BT13/108 Blue Wave Soldier, Brutal Trooper (aqua_force, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit on the top of your deck] If you have a vanguard with "Blue Wave" in its card name, choose up to one of your vanguards, and until end 

## G-BT13/109 Blue Wave Soldier, Bluegill Trooper (aqua_force, G0)
- [hand] #0 {ACT}{{RC}}:[Put this unit into your soul] Choose one of your units, and it gets {POWER}3000 until end of turn.

## G-BT13/110 Blue Wave Soldier, Twinhead Shark (aqua_force, G0)
- [hand] #0 {ACT}{{RC}}{GB:1}:[Retire this unit] Choose any number of your rear-guards, exchange any of their positions, and draw a card.  -- INEXACT: text only (numbers our cards never use: action 1059)
