# What the CPU AI learned: 140 Ravenous Dragon, Gigarex (vintage) (AI 1110, vintage)

40 games reviewed vs greedy (140), won 28. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 3 |  |
| 2 | 10 | 7 | 2 | patch guard_enough5 |
| 3 | 10 | 7 | 1 |  |
| 4 | 10 | 8 | 3 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 6 | 156/200 | 162 | 7 | 1 | 2.12 | 2.33 | yes |
| patch boost_vanguard | 3 | 144/200 | 148 | 10 | 6 | 1.0 |  |  |
| patch no_reride3 | 3 | 144/200 | 143 | 5 | 6 | -0.3 |  |  |
| patch trigger_hit | 2 | 148/200 | 144 | 6 | 10 | -1.0 |  |  |
| no BT02/035 1 | 4 | 162/200 | 158 | 4 | 8 | -1.15 |  |  |
| no BT02/034 0 | 2 | 148/200 | 135 | 5 | 18 | -2.71 |  |  |
| act_yes BT02/069 0 | 2 | 148/200 | 133 | 5 | 20 | -3.0 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose no ride, better ride | 14 | 21 | 396.56 |  |
| coach main: chose end main phase, better call to front | 11 | 13 | 250.96 |  |
| coach guard: chose guard, better no (more) guard | 10 | 14 | 311.58 |  |
| coach main: chose call to back, better end main phase | 8 | 14 | 135.18 |  |
| coach main: chose call to front, better call to back | 7 | 8 | 63.83 |  |
| coach main: chose call to back, better call to back | 5 | 8 | 183.5 |  |
| coach main: chose call to back, better call to front | 5 | 5 | 80.59 |  |
| coach main: chose call to front, better end main phase | 5 | 5 | 38.45 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 4 | 5 | 123.95 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 4 | 4 | 94.54 |  |
| coach ab_cost: chose cost, better cost (BT03/032 #0 Raging Dragon, Blastsaurus) | 4 | 4 | 50.2 |  |
| coach main: chose end main phase, better call to back | 4 | 4 | 46.27 | patch boost_vanguard |
| coach ab_use: chose yes, better no (BT02/035 #1 Dragon Egg) | 4 | 4 | 28.88 | no BT02/035 1 |
| coach ride: chose ride, better no ride | 4 | 4 | 26.97 | patch no_reride3 |
| coach main: chose call to front, better call to front | 3 | 3 | 6.71 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 3 | 60.82 | patch trigger_hit |
| coach ab_select: chose pick, better stop (BT03/032 #0 Raging Dragon, Blastsaurus) | 2 | 3 | 51.74 |  |
| coach main: chose swap, better call to front | 2 | 2 | 24.89 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 16.61 |  |
| coach ab_use: chose yes, better no (BT02/034 #0 Winged Dragon, Skyptero) | 2 | 2 | 11.43 | no BT02/034 0 |
| coach ride: chose ride, better ride | 2 | 2 | 3.75 |  |
| coach main: chose call to back, better act (BT02/069 #0 Chaos Dragon, Dinochaos) | 2 | 2 | 3.29 | act_yes BT02/069 0 |
| coach ab_cost: chose cost, better cost (BT03/017 #1 Archbird) | 1 | 1 | 79.3 |  |
| coach guard: chose guard, better guard | 1 | 1 | 57.33 |  |
| coach main: chose swap, better call to back | 1 | 1 | 15.25 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 8.26 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.97 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.91 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.7 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 7.61 |  |
| coach ab_circle: chose circle, better circle (BT03/032 #0 Raging Dragon, Blastsaurus) | 1 | 1 | 5.56 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 1.5 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 1.39 |  |
| coach main: chose call to front, better act (BT02/069 #0 Chaos Dragon, Dinochaos) | 1 | 1 | 1.07 | act_yes BT02/069 0 |
