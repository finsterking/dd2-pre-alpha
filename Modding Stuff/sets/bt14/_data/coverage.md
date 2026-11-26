# BT14 ability checklist

hand: 75, exact: 38, shape: 29

## BT14/001 Broken Heart Jewel Knight, Ashlei "Яeverse" (royal_paladin, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:1} & Choose one of your rear-guards with "Jewel Knight" in its card name, and loc
- [hand] #1 {CONT}{{VC}}:If you have a card named "Pure Heart Jewel Knight, Ashlei" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/002 Liberator of Bonds, Gancelot Zenith (gold_paladin, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:1}-card with "Liberator" in its card name & Choose one of your grade 2 or less r  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): the cost selector's zone (0x30009) gives the candidates for every type (0x1402dcd80)
- [hand] #1 {CONT}{{VC}}:If you have a card named "Solitary Liberator, Gancelot" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/003 Salvation Lion, Grand Ezel Scissors (gold_paladin, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:2} & {SB:2}] Unlock all of your locked cards, if the number of <<Gold Paladin>> r
- [hand] #1 {CONT}{{VC}}:During your turn, this unit gets {POWER}1000 for each of your <<Gold Paladin>> rear-guards.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/004 Sunlight Goddess, Yatagarasu (genesis, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{SB:9}] When this unit attacks a vanguard, you may pay the cost. If you do, draw two
- [hand] #1 {AUTO}{{VC}}:During the battle that this unit was attacked, when your <<Genesis>> guardian is put into the drop zone, put that card into your soul. This ability  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): CONT targets go through the query (0x5f = GC) and action 88 is status 47 AppendAutoAbility, as retail D-BT13/061#0's CONT grant
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/005 Omniscience Regalia, Minerva (genesis, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:1} & {SB:3} & Choose three <<Genesis>> from your hand, and discard them] At the 
- [shape] #1 {CONT}{{VC}}:If you have a card named "Regalia of Wisdom, Angelica" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/006 Dauntless Dominate Dragon "Яeverse" (kagero, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:1} & Choose one of your <<Kagero>> rear-guards, and lock it] Until end of turn, t
- [hand] #1 {CONT}{{VC}}:If you have a card named "Dauntless Drive Dragon" in your soul, this unit gets {POWER}2000.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/007 Eradicator, Ignition Dragon (narukami, G3)
- [hand] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):[{CB:1}] When a <<Narukami>> rides this unit, you may pay the cost. If you do, your opponen
- [shape] #1 {AUTO}{{VC}}:When this unit attacks, if the number of rear-guards you have is more than your opponent's, this unit gets {POWER}2000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/008 Eradicator, Tempest Bolt Dragon (narukami, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:3}-card with "Eradicator" in its card name] Retire all rear-guards of all fighter  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): zone high 0xe resolves like 3 (rear-guards) in zone_high_resolve 0x1400b8980
- [hand] #1 {CONT}{{VC}}:During your turn, this unit gets {POWER}2000 for each of all fighter's open {RC}.  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): actions 334 / 80 are status 1 Power with a per-x amount (action -> status table), which a CONT applies like any status
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/009 Sanctuary of Light, Planetal Dragon (royal_paladin, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit attacks a vanguard, all of your units with "Sanctuary of Light" in its
- [hand] #1 {AUTO}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, search your deck for up to one card with "Sanctuary of Light" in its card nam
- [shape] #2 {CONT}{{VC}}:If you have a card named "Sanctuary of Light, Determinator" in your soul, this unit gets {POWER}1000.

## BT14/010 Banding Jewel Knight, Miranda (royal_paladin, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Ashlei" in its card name, this unit gets {POWER}2000 until end of that battle.
- [hand] #1 {AUTO}{{RC}}:When this unit's attack hits a vanguard, if you have a vanguard with "Ashlei" in its card name, choose one of your <<Royal Paladin>>, and that unit

## BT14/011 Summoning Jewel Knight, Gloria (royal_paladin, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, if you have a <<Royal Paladin>> vanguard, you may pay the cost. If you do, reveal five cards from th  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): 0x1e (revealed cards) is a history list that goes through the target query's filters (0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian

## BT14/012 Sword Formation Liberator, Igraine (gold_paladin, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, if you have a <<Gold Paladin>> vanguard, you may pay the cost. If you do, reveal five cards from the  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): 0x1e (revealed cards) is a history list that goes through the target query's filters (0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian

## BT14/013 Shield Goddess, Aegis (genesis, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, if you have a <<Genesis>> vanguard, you may pay the cost. If you do, reveal five cards from the top   -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): 0x1e (revealed cards) is a history list that goes through the target query's filters (0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian

## BT14/014 Covert Demonic Dragon, Kagura Bloome (murakumo, G3)
- [hand] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):[{CB:1}] When a <<Murakumo>> rides this unit, you may pay the cost. If you do, choose your   -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): zone low 0x1f = same name as select 0's chosen card (0x1400b60ac, list kept until the next select starts); 0x6b at the end of the turn = this turn's Call history by this card
- [shape] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Murakumo>>, this unit gets {POWER}2000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/015 Covert Demonic Dragon, Hyakki Vogue "Яeverse" (murakumo, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[Choose two of your <<Murakumo>> rear-guards, and lock them] Choose up to three of you
- [hand] #1 {AUTO}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, search your deck for up to one card named "Covert Demonic Dragon, Hyakki Vogu
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/016 Silver Snow, Sasame (murakumo, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [hand] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, if you have a <<Murakumo>> vanguard, you may pay the cost. If you do, reveal five cards from the top  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): 0x1e (revealed cards) is a history list that goes through the target query's filters (0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian

## BT14/017 Eradicator, Lorentz Force Dragon (narukami, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your grade 3 unit with "Eradicator" in its card name is placed on {VC}, you may pay the cost. If you do, your opponent chooses one of

## BT14/018 Maiden of Venus Trap "Яeverse" (neo_nectar, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:1} & Choose one of your <<Neo Nectar>> rear-guards, and lock it] Look at up to fi
- [hand] #1 {ACT}{{VC}}:[{CB:1}] This unit gets {POWER}2000 until end of turn.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/019 Deep Green Lord, Master Wisteria (neo_nectar, G3)
- [hand] #0 {AUTO}{LB:4}(This ability is active if you have four or more damage):[{CB:1}] When a <<Neo Nectar>> rides this unit, you may pay the cost. If you do, choose up 
- [shape] #1 {AUTO}{{VC}}:When this unit is boosted ({i:38}) by a <<Neo Nectar>>, this unit gets {POWER}2000 until end of that battle.
- [exact] #2 {CONT}{{VC}/{RC}}:Lord (If you have a unit without a same clan as this unit, this unit cannot attack)

## BT14/020 Red Rose Musketeer, Antonio (neo_nectar, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [exact] #1 {AUTO}:[Choose a <<Neo Nectar>> from your hand, and discard it] When this unit is placed on {GC}, you may pay the cost. If you do, choose one of your <<Neo Nect

## BT14/021 Sanctuary of Light, Determinator (royal_paladin, G2)
- [shape] #0 {CONT}{{VC}}:If you have a card named "Sanctuary of Light, Little Storm" in your soul, this unit gets {POWER}1000.
- [hand] #1 {AUTO}:When this unit rides a card named "Sanctuary of Light, Little Storm", if you have a card named "Sanctuary of Light, Planet Lancer" in your soul, search y

## BT14/022 Linking Jewel Knight, Tilda (royal_paladin, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your grade 3 unit with "Jewel Knight" in its card name is placed on {VC}, you may pay the cost. If you do, search your deck for up to

## BT14/023 Sanctuary of Light, Planet Lancer (royal_paladin, G0)
- [hand] #0 {AUTO}:When a card named "Sanctuary of Light, Little Storm" rides this unit, look at up to seven cards from the top of your deck, search for up to one card name
- [hand] #1 {AUTO}:When a <<Royal Paladin>> not named "Sanctuary of Light, Little Storm" rides this unit, you may call this card to {RC}.

## BT14/024 Treasure Liberator, Calogrenant (gold_paladin, G3)
- [hand] #0 {AUTO}{{VC}}:[{CB:1}] When this unit's drive check reveals a grade 3 <<Gold Paladin>>, you may pay the cost. If you do, look at the top card of your deck, searc
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}3000 until end of that battle.

