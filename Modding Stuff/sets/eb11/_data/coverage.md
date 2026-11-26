# EB11 ability checklist

hand: 25, exact: 13, approx: 4, shape: 2

## EB11/001 Mesmerizing Witch, Fianna (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Witch of Reality, Femme" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your d
- [approx] #1 {ACT}{{VC}}:[{CB:2}] If this unit is Legion, choose up to two of your opponent's {RC} with a rear-guard, your opponent reveals ten cards from the top of his or   -- APPROX: the chosen rear-guard is retired first and the opponent picks the RC for the grade 0 (the text calls over that RC: the same board unless the opponent picks another circle)
- [hand] #2 {ACT}{{VC}}:[Choose a rear-guard with the same card name as a unit on your {VC}, and retire it] If the number of grade 0 rear-guards your opponent has is two or  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 0x2E (same name as your vanguard) is a selector qualifier and every cost type takes its candidates from the cost selector (cost_req_candidates 0x1402dcd80); the exe selector check reads the row as written

## EB11/002 Revenger, Phantom Blaster "Abyss" (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Blaster Dark Revenger "Abyss"" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into 
- [hand] #1 {AUTO}{{VC}}:[{CB:2} & Choose three of your rear-guards with "Revenger" in its card name, and retire them] During the turn that this unit Legion, at the end of 
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard; this unit gets {POWER}2000 until end of that battle.

## EB11/003 Blaster Dark Revenger "Abyss" (shadow_paladin, G2)
- [hand] #0 {AUTO}:[{CB:1}] When this unit is placed on {RC}, if you have a vanguard with "Revenger" in its card name, you may pay the cost. If you do, choose one of your o

## EB11/004 Cultus Witch, Rias (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Inspection Witch, Deirdre" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your
- [approx] #1 {AUTO}{{VC}}:[Choose one of your rear-guards with "Witch" in its card name, and retire it] When this unit Legion, you may pay the cost. If you do, choose one of  -- APPROX: every opponent's vanguard (the Legion mate too) instead of one chosen; the game's per-count action 380 (BT08/002#0) counts your own rear-guards, so steps are used
- [approx] #2 {ACT}{{VC}}:[{CB:2}] Choose one of your opponent's {RC} with a rear-guard, your opponent reveals five cards from the top of his or her deck, chooses a grade 0 c  -- APPROX: the chosen rear-guard is retired first and the opponent picks the RC for the grade 0 (the text calls over that RC: the same board unless the opponent picks another circle)

## EB11/005 Ambitious Spirit Revenger, Cormack (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Fighting Spirit Revenger, Macart" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone in
- [hand] #1 {AUTO}{{VC}}:[Choose one of your rear-guards, and retire it] When this unit attacks a vanguard, if this unit is Legion, you may pay the cost. If you do, this un
- [hand] #2 {AUTO}{{VC}}:When this unit attacks a vanguard, if you have another unit in your middle column, this unit gets {POWER}3000 until end of that battle.  -- exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)

## EB11/006 Inspection Witch, Deirdre (shadow_paladin, G2)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC}, if you have a vanguard with "Witch" in its card name, you may pay the cost. If you do, choose one of your oppo  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): a chooser-1 select reads its zone from the chooser's side (retail D-BT08/034 'your opponent chooses three cards from their drop' = 0x60001 chooser 1; D-BT06/045 0x11000e = your Prison), so their grade 0 cards are zone 0x60009; the call by the chooser is D-SS09/001#0's step. APPROX: the rear-guard is retired first (the text calls over it)

## EB11/007 Fighting Spirit Revenger, Macart (shadow_paladin, G2)
- [hand] #0 {AUTO}{{RC}}:When your vanguard Legion, search your deck for up to one grade 1 or less card with "Revenger" in its card name, call it to {RC} as {REST}, and shu

## EB11/008 Barrier Witch, Grainne (shadow_paladin, G1)
- [exact] #0 {CONT}:Sentinel (You may only have up to four cards with "{CONT}:Sentinel" in a deck.)
- [approx] #1 {AUTO}:[{CB:1}] When this unit is placed on {GC} from hand, you may pay the cost. If you do, call five cards from the top of your deck to {GC} at {REST}.  -- APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)

## EB11/009 Witch of Cursed Talisman, Etain (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:2} & Choose two of your <<Shadow Paladin>> rear-guards, and retire them] At the b  -- exact for 'not attacking or boosting' (engine 10.6.137 zone low 0xE1: not the attacker, a booster or an attacked unit); the printed {ACT} is the card's misprint, the row is the AUTO the real card has
- [exact] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}3000 until end of that battle.

## EB11/010 Demon World Castle, ToteZiegel (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}{LB:4}(This ability is active if you have four or more damage):[{CB:2} & Choose two of your rear-guards with "Demon World Castle" in its card name, a
- [exact] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}3000 until end of that battle.

## EB11/011 Witch of Reality, Femme (shadow_paladin, G2)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Witch" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB11/012 Moonlight Witch, Vaha (shadow_paladin, G2)
- [exact] #0 {AUTO}{{VC}/{RC}}:[{CB:2}] When this unit's attack hits, if you have a <<Shadow Paladin>> vanguard, you may pay the cost. If you do, draw a card.

