# b248_col: P1 lua@column_call4+column_floor11 vs P2 greedy

- fights 20, errors 0, 14 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | 20 | 11 | 55 (34-74) | 11.2 |

**All: P1 lua@column_call4+column_floor11 won 11 of 20 (55.0 %, 95 % range 34.2-74.2); P2 greedy won 9; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua@column_call4+column_floor11 | greedy |
|---|---|---|---|
| s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | ACT D-BT10/036 #1 Masque of Hydragrum | 12/12 (100 %) | 1/12 (8 %) |
| s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | D-BT10/022 #0 Dragontree Wretch, Skull Chemdah (cost) | 25/97 (26 %) | 14/14 (100 %) |
| s248 248 Avaricious Demonic Dragon King, Greedon Masques (standard) | D-BT04/019 #0 Desire Devil, Kenen (cost) | 38/62 (61 %) | 6/6 (100 %) |

## P1 (lua@column_call4+column_floor11)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 9 | 0.45 |
| attack below the target's power | 9 | 0.45 |
| attack not boosted (boost possible) | 4 | 0.20 |
| attacks | 267 | 13.35 |
| attacks on RG | 10 | 0.50 |
| attacks on VG | 257 | 12.85 |
| battle ended with attackers left | 11 | 0.55 |
| calls | 217 | 10.85 |
| cost used a front rear-guard that had not attacked | 31 | 1.55 |
| decisions ab_circle | 63 | 3.15 |
| decisions ab_cost | 147 | 7.35 |
| decisions ab_select | 219 | 10.95 |
| decisions ab_use | 281 | 14.05 |
| decisions attack | 278 | 13.90 |
| decisions auto_order | 395 | 19.75 |
| decisions guard | 274 | 13.70 |
| decisions main | 447 | 22.35 |
| decisions mulligan | 20 | 1.00 |
| decisions ride | 85 | 4.25 |
| decisions trigger | 117 | 5.85 |
| guard at 0-1 damage | 1 | 0.05 |
| guard decisions (battles) | 175 | 8.75 |
| guardians placed | 100 | 5.00 |
| guards made | 71 | 3.55 |
| lethal hit taken with enough shield | 3 | 0.15 |
| main ended with empty circles + callable units | 22 | 1.10 |
| mulligan cards | 44 | 2.20 |
| mulligans | 20 | 1.00 |
| non-booster behind, booster in hand | 97 | 4.85 |
| non-booster called behind | 97 | 4.85 |
| orders | 36 | 1.80 |
| over-guard (a smaller guard would do) | 17 | 0.85 |
| over-guard >= 10000 | 32 | 1.60 |
| sentinels | 4 | 0.20 |
| swaps | 5 | 0.25 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques | 19 | 19 |
| D-BT09/022 #0 Clean-sweep Dragon | 16 | 8 |
| D-BT10/036 #1 Masque of Hydragrum | 12 | 12 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| D-BT10/022 #0 Dragontree Wretch, Skull Chemdah (cost) | 25 | 72 |
| D-BT04/019 #0 Desire Devil, Kenen (cost) | 38 | 24 |
| D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques (cost) | 46 | 0 |
| D-BT10/021 #1 Desire Devil, Fuujo (cost) | 31 | 0 |
| D-BT03/078 #0 Desire Devil, Gouman (cost) | 19 | 0 |
| D-BT03/034 #0 Desire Devil, Boshokku (cost) | 18 | 0 |
| D-BT03/003 #1 Avaricious Demonic Dragon, Greedon (cost) | 8 | 0 |

Examples

