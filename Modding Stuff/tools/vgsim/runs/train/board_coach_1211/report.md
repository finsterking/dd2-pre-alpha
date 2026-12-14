# board_coach_1211: P1 lua vs P2 greedy

- fights 210, errors 0, 124 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 10 | 8 | 80 (49-94) | 12.7 |
| 297 297 Sunrise Ray Knight, Gurguit (vintage) | 297 297 Sunrise Ray Knight, Gurguit (vintage) | 10 | 6 | 60 (31-83) | 12.9 |
| 720 720 Blue Storm Dragon, Maelstrom (vintage) | 720 720 Blue Storm Dragon, Maelstrom (vintage) | 10 | 10 | 100 (72-100) | 13.7 |
| 721 721 Blue Wave Dragon, Tetra-drive Dragon (vintage) | 721 721 Blue Wave Dragon, Tetra-drive Dragon (vintage) | 10 | 5 | 50 (24-76) | 13.2 |
| 722 722 Blue Wave Dragon, Anger-boil Dragon (vintage) | 722 722 Blue Wave Dragon, Anger-boil Dragon (vintage) | 10 | 9 | 90 (60-98) | 9.8 |
| 723 723 Battle Sister, Florentine (vintage) | 723 723 Battle Sister, Florentine (vintage) | 10 | 6 | 60 (31-83) | 10.1 |
| 724 724 Amazing Professor, Bigbelly (vintage) | 724 724 Amazing Professor, Bigbelly (vintage) | 10 | 8 | 80 (49-94) | 11.5 |
| 725 725 Mythic Beast, Fenrir (vintage) | 725 725 Mythic Beast, Fenrir (vintage) | 10 | 3 | 30 (11-60) | 12.8 |
| 726 726 Dragonic Vanquisher "SPARKING" (vintage) | 726 726 Dragonic Vanquisher "SPARKING" (vintage) | 10 | 7 | 70 (40-89) | 9.6 |
| 727 727 Higher Deity Knight, Altmile (vintage) | 727 727 Higher Deity Knight, Altmile (vintage) | 10 | 6 | 60 (31-83) | 8.9 |
| 728 728 Dragonic Blademaster "Kouen" (vintage) | 728 728 Dragonic Blademaster "Kouen" (vintage) | 10 | 7 | 70 (40-89) | 12.5 |
| 729 729 Supremacy Dragon, Claret Sword Dragon Revolt (vintage) | 729 729 Supremacy Dragon, Claret Sword Dragon Revolt (vintage) | 10 | 8 | 80 (49-94) | 11.3 |
| 730 730 Stealth Dragon, Shiranui (vintage) | 730 730 Stealth Dragon, Shiranui (vintage) | 10 | 8 | 80 (49-94) | 9.9 |
| 731 731 Mond Blaukluger (vintage) | 731 731 Mond Blaukluger (vintage) | 10 | 6 | 60 (31-83) | 10.3 |
| 732 732 Bluish Flame Liberator, Prominence Core (vintage) | 732 732 Bluish Flame Liberator, Prominence Core (vintage) | 10 | 6 | 60 (31-83) | 11.0 |
| 733 733 Dragfall, Luard (vintage) | 733 733 Dragfall, Luard (vintage) | 10 | 8 | 80 (49-94) | 10.5 |
| s247 247 Chronojet Dragon (standard) | s247 247 Chronojet Dragon (standard) | 10 | 7 | 70 (40-89) | 8.6 |
| s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | 10 | 3 | 30 (11-60) | 10.4 |
| s249 249 Holy-angel of Blessings, Alestiel (standard) | s249 249 Holy-angel of Blessings, Alestiel (standard) | 10 | 5 | 50 (24-76) | 7.4 |
| s294 294 Grand Arms, Silhouette (standard) | s294 294 Grand Arms, Silhouette (standard) | 10 | 6 | 60 (31-83) | 9.1 |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | 10 | 9 | 90 (60-98) | 9.6 |

