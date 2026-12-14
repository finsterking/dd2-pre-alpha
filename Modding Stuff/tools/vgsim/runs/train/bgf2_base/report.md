# bgf2_base: P1 lua vs P2 greedy

- fights 120, errors 0, 72 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 297 297 Sunrise Ray Knight, Gurguit (vintage) | 297 297 Sunrise Ray Knight, Gurguit (vintage) | 20 | 16 | 80 (58-92) | 11.6 |
| 724 724 Amazing Professor, Bigbelly (vintage) | 724 724 Amazing Professor, Bigbelly (vintage) | 20 | 13 | 65 (43-82) | 11.2 |
| 725 725 Mythic Beast, Fenrir (vintage) | 725 725 Mythic Beast, Fenrir (vintage) | 20 | 12 | 60 (39-78) | 11.6 |
| 733 733 Dragfall, Luard (vintage) | 733 733 Dragfall, Luard (vintage) | 20 | 18 | 90 (70-97) | 10.9 |
| s294 294 Grand Arms, Silhouette (standard) | s294 294 Grand Arms, Silhouette (standard) | 20 | 10 | 50 (30-70) | 9.2 |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | 20 | 16 | 80 (58-92) | 11.1 |

**All: P1 lua won 85 of 120 (70.8 %, 95 % range 62.2-78.2); P2 greedy won 35; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 297 297 Sunrise Ray Knight, Gurguit (vintage) | G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 12/162 (7 %) | 25/25 (100 %) |
| 724 724 Amazing Professor, Bigbelly (vintage) | ACT G-EB02/008 #1 Artistic Ocelot | 19/18 (100 %) | 0/8 (0 %) |
| 724 724 Amazing Professor, Bigbelly (vintage) | G-EB02/031 #0 Immortality Professor, Sankalpa (cost) | 3/93 (3 %) | 6/6 (100 %) |
| 724 724 Amazing Professor, Bigbelly (vintage) | G-CHB02/018 #0 Omniscience Dragon, Al-mi'raj (cost) | 6/84 (7 %) | 15/15 (100 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | ACT G-BT08/059 #1 Shackle Fetter, Gelgja | 32/31 (100 %) | 0/38 (0 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | G-BT11/027 #0 Goddess of Twill, Tagwoot (cost) | 9/165 (5 %) | 12/12 (100 %) |
| 725 725 Mythic Beast, Fenrir (vintage) | G-FC03/030 #0 Goddess of Seven Colors, Iris (cost) | 11/161 (7 %) | 10/10 (100 %) |
| 733 733 Dragfall, Luard (vintage) | G-BT09/013 #0 Dark Dragon, Plotmaker Dragon (cost) | 0/60 (0 %) | 7/7 (100 %) |
| 733 733 Dragfall, Luard (vintage) | BT04/046 #1 Blaster Javelin (cost) | 0/36 (0 %) | 6/6 (100 %) |
| s294 294 Grand Arms, Silhouette (standard) | ACT DZ-BT06/032 #1 Wolfuld Genius | 15/25 (60 %) | 0/34 (0 %) |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 0/588 (0 %) | 78/78 (100 %) |
| s295 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) | ACT DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 28/28 (100 %) | 0/64 (0 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 59 | 0.49 |
| VC attack below the target's power (after attack effects) | 38 | 0.32 |
| attack below the target's power | 31 | 0.26 |
| attacks | 1563 | 13.03 |
| attacks on RG | 49 | 0.41 |
| attacks on VG | 1514 | 12.62 |
| battle ended with attackers left | 95 | 0.79 |
| booster called to the front | 89 | 0.74 |
| booster to the front, attacker in hand | 1 | 0.01 |
| calls | 504 | 4.20 |
| cost used a front rear-guard that had not attacked | 3 | 0.03 |
| decisions ab_circle | 467 | 3.89 |
| decisions ab_cost | 868 | 7.23 |
| decisions ab_option | 82 | 0.68 |
| decisions ab_rc | 56 | 0.47 |
| decisions ab_select | 1730 | 14.42 |
| decisions ab_use | 2780 | 23.17 |
| decisions attack | 1658 | 13.82 |
| decisions auto_order | 3879 | 32.33 |
| decisions g_assist | 23 | 0.19 |
| decisions g_remove | 14 | 0.12 |
| decisions guard | 1442 | 12.02 |
| decisions main | 1664 | 13.87 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 517 | 4.31 |
| decisions stride | 1901 | 15.84 |
| decisions trigger | 618 | 5.15 |
| guard at 0-1 damage | 10 | 0.08 |
| guard decisions (battles) | 903 | 7.53 |
| guardians placed | 545 | 4.54 |
| guards made | 316 | 2.63 |
| lethal hit taken (no shield) | 15 | 0.12 |
| main ended with empty circles + callable units | 79 | 0.66 |
| mulligan cards | 312 | 2.60 |
| mulligans | 120 | 1.00 |
| non-booster behind, booster in hand | 39 | 0.33 |
| non-booster called behind | 41 | 0.34 |
| orders | 17 | 0.14 |
| over-guard (a smaller guard would do) | 88 | 0.73 |
| over-guard >= 10000 | 144 | 1.20 |
| sentinels | 66 | 0.55 |
| swaps | 92 | 0.77 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| G-EB02/003 #1 Omniscience Dragon, Balaurl | 39 | 39 |
| G-BT08/059 #1 Shackle Fetter, Gelgja | 31 | 32 |
| DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 28 | 28 |
| D-BT11/047 #1 Machineries Factory | 26 | 25 |
| DZ-BT06/032 #1 Wolfuld Genius | 25 | 15 |
| G-BT04/077 #1 Fetter of Leather, Leyding | 24 | 24 |
| BT08/102 #1 Blackboard Parrot | 20 | 20 |
| G-EB02/008 #1 Artistic Ocelot | 18 | 19 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 17 | 17 |
| G-BT14/007 #1 Dragabyss, Luard | 16 | 16 |
| D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji | 14 | 12 |
| D-BT11/047 #2 Machineries Factory | 14 | 13 |
| D-BT08/058 #1 Sakura Romance Stealth Rogue, Shojodoji | 12 | 12 |
| G-FC01/030 #1 Great Angel, Doom Brace | 12 | 12 |
| G-SD02/014 #1 Knight of Early Dawn, Coel | 11 | 11 |
| DZ-BT06/020 #3 Fire Regalis | 9 | 9 |
| G-LD01/001 #1 Dark Dragon, Phantom Blaster "Diablo" | 7 | 7 |
| G-BT08/001 #2 Mythical Hellsky Beast, Fenrir | 6 | 6 |
| G-SD02/019 #0 Flame of Victory | 5 | 5 |
| G-BT07/001 #1 Sunrise Ray Radiant Sword, Gurguit | 3 | 5 |
| G-BT03/054 #0 Cursed Eye Raven | 3 | 3 |
| BT14/S03 #0 Salvation Lion, Grand Ezel Scissors | 1 | 1 |
| G-FC04/023 #1 Immortality Professor, Sahasrara Veera | 1 | 3 |
| G-TCB02/003 #1 Omniscience Dragon, Afanc | 1 | 1 |
| G-BT02/007 #1 Omniscience Dragon, Managarmr | 1 | 1 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 0 | 588 |
| G-FC04/030 #0 Witch Queen of Accomplishment, Laurier (cost) | 6 | 162 |
| G-BT11/027 #0 Goddess of Twill, Tagwoot (cost) | 9 | 156 |
| G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 12 | 150 |
| G-FC03/030 #0 Goddess of Seven Colors, Iris (cost) | 11 | 150 |
| G-BT07/014 #0 Golden Beast, Sleimy Flare (cost) | 9 | 150 |
| G-FC04/047 #0 Sheltered Heiress, Spangled (cost) | 5 | 90 |
| G-FC03/047 #0 Immortality Professor, Kundalini (cost) | 4 | 90 |
| G-EB02/031 #0 Immortality Professor, Sankalpa (cost) | 3 | 90 |
| G-TCB02/018 #0 Head of the Bastion, Ardillo (cost) | 2 | 84 |
| G-CHB02/018 #0 Omniscience Dragon, Al-mi'raj (cost) | 6 | 78 |
| G-BT14/032 #0 Dark Dragon, Darkveil Dragon (cost) | 2 | 60 |
| G-BT09/013 #0 Dark Dragon, Plotmaker Dragon (cost) | 0 | 60 |
| G-FC04/028 #0 Witch Queen of Iniquity, Jeliddo (cost) | 4 | 54 |
| DZ-BT12/051 #0 Armed Arms, "StrongLeft" (cost) | 52 | 0 |
| G-BT12/030 #0 Dragwiser, Bronach (cost) | 4 | 48 |
| G-BT07/S14 #1 Sunrise Ray Knight, Gurguit (cost) | 45 | 0 |
| DZ-BT12/028 #1 Armed Arms, "StrongRight" (cost) | 44 | 0 |
| G-BT14/008 #1 Dragfall, Luard (cost) | 42 | 0 |
| G-BT04/007 #2 Mythic Beast, Fenrir (cost) | 41 | 0 |
| DZ-BT12/008 #1 Grand Arms, Silhouette (cost) | 37 | 0 |
| BT04/046 #1 Blaster Javelin (cost) | 0 | 36 |
| G-BT08/065 #1 Goddess of Sound Sleep, Tahro (cost) | 24 | 0 |
| G-BT14/034 #0 Draglancer, Daellad (cost) | 23 | 0 |
| G-BT11/004 #2 Goddess of Investigation, Ishtar (cost) | 21 | 0 |
| BT04/024 #1 Blaster Dark (cost) | 0 | 18 |
| BT14/066 #0 Angelic Wiseman (cost) | 16 | 0 |
| D-PR/486 #0 Stealth Dragon, Tsukuyodachi (cost) | 15 | 0 |
| G-BT04/006 #1 Mythical Destroyer Beast, Vanargandr (cost) | 15 | 0 |
| G-BT07/S14 #0 Sunrise Ray Knight, Gurguit (cost) | 14 | 0 |

Examples

- RG attack below the target's power (after attack effects): 297 vs 297 #1: T6 Holy Mage, Pwyll 16000 vs Salvation Lion, Grand Ezel Scissors 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #0: T7 Knight of Spring's Light, Perimore 11000 vs Sunrise Ray Knight, Gurguit 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #0: T9 Knight of Spring's Light, Perimore 11000 vs Sunrise Ray Knight, Gurguit 31000
- RG attack below the target's power (after attack effects): 297 vs 297 #4: T7 Knight of Spring's Light, Perimore 11000 vs Salvation Lion, Grand Ezel Scissors 31000
- attack below the target's power: s295 vs s295 #0: T3 attack VC with VC World-shaper Stealth Rogue, Shojodoji: 10000 vs 18000
- attack below the target's power: s295 vs s295 #0: T7 attack VC with VC Cloudwater Flitfoot Stealth Rogue, Shojodoji boosted: 21000 vs 23000
- attack below the target's power: s295 vs s295 #2: T3 attack VC with VC World-shaper Stealth Rogue, Shojodoji: 10000 vs 18000
- attack below the target's power: s295 vs s295 #3: T2 attack VC with VC Sakura Romance Stealth Rogue, Shojodoji: 8000 vs 18000
- battle ended with attackers left: s295 vs s295 #0: T7 FR
- battle ended with attackers left: s295 vs s295 #3: T2 FL
- battle ended with attackers left: s295 vs s295 #3: T8 FR
- battle ended with attackers left: s295 vs s295 #6: T3 FR
- booster to the front, attacker in hand: 733 vs 733 #8: T5 Dragwizard, Fuamnach to FL
- cost used a front rear-guard that had not attacked: 733 vs 733 #8: T9 G-LD01/001 #2 Dark Dragon, Phantom Blaster "Diablo": Blaster Javelin
- cost used a front rear-guard that had not attacked: 733 vs 733 #10: T11 G-LD01/001 #2 Dark Dragon, Phantom Blaster "Diablo": Mage of the Rogue Eye, Arsur
- cost used a front rear-guard that had not attacked: 733 vs 733 #15: T12 G-LD01/001 #2 Dark Dragon, Phantom Blaster "Diablo": Black Sage, Charon
- non-booster behind, booster in hand: s295 vs s295 #3: T4 Stealth Dragon, Ougijishi to BL
- non-booster behind, booster in hand: s295 vs s295 #3: T6 Stealth Dragon, Tsukuyodachi to BR
- non-booster behind, booster in hand: s295 vs s295 #5: T4 Soaring Sun Presence, Forwd&Revertis to BL
- non-booster behind, booster in hand: s295 vs s295 #7: T6 Stealth Dragon, Tsukuyodachi to BL
- non-booster called behind: s295 vs s295 #1: T4 Soaring Sun Presence, Forwd&Revertis to BL
- non-booster called behind: s295 vs s295 #3: T4 Stealth Dragon, Ougijishi to BL
- non-booster called behind: s295 vs s295 #3: T6 Stealth Dragon, Tsukuyodachi to BR
- non-booster called behind: s295 vs s295 #5: T4 Soaring Sun Presence, Forwd&Revertis to BL
- over-guard (a smaller guard would do): s295 vs s295 #1: T7 13000 vs 43000, guardians [15000, 15000], hand shields [0, 0, 5000, 5000, 5000, 5000, 5000, 5000]
- over-guard (a smaller guard would do): s295 vs s295 #0: T12 13000 vs 63000, guardians [50000], hand shields [0, 0, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 15000, 15000, 15000, 15000, 15000]
- over-guard (a smaller guard would do): s295 vs s295 #0: T14 13000 vs 43000, guardians [15000, 15000], hand shields [0, 0, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 15000, 15000, 15000, 15000]
- over-guard (a smaller guard would do): s295 vs s295 #2: T8 13000 vs 43000, guardians [15000, 15000], hand shields [0, 0, 0, 5000, 5000, 5000, 5000]
- over-guard >= 10000: s295 vs s295 #1: T7 13000 vs 43000 with 2 guardians, damage 4
- over-guard >= 10000: s295 vs s295 #0: T12 13000 vs 63000 with 1 guardians, damage 4
- over-guard >= 10000: s295 vs s295 #0: T14 13000 vs 43000 with 2 guardians, damage 4
- over-guard >= 10000: s295 vs s295 #2: T8 13000 vs 43000 with 2 guardians, damage 4

Game CPU AI: hook errors none; took nothing {'RideRemove': 119, 'AbilitySelect': 82, 'AbilityTarget': 321, 'Cost': 90, 'AbilityCall_Position': 1}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 7 | 0.06 |
| VC attack below the target's power (after attack effects) | 48 | 0.40 |
| attack below the target's power | 3 | 0.03 |
| attacks | 913 | 7.61 |
| attacks on VG | 913 | 7.61 |
| battle ended with attackers left | 90 | 0.75 |
| booster called to the front | 26 | 0.22 |
| calls | 529 | 4.41 |
| calls over a unit | 2 | 0.02 |
| cost used a front rear-guard that had not attacked | 14 | 0.12 |
| decisions ab_circle | 382 | 3.18 |
| decisions ab_cost | 522 | 4.35 |
| decisions ab_option | 83 | 0.69 |
| decisions ab_select | 1684 | 14.03 |
| decisions ab_use | 665 | 5.54 |
| decisions attack | 1003 | 8.36 |
| decisions auto_order | 1523 | 12.69 |
| decisions g_assist | 64 | 0.53 |
| decisions g_remove | 34 | 0.28 |
| decisions guard | 2431 | 20.26 |
| decisions main | 1417 | 11.81 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 440 | 3.67 |
| decisions stride | 5255 | 43.79 |
| decisions trigger | 581 | 4.84 |
| guard at 0-1 damage | 5 | 0.04 |
| guard decisions (battles) | 1493 | 12.44 |
| guard that did not stop the hit | 1 | 0.01 |
| guardians placed | 1028 | 8.57 |
| guards made | 643 | 5.36 |
| lethal hit taken (no shield) | 48 | 0.40 |
| lethal hit taken with enough shield | 5 | 0.04 |
| main ended with empty circles + callable units | 79 | 0.66 |
| mulligan cards | 106 | 0.88 |
| mulligans | 120 | 1.00 |
| orders | 30 | 0.25 |
| over-guard (a smaller guard would do) | 76 | 0.63 |
| over-guard >= 10000 | 208 | 1.73 |
| sentinel at 0-2 damage | 3 | 0.03 |
| sentinels | 142 | 1.18 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji | 64 | 0 |
| D-BT11/047 #1 Machineries Factory | 62 | 63 |
| G-BT08/059 #1 Shackle Fetter, Gelgja | 38 | 0 |
| DZ-BT06/032 #1 Wolfuld Genius | 34 | 0 |
| D-BT11/047 #2 Machineries Factory | 23 | 15 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 20 | 18 |
| BT08/102 #1 Blackboard Parrot | 20 | 20 |
| G-BT04/077 #1 Fetter of Leather, Leyding | 18 | 18 |
| G-BT02/007 #1 Omniscience Dragon, Managarmr | 15 | 15 |
| DZ-BT06/020 #3 Fire Regalis | 9 | 9 |
| G-FC01/003 #1 Absolution Lion King, Mithril Ezel | 8 | 0 |
| G-EB02/008 #1 Artistic Ocelot | 8 | 0 |
| BT14/S03 #0 Salvation Lion, Grand Ezel Scissors | 7 | 0 |
| G-SD02/014 #1 Knight of Early Dawn, Coel | 5 | 5 |
| G-BT08/001 #2 Mythical Hellsky Beast, Fenrir | 2 | 3 |
| G-BT09/014 #2 Dragsaver, Esras | 1 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji (cost) | 78 | 0 |
| DZ-BT12/051 #0 Armed Arms, "StrongLeft" (cost) | 48 | 0 |
| DZ-BT12/008 #1 Grand Arms, Silhouette (cost) | 47 | 0 |
| DZ-BT12/028 #1 Armed Arms, "StrongRight" (cost) | 35 | 0 |
| G-BT11/015 #2 Goddess of Fort, Kibitsuhime (cost) | 29 | 0 |
| G-BT03/013 #1 Holy Mage, Bryderi (cost) | 28 | 0 |
| G-FC03/029 #0 Sacred Heaven Prayer Master, Reia (cost) | 25 | 0 |
| G-EB02/017 #1 Revision Scientist, Delibelly (cost) | 19 | 0 |
| G-BT07/S14 #0 Sunrise Ray Knight, Gurguit (cost) | 18 | 0 |
| DZ-SS01/011 #0 Soaring Sun Presence, Forwd&Revertis (cost) | 16 | 0 |
| D-PR/486 #0 Stealth Dragon, Tsukuyodachi (cost) | 16 | 0 |
| G-BT07/S14 #1 Sunrise Ray Knight, Gurguit (cost) | 16 | 0 |
| G-CHB02/018 #0 Omniscience Dragon, Al-mi'raj (cost) | 15 | 0 |
| G-CHB02/018 #1 Omniscience Dragon, Al-mi'raj (cost) | 15 | 0 |
| D-PR/486 #1 Stealth Dragon, Tsukuyodachi (cost) | 14 | 0 |
| DZ-BT09/030 #1 SuPPLY 9-U (cost) | 12 | 0 |
| G-BT11/027 #0 Goddess of Twill, Tagwoot (cost) | 12 | 0 |
| BT14/066 #0 Angelic Wiseman (cost) | 12 | 0 |
| G-BT09/014 #1 Dragsaver, Esras (cost) | 12 | 0 |
| D-BT11/017 #0 Stealth Fiend, Izasaou (cost) | 11 | 0 |
| G-BT04/006 #1 Mythical Destroyer Beast, Vanargandr (cost) | 11 | 0 |
| G-FC03/030 #0 Goddess of Seven Colors, Iris (cost) | 10 | 0 |
| G-BT04/007 #2 Mythic Beast, Fenrir (cost) | 10 | 0 |
| D-PR/629 #0 Stealth Dragon, Raidon Kunai (cost) | 9 | 0 |
| DZ-BT06/032 #0 Wolfuld Genius (cost) | 9 | 0 |
| DZ-BT03/003 #1 Stealth Dragon, Ougijishi (cost) | 8 | 0 |
| D-BT01/018 #0 Detonation Monster, Bobalmine (cost) | 7 | 0 |
| G-EB02/018 #0 Automatism Koala (cost) | 7 | 0 |
| G-BT09/013 #0 Dark Dragon, Plotmaker Dragon (cost) | 7 | 0 |
| D-BT12/009 #0 White Jeweled Beast, Synthetica (cost) | 6 | 0 |

Examples

- RG attack below the target's power (after attack effects): 297 vs 297 #6: T8 Sunrise Ray Knight, Gurguit 11000 vs Sunrise Ray Knight, Gurguit 21000
- RG attack below the target's power (after attack effects): 297 vs 297 #6: T10 Sunrise Ray Knight, Gurguit 16000 vs Sunrise Ray Knight, Gurguit 21000
- RG attack below the target's power (after attack effects): 297 vs 297 #7: T7 Bullrgal 21000 vs Sunrise Ray Knight, Gurguit 41000
- RG attack below the target's power (after attack effects): 297 vs 297 #12: T8 Sunshine Knight, Jeffrey 19000 vs Sunrise Ray Knight, Gurguit 21000
- attack below the target's power: 725 vs 725 #0: T8 attack VC with VC Angelic Wiseman: 10000 vs 11000
- attack below the target's power: 725 vs 725 #0: T12 attack VC with VC Angelic Wiseman: 10000 vs 11000
- battle ended with attackers left: s295 vs s295 #1: T7 FL
- battle ended with attackers left: s295 vs s295 #0: T6 FL
- battle ended with attackers left: s295 vs s295 #0: T8 FL
- battle ended with attackers left: s295 vs s295 #2: T4 FR
- cost used a front rear-guard that had not attacked: s295 vs s295 #0: T8 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Stealth Dragon, Tsukuyodachi
- cost used a front rear-guard that had not attacked: s295 vs s295 #0: T14 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Soaring Sun Presence, Forwd&Revertis
- cost used a front rear-guard that had not attacked: s295 vs s295 #5: T7 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: Stealth Dragon, Tsukuyodachi
- cost used a front rear-guard that had not attacked: s295 vs s295 #5: T9 DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji: World-shaper Stealth Rogue, Shojodoji
- guard that did not stop the hit: 297 vs 297 #19: T8 71000 vs 16000 with 1 guardians
- lethal hit taken with enough shield: s295 vs s295 #11: T8 28000 vs 13000, damage 5, shield in hand 30000
- lethal hit taken with enough shield: s294 vs s294 #4: T7 38000 vs 13000, damage 4, shield in hand 30000
- lethal hit taken with enough shield: s294 vs s294 #6: T11 46000 vs 13000, damage 4, shield in hand 35000
- lethal hit taken with enough shield: 297 vs 297 #5: T12 26000 vs 11000, damage 5, shield in hand 20000
- over-guard (a smaller guard would do): s295 vs s295 #0: T11 13000 vs 23000, guardians [10000], hand shields [5000, 5000, 5000, 5000, 50000]
- over-guard (a smaller guard would do): s295 vs s295 #9: T6 13000 vs 23000, guardians [10000], hand shields [0, 0, 5000, 15000]
- over-guard (a smaller guard would do): s295 vs s295 #13: T8 21000 vs 38000, guardians [15000, 10000], hand shields [5000]
- over-guard (a smaller guard would do): s295 vs s295 #13: T12 18000 vs 28000, guardians [5000, 10000], hand shields [0, 5000]
- over-guard >= 10000: s295 vs s295 #1: T4 10000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s295 vs s295 #0: T5 13000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s295 vs s295 #0: T7 21000 vs 38000 with 1 guardians, damage 3
- over-guard >= 10000: s295 vs s295 #2: T3 10000 vs 23000 with 1 guardians, damage 2
- sentinel at 0-2 damage: s294 vs s294 #9: T6 guard with Violate Dragon (0)
- sentinel at 0-2 damage: s294 vs s294 #11: T6 guard with Violate Dragon (0)
- sentinel at 0-2 damage: s294 vs s294 #11: T8 guard with Violate Dragon (0)
