# base_lua_vs_greedy_fix2: P1 lua vs P2 greedy

- fights 2300, errors 0, 334 s of play

| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |
|---|---|---|---|---|---|
| 130 130 Majesty Lord Blaster (vintage) | 130 130 Majesty Lord Blaster (vintage) | 100 | 63 | 63 (53-72) | 12.3 |
| 131 131 Asura Kaiser (vintage) | 131 131 Asura Kaiser (vintage) | 100 | 62 | 62 (52-71) | 11.4 |
| 132 132 King of Demonic Seas, Basskirk (vintage) | 132 132 King of Demonic Seas, Basskirk (vintage) | 100 | 25 | 25 (18-34) | 11.4 |
| 133 133 Demon World Marquis, Amon (vintage) | 133 133 Demon World Marquis, Amon (vintage) | 100 | 53 | 53 (43-62) | 12.6 |
| 134 134 Evil Armor General, Giraffa (vintage) | 134 134 Evil Armor General, Giraffa (vintage) | 100 | 52 | 52 (42-62) | 13.6 |
| 135 135 General Seifried (vintage) | 135 135 General Seifried (vintage) | 100 | 49 | 49 (39-59) | 10.5 |
| 136 136 Golden Beast Tamer (vintage) | 136 136 Golden Beast Tamer (vintage) | 100 | 52 | 52 (42-62) | 14.2 |
| 137 137 Enigman Storm (vintage) | 137 137 Enigman Storm (vintage) | 100 | 38 | 38 (29-48) | 13.5 |
| 138 138 Top Idol, Pacifica (vintage) | 138 138 Top Idol, Pacifica (vintage) | 100 | 51 | 51 (41-61) | 11.1 |
| 139 139 Maiden of Trailing Rose (vintage) | 139 139 Maiden of Trailing Rose (vintage) | 100 | 47 | 47 (38-57) | 12.8 |
| 140 140 Ravenous Dragon, Gigarex (vintage) | 140 140 Ravenous Dragon, Gigarex (vintage) | 100 | 35 | 35 (26-45) | 12.7 |
| 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 141 141 Covert Demonic Dragon, Mandala Lord (vintage) | 100 | 62 | 62 (52-71) | 14.1 |
| 142 142 Vortex Dragon (vintage) | 142 142 Vortex Dragon (vintage) | 100 | 21 | 21 (14-30) | 12.2 |
| 143 143 Soul Saver Dragon (vintage) | 143 143 Soul Saver Dragon (vintage) | 100 | 46 | 46 (37-56) | 11.1 |
| 144 144 Soul Saver Dragon (vintage) | 144 144 Soul Saver Dragon (vintage) | 100 | 47 | 47 (38-57) | 11.4 |
| 145 145 Dragonic Overlord the End (vintage) | 145 145 Dragonic Overlord the End (vintage) | 100 | 29 | 29 (21-39) | 13.7 |
| 146 146 Phantom Blaster Overlord (vintage) | 146 146 Phantom Blaster Overlord (vintage) | 100 | 50 | 50 (40-60) | 12.7 |
| 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 170 170 Illusionary Revenger, Mordred Phantom (vintage) | 100 | 25 | 25 (18-34) | 12.1 |
| 173 173 Goddess of the Sun, Amaterasu (vintage) | 173 173 Goddess of the Sun, Amaterasu (vintage) | 100 | 41 | 41 (32-51) | 13.4 |
| 290 290 Star-vader, Chaos Breaker Dragon (vintage) | 290 290 Star-vader, Chaos Breaker Dragon (vintage) | 100 | 41 | 41 (32-51) | 12.8 |
| 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 291 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) | 100 | 26 | 26 (18-35) | 12.4 |
| 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 293 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) | 100 | 29 | 29 (21-39) | 13.0 |
| 30 30 Future Knight, Llew (vintage) | 30 30 Future Knight, Llew (vintage) | 100 | 64 | 64 (54-73) | 12.4 |

**All: P1 lua won 1008 of 2300 (43.8 %, 95 % range 41.8-45.9); P2 greedy won 1292; draws 0.**


