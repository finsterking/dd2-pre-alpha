# What the CPU AI learned: 290 Star-vader, Chaos Breaker Dragon (vintage) (AI 6290, vintage)

120 games reviewed vs greedy (290), won 86. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 2 |  |
| 2 | 10 | 5 | 1 |  |
| 3 | 10 | 9 | 2 |  |
| 4 | 10 | 10 | 0 |  |
| 5 | 10 | 6 | 0 |  |
| 6 | 10 | 8 | 1 |  |
| 7 | 10 | 7 | 2 |  |
| 8 | 10 | 7 | 2 |  |
| 9 | 10 | 9 | 0 |  |
| 10 | 10 | 7 | 1 |  |
| 11 | 10 | 6 | 1 |  |
| 12 | 10 | 7 | 0 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch boost_vanguard | 14 | 172/200 | 172 | 5 | 5 | 0.0 |  |  |
| patch call_front | 10 | 154/200 | 154 | 0 | 0 | 0.0 |  |  |
| no BT12/014 1 | 2 | 158/200 | 155 | 5 | 8 | -0.83 |  |  |
| patch guard_at4 | 6 | 154/200 | 151 | 4 | 7 | -0.9 |  |  |
| act_no BT13/007 1 | 4 | 169/200 | 164 | 3 | 8 | -1.51 |  |  |
| act_no BT12/005 1 | 2 | 158/200 | 152 | 0 | 6 | -2.45 |  |  |
| patch no_reride3 | 19 | 172/200 | 135 | 4 | 41 | -5.52 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 28 | 32 | 289.88 | patch no_reride3 |
| coach main: chose end main phase, better call to back | 24 | 29 | 488.88 | patch boost_vanguard |
| coach guard: chose guard, better no (more) guard | 23 | 34 | 389.68 |  |
| coach ride: chose ride, better ride | 16 | 18 | 263.37 |  |
| coach guard: chose intercept, better no (more) guard | 11 | 11 | 401.21 |  |
| coach main: chose end main phase, better call to front | 10 | 10 | 102.71 | patch call_front |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 9 | 9 | 127.85 |  |
| coach main: chose call to front, better call to back | 8 | 10 | 187.9 |  |
| coach main: chose call to back, better call to back | 8 | 8 | 121.13 |  |
| coach guard: chose no (more) guard, better intercept | 8 | 8 | 107.78 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 7 | 8 | 109.94 |  |
| coach guard: chose no (more) guard, better guard | 6 | 6 | 104.35 | patch guard_at4 |
| coach trigger: chose power to a standing unit, better power to the attacker | 6 | 6 | 103.91 |  |
| coach guard: chose guard, better guard | 6 | 6 | 91.1 |  |
| coach main: chose call to front, better call to front | 6 | 6 | 89.05 |  |
| coach main: chose act, better call to back (BT13/007 #1 Star-vader, Chaos Breaker Dragon) | 5 | 5 | 103.96 | act_no BT13/007 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 5 | 5 | 84.76 |  |
| coach ab_cost: chose cost, better cost (BT12/014 #1 Barrier Star-vader, Promethium) | 4 | 4 | 168.94 |  |
| coach ab_use: chose yes, better no (BT12/014 #1 Barrier Star-vader, Promethium) | 3 | 3 | 95.17 | no BT12/014 1 |
| coach main: chose act, better call to back (BT12/005 #1 Star-vader, Nebula Lord Dragon) | 3 | 4 | 79.5 | act_no BT12/005 1 |
| coach main: chose swap, better call to front | 3 | 3 | 56.73 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 3 | 3 | 48.7 |  |
| coach main: chose act, better call to front (BT13/007 #1 Star-vader, Chaos Breaker Dragon) | 3 | 3 | 41.65 | act_no BT13/007 1 |
| coach main: chose call to front, better end main phase | 3 | 3 | 34.78 |  |
| coach main: chose call to back, better call to front | 3 | 3 | 32.78 |  |
| coach ab_select: chose pick, better pick (TD11/001 #0 Star-vader, Infinite Zero Dragon) | 2 | 2 | 39.19 |  |
| coach main: chose act, better call to front (BT12/005 #1 Star-vader, Nebula Lord Dragon) | 2 | 2 | 24.89 | act_no BT12/005 1 |
| coach guard: chose intercept, better guard | 2 | 2 | 15.86 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 2 | 2 | 9.64 |  |
| coach ab_select: chose pick, better pick (BT13/007 #1 Star-vader, Chaos Breaker Dragon) | 1 | 1 | 31.26 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 23.49 |  |
| coach g_assist: chose g_assist, better g_assist | 1 | 1 | 16.85 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 16.56 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 15.82 |  |
| coach main: chose end main phase, better swap | 1 | 1 | 9.75 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 8.22 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 7.91 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 7.59 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.48 |  |
| coach main: chose act, better swap (BT12/005 #1 Star-vader, Nebula Lord Dragon) | 1 | 2 | 2.81 | act_no BT12/005 1 |
| coach main: chose call to front, better act (BT13/007 #1 Star-vader, Chaos Breaker Dragon) | 1 | 1 | 1.38 | act_yes BT13/007 1 |
| coach ab_use: chose yes, better no (BT13/015 #0 Star-vader, Colony Maker) | 1 | 1 | 1.02 | no BT13/015 0 |
