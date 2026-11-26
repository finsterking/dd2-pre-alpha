# cc_smoke_lua@cost_cheap: P1 lua@cost_cheap vs P2 greedy

- fights 40, errors 0, 33 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 292 292 Omniscience Regalia, Minerva (vintage) | 292 292 Omniscience Regalia, Minerva (vintage) | 20 | 15 | 75 (53-89) | 10.7 |
| s247 247 Chronojet Dragon (standard) | s247 247 Chronojet Dragon (standard) | 20 | 10 | 50 (30-70) | 8.9 |

**All: P1 lua@cost_cheap won 25 of 40 (62.5 %, 95 % range 47.0-75.8); P2 greedy won 15; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua@cost_cheap | greedy |
|---|---|---|---|

## P1 (lua@cost_cheap)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 16 | 0.40 |
| attack below the target's power | 16 | 0.40 |
| attacks | 461 | 11.53 |
| attacks on RG | 17 | 0.42 |
| attacks on VG | 444 | 11.10 |
| battle ended with attackers left | 20 | 0.50 |
| booster called to the front | 41 | 1.02 |
| calls | 193 | 4.83 |
| decisions ab_circle | 20 | 0.50 |
| decisions ab_cost | 1536 | 38.40 |
| decisions ab_select | 1546 | 38.65 |
| decisions ab_use | 203 | 5.08 |
| decisions attack | 481 | 12.03 |
| decisions auto_order | 60 | 1.50 |
| decisions g_assist | 6 | 0.15 |
| decisions g_remove | 4 | 0.10 |
| decisions guard | 615 | 15.38 |
| decisions main | 1896 | 47.40 |
| decisions mulligan | 40 | 1.00 |
| decisions ride | 175 | 4.38 |
| decisions stride | 39 | 0.97 |
| decisions trigger | 187 | 4.67 |
| guard at 0-1 damage | 6 | 0.15 |
| guard decisions (battles) | 347 | 8.68 |
| guardians placed | 272 | 6.80 |
| guards made | 146 | 3.65 |
| lethal hit taken (no shield) | 11 | 0.28 |
| main ended with empty circles + callable units | 32 | 0.80 |
| main phase cut at the action cap (a loop) | 24 | 0.60 |
| mulligan cards | 105 | 2.62 |
| mulligans | 40 | 1.00 |
| non-booster called behind | 29 | 0.72 |
| over-guard >= 10000 | 37 | 0.93 |
| sentinels | 36 | 0.90 |
| swaps | 30 | 0.75 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-SS03/009 #1 Steam Breath Dragon | 58 | 1420 |
| BT14/074 #0 Ordain Owl | 20 | 38 |
| D-BT01/015 #1 Steam Battler, Gungnram | 16 | 9 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT14/029 #1 Battle Maiden, Amenohoakari (optional) | 40 | 0 |
| D-SS03/001 #1 Chronojet Dragon (cost) | 26 | 0 |
| TD13/001 #0 Regalia of Wisdom, Angelica (cost) | 21 | 0 |
| D-SS03/002 #0 Smokegear Dragon (cost) | 20 | 0 |
| BT10/029 #0 Battle Maiden, Sahohime (cost) | 19 | 0 |
| BT10/068 #0 Witch of Cats, Cumin (optional) | 17 | 0 |
| D-SS03/011 #0 Steam Scara, Gigi (cost) | 14 | 0 |
| BT14/005 #0 Omniscience Regalia, Minerva (cost) | 14 | 0 |
| BT14/013 #1 Shield Goddess, Aegis (cost) | 13 | 0 |
| D-SS03/017 #1 Chronodragon Nextage (cost) | 0 | 7 |
| D-SS03/006 #1 Upstream Dragon (cost) | 0 | 4 |
| D-SS03/007 #0 Steam Fighter, Argandia (cost) | 4 | 0 |
| BT14/068 #0 Witch of Grapes, Grappa (optional) | 4 | 0 |

Examples

