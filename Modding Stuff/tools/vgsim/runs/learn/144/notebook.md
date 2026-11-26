# What the CPU AI learned: 144 Soul Saver Dragon (vintage) (AI 1612, vintage)

40 games reviewed vs greedy (144), won 29. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 8 | 2 |  |
| 2 | 10 | 6 | 2 |  |
| 3 | 10 | 8 | 3 |  |
| 4 | 10 | 7 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 14 | 140/200 | 147 | 8 | 1 | 2.33 | 0.71 |  |
| patch guard_at4 | 2 | 122/200 | 127 | 7 | 2 | 1.67 |  |  |
| patch boost_vanguard | 7 | 120/200 | 129 | 21 | 12 | 1.57 |  |  |
| patch trigger_hit | 4 | 122/200 | 122 | 0 | 0 | 0.0 |  |  |
| act_no BT01/001 2 | 2 | 122/200 | 110 | 8 | 20 | -2.27 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 14 | 22 | 476.98 | patch guard_enough5 |
| coach main: chose end main phase, better call to back | 7 | 9 | 77.65 | patch boost_vanguard |
| coach ab_cost: chose cost, better cost (BT01/011 #1 Flash Shield, Iseult) | 6 | 6 | 209.13 |  |
| coach ride: chose no ride, better ride | 6 | 6 | 84.96 |  |
| coach main: chose call to front, better call to front | 5 | 6 | 79.18 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 4 | 5 | 56.62 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 4 | 4 | 54.39 | patch trigger_hit |
| coach main: chose end main phase, better call to front | 3 | 3 | 123.63 |  |
| coach main: chose call to front, better call to back | 3 | 3 | 65.72 |  |
| coach main: chose act, better call to back (BT01/001 #2 King of Knights, Alfred) | 3 | 3 | 23.99 | act_no BT01/001 2 |
| coach guard: chose no (more) guard, better guard | 3 | 3 | 17.53 | patch guard_at4 |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 40.41 |  |
| coach ab_circle: chose circle, better circle (BT01/001 #2 King of Knights, Alfred) | 2 | 2 | 32.19 |  |
| coach guard: chose guard, better guard | 2 | 2 | 17.73 |  |
| coach ab_use: chose yes, better no (BT01/011 #1 Flash Shield, Iseult) | 1 | 2 | 40.95 | no BT01/011 1 |
| coach ride: chose ride, better no ride | 1 | 1 | 31.61 | patch no_reride3 |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 16.21 |  |
| coach ab_select: chose pick, better pick (BT01/001 #2 King of Knights, Alfred) | 1 | 1 | 15.2 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.09 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 8.08 |  |
| coach ab_use: chose no, better yes (TD01/011 #0 Knight of Rose, Morgana) | 1 | 1 | 7.96 | yes TD01/011 0 |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 7.79 |  |
| coach main: chose call to front, better end main phase | 1 | 1 | 7.27 |  |
| coach g_assist: chose g_assist, better g_assist | 1 | 1 | 1.07 |  |
