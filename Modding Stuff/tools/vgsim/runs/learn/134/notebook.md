# What the CPU AI learned: 134 Evil Armor General, Giraffa (vintage) (AI 510, vintage)

40 games reviewed vs greedy (134), won 32. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 2 |  |
| 2 | 10 | 10 | 0 |  |
| 3 | 10 | 9 | 1 |  |
| 4 | 10 | 7 | 2 | patch guard_enough5 |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 8 | 154/200 | 163 | 9 | 0 | 3.0 | 2.24 | yes |
| patch boost_vanguard | 8 | 154/200 | 159 | 10 | 5 | 1.29 |  |  |
| patch no_reride3 | 2 | 156/200 | 153 | 1 | 4 | -1.34 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose end main phase, better call to back | 11 | 13 | 284.61 | patch boost_vanguard |
| coach guard: chose guard, better no (more) guard | 8 | 12 | 433.5 | patch guard_enough5 |
| coach ride: chose ride, better ride | 8 | 8 | 10.93 |  |
| coach ride: chose no ride, better ride | 7 | 8 | 53.1 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 6 | 6 | 98.58 |  |
| coach main: chose end main phase, better call to front | 4 | 6 | 84.82 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 4 | 4 | 84.5 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 4 | 4 | 18.77 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 3 | 3 | 128.19 |  |
| coach main: chose call to back, better call to back | 3 | 3 | 47.03 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 80.01 |  |
| coach ab_cost: chose cost, better cost (BT04/005 #1 Evil Armor General, Giraffa) | 2 | 2 | 54.28 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 29.79 |  |
| coach ride: chose ride, better no ride | 2 | 2 | 3.49 | patch no_reride3 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 2 | 2 | 2.2 |  |
| coach main: chose call to front, better call to front | 1 | 1 | 43.66 |  |
| coach guard: chose guard, better guard | 1 | 1 | 33.07 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 23.56 |  |
| coach ab_use: chose yes, better no (BT04/005 #1 Evil Armor General, Giraffa) | 1 | 1 | 16.02 | no BT04/005 1 |
| coach ab_use: chose no, better yes (BT04/062 #1 Pupa Mutant, Giraffa) | 1 | 1 | 16.0 | yes BT04/062 1 |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 15.85 |  |
| coach main: chose swap, better call to back | 1 | 1 | 15.21 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 14.66 |  |
| coach main: chose call to front, better call to back | 1 | 1 | 8.93 |  |
| coach ab_use: chose yes, better no (BT04/017 #1 Paralyze Madonna) | 1 | 1 | 1.66 | no BT04/017 1 |
| coach attack: chose VG attacks VG boosted, better VG attacks RG unboosted | 1 | 1 | 1.4 |  |
| coach ab_use: chose no, better yes (BT01/039 #1 Hell Spider) | 1 | 1 | 1.39 | yes BT01/039 1 |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 1.12 |  |
| coach ab_cost: chose cost, better cost (BT04/017 #1 Paralyze Madonna) | 1 | 1 | 1.05 |  |
