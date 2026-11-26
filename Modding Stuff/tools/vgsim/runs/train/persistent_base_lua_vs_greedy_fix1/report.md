# base_lua_vs_greedy_fix1: P1 lua vs P2 greedy

- fights 2300, errors 0, 183 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 130 130 Majesty Lord Blaster (vintage) | 130 130 Majesty Lord Blaster (vintage) | 100 | 36 | 36 (27-46) | 10.3 |
| 131 131 Asura Kaiser (vintage) | 131 131 Asura Kaiser (vintage) | 100 | 29 | 29 (21-39) | 10.0 |
| 132 132 King of Demonic Seas, Basskirk (vintage) | 132 132 King of Demonic Seas, Basskirk (vintage) | 100 | 12 | 12 (7-20) | 9.7 |
| 133 133 Demon World Marquis, Amon (vintage) | 133 133 Demon World Marquis, Amon (vintage) | 100 | 37 | 37 (28-47) | 12.1 |
| 134 134 Evil Armor General, Giraffa (vintage) | 134 134 Evil Armor General, Giraffa (vintage) | 100 | 25 | 25 (18-34) | 11.3 |
| 135 135 General Seifried (vintage) | 135 135 General Seifried (vintage) | 100 | 27 | 27 (19-36) | 9.7 |
| 136 136 Golden Beast Tamer (vintage) | 136 136 Golden Beast Tamer (vintage) | 100 | 37 | 37 (28-47) | 12.8 |
| 137 137 Enigman Storm (vintage) | 137 137 Enigman Storm (vintage) | 100 | 17 | 17 (11-26) | 11.4 |
| 138 138 Top Idol, Pacifica (vintage) | 138 138 Top Idol, Pacifica (vintage) | 100 | 23 | 23 (16-32) | 9.8 |
| 139 139 Maiden of Trailing Rose (vintage) | 139 139 Maiden of Trailing Rose (vintage) | 100 | 18 | 18 (12-27) | 10.1 |
| 140 140 Ravenous Dragon, Gigarex (vintage) | 140 140 Ravenous Dragon, Gigarex (vintage) | 100 | 17 | 17 (11-26) | 10.8 |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 100 | 26 | 26 (18-35) | 11.7 |
| 142 142 Vortex Dragon (vintage) | 142 142 Vortex Dragon (vintage) | 100 | 8 | 8 (4-15) | 9.9 |
| 143 143 Soul Saver Dragon (vintage) | 143 143 Soul Saver Dragon (vintage) | 100 | 11 | 11 (6-19) | 9.4 |
| 144 144 Soul Saver Dragon (vintage) | 144 144 Soul Saver Dragon (vintage) | 100 | 19 | 19 (13-28) | 10.0 |
| 145 145 Dragonic Overlord the End (vintage) | 145 145 Dragonic Overlord the End (vintage) | 100 | 11 | 11 (6-19) | 10.7 |
| 146 146 Phantom Blaster Overlord (vintage) | 146 146 Phantom Blaster Overlord (vintage) | 100 | 20 | 20 (13-29) | 10.3 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 100 | 13 | 13 (8-21) | 10.1 |
| 173 173 Goddess of the Sun, Amaterasu (vintage) | 173 173 Goddess of the Sun, Amaterasu (vintage) | 100 | 14 | 14 (9-22) | 9.9 |
| 290 290 Star-vader, Chaos Breaker Dragon (vintage) | 290 290 Star-vader, Chaos Breaker Dragon (vintage) | 100 | 12 | 12 (7-20) | 10.2 |
| 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 100 | 10 | 10 (6-17) | 10.2 |
| 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 100 | 19 | 19 (13-28) | 10.4 |
| 30 30 Future Knight, Llew (vintage) | 30 30 Future Knight, Llew (vintage) | 100 | 30 | 30 (22-40) | 10.9 |

**All: P1 lua won 471 of 2300 (20.5 %, 95 % range 18.9-22.2); P2 greedy won 1829; draws 0.**


