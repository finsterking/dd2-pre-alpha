# ren9170_before: P1 lua vs P2 greedy

- fights 120, errors 0, 52 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 120 | 87 | 72 (64-80) | 11.4 |

**All: P1 lua won 87 of 120 (72.5 %, 95 % range 63.9-79.7); P2 greedy won 33; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #1 Revenger, Raging Form Dragon (cost) | 95/281 (34 %) | 123/123 (100 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #0 Revenger, Raging Form Dragon (cost) | 84/196 (43 %) | 31/31 (100 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 12 | 0.10 |
| attack below the target's power | 13 | 0.11 |
| attacks | 1501 | 12.51 |
| attacks on RG | 21 | 0.17 |
| attacks on VG | 1480 | 12.33 |
| battle ended with attackers left | 127 | 1.06 |
| booster called to the front | 106 | 0.88 |
| calls | 634 | 5.28 |
| cost used a front rear-guard that had not attacked | 64 | 0.53 |
| decisions ab_circle | 284 | 2.37 |
| decisions ab_cost | 131 | 1.09 |
| decisions ab_select | 437 | 3.64 |
| decisions ab_use | 794 | 6.62 |
| decisions attack | 1628 | 13.57 |
| decisions auto_order | 14 | 0.12 |
| decisions g_assist | 18 | 0.15 |
| decisions g_remove | 15 | 0.12 |
| decisions guard | 1819 | 15.16 |
| decisions main | 1497 | 12.47 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 633 | 5.28 |
| decisions trigger | 684 | 5.70 |
| guard at 0-1 damage | 10 | 0.08 |
| guard decisions (battles) | 1044 | 8.70 |
| guardians placed | 794 | 6.62 |
| guards made | 436 | 3.63 |
| lethal hit taken (no shield) | 28 | 0.23 |
| lethal hit taken with enough shield | 1 | 0.01 |
| main ended with empty circles + callable units | 216 | 1.80 |
| mulligan cards | 333 | 2.77 |
| mulligans | 120 | 1.00 |
| non-booster called behind | 52 | 0.43 |
| over-guard >= 10000 | 59 | 0.49 |
| sentinels | 74 | 0.62 |
| swaps | 86 | 0.72 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT12/023 #1 Frontline Revenger, Claudas | 320 | 59 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 168 | 23 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 95 | 186 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 84 | 112 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 96 | 36 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 74 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 60 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 48 | 3 |

Examples

