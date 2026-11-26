# ren9170_after: P1 lua vs P2 greedy

- fights 120, errors 0, 121 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 120 | 94 | 78 (70-85) | 10.9 |

**All: P1 lua won 94 of 120 (78.3 %, 95 % range 70.1-84.8); P2 greedy won 26; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #1 Revenger, Raging Form Dragon (cost) | 91/249 (37 %) | 119/119 (100 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #0 Revenger, Raging Form Dragon (cost) | 71/168 (42 %) | 30/30 (100 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 13 | 0.11 |
| VC attack below the target's power (after attack effects) | 13 | 0.11 |
| attack below the target's power | 33 | 0.28 |
| attacks | 1498 | 12.48 |
| attacks on RG | 35 | 0.29 |
| attacks on VG | 1463 | 12.19 |
| battle ended with attackers left | 132 | 1.10 |
| booster called to the front | 93 | 0.78 |
| calls | 589 | 4.91 |
| decisions ab_circle | 281 | 2.34 |
| decisions ab_cost | 121 | 1.01 |
| decisions ab_select | 420 | 3.50 |
| decisions ab_use | 731 | 6.09 |
| decisions attack | 1630 | 13.58 |
| decisions auto_order | 13 | 0.11 |
| decisions g_assist | 18 | 0.15 |
| decisions g_remove | 15 | 0.12 |
| decisions guard | 1683 | 14.03 |
| decisions main | 1428 | 11.90 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 613 | 5.11 |
| decisions trigger | 651 | 5.42 |
| guard at 0-1 damage | 10 | 0.08 |
| guard decisions (battles) | 978 | 8.15 |
| guardians placed | 721 | 6.01 |
| guards made | 394 | 3.28 |
| lethal hit taken (no shield) | 21 | 0.17 |
| lethal hit taken with enough shield | 1 | 0.01 |
| main ended with empty circles + callable units | 206 | 1.72 |
| mulligan cards | 333 | 2.77 |
| mulligans | 120 | 1.00 |
| non-booster called behind | 52 | 0.43 |
| over-guard >= 10000 | 43 | 0.36 |
| sentinels | 72 | 0.60 |
| swaps | 87 | 0.72 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT12/023 #1 Frontline Revenger, Claudas | 321 | 60 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 154 | 23 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 91 | 158 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 71 | 97 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 97 | 37 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 72 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 60 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 44 | 4 |

Examples

- RG attack below the target's power (after attack effects): 270 vs 270 #3: T8 Blaster Dark Revenger 9000 vs Illusionary Revenger, Mordred Phantom 11000
- RG attack below the target's power (after attack effects): 270 vs 270 #3: T10 Blaster Dark Revenger 9000 vs Illusionary Revenger, Mordred Phantom 11000
- RG attack below the target's power (after attack effects): 270 vs 270 #14: T9 Blaster Dark Revenger 9000 vs Revenger, Raging Form Dragon 11000
- RG attack below the target's power (after attack effects): 270 vs 270 #27: T8 Blaster Dark Revenger 9000 vs Revenger, Raging Form Dragon 11000
- attack below the target's power: 270 vs 270 #3: T8 attack VC with FR Blaster Dark Revenger: 9000 vs 11000
- attack below the target's power: 270 vs 270 #3: T10 attack FL with FR Blaster Dark Revenger: 9000 vs 11000
- attack below the target's power: 270 vs 270 #10: T5 attack VC with VC Illusionary Revenger, Mordred Phantom: 11000 vs 14000
- attack below the target's power: 270 vs 270 #8: T11 attack VC with FR Nullity Revenger, Masquerade: 9000 vs 11000
- battle ended with attackers left: 270 vs 270 #0: T7 FL
- battle ended with attackers left: 270 vs 270 #6: T7 FL
- battle ended with attackers left: 270 vs 270 #6: T9 FL
- battle ended with attackers left: 270 vs 270 #4: T3 FL
- lethal hit taken with enough shield: 270 vs 270 #47: T5 16000 vs 5000, damage 5, shield in hand 25000
- non-booster called behind: 270 vs 270 #0: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #6: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #2: T5 Dark Cloak Revenger, Tartu to BL
- non-booster called behind: 270 vs 270 #10: T5 Blaster Dark Revenger to BL
- over-guard >= 10000: 270 vs 270 #5: T9 18000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #8: T10 16000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #8: T12 19000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #13: T9 19000 vs 31000 with 2 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 68, 'Target': 19, 'AbilityCall_Position': 12}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 995 | 8.29 |
| attacks on VG | 995 | 8.29 |
| battle ended with attackers left | 88 | 0.73 |
| booster called to the front | 20 | 0.17 |
| calls | 534 | 4.45 |
| calls over a unit | 1 | 0.01 |
| cost used a front rear-guard that had not attacked | 5 | 0.04 |
| decisions ab_circle | 167 | 1.39 |
| decisions ab_cost | 77 | 0.64 |
| decisions ab_select | 227 | 1.89 |
| decisions ab_use | 371 | 3.09 |
| decisions attack | 1083 | 9.03 |
| decisions auto_order | 7 | 0.06 |
| decisions g_assist | 51 | 0.42 |
| decisions g_remove | 36 | 0.30 |
| decisions guard | 2524 | 21.03 |
| decisions main | 1169 | 9.74 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 445 | 3.71 |
| decisions trigger | 564 | 4.70 |
| guard at 0-1 damage | 10 | 0.08 |
| guard decisions (battles) | 1425 | 11.88 |
| guard that did not stop the hit | 1 | 0.01 |
| guardians placed | 1226 | 10.22 |
| guards made | 655 | 5.46 |
| lethal hit taken (no shield) | 45 | 0.38 |
| lethal hit taken with enough shield | 12 | 0.10 |
| main ended with empty circles + callable units | 86 | 0.72 |
| mulligan cards | 152 | 1.27 |
| mulligans | 120 | 1.00 |
| over-guard >= 10000 | 110 | 0.92 |
| sentinels | 131 | 1.09 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT12/023 #1 Frontline Revenger, Claudas | 393 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 115 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 119 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 108 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 67 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 47 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 30 | 0 |

Examples

- battle ended with attackers left: 270 vs 270 #0: T4 FL
- battle ended with attackers left: 270 vs 270 #7: T9 FR
- battle ended with attackers left: 270 vs 270 #4: T4 FR
- battle ended with attackers left: 270 vs 270 #1: T3 FL
- cost used a front rear-guard that had not attacked: 270 vs 270 #21: T13 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Raging Form Dragon
- cost used a front rear-guard that had not attacked: 270 vs 270 #24: T10 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Raging Form Dragon
- cost used a front rear-guard that had not attacked: 270 vs 270 #44: T12 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Air Raid Dragon, Revenger, Air Raid Dragon
- cost used a front rear-guard that had not attacked: 270 vs 270 #63: T9 BT12/001 #0 Revenger, Raging Form Dragon: Barrier Troop Revenger, Dorint
- guard that did not stop the hit: 270 vs 270 #19: T10 21000 vs 11000 with 1 guardians
- lethal hit taken with enough shield: 270 vs 270 #12: T9 21000 vs 11000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 270 vs 270 #14: T9 21000 vs 21000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 270 vs 270 #20: T11 18000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 270 vs 270 #25: T18 18000 vs 11000, damage 5, shield in hand 10000
- over-guard >= 10000: 270 vs 270 #0: T7 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #0: T9 11000 vs 21000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #6: T5 9000 vs 19000 with 1 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #6: T5 16000 vs 29000 with 2 guardians, damage 3