## P1 (lua)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 1131 | 0.49 |
| attacks | 27685 | 12.04 |
| attacks on RG | 772 | 0.34 |
| attacks on VG | 26913 | 11.70 |
| battle ended with attackers left | 3172 | 1.38 |
| booster called to the front | 1319 | 0.57 |
| calls | 12200 | 5.30 |
| calls over a unit | 249 | 0.11 |
| decisions ab_circle | 3020 | 1.31 |
| decisions ab_cost | 3215 | 1.40 |
| decisions ab_option | 151 | 0.07 |
| decisions ab_select | 6709 | 2.92 |
| decisions ab_use | 8147 | 3.54 |
| decisions attack | 30857 | 13.42 |
| decisions auto_order | 1920 | 0.83 |
| decisions g_assist | 470 | 0.20 |
| decisions g_remove | 344 | 0.15 |
| decisions guard | 41992 | 18.26 |
| decisions main | 30763 | 13.38 |
| decisions mulligan | 2300 | 1.00 |
| decisions ride | 12121 | 5.27 |
| decisions trigger | 11093 | 4.82 |
| guard at 0-1 damage | 223 | 0.10 |
| guard that did not stop the hit | 1 | 0.00 |
| guardians placed | 18977 | 8.25 |
| guards made | 9990 | 4.34 |
| lethal hit taken (no shield) | 913 | 0.40 |
| lethal hit taken with enough shield | 18 | 0.01 |
| main ended with empty circles + callable units | 5027 | 2.19 |
| mulligan cards | 6534 | 2.84 |
| mulligans | 2300 | 1.00 |
| non-booster called behind | 826 | 0.36 |
| over-guard >= 10000 | 2795 | 1.22 |
| sentinel at 0-2 damage | 31 | 0.01 |
| sentinels | 2012 | 0.87 |
| trigger power to a unit that already attacked | 55 | 0.02 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT01/016 #1 Lizard Soldier, Conroe | 988 | 12 |
| BT09/069 #1 Supple Bamboo Princess, Kaguya | 662 | 0 |
| BT04/029 #0 Cosmo Roar | 383 | 262 |
| BT03/002 #1 Demon World Marquis, Amon | 322 | 119 |
| BT12/023 #1 Frontline Revenger, Claudas | 268 | 61 |
| BT01/010 #1 Solitary Knight, Gancelot | 263 | 204 |
| BT01/001 #2 King of Knights, Alfred | 243 | 214 |
| BT01/043 #0 Lake Maiden, Lien | 201 | 134 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 198 | 178 |
| BT02/050 #0 Samurai Spirit | 178 | 0 |
| BT02/032 #0 Demonic Dragon Mage, Kimnara | 157 | 7 |
| EB01/004 #1 Golden Beast Tamer | 153 | 194 |
| BT05/080 #0 Skyhigh Walker | 138 | 22 |
| BT01/049 #0 Dragon Monk, Gojo | 137 | 17 |
| BT03/009 #1 Edel Rose | 124 | 71 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 119 | 6 |
| BT13/007 #1 Star-vader, Chaos Breaker Dragon | 116 | 112 |
| BT02/030 #0 Pongal | 112 | 88 |
| BT01/004 #1 Dragonic Overlord | 111 | 16 |
| BT08/008 #0 Sealed Demon Dragon, Dungaree | 111 | 111 |
| BT05/077 #0 Hysteric Shirley | 109 | 118 |
| BT06/094 #1 Spark Kid Dragoon | 102 | 96 |
| BT01/078 #1 Guiding Zombie | 100 | 100 |
| BT02/024 #1 Mecha Trainer | 100 | 100 |
| BT01/029 #1 Brutal Jack | 87 | 160 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 201 | 393 |
| BT01/011 #1 Flash Shield, Iseult (cost) | 310 | 0 |
| TD03/002 #0 Death Metal Droid (cost) | 126 | 111 |
| TD04/008 #0 Dark Cat (may) | 230 | 0 |
| BT02/035 #1 Dragon Egg (cost) | 212 | 0 |
| BT01/015 #1 Wyvern Guard, Barri (cost) | 211 | 0 |
| BT02/023 #0 Dudley Dan (cost) | 130 | 72 |
| BT02/051 #0 Evil Shade (cost) | 172 | 17 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 174 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 78 | 88 |
| BT01/020 #1 Juggernaut Maximum (cost) | 158 | 0 |
| BT03/048 #0 Elephant Juggler (optional) | 152 | 0 |
| BT02/003 #0 Ruin Shade (cost) | 140 | 8 |
| BT01/002 #1 Blaster Blade (cost) | 106 | 37 |
| BT03/024 #0 Alluring Succubus (optional) | 136 | 3 |
| TD10/006 #0 Blaster Dark Revenger (cost) | 92 | 42 |
| BT05/005 #2 Dragonic Overlord the End (cost) | 113 | 15 |
| BT12/004 #0 Demon Conquering Dragon, Dungaree "Unlimited" (cost) | 128 | 0 |
| BT04/013 #0 Cosmo Beak (cost) | 120 | 0 |
| BT05/077 #0 Hysteric Shirley (may) | 118 | 0 |
| BT05/002 #1 Majesty Lord Blaster (cost) | 117 | 0 |
| BT04/014 #1 Diamond Ace (cost) | 115 | 0 |
| BT13/007 #0 Star-vader, Chaos Breaker Dragon (cost) | 114 | 0 |
| BT03/032 #0 Raging Dragon, Blastsaurus (cost) | 78 | 35 |
| BT05/011 #1 Maiden of Blossom Rain (cost) | 108 | 0 |
| BT12/001 #0 Revenger, Raging Form Dragon (cost) | 57 | 49 |
| BT12/011 #1 Dark Revenger, Mac Lir (cost) | 105 | 0 |
| BT12/014 #1 Barrier Star-vader, Promethium (cost) | 102 | 0 |
| BT03/025 #0 Vermillion Gatekeeper (optional) | 100 | 0 |
| BT03/031 #0 Hades Ringmaster (optional) | 100 | 0 |