**All: P1 lua won 141 of 210 (67.1 %, 95 % range 60.5-73.1); P2 greedy won 69; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 297 297 Sunrise Ray Knight, Gurguit (vintage) | G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 6/96 (6 %) | 15/15 (100 %) |
| 720 720 Blue Storm Dragon, Maelstrom (vintage) | ACT TD07/009 #0 Tear Knight, Cyprus | 30/21 (100 %) | 0/15 (0 %) |
| 720 720 Blue Storm Dragon, Maelstrom (vintage) | ACT BT08/093 #1 Officer Cadet, Erikk | 9/14 (64 %) | 0/56 (0 %) |
| 721 721 Blue Wave Dragon, Tetra-drive Dragon (vintage) | ACT BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon | 25/11 (100 %) | 0/34 (0 %) |
| 722 722 Blue Wave Dragon, Anger-boil Dragon (vintage) | G-FC03/045 #0 Guard Leader of Sky and Water, Flotia (cost) | 9/69 (13 %) | 14/14 (100 %) |
| 723 723 Battle Sister, Florentine (vintage) | ACT EB05/028 #1 Battle Sister, Waffle | 10/10 (100 %) | 0/34 (0 %) |
| 723 723 Battle Sister, Florentine (vintage) | G-BT12/025 #0 Excite Battle Sister, Bavarois (cost) | 1/55 (2 %) | 6/6 (100 %) |
| 723 723 Battle Sister, Florentine (vintage) | G-CHB02/004 #0 Sun of Eternity, Amaterasu (cost) | 2/56 (4 %) | 6/6 (100 %) |
| 724 724 Amazing Professor, Bigbelly (vintage) | G-CHB02/018 #0 Omniscience Dragon, Al-mi'raj (cost) | 3/51 (6 %) | 6/6 (100 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | ACT G-BT08/059 #1 Shackle Fetter, Gelgja | 18/15 (100 %) | 0/28 (0 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | G-BT11/027 #0 Goddess of Twill, Tagwoot (cost) | 5/71 (7 %) | 7/7 (100 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | G-FC03/030 #0 Goddess of Seven Colors, Iris (cost) | 8/74 (11 %) | 7/7 (100 %) |
| 726 726 Dragonic Vanquisher "SPARKING" (vintage) | ACT G-BT12/082 #1 Hardrod Dracokid | 42/42 (100 %) | 0/39 (0 %) |
| 726 726 Dragonic Vanquisher "SPARKING" (vintage) | G-BT09/015 #0 Sky Guardian Supreme Dragon, Bulwark Dragon (cost) | 3/45 (7 %) | 8/8 (100 %) |
| 727 727 Higher Deity Knight, Altmile (vintage) | G-BT14/028 #0 Holy Dragon, Defendhold Dragon (cost) | 5/59 (8 %) | 7/7 (100 %) |
| 728 728 Dragonic Blademaster "Kouen" (vintage) | ACT BT01/016 #1 Lizard Soldier, Conroe | 10/10 (100 %) | 0/20 (0 %) |
| 728 728 Dragonic Blademaster "Kouen" (vintage) | G-BT07/016 #0 Flame Wing Steel Beast, Denial Griffin (cost) | 7/73 (10 %) | 12/12 (100 %) |
| 729 729 Supremacy Dragon, Claret Sword Dragon Revolt (vintage) | G-BT12/030 #0 Dragwiser, Bronach (cost) | 3/39 (8 %) | 7/7 (100 %) |
| 730 730 Stealth Dragon, Shiranui (vintage) | G-FC03/032 #0 Jinx Stealth Hermit, Abudataishi (cost) | 6/24 (25 %) | 10/10 (100 %) |
| 731 731 Mond Blaukluger (vintage) | G-FC03/051 #0 Dark Element, Dizmel (cost) | 4/46 (9 %) | 9/9 (100 %) |
| 731 731 Mond Blaukluger (vintage) | MB/044 #0 Light Element, Agleam (cost) | 4/34 (12 %) | 6/6 (100 %) |
| s294 294 Grand Arms, Silhouette (standard) | ACT DZ-BT06/032 #1 Wolfuld Genius | 4/6 (67 %) | 0/13 (0 %) |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 0/162 (0 %) | 28/28 (100 %) |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | ACT DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 12/12 (100 %) | 0/26 (0 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 143 | 0.68 |
| VC attack below the target's power (after attack effects) | 72 | 0.34 |
| attack below the target's power | 104 | 0.50 |
| attack not boosted (boost possible) | 6 | 0.03 |
| attacks | 2631 | 12.53 |
| attacks on RG | 69 | 0.33 |
| attacks on VG | 2562 | 12.20 |
| battle ended with attackers left | 107 | 0.51 |
| booster called to the front | 94 | 0.45 |
| booster to the front, attacker in hand | 1 | 0.00 |
| calls | 1075 | 5.12 |
| cost used a front rear-guard that had not attacked | 14 | 0.07 |
| decisions ab_circle | 531 | 2.53 |
| decisions ab_cost | 1495 | 7.12 |
| decisions ab_option | 93 | 0.44 |
| decisions ab_rc | 24 | 0.11 |
| decisions ab_select | 2329 | 11.09 |
| decisions ab_use | 3170 | 15.10 |
| decisions attack | 2738 | 13.04 |
| decisions auto_order | 4847 | 23.08 |
| decisions g_assist | 34 | 0.16 |
| decisions g_remove | 23 | 0.11 |
| decisions guard | 2683 | 12.78 |
| decisions main | 2959 | 14.09 |
| decisions mulligan | 210 | 1.00 |
| decisions ride | 919 | 4.38 |
| decisions stride | 397 | 1.89 |
| decisions trigger | 1113 | 5.30 |
| guard at 0-1 damage | 13 | 0.06 |
| guard decisions (battles) | 1695 | 8.07 |
| guard that did not stop the hit | 1 | 0.00 |
| guardians placed | 1006 | 4.79 |
| guards made | 648 | 3.09 |
| lethal hit taken (no shield) | 31 | 0.15 |
| lethal hit taken with enough shield | 3 | 0.01 |
| main ended with empty circles + callable units | 162 | 0.77 |
| mulligan cards | 587 | 2.80 |
| mulligans | 210 | 1.00 |
| non-booster behind, booster in hand | 81 | 0.39 |
| non-booster called behind | 85 | 0.40 |
| orders | 26 | 0.12 |
| over-guard (a smaller guard would do) | 100 | 0.48 |
| over-guard >= 10000 | 225 | 1.07 |
| sentinels | 101 | 0.48 |
| swaps | 133 | 0.63 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| G-BT12/082 #1 Hardrod Dracokid | 42 | 42 |
| G-EB02/003 #1 Omniscience Dragon, Balaurl | 26 | 26 |
| TD07/009 #0 Tear Knight, Cyprus | 21 | 30 |
| G-FC02/002 #1 Bluish Flame True Liberator, Holy Flame | 20 | 18 |
| D-SS03/009 #1 Steam Breath Dragon | 16 | 3 |
| G-EB02/008 #1 Artistic Ocelot | 15 | 17 |
| G-BT08/059 #1 Shackle Fetter, Gelgja | 15 | 18 |
| BT08/093 #1 Officer Cadet, Erikk | 14 | 9 |
| G-BT04/077 #1 Fetter of Leather, Leyding | 14 | 13 |
| G-BT12/006 #1 Conquering Supreme Dragon, Dragonic Vanquisher "VBUSTER" | 14 | 14 |
| D-BT11/047 #1 Machineries Factory | 13 | 14 |
| DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 12 | 12 |
| BT08/008 #0 Sealed Demon Dragon, Dungaree | 12 | 12 |
| BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon | 12 | 28 |
| G-BT11/006 #2 Flare Arms, Ziegenburg | 12 | 12 |
| BT13/040 #1 Bubble Edge Dracokid | 10 | 10 |
| EB05/028 #1 Battle Sister, Waffle | 10 | 10 |
| BT08/102 #1 Blackboard Parrot | 10 | 10 |
| BT01/016 #1 Lizard Soldier, Conroe | 10 | 10 |
| G-BT12/068 #1 Pedigree Knight, Tigresse | 10 | 10 |
| D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel | 9 | 8 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 9 | 9 |
| G-BT14/007 #1 Dragabyss, Luard | 9 | 9 |
| D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji | 8 | 7 |
| BT13/096 #0 Swimming Patrol Seal Soldier | 8 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 0 | 162 |
| G-BT07/014 #0 Golden Beast, Sleimy Flare (cost) | 10 | 120 |
| G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 6 | 90 |
| G-FC03/051 #0 Dark Element, Dizmel (cost) | 8 | 72 |
| G-FC03/030 #0 Goddess of Seven Colors, Iris (cost) | 8 | 66 |
| G-BT07/016 #0 Flame Wing Steel Beast, Denial Griffin (cost) | 7 | 66 |
| G-FC04/030 #0 Witch Queen of Accomplishment, Laurier (cost) | 6 | 66 |
| G-BT11/027 #0 Goddess of Twill, Tagwoot (cost) | 5 | 66 |
| G-FC04/031 #0 Supreme Heavenly Emperor Dragon, Advance Guard Dragon (cost) | 5 | 66 |
| G-BT11/033 #0 Divine Dragon Knight, Abd Salam (cost) | 4 | 66 |
| G-FC03/045 #0 Guard Leader of Sky and Water, Flotia (cost) | 9 | 60 |
| G-BT14/028 #0 Holy Dragon, Defendhold Dragon (cost) | 5 | 54 |
| G-CHB01/011 #0 Divine Knight of Godly Defense, Igraine (cost) | 4 | 54 |
| G-FC04/075 #0 Air Element, Ractome (cost) | 3 | 54 |
| G-CHB02/004 #0 Sun of Eternity, Amaterasu (cost) | 2 | 54 |
| G-BT12/025 #0 Excite Battle Sister, Bavarois (cost) | 1 | 54 |
| G-FC04/026 #0 Persevering One, Lozenge Magus Apex (cost) | 1 | 54 |
| G-BT09/021 #0 Blue Storm Deterrence Dragon, Ice Barrier Dragon (cost) | 6 | 48 |
| G-EB02/031 #0 Immortality Professor, Sankalpa (cost) | 4 | 48 |
| G-CHB02/018 #0 Omniscience Dragon, Al-mi'raj (cost) | 3 | 48 |
| G-FC03/047 #0 Immortality Professor, Kundalini (cost) | 3 | 48 |
| G-FC04/047 #0 Sheltered Heiress, Spangled (cost) | 1 | 48 |
| G-BT09/013 #0 Dark Dragon, Plotmaker Dragon (cost) | 7 | 42 |
| G-BT12/038 #0 Mystic Wisdom Creation, Brahma (cost) | 3 | 42 |
| G-BT09/015 #0 Sky Guardian Supreme Dragon, Bulwark Dragon (cost) | 3 | 42 |
| G-BT12/030 #0 Dragwiser, Bronach (cost) | 3 | 42 |
| G-TCB02/018 #0 Head of the Bastion, Ardillo (cost) | 2 | 42 |
| G-FC03/035 #0 Lightning King Spirit Emperor, Vritra (cost) | 3 | 36 |
| G-FC04/035 #0 Sky Guardian Supreme Dragon, Impede Dragon (cost) | 3 | 36 |
| G-BT10/021 #0 Meteokaiser, Unior (cost) | 2 | 36 |