## P1 (lua)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 1028 | 0.45 |
| attacks | 21565 | 9.38 |
| attacks on RG | 635 | 0.28 |
| attacks on VG | 20930 | 9.10 |
| battle ended with attackers left | 2514 | 1.09 |
| booster called to the front | 1155 | 0.50 |
| calls | 10723 | 4.66 |
| calls over a unit | 180 | 0.08 |
| decisions ab_circle | 2849 | 1.24 |
| decisions ab_cost | 2756 | 1.20 |
| decisions ab_option | 138 | 0.06 |
| decisions ab_select | 5664 | 2.46 |
| decisions ab_use | 7387 | 3.21 |
| decisions attack | 24079 | 10.47 |
| decisions auto_order | 1536 | 0.67 |
| decisions g_assist | 476 | 0.21 |
| decisions g_remove | 344 | 0.15 |
| decisions guard | 35294 | 15.35 |
| decisions main | 26103 | 11.35 |
| decisions mulligan | 2300 | 1.00 |
| decisions ride | 9929 | 4.32 |
| decisions trigger | 9642 | 4.19 |
| guard at 0-1 damage | 203 | 0.09 |
| guardians placed | 18956 | 8.24 |
| guards made | 3401 | 1.48 |
| lethal hit taken (no shield) | 952 | 0.41 |
| lethal hit taken with enough shield | 245 | 0.11 |
| main ended with empty circles + callable units | 3608 | 1.57 |
| mulligan cards | 6534 | 2.84 |
| mulligans | 2300 | 1.00 |
| non-booster called behind | 725 | 0.32 |
| over-guard >= 10000 | 1927 | 0.84 |
| sentinel at 0-2 damage | 45 | 0.02 |
| sentinels | 2350 | 1.02 |
| trigger power to a unit that already attacked | 63 | 0.03 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT01/016 #1 Lizard Soldier, Conroe | 731 | 3 |
| BT09/069 #1 Supple Bamboo Princess, Kaguya | 474 | 0 |
| BT03/002 #1 Demon World Marquis, Amon | 288 | 96 |
| BT04/029 #0 Cosmo Roar | 284 | 169 |
| BT12/023 #1 Frontline Revenger, Claudas | 258 | 62 |
| BT01/001 #2 King of Knights, Alfred | 223 | 218 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 197 | 177 |
| BT01/010 #1 Solitary Knight, Gancelot | 181 | 169 |
| BT01/043 #0 Lake Maiden, Lien | 159 | 100 |
| BT02/050 #0 Samurai Spirit | 122 | 0 |
| EB01/004 #1 Golden Beast Tamer | 120 | 167 |
| BT05/080 #0 Skyhigh Walker | 119 | 0 |
| BT03/009 #1 Edel Rose | 104 | 62 |
| BT02/032 #0 Demonic Dragon Mage, Kimnara | 104 | 2 |
| BT01/004 #1 Dragonic Overlord | 104 | 17 |
| BT06/094 #1 Spark Kid Dragoon | 102 | 96 |
| BT01/078 #1 Guiding Zombie | 100 | 100 |
| BT02/024 #1 Mecha Trainer | 100 | 100 |
| BT05/077 #0 Hysteric Shirley | 97 | 106 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 88 | 6 |
| BT02/030 #0 Pongal | 86 | 77 |
| BT13/007 #1 Star-vader, Chaos Breaker Dragon | 86 | 81 |
| BT01/029 #1 Brutal Jack | 76 | 132 |
| BT01/049 #0 Dragon Monk, Gojo | 73 | 14 |
| BT08/008 #0 Sealed Demon Dragon, Dungaree | 72 | 72 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 145 | 284 |
| BT01/011 #1 Flash Shield, Iseult (cost) | 408 | 0 |
| BT01/015 #1 Wyvern Guard, Barri (cost) | 214 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 194 | 0 |
| TD04/008 #0 Dark Cat (may) | 192 | 0 |
| TD03/002 #0 Death Metal Droid (cost) | 94 | 97 |
| BT02/035 #1 Dragon Egg (cost) | 184 | 0 |
| BT02/023 #0 Dudley Dan (cost) | 122 | 39 |
| BT03/048 #0 Elephant Juggler (optional) | 149 | 0 |
| BT02/051 #0 Evil Shade (cost) | 143 | 4 |
| BT01/020 #1 Juggernaut Maximum (cost) | 147 | 0 |
| BT03/011 #1 March Rabbit of Nightmareland (cost) | 137 | 0 |
| BT01/002 #1 Blaster Blade (cost) | 98 | 36 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 91 | 41 |
| BT02/003 #0 Ruin Shade (cost) | 130 | 1 |
| BT03/024 #0 Alluring Succubus (optional) | 127 | 1 |
| BT04/014 #1 Diamond Ace (cost) | 128 | 0 |
| BT05/013 #1 Stealth Beast, Leaves Mirage (cost) | 121 | 0 |
| BT04/017 #1 Paralyze Madonna (cost) | 114 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 65 | 47 |
| EB02/007 #1 Mermaid Idol, Elly (cost) | 110 | 0 |
| BT05/077 #0 Hysteric Shirley (may) | 106 | 0 |
| BT05/011 #1 Maiden of Blossom Rain (cost) | 106 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 103 | 0 |
| BT12/014 #1 Barrier Star-vader, Promethium (cost) | 103 | 0 |
| BT04/013 #0 Cosmo Beak (cost) | 102 | 0 |
| BT03/025 #0 Vermillion Gatekeeper (optional) | 100 | 0 |
| BT03/031 #0 Hades Ringmaster (optional) | 100 | 0 |
| BT03/032 #0 Raging Dragon, Blastsaurus (cost) | 70 | 28 |
| BT04/011 #1 Dark Shield, Mac Lir (cost) | 98 | 0 |

