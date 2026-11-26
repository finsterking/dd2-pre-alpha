# What the CPU AI learned: 132 King of Demonic Seas, Basskirk (vintage) (AI 310, vintage)

40 games reviewed vs greedy (132), won 26. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 4 | act_no BT01/078 1 |
| 2 | 10 | 5 | 1 |  |
| 3 | 10 | 8 | 0 |  |
| 4 | 10 | 7 | 2 |  |

## Learned (kept)

- act_no BT01/078 1

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| act_no BT02/055 0 | 2 | 138/200 | 147 | 11 | 2 | 2.5 | 1.0 |  |
| act_no BT01/078 1 | 3 | 118/200 | 138 | 46 | 26 | 2.36 | 4.3 | yes |
| patch guard_enough5 | 9 | 138/200 | 143 | 6 | 1 | 1.89 |  |  |
| patch trigger_hit | 2 | 138/200 | 138 | 0 | 0 | 0.0 |  |  |
| no BT02/003 0 | 2 | 138/200 | 130 | 15 | 23 | -1.3 |  |  |
| act_yes BT01/078 1 | 3 | 138/200 | 117 | 27 | 48 | -2.42 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 9 | 9 | 319.95 | patch guard_enough5 |
| coach guard: chose guard, better guard | 6 | 6 | 128.34 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 5 | 6 | 125.74 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 5 | 5 | 109.72 |  |
| coach main: chose call to back, better call to back | 5 | 5 | 12.71 |  |
| coach main: chose end main phase, better call to back | 4 | 4 | 85.7 |  |
| coach main: chose end main phase, better act (BT01/078 #1 Guiding Zombie) | 3 | 3 | 52.57 | act_yes BT01/078 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 3 | 3 | 32.96 |  |
| coach ab_use: chose yes, better no (BT02/003 #0 Ruin Shade) | 3 | 3 | 31.77 | no BT02/003 0 |
| coach main: chose act, better end main phase (BT01/078 #1 Guiding Zombie) | 3 | 3 | 3.64 | act_no BT01/078 1 |
| coach guard: chose no (more) guard, better intercept | 3 | 3 | 3.53 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 47.72 | patch trigger_hit |
| coach guard: chose guard, better intercept | 2 | 2 | 18.02 |  |
| coach main: chose act, better end main phase (BT02/055 #0 Rough Seas Banshee) | 2 | 2 | 17.84 | act_no BT02/055 0 |
| coach ab_cost: chose cost, better cost (BT02/014 #1 Gust Jinn) | 2 | 2 | 2.72 |  |
| coach ride: chose no ride, better ride | 1 | 1 | 133.18 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 46.55 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 22.83 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 17.0 |  |
| coach main: chose act, better end main phase (BT02/011 #1 King of Demonic Seas, Basskirk) | 1 | 1 | 16.41 | act_no BT02/011 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 15.18 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 14.59 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 8.33 |  |
| coach ride: chose ride, better no ride | 1 | 1 | 8.22 | patch no_reride3 |
| coach ab_use: chose yes, better no (BT02/014 #1 Gust Jinn) | 1 | 1 | 2.68 | no BT02/014 1 |
| coach ab_circle: chose circle, better circle (BT02/011 #1 King of Demonic Seas, Basskirk) | 1 | 1 | 1.44 |  |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 1.37 | patch guard_at4 |
| coach ab_circle: chose circle, better circle (BT01/078 #0 Guiding Zombie) | 1 | 1 | 1.14 |  |
| coach main: chose call to front, better act (BT02/050 #0 Samurai Spirit) | 1 | 1 | 1.12 | act_yes BT02/050 0 |