## BT14/025 Blue Skies Liberator, Hengist (gold_paladin, G2)
- [shape] #0 {AUTO}{{VC}/{RC}}:[{CB:2}] When this unit's attack hits, if you have a <<Gold Paladin>> vanguard, you may pay the cost. If you do, draw a card.

## BT14/026 Burning Scale Knight, Eliwood (gold_paladin, G2)
- [hand] #0 {AUTO}{{RC}}:[{CB:1}] When your grade 3 unit with "Ezel" in its card name is placed on {VC}, you may pay the cost. If you do, look at the top card of your deck,

## BT14/027 Battle Maiden, Mizuha (genesis, G3)
- [hand] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{SB:3}] When this unit attacks a vanguard, you may pay the cost. If you do, this uni
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}3000 until end of that battle.

## BT14/028 Goddess of Trees, Jupiter (genesis, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Regalia" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT14/029 Battle Maiden, Amenohoakari (genesis, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When this unit boosts ({i:38}) a grade 3 <<Genesis>>, you may {SC:1}.

## BT14/030 Vorpal Cannon Dragon (kagero, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit attacks a vanguard, this unit gets {POWER}5000 until end of that battl
- [exact] #1 {AUTO}:[{CB:2}] When this unit is placed on {VC}, you may pay the cost. If you do, choose one of your opponent's grade 2 or less rear-guards, and retire it.

