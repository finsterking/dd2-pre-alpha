# board_v5_new: P1 lua vs P2 greedy

- fights 60, errors 0, 26 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | 20 | 14 | 70 (48-85) | 10.9 |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 20 | 12 | 60 (39-78) | 11.9 |
| 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 20 | 15 | 75 (53-89) | 13.3 |

**All: P1 lua won 41 of 60 (68.3 %, 95 % range 55.8-78.7); P2 greedy won 19; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | ACT BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 26/20 (100 %) | 0/46 (0 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #1 Revenger, Raging Form Dragon (cost) | 14/200 (7 %) | 17/17 (100 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | TD10/006 #0 Blaster Dark Revenger (cost) | 17/35 (49 %) | 10/10 (100 %) |
| 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | BT06/019 #0 Dragonic Deathscythe (cost) | 0/24 (0 %) | 10/10 (100 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 24 | 0.40 |
| attack below the target's power | 25 | 0.42 |
| attacks | 832 | 13.87 |
| attacks on RG | 14 | 0.23 |
| attacks on VG | 818 | 13.63 |
| battle ended with attackers left | 44 | 0.73 |
| booster called to the front | 29 | 0.48 |
| calls | 328 | 5.47 |
| decisions ab_circle | 63 | 1.05 |
| decisions ab_cost | 110 | 1.83 |
| decisions ab_select | 433 | 7.22 |
| decisions ab_use | 542 | 9.03 |
| decisions attack | 876 | 14.60 |
| decisions auto_order | 783 | 13.05 |
| decisions g_assist | 3 | 0.05 |
| decisions g_remove | 3 | 0.05 |
| decisions guard | 1085 | 18.08 |
| decisions main | 795 | 13.25 |
| decisions mulligan | 60 | 1.00 |
| decisions ride | 303 | 5.05 |
| decisions trigger | 310 | 5.17 |
| guard at 0-1 damage | 3 | 0.05 |
| guard decisions (battles) | 619 | 10.32 |
| guardians placed | 475 | 7.92 |
| guards made | 300 | 5.00 |
| lethal hit taken (no shield) | 12 | 0.20 |
| main ended with empty circles + callable units | 49 | 0.82 |
| mulligan cards | 167 | 2.78 |
| mulligans | 60 | 1.00 |
| non-booster behind, booster in hand | 32 | 0.53 |
| non-booster called behind | 32 | 0.53 |
| over-guard (a smaller guard would do) | 6 | 0.10 |
| over-guard >= 10000 | 13 | 0.22 |
| sentinels | 34 | 0.57 |
| swaps | 32 | 0.53 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT06/094 #1 Spark Kid Dragoon | 108 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 60 | 13 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 24 | 24 |
| BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 20 | 26 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 14 | 1 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 4 | 4 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 14 | 186 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 6 | 174 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 17 | 18 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 0 | 30 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 0 | 24 |
| TD04/008 #0 Dark Cat (may) | 18 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 16 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 12 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 6 | 6 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 6 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 5 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 4 | 0 |

Examples

- attack below the target's power: 270 vs 270 #5: T2 attack VC with VC Frontline Revenger, Claudas: 5000 vs 7000
- attack below the target's power: 270 vs 270 #6: T3 attack VC with VC Dark Cloak Revenger, Tartu: 9000 vs 12000
- attack below the target's power: 270 vs 270 #6: T5 attack VC with VC Revenger, Raging Form Dragon: 11000 vs 14000
- attack below the target's power: 270 vs 270 #8: T3 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 12000
- battle ended with attackers left: 270 vs 270 #0: T3 FL
- battle ended with attackers left: 270 vs 270 #0: T11 FR
- battle ended with attackers left: 270 vs 270 #3: T4 FL
- battle ended with attackers left: 270 vs 270 #3: T6 FL
- non-booster behind, booster in hand: 270 vs 270 #6: T5 Illusionary Revenger, Mordred Phantom to BL
- non-booster behind, booster in hand: 270 vs 270 #8: T5 Revenger, Raging Form Dragon to BL
- non-booster behind, booster in hand: 270 vs 270 #10: T3 Blaster Dark Revenger to BL
- non-booster behind, booster in hand: 270 vs 270 #10: T7 Illusionary Revenger, Mordred Phantom to BC
- non-booster called behind: 270 vs 270 #6: T5 Illusionary Revenger, Mordred Phantom to BL
- non-booster called behind: 270 vs 270 #8: T5 Revenger, Raging Form Dragon to BL
- non-booster called behind: 270 vs 270 #10: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #10: T7 Illusionary Revenger, Mordred Phantom to BC
- over-guard (a smaller guard would do): 270 vs 270 #7: T13 18000 vs 31000, guardians [10000, 10000], hand shields [0, 5000, 5000, 5000, 10000, 10000]
- over-guard (a smaller guard would do): 270 vs 270 #17: T9 18000 vs 31000, guardians [5000, 5000, 5000, 5000], hand shields [0, 0, 5000, 5000]
- over-guard (a smaller guard would do): 173 vs 173 #14: T10 16000 vs 30000, guardians [10000, 10000], hand shields [0, 0, 0, 5000, 5000, 5000, 10000, 10000]
- over-guard (a smaller guard would do): 271 vs 271 #1: T11 15000 vs 26000, guardians [10000, 5000], hand shields [0, 0, 0, 5000, 5000, 10000, 10000, 10000]
- over-guard >= 10000: 270 vs 270 #7: T13 18000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #13: T13 21000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #15: T11 16000 vs 26000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #16: T12 11000 vs 21000 with 1 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 53, 'AbilityCall_Position': 1, 'Cost': 1}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 5 | 0.08 |
| attack below the target's power | 5 | 0.08 |
| attacks | 630 | 10.50 |
| attacks on VG | 630 | 10.50 |
| battle ended with attackers left | 35 | 0.58 |
| booster called to the front | 17 | 0.28 |
| calls | 318 | 5.30 |
| calls over a unit | 1 | 0.02 |
| decisions ab_circle | 45 | 0.75 |
| decisions ab_cost | 74 | 1.23 |
| decisions ab_select | 409 | 6.82 |
| decisions ab_use | 122 | 2.03 |
| decisions attack | 665 | 11.08 |
| decisions auto_order | 335 | 5.58 |
| decisions g_assist | 33 | 0.55 |
| decisions g_remove | 28 | 0.47 |
| decisions guard | 1409 | 23.48 |
| decisions main | 688 | 11.47 |
| decisions mulligan | 60 | 1.00 |
| decisions ride | 236 | 3.93 |
| decisions trigger | 293 | 4.88 |
| guard at 0-1 damage | 11 | 0.18 |
| guard decisions (battles) | 804 | 13.40 |
| guardians placed | 664 | 11.07 |
| guards made | 413 | 6.88 |
| lethal hit taken (no shield) | 22 | 0.37 |
| lethal hit taken with enough shield | 5 | 0.08 |
| main ended with empty circles + callable units | 59 | 0.98 |
| mulligan cards | 75 | 1.25 |
| mulligans | 60 | 1.00 |
| over-guard (a smaller guard would do) | 1 | 0.02 |
| over-guard >= 10000 | 50 | 0.83 |
| sentinels | 69 | 1.15 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT06/094 #1 Spark Kid Dragoon | 109 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 80 | 0 |
| BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 46 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 22 | 0 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 8 | 8 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 6 | 6 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 21 | 0 |
| TD04/008 #0 Dark Cat (may) | 18 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 18 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 17 | 0 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 17 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 10 | 0 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 10 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 5 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 3 | 0 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 2 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 1 | 0 |

Examples

- attack below the target's power: 173 vs 173 #2: T2 attack VC with VC Goddess of the Crescent Moon, Tsukuyomi: 7000 vs 8000
- attack below the target's power: 173 vs 173 #5: T7 attack VC with VC Evil-eye Princess, Euryale: 10000 vs 11000
- attack below the target's power: 173 vs 173 #19: T7 attack VC with VC Goddess of the Full Moon, Tsukuyomi: 9000 vs 10000
- attack below the target's power: 173 vs 173 #19: T9 attack VC with VC Goddess of the Full Moon, Tsukuyomi: 9000 vs 10000
- battle ended with attackers left: 270 vs 270 #4: T4 FR
- battle ended with attackers left: 270 vs 270 #6: T6 FR
- battle ended with attackers left: 270 vs 270 #7: T7 FR
- battle ended with attackers left: 270 vs 270 #8: T6 FR
- lethal hit taken with enough shield: 270 vs 270 #13: T14 11000 vs 11000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 173 vs 173 #6: T11 18000 vs 9000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 271 vs 271 #7: T12 15000 vs 11000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 271 vs 271 #14: T13 21000 vs 11000, damage 5, shield in hand 15000
- over-guard (a smaller guard would do): 270 vs 270 #2: T3 10000 vs 17000, guardians [10000], hand shields [0, 5000, 5000, 10000]
- over-guard >= 10000: 270 vs 270 #0: T7 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #0: T11 11000 vs 21000 with 1 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #5: T10 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #6: T7 11000 vs 21000 with 1 guardians, damage 3