- attack below the target's power: s248 vs s248 #1: T4 attack VC with VC Desire Devil, Boshokku: 10000 vs 20000
- attack below the target's power: s248 vs s248 #1: T6 attack VC with VC Avaricious Demonic Dragon King, Greedon Masques: 28000 vs 100013000
- attack below the target's power: s248 vs s248 #3: T4 attack VC with VC Desire Devil, Boshokku: 10000 vs 20000
- attack below the target's power: s248 vs s248 #3: T6 attack VC with VC Avaricious Demonic Dragon, Greedon: 18000 vs 23000
- attack not boosted (boost possible): s248 vs s248 #5: T8 attack VC with VC Avaricious Demonic Dragon King, Greedon Masques
- attack not boosted (boost possible): s248 vs s248 #7: T10 attack VC with VC Avaricious Demonic Dragon King, Greedon Masques
- attack not boosted (boost possible): s248 vs s248 #10: T11 attack VC with VC Avaricious Demonic Dragon King, Greedon Masques
- attack not boosted (boost possible): s248 vs s248 #14: T11 attack VC with VC Avaricious Demonic Dragon King, Greedon Masques
- battle ended with attackers left: s248 vs s248 #0: T3 FR
- battle ended with attackers left: s248 vs s248 #2: T3 FL
- battle ended with attackers left: s248 vs s248 #1: T4 FL
- battle ended with attackers left: s248 vs s248 #4: T3 FR
- cost used a front rear-guard that had not attacked: s248 vs s248 #0: T7 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Clean-sweep Dragon
- cost used a front rear-guard that had not attacked: s248 vs s248 #2: T9 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Desire Devil, Kenen, Dragontree Wretch, Skull Chemdah
- cost used a front rear-guard that had not attacked: s248 vs s248 #3: T12 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Clean-sweep Dragon
- cost used a front rear-guard that had not attacked: s248 vs s248 #4: T9 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Masque of Hydragrum
- lethal hit taken with enough shield: s248 vs s248 #0: T10 33000 vs 13000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: s248 vs s248 #6: T8 15000 vs 13000, damage 5, shield in hand 25000
- lethal hit taken with enough shield: s248 vs s248 #17: T15 13000 vs 13000, damage 5, shield in hand 40000
- non-booster behind, booster in hand: s248 vs s248 #0: T5 Desire Devil, Saasyou to BL
- non-booster behind, booster in hand: s248 vs s248 #0: T7 Desire Devil, Fuujo to BC
- non-booster behind, booster in hand: s248 vs s248 #2: T5 Desire Devil, Saasyou to BC
- non-booster behind, booster in hand: s248 vs s248 #2: T7 Desire Devil, Fuujo to BC
- non-booster called behind: s248 vs s248 #0: T5 Desire Devil, Saasyou to BL
- non-booster called behind: s248 vs s248 #0: T7 Desire Devil, Fuujo to BC
- non-booster called behind: s248 vs s248 #2: T5 Desire Devil, Saasyou to BC
- non-booster called behind: s248 vs s248 #2: T7 Desire Devil, Fuujo to BC
- over-guard (a smaller guard would do): s248 vs s248 #0: T10 28000 vs 58000, guardians [15000, 15000, 15000], hand shields [0, 0, 5000]
- over-guard (a smaller guard would do): s248 vs s248 #1: T13 18000 vs 48000, guardians [20000, 5000, 10000], hand shields [0, 0, 0, 0, 5000, 5000, 5000, 15000, 15000, 15000, 15000, 15000]
- over-guard (a smaller guard would do): s248 vs s248 #1: T13 28000 vs 48000, guardians [20000, 15000], hand shields [0, 0, 0, 0, 5000, 5000, 5000, 15000, 15000, 15000]
- over-guard (a smaller guard would do): s248 vs s248 #3: T9 21000 vs 38000, guardians [20000, 5000], hand shields [0, 0, 5000, 15000, 15000, 15000, 15000]
- over-guard >= 10000: s248 vs s248 #0: T6 18000 vs 28000 with 1 guardians, damage 4
- over-guard >= 10000: s248 vs s248 #0: T10 28000 vs 58000 with 3 guardians, damage 5
- over-guard >= 10000: s248 vs s248 #2: T4 25000 vs 35000 with 1 guardians, damage 2
- over-guard >= 10000: s248 vs s248 #2: T8 18000 vs 28000 with 1 guardians, damage 3

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 6, 'RideRemove': 2, 'AbilityCall_Card': 1}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 175 | 8.75 |
| attacks on VG | 175 | 8.75 |
| battle ended with attackers left | 40 | 2.00 |
| calls | 135 | 6.75 |
| calls over a unit | 3 | 0.15 |
| decisions ab_circle | 20 | 1.00 |
| decisions ab_cost | 55 | 2.75 |
| decisions ab_select | 117 | 5.85 |
| decisions ab_use | 70 | 3.50 |
| decisions attack | 215 | 10.75 |
| decisions auto_order | 152 | 7.60 |
| decisions guard | 473 | 23.65 |
| decisions main | 290 | 14.50 |
| decisions mulligan | 20 | 1.00 |
| decisions ride | 69 | 3.45 |
| decisions trigger | 72 | 3.60 |
| guard at 0-1 damage | 1 | 0.05 |
| guard decisions (battles) | 257 | 12.85 |
| guardian with 0 shield | 1 | 0.05 |
| guardians placed | 229 | 11.45 |
| guards made | 119 | 5.95 |
| lethal hit taken (no shield) | 5 | 0.25 |
| lethal hit taken with enough shield | 3 | 0.15 |
| main ended with empty circles + callable units | 49 | 2.45 |
| mulligan cards | 5 | 0.25 |
| mulligans | 20 | 1.00 |
| orders | 11 | 0.55 |
| over-guard (a smaller guard would do) | 20 | 1.00 |
| over-guard >= 10000 | 66 | 3.30 |
| sentinels | 32 | 1.60 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-BT10/036 #1 Masque of Hydragrum | 12 | 1 |
| D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques | 1 | 1 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| D-BT03/078 #0 Desire Devil, Gouman (cost) | 20 | 0 |
| D-BT03/034 #0 Desire Devil, Boshokku (cost) | 20 | 0 |
| D-BT10/022 #0 Dragontree Wretch, Skull Chemdah (cost) | 14 | 0 |
| D-BT03/003 #1 Avaricious Demonic Dragon, Greedon (cost) | 7 | 0 |
| D-BT04/019 #0 Desire Devil, Kenen (cost) | 6 | 0 |
| D-BT10/021 #1 Desire Devil, Fuujo (cost) | 3 | 0 |