- attack below the target's power: 270 vs 270 #10: T5 attack VC with VC Illusionary Revenger, Mordred Phantom: 11000 vs 14000
- attack below the target's power: 270 vs 270 #20: T3 attack VC with VC Dark Cloak Revenger, Tartu: 9000 vs 12000
- attack below the target's power: 270 vs 270 #36: T3 attack VC with VC Dark Cloak Revenger, Tartu: 9000 vs 12000
- attack below the target's power: 270 vs 270 #47: T2 attack VC with VC Frontline Revenger, Claudas: 5000 vs 6000
- battle ended with attackers left: 270 vs 270 #4: T3 FL
- battle ended with attackers left: 270 vs 270 #4: T5 FL
- battle ended with attackers left: 270 vs 270 #0: T7 FL
- battle ended with attackers left: 270 vs 270 #2: T3 FL
- cost used a front rear-guard that had not attacked: 270 vs 270 #0: T9 BT12/001 #0 Revenger, Raging Form Dragon: Blaster Dark Revenger
- cost used a front rear-guard that had not attacked: 270 vs 270 #1: T8 BT12/001 #0 Revenger, Raging Form Dragon: Blaster Dark Revenger
- cost used a front rear-guard that had not attacked: 270 vs 270 #1: T10 BT12/001 #0 Revenger, Raging Form Dragon: Nullity Revenger, Masquerade
- cost used a front rear-guard that had not attacked: 270 vs 270 #6: T13 BT12/001 #0 Revenger, Raging Form Dragon: Nullity Revenger, Masquerade
- lethal hit taken with enough shield: 270 vs 270 #47: T5 16000 vs 5000, damage 5, shield in hand 25000
- non-booster called behind: 270 vs 270 #0: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #2: T5 Dark Cloak Revenger, Tartu to BL
- non-booster called behind: 270 vs 270 #6: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #10: T5 Blaster Dark Revenger to BL
- over-guard >= 10000: 270 vs 270 #1: T11 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #5: T9 18000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #8: T10 16000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #8: T12 16000 vs 26000 with 2 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 69, 'Cost': 201, 'AbilityCall_Position': 12}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attacks | 1061 | 8.84 |
| attacks on VG | 1061 | 8.84 |
| battle ended with attackers left | 89 | 0.74 |
| booster called to the front | 21 | 0.17 |
| calls | 554 | 4.62 |
| calls over a unit | 1 | 0.01 |
| cost used a front rear-guard that had not attacked | 5 | 0.04 |
| decisions ab_circle | 168 | 1.40 |
| decisions ab_cost | 81 | 0.68 |
| decisions ab_select | 229 | 1.91 |
| decisions ab_use | 383 | 3.19 |
| decisions attack | 1150 | 9.58 |
| decisions auto_order | 7 | 0.06 |
| decisions g_assist | 50 | 0.42 |
| decisions g_remove | 35 | 0.29 |
| decisions guard | 2586 | 21.55 |
| decisions main | 1222 | 10.18 |
| decisions mulligan | 120 | 1.00 |
| decisions ride | 462 | 3.85 |
| decisions trigger | 587 | 4.89 |
| guard at 0-1 damage | 10 | 0.08 |
| guard decisions (battles) | 1431 | 11.93 |
| guard that did not stop the hit | 1 | 0.01 |
| guardians placed | 1294 | 10.78 |
| guards made | 675 | 5.62 |
| lethal hit taken (no shield) | 42 | 0.35 |
| lethal hit taken with enough shield | 9 | 0.07 |
| main ended with empty circles + callable units | 102 | 0.85 |
| mulligan cards | 152 | 1.27 |
| mulligans | 120 | 1.00 |
| over-guard >= 10000 | 121 | 1.01 |
| sentinels | 138 | 1.15 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT12/023 #1 Frontline Revenger, Claudas | 410 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 129 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 123 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 114 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 67 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 48 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 31 | 0 |

Examples

- battle ended with attackers left: 270 vs 270 #4: T4 FR
- battle ended with attackers left: 270 vs 270 #0: T4 FL
- battle ended with attackers left: 270 vs 270 #1: T3 FL
- battle ended with attackers left: 270 vs 270 #1: T5 FR
- cost used a front rear-guard that had not attacked: 270 vs 270 #21: T13 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Raging Form Dragon
- cost used a front rear-guard that had not attacked: 270 vs 270 #23: T11 BT12/001 #0 Revenger, Raging Form Dragon: Sacrilege Revenger, Baal-berith
- cost used a front rear-guard that had not attacked: 270 vs 270 #24: T10 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Raging Form Dragon
- cost used a front rear-guard that had not attacked: 270 vs 270 #44: T16 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Air Raid Dragon, Revenger, Air Raid Dragon
- guard that did not stop the hit: 270 vs 270 #19: T10 21000 vs 11000 with 1 guardians
- lethal hit taken with enough shield: 270 vs 270 #1: T12 11000 vs 11000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 270 vs 270 #7: T16 18000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 270 vs 270 #12: T9 21000 vs 11000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 270 vs 270 #64: T9 20000 vs 11000, damage 5, shield in hand 10000
- over-guard >= 10000: 270 vs 270 #0: T7 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #0: T9 11000 vs 21000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #2: T5 18000 vs 31000 with 2 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #1: T4 14000 vs 24000 with 2 guardians, damage 3
