# seed2_base: P1 lua vs P2 greedy

- fights 1000, errors 0, 178 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 130 130 Majesty Lord Blaster (vintage) | 130 130 Majesty Lord Blaster (vintage) | 100 | 69 | 69 (59-77) | 11.8 |
| 132 132 King of Demonic Seas, Basskirk (vintage) | 132 132 King of Demonic Seas, Basskirk (vintage) | 100 | 45 | 45 (36-55) | 11.5 |
| 137 137 Enigman Storm (vintage) | 137 137 Enigman Storm (vintage) | 100 | 57 | 57 (47-66) | 13.7 |
| 138 138 Top Idol, Pacifica (vintage) | 138 138 Top Idol, Pacifica (vintage) | 100 | 59 | 59 (49-68) | 11.5 |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 100 | 66 | 66 (56-75) | 13.9 |
| 143 143 Soul Saver Dragon (vintage) | 143 143 Soul Saver Dragon (vintage) | 100 | 55 | 55 (45-64) | 11.2 |
| 144 144 Soul Saver Dragon (vintage) | 144 144 Soul Saver Dragon (vintage) | 100 | 61 | 61 (51-70) | 11.3 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 100 | 38 | 38 (29-48) | 11.5 |
| 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 100 | 35 | 35 (26-45) | 12.4 |
| 30 30 Future Knight, Llew (vintage) | 30 30 Future Knight, Llew (vintage) | 100 | 73 | 73 (64-81) | 12.0 |

**All: P1 lua won 558 of 1000 (55.8 %, 95 % range 52.7-58.9); P2 greedy won 442; draws 0.**


## Same deck, two players: ability use that differs by 30 points or more

Rates are uses / offers (ACT: main phases it could be played in; "you may": yes answers). At least 6 offers on each side.

| deck | ability | lua | greedy |
|---|---|---|---|
| 132 132 King of Demonic Seas, Basskirk (vintage) | ACT BT01/078 #1 Guiding Zombie | 100/100 (100 %) | 0/573 (0 %) |
| 137 137 Enigman Storm (vintage) | BT04/054 #1 Enigman Ripple (cost) | 15/72 (21 %) | 32/32 (100 %) |
| 137 137 Enigman Storm (vintage) | ACT BT04/029 #0 Cosmo Roar | 223/368 (61 %) | 0/258 (0 %) |
| 138 138 Top Idol, Pacifica (vintage) | EB02/002 #1 Top Idol, Riviere (cost) | 2/15 (13 %) | 27/27 (100 %) |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 192/591 (32 %) | 294/294 (100 %) |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | BT05/028 #0 Stealth Dragon, Voidgelga (cost) | 51/95 (54 %) | 55/55 (100 %) |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | BT05/033 #0 Stealth Beast, Million Rat (cost) | 52/76 (68 %) | 35/35 (100 %) |
| 143 143 Soul Saver Dragon (vintage) | ACT BT01/001 #2 King of Knights, Alfred | 65/68 (96 %) | 0/133 (0 %) |
| 143 143 Soul Saver Dragon (vintage) | ACT BT02/030 #0 Pongal | 100/119 (84 %) | 0/157 (0 %) |
| 144 144 Soul Saver Dragon (vintage) | ACT BT01/001 #2 King of Knights, Alfred | 48/54 (89 %) | 0/166 (0 %) |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #1 Revenger, Raging Form Dragon (cost) | 87/184 (47 %) | 87/87 (100 %) |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | BT12/001 #0 Revenger, Raging Form Dragon (cost) | 82/129 (64 %) | 23/23 (100 %) |
| 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | ACT BT06/094 #1 Spark Kid Dragoon | 98/107 (92 %) | 0/401 (0 %) |
| 30 30 Future Knight, Llew (vintage) | ACT BT01/001 #2 King of Knights, Alfred | 77/94 (82 %) | 0/159 (0 %) |
| 30 30 Future Knight, Llew (vintage) | ACT BT01/043 #0 Lake Maiden, Lien | 155/209 (74 %) | 0/120 (0 %) |

