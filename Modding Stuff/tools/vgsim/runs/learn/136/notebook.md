# What the CPU AI learned: 136 Golden Beast Tamer (vintage) (AI 710, vintage)

40 games reviewed vs greedy (136), won 29. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 4 |  |
| 2 | 10 | 9 | 1 |  |
| 3 | 10 | 8 | 4 |  |
| 4 | 10 | 7 | 4 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 6 | 143/200 | 144 | 2 | 1 | 0.58 |  |  |
| act_yes EB01/004 1 | 6 | 153/200 | 153 | 0 | 0 | 0.0 |  |  |
| pick BT05/079 0 best | 8 | 143/200 | 143 | 4 | 4 | 0.0 |  |  |
| patch boost_vanguard | 6 | 143/200 | 142 | 15 | 16 | -0.18 |  |  |
| act_yes BT05/080 0 | 2 | 153/200 | 152 | 3 | 4 | -0.38 |  |  |
| act_no BT05/080 0 | 3 | 153/200 | 152 | 1 | 2 | -0.58 |  |  |
| patch guard_at4 | 2 | 153/200 | 151 | 2 | 4 | -0.82 |  |  |
| patch no_reride3 | 18 | 143/200 | 119 | 12 | 36 | -3.46 |  |  |
| act_no EB01/004 1 | 2 | 153/200 | 93 | 2 | 62 | -7.5 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 22 | 26 | 414.49 | patch no_reride3 |
| coach main: chose call to back, better act (EB01/004 #1 Golden Beast Tamer) | 22 | 31 | 375.72 | act_yes EB01/004 1 |
| coach main: chose call to front, better act (EB01/004 #1 Golden Beast Tamer) | 18 | 20 | 64.72 | act_yes EB01/004 1 |
| coach ride: chose ride, better ride | 17 | 20 | 102.57 |  |
| took nothing from an 'up to' pick: BT05/079 #0 Madcap Marionette | 10 | 10 | 0.0 | pick BT05/079 0 best |
| coach guard: chose guard, better no (more) guard | 8 | 8 | 331.08 | patch guard_enough5 |
| coach main: chose end main phase, better call to back | 6 | 6 | 119.08 | patch boost_vanguard |
| coach main: chose end main phase, better call to front | 5 | 5 | 88.63 |  |
| coach guard: chose no (more) guard, better intercept | 5 | 5 | 5.65 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 4 | 4 | 190.97 |  |
| coach main: chose act, better act (BT05/080 #0 Skyhigh Walker) | 3 | 3 | 57.35 | act_no BT05/080 0 |
| coach guard: chose no (more) guard, better guard | 2 | 2 | 131.34 | patch guard_at4 |
| coach guard: chose guard, better guard | 2 | 2 | 50.83 |  |
| coach main: chose act, better end main phase (EB01/004 #1 Golden Beast Tamer) | 2 | 2 | 48.36 | act_no EB01/004 1 |
| coach main: chose call to front, better call to back | 2 | 3 | 40.93 |  |
| coach main: chose end main phase, better act (BT05/080 #0 Skyhigh Walker) | 2 | 2 | 22.28 | act_yes BT05/080 0 |
| coach ab_cost: chose cost, better cost (EB01/004 #1 Golden Beast Tamer) | 2 | 2 | 9.78 |  |
| coach ab_option: chose option, better option (BT03/013 #0 Dusk Illusionist, Robert) | 2 | 2 | 2.42 |  |
| coach ab_cost: chose cost, better cost (BT03/016 #1 Hades Hypnotist) | 1 | 1 | 96.24 |  |
| coach ab_use: chose yes, better no (BT03/016 #1 Hades Hypnotist) | 1 | 1 | 81.14 | no BT03/016 1 |
| coach main: chose call to back, better end main phase | 1 | 1 | 41.85 |  |
| coach ab_use: chose no, better yes (BT03/003 #0 Nightmare Doll, Alice) | 1 | 1 | 38.8 | yes BT03/003 0 |
| coach ab_select: chose pick, better stop (BT05/079 #0 Madcap Marionette) | 1 | 1 | 22.84 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 15.37 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 8.9 |  |
| coach main: chose call to back, better call to back | 1 | 1 | 8.48 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 7.9 |  |
| coach main: chose act, better call to back (EB01/004 #1 Golden Beast Tamer) | 1 | 1 | 6.67 | act_no EB01/004 1 |
| coach g_assist: chose g_assist, better pass | 1 | 1 | 1.08 |  |
| coach main: chose act, better call to back (BT05/080 #0 Skyhigh Walker) | 1 | 1 | 1.04 | act_no BT05/080 0 |
| coach ab_use: chose yes, better no (BT03/054 #0 Rainbow Magician) | 1 | 1 | 1.04 | no BT03/054 0 |
