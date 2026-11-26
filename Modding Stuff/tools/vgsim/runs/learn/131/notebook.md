# What the CPU AI learned: 131 Asura Kaiser (vintage) (AI 210, vintage)

40 games reviewed vs greedy (131), won 32. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 1 |  |
| 2 | 10 | 8 | 2 |  |
| 3 | 10 | 9 | 2 |  |
| 4 | 10 | 8 | 3 | patch guard_enough5 |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 2 | 167/200 | 174 | 8 | 1 | 2.33 | 2.53 | yes |
| patch boost_vanguard | 8 | 162/200 | 161 | 6 | 7 | -0.28 |  |  |
| patch trigger_hit | 2 | 174/200 | 173 | 4 | 5 | -0.33 |  |  |
| yes TD03/002 0 | 2 | 167/200 | 165 | 0 | 2 | -1.41 |  |  |
| patch guard_at4 | 2 | 167/200 | 163 | 2 | 6 | -1.41 |  |  |
| patch no_reride3 | 12 | 162/200 | 157 | 2 | 7 | -1.67 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 12 | 12 | 22.98 | patch no_reride3 |
| coach main: chose end main phase, better call to back | 11 | 16 | 319.44 | patch boost_vanguard |
| coach main: chose call to back, better call to back | 5 | 5 | 110.85 |  |
| coach ab_circle: chose circle, better circle (BT01/032 #0 Battleraizer) | 4 | 4 | 4.19 |  |
| coach trigger: chose power to a rested unit, better power to the attacker | 3 | 4 | 66.07 |  |
| coach ab_select: chose pick, better pick (BT01/008 #1 Asura Kaiser) | 3 | 3 | 61.53 |  |
| coach main: chose call to front, better call to back | 3 | 3 | 33.77 |  |
| coach guard: chose guard, better no (more) guard | 2 | 2 | 175.0 | patch guard_enough5 |
| coach ab_use: chose no, better yes (TD03/002 #0 Death Metal Droid) | 2 | 2 | 76.55 | yes TD03/002 0 |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 57.21 | patch trigger_hit |
| coach trigger: chose power to the attacker, better power to a rested unit | 2 | 2 | 40.6 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 2 | 2 | 39.47 |  |
| coach main: chose call to front, better call to front | 2 | 2 | 24.69 |  |
| coach trigger: chose power to a rested unit, better power to a rested unit | 2 | 2 | 16.83 |  |
| coach guard: chose no (more) guard, better guard | 2 | 2 | 2.18 | patch guard_at4 |
| coach ride: chose ride, better ride | 2 | 2 | 2.16 |  |
| coach main: chose end main phase, better call to front | 1 | 3 | 84.66 |  |
| coach main: chose call to back, better call to front | 1 | 1 | 30.51 |  |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 24.36 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 1 | 1 | 15.37 |  |
| coach guard: chose guard, better guard | 1 | 1 | 8.08 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.57 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 7.56 |  |
| coach trigger: chose power to the attacker, better power to a standing unit | 1 | 2 | 2.61 |  |
| coach ride: chose no ride, better ride | 1 | 1 | 1.55 |  |
| coach ab_cost: chose cost, better cost (BT02/019 #1 Twin Blader) | 1 | 1 | 1.05 |  |
| coach main: chose act, better act (BT01/029 #1 Brutal Jack) | 1 | 1 | 1.01 | act_yes BT01/029 1 |