Examples

- attack below the target's power: 30 vs 30 #7: T2 attack VC with VC Wingal: 6000 vs 8000
- attack below the target's power: 30 vs 30 #7: T4 attack VC with VC Blaster Blade: 9000 vs 10000
- attack below the target's power: 30 vs 30 #8: T3 attack VC with VC Blaster Blade: 9000 vs 13000
- attack below the target's power: 30 vs 30 #9: T2 attack VC with VC Wingal: 6000 vs 7000
- battle ended with attackers left: 30 vs 30 #7: T6 FL
- battle ended with attackers left: 30 vs 30 #2: T5 FL
- battle ended with attackers left: 30 vs 30 #9: T6 FL
- battle ended with attackers left: 30 vs 30 #9: T14 FR
- guard that did not stop the hit: 291 vs 291 #43: T13 20000 vs 13000 with 2 guardians
- lethal hit taken with enough shield: 290 vs 290 #69: T13 20000 vs 11000, damage 5, shield in hand 10000
- lethal hit taken with enough shield: 291 vs 291 #0: T10 20000 vs 11000, damage 4, shield in hand 45000
- lethal hit taken with enough shield: 291 vs 291 #6: T12 20000 vs 13000, damage 4, shield in hand 60000
- lethal hit taken with enough shield: 291 vs 291 #10: T10 17000 vs 11000, damage 5, shield in hand 35000
- non-booster called behind: 30 vs 30 #13: T8 Covenant Knight, Randolf to BR
- non-booster called behind: 30 vs 30 #14: T5 Blaster Blade to BR
- non-booster called behind: 30 vs 30 #31: T4 Knight of Silence, Gallatin to BL
- non-booster called behind: 30 vs 30 #31: T4 Knight of Silence, Gallatin to BR
- over-guard >= 10000: 30 vs 30 #7: T9 19000 vs 30000 with 3 guardians, damage 5
- over-guard >= 10000: 30 vs 30 #7: T11 19000 vs 35000 with 3 guardians, damage 5
- over-guard >= 10000: 30 vs 30 #8: T10 15000 vs 30000 with 2 guardians, damage 4
- over-guard >= 10000: 30 vs 30 #8: T12 15000 vs 25000 with 2 guardians, damage 4
- sentinel at 0-2 damage: 145 vs 145 #3: T5 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #3: T5 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #8: T10 guard with Wyvern Guard, Barri (0)
- sentinel at 0-2 damage: 145 vs 145 #8: T10 guard with Wyvern Guard, Barri (0)
- trigger power to a unit that already attacked: 131 vs 131 #1: T8 trigger effect to None, power to FL
- trigger power to a unit that already attacked: 131 vs 131 #4: T7 trigger effect to VC, power to FR
- trigger power to a unit that already attacked: 131 vs 131 #3: T6 trigger effect to VC, power to FR
- trigger power to a unit that already attacked: 131 vs 131 #7: T6 trigger effect to FR, power to FR

