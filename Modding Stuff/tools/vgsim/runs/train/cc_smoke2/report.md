# cc_smoke2: P1 lua@cost_cheap+cost_random vs P2 greedy

- fights 6, errors 0, 11 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| s247 247 Chronojet Dragon (standard) | s247 247 Chronojet Dragon (standard) | 6 | 6 | 100 (61-100) | 9.8 |

**All: P1 lua@cost_cheap+cost_random won 6 of 6 (100.0 %, 95 % range 61.0-100.0); P2 greedy won 0; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua@cost_cheap+cost_random | greedy |
|---|---|---|---|

## P1 (lua@cost_cheap+cost_random)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 2 | 0.33 |
| attack below the target's power | 2 | 0.33 |
| attacks | 77 | 12.83 |
| attacks on VG | 77 | 12.83 |
| battle ended with attackers left | 3 | 0.50 |
| booster called to the front | 12 | 2.00 |
| calls | 30 | 5.00 |
| decisions ab_cost | 375 | 62.50 |
| decisions ab_select | 394 | 65.67 |
| decisions ab_use | 28 | 4.67 |
| decisions attack | 80 | 13.33 |
| decisions auto_order | 8 | 1.33 |
| decisions guard | 99 | 16.50 |
| decisions main | 433 | 72.17 |
| decisions mulligan | 6 | 1.00 |
| decisions ride | 25 | 4.17 |
| decisions stride | 16 | 2.67 |
| decisions trigger | 28 | 4.67 |
| guard at 0-1 damage | 2 | 0.33 |
| guard decisions (battles) | 56 | 9.33 |
| guardians placed | 43 | 7.17 |
| guards made | 24 | 4.00 |
| main ended with empty circles + callable units | 6 | 1.00 |
| main phase cut at the action cap (a loop) | 6 | 1.00 |
| mulligan cards | 6 | 1.00 |
| mulligans | 6 | 1.00 |
| non-booster called behind | 7 | 1.17 |
| over-guard >= 10000 | 9 | 1.50 |
| sentinels | 5 | 0.83 |
| swaps | 8 | 1.33 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-SS03/009 #1 Steam Breath Dragon | 17 | 357 |
| D-BT01/015 #1 Steam Battler, Gungnram | 3 | 1 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| D-SS03/001 #1 Chronojet Dragon (cost) | 8 | 0 |
| D-SS03/011 #0 Steam Scara, Gigi (cost) | 6 | 0 |
| D-SS03/002 #0 Smokegear Dragon (cost) | 6 | 0 |
| D-SS03/006 #1 Upstream Dragon (cost) | 0 | 4 |
| D-SS03/007 #0 Steam Fighter, Argandia (cost) | 2 | 0 |
| D-SS03/017 #1 Chronodragon Nextage (cost) | 0 | 2 |

Examples

- attack below the target's power: s247 vs s247 #1: T2 attack VC with VC Masergear Dragon: 8000 vs 18000
- attack below the target's power: s247 vs s247 #4: T3 attack VC with VC Smokegear Dragon: 10000 vs 18000
- battle ended with attackers left: s247 vs s247 #0: T5 FR
- battle ended with attackers left: s247 vs s247 #0: T7 FR
- battle ended with attackers left: s247 vs s247 #1: T2 FR
- main phase cut at the action cap (a loop): s247 vs s247 #0: T7 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #5: T6 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #3: T6 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #3: T8 60 main-phase actions
- non-booster called behind: s247 vs s247 #2: T5 Steam Fighter, Balih to BL
- non-booster called behind: s247 vs s247 #2: T5 Steam Fighter, Balih to BR
- non-booster called behind: s247 vs s247 #0: T5 Steam Fighter, Balih to BL
- non-booster called behind: s247 vs s247 #0: T7 Upstream Dragon to BR
- over-guard >= 10000: s247 vs s247 #2: T8 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #0: T10 19000 vs 61000 with 1 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #0: T12 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #1: T7 16000 vs 26000 with 1 guardians, damage 3

Game CPU AI: hook errors none; took nothing none; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 56 | 9.33 |
| attacks on VG | 56 | 9.33 |
| battle ended with attackers left | 6 | 1.00 |
| booster called to the front | 2 | 0.33 |
| calls | 38 | 6.33 |
| calls over a unit | 2 | 0.33 |
| decisions ab_cost | 182 | 30.33 |
| decisions ab_select | 209 | 34.83 |
| decisions ab_use | 9 | 1.50 |
| decisions attack | 62 | 10.33 |
| decisions auto_order | 6 | 1.00 |
| decisions guard | 134 | 22.33 |
| decisions main | 249 | 41.50 |
| decisions mulligan | 6 | 1.00 |
| decisions ride | 19 | 3.17 |
| decisions stride | 13 | 2.17 |
| decisions trigger | 23 | 3.83 |
| guard at 0-1 damage | 1 | 0.17 |
| guard decisions (battles) | 76 | 12.67 |
| guardians placed | 61 | 10.17 |
| guards made | 33 | 5.50 |
| lethal hit taken (no shield) | 5 | 0.83 |
| main ended with empty circles + callable units | 4 | 0.67 |
| main phase cut at the action cap (a loop) | 3 | 0.50 |
| mulligan cards | 2 | 0.33 |
| mulligans | 6 | 1.00 |
| over-guard >= 10000 | 12 | 2.00 |
| sentinels | 9 | 1.50 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-SS03/009 #1 Steam Breath Dragon | 8 | 175 |
| D-BT01/015 #1 Steam Battler, Gungnram | 1 | 1 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| D-SS03/002 #0 Smokegear Dragon (cost) | 6 | 0 |
| D-SS03/011 #0 Steam Scara, Gigi (cost) | 2 | 0 |
| D-SS03/001 #1 Chronojet Dragon (cost) | 1 | 0 |

Examples

- battle ended with attackers left: s247 vs s247 #0: T4 FL, FR
- battle ended with attackers left: s247 vs s247 #0: T6 FR
- battle ended with attackers left: s247 vs s247 #3: T3 FR
- battle ended with attackers left: s247 vs s247 #3: T5 FR
- main phase cut at the action cap (a loop): s247 vs s247 #2: T6 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #4: T4 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #4: T6 60 main-phase actions
- over-guard >= 10000: s247 vs s247 #2: T5 19000 vs 30000 with 2 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #2: T9 19000 vs 36000 with 2 guardians, damage 5
- over-guard >= 10000: s247 vs s247 #0: T5 19000 vs 60000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #1: T4 10000 vs 25000 with 1 guardians, damage 3