## BT14/031 Flame Dance, Agni (kagero, G3)
- [hand] #0 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit's battle opponent's {i:11} is 12000 or greater, this unit gets {POWER}10000 until end of that battl
- [shape] #1 {AUTO}{{RC}}:When this unit attacks a vanguard, if you have a <<Kagero>> vanguard, this unit gets {POWER}2000 until end of that battle.

## BT14/032 Dominate Drive Dragon (kagero, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Dauntless" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT14/033 Dragon Knight, Akram (kagero, G1)
- [hand] #0 {AUTO}{{RC}}:[{SB:1}] When this unit boosts ({i:38}) a unit with "Dauntless" in its card name, you may pay the cost. If you do, the boosted unit gets {POWER}600

## BT14/034 Dragon Knight, Sadegh (kagero, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When your opponent's rear-guard is put into the drop zone due to an effect from one of your cards, if you have a <<K

## BT14/035 Truth Seeking Stealth Rogue, Amakusa (murakumo, G3)
- [exact] #0 {AUTO}{{VC}}{LB:4}(This ability is active if you have four or more damage):When this unit attacks a vanguard, this unit gets {POWER}5000 until end of that battl
- [shape] #1 {AUTO}{{RC}}:When this unit attacks a vanguard, if you have a <<Murakumo>> vanguard, this unit gets {POWER}2000 until end of that battle.

## BT14/036 Demonic Hair Stealth Rogue, Grenjin (murakumo, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When this unit's attack hits a vanguard, if this unit is boosted ({i:38}) by a <<Murakumo>>, and you have a <<Murakumo>> vanguard, yo

## BT14/037 Bangasa Stealth Rogue, Sukerock (murakumo, G1)
- [hand] #0 {ACT}{{RC}}:[{SB:1}] If you have a <<Murakumo>> vanguard, choose one of your open {RC}, and move this unit to that circle. (The state of the card does not chang

## BT14/038 Deadly Eradicator, Ouei (narukami, G1)
- [hand] #0 {AUTO}{{RC}}:[Put this unit into your soul] When your grade 3 <<Narukami>> is placed on {VC}, you may pay the cost. If you do, choose one of your opponent's rea