Examples

- RG attack below the target's power (after attack effects): 297 vs 297 #1: T6 Holy Mage, Pwyll 16000 vs Salvation Lion, Grand Ezel Scissors 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #0: T7 Knight of Spring's Light, Perimore 11000 vs Sunrise Ray Knight, Gurguit 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #0: T9 Knight of Spring's Light, Perimore 11000 vs Sunrise Ray Knight, Gurguit 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #4: T7 Knight of Spring's Light, Perimore 11000 vs Salvation Lion, Grand Ezel Scissors 31000
- attack below the target's power: s247 vs s247 #0: T3 attack VC with VC Smokegear Dragon: 10000 vs 100008000
- attack below the target's power: s247 vs s247 #2: T5 attack VC with VC Chronojet Dragon boosted: 19000 vs 20000
- attack below the target's power: s247 vs s247 #3: T2 attack VC with VC Masergear Dragon: 8000 vs 18000
- attack below the target's power: s247 vs s247 #4: T3 attack VC with VC Smokegear Dragon: 10000 vs 18000
- attack not boosted (boost possible): s247 vs s247 #1: T8 attack VC with VC Chronodragon Nextage
- attack not boosted (boost possible): s247 vs s247 #8: T9 attack VC with VC Chronodragon Nextage
- attack not boosted (boost possible): s247 vs s247 #9: T8 attack VC with VC Chronodragon Nextage
- attack not boosted (boost possible): s248 vs s248 #0: T7 attack VC with VC Avaricious Demonic Dragon, Greedon
- battle ended with attackers left: s247 vs s247 #2: T3 FL
- battle ended with attackers left: s247 vs s247 #2: T5 FR
- battle ended with attackers left: s247 vs s247 #4: T3 FL
- battle ended with attackers left: s247 vs s247 #8: T9 FL
- booster to the front, attacker in hand: 733 vs 733 #8: T5 Dragwizard, Fuamnach to FL
- cost used a front rear-guard that had not attacked: s247 vs s247 #1: T6 D-SS03/018 #1 Interdimensional Dragon, Faterider Dragon: Steam Fighter, Argandia
- cost used a front rear-guard that had not attacked: s248 vs s248 #1: T10 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Desire Devil, Kenen
- cost used a front rear-guard that had not attacked: s248 vs s248 #1: T12 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Desire Devil, Kenen
- cost used a front rear-guard that had not attacked: s248 vs s248 #2: T5 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Dragontree Wretch, Skull Chemdah
- guard that did not stop the hit: 724 vs 724 #6: T14 46000 vs 26000 with 1 guardians
- lethal hit taken with enough shield: s248 vs s248 #2: T8 18000 vs 13000, damage 5, shield in hand 40000
- lethal hit taken with enough shield: s248 vs s248 #4: T10 20000 vs 13000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: s248 vs s248 #6: T8 35000 vs 13000, damage 5, shield in hand 45000
- non-booster behind, booster in hand: s247 vs s247 #0: T5 Steam Fighter, Balih to BR
- non-booster behind, booster in hand: s247 vs s247 #2: T5 Steam Fighter, Balih to BL
- non-booster behind, booster in hand: s247 vs s247 #3: T4 Upstream Dragon to BR
- non-booster behind, booster in hand: s247 vs s247 #4: T5 Steam Fighter, Argandia to BL
- non-booster called behind: s247 vs s247 #0: T5 Steam Fighter, Balih to BR
- non-booster called behind: s247 vs s247 #2: T5 Steam Fighter, Balih to BL
- non-booster called behind: s247 vs s247 #2: T7 Upstream Dragon to BR
- non-booster called behind: s247 vs s247 #3: T4 Upstream Dragon to BR
- over-guard (a smaller guard would do): s247 vs s247 #2: T6 29000 vs 51000, guardians [15000, 15000, 10000], hand shields [0, 0, 5000, 5000]
- over-guard (a smaller guard would do): s247 vs s247 #7: T9 19000 vs 41000, guardians [5000, 5000, 5000, 15000], hand shields [0, 0, 0, 0, 5000, 15000, 15000]
- over-guard (a smaller guard would do): s247 vs s247 #9: T7 19000 vs 36000, guardians [5000, 5000, 15000], hand shields [0, 0, 0, 5000]
- over-guard (a smaller guard would do): s248 vs s248 #0: T8 18000 vs 48000, guardians [20000, 15000], hand shields [0, 5000, 5000, 5000]
- over-guard >= 10000: s247 vs s247 #2: T6 29000 vs 51000 with 3 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #4: T4 15000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #4: T6 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #7: T9 19000 vs 41000 with 4 guardians, damage 4

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 531, 'Cost': 205, 'RideRemove': 91, 'AbilitySelect': 93, 'Target': 13}; host calls vgsim answers 0 / false: {'LuaCardList.IsFaceUp': 3, 'Guard plan under the guardian lower limit (status 22): hand cards dropped': 2}

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 7 | 0.03 |
| VC attack below the target's power (after attack effects) | 79 | 0.38 |
| attack below the target's power | 5 | 0.02 |
| attacks | 1717 | 8.18 |
| attacks on VG | 1717 | 8.18 |
| battle ended with attackers left | 186 | 0.89 |
| booster called to the front | 35 | 0.17 |
| calls | 934 | 4.45 |
| calls over a unit | 15 | 0.07 |
| cost paid with the only next-grade card | 2 | 0.01 |
| cost used a front rear-guard that had not attacked | 6 | 0.03 |
| decisions ab_circle | 380 | 1.81 |
| decisions ab_cost | 896 | 4.27 |
| decisions ab_option | 77 | 0.37 |
| decisions ab_select | 2077 | 9.89 |
| decisions ab_use | 926 | 4.41 |
| decisions attack | 1903 | 9.06 |
| decisions auto_order | 2048 | 9.75 |
| decisions g_assist | 97 | 0.46 |
| decisions g_remove | 76 | 0.36 |
| decisions guard | 4175 | 19.88 |
| decisions main | 2287 | 10.89 |
| decisions mulligan | 210 | 1.00 |
| decisions ride | 798 | 3.80 |
| decisions stride | 353 | 1.68 |
| decisions trigger | 1013 | 4.82 |
| guard at 0-1 damage | 16 | 0.08 |
| guard decisions (battles) | 2520 | 12.00 |
| guard that did not stop the hit | 3 | 0.01 |
| guardians placed | 1789 | 8.52 |
| guards made | 1106 | 5.27 |
| lethal hit taken (no shield) | 90 | 0.43 |
| lethal hit taken with enough shield | 11 | 0.05 |
| main ended with empty circles + callable units | 156 | 0.74 |
| mulligan cards | 220 | 1.05 |
| mulligans | 210 | 1.00 |
| orders | 18 | 0.09 |
| over-guard (a smaller guard would do) | 109 | 0.52 |
| over-guard >= 10000 | 313 | 1.49 |
| sentinel at 0-2 damage | 4 | 0.02 |
| sentinels | 229 | 1.09 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT08/093 #1 Officer Cadet, Erikk | 61 | 0 |
| BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon | 40 | 0 |
| G-BT12/082 #1 Hardrod Dracokid | 39 | 0 |
| EB05/028 #1 Battle Sister, Waffle | 34 | 0 |
| G-BT08/059 #1 Shackle Fetter, Gelgja | 28 | 0 |
| D-BT11/047 #1 Machineries Factory | 27 | 28 |
| DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 26 | 0 |
| BT13/096 #0 Swimming Patrol Seal Soldier | 25 | 0 |
| BT01/016 #1 Lizard Soldier, Conroe | 20 | 0 |
| TD07/009 #0 Tear Knight, Cyprus | 15 | 0 |
| G-FC02/002 #1 Bluish Flame True Liberator, Holy Flame | 15 | 15 |
| DZ-BT06/032 #1 Wolfuld Genius | 13 | 0 |
| D-SS03/009 #1 Steam Breath Dragon | 12 | 4 |
| G-BT12/003 #1 Excite Battle Sister, Stollen | 12 | 0 |
| BT16/004 #2 Bluish Flame Liberator, Prominence Core | 12 | 0 |
| BT13/040 #1 Bubble Edge Dracokid | 10 | 10 |
| BT08/102 #1 Blackboard Parrot | 10 | 10 |
| G-BT12/068 #1 Pedigree Knight, Tigresse | 10 | 10 |
| D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel | 9 | 9 |
| G-BT04/077 #1 Fetter of Leather, Leyding | 9 | 9 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 8 | 7 |
| G-BT05/005 #1 Conquering Supreme Dragon, Dragonic Vanquisher "VOLTAGE" | 8 | 8 |
| BT16/004 #0 Bluish Flame Liberator, Prominence Core | 8 | 0 |
| DZ-BT06/020 #3 Fire Regalis | 7 | 7 |
| D-BT11/047 #2 Machineries Factory | 7 | 5 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 28 | 0 |
| DZ-BT12/051 #0 Armed Arms, "StrongLeft" (cost) | 27 | 0 |
| DZ-BT12/008 #1 Grand Arms, Silhouette (cost) | 23 | 0 |
| BT13/039 #0 Wheel Assault (cost) | 21 | 0 |
| EB08/016 #1 Morgenrot (cost) | 20 | 0 |
| G-BT10/020 #1 Sonne Blaukluger (cost) | 19 | 0 |
| G-BT09/014 #1 Dragsaver, Esras (cost) | 18 | 0 |
| G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 15 | 0 |
| G-BT03/013 #1 Holy Mage, Bryderi (cost) | 15 | 0 |
| BT11/020 #1 Emerald Shield, Paschal (cost) | 15 | 0 |
| G-FC03/045 #0 Guard Leader of Sky and Water, Flotia (cost) | 14 | 0 |
| G-BT11/015 #2 Goddess of Fort, Kibitsuhime (cost) | 14 | 0 |
| DZ-BT12/028 #1 Armed Arms, "StrongRight" (cost) | 13 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 13 | 0 |
| G-BT07/S14 #1 Sunrise Ray Knight, Gurguit (cost) | 12 | 0 |
| G-BT02/018 #1 Ocean Keeper, Plato (cost) | 12 | 0 |
| G-BT07/016 #0 Flame Wing Steel Beast, Denial Griffin (cost) | 12 | 0 |
| G-LD02/011 #1 Flame of Tranquility, Aermo (cost) | 12 | 0 |
| G-FC03/051 #0 Dark Element, Dizmel (cost) | 12 | 0 |
| BT12/004 #0 Demon Conquering Dragon, Dungaree "Unlimited" (cost) | 11 | 0 |
| G-BT07/S14 #0 Sunrise Ray Knight, Gurguit (cost) | 11 | 0 |
| G-EB02/017 #1 Revision Scientist, Delibelly (cost) | 11 | 0 |
| G-BT04/006 #1 Mythical Destroyer Beast, Vanargandr (cost) | 11 | 0 |
| G-BT12/Re:01 #1 Dragonic Vanquisher (cost) | 11 | 0 |
| BT16/017 #1 Light Formation Liberator, Erdre (cost) | 11 | 0 |
| D-SS03/002 #0 Smokegear Dragon (cost) | 10 | 0 |
| D-BT03/078 #0 Desire Devil, Gouman (cost) | 10 | 0 |
| D-BT03/034 #0 Desire Devil, Boshokku (cost) | 10 | 0 |
| D-LTD01/008 #1 Earnest Wish, Hanael (cost) | 10 | 0 |
| BT08/019 #1 Emerald Shield, Paschal (cost) | 10 | 0 |

