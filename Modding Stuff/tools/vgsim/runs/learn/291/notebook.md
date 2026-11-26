# What the CPU AI learned: 291 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) (AI 6291, vintage)

160 games reviewed vs greedy (291), won 86. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 3 |  |
| 2 | 10 | 3 | 1 |  |
| 3 | 10 | 3 | 3 |  |
| 4 | 10 | 8 | 0 |  |
| 5 | 10 | 5 | 3 | no BT08/099 0 |
| 6 | 10 | 7 | 2 |  |
| 7 | 10 | 7 | 0 |  |
| 8 | 10 | 6 | 0 |  |
| 9 | 10 | 3 | 3 |  |
| 10 | 10 | 7 | 1 |  |
| 11 | 10 | 5 | 0 |  |
| 12 | 10 | 7 | 2 |  |
| 13 | 10 | 3 | 4 |  |
| 14 | 10 | 5 | 3 | no BT06/020 1 |
| 15 | 10 | 5 | 3 |  |
| 16 | 10 | 7 | 1 |  |

## Learned (kept)

- no BT08/099 0
- no BT06/020 1

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| no BT06/020 1 | 3 | 87/200 | 131 | 48 | 4 | 6.1 | 5.82 | yes |
| no BT08/099 0 | 4 | 157/200 | 171 | 17 | 3 | 3.13 | 3.27 | yes |
| patch guard_enough5 | 21 | 87/200 | 93 | 7 | 1 | 2.12 | 1.0 |  |
| no BT06/019 0 | 3 | 131/200 | 136 | 6 | 1 | 1.89 |  |  |
| patch guard_at4 | 31 | 87/200 | 93 | 11 | 5 | 1.5 |  |  |
| act_yes BT06/094 1 | 19 | 87/200 | 97 | 49 | 39 | 1.07 |  |  |
| yes BT06/020 1 | 3 | 131/200 | 133 | 6 | 4 | 0.63 |  |  |
| act_no BT06/006 0 | 3 | 87/200 | 89 | 9 | 7 | 0.5 |  |  |
| patch no_reride3 | 39 | 138/200 | 139 | 10 | 9 | 0.23 |  |  |
| patch call_front | 16 | 131/200 | 131 | 0 | 0 | 0.0 |  |  |
| patch boost_vanguard | 20 | 138/200 | 137 | 8 | 9 | -0.24 |  |  |
| act_no BT09/008 0 | 2 | 131/200 | 123 | 4 | 12 | -2.0 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 41 | 48 | 413.21 | patch no_reride3 |
| coach guard: chose no (more) guard, better guard | 39 | 39 | 2306.11 | patch guard_at4 |
| coach guard: chose guard, better no (more) guard | 22 | 25 | 491.11 | patch guard_enough5 |
| coach main: chose end main phase, better call to back | 20 | 23 | 301.01 | patch boost_vanguard |
| coach main: chose end main phase, better act (BT06/094 #1 Spark Kid Dragoon) | 20 | 22 | 254.15 | act_yes BT06/094 1 |
| coach main: chose end main phase, better call to front | 16 | 20 | 296.76 | patch call_front |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 15 | 15 | 235.55 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 13 | 13 | 285.66 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 11 | 11 | 461.57 |  |
| coach main: chose call to front, better call to front | 11 | 11 | 194.43 |  |
| coach main: chose call to front, better act (BT06/094 #1 Spark Kid Dragoon) | 10 | 11 | 152.03 | act_yes BT06/094 1 |
| coach main: chose call to back, better act (BT06/094 #1 Spark Kid Dragoon) | 9 | 9 | 170.36 | act_yes BT06/094 1 |
| coach guard: chose guard, better guard | 8 | 9 | 196.27 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 7 | 7 | 84.64 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 6 | 6 | 77.76 |  |
| coach main: chose call to back, better call to back | 5 | 5 | 50.82 |  |
| coach ab_use: chose yes, better no (BT08/099 #0 Dragon Monk, Ginkaku) | 4 | 4 | 420.21 | no BT08/099 0 |
| coach ab_use: chose no, better yes (BT06/020 #1 Wyvern Guard, Guld) | 4 | 4 | 60.34 | yes BT06/020 1 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 4 | 4 | 47.92 |  |
| coach ab_use: chose yes, better no (BT06/020 #1 Wyvern Guard, Guld) | 3 | 3 | 87.48 | no BT06/020 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 3 | 3 | 62.88 |  |
| coach main: chose act, better act (BT06/006 #0 Dragonic Kaiser Vermillion) | 3 | 3 | 54.58 | act_no BT06/006 0 |
| coach ab_use: chose yes, better no (BT06/019 #0 Dragonic Deathscythe) | 3 | 3 | 41.15 | no BT06/019 0 |
| coach main: chose call to front, better call to back | 3 | 3 | 5.06 |  |
| coach ab_cost: chose cost, better cost (BT06/020 #1 Wyvern Guard, Guld) | 2 | 2 | 161.99 |  |
| coach ab_select: chose pick, better pick (BT06/020 #1 Wyvern Guard, Guld) | 2 | 4 | 146.66 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 105.33 |  |
| coach main: chose swap, better call to front | 2 | 2 | 78.85 |  |
| coach trigger: chose power to the attacker, better power to a standing unit | 2 | 2 | 58.3 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 47.39 |  |
| coach main: chose act, better call to back (BT06/006 #0 Dragonic Kaiser Vermillion) | 2 | 2 | 38.76 | act_no BT06/006 0 |
| coach main: chose swap, better call to back | 2 | 2 | 30.04 |  |
| coach main: chose act, better call to back (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 2 | 2 | 23.39 | act_no BT09/008 0 |
| coach main: chose call to front, better end main phase | 2 | 2 | 22.03 |  |
| coach guard: chose intercept, better guard | 2 | 2 | 14.95 |  |
| coach guard: chose no (more) guard, better intercept | 2 | 2 | 9.03 |  |
| coach main: chose act, better call to front (BT06/006 #0 Dragonic Kaiser Vermillion) | 2 | 2 | 8.72 | act_no BT06/006 0 |
| coach attack: chose end battle, better RG attacks VG unboosted | 1 | 1 | 89.97 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 48.74 |  |
| coach guard: chose guard, better intercept | 1 | 1 | 39.26 |  |
| coach main: chose act, better call to front (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 1 | 1 | 32.15 | act_no BT09/008 0 |
| coach ride: chose ride, better ride | 1 | 1 | 31.56 |  |
| coach ab_cost: chose cost, better cost (PR/0058 #0 Rising Phoenix) | 1 | 1 | 24.47 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 24.11 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 16.44 |  |
| coach main: chose call to back, better call to front | 1 | 1 | 8.58 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 8.41 |  |
| coach ab_use: chose no, better yes (BT08/099 #0 Dragon Monk, Ginkaku) | 1 | 1 | 8.39 | yes BT08/099 0 |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.15 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.82 |  |
| coach main: chose act, better act (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 1 | 1 | 1.01 | act_no BT09/008 0 |
