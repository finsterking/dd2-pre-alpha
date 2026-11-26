# What the CPU AI learned: 139 Maiden of Trailing Rose (vintage) (AI 1010, vintage)

40 games reviewed vs greedy (139), won 30. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 1 | patch guard_enough5 |
| 2 | 10 | 8 | 1 |  |
| 3 | 10 | 7 | 1 |  |
| 4 | 10 | 9 | 0 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 4 | 129/200 | 138 | 9 | 0 | 3.0 | 1.89 | yes |
| patch boost_vanguard | 3 | 138/200 | 138 | 8 | 8 | 0.0 |  |  |
| patch no_reride3 | 2 | 138/200 | 135 | 3 | 6 | -1.0 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ab_circle: chose circle, better circle (BT05/009 #1 Maiden of Trailing Rose) | 11 | 13 | 313.73 |  |
| coach main: chose end main phase, better call to front | 8 | 11 | 269.42 |  |
| coach guard: chose guard, better no (more) guard | 7 | 9 | 203.33 |  |
| coach main: chose end main phase, better call to back | 5 | 6 | 149.96 | patch boost_vanguard |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 5 | 5 | 76.79 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 4 | 4 | 70.42 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 4 | 4 | 36.38 |  |
| coach guard: chose guard, better guard | 3 | 5 | 229.47 |  |
| coach ab_select: chose pick, better pick (BT05/009 #1 Maiden of Trailing Rose) | 3 | 5 | 221.28 |  |
| coach ride: chose ride, better no ride | 3 | 3 | 11.12 | patch no_reride3 |
| coach ab_cost: chose cost, better cost (BT05/011 #1 Maiden of Blossom Rain) | 2 | 2 | 143.33 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 2 | 2 | 30.03 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 2 | 2 | 25.01 |  |
| coach ride: chose no ride, better ride | 2 | 2 | 21.37 |  |
| coach main: chose swap, better call to back | 2 | 2 | 17.45 |  |
| coach attack: chose RG attacks RG unboosted, better RG attacks VG boosted | 1 | 1 | 46.63 |  |
| coach ab_use: chose yes, better no (BT05/009 #1 Maiden of Trailing Rose) | 1 | 1 | 46.35 | no BT05/009 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 6.83 |  |
| coach ab_use: chose no, better yes (BT05/009 #1 Maiden of Trailing Rose) | 1 | 1 | 6.82 | yes BT05/009 1 |
| coach main: chose call to back, better end main phase | 1 | 1 | 1.23 |  |
| coach ab_use: chose yes, better no (BT05/011 #1 Maiden of Blossom Rain) | 1 | 1 | 1.05 | no BT05/011 1 |
| took nothing from an 'up to' pick: BT05/022 #0 Knight of Harvest, Gene | 1 | 1 | 0.0 | pick BT05/022 0 best |