## BT14/039 Spirit Beads Eradicator, Nata (narukami, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul] Choose your vanguard with "Eradicator" in its card name, and until end of turn, this unit gets "{AUTO}{{VC}}:When you

## BT14/040 White Rose Musketeer, Alberto (neo_nectar, G2)
- [shape] #0 {AUTO}{{VC}/{RC}}:When this unit's attack hits a vanguard, if you have a <<Neo Nectar>> vanguard, choose a card from your damage zone, and turn it face up.

## BT14/041 Maiden of Cherry Bloom (neo_nectar, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1} & {SB:1}] When this unit's attack hits a vanguard, if you have a <<Neo Nectar>> vanguard, you may pay the cost. If you do, search your

## BT14/042 Maiden of Cherry Stone (neo_nectar, G1)
- [hand] #0 {AUTO}{{RC}}:[Put this unit on the top of your deck] When an attack hits a vanguard during the battle that this unit boosted ({i:38}), if you have a <<Neo Necta

## BT14/043 Knight of Frevor, Hector (royal_paladin, G3)
- [shape] #0 {AUTO}{{VC}}:When this unit's drive check reveals a <<Royal Paladin>>, this unit gets {POWER}2000 until end of that battle.

## BT14/044 Mystical Hermit (royal_paladin, G3)
- [shape] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your <<Royal Paladin>>, and that unit gets {POWER}3000 until end of turn.

## BT14/045 Jewel Knight, Tranmy (royal_paladin, G2)
- [shape] #0 {AUTO}:[{CB:1}] When this unit is placed on {VC} or {RC}, if you have a <<Royal Paladin>> vanguard, you may pay the cost. If you do, put the top card of your de

## BT14/046 Sanctuary of Light, Little Storm (royal_paladin, G1)
- [shape] #0 {CONT}{{VC}}:If you have a card named "Sanctuary of Light, Planet Lancer" in your soul, this unit gets {POWER}1000.
- [hand] #1 {AUTO}:When a grade 2 <<Royal Paladin>> not named "Sanctuary of Light, Determinator" rides this unit, if you have a card named "Sanctuary of Light, Planet Lance

## BT14/047 Jewel Knight, Melmy (royal_paladin, G1)
- [shape] #0 {AUTO}:[{CB:1}] When this unit is placed on {VC} or {RC}, if you have a <<Royal Paladin>> vanguard, you may pay the cost. If you do, put the top card of your de

## BT14/048 Security Jewel Knight, Alwain (royal_paladin, G1)
- [hand] #0 {ACT}{{RC}}:[Choose a grade 3 card with "Ashlei" in its card name from your drop zone, and put it on the bottom of your deck] If you have a <<Royal Paladin>> va  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type (0x1402dcd80); type 0xB = pay kind 0xc FightActReturnDeck

## BT14/049 Desire Jewel Knight, Heloise (royal_paladin, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:When this unit boosts ({i:38}), if the number of your other "Jewel Knight" rear-guards is three or more, the boosted ({i:38}) unit gets {POWER}3000

## BT14/053 Jewel Knight, Hilmy (royal_paladin, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT14/054 Sacred Guardian Beast, Ceryneia (gold_paladin, G3)
- [shape] #0 {AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your <<Gold Paladin>>, and that unit gets {POWER}3000 until end of turn.

## BT14/055 Liberator, Burning Blow (gold_paladin, G3)
- [shape] #0 {AUTO}{{VC}}:When this unit's drive check reveals a <<Gold Paladin>>, this unit gets {POWER}2000 until end of that battle.

## BT14/056 Dolgal Liberator (gold_paladin, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}] When another of your units with "Liberator" in its card name attacks, and hits a vanguard, if you have a <<Gold Paladin>> vanguard, y  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): the hit event is read during the battle, so 'the opponent's vanguard is being attacked' names the unit that was hit; both codes pass the exe checks

## BT14/057 Sacred Twin Beast, Black Lion (gold_paladin, G2)
- [shape] #0 {CONT}{{VC}/{RC}}:During your turn, if the number of <<Gold Paladin>> rear-guards you have is four or more, this unit gets {POWER}3000.