## P1 (lua)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 524 | 0.52 |
| attacks | 13397 | 13.40 |
| attacks on RG | 360 | 0.36 |
| attacks on VG | 13037 | 13.04 |
| battle ended with attackers left | 880 | 0.88 |
| booster called to the front | 603 | 0.60 |
| calls | 5594 | 5.59 |
| calls over a unit | 31 | 0.03 |
| decisions ab_circle | 1282 | 1.28 |
| decisions ab_cost | 1107 | 1.11 |
| decisions ab_select | 3296 | 3.30 |
| decisions ab_use | 3570 | 3.57 |
| decisions attack | 14277 | 14.28 |
| decisions auto_order | 327 | 0.33 |
| decisions g_assist | 229 | 0.23 |
| decisions g_remove | 173 | 0.17 |
| decisions guard | 17759 | 17.76 |
| decisions main | 13682 | 13.68 |
| decisions mulligan | 1000 | 1.00 |
| decisions ride | 5313 | 5.31 |
| decisions trigger | 5031 | 5.03 |
| guard at 0-1 damage | 164 | 0.16 |
| guard that did not stop the hit | 1 | 0.00 |
| guardians placed | 7722 | 7.72 |
| guards made | 4332 | 4.33 |
| lethal hit taken (no shield) | 328 | 0.33 |
| lethal hit taken with enough shield | 26 | 0.03 |
| main ended with empty circles + callable units | 2091 | 2.09 |
| mulligan cards | 2882 | 2.88 |
| mulligans | 1000 | 1.00 |
| non-booster called behind | 486 | 0.49 |
| over-guard >= 10000 | 1015 | 1.01 |
| sentinels | 685 | 0.69 |
| swaps | 420 | 0.42 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT04/029 #0 Cosmo Roar | 368 | 223 |
| BT01/010 #1 Solitary Knight, Gancelot | 262 | 183 |
| BT12/023 #1 Frontline Revenger, Claudas | 256 | 60 |
| BT01/001 #2 King of Knights, Alfred | 216 | 190 |
| BT01/043 #0 Lake Maiden, Lien | 209 | 155 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 193 | 166 |
| BT02/050 #0 Samurai Spirit | 173 | 0 |
| BT02/030 #0 Pongal | 119 | 100 |
| BT06/094 #1 Spark Kid Dragoon | 107 | 98 |
| BT01/078 #1 Guiding Zombie | 100 | 100 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 88 | 2 |
| BT05/075 #0 Guide Dolphin | 74 | 74 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 74 | 61 |
| BT02/055 #0 Rough Seas Banshee | 57 | 68 |
| BT02/011 #1 King of Demonic Seas, Basskirk | 37 | 31 |
| BT01/010 #0 Solitary Knight, Gancelot | 33 | 31 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 33 | 30 |
| BT02/002 #0 Spirit Exceed | 30 | 4 |
| BT02/059 #0 Margal | 14 | 15 |
| BT05/060 #0 Stealth Fiend, Dart Spider | 9 | 8 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 192 | 399 |
| BT01/011 #1 Flash Shield, Iseult (cost) | 254 | 0 |
| BT02/051 #0 Evil Shade (cost) | 186 | 39 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 87 | 97 |
| BT02/003 #0 Ruin Shade (cost) | 162 | 15 |
| BT01/002 #1 Blaster Blade (cost) | 120 | 23 |
| BT04/013 #0 Cosmo Beak (cost) | 131 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 82 | 47 |
| BT05/002 #1 Majesty Lord Blaster (cost) | 127 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 83 | 34 |
| EB02/023 #0 Mermaid Idol, Felucca (optional) | 93 | 5 |
| BT05/028 #0 Stealth Dragon, Voidgelga (cost) | 51 | 44 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 91 | 0 |
| BT04/014 #1 Diamond Ace (cost) | 85 | 0 |
| BT05/003 #0 Star Call Trumpeter (cost) | 77 | 8 |
| BT05/033 #0 Stealth Beast, Million Rat (cost) | 52 | 24 |
| BT05/016 #1 Wingal Brave (cost) | 74 | 0 |
| BT04/054 #1 Enigman Ripple (cost) | 15 | 57 |
| BT02/014 #1 Gust Jinn (cost) | 69 | 0 |
| EB02/007 #1 Mermaid Idol, Elly (cost) | 69 | 0 |
| BT02/055 #0 Rough Seas Banshee (may) | 68 | 0 |
| BT05/013 #1 Stealth Beast, Leaves Mirage (cost) | 63 | 0 |
| TD01/011 #0 Knight of Rose, Morgana (cost) | 52 | 4 |
| BT02/004 #1 Soul Saver Dragon (cost) | 54 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 54 | 0 |
| TD10/001 #0 Illusionary Revenger, Mordred Phantom (cost) | 52 | 0 |
| BT05/030 #0 Caped Stealth Rogue, Shanaou (optional) | 43 | 0 |
| BT05/030 #0 Caped Stealth Rogue, Shanaou (may) | 43 | 0 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 42 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 40 | 0 |

Examples

