# GS-TD02 ability checklist

hand: 25, approx: 6

## GS-TD02/001 Fighting Fist Dragon, God Hand Dragon (nova_grappler, G3)
- [hand] #0 {CONT}{{VC}}{GB:2}:During your turn, all of your front row units get {POWER}2000 for each of your Point Counters.  -- exact (action 2792)
- [hand] #1 {AUTO}{{VC}}:When this unit attacks, {COST}[{CB:1} & Choose a card from your hand, and discard it], put a Point Counter on one of your point keepers, and this u  -- exact (action 2790 + number 2797)
- [hand] #2 {AUTO}{{VC}}{1/TURN}:When this unit is placed on {VC} or when your G unit is placed on your circles during your Stride Step, {COST}[{SB:1}], draw a card, and if  -- exact (event 2799 + action 2790)

## GS-TD02/002 Ice Fist Gaiss (nova_grappler, G2)
- [hand] #0 {AUTO}:When this unit is placed on {VC}, look at seven cards from the top of your deck, reveal up to one grade 3 or greater card with "God Hand" in its card nam  -- exact
- [hand] #1 {AUTO}{{RC}}{1/TURN}{GB:1}:When your vanguard attacks, if you have one or more Point Counters, {COST}[{CB:1}], {STAND} this unit.  -- exact (condition 2790)

## GS-TD02/003 Dividing Rose (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your opponent's rear-guards with the lowest power, and retire it. If a unit was retired, at   -- exact (filter 932, kaleb_clan.c)
- [hand] #1 {AUTO}{{RC}}{1/TURN}{GB:1}:When your vanguard attacks, if you have one or more Point Counters, {COST}[{CB:1}], {STAND} this unit.  -- exact (condition 2790)

## GS-TD02/004 Tap The Hyper (nova_grappler, G0)
- [hand] #0 {AUTO}:When this unit is rode upon by a grade 1, set this card into your order zone, and this card becomes a point keeper until end of fight.  -- exact
- [hand] #1 {CONT}{Order Zone}:You can have up to five Point Counters on this card.  -- exact: engine rule
- [hand] #2 {AUTO}{Order Zone}:When your unit's attack hits, put a Point Counter on this card.  -- exact: engine rule
- [hand] #3 {AUTO}{Order Zone}:At the end of your turn, remove all Point Counters from your cards.  -- exact: engine rule

## GS-TD02/005 Battledore Fighter (nova_grappler, G3)
- [approx] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, {COST}[{CB:1}], put a Point Counter on one of your point keepers, and during this battle, when calling guardians from   -- APPROX: 'this unit is on VC' = your vanguard has this card's name (another copy as vanguard would give the RC one 3000 each); action 46 is the game's own

## GS-TD02/006 Death Army Point Capture (nova_grappler, G3)
- [approx] #0 {ACT}{{VC}/{RC}}{1/TURN}:{COST}[{REST} this unit], put a Point Counter on one of your point keepers. Then if there is another "Death Army" unit in the same colu  -- APPROX: 'if this unit is on VC' = your vanguard has this card's name (another copy as vanguard would let the RC one draw too)

## GS-TD02/007 Brute the Beast (nova_grappler, G2)
- [hand] #0 {AUTO}{{RC}}{GB:1}:At the end of the battle this unit attacked a vanguard, if the attack did not hit, {COST}[Retire this unit], draw a card. Then if you have tw  -- exact (conditions 1077 / 2790)

## GS-TD02/008 Death Army That Lady (nova_grappler, G2)
- [approx] #0 {AUTO}{{RC}}{1/TURN}:When your other rear-guard with "Death Army" in its card name is placed in the same column as this unit, {COST}[{CB:1}], {STAND} this unit,  -- APPROX: the CB1 is always paid (the text waives it when that rear-guard was placed in your main phase)