## BT14/058 Blue Axe Knight, Taliesin (gold_paladin, G2)
- [hand] #0 {AUTO}{{RC}}:When your grade 3 <<Gold Paladin>> is placed on {VC}, this unit gets {POWER}10000 until end of turn.

## BT14/059 Knight of Passion, Torre (gold_paladin, G1)
- [exact] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Ezel" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT14/060 Sacred Twin Beast, White Lion (gold_paladin, G1)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, if you have a vanguard with "Ezel" in its card name, you may pay the cost. If you do, {SC:1}, put the top card

## BT14/061 Flying Sword Liberator, Gorlois (gold_paladin, G1)
- [hand] #0 {ACT}{{RC}}:[Choose a grade 3 card with "Gancelot" in its card name from your drop zone, and put it on the bottom of your deck] If you have a <<Gold Paladin>> v  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type (0x1402dcd80); type 0xB = pay kind 0xc FightActReturnDeck

## BT14/062 Knife Throwing Knight, Maleagant (gold_paladin, G1)
- [hand] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, if you have a <<Gold Paladin>> vanguard, you may pay the cost. If you do, choose up to two cards from your dam

## BT14/063 Scarlet Lion Cub, Caria (gold_paladin, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When an attack hits a vanguard during the battle that this unit boosted ({i:38}) a vanguard with "Ezel" in its card 

## BT14/065 Naapgal Liberator (gold_paladin, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT14/066 Angelic Wiseman (genesis, G3)
- [shape] #0 {AUTO}{{VC}/{RC}}:[{SB:3}] When this unit attacks, if you have a <<Genesis>> vanguard, you may pay the cost. If you do, this unit gets {POWER}4000 until end of 

## BT14/067 Myth Guard, Fomalhaut (genesis, G3)
- [shape] #0 {AUTO}{{VC}}:When this unit's drive check reveals a <<Genesis>>, this unit gets {POWER}2000 until end of that battle.

## BT14/068 Witch of Grapes, Grappa (genesis, G2)
- [hand] #0 {AUTO}:When this card is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, you may {SC:2}.

## BT14/069 Myth Guard, Denebola (genesis, G2)
- [hand] #0 {AUTO}{{RC}}:When your "Myth Guard, Denebola" is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, this unit gets {POWER}3000 until end

## BT14/070 Battle Maiden, Kayanarumi (genesis, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if the number of rear-guards you have is more than your opponent's, this unit gets {POWER}3000 until end of that battl

## BT14/071 Witch of Oranges, Valencia (genesis, G1)
- [hand] #0 {AUTO}:When this card is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, you may {SC:2}.

## BT14/072 Myth Guard, Achernar (genesis, G1)
- [hand] #0 {AUTO}{{RC}}:When your "Myth Guard, Achernar" is put into the drop zone from your soul, if you have a <<Genesis>> vanguard, this unit gets {POWER}3000 until end

## BT14/073 Goddess of Union, Yuno (genesis, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Regalia" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT14/074 Ordain Owl (genesis, G1)
- [hand] #0 {ACT}{{RC}}:[Choose a grade 3 card with "Regalia" in its card name from your drop zone, and put it on the bottom of your deck] If you have a <<Genesis>> vanguar  -- exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type (0x1402dcd80); type 0xB = pay kind 0xc FightActReturnDeck

## BT14/075 Spectral Sheep (genesis, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul & Choose a card from your hand, and discard it] If you have a <<Genesis>> vanguard, draw a card.

## BT14/076 Dragon Knight, Jaral (kagero, G3)
- [shape] #0 {AUTO}{{VC}}:When this unit's drive check reveals a <<Kagero>>, this unit gets {POWER}2000 until end of that battle.

## BT14/077 Flame Star Seal Dragon Knight (kagero, G2)
- [hand] #0 {ACT}{{VC}/{RC}}:[{CB:1}] If you have a vanguard with "Seal Dragon" in its card name, all of your opponent's rear-guards cannot intercept ({i:37}) until end of 

