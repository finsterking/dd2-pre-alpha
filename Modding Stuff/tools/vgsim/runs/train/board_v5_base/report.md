# board_v5_base: P1 lua vs P2 greedy

- fights 60, errors 0, 30 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | 20 | 14 | 70 (48-85) | 10.7 |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 270 270 Illusionary Revenger, Mordred Phantom (vintage) | 20 | 12 | 60 (39-78) | 11.6 |
| 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 20 | 14 | 70 (48-85) | 13.4 |

**All: P1 lua won 40 of 60 (66.7 %, 95 % range 54.1-77.3); P2 greedy won 20; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | ACT BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 30/21 (100 %) | 0/44 (0 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #1 Revenger, Raging Form Dragon (cost) | 21/189 (11 %) | 22/22 (100 %) |
| 270 270 Illusionary Revenger, Mordred Phantom (vintage) | TD10/006 #0 Blaster Dark Revenger (cost) | 16/46 (35 %) | 12/12 (100 %) |
| 271 271 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | BT06/019 #0 Dragonic Deathscythe (cost) | 0/24 (0 %) | 11/11 (100 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| RG attack below the target's power (after attack effects) | 1 | 0.02 |
| VC attack below the target's power (after attack effects) | 22 | 0.37 |
| attack below the target's power | 23 | 0.38 |
| attacks | 786 | 13.10 |
| attacks on RG | 21 | 0.35 |
| attacks on VG | 765 | 12.75 |
| battle ended with attackers left | 48 | 0.80 |
| booster called to the front | 42 | 0.70 |
| booster to the front, attacker in hand | 3 | 0.05 |
| calls | 327 | 5.45 |
| decisions ab_circle | 61 | 1.02 |
| decisions ab_cost | 122 | 2.03 |
| decisions ab_select | 455 | 7.58 |
| decisions ab_use | 438 | 7.30 |
| decisions attack | 834 | 13.90 |
| decisions auto_order | 697 | 11.62 |
| decisions g_assist | 3 | 0.05 |
| decisions g_remove | 3 | 0.05 |
| decisions guard | 1035 | 17.25 |
| decisions main | 787 | 13.12 |
| decisions mulligan | 60 | 1.00 |
| decisions ride | 288 | 4.80 |
| decisions trigger | 308 | 5.13 |
| guard at 0-1 damage | 3 | 0.05 |
| guard decisions (battles) | 602 | 10.03 |
| guardians placed | 452 | 7.53 |
| guards made | 287 | 4.78 |
| lethal hit taken (no shield) | 10 | 0.17 |
| main ended with empty circles + callable units | 67 | 1.12 |
| mulligan cards | 167 | 2.78 |
| mulligans | 60 | 1.00 |
| non-booster behind, booster in hand | 29 | 0.48 |
| non-booster called behind | 29 | 0.48 |
| over-guard (a smaller guard would do) | 9 | 0.15 |
| over-guard >= 10000 | 19 | 0.32 |
| sentinels | 35 | 0.58 |
| swaps | 30 | 0.50 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT06/094 #1 Spark Kid Dragoon | 106 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 59 | 10 |
| BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 21 | 30 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 17 | 17 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 16 | 1 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 10 | 10 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 21 | 168 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 13 | 60 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 16 | 30 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 0 | 36 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 0 | 24 |
| TD04/008 #0 Dark Cat (may) | 18 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 16 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 13 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 6 | 0 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 6 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 6 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 5 | 0 |

Examples

- RG attack below the target's power (after attack effects): 270 vs 270 #17: T8 Blaster Dark Revenger 9000 vs Illusionary Revenger, Mordred Phantom 11000
- attack below the target's power: 270 vs 270 #5: T2 attack VC with VC Frontline Revenger, Claudas: 5000 vs 7000
- attack below the target's power: 270 vs 270 #6: T3 attack VC with VC Dark Cloak Revenger, Tartu: 9000 vs 12000
- attack below the target's power: 270 vs 270 #8: T3 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 12000
- attack below the target's power: 270 vs 270 #12: T3 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 12000
- battle ended with attackers left: 270 vs 270 #0: T3 FL
- battle ended with attackers left: 270 vs 270 #0: T7 FR
- battle ended with attackers left: 270 vs 270 #3: T4 FL
- battle ended with attackers left: 270 vs 270 #3: T6 FL
- booster to the front, attacker in hand: 270 vs 270 #1: T10 Sacrilege Revenger, Baal-berith to FL
- booster to the front, attacker in hand: 270 vs 270 #8: T7 Barrier Troop Revenger, Dorint to FL
- booster to the front, attacker in hand: 270 vs 270 #12: T13 Sacrilege Revenger, Baal-berith to FL
- non-booster behind, booster in hand: 270 vs 270 #6: T7 Dark Cloak Revenger, Tartu to BL
- non-booster behind, booster in hand: 270 vs 270 #8: T5 Blaster Dark Revenger to BL
- non-booster behind, booster in hand: 270 vs 270 #10: T3 Blaster Dark Revenger to BL
- non-booster behind, booster in hand: 270 vs 270 #10: T7 Illusionary Revenger, Mordred Phantom to BC
- non-booster called behind: 270 vs 270 #6: T7 Dark Cloak Revenger, Tartu to BL
- non-booster called behind: 270 vs 270 #8: T5 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #10: T3 Blaster Dark Revenger to BL
- non-booster called behind: 270 vs 270 #10: T7 Illusionary Revenger, Mordred Phantom to BC
- over-guard (a smaller guard would do): 270 vs 270 #8: T10 18000 vs 31000, guardians [10000, 10000], hand shields [0, 5000, 5000, 5000, 5000, 5000]
- over-guard (a smaller guard would do): 270 vs 270 #11: T9 18000 vs 31000, guardians [10000, 10000], hand shields [0, 0, 0, 5000, 5000, 10000]
- over-guard (a smaller guard would do): 270 vs 270 #16: T12 14000 vs 26000, guardians [10000, 5000], hand shields [0, 0, 0, 5000, 10000, 10000]
- over-guard (a smaller guard would do): 270 vs 270 #17: T13 18000 vs 31000, guardians [10000, 10000], hand shields [0, 0, 0, 0, 0, 5000, 5000, 10000, 10000]
- over-guard >= 10000: 270 vs 270 #1: T13 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #8: T10 18000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #11: T9 18000 vs 31000 with 2 guardians, damage 5
- over-guard >= 10000: 270 vs 270 #13: T13 21000 vs 31000 with 2 guardians, damage 4

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 68, 'AbilityCall_Position': 1, 'Target': 1}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 5 | 0.08 |
| attack below the target's power | 5 | 0.08 |
| attacks | 618 | 10.30 |
| attacks on VG | 618 | 10.30 |
| battle ended with attackers left | 41 | 0.68 |
| booster called to the front | 20 | 0.33 |
| calls | 328 | 5.47 |
| calls over a unit | 1 | 0.02 |
| cost used a front rear-guard that had not attacked | 1 | 0.02 |
| decisions ab_circle | 44 | 0.73 |
| decisions ab_cost | 82 | 1.37 |
| decisions ab_select | 412 | 6.87 |
| decisions ab_use | 129 | 2.15 |
| decisions attack | 659 | 10.98 |
| decisions auto_order | 330 | 5.50 |
| decisions g_assist | 33 | 0.55 |
| decisions g_remove | 28 | 0.47 |
| decisions guard | 1327 | 22.12 |
| decisions main | 697 | 11.62 |
| decisions mulligan | 60 | 1.00 |
| decisions ride | 235 | 3.92 |
| decisions trigger | 291 | 4.85 |
| guard at 0-1 damage | 11 | 0.18 |
| guard decisions (battles) | 755 | 12.58 |
| guardians placed | 623 | 10.38 |
| guards made | 379 | 6.32 |
| lethal hit taken (no shield) | 19 | 0.32 |
| lethal hit taken with enough shield | 9 | 0.15 |
| main ended with empty circles + callable units | 51 | 0.85 |
| mulligan cards | 75 | 1.25 |
| mulligans | 60 | 1.00 |
| over-guard (a smaller guard would do) | 1 | 0.02 |
| over-guard >= 10000 | 49 | 0.82 |
| sentinels | 67 | 1.12 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT06/094 #1 Spark Kid Dragoon | 104 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 73 | 0 |
| BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 44 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 19 | 0 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 11 | 11 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 6 | 6 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 22 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 20 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 19 | 0 |
| TD04/008 #0 Dark Cat (may) | 18 | 0 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 15 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 12 | 0 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 11 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 5 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 4 | 0 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 2 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 1 | 0 |

