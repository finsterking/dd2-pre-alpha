# What the CPU AI learned: 293 Demon Conquering Dragon, Dungaree "Unlimited" (vintage) (AI 6293, vintage)

160 games reviewed vs greedy (293), won 110. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 4 | 2 |  |
| 2 | 10 | 7 | 2 |  |
| 3 | 10 | 8 | 0 |  |
| 4 | 10 | 8 | 0 |  |
| 5 | 10 | 7 | 1 |  |
| 6 | 10 | 6 | 1 |  |
| 7 | 10 | 7 | 1 |  |
| 8 | 10 | 7 | 0 |  |
| 9 | 10 | 9 | 1 |  |
| 10 | 10 | 8 | 2 |  |
| 11 | 10 | 5 | 0 |  |
| 12 | 10 | 9 | 1 |  |
| 13 | 10 | 7 | 4 |  |
| 14 | 10 | 7 | 2 |  |
| 15 | 10 | 5 | 0 |  |
| 16 | 10 | 6 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch boost_vanguard | 34 | 143/200 | 150 | 13 | 6 | 1.61 |  |  |
| patch no_reride3 | 48 | 137/200 | 138 | 25 | 24 | 0.14 |  |  |
| patch call_front | 29 | 143/200 | 143 | 0 | 0 | 0.0 |  |  |
| no BT12/004 0 | 3 | 143/200 | 141 | 13 | 15 | -0.38 |  |  |
| patch guard_at4 | 14 | 143/200 | 140 | 5 | 8 | -0.83 |  |  |
| no BT06/020 1 | 4 | 143/200 | 134 | 5 | 14 | -2.06 |  |  |
| act_no BT08/008 0 | 6 | 143/200 | 122 | 3 | 24 | -4.04 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 48 | 61 | 965.6 | patch no_reride3 |
| coach main: chose end main phase, better call to back | 36 | 42 | 726.0 | patch boost_vanguard |
| coach guard: chose guard, better no (more) guard | 32 | 43 | 684.86 |  |
| coach main: chose end main phase, better call to front | 31 | 38 | 717.59 | patch call_front |
| coach guard: chose no (more) guard, better guard | 18 | 19 | 236.76 | patch guard_at4 |
| coach main: chose call to front, better call to front | 14 | 14 | 163.52 |  |
| coach guard: chose guard, better guard | 13 | 14 | 291.4 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 12 | 12 | 244.69 |  |
| coach main: chose call to front, better call to back | 10 | 13 | 235.32 |  |
| coach main: chose act, better call to front (BT08/008 #0 Sealed Demon Dragon, Dungaree) | 9 | 9 | 239.83 | act_no BT08/008 0 |
| coach main: chose call to back, better call to back | 8 | 8 | 114.27 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 7 | 7 | 200.7 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 7 | 7 | 141.58 |  |
| coach guard: chose no (more) guard, better intercept | 7 | 7 | 7.66 |  |
| coach guard: chose intercept, better no (more) guard | 5 | 5 | 306.33 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 5 | 5 | 87.79 |  |
| coach ab_use: chose yes, better no (BT06/020 #1 Wyvern Guard, Guld) | 5 | 5 | 29.08 | no BT06/020 1 |
| coach main: chose act, better call to back (BT08/008 #0 Sealed Demon Dragon, Dungaree) | 4 | 4 | 78.78 | act_no BT08/008 0 |
| coach ab_use: chose yes, better no (BT12/004 #0 Demon Conquering Dragon, Dungaree "Unlimited") | 3 | 4 | 63.96 | no BT12/004 0 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 3 | 3 | 39.2 |  |
| coach ride: chose ride, better ride | 3 | 3 | 24.63 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 3 | 3 | 16.94 |  |
| coach main: chose call to front, better end main phase | 2 | 2 | 31.89 |  |
| coach guard: chose intercept, better guard | 2 | 2 | 24.74 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 9.56 |  |
| coach attack: chose end battle, better RG attacks VG unboosted | 2 | 2 | 2.41 |  |
| coach attack: chose RG attacks RG unboosted, better RG attacks VG unboosted | 1 | 1 | 98.19 |  |
| coach attack: chose VG attacks VG unboosted, better end battle | 1 | 1 | 94.38 |  |
| coach attack: chose RG attacks VG boosted, better end battle | 1 | 1 | 93.61 |  |
| coach trigger: chose power to the attacker, better power to a standing unit | 1 | 1 | 58.5 |  |
| coach ab_select: chose pick, better pick (BT06/039 #0 Desert Gunner, Raien) | 1 | 1 | 32.19 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 23.25 |  |
| coach main: chose act, better swap (BT08/008 #0 Sealed Demon Dragon, Dungaree) | 1 | 1 | 16.5 | act_no BT08/008 0 |
| coach attack: chose VG attacks VG boosted, better RG attacks RG boosted | 1 | 1 | 15.57 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 8.34 |  |
| coach main: chose end main phase, better swap | 1 | 1 | 8.21 |  |
| coach ab_cost: chose cost, better cost (BT06/020 #1 Wyvern Guard, Guld) | 1 | 1 | 8.13 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.03 |  |
| coach ab_select: chose pick, better pick (BT12/004 #0 Demon Conquering Dragon, Dungaree "Unlimited") | 1 | 1 | 7.92 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 7.55 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.42 |  |
| coach trigger: chose power to a rested unit, better power to a rested unit | 1 | 1 | 7.36 |  |
| coach main: chose call to back, better call to front | 1 | 1 | 1.06 |  |