Examples

- attack below the target's power: 30 vs 30 #8: T3 attack VC with VC Blaster Blade: 9000 vs 13000
- attack below the target's power: 30 vs 30 #9: T2 attack VC with VC Wingal: 6000 vs 7000
- attack below the target's power: 30 vs 30 #9: T4 attack VC with VC Blaster Blade: 9000 vs 10000
- attack below the target's power: 30 vs 30 #11: T10 attack VC with VC Solitary Knight, Gancelot: 9000 vs 10000
- battle ended with attackers left: 30 vs 30 #8: T3 FR
- battle ended with attackers left: 30 vs 30 #9: T6 FL, FR
- battle ended with attackers left: 30 vs 30 #2: T5 FL
- battle ended with attackers left: 30 vs 30 #10: T5 FR
- lethal hit taken with enough shield: 30 vs 30 #2: T12 15000 vs 10000, damage 5, shield in hand 0
- lethal hit taken with enough shield: 30 vs 30 #71: T11 17000 vs 10000, damage 5, shield in hand 0
- lethal hit taken with enough shield: 30 vs 30 #70: T12 10000 vs 10000, damage 5, shield in hand 0
- lethal hit taken with enough shield: 30 vs 30 #86: T14 23000 vs 10000, damage 4, shield in hand 0
- non-booster called behind: 30 vs 30 #13: T8 Covenant Knight, Randolf to BR
- non-booster called behind: 30 vs 30 #14: T5 Blaster Blade to BR
- non-booster called behind: 30 vs 30 #31: T4 Knight of Silence, Gallatin to BL
- non-booster called behind: 30 vs 30 #31: T4 Knight of Silence, Gallatin to BR
- over-guard >= 10000: 30 vs 30 #1: T7 18000 vs 40000 with 3 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #8: T14 19000 vs 30000 with 2 guardians, damage 4
- over-guard >= 10000: 30 vs 30 #0: T6 18000 vs 55000 with 6 guardians, damage 4
- over-guard >= 10000: 30 vs 30 #0: T8 14000 vs 25000 with 2 guardians, damage 5
- sentinel at 0-2 damage: 145 vs 145 #3: T5 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #3: T5 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #8: T6 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #21: T5 guard with Wyvern Guard, Barri (0)
- trigger power to a unit that already attacked: 131 vs 131 #1: T8 trigger effect to None, power to FL
- trigger power to a unit that already attacked: 131 vs 131 #2: T9 trigger effect to VC, power to FL
- trigger power to a unit that already attacked: 131 vs 131 #4: T7 trigger effect to VC, power to FR
- trigger power to a unit that already attacked: 131 vs 131 #4: T7 trigger effect to Red Lightning, power to FR