Examples

- attack below the target's power: 173 vs 173 #2: T2 attack VC with VC Goddess of the Crescent Moon, Tsukuyomi: 7000 vs 8000
- attack below the target's power: 173 vs 173 #5: T7 attack VC with VC Evil-eye Princess, Euryale: 10000 vs 11000
- attack below the target's power: 173 vs 173 #19: T7 attack VC with VC Goddess of the Full Moon, Tsukuyomi: 9000 vs 10000
- attack below the target's power: 173 vs 173 #19: T9 attack VC with VC Goddess of the Full Moon, Tsukuyomi: 9000 vs 10000
- battle ended with attackers left: 270 vs 270 #0: T6 FR
- battle ended with attackers left: 270 vs 270 #1: T13 FR
- battle ended with attackers left: 270 vs 270 #4: T4 FR
- battle ended with attackers left: 270 vs 270 #7: T7 FR
- cost used a front rear-guard that had not attacked: 270 vs 270 #1: T11 BT12/001 #0 Revenger, Raging Form Dragon: Revenger, Raging Form Dragon
- lethal hit taken with enough shield: 270 vs 270 #7: T12 18000 vs 16000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 270 vs 270 #13: T14 11000 vs 11000, damage 5, shield in hand 5000
- lethal hit taken with enough shield: 173 vs 173 #10: T11 17000 vs 9000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 271 vs 271 #1: T12 17000 vs 11000, damage 5, shield in hand 10000
- over-guard (a smaller guard would do): 270 vs 270 #2: T3 10000 vs 17000, guardians [10000], hand shields [0, 5000, 5000, 10000]
- over-guard >= 10000: 270 vs 270 #0: T11 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #0: T13 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 270 vs 270 #1: T12 16000 vs 26000 with 2 guardians, damage 4
- over-guard >= 10000: 270 vs 270 #5: T10 11000 vs 21000 with 1 guardians, damage 3
