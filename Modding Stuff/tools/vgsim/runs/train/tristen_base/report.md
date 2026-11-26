# tristen_base: P1 lua vs P2 greedy

- fights 300, errors 0, 112 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| s294 294 Grand Arms, Silhouette (standard) | s294 294 Grand Arms, Silhouette (standard) | 300 | 65 | 22 (17-27) | 10.3 |

**All: P1 lua won 65 of 300 (21.7 %, 95 % range 17.4-26.7); P2 greedy won 235; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| s294 294 Grand Arms, Silhouette (standard) | ACT DZ-BT06/032 #1 Wolfuld Genius | 361/314 (100 %) | 0/719 (0 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 65 | 0.22 |
| attacks | 3118 | 10.39 |
| attacks on RG | 80 | 0.27 |
| attacks on VG | 3038 | 10.13 |
| battle ended with attackers left | 254 | 0.85 |
| booster called to the front | 693 | 2.31 |
| calls | 1912 | 6.37 |
| decisions ab_circle | 69 | 0.23 |
| decisions ab_cost | 292 | 0.97 |
| decisions ab_option | 109 | 0.36 |
| decisions ab_select | 1481 | 4.94 |
| decisions ab_use | 1720 | 5.73 |
| decisions attack | 3372 | 11.24 |
| decisions auto_order | 714 | 2.38 |
| decisions guard | 4959 | 16.53 |
| decisions main | 4512 | 15.04 |
| decisions mulligan | 300 | 1.00 |
| decisions ride | 1046 | 3.49 |
| decisions trigger | 958 | 3.19 |
| guard at 0-1 damage | 65 | 0.22 |
| guardians placed | 2293 | 7.64 |
| guards made | 1044 | 3.48 |
| lethal hit taken (no shield) | 130 | 0.43 |
| main ended with empty circles + callable units | 71 | 0.24 |
| mulligan cards | 709 | 2.36 |
| mulligans | 300 | 1.00 |
| non-booster called behind | 187 | 0.62 |
| order not played | 751 | 2.50 |
| over-guard >= 10000 | 549 | 1.83 |
| sentinels | 284 | 0.95 |
| swaps | 224 | 0.75 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| DZ-BT06/032 #1 Wolfuld Genius | 314 | 361 |
| DZ-BT06/020 #3 Fire Regalis | 109 | 109 |
| D-BT11/047 #1 Machineries Factory | 5 | 5 |
| D-BT11/047 #2 Machineries Factory | 5 | 5 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 5 | 5 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT12/008 #1 Grand Arms, Silhouette (cost) | 540 | 0 |
| DZ-BT12/051 #0 Armed Arms, "StrongLeft" (cost) | 394 | 0 |
| DZ-BT12/028 #1 Armed Arms, "StrongRight" (cost) | 384 | 0 |
| DZ-BT06/032 #0 Wolfuld Genius (cost) | 192 | 0 |
| D-PR/775 #1 Resourceful Mechanic, Winston (cost) | 85 | 0 |
| DZ-BT09/030 #1 SuPPLY 9-U (cost) | 69 | 0 |
| D-BT12/009 #0 White Jeweled Beast, Synthetica (cost) | 56 | 0 |

Examples