Game CPU AI: hook errors {'SelectMainPhase': 274, 'Guard': 57, 'Attacker': 5}; took nothing {'AbilityTarget': 431, 'AbilityCall_Card': 188, 'AbilityCall_Position': 28, 'StandTrigger': 28, 'Cost': 256, 'Target': 20}; host calls vgsim answers 0 / false: {'PosCardList.GetCritical': 84}

## P2 (greedy)

| counter | total | per fight |
|---|---|---|
| attack below the target's power | 501 | 0.22 |
| attacks | 24053 | 10.46 |
| attacks on VG | 24053 | 10.46 |
| battle ended with attackers left | 2603 | 1.13 |
| booster called to the front | 532 | 0.23 |
| calls | 12510 | 5.44 |
| calls over a unit | 94 | 0.04 |
| decisions ab_circle | 2436 | 1.06 |
| decisions ab_cost | 2091 | 0.91 |
| decisions ab_option | 160 | 0.07 |
| decisions ab_select | 4570 | 1.99 |
| decisions ab_use | 4914 | 2.14 |
| decisions attack | 26656 | 11.59 |
| decisions auto_order | 555 | 0.24 |
| decisions g_assist | 1166 | 0.51 |
| decisions g_remove | 874 | 0.38 |
| decisions guard | 47475 | 20.64 |
| decisions main | 27746 | 12.06 |
| decisions mulligan | 2300 | 1.00 |
| decisions ride | 10319 | 4.49 |
| decisions trigger | 10209 | 4.44 |
| guard at 0-1 damage | 277 | 0.12 |
| guard that did not stop the hit | 14 | 0.01 |
| guardians placed | 22132 | 9.62 |
| guards made | 13265 | 5.77 |
| lethal hit taken (no shield) | 591 | 0.26 |
| lethal hit taken with enough shield | 109 | 0.05 |
| main ended with empty circles + callable units | 2373 | 1.03 |
| mulligan cards | 2620 | 1.14 |
| mulligans | 2300 | 1.00 |
| over-guard >= 10000 | 1865 | 0.81 |
| sentinel at 0-2 damage | 31 | 0.01 |
| sentinels | 2298 | 1.00 |

ACTs: main phases where it could be played, and uses

| ACT | offered | used |
|---|---|---|
| BT01/016 #1 Lizard Soldier, Conroe | 968 | 0 |
| BT09/069 #1 Supple Bamboo Princess, Kaguya | 674 | 0 |
| BT01/078 #1 Guiding Zombie | 582 | 0 |
| BT01/001 #2 King of Knights, Alfred | 457 | 0 |
| BT06/094 #1 Spark Kid Dragoon | 431 | 0 |
| BT02/024 #1 Mecha Trainer | 421 | 0 |
| EB01/004 #1 Golden Beast Tamer | 391 | 0 |
| BT12/023 #1 Frontline Revenger, Claudas | 361 | 0 |
| BT04/029 #0 Cosmo Roar | 303 | 0 |
| BT01/004 #1 Dragonic Overlord | 211 | 0 |
| BT01/049 #0 Dragon Monk, Gojo | 202 | 0 |
| BT01/010 #1 Solitary Knight, Gancelot | 165 | 115 |
| BT02/030 #0 Pongal | 157 | 0 |
| BT01/043 #0 Lake Maiden, Lien | 138 | 0 |
| BT03/002 #1 Demon World Marquis, Amon | 122 | 186 |
| BT05/034 #1 Stealth Beast, Evil Ferret | 112 | 112 |
| BT04/001 #1 Phantom Blaster Dragon | 101 | 0 |
| BT02/050 #0 Samurai Spirit | 93 | 0 |
| TD10/010 #0 Sacrilege Revenger, Baal-berith | 87 | 0 |
| BT01/029 #1 Brutal Jack | 71 | 0 |
| BT02/069 #0 Chaos Dragon, Dinochaos | 67 | 84 |
| BT03/009 #1 Edel Rose | 63 | 43 |
| BT02/032 #0 Demonic Dragon Mage, Kimnara | 63 | 63 |
| BT12/005 #1 Star-vader, Nebula Lord Dragon | 46 | 51 |
| BT13/007 #1 Star-vader, Chaos Breaker Dragon | 38 | 37 |

"You may" / optional costs: yes and no answers