Examples

- battle ended with attackers left: s248 vs s248 #0: T4 FL, FR
- battle ended with attackers left: s248 vs s248 #0: T6 FR
- battle ended with attackers left: s248 vs s248 #1: T3 FL, FR
- battle ended with attackers left: s248 vs s248 #1: T5 FL, FR
- guardian with 0 shield: s248 vs s248 #16: T5 guard with Avaricious Demonic Dragon King, Greedon Masques (0)
- lethal hit taken with enough shield: s248 vs s248 #2: T9 18000 vs 13000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: s248 vs s248 #6: T9 28000 vs 13000, damage 5, shield in hand 20000
- lethal hit taken with enough shield: s248 vs s248 #11: T10 38000 vs 13000, damage 5, shield in hand 35000
- over-guard (a smaller guard would do): s248 vs s248 #2: T5 19000 vs 30000, guardians [20000], hand shields [15000, 15000, 15000]
- over-guard (a smaller guard would do): s248 vs s248 #4: T7 18000 vs 38000, guardians [5000, 5000, 5000, 10000], hand shields [0, 0, 5000]
- over-guard (a smaller guard would do): s248 vs s248 #6: T5 18000 vs 75000, guardians [50000, 15000], hand shields [15000, 15000, 15000]
- over-guard (a smaller guard would do): s248 vs s248 #8: T5 13000 vs 30000, guardians [20000], hand shields [0, 0, 5000, 15000]
- over-guard >= 10000: s248 vs s248 #0: T5 13000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s248 vs s248 #0: T7 13000 vs 28000 with 3 guardians, damage 3
- over-guard >= 10000: s248 vs s248 #2: T5 18000 vs 30000 with 1 guardians, damage 3
- over-guard >= 10000: s248 vs s248 #2: T5 19000 vs 30000 with 1 guardians, damage 3
