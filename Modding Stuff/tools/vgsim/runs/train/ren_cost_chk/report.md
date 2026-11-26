# ren_cost_chk: P1 lua vs P2 lua

- fights 48, errors 0, 27 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 8 | 5 | 62 (31-86) | 9.1 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 173 173 Goddess of the Full Moon, Tsukuyomi (vintage) | 8 | 4 | 50 (22-78) | 8.2 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 292 292 Omniscience Regalia, Minerva (vintage) | 8 | 0 | 0 (0-32) | 8.8 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 691 691 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 8 | 5 | 62 (31-86) | 8.1 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 720 720 Blue Storm Dragon, Maelstrom (vintage) | 8 | 8 | 100 (68-100) | 8.5 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 721 721 Blue Wave Dragon, Tetra-drive Dragon (vintage) | 8 | 8 | 100 (68-100) | 7.8 |

**All: P1 lua won 30 of 48 (62.5 %, 95 % range 48.4-74.8); P2 lua won 18; draws 0.**


## P1 (lua)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 8 | 0.17 |
| attack below the target's power | 9 | 0.19 |
| attacks | 463 | 9.65 |
| attacks on RG | 20 | 0.42 |
| attacks on VG | 443 | 9.23 |
| battle ended with attackers left | 20 | 0.42 |
| booster called to the front | 41 | 0.85 |
| calls | 223 | 4.65 |
| decisions ab_circle | 95 | 1.98 |
| decisions ab_cost | 29 | 0.60 |
| decisions ab_select | 139 | 2.90 |
| decisions ab_use | 178 | 3.71 |
| decisions attack | 483 | 10.06 |
| decisions auto_order | 7 | 0.15 |
| decisions g_assist | 11 | 0.23 |
| decisions g_remove | 9 | 0.19 |
| decisions guard | 632 | 13.17 |
| decisions main | 476 | 9.92 |
| decisions mulligan | 48 | 1.00 |
| decisions ride | 180 | 3.75 |
| decisions trigger | 188 | 3.92 |
| guard at 0-1 damage | 9 | 0.19 |
| guard decisions (battles) | 413 | 8.60 |
| guardians placed | 231 | 4.81 |
| guards made | 144 | 3.00 |
| lethal hit taken (no shield) | 9 | 0.19 |
| main ended with empty circles + callable units | 12 | 0.25 |
| mulligan cards | 144 | 3.00 |
| mulligans | 48 | 1.00 |
| non-booster called behind | 36 | 0.75 |
| over-guard >= 10000 | 15 | 0.31 |
| sentinels | 31 | 0.65 |
| swaps | 34 | 0.71 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT12/023 #1 Frontline Revenger, Claudas | 67 | 13 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 27 | 1 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 23 | 23 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 37 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 31 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 8 | 22 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 25 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 9 | 0 |

Examples

- attack below the target's power: 170 vs 170 #0: T3 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 12000
- attack below the target's power: 170 vs 170 #3: T4 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 14000
- attack below the target's power: 170 vs 292 #0: T3 attack VC with VC Nullity Revenger, Masquerade: 9000 vs 12000
- attack below the target's power: 170 vs 292 #0: T5 attack VC with VC Illusionary Revenger, Mordred Phantom: 11000 vs 14000
- battle ended with attackers left: 170 vs 170 #1: T2 FL
- battle ended with attackers left: 170 vs 170 #5: T4 FR
- battle ended with attackers left: 170 vs 170 #5: T6 FR
- battle ended with attackers left: 170 vs 173 #0: T3 FL
- non-booster called behind: 170 vs 170 #0: T5 Blaster Dark Revenger to BR
- non-booster called behind: 170 vs 170 #1: T6 Illusionary Revenger, Mordred Phantom to BR
- non-booster called behind: 170 vs 170 #5: T4 Blaster Dark Revenger to BL
- non-booster called behind: 170 vs 170 #3: T4 Blaster Dark Revenger to BR
- over-guard >= 10000: 170 vs 170 #2: T6 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 170 vs 173 #1: T7 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 170 vs 173 #4: T6 16000 vs 26000 with 2 guardians, damage 4
- over-guard >= 10000: 170 vs 292 #4: T6 18000 vs 31000 with 2 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 26, 'AbilityCall_Position': 3}; host calls vgsim answers 0 / false: none

## P2 (lua)