- attack below the target's power: s247 vs s247 #1: T4 attack VC with VC Smokegear Dragon: 10000 vs 20000
- attack below the target's power: s247 vs s247 #2: T5 attack VC with VC Chronojet Dragon: 11000 vs 20000
- attack below the target's power: s247 vs s247 #9: T2 attack VC with VC Masergear Dragon: 8000 vs 18000
- attack below the target's power: s247 vs s247 #9: T4 attack VC with VC Smokegear Dragon boosted: 18000 vs 20000
- battle ended with attackers left: s247 vs s247 #1: T8 FR
- battle ended with attackers left: s247 vs s247 #2: T3 FL
- battle ended with attackers left: s247 vs s247 #5: T2 FR
- battle ended with attackers left: s247 vs s247 #9: T2 FR
- main phase cut at the action cap (a loop): s247 vs s247 #0: T7 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #2: T7 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #4: T7 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #3: T6 60 main-phase actions
- non-booster called behind: s247 vs s247 #1: T4 Upstream Dragon to BL
- non-booster called behind: s247 vs s247 #1: T6 Steam Fighter, Balih to BR
- non-booster called behind: s247 vs s247 #2: T5 Steam Fighter, Balih to BL
- non-booster called behind: s247 vs s247 #4: T5 Steam Fighter, Balih to BL
- over-guard >= 10000: s247 vs s247 #1: T9 24000 vs 61000 with 1 guardians, damage 5
- over-guard >= 10000: s247 vs s247 #6: T8 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: s247 vs s247 #6: T10 19000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: s247 vs s247 #9: T9 29000 vs 56000 with 3 guardians, damage 4

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 19}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 354 | 8.85 |
| attacks on VG | 354 | 8.85 |
| battle ended with attackers left | 35 | 0.88 |
| booster called to the front | 30 | 0.75 |
| calls | 232 | 5.80 |
| calls over a unit | 10 | 0.25 |
| decisions ab_circle | 20 | 0.50 |
| decisions ab_cost | 401 | 10.03 |
| decisions ab_select | 540 | 13.50 |
| decisions ab_use | 159 | 3.98 |
| decisions attack | 389 | 9.72 |
| decisions auto_order | 57 | 1.43 |
| decisions g_assist | 7 | 0.17 |
| decisions g_remove | 6 | 0.15 |
| decisions guard | 767 | 19.18 |
| decisions main | 862 | 21.55 |
| decisions mulligan | 40 | 1.00 |
| decisions ride | 146 | 3.65 |
| decisions stride | 39 | 0.97 |
| decisions trigger | 191 | 4.78 |
| guard at 0-1 damage | 2 | 0.05 |
| guard decisions (battles) | 450 | 11.25 |
| guardians placed | 331 | 8.28 |
| guards made | 207 | 5.17 |
| lethal hit taken (no shield) | 7 | 0.17 |
| lethal hit taken with enough shield | 2 | 0.05 |
| main ended with empty circles + callable units | 21 | 0.53 |
| main phase cut at the action cap (a loop) | 7 | 0.17 |
| mulligan cards | 30 | 0.75 |
| mulligans | 40 | 1.00 |
| over-guard >= 10000 | 64 | 1.60 |
| sentinel at 0-2 damage | 1 | 0.03 |
| sentinels | 44 | 1.10 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| D-SS03/009 #1 Steam Breath Dragon | 23 | 407 |
| D-BT01/015 #1 Steam Battler, Gungnram | 7 | 5 |
| BT14/074 #0 Ordain Owl | 4 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT14/029 #1 Battle Maiden, Amenohoakari (optional) | 63 | 0 |
| BT14/013 #1 Shield Goddess, Aegis (cost) | 23 | 0 |
| D-SS03/002 #0 Smokegear Dragon (cost) | 20 | 0 |
| BT14/005 #0 Omniscience Regalia, Minerva (cost) | 13 | 0 |
| BT10/068 #0 Witch of Cats, Cumin (optional) | 11 | 0 |
| D-SS03/011 #0 Steam Scara, Gigi (cost) | 10 | 0 |
| BT10/029 #0 Battle Maiden, Sahohime (cost) | 9 | 0 |
| BT14/068 #0 Witch of Grapes, Grappa (optional) | 6 | 0 |
| D-SS03/001 #1 Chronojet Dragon (cost) | 3 | 0 |
| D-SS03/007 #0 Steam Fighter, Argandia (cost) | 1 | 0 |

Examples

- battle ended with attackers left: s247 vs s247 #1: T3 FL
- battle ended with attackers left: s247 vs s247 #0: T4 FL
- battle ended with attackers left: s247 vs s247 #0: T8 FL
- battle ended with attackers left: s247 vs s247 #4: T2 FL, FR
- lethal hit taken with enough shield: 292 vs 292 #1: T8 17000 vs 16000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 292 vs 292 #14: T9 16000 vs 11000, damage 5, shield in hand 10000
- main phase cut at the action cap (a loop): s247 vs s247 #1: T9 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #0: T6 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #6: T10 60 main-phase actions
- main phase cut at the action cap (a loop): s247 vs s247 #10: T10 60 main-phase actions
- over-guard >= 10000: s247 vs s247 #1: T4 10000 vs 25000 with 1 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #1: T6 34000 vs 51000 with 3 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #0: T5 19000 vs 35000 with 2 guardians, damage 3
- over-guard >= 10000: s247 vs s247 #0: T7 16000 vs 26000 with 1 guardians, damage 3
- sentinel at 0-2 damage: s247 vs s247 #16: T7 guard with Steam Maiden, Arlim (0)