- attack below the target's power: 141 vs 141 #9: T2 attack VC with VC Stealth Beast, Million Rat: 6000 vs 8000
- attack below the target's power: 141 vs 141 #3: T2 attack VC with VC Stealth Beast, Million Rat: 6000 vs 11000
- attack below the target's power: 141 vs 141 #3: T4 attack VC with VC Caped Stealth Rogue, Shanaou: 8000 vs 10000
- attack below the target's power: 141 vs 141 #2: T3 attack VC with VC Stealth Dragon, Turbulent Edge: 6000 vs 8000
- battle ended with attackers left: 141 vs 141 #3: T2 FL
- battle ended with attackers left: 141 vs 141 #3: T4 FR
- battle ended with attackers left: 141 vs 141 #2: T9 FR
- battle ended with attackers left: 141 vs 141 #5: T8 FL
- guard that did not stop the hit: 291 vs 291 #11: T7 17000 vs 11000 with 2 guardians
- lethal hit taken with enough shield: 291 vs 291 #6: T8 17000 vs 11000, damage 5, shield in hand 30000
- lethal hit taken with enough shield: 291 vs 291 #4: T12 16000 vs 11000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 291 vs 291 #8: T14 23000 vs 11000, damage 4, shield in hand 30000
- lethal hit taken with enough shield: 291 vs 291 #20: T12 17000 vs 13000, damage 5, shield in hand 65000
- non-booster called behind: 141 vs 141 #8: T7 Stealth Dragon, Voidgelga to BR
- non-booster called behind: 141 vs 141 #9: T6 Covert Demonic Dragon, Mandala Lord to BL
- non-booster called behind: 141 vs 141 #5: T4 Stealth Beast, Bloody Mist to BR
- non-booster called behind: 141 vs 141 #5: T10 Stealth Dragon, Voidgelga to BL
- over-guard >= 10000: 141 vs 141 #0: T12 19000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 141 vs 141 #1: T11 9000 vs 21000 with 1 guardians, damage 5
- over-guard >= 10000: 141 vs 141 #9: T11 17000 vs 31000 with 2 guardians, damage 4
- over-guard >= 10000: 141 vs 141 #9: T13 17000 vs 31000 with 3 guardians, damage 5

Game CPU AI: hook errors none; took nothing {'AbilityTarget': 144, 'Cost': 186, 'AbilityCall_Position': 9}; host calls vgsim answers 0 / false: none

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 303 | 0.30 |
| attacks | 10266 | 10.27 |
| attacks on VG | 10266 | 10.27 |
| battle ended with attackers left | 1269 | 1.27 |
| booster called to the front | 157 | 0.16 |
| calls | 5159 | 5.16 |
| calls over a unit | 12 | 0.01 |
| decisions ab_circle | 964 | 0.96 |
| decisions ab_cost | 910 | 0.91 |
| decisions ab_select | 1796 | 1.80 |
| decisions ab_use | 2276 | 2.28 |
| decisions attack | 11535 | 11.54 |
| decisions auto_order | 159 | 0.16 |
| decisions g_assist | 254 | 0.25 |
| decisions g_remove | 193 | 0.19 |
| decisions guard | 22738 | 22.74 |
| decisions main | 11488 | 11.49 |
| decisions mulligan | 1000 | 1.00 |
| decisions ride | 4271 | 4.27 |
| decisions trigger | 4554 | 4.55 |
| guard at 0-1 damage | 110 | 0.11 |
| guard that did not stop the hit | 12 | 0.01 |
| guardians placed | 10522 | 10.52 |
| guards made | 6441 | 6.44 |
| lethal hit taken (no shield) | 299 | 0.30 |
| lethal hit taken with enough shield | 86 | 0.09 |
| main ended with empty circles + callable units | 1244 | 1.24 |
| mulligan cards | 1249 | 1.25 |
| mulligans | 1000 | 1.00 |
| over-guard >= 10000 | 879 | 0.88 |
| sentinel at 0-2 damage | 13 | 0.01 |
| sentinels | 1123 | 1.12 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT01/078 #1 Guiding Zombie | 573 | 0 |
| BT01/001 #2 King of Knights, Alfred | 458 | 0 |
| BT06/094 #1 Spark Kid Dragoon | 401 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 363 | 0 |
| BT04/029 #0 Cosmo Roar | 258 | 0 |
| BT01/010 #1 Solitary Knight, Gancelot | 174 | 131 |
| BT02/030 #0 Pongal | 157 | 0 |
| BT01/043 #0 Lake Maiden, Lien | 120 | 0 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 113 | 113 |
| BT02/050 #0 Samurai Spirit | 95 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 74 | 0 |
| BT06/006 #0 Dragonic Kaiser Vermillion | 35 | 34 |
| BT01/010 #0 Solitary Knight, Gancelot | 25 | 23 |
| BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD" | 21 | 20 |
| BT02/002 #0 Spirit Exceed | 2 | 2 |
| BT02/059 #0 Margal | 2 | 0 |
| BT02/011 #1 King of Demonic Seas, Basskirk | 1 | 0 |
| BT05/075 #0 Guide Dolphin | 1 | 0 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT01/011 #1 Flash Shield, Iseult (cost) | 392 | 0 |
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 294 | 0 |
| BT01/002 #1 Blaster Blade (cost) | 138 | 0 |
| BT05/013 #1 Stealth Beast, Leaves Mirage (cost) | 108 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 94 | 0 |
| BT02/014 #1 Gust Jinn (cost) | 93 | 0 |
| BT04/014 #1 Diamond Ace (cost) | 90 | 0 |
| EB02/007 #1 Mermaid Idol, Elly (cost) | 88 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 87 | 0 |
| BT02/003 #0 Ruin Shade (cost) | 84 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 82 | 0 |
| BT05/016 #1 Wingal Brave (cost) | 81 | 0 |
| EB02/023 #0 Mermaid Idol, Felucca (optional) | 78 | 0 |
| BT01/002 #0 Blaster Blade (cost) | 60 | 0 |
| BT05/028 #0 Stealth Dragon, Voidgelga (cost) | 55 | 0 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 47 | 0 |
| BT04/013 #0 Cosmo Beak (cost) | 46 | 0 |
| BT12/010 #0 Dark Cloak Revenger, Tartu (cost) | 37 | 0 |
| BT05/033 #0 Stealth Beast, Million Rat (cost) | 35 | 0 |
| BT04/054 #1 Enigman Ripple (cost) | 32 | 0 |
| BT08/099 #0 Dragon Monk, Ginkaku (cost) | 27 | 5 |
| BT06/019 #0 Dragonic Deathscythe (cost) | 30 | 0 |
| BT02/029 #0 High Dog Breeder, Akane (cost) | 29 | 0 |
| EB02/002 #1 Top Idol, Riviere (cost) | 27 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 23 | 0 |
| TD01/011 #0 Knight of Rose, Morgana (cost) | 21 | 0 |
| PR/0058 #0 Rising Phoenix (cost) | 18 | 0 |
| BT05/030 #0 Caped Stealth Rogue, Shanaou (optional) | 17 | 0 |
| BT05/030 #0 Caped Stealth Rogue, Shanaou (may) | 17 | 0 |
| BT04/024 #1 Blaster Dark (cost) | 15 | 0 |

