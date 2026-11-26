# What the CPU AI learned: 130 Majesty Lord Blaster (vintage) (AI 110, vintage)

40 games reviewed vs greedy (130), won 33. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 8 | 2 |  |
| 2 | 10 | 9 | 2 |  |
| 3 | 10 | 8 | 2 |  |
| 4 | 10 | 8 | 0 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch boost_vanguard | 8 | 147/200 | 156 | 12 | 3 | 2.32 | 1.39 |  |
| patch guard_enough5 | 5 | 147/200 | 150 | 4 | 1 | 1.34 |  |  |
| patch trigger_hit | 5 | 152/200 | 154 | 10 | 8 | 0.47 |  |  |
| no BT05/003 0 | 2 | 152/200 | 148 | 12 | 16 | -0.76 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose end main phase, better call to back | 10 | 11 | 182.57 | patch boost_vanguard |
| coach main: chose end main phase, better call to front | 10 | 11 | 75.13 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 8 | 8 | 166.88 | patch trigger_hit |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 7 | 7 | 149.97 |  |
| coach guard: chose guard, better no (more) guard | 7 | 9 | 81.56 | patch guard_enough5 |
| coach main: chose call to front, better call to front | 5 | 5 | 58.38 |  |
| coach main: chose call to back, better call to back | 5 | 5 | 50.27 |  |
| coach main: chose call to back, better call to front | 4 | 4 | 107.78 |  |
| coach ab_circle: chose circle, better circle (BT05/003 #0 Star Call Trumpeter) | 4 | 4 | 70.4 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 3 | 3 | 22.29 |  |
| coach main: chose call to front, better end main phase | 3 | 3 | 12.58 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 47.37 |  |
| coach main: chose call to front, better call to back | 2 | 3 | 44.33 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 2 | 2 | 23.65 |  |
| coach ab_use: chose yes, better no (BT05/003 #0 Star Call Trumpeter) | 2 | 2 | 17.29 | no BT05/003 0 |
| coach guard: chose guard, better guard | 2 | 2 | 16.71 |  |
| coach ride: chose no ride, better ride | 2 | 2 | 15.72 |  |
| coach ab_select: chose pick, better stop (BT05/003 #0 Star Call Trumpeter) | 2 | 2 | 10.13 |  |
| coach main: chose call to back, better end main phase | 2 | 2 | 2.61 |  |
| coach ab_cost: chose cost, better cost (BT01/011 #1 Flash Shield, Iseult) | 1 | 1 | 89.49 |  |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 53.27 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 22.24 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 16.23 |  |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 9.13 | patch guard_at4 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 7.66 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 7.48 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 7.41 |  |
| coach main: chose swap, better call to back | 1 | 1 | 1.44 |  |