| counter | total | per fight |
|---|---|---|
| VC attack below the target's power (after attack effects) | 19 | 0.40 |
| attack below the target's power | 19 | 0.40 |
| attacks | 431 | 8.98 |
| attacks on RG | 37 | 0.77 |
| attacks on VG | 394 | 8.21 |
| battle ended with attackers left | 25 | 0.52 |
| booster called to the front | 49 | 1.02 |
| calls | 222 | 4.62 |
| decisions ab_circle | 41 | 0.85 |
| decisions ab_cost | 36 | 0.75 |
| decisions ab_select | 83 | 1.73 |
| decisions ab_use | 119 | 2.48 |
| decisions attack | 456 | 9.50 |
| decisions auto_order | 11 | 0.23 |
| decisions g_assist | 16 | 0.33 |
| decisions g_remove | 12 | 0.25 |
| decisions guard | 715 | 14.90 |
| decisions main | 506 | 10.54 |
| decisions mulligan | 48 | 1.00 |
| decisions ride | 165 | 3.44 |
| decisions trigger | 182 | 3.79 |
| guard at 0-1 damage | 3 | 0.06 |
| guard decisions (battles) | 455 | 9.48 |
| guardians placed | 277 | 5.77 |
| guards made | 163 | 3.40 |
| lethal hit taken (no shield) | 17 | 0.35 |
| main ended with empty circles + callable units | 22 | 0.46 |
| mulligan cards | 138 | 2.88 |
| mulligans | 48 | 1.00 |
| non-booster called behind | 21 | 0.44 |
| over-guard >= 10000 | 12 | 0.25 |
| sentinels | 39 | 0.81 |
| swaps | 22 | 0.46 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT06/094 #1 Spark Kid Dragoon | 24 | 0 |
| BT08/093 #1 Officer Cadet, Erikk | 15 | 5 |
| TD07/009 #0 Tear Knight, Cyprus | 14 | 29 |
| BT14/074 #0 Ordain Owl | 6 | 8 |
| BT13/096 #0 Swimming Patrol Seal Soldier | 6 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 5 | 1 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 4 | 4 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 3 | 0 |
| BT03/006 #1 Goddess of the Full Moon, Tsukuyomi | 3 | 5 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 3 | 3 |
| BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon | 3 | 8 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT10/068 #0 Witch of Cats, Cumin (optional) | 11 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 9 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 9 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 8 | 0 |
| BT08/019 #1 Emerald Shield, Paschal (cost) | 8 | 0 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 0 | 6 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 5 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 0 | 5 |
| BT03/069 #0 Oracle Guardian, Red Eye (optional) | 5 | 0 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 5 | 0 |
| TD13/001 #0 Regalia of Wisdom, Angelica (cost) | 5 | 0 |
| BT11/020 #1 Emerald Shield, Paschal (cost) | 5 | 0 |
| BT13/039 #0 Wheel Assault (cost) | 5 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 2 | 2 |
| BT03/007 #0 Goddess of the Half Moon, Tsukuyomi (optional) | 4 | 0 |
| TD04/008 #0 Dark Cat (may) | 4 | 0 |
| BT10/029 #0 Battle Maiden, Sahohime (cost) | 4 | 0 |
| BT14/013 #1 Shield Goddess, Aegis (cost) | 4 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 3 | 0 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 0 | 3 |
| BT14/005 #0 Omniscience Regalia, Minerva (cost) | 2 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 2 | 0 |
| BT14/068 #0 Witch of Grapes, Grappa (optional) | 1 | 0 |
| BT08/092 #0 Reliable Strategic Commander (cost) | 0 | 1 |
| BT09/059 #0 Light Signals Penguin Soldier (cost) | 1 | 0 |

Examples

- attack below the target's power: 170 vs 170 #1: T3 attack VC with VC Blaster Dark Revenger: 9000 vs 12000
- attack below the target's power: 170 vs 170 #4: T2 attack VC with VC Barrier Troop Revenger, Dorint: 7000 vs 12000
- attack below the target's power: 170 vs 173 #0: T4 attack VC with VC Goddess of the Half Moon, Tsukuyomi: 9000 vs 14000
- attack below the target's power: 170 vs 173 #1: T3 attack VC with VC Goddess of the Half Moon, Tsukuyomi: 9000 vs 12000
- battle ended with attackers left: 170 vs 170 #1: T3 FL
- battle ended with attackers left: 170 vs 170 #4: T4 FR
- battle ended with attackers left: 170 vs 170 #4: T6 FL
- battle ended with attackers left: 170 vs 170 #3: T7 FR
- non-booster called behind: 170 vs 170 #4: T8 Blaster Dark Revenger to BR
- non-booster called behind: 170 vs 170 #2: T4 Blaster Dark Revenger to BL
- non-booster called behind: 170 vs 170 #6: T6 Blaster Dark Revenger to BL
- non-booster called behind: 170 vs 173 #3: T7 Goddess of the Full Moon, Tsukuyomi to BL
- over-guard >= 10000: 170 vs 170 #0: T7 21000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 170 vs 170 #4: T7 11000 vs 21000 with 2 guardians, damage 4
- over-guard >= 10000: 170 vs 292 #0: T9 11000 vs 21000 with 1 guardians, damage 4
- over-guard >= 10000: 170 vs 292 #1: T8 17000 vs 51000 with 6 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 28, 'Cost': 2, 'StandTrigger': 2}; host calls vgsim answers 0 / false: none
