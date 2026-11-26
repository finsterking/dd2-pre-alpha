# What the CPU AI learned: 721 Blue Wave Dragon, Tetra-drive Dragon (vintage) (AI 6721, vintage)

30 games reviewed vs greedy (721), won 18. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 2 | patch guard_enough5 |
| 2 | 10 | 5 | 4 | no BT08/092 0 |
| 3 | 10 | 8 | 3 | act_no BT13/096 0 |

## Learned (kept)

- patch guard_enough5
- no BT08/092 0
- act_no BT13/096 0

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| no BT08/092 0 | 2 | 116/200 | 132 | 22 | 6 | 3.02 | 2.13 | yes |
| act_no BT13/096 0 | 4 | 132/200 | 143 | 14 | 3 | 2.67 | 2.32 | yes |
| patch guard_enough5 | 2 | 107/200 | 116 | 13 | 4 | 2.18 | 2.0 | yes |
| no BT13/039 0 | 4 | 135/200 | 139 | 7 | 3 | 1.26 |  |  |
| patch call_front | 3 | 143/200 | 143 | 0 | 0 | 0.0 |  |  |
| patch boost_vanguard | 3 | 116/200 | 114 | 16 | 18 | -0.34 |  |  |
| patch no_reride3 | 4 | 116/200 | 108 | 15 | 23 | -1.3 |  |  |
| act_no BT13/008 1 | 2 | 132/200 | 127 | 4 | 9 | -1.39 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ab_select: chose pick, better pick (BT13/096 #0 Swimming Patrol Seal Soldier) | 6 | 11 | 176.78 |  |
| coach ride: chose ride, better no ride | 6 | 7 | 17.17 | patch no_reride3 |
| coach ab_use: chose yes, better no (BT13/039 #0 Wheel Assault) | 4 | 5 | 162.7 | no BT13/039 0 |
| coach main: chose act, better call to back (BT13/096 #0 Swimming Patrol Seal Soldier) | 4 | 9 | 87.45 | act_no BT13/096 0 |
| coach main: chose end main phase, better call to back | 4 | 4 | 33.26 | patch boost_vanguard |
| coach main: chose end main phase, better call to front | 3 | 4 | 133.69 | patch call_front |
| coach main: chose call to back, better call to back | 3 | 3 | 94.56 |  |
| coach guard: chose guard, better guard | 3 | 3 | 71.87 |  |
| coach guard: chose guard, better no (more) guard | 3 | 5 | 46.45 |  |
| coach main: chose act, better call to front (BT13/096 #0 Swimming Patrol Seal Soldier) | 3 | 3 | 41.14 | act_no BT13/096 0 |
| coach ab_use: chose yes, better no (BT08/092 #0 Reliable Strategic Commander) | 2 | 2 | 206.18 | no BT08/092 0 |
| coach main: chose act, better call to back (BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon) | 2 | 3 | 70.4 | act_no BT13/008 1 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 2 | 2 | 54.44 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 47.55 |  |
| coach main: chose act, better end main phase (BT13/096 #0 Swimming Patrol Seal Soldier) | 2 | 2 | 25.43 | act_no BT13/096 0 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 2 | 2 | 23.98 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 23.61 |  |
| coach ab_select: chose pick, better pick (BT13/039 #0 Wheel Assault) | 2 | 2 | 9.62 |  |
| coach main: chose call to front, better call to front | 1 | 1 | 55.81 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 32.15 |  |
| coach ab_use: chose yes, better no (BT09/059 #0 Light Signals Penguin Soldier) | 1 | 1 | 23.91 | no BT09/059 0 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 15.73 |  |
| coach main: chose act, better call to front (BT13/008 #1 Blue Wave Dragon, Tetra-drive Dragon) | 1 | 1 | 15.65 | act_no BT13/008 1 |
| coach main: chose call to front, better call to back | 1 | 1 | 8.73 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.69 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 1.45 |  |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 1.34 | patch guard_at4 |
| coach ab_use: chose yes, better no (BT11/020 #1 Emerald Shield, Paschal) | 1 | 1 | 1.05 | no BT11/020 1 |
