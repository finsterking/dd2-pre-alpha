# What the CPU AI learned: 249 Holy-angel of Blessings, Alestiel (standard) (AI 6249, standard)

30 games reviewed vs greedy (s249), won 10. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 1 | 4 | pick D-SS05/FFR07 3 best |
| 2 | 10 | 4 | 4 |  |
| 3 | 10 | 5 | 3 |  |

## Learned (kept)

- pick D-SS05/FFR07 3 best

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| pick D-SS05/FFR07 3 best | 6 | 56/200 | 79 | 29 | 6 | 3.89 | 3.89 | yes |
| act_no D-SS05/FFR07 2 | 2 | 79/200 | 90 | 23 | 12 | 1.86 |  |  |
| patch boost_vanguard | 4 | 79/200 | 86 | 19 | 12 | 1.26 |  |  |
| patch guard_at4 | 2 | 79/200 | 84 | 11 | 6 | 1.21 |  |  |
| pick D-LBT01/037 0 best | 5 | 79/200 | 81 | 3 | 1 | 1.0 |  |  |
| patch guard_enough5 | 8 | 56/200 | 57 | 3 | 2 | 0.45 |  |  |
| act_yes D-SS05/FFR07 2 | 2 | 79/200 | 79 | 0 | 0 | 0.0 |  |  |
| patch call_front | 2 | 79/200 | 79 | 0 | 0 | 0.0 |  |  |
| no D-SS05/020 0 | 2 | 79/200 | 78 | 8 | 9 | -0.24 |  |  |
| patch no_reride3 | 5 | 79/200 | 76 | 15 | 18 | -0.52 |  |  |
| no D-LTD01/008 1 | 2 | 79/200 | 64 | 2 | 17 | -3.44 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ab_select: chose pick, better pick (D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel) | 17 | 19 | 243.65 |  |
| coach guard: chose guard, better no (more) guard | 13 | 15 | 499.64 | patch guard_enough5 |
| took nothing from an 'up to' pick: D-LBT01/037 #0 Heavenly Recital, Emmael | 8 | 13 | 0.0 | pick D-LBT01/037 0 best |
| coach guard: chose guard, better guard | 7 | 10 | 209.91 |  |
| coach ride: chose ride, better ride | 7 | 8 | 143.73 |  |
| coach ride: chose ride, better no ride | 7 | 9 | 65.72 | patch no_reride3 |
| took nothing from an 'up to' pick: D-SS05/FFR07 #3 Holy-angel of Blessings, Alestiel | 6 | 9 | 0.0 | pick D-SS05/FFR07 3 best |
| coach ab_select: chose stop, better pick (D-SS05/FFR07 #3 Holy-angel of Blessings, Alestiel) | 5 | 8 | 325.89 | pick D-SS05/FFR07 3 best |
| coach main: chose end main phase, better call to back | 4 | 4 | 54.3 | patch boost_vanguard |
| coach main: chose call to front, better call to back | 4 | 4 | 25.28 |  |
| coach guard: chose no (more) guard, better blitz | 3 | 3 | 158.69 |  |
| coach ab_cost: chose cost, better cost (D-LTD01/008 #1 Earnest Wish, Hanael) | 3 | 4 | 80.13 |  |
| coach guard: chose no (more) guard, better guard | 3 | 3 | 79.56 | patch guard_at4 |
| coach main: chose crest_draw, better end main phase | 3 | 3 | 30.74 |  |
| coach main: chose call to front, better act (D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel) | 3 | 3 | 27.59 | act_yes D-SS05/FFR07 2 |
| coach main: chose call to front, better call to front | 3 | 3 | 25.47 |  |
| coach guard: chose guard, better blitz | 3 | 7 | 8.18 |  |
| coach ab_use: chose yes, better no (D-LTD01/008 #1 Earnest Wish, Hanael) | 2 | 2 | 94.77 | no D-LTD01/008 1 |
| coach main: chose call to back, better call to back | 2 | 2 | 56.04 |  |
| coach main: chose end main phase, better call to front | 2 | 2 | 32.01 | patch call_front |
| coach main: chose act, better end main phase (D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel) | 2 | 2 | 24.78 | act_no D-SS05/FFR07 2 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 2 | 2 | 17.1 |  |
| coach ab_use: chose yes, better no (D-SS05/020 #0 Enfolding Fondness, Elyliel) | 2 | 2 | 9.47 | no D-SS05/020 0 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 24.55 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 1 | 1 | 23.79 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 23.24 |  |
| coach ab_select: chose pick, better pick (D-LBT02/SP06 #0 Privilege Potential, Phenael) | 1 | 1 | 17.68 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 16.38 |  |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 16.2 |  |
| coach main: chose call to front, better end main phase | 1 | 1 | 15.81 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 15.57 |  |
| coach main: chose crest_draw, better call to back | 1 | 1 | 7.98 |  |
| coach main: chose act, better crest_draw (D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel) | 1 | 1 | 7.52 | act_no D-SS05/FFR07 2 |
| coach ab_circle: chose circle, better circle (D-SS05/FFR07 #2 Holy-angel of Blessings, Alestiel) | 1 | 1 | 7.45 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 7.35 |  |
| coach ab_use: chose yes, better no (D-LBT03/FFR14 #1 Cooling Heart, Yuika) | 1 | 1 | 1.8 | no D-LBT03/FFR14 1 |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 1.04 |  |