## BT14/078 Dragon Knight, Razer (kagero, G2)
- [hand] #0 {AUTO}{{RC}}:When your grade 3 <<Kagero>> is placed on {VC}, this unit gets {POWER}10000 until end of turn.

## BT14/079 Demonic Dragon Mage, Taksaka (kagero, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if the number of rear-guards you have is more than your opponent's, this unit gets {POWER}3000 until end of that battl

## BT14/080 Diable Drive Dragon (kagero, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Dauntless" in its card name, this unit gets {POWER}3000 until end of that battle.

## BT14/081 Explosive Claw Seal Dragon Knight (kagero, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:When this unit attacks a grade 2 unit, if you have a <<Kagero>> vanguard, this unit gets {POWER}3000 until end of that battle.

## BT14/082 Calamity Tower Wyvern (kagero, G1)
- [shape] #0 {AUTO}:[{SB:2}] When this unit is placed on {RC}, if you have a <<Kagero>> vanguard, you may pay the cost. If you do, draw a card.

## BT14/083 Egg Prison Seal Dragon Knight (kagero, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul & Choose a card from your hand, and discard it] If you have a <<Kagero>> vanguard, draw a card.

## BT14/087 Dragon Dancer, Barbara (kagero, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## BT14/088 Stealth Beast, Chain Geek (murakumo, G2)
- [shape] #0 {CONT}{{VC}/{RC}}:During your turn, if the number of <<Murakumo>> rear-guards you have is four or more, this unit gets {POWER}3000.

## BT14/089 Stealth Beast, Deathly Dagger (murakumo, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}) a <<Murakumo>>, if the number of units with the same name as the boosted ({i:38}) unit is two or more, the boosted (

## BT14/090 Masago Stealth Rogue, Goemon (murakumo, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[{SB:1}] If you have a <<Murakumo>> vanguard, choose one of your open {RC}, and move this unit to that circle. (The state of the card does not chang

## BT14/093 Thundering Bow, Zahraa (narukami, G3)
- [shape] #0 {AUTO}{{VC}/{RC}}:When this unit's attack hits a vanguard, if you have a <<Narukami>> vanguard, choose a card from your damage zone, and turn it face up.

## BT14/094 Plasma Scimitar Dragoon (narukami, G2)
- [exact] #0 {AUTO}{{RC}}:When your grade 3 <<Narukami>> is placed on {VC}, this unit gets {POWER}10000 until end of turn.

## BT14/095 Dragon Dancer, Agatha (narukami, G1)
- [hand] #0 {AUTO}{{RC}}:[{SB:1}] When your opponent's rear-guard is put into the drop zone due to an effect from one of your cards, if you have a <<Narukami>> vanguard, yo

## BT14/096 Wyvern Strike, Zalus (narukami, G1)
- [hand] #0 {ACT}{{RC}}:[{REST} this unit] Choose one of your other <<Narukami>>, and that unit gets {POWER}2000 until end of turn.

## BT14/097 Wish Granting Djinn (narukami, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {ACT}{{RC}}:[Put this unit into your soul & Choose a card from your hand, and discard it] If you have a <<Narukami>> vanguard, draw a card.

## BT14/098 Jack in Pumpkin (neo_nectar, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:[{CB:1}-<<Neo Nectar>>] When this unit attacks, if you have a <<Neo Nectar>> vanguard, you may pay the cost. If you do, this unit gets {POWER}

## BT14/099 Lotus Druid (neo_nectar, G1)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, choose one of your other <<Neo Nectar>>, and that unit gets {POWER}2000 until end of turn.

## BT14/100 Maiden of Physalis (neo_nectar, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When an attack hits a vanguard during the battle that this unit boosted ({i:38}), if you have a <<Neo Nectar>> vangu

## BT14/102 Blue Rose Musketeer, Ernst (neo_nectar, G0)
- [hand] #0 {ACT}{{RC}}:[{CB:1} & Put this unit on the bottom of your deck] If you have a <<Neo Nectar>> vanguard, look at up to four cards from the top of your deck, searc