Game CPU AI: hook errors {'SelectMainPhase': 70, 'Guard': 18, 'Attacker': 2}; took nothing {'Cost': 162, 'AbilityTarget': 306, 'AbilityCall_Card': 195, 'AbilityCall_Position': 22, 'StandTrigger': 36, 'Target': 11}

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 434 | 0.19 |
| attacks | 18717 | 8.14 |
| attacks on VG | 18717 | 8.14 |
| battle ended with attackers left | 2163 | 0.94 |
| booster called to the front | 442 | 0.19 |
| calls | 11410 | 4.96 |
| calls over a unit | 50 | 0.02 |
| decisions ab_circle | 2395 | 1.04 |
| decisions ab_cost | 1516 | 0.66 |
| decisions ab_option | 136 | 0.06 |
| decisions ab_select | 4318 | 1.88 |
| decisions ab_use | 3965 | 1.72 |
| decisions attack | 20880 | 9.08 |
| decisions auto_order | 481 | 0.21 |
| decisions g_assist | 1154 | 0.50 |
| decisions g_remove | 863 | 0.38 |
| decisions guard | 35742 | 15.54 |
| decisions main | 24523 | 10.66 |
| decisions mulligan | 2300 | 1.00 |
| decisions ride | 9344 | 4.06 |
| decisions trigger | 8387 | 3.65 |
| guard at 0-1 damage | 252 | 0.11 |
| guard that did not stop the hit | 11 | 0.00 |
| guardians placed | 15603 | 6.78 |
| guards made | 9719 | 4.23 |
| lethal hit taken (no shield) | 256 | 0.11 |
| lethal hit taken with enough shield | 45 | 0.02 |
| main ended with empty circles + callable units | 1860 | 0.81 |
| mulligan cards | 2620 | 1.14 |
| mulligans | 2300 | 1.00 |
| over-guard >= 10000 | 1444 | 0.63 |
| sentinel at 0-2 damage | 25 | 0.01 |
| sentinels | 1437 | 0.62 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT01/016 #1 Lizard Soldier, Conroe | 758 | 0 |
| BT09/069 #1 Supple Bamboo Princess, Kaguya | 514 | 0 |
| BT01/078 #1 Guiding Zombie | 501 | 0 |
| BT02/024 #1 Mecha Trainer | 390 | 0 |
| BT06/094 #1 Spark Kid Dragoon | 367 | 0 |
| BT01/001 #2 King of Knights, Alfred | 363 | 0 |
| EB01/004 #1 Golden Beast Tamer | 347 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 316 | 0 |
| BT04/029 #0 Cosmo Roar | 234 | 0 |
| BT01/010 #1 Solitary Knight, Gancelot | 149 | 96 |
| BT01/004 #1 Dragonic Overlord | 144 | 0 |
| BT01/049 #0 Dragon Monk, Gojo | 144 | 0 |
| BT02/030 #0 Pongal | 138 | 0 |
| BT03/002 #1 Demon World Marquis, Amon | 122 | 185 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 111 | 111 |
| BT01/043 #0 Lake Maiden, Lien | 110 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 74 | 0 |
| BT01/029 #1 Brutal Jack | 71 | 0 |
| BT03/009 #1 Edel Rose | 66 | 47 |
| BT02/032 #0 Demonic Dragon Mage, Kimnara | 59 | 59 |
| BT02/069 #0 Chaos Dragon, Dinochaos | 58 | 62 |
| BT04/001 #1 Phantom Blaster Dragon | 58 | 0 |
| BT02/050 #0 Samurai Spirit | 54 | 0 |
| BT12/005 #1 Star-vader, Nebula Lord Dragon | 37 | 43 |
| BT13/007 #1 Star-vader, Chaos Breaker Dragon | 30 | 29 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT01/011 #1 Flash Shield, Iseult (cost) | 252 | 0 |
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 191 | 0 |
| TD04/008 #0 Dark Cat (may) | 184 | 0 |
| TD03/002 #0 Death Metal Droid (cost) | 116 | 0 |
| BT01/002 #1 Blaster Blade (cost) | 114 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 104 | 0 |
| BT03/024 #0 Alluring Succubus (optional) | 102 | 0 |
| BT03/025 #0 Vermillion Gatekeeper (optional) | 100 | 0 |
| BT03/031 #0 Hades Ringmaster (optional) | 100 | 0 |
| BT05/009 #1 Maiden of Trailing Rose (cost) | 97 | 0 |
| BT12/071 #1 White Night Fenrir (cost) | 94 | 0 |
| BT03/011 #1 March Rabbit of Nightmareland (cost) | 90 | 0 |
| BT02/003 #0 Ruin Shade (cost) | 86 | 0 |
| BT05/016 #1 Wingal Brave (cost) | 83 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 76 | 0 |
| BT02/035 #1 Dragon Egg (cost) | 71 | 0 |
| BT01/015 #1 Wyvern Guard, Barri (cost) | 66 | 0 |
| EB02/023 #0 Mermaid Idol, Felucca (optional) | 65 | 0 |
| TD02/005 #0 Berserk Dragon (cost) | 64 | 0 |
| BT01/002 #0 Blaster Blade (cost) | 59 | 0 |
| BT04/017 #1 Paralyze Madonna (cost) | 59 | 0 |
| BT05/013 #1 Stealth Beast, Leaves Mirage (cost) | 58 | 0 |
| BT03/017 #1 Archbird (cost) | 55 | 0 |
| BT05/028 #0 Stealth Dragon, Voidgelga (cost) | 53 | 0 |
| BT04/005 #1 Evil Armor General, Giraffa (cost) | 52 | 0 |
| BT04/011 #1 Dark Shield, Mac Lir (cost) | 52 | 0 |
| BT02/019 #1 Twin Blader (cost) | 51 | 0 |
| BT03/016 #1 Hades Hypnotist (cost) | 51 | 0 |
| EB02/007 #1 Mermaid Idol, Elly (cost) | 51 | 0 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 51 | 0 |