- attack below the target's power: s294 vs s294 #6: T5 attack VC with VC Grand Arms, Silhouette: 13000 vs 20000
- attack below the target's power: s294 vs s294 #5: T2 attack VC with VC Garter, Silhouette: 8000 vs 18000
- attack below the target's power: s294 vs s294 #7: T2 attack VC with VC Garter, Silhouette: 8000 vs 18000
- attack below the target's power: s294 vs s294 #26: T3 attack VC with VC Caezar, Silhouette: 10000 vs 18000
- battle ended with attackers left: s294 vs s294 #13: T4 FL
- battle ended with attackers left: s294 vs s294 #1: T2 FR
- battle ended with attackers left: s294 vs s294 #1: T4 FR
- battle ended with attackers left: s294 vs s294 #3: T4 FR
- non-booster called behind: s294 vs s294 #0: T3 Armed Arms, "StrongRight" to BL
- non-booster called behind: s294 vs s294 #13: T8 Armed Arms, "StrongLeft" to BL
- non-booster called behind: s294 vs s294 #1: T4 Armed Arms, "StrongLeft" to BL
- non-booster called behind: s294 vs s294 #1: T6 Armed Arms, "StrongRight" to BR
- over-guard >= 10000: s294 vs s294 #0: T4 25000 vs 35000 with 1 guardians, damage 3
- over-guard >= 10000: s294 vs s294 #0: T6 18000 vs 28000 with 1 guardians, damage 4
- over-guard >= 10000: s294 vs s294 #13: T11 18000 vs 63000 with 1 guardians, damage 5
- over-guard >= 10000: s294 vs s294 #13: T11 21000 vs 33000 with 1 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'RideRemove': 899, 'AbilityTarget': 184, 'AbilitySelect': 109, 'Cost': 17}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 2953 | 9.84 |
| attacks on VG | 2953 | 9.84 |
| battle ended with attackers left | 281 | 0.94 |
| booster called to the front | 134 | 0.45 |
| calls | 2233 | 7.44 |
| calls over a unit | 62 | 0.21 |
| decisions ab_circle | 520 | 1.73 |
| decisions ab_cost | 698 | 2.33 |
| decisions ab_option | 131 | 0.44 |
| decisions ab_select | 3040 | 10.13 |
| decisions ab_use | 2128 | 7.09 |
| decisions attack | 3234 | 10.78 |
| decisions auto_order | 912 | 3.04 |
| decisions guard | 5526 | 18.42 |
| decisions main | 5699 | 19.00 |
| decisions mulligan | 300 | 1.00 |
| decisions ride | 1048 | 3.49 |
| decisions trigger | 904 | 3.01 |
| guard at 0-1 damage | 29 | 0.10 |
| guardians placed | 2485 | 8.28 |
| guards made | 1600 | 5.33 |
| lethal hit taken (no shield) | 48 | 0.16 |
| lethal hit taken with enough shield | 7 | 0.02 |
| main ended with empty circles + callable units | 210 | 0.70 |
| mulligan cards | 7 | 0.02 |
| mulligans | 300 | 1.00 |
| orders | 448 | 1.49 |
| over-guard >= 10000 | 994 | 3.31 |
| sentinel at 0-2 damage | 3 | 0.01 |
| sentinels | 213 | 0.71 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| DZ-BT06/032 #1 Wolfuld Genius | 719 | 0 |
| D-BT11/047 #1 Machineries Factory | 566 | 570 |
| DZ-BT12/008 #0 Grand Arms, Silhouette | 279 | 264 |
| D-BT11/047 #2 Machineries Factory | 170 | 62 |
| DZ-BT06/020 #3 Fire Regalis | 131 | 131 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| DZ-BT12/008 #1 Grand Arms, Silhouette (cost) | 788 | 0 |
| DZ-BT12/028 #1 Armed Arms, "StrongRight" (cost) | 483 | 0 |
| DZ-BT12/051 #0 Armed Arms, "StrongLeft" (cost) | 477 | 0 |
| DZ-BT09/030 #1 SuPPLY 9-U (cost) | 117 | 0 |
| DZ-BT06/032 #0 Wolfuld Genius (cost) | 99 | 0 |
| D-PR/775 #1 Resourceful Mechanic, Winston (cost) | 70 | 0 |
| D-BT12/009 #0 White Jeweled Beast, Synthetica (cost) | 59 | 0 |
| D-BT03/042 #0 Patrol Robo, Dekarcop (cost) | 22 | 0 |
| D-BT01/018 #0 Detonation Monster, Bobalmine (cost) | 13 | 0 |

Examples

- battle ended with attackers left: s294 vs s294 #0: T4 FR
- battle ended with attackers left: s294 vs s294 #13: T3 FL, FR
- battle ended with attackers left: s294 vs s294 #13: T5 FL, FR
- battle ended with attackers left: s294 vs s294 #1: T5 FL
- lethal hit taken with enough shield: s294 vs s294 #13: T14 31000 vs 13000, damage 5, shield in hand 25000
- lethal hit taken with enough shield: s294 vs s294 #16: T15 21000 vs 13000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: s294 vs s294 #113: T10 21000 vs 13000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: s294 vs s294 #117: T10 21000 vs 13000, damage 5, shield in hand 15000
- over-guard >= 10000: s294 vs s294 #0: T7 31000 vs 48000 with 2 guardians, damage 3
- over-guard >= 10000: s294 vs s294 #12: T7 13000 vs 28000 with 1 guardians, damage 3
- over-guard >= 10000: s294 vs s294 #13: T6 21000 vs 33000 with 2 guardians, damage 3
- over-guard >= 10000: s294 vs s294 #13: T6 18000 vs 28000 with 1 guardians, damage 3
- sentinel at 0-2 damage: s294 vs s294 #11: T6 guard with Violate Dragon (0)
- sentinel at 0-2 damage: s294 vs s294 #72: T9 guard with Violate Dragon (0)
- sentinel at 0-2 damage: s294 vs s294 #274: T7 guard with Violate Dragon (0)