| ability | yes | no |
|---|---|---|
| BT01/011 #1 Flash Shield, Iseult (cost) | 389 | 0 |
| BT05/001 #1 Covert Demonic Dragon, Mandala Lord (cost) | 239 | 0 |
| TD04/008 #0 Dark Cat (may) | 184 | 0 |
| BT06/020 #1 Wyvern Guard, Guld (cost) | 167 | 0 |
| TD03/002 #0 Death Metal Droid (cost) | 139 | 0 |
| BT01/002 #1 Blaster Blade (cost) | 127 | 0 |
| BT01/015 #1 Wyvern Guard, Barri (cost) | 127 | 0 |
| BT05/009 #1 Maiden of Trailing Rose (cost) | 109 | 0 |
| BT05/013 #1 Stealth Beast, Leaves Mirage (cost) | 105 | 0 |
| BT04/017 #1 Paralyze Madonna (cost) | 102 | 0 |
| BT03/025 #0 Vermillion Gatekeeper (optional) | 100 | 0 |
| BT03/031 #0 Hades Ringmaster (optional) | 100 | 0 |
| BT03/024 #0 Alluring Succubus (optional) | 98 | 0 |
| BT12/014 #1 Barrier Star-vader, Promethium (cost) | 98 | 0 |
| BT03/011 #1 March Rabbit of Nightmareland (cost) | 97 | 0 |
| BT04/011 #1 Dark Shield, Mac Lir (cost) | 97 | 0 |
| BT02/003 #0 Ruin Shade (cost) | 96 | 0 |
| BT12/071 #1 White Night Fenrir (cost) | 94 | 0 |
| BT05/011 #1 Maiden of Blossom Rain (cost) | 93 | 0 |
| BT04/014 #1 Diamond Ace (cost) | 86 | 0 |
| BT03/017 #1 Archbird (cost) | 84 | 0 |
| BT05/016 #1 Wingal Brave (cost) | 83 | 0 |
| BT02/035 #1 Dragon Egg (cost) | 83 | 0 |
| EB02/007 #1 Mermaid Idol, Elly (cost) | 79 | 0 |
| BT12/001 #1 Revenger, Raging Form Dragon (cost) | 79 | 0 |
| BT03/016 #1 Hades Hypnotist (cost) | 74 | 0 |
| TD02/005 #0 Berserk Dragon (cost) | 73 | 0 |
| EB02/023 #0 Mermaid Idol, Felucca (optional) | 72 | 0 |
| BT02/019 #1 Twin Blader (cost) | 71 | 0 |
| BT01/019 #1 Battle Sister, Chocolat (cost) | 70 | 0 |

Examples

- attack below the target's power: 30 vs 30 #8: T6 attack VC with VC Solitary Knight, Gancelot: 9000 vs 10000
- attack below the target's power: 30 vs 30 #2: T4 attack VC with VC Blaster Blade: 9000 vs 10000
- attack below the target's power: 30 vs 30 #14: T2 attack VC with VC Wingal: 6000 vs 8000
- attack below the target's power: 30 vs 30 #6: T2 attack VC with VC Flash Shield, Iseult: 6000 vs 7000
- battle ended with attackers left: 30 vs 30 #0: T6 FR
- battle ended with attackers left: 30 vs 30 #0: T8 FR
- battle ended with attackers left: 30 vs 30 #7: T7 FR
- battle ended with attackers left: 30 vs 30 #2: T8 FR
- guard that did not stop the hit: 130 vs 130 #12: T5 27000 vs 14000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #17: T10 21000 vs 10000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #15: T10 19000 vs 10000 with 1 guardians
- guard that did not stop the hit: 130 vs 130 #19: T12 22000 vs 10000 with 1 guardians
- lethal hit taken with enough shield: 30 vs 30 #1: T8 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #5: T12 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #16: T11 20000 vs 10000, damage 5, shield in hand 15000
- lethal hit taken with enough shield: 30 vs 30 #18: T13 20000 vs 10000, damage 5, shield in hand 15000
- over-guard >= 10000: 30 vs 30 #0: T7 20000 vs 30000 with 2 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #8: T7 14000 vs 24000 with 2 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #8: T9 14000 vs 29000 with 2 guardians, damage 3
- over-guard >= 10000: 30 vs 30 #2: T9 20000 vs 30000 with 2 guardians, damage 3
- sentinel at 0-2 damage: 30 vs 30 #49: T8 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #6: T5 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #8: T7 guard with Flash Shield, Iseult (0)
- sentinel at 0-2 damage: 130 vs 130 #8: T9 guard with Flash Shield, Iseult (0)