Examples

- attack below the target's power: 30 vs 30 #2: T4 attack VC with VC Blaster Blade: 9000 vs 10000
- attack below the target's power: 30 vs 30 #14: T2 attack VC with VC Wingal: 6000 vs 8000
- attack below the target's power: 30 vs 30 #6: T2 attack VC with VC Flash Shield, Iseult: 6000 vs 7000
- attack below the target's power: 30 vs 30 #40: T2 attack VC with VC Flash Shield, Iseult: 6000 vs 7000
- battle ended with attackers left: 30 vs 30 #0: T6 FR
- battle ended with attackers left: 30 vs 30 #2: T10 FL, FR
- battle ended with attackers left: 30 vs 30 #3: T7 FR
- battle ended with attackers left: 30 vs 30 #13: T7 FR
- guard that did not stop the hit: 130 vs 130 #9: T8 12000 vs 10000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #12: T5 27000 vs 14000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #17: T10 21000 vs 10000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #18: T9 21000 vs 9000 with 1 guardians
- lethal hit taken with enough shield: 30 vs 30 #1: T8 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #5: T12 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #69: T12 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #72: T13 18000 vs 10000, damage 5, shield in hand 10000
- over-guard >= 10000: 30 vs 30 #8: T5 14000 vs 24000 with 2 guardians, damage 2
- over-guard >= 10000: 30 vs 30 #8: T7 16000 vs 29000 with 2 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #2: T9 20000 vs 30000 with 3 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #11: T10 9000 vs 20000 with 1 guardians, damage 3
- sentinel at 0-2 damage: 30 vs 30 #49: T8 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #8: T7 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #8: T9 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #29: T6 guard with Flash Shield, Iseult (0)
