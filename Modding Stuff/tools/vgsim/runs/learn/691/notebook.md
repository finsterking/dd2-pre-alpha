# What the CPU AI learned: 691 Dragonic Kaiser Vermillion "THE BLOOD" (vintage) (AI 6691, vintage)

150 games reviewed vs greedy (691), won 85. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 4 | 3 |  |
| 2 | 10 | 3 | 1 |  |
| 3 | 10 | 4 | 1 |  |
| 4 | 10 | 9 | 1 |  |
| 5 | 10 | 6 | 1 |  |
| 6 | 10 | 6 | 1 |  |
| 7 | 10 | 8 | 0 |  |
| 8 | 10 | 4 | 1 |  |
| 9 | 10 | 4 | 1 |  |
| 10 | 10 | 5 | 1 |  |
| 11 | 10 | 6 | 1 |  |
| 12 | 10 | 7 | 4 |  |
| 13 | 10 | 8 | 2 | patch call_front |
| 14 | 10 | 6 | 0 |  |
| 15 | 10 | 5 | 1 |  |

## Learned (kept)

- patch call_front

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch call_front | 17 | 92/200 | 142 | 51 | 1 | 6.93 | 6.46 | yes |
| patch guard_at4 | 38 | 92/200 | 102 | 14 | 4 | 2.36 | 0.77 |  |
| patch boost_vanguard | 19 | 92/200 | 98 | 15 | 9 | 1.22 |  |  |
| act_yes BT06/094 1 | 25 | 92/200 | 103 | 51 | 40 | 1.15 |  |  |
| act_no BT06/006 0 | 2 | 92/200 | 96 | 14 | 10 | 0.82 |  |  |
| patch no_reride3 | 38 | 146/200 | 149 | 12 | 9 | 0.65 |  |  |
| act_no BT09/008 0 | 4 | 149/200 | 139 | 1 | 11 | -2.89 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose no (more) guard, better guard | 46 | 48 | 3089.67 | patch guard_at4 |
| coach ride: chose ride, better no ride | 38 | 44 | 425.46 | patch no_reride3 |
| coach main: chose end main phase, better act (BT06/094 #1 Spark Kid Dragoon) | 29 | 33 | 595.74 | act_yes BT06/094 1 |
| coach main: chose end main phase, better call to back | 23 | 26 | 363.49 | patch boost_vanguard |
| coach main: chose call to front, better act (BT06/094 #1 Spark Kid Dragoon) | 19 | 21 | 304.78 | act_yes BT06/094 1 |
| coach guard: chose guard, better no (more) guard | 19 | 23 | 207.09 |  |
| coach main: chose end main phase, better call to front | 17 | 24 | 479.83 | patch call_front |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 13 | 13 | 195.86 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 10 | 10 | 238.66 |  |
| coach main: chose call to front, better call to front | 10 | 12 | 212.38 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 8 | 8 | 276.13 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 8 | 8 | 108.76 |  |
| coach main: chose call to back, better act (BT06/094 #1 Spark Kid Dragoon) | 8 | 8 | 69.95 | act_yes BT06/094 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 7 | 7 | 75.45 |  |
| coach guard: chose guard, better guard | 6 | 6 | 114.58 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 5 | 5 | 104.34 |  |
| coach main: chose call to front, better call to back | 5 | 5 | 83.04 |  |
| coach main: chose act, better call to back (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 5 | 5 | 63.37 | act_no BT09/008 0 |
| coach main: chose call to back, better call to back | 4 | 4 | 67.34 |  |
| coach main: chose act, better act (BT06/006 #0 Dragonic Kaiser Vermillion) | 3 | 3 | 54.58 | act_no BT06/006 0 |
| coach ab_select: chose pick, better pick (BT06/020 #1 Wyvern Guard, Guld) | 2 | 5 | 177.4 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 134.2 |  |
| coach attack: chose end battle, better RG attacks VG unboosted | 2 | 2 | 91.27 |  |
| coach main: chose act, better call to back (BT06/006 #0 Dragonic Kaiser Vermillion) | 2 | 2 | 70.32 | act_no BT06/006 0 |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 47.1 |  |
| coach main: chose call to front, better end main phase | 2 | 2 | 30.2 |  |
| coach ab_cost: chose cost, better cost (BT06/020 #1 Wyvern Guard, Guld) | 1 | 1 | 80.79 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 48.74 |  |
| coach main: chose act, better call to front (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 1 | 1 | 32.15 | act_no BT09/008 0 |
| coach trigger: chose power to the attacker, better power to a standing unit | 1 | 1 | 16.58 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 16.44 |  |
| coach ab_use: chose yes, better no (PR/0058 #0 Rising Phoenix) | 1 | 1 | 15.12 | no PR/0058 0 |
| coach main: chose call to back, better call to front | 1 | 1 | 8.58 |  |
| coach main: chose swap, better act (BT06/094 #1 Spark Kid Dragoon) | 1 | 1 | 8.44 | act_yes BT06/094 1 |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 8.41 |  |
| coach ab_use: chose no, better yes (BT08/099 #0 Dragon Monk, Ginkaku) | 1 | 1 | 8.39 | yes BT08/099 0 |
| coach main: chose swap, better call to front | 1 | 1 | 8.29 |  |
| coach main: chose call to back, better end main phase | 1 | 1 | 8.27 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 8.26 |  |
| coach ab_cost: chose cost, better cost (PR/0058 #0 Rising Phoenix) | 1 | 1 | 8.12 |  |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 7.97 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 7.83 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.82 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG boosted | 1 | 1 | 7.7 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 7.34 |  |
| coach main: chose act, better call to front (BT06/006 #0 Dragonic Kaiser Vermillion) | 1 | 1 | 7.29 | act_no BT06/006 0 |
| coach ab_use: chose yes, better no (BT06/020 #1 Wyvern Guard, Guld) | 1 | 1 | 1.05 | no BT06/020 1 |
| coach main: chose act, better act (BT09/008 #0 Dragonic Kaiser Vermillion "THE BLOOD") | 1 | 1 | 1.01 | act_no BT09/008 0 |