Examples

- attack below the target's power: 141 vs 141 #0: T2 attack VC with VC Stealth Beast, Leaves Mirage: 6000 vs 8000
- attack below the target's power: 141 vs 141 #12: T2 attack VC with VC Stealth Beast, Leaves Mirage: 6000 vs 8000
- attack below the target's power: 141 vs 141 #10: T2 attack VC with VC Stealth Dragon, Turbulent Edge: 6000 vs 8000
- attack below the target's power: 141 vs 141 #19: T5 attack VC with VC Stealth Dragon, Voidgelga: 9000 vs 10000
- battle ended with attackers left: 141 vs 141 #0: T6 FL
- battle ended with attackers left: 141 vs 141 #0: T8 FL
- battle ended with attackers left: 141 vs 141 #8: T4 FL
- battle ended with attackers left: 141 vs 141 #1: T5 FR
- guard that did not stop the hit: 141 vs 141 #16: T9 28000 vs 9000 with 1 guardians
- guard that did not stop the hit: 141 vs 141 #57: T6 18000 vs 11000 with 1 guardians
- guard that did not stop the hit: 141 vs 141 #53: T14 28000 vs 11000 with 1 guardians
- guard that did not stop the hit: 141 vs 141 #94: T7 19000 vs 11000 with 1 guardians
- lethal hit taken with enough shield: 141 vs 141 #2: T15 17000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 141 vs 141 #6: T19 19000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 141 vs 141 #7: T16 17000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 141 vs 141 #22: T9 11000 vs 9000, damage 5, shield in hand 5000
- over-guard >= 10000: 141 vs 141 #9: T6 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 141 vs 141 #9: T8 11000 vs 21000 with 1 guardians, damage 3
- over-guard >= 10000: 141 vs 141 #4: T5 15000 vs 25000 with 2 guardians, damage 3
- over-guard >= 10000: 141 vs 141 #4: T15 17000 vs 31000 with 2 guardians, damage 3
- sentinel at 0-2 damage: 141 vs 141 #94: T7 guard with Stealth Beast, Leaves Mirage (0)
- sentinel at 0-2 damage: 137 vs 137 #82: T5 guard with Diamond Ace (0)
- sentinel at 0-2 damage: 138 vs 138 #16: T5 guard with Mermaid Idol, Elly (0)
- sentinel at 0-2 damage: 138 vs 138 #62: T5 guard with Mermaid Idol, Elly (0)