## EB11/013 Skull Witch, Nemain (shadow_paladin, G2)
- [exact] #0 {AUTO}:[{CB:1} & Choose a <<Shadow Paladin>> card from your hand, and discard it] When this unit is placed on {RC}, if you have a <<Shadow Paladin>> vanguard, y

## EB11/014 Witch of Precious Stones, Dana (shadow_paladin, G1)
- [hand] #0 {AUTO}:[{SB:1}] When this unit is placed on {RC}, if you have a vanguard with "Witch" in its card name, you may pay the cost. If you do, choose one of your oppo  -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): a chooser-1 select reads its zone from the chooser's side (retail D-BT08/034 'your opponent chooses three cards from their drop' = 0x60001 chooser 1; D-BT06/045 0x11000e = your Prison), so their grade 0 cards are zone 0x60009; the call by the chooser is D-SS09/001#0's step. APPROX: the rear-guard is retired first (the text calls over it)

## EB11/015 Witch of Choices, Eriu (shadow_paladin, G1)
- [hand] #0 {AUTO}:[Choose a card from your hand, and discard it] When this unit is placed on {RC}, if the number of grade 0 rear-guards your opponent has is two or more, y

## EB11/016 Witch of Banquets, Lir (shadow_paladin, G0)
- [exact] #0 {AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})
- [hand] #1 {AUTO}{{RC}}:[Put this unit into your soul] When an attack hits a vanguard during the battle this unit boosted ({i:38}), if your vanguard is Legion, you may pay

## EB11/017 Witch of Comets, Manisa (shadow_paladin, G3)
- [hand] #0 {ACT}{{VC}}:{i:55} "Comet Witch, Serva" (If your opponent's vanguard is grade 3 or greater, this unit may return four cards from your drop zone into your deck o
- [hand] #1 {AUTO}{{VC}}:When this unit attacks a vanguard, if this unit is Legion, this unit gets {POWER}5000 until end of that battle.
- [hand] #2 {AUTO}{{RC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.

## EB11/018 Dark Mage, Badhabh Caar (shadow_paladin, G3)
- [exact] #0 {AUTO}:When this unit is placed on {VC} or {RC}, reveal the top card of your deck. If the revealed card is a <<Shadow Paladin>>, call it to {RC}, and if it is n

## EB11/020 Witch of Godly-speed, Emel (shadow_paladin, G2)
- [hand] #0 {AUTO}{{VC}/{RC}}:When this unit attacks, if the number of grade 0 rear-guards your opponent has is two or more, this unit gets {POWER}3000 until end of that ba

## EB11/021 Demon World Castle, Fatalita (shadow_paladin, G2)
- [exact] #0 {AUTO}:When this unit intercepts ({i:37}), if you have a <<Shadow Paladin>> vanguard, this unit gets {SHIELD}5000 until end of that battle.

## EB11/022 Redmyu Revenger (shadow_paladin, G2)
- [exact] #0 {ACT}{{VC}/{RC}}:[{CB:2}] This unit gets {POWER}4000 until end of turn.

## EB11/023 Witch of Ruination, Scathach (shadow_paladin, G1)
- [shape] #0 {AUTO}{{RC}}:When this unit attacks, if you have a vanguard with "Witch" in its card name, this unit gets {POWER}3000 until end of that battle.

## EB11/024 Battle Instinct Revenger, Lifecher (shadow_paladin, G1)
- [hand] #0 {AUTO}{{VC}/{RC}}:When this unit attacks a vanguard, if the number of units you have is less than your opponent's, this unit gets {POWER}3000 until end of that   -- exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): kind 43 compares your count with your opponent's over the same query (exe condition case), any zone; the exe condition check reads the row as written

## EB11/025 Witch of Nostrum, Arianrhod (shadow_paladin, G1)
- [exact] #0 {ACT}{{VC}/{RC}}:[{REST} this unit & Choose a card from your hand, and discard it] Draw a card.

## EB11/026 Witch of Quests, Securna (shadow_paladin, G1)
- [hand] #0 {AUTO}:[Choose another of your rear-guards with "Witch" in its card name, and retire it] When this unit is placed on {RC}, if your vanguard with "Witch" in its 

## EB11/027 Haarbau Revenger (shadow_paladin, G1)
- [hand] #0 {AUTO}{{RC}}:When this unit boosts ({i:38}), if you have a unit named "Blaster Dark Revenger "Abyss"" in the same column as this unit, the boosted ({i:38}) unit

## EB11/028 Creeping Dark Goat (shadow_paladin, G0)
- [exact] #0 {AUTO}:When another <<Shadow Paladin>> rides this unit, you may call this unit to {RC}.
- [exact] #1 {ACT}{{RC}}:[{CB:1} & Put this unit into your soul] Look at up to five cards from the top of your deck, search for up to one grade 3 or greater <<Shadow Paladin

## EB11/034 Witch of Black Cats, Milcra (shadow_paladin, G0)
- [exact] #0 (You may only have up to four cards with "{i:4}HEAL" in a deck.)

## EB11/035 Witch of Goats, Medb (shadow_paladin, G0)
- [hand] #0 {AUTO}:When this unit is placed on {RC}, if you have a vanguard with "Witch" in its card name, and the number of grade 0 rear-guards your opponent has is two or
