# What the CPU AI learned: 30 Future Knight, Llew (vintage) (AI 97, vintage)

40 games reviewed vs greedy (30), won 31. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 8 | 2 |  |
| 2 | 10 | 7 | 2 |  |
| 3 | 10 | 8 | 0 |  |
| 4 | 10 | 8 | 2 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 8 | 161/200 | 167 | 8 | 2 | 1.9 |  |  |
| act_no BT01/043 0 | 2 | 145/200 | 150 | 11 | 6 | 1.21 |  |  |
| patch boost_vanguard | 11 | 161/200 | 163 | 11 | 9 | 0.45 |  |  |
| no BT01/011 1 | 2 | 145/200 | 144 | 5 | 6 | -0.3 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 11 | 14 | 475.11 | patch guard_enough5 |
| coach main: chose end main phase, better call to back | 11 | 15 | 159.76 | patch boost_vanguard |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 9 | 9 | 192.88 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 5 | 5 | 82.01 |  |
| coach main: chose end main phase, better call to front | 4 | 4 | 86.82 |  |
| coach ab_use: chose yes, better no (BT01/011 #1 Flash Shield, Iseult) | 2 | 2 | 135.24 | no BT01/011 1 |
| coach main: chose act, better end main phase (BT01/043 #0 Lake Maiden, Lien) | 2 | 4 | 62.11 | act_no BT01/043 0 |
| coach ride: chose no ride, better ride | 2 | 2 | 37.86 |  |
| coach main: chose call to front, better call to back | 2 | 2 | 25.87 |  |
| coach ab_select: chose pick, better pick (BT01/001 #2 King of Knights, Alfred) | 2 | 2 | 8.71 |  |
| coach guard: chose guard, better guard | 2 | 2 | 2.1 |  |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 38.29 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 1 | 1 | 32.44 | patch trigger_hit |
| coach main: chose call to front, better call to front | 1 | 1 | 23.82 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 23.57 |  |
| coach main: chose act, better end main phase (BT01/010 #1 Solitary Knight, Gancelot) | 1 | 1 | 22.18 | act_no BT01/010 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 15.04 |  |
| coach main: chose act, better act (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 10.18 | act_no BT01/001 2 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 8.38 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 8.04 |  |
| coach main: chose call to back, better call to back | 1 | 1 | 7.96 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 7.83 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.4 |  |
| coach ab_circle: chose circle, better circle (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 1.17 |  |
| coach main: chose act, better call to back (BT01/010 #1 Solitary Knight, Gancelot) | 1 | 1 | 1.1 | act_no BT01/010 1 |
| coach g_assist: chose g_assist, better pass | 1 | 1 | 1.1 |  |
