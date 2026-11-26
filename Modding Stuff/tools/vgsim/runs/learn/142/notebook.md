# What the CPU AI learned: 142 Vortex Dragon (vintage) (AI 1510, vintage)

40 games reviewed vs greedy (142), won 29. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 3 | patch guard_enough5 |
| 2 | 10 | 6 | 2 |  |
| 3 | 10 | 8 | 3 |  |
| 4 | 10 | 8 | 1 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 4 | 120/200 | 130 | 11 | 1 | 2.89 | 3.61 | yes |
| patch boost_vanguard | 7 | 120/200 | 122 | 2 | 0 | 1.41 |  |  |
| patch no_reride3 | 2 | 130/200 | 133 | 7 | 4 | 0.9 |  |  |
| pick BT01/016 1 best | 6 | 120/200 | 120 | 2 | 2 | 0.0 |  |  |
| act_yes BT01/016 1 | 9 | 120/200 | 89 | 22 | 53 | -3.58 |  |  |
| no BT01/015 1 | 3 | 130/200 | 111 | 1 | 20 | -4.15 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 11 | 13 | 117.94 |  |
| coach main: chose end main phase, better call to back | 10 | 13 | 256.29 | patch boost_vanguard |
| coach main: chose end main phase, better act (BT01/016 #1 Lizard Soldier, Conroe) | 10 | 12 | 44.37 | act_yes BT01/016 1 |
| took nothing from an 'up to' pick: BT01/016 #1 Lizard Soldier, Conroe | 6 | 6 | 0.0 | pick BT01/016 1 best |
| coach ab_select: chose stop, better pick (BT01/016 #1 Lizard Soldier, Conroe) | 5 | 5 | 37.38 | pick BT01/016 1 best |
| coach main: chose call to front, better act (BT01/016 #1 Lizard Soldier, Conroe) | 5 | 5 | 5.85 | act_yes BT01/016 1 |
| coach main: chose call to back, better call to back | 4 | 4 | 104.22 |  |
| coach main: chose end main phase, better call to front | 4 | 4 | 54.42 |  |
| coach guard: chose no (more) guard, better guard | 4 | 4 | 26.73 |  |
| coach ab_use: chose yes, better no (BT01/015 #1 Wyvern Guard, Barri) | 4 | 4 | 5.39 | no BT01/015 1 |
| coach guard: chose guard, better guard | 3 | 4 | 127.74 |  |
| coach main: chose call to front, better call to front | 3 | 3 | 72.34 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 3 | 3 | 54.59 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 3 | 3 | 31.4 |  |
| coach guard: chose no (more) guard, better intercept | 3 | 4 | 29.34 |  |
| coach main: chose call to back, better act (BT01/016 #1 Lizard Soldier, Conroe) | 3 | 3 | 17.8 | act_yes BT01/016 1 |
| coach ride: chose ride, better no ride | 3 | 3 | 11.3 | patch no_reride3 |
| coach main: chose call to front, better call to back | 2 | 4 | 147.01 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 30.31 |  |
| coach main: chose call to back, better end main phase | 2 | 2 | 4.29 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 2 | 2 | 2.68 |  |
| coach ride: chose no ride, better ride | 1 | 1 | 70.34 |  |
| coach guard: chose intercept, better guard | 1 | 2 | 68.96 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 55.85 |  |
| coach main: chose swap, better end main phase | 1 | 1 | 41.44 |  |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 16.39 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 15.73 |  |
| coach main: chose act, better call to back (BT01/016 #1 Lizard Soldier, Conroe) | 1 | 1 | 15.56 | act_no BT01/016 1 |
| coach main: chose act, better act (BT01/013 #1 Vortex Dragon) | 1 | 1 | 8.05 | act_no BT01/013 1 |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.91 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.89 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 7.86 |  |
| coach main: chose act, better end main phase (BT02/032 #0 Demonic Dragon Mage, Kimnara) | 1 | 1 | 1.49 | act_no BT02/032 0 |
| coach main: chose act, better end main phase (BT01/016 #1 Lizard Soldier, Conroe) | 1 | 1 | 1.36 | act_no BT01/016 1 |
| coach ab_use: chose no, better yes (TD02/005 #0 Berserk Dragon) | 1 | 1 | 1.12 | yes TD02/005 0 |
| coach ab_cost: chose cost, better cost (BT01/015 #1 Wyvern Guard, Barri) | 1 | 1 | 1.05 |  |
