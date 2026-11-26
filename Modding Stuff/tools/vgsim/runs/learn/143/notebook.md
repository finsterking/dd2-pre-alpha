# What the CPU AI learned: 143 Soul Saver Dragon (vintage) (AI 1610, vintage)

40 games reviewed vs greedy (143), won 30. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 8 | 1 |  |
| 2 | 10 | 8 | 1 |  |
| 3 | 10 | 8 | 1 | patch guard_enough5 |
| 4 | 10 | 6 | 1 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 8 | 132/200 | 138 | 7 | 1 | 2.12 | 2.14 | yes |
| patch boost_vanguard | 4 | 138/200 | 132 | 5 | 11 | -1.5 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 10 | 14 | 326.97 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 7 | 7 | 104.62 |  |
| coach main: chose end main phase, better call to front | 6 | 6 | 96.95 |  |
| coach ab_cost: chose cost, better cost (BT01/011 #1 Flash Shield, Iseult) | 4 | 4 | 169.41 |  |
| coach main: chose end main phase, better call to back | 4 | 4 | 65.58 | patch boost_vanguard |
| coach guard: chose intercept, better no (more) guard | 3 | 4 | 74.47 |  |
| coach guard: chose guard, better guard | 2 | 4 | 51.68 |  |
| coach ab_use: chose yes, better no (BT01/011 #1 Flash Shield, Iseult) | 1 | 1 | 70.48 | no BT01/011 1 |
| coach trigger: chose power to a standing unit, better power to the attacker | 1 | 1 | 39.3 | patch trigger_hit |
| coach main: chose swap, better act (BT02/030 #0 Pongal) | 1 | 1 | 24.9 | act_yes BT02/030 0 |
| coach guard: chose guard, better intercept | 1 | 1 | 16.15 |  |
| coach main: chose call to front, better end main phase | 1 | 1 | 15.89 |  |
| coach main: chose call to back, better end main phase | 1 | 1 | 15.76 |  |
| coach ab_select: chose pick, better pick (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 15.24 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 15.12 |  |
| coach ride: chose ride, better no ride | 1 | 2 | 10.67 | patch no_reride3 |
| coach main: chose call to back, better act (BT02/030 #0 Pongal) | 1 | 1 | 8.8 | act_yes BT02/030 0 |
| coach ab_circle: chose circle, better circle (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 8.72 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 8.35 |  |
| coach main: chose act, better end main phase (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 8.3 | act_no BT01/001 2 |
| coach main: chose act, better call to front (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 8.17 | act_no BT01/001 2 |
| coach main: chose act, better call to back (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 7.39 | act_no BT01/001 2 |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 7.37 | patch guard_at4 |
| coach main: chose act, better call to back (BT02/059 #0 Margal) | 1 | 2 | 2.46 | act_no BT02/059 0 |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 1.19 |  |