## GS-TD02/009 Death Army Fort (nova_grappler, G2)
- [hand] #0 {CONT}{{VC}/{RC}}:Restraint (This unit cannot attack)
- [hand] #1 {ACT}{{VC}/{RC}}{1/TURN}:{COST}[{REST} one of your units], this unit loses "Restraint" until end of turn. Then put a Point Counter on one of your point keepers.  -- exact (action 2790)

## GS-TD02/010 Death Army That Guy (nova_grappler, G1)
- [approx] #0 {AUTO}{GB:1}:During your turn, when this card is discarded from your hand, {COST}[Remove one of your Point Counters], call this card to a back row {RC} as {REST  -- APPROX: 'remove one of your Point Counters' is an effect after the 'use it?' prompt (flags 0x10000, as 'you may'), not a cost (no cost type for it)

## GS-TD02/011 Stylish Announcer, Lightness Cool (nova_grappler, G1)
- [hand] #0 {AUTO}{{RC}}:At the end of the battle this unit boosted, {COST}[Put this unit into your soul], put a Point Counter on one of your point keepers. Then if your va  -- exact (action 2790)

## GS-TD02/012 Underling of the God Hand, Nocurve Sei (nova_grappler, G1)
- [hand] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:When this unit is placed on {GC}, {COST}[Choose a card from your hand, and discard it], choose one of your units that is being attacked, and that unit ca  -- exact: any card discarded, any of your units being attacked
- [hand] #2 {AUTO}:When this unit is placed on {VC}, draw a card.  -- exact

## GS-TD02/013 Wall Boy Second Wall (nova_grappler, G0)
- [hand] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## GS-TD02/017 Uncanny Dragon King, Azhdabalk (nova_grappler, G4)
- [hand] #0 {i:30}(Released when both fighters' vanguards are grade 3 or greater!)-Stride Step-[Choose cards from your hand with a total grade sum of 3 or greater, and disc
- [hand] #1 {AUTO}{{VC}}{1/TURN}:When your rear-guard attacks, {COST}[{CB:1} & Choose a face down card from your G zone, and turn it face up], put a Point Counter on one of  -- exact (action 2790 + number 2797). shortcut: step 0's '>= 1 rested front row RG' cancels the ability when none is rested (a front row attacker is always rested; only a back row attacker could miss it)

## GS-TD02/018 Powered Trooper, Singh (nova_grappler, G4)
- [hand] #0 [X-Access](Released when both fighters' vanguards are grade 3 or greater!)-Stride Step-[Choose a card from your hand, and discard it] Call this card to a front   -- exact (kaleb_xaccess.c)
- [approx] #1 {AUTO}:When this unit is placed on {RC}, {COST}[{CB:1} & Choose a face down card from your G zone, and turn it face up], this unit gets "{AUTO}{{RC}}{1/TURN}:At  -- APPROX: 'during your vanguard's first battle this turn' = until end of turn (wrong only for a vanguard that battles twice in one turn)

## GS-TD02/019 Meteokaiser, Stiffneid (nova_grappler, G4)
- [hand] #0 {i:60}(Released when both fighters' vanguards are grade 3 or greater and the number of face up G guardians in your G zone is three or less!)-Opponent Turn's Gua
- [hand] #1 {AUTO}:When this unit is placed on {GC}, put a Point Counter on one of your point keepers. Then if the number of cards in your hand is four or less, {COST}[{CB:  -- exact (action 2790)

## GS-TD02/020 Counter Sweep (nova_grappler, G4)
- [hand] #0 [G Order](Released when both fighters' vanguards are grade 3 or greater! You can only play one G Order a turn. When a G Order would be put into your deck, it is  -- exact (kaleb_clan.c); the played G Order goes to the drop (action 2796); a G Order put into the deck is not sent to the G zone (no card does it)
- [approx] #1 Play this when your opponent's card with "Sentinel" is placed on {GC}, with {COST}[Choose a card from your hand, and discard it]!!! Put a Point Counter on one o  -- APPROX: 'when your opponent's Sentinel is placed on GC' = at the beginning of your drive step while your opponent has a Sentinel on GC (no event for a Sentinel placed on GC exists)
