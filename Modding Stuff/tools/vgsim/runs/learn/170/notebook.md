# What the CPU AI learned: 170 Illusionary Revenger, Mordred Phantom (vintage) (AI 6170, vintage)

100 games reviewed vs greedy (170), won 68. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 4 |  |
| 2 | 10 | 7 | 3 | patch guard_enough5 |
| 3 | 10 | 9 | 2 |  |
| 4 | 10 | 5 | 2 |  |
| 5 | 10 | 8 | 1 |  |
| 6 | 10 | 5 | 0 |  |
| 7 | 10 | 7 | 1 |  |
| 8 | 10 | 9 | 1 |  |
| 9 | 10 | 5 | 1 |  |
| 10 | 10 | 8 | 1 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 6 | 138/200 | 147 | 11 | 2 | 2.5 | 2.31 | yes |
| patch boost_vanguard | 10 | 161/200 | 168 | 13 | 6 | 1.61 |  |  |
| yes BT12/001 1 | 4 | 158/200 | 158 | 3 | 3 | 0.0 |  |  |
| patch call_front | 20 | 154/200 | 154 | 0 | 0 | 0.0 |  |  |
| act_no BT12/023 1 | 2 | 136/200 | 132 | 12 | 16 | -0.76 |  |  |
| no BT12/001 0 | 2 | 155/200 | 150 | 4 | 9 | -1.39 |  |  |
| no BT12/011 1 | 4 | 172/200 | 162 | 1 | 11 | -2.89 |  |  |
| act_yes BT12/023 1 | 3 | 132/200 | 110 | 14 | 36 | -3.11 |  |  |
| patch no_reride3 | 10 | 161/200 | 144 | 6 | 23 | -3.16 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose no ride, better ride | 30 | 38 | 1043.02 |  |
| coach guard: chose guard, better no (more) guard | 21 | 29 | 580.67 |  |
| coach main: chose end main phase, better call to front | 21 | 23 | 453.25 | patch call_front |
| coach main: chose end main phase, better call to back | 19 | 25 | 542.84 | patch boost_vanguard |
| coach ab_cost: chose cost, better cost (BT12/001 #0 Revenger, Raging Form Dragon) | 15 | 16 | 411.0 |  |
| coach ride: chose ride, better no ride | 13 | 13 | 112.88 | patch no_reride3 |
| coach main: chose call to front, better call to front | 12 | 13 | 321.89 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 10 | 10 | 290.71 |  |
| coach main: chose call to back, better call to back | 9 | 9 | 215.51 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 9 | 9 | 179.63 |  |
| coach ride: chose ride, better ride | 9 | 9 | 65.02 |  |
| coach main: chose call to front, better call to back | 8 | 9 | 118.64 |  |
| coach main: chose call to front, better end main phase | 8 | 8 | 99.59 |  |
| coach ab_use: chose no, better yes (BT12/001 #1 Revenger, Raging Form Dragon) | 7 | 10 | 190.58 | yes BT12/001 1 |
| coach ab_select: chose pick, better pick (TD10/001 #0 Illusionary Revenger, Mordred Phantom) | 7 | 7 | 113.38 |  |
| coach main: chose call to back, better end main phase | 6 | 7 | 37.22 |  |
| coach guard: chose intercept, better no (more) guard | 5 | 5 | 159.68 |  |
| coach ab_circle: chose circle, better circle (TD10/001 #0 Illusionary Revenger, Mordred Phantom) | 5 | 5 | 82.14 |  |
| coach guard: chose guard, better guard | 5 | 5 | 74.77 |  |
| coach main: chose end main phase, better act (BT12/023 #1 Frontline Revenger, Claudas) | 5 | 5 | 26.33 | act_yes BT12/023 1 |
| coach main: chose call to back, better act (BT12/023 #1 Frontline Revenger, Claudas) | 5 | 5 | 25.49 | act_yes BT12/023 1 |
| coach ab_use: chose yes, better no (BT12/011 #1 Dark Revenger, Mac Lir) | 4 | 4 | 138.68 | no BT12/011 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 4 | 4 | 78.66 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 4 | 5 | 48.33 |  |
| coach main: chose call to front, better act (BT12/023 #1 Frontline Revenger, Claudas) | 4 | 4 | 4.93 | act_yes BT12/023 1 |
| coach ab_use: chose yes, better no (BT12/001 #0 Revenger, Raging Form Dragon) | 3 | 3 | 134.0 | no BT12/001 0 |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 3 | 4 | 94.64 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 3 | 3 | 62.78 |  |
| coach ab_circle: chose circle, better circle (BT12/023 #1 Frontline Revenger, Claudas) | 3 | 3 | 24.89 |  |
| coach guard: chose no (more) guard, better guard | 3 | 3 | 12.07 |  |
| coach main: chose act, better call to back (BT12/023 #1 Frontline Revenger, Claudas) | 3 | 3 | 11.45 | act_no BT12/023 1 |
| coach main: chose swap, better call to back | 2 | 3 | 148.98 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 38.99 |  |
| coach main: chose act, better end main phase (BT12/023 #1 Frontline Revenger, Claudas) | 2 | 2 | 31.36 | act_no BT12/023 1 |
| coach ab_select: chose pick, better stop (BT12/023 #1 Frontline Revenger, Claudas) | 2 | 2 | 29.27 |  |
| coach guard: chose no (more) guard, better intercept | 2 | 2 | 15.88 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 2 | 2 | 15.84 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 2 | 2 | 15.62 |  |
| coach main: chose call to back, better call to front | 2 | 2 | 11.37 |  |
| coach attack: chose RG attacks RG unboosted, better RG attacks VG unboosted | 1 | 1 | 95.59 |  |
| coach main: chose swap, better call to front | 1 | 1 | 50.37 |  |
| coach ab_cost: chose cost, better cost (BT12/011 #1 Dark Revenger, Mac Lir) | 1 | 1 | 40.42 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 16.55 |  |
| coach main: chose swap, better end main phase | 1 | 1 | 15.43 |  |
| coach ab_use: chose no, better yes (BT12/010 #0 Dark Cloak Revenger, Tartu) | 1 | 1 | 8.67 | yes BT12/010 0 |
| coach guard: chose intercept, better guard | 1 | 1 | 8.52 |  |
| coach ab_circle: chose circle, better circle (BT12/010 #0 Dark Cloak Revenger, Tartu) | 1 | 1 | 7.65 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks RG unboosted | 1 | 1 | 7.33 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 7.15 |  |
| coach ab_use: chose yes, better no (TD10/001 #0 Illusionary Revenger, Mordred Phantom) | 1 | 1 | 5.89 | no TD10/001 0 |
| coach guard: chose guard, better intercept | 1 | 1 | 1.48 |  |
| coach g_assist: chose g_assist, better g_assist | 1 | 1 | 1.31 |  |
| coach main: chose act, better call to front (BT12/023 #1 Frontline Revenger, Claudas) | 1 | 1 | 1.27 | act_no BT12/023 1 |
| coach attack: chose end battle, better RG attacks VG unboosted | 1 | 1 | 1.17 |  |
