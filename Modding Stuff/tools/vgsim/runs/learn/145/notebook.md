# What the CPU AI learned: 145 Dragonic Overlord the End (vintage) (AI 1710, vintage)

40 games reviewed vs greedy (145), won 26. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 4 |  |
| 2 | 10 | 5 | 2 |  |
| 3 | 10 | 8 | 2 |  |
| 4 | 10 | 7 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| yes BT05/005 2 | 6 | 143/200 | 146 | 3 | 0 | 1.73 |  |  |
| patch boost_vanguard | 3 | 141/200 | 141 | 0 | 0 | 0.0 |  |  |
| act_no BT01/004 1 | 3 | 141/200 | 141 | 1 | 1 | 0.0 |  |  |
| patch guard_enough5 | 7 | 143/200 | 142 | 1 | 2 | -0.58 |  |  |
| act_yes BT01/016 1 | 4 | 141/200 | 116 | 21 | 46 | -3.05 |  |  |
| patch no_reride3 | 4 | 143/200 | 113 | 1 | 31 | -5.3 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach attack: chose VG attacks VG boosted, better VG attacks RG unboosted | 19 | 33 | 185.96 |  |
| coach ride: chose ride, better ride | 10 | 10 | 19.89 |  |
| coach ab_use: chose no, better yes (BT05/005 #2 Dragonic Overlord the End) | 7 | 7 | 116.65 | yes BT05/005 2 |
| coach guard: chose guard, better no (more) guard | 7 | 11 | 24.44 | patch guard_enough5 |
| coach main: chose end main phase, better call to front | 6 | 6 | 76.19 |  |
| coach main: chose end main phase, better call to back | 6 | 6 | 71.75 | patch boost_vanguard |
| coach trigger: chose power to a standing unit, better power to a standing unit | 5 | 5 | 139.11 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 5 | 7 | 124.61 |  |
| coach main: chose end main phase, better act (BT01/016 #1 Lizard Soldier, Conroe) | 5 | 5 | 27.83 | act_yes BT01/016 1 |
| coach main: chose act, better act (BT01/004 #1 Dragonic Overlord) | 5 | 5 | 7.62 | act_no BT01/004 1 |
| coach main: chose call to front, better act (BT01/016 #1 Lizard Soldier, Conroe) | 4 | 5 | 29.54 | act_yes BT01/016 1 |
| coach ride: chose ride, better no ride | 4 | 4 | 5.63 | patch no_reride3 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 3 | 4 | 115.75 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 130.69 |  |
| coach attack: chose VG attacks RG boosted, better VG attacks RG unboosted | 2 | 2 | 62.38 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 37.14 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 33.49 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 2 | 2 | 31.93 |  |
| coach ab_cost: chose cost, better cost (BT01/015 #1 Wyvern Guard, Barri) | 1 | 1 | 47.65 |  |
| coach main: chose act, better call to back (BT01/004 #1 Dragonic Overlord) | 1 | 1 | 25.31 | act_no BT01/004 1 |
| coach main: chose swap, better call to front | 1 | 1 | 24.7 |  |
| coach guard: chose guard, better intercept | 1 | 1 | 24.19 |  |
| coach attack: chose VG attacks RG unboosted, better RG attacks VG boosted | 1 | 1 | 22.78 |  |
| coach main: chose end main phase, better act (BT01/004 #1 Dragonic Overlord) | 1 | 1 | 16.08 | act_yes BT01/004 1 |
| coach main: chose act, better end main phase (BT01/049 #0 Dragon Monk, Gojo) | 1 | 1 | 8.36 | act_no BT01/049 0 |
| coach main: chose call to back, better act (BT01/016 #1 Lizard Soldier, Conroe) | 1 | 1 | 8.03 | act_yes BT01/016 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks RG boosted | 1 | 1 | 7.55 |  |