Examples

- RG attack below the target's power (after attack effects): 297 vs 297 #6: T8 Sunrise Ray Knight, Gurguit 11000 vs Sunrise Ray Knight, Gurguit 21000
- RG attack below the target's power (after attack effects): 297 vs 297 #6: T10 Sunrise Ray Knight, Gurguit 16000 vs Sunrise Ray Knight, Gurguit 21000
- RG attack below the target's power (after attack effects): 297 vs 297 #7: T7 Bullrgal 21000 vs Sunrise Ray Knight, Gurguit 41000
- RG attack below the target's power (after attack effects): 722 vs 722 #7: T11 Dispatch Mission Seagull Soldier 14000 vs Jockey of the Great Sea, Skyros 26000
- attack below the target's power: 722 vs 722 #4: T2 attack VC with VC Battle Siren, Stacia: 6000 vs 7000
- attack below the target's power: 722 vs 722 #6: T2 attack VC with VC Battle Siren, Stacia: 6000 vs 7000
- attack below the target's power: 722 vs 722 #8: T2 attack VC with VC Ocean Keeper, Plato: 6000 vs 7000
- attack below the target's power: 725 vs 725 #2: T10 attack VC with VC Angelic Wiseman: 10000 vs 11000
- battle ended with attackers left: s247 vs s247 #4: T6 FR
- battle ended with attackers left: s247 vs s247 #4: T8 FL, FR
- battle ended with attackers left: s247 vs s247 #5: T5 FL, FR
- battle ended with attackers left: s247 vs s247 #5: T7 FL
- cost paid with the only next-grade card: s249 vs s249 #3: T4 D-LTD01/008 #1 Earnest Wish, Hanael: Archangel of Twin Wings, Alestiel
- cost paid with the only next-grade card: 725 vs 725 #2: T5 G-BT11/015 #2 Goddess of Fort, Kibitsuhime: Mythic Beast, Fenrir
- cost used a front rear-guard that had not attacked: s295 vs s295 #0: T6 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Cloudwater Flitfoot Stealth Rogue, Shojodoji
- cost used a front rear-guard that had not attacked: s295 vs s295 #0: T10 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Stealth Dragon, Tsukuyodachi
- cost used a front rear-guard that had not attacked: s295 vs s295 #2: T10 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Stealth Dragon, Unpreceden
- cost used a front rear-guard that had not attacked: s295 vs s295 #4: T8 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: World-shaper Stealth Rogue, Shojodoji
- guard that did not stop the hit: 726 vs 726 #0: T9 33000 vs 26000 with 1 guardians
- guard that did not stop the hit: 726 vs 726 #3: T6 14000 vs 9000 with 1 guardians
- guard that did not stop the hit: 726 vs 726 #6: T13 70000 vs 41000 with 1 guardians
- lethal hit taken with enough shield: s248 vs s248 #5: T10 28000 vs 13000, damage 5, shield in hand 20000
- lethal hit taken with enough shield: s249 vs s249 #0: T7 18000 vs 13000, damage 5, shield in hand 30000
- lethal hit taken with enough shield: s249 vs s249 #1: T6 18000 vs 8000, damage 4, shield in hand 15000
- lethal hit taken with enough shield: s249 vs s249 #9: T6 18000 vs 8000, damage 4, shield in hand 15000
- over-guard (a smaller guard would do): s247 vs s247 #3: T6 16000 vs 26000, guardians [5000, 10000], hand shields [0, 5000, 5000]
- over-guard (a smaller guard would do): s248 vs s248 #5: T6 13000 vs 43000, guardians [15000, 15000], hand shields [0, 5000, 15000, 50000]
- over-guard (a smaller guard would do): s248 vs s248 #4: T7 18000 vs 38000, guardians [5000, 5000, 5000, 10000], hand shields [0, 0, 0]
- over-guard (a smaller guard would do): s248 vs s248 #6: T9 18000 vs 38000, guardians [15000, 10000], hand shields [0, 5000, 15000]
- over-guard >= 10000: s247 vs s247 #0: T5 11000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #1: T6 16000 vs 26000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #2: T5 19000 vs 35000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #3: T4 20000 vs 60000 with 1 guardians, damage 4
- sentinel at 0-2 damage: s249 vs s249 #3: T4 guard with Earnest Wish, Hanael (0)
- sentinel at 0-2 damage: s294 vs s294 #9: T6 guard with Violate Dragon (0)
- sentinel at 0-2 damage: 722 vs 722 #5: T8 guard with Ocean Keeper, Plato (0)
- sentinel at 0-2 damage: 732 vs 732 #1: T8 guard with Light Formation Liberator, Erdre (0)
