# What the CPU AI learned: 294 Grand Arms, Silhouette (standard) (AI 6294, standard)

30 games reviewed vs greedy (s294), won 12. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 3 | 4 | pick D-BT11/077 0 best |
| 2 | 10 | 2 | 4 |  |
| 3 | 10 | 7 | 4 |  |

## Learned (kept)

- pick D-BT11/077 0 best

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| pick D-BT11/077 0 best | 10 | 60/200 | 83 | 37 | 14 | 3.22 | 2.47 | yes |
| patch guard_enough5 | 9 | 74/200 | 80 | 6 | 0 | 2.45 | 1.0 |  |
| pick D-BT11/082 0 best | 20 | 74/200 | 99 | 65 | 40 | 2.44 | 1.39 |  |
| act_yes DZ-BT06/032 1 | 2 | 83/200 | 84 | 18 | 17 | 0.17 |  |  |
| pick DZ-BT06/020 3 best | 3 | 83/200 | 83 | 0 | 0 | 0.0 |  |  |
| act_no DZ-BT12/008 0 | 4 | 83/200 | 83 | 3 | 3 | 0.0 |  |  |
| patch call_front | 3 | 83/200 | 83 | 0 | 0 | 0.0 |  |  |
| patch boost_vanguard | 3 | 83/200 | 80 | 9 | 12 | -0.65 |  |  |
| patch guard_at4 | 3 | 83/200 | 79 | 4 | 8 | -1.15 |  |  |
| act_no D-BT11/047 1 | 3 | 83/200 | 73 | 14 | 24 | -1.62 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| took nothing from an 'up to' pick: D-BT11/082 #0 Garter, Silhouette | 30 | 30 | 0.0 | pick D-BT11/082 0 best |
| took nothing from an 'up to' pick: DZ-BT06/020 #3 Fire Regalis | 17 | 17 | 0.0 | pick DZ-BT06/020 3 best |
| coach guard: chose guard, better no (more) guard | 13 | 20 | 552.45 | patch guard_enough5 |
| took nothing from an 'up to' pick: D-BT11/077 #0 Caezar, Silhouette | 10 | 10 | 0.0 | pick D-BT11/077 0 best |
| coach guard: chose guard, better guard | 6 | 8 | 253.28 |  |
| coach ab_select: chose stop, better pick (D-BT11/077 #0 Caezar, Silhouette) | 6 | 6 | 120.06 | pick D-BT11/077 0 best |
| coach guard: chose no (more) guard, better guard | 5 | 5 | 95.98 | patch guard_at4 |
| coach main: chose act, better end main phase (DZ-BT12/008 #0 Grand Arms, Silhouette) | 4 | 4 | 126.97 | act_no DZ-BT12/008 0 |
| coach ab_select: chose pick, better stop (DZ-BT12/008 #1 Grand Arms, Silhouette) | 4 | 5 | 40.05 |  |
| coach ride: chose ride, better ride | 4 | 5 | 13.54 |  |
| coach guard: chose guard, better intercept | 3 | 4 | 187.98 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 3 | 3 | 93.56 |  |
| coach main: chose call to front, better call to back | 3 | 4 | 76.36 |  |
| coach main: chose crest_draw, better end main phase | 3 | 3 | 64.59 |  |
| coach main: chose end main phase, better call to front | 3 | 3 | 55.74 | patch call_front |
| coach main: chose end main phase, better call to back | 3 | 3 | 45.17 | patch boost_vanguard |
| coach ab_select: chose pick, better pick (DZ-BT12/008 #1 Grand Arms, Silhouette) | 3 | 3 | 40.66 |  |
| coach main: chose act, better act (D-BT11/047 #1 Machineries Factory) | 3 | 4 | 27.2 | act_no D-BT11/047 1 |
| coach main: chose call to back, better call to back | 3 | 3 | 26.67 |  |
| coach main: chose act, better end main phase (DZ-BT06/032 #1 Wolfuld Genius) | 3 | 3 | 10.61 | act_no DZ-BT06/032 1 |
| coach ab_select: chose pick, better pick (D-BT01/042 #1 Violate Dragon) | 2 | 2 | 133.74 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 3 | 42.11 |  |
| coach main: chose end main phase, better act (DZ-BT06/032 #1 Wolfuld Genius) | 2 | 2 | 24.2 | act_yes DZ-BT06/032 1 |
| coach ab_select: chose pick, better pick (DZ-BT12/008 #2 Grand Arms, Silhouette) | 2 | 2 | 15.98 |  |
| coach main: chose act, better end main phase (DZ-BT06/020 #3 Fire Regalis) | 2 | 2 | 9.72 | act_no DZ-BT06/020 3 |
| coach main: chose act, better act (DZ-BT06/032 #1 Wolfuld Genius) | 2 | 2 | 8.81 | act_no DZ-BT06/032 1 |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 86.44 |  |
| coach main: chose order, better act (DZ-BT06/032 #1 Wolfuld Genius) | 1 | 1 | 40.3 | act_yes DZ-BT06/032 1 |
| coach main: chose swap, better act (DZ-BT06/032 #1 Wolfuld Genius) | 1 | 1 | 31.46 | act_yes DZ-BT06/032 1 |
| coach ab_cost: chose cost, better cost (D-BT12/009 #0 White Jeweled Beast, Synthetica) | 1 | 1 | 24.41 |  |
| coach main: chose call to front, better act (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 23.41 | act_yes D-BT11/047 2 |
| coach ab_circle: chose circle, better circle (D-BT11/077 #0 Caezar, Silhouette) | 1 | 1 | 22.71 |  |
| coach ab_circle: chose circle, better circle (DZ-BT09/030 #1 SuPPLY 9-U) | 1 | 1 | 16.72 |  |
| coach main: chose call to front, better act (DZ-BT06/032 #1 Wolfuld Genius) | 1 | 1 | 16.19 | act_yes DZ-BT06/032 1 |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 15.12 |  |
| coach main: chose act, better call to back (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 14.73 | act_no D-BT11/047 2 |
| coach ab_use: chose yes, better no (DZ-BT12/008 #1 Grand Arms, Silhouette) | 1 | 1 | 10.34 | no DZ-BT12/008 1 |
| coach main: chose call to back, better act (DZ-BT06/020 #3 Fire Regalis) | 1 | 1 | 9.41 | act_yes DZ-BT06/020 3 |
| coach main: chose call to back, better act (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 9.38 | act_yes D-BT11/047 2 |
| coach ab_select: chose pick, better pick (D-BT11/077 #0 Caezar, Silhouette) | 1 | 1 | 8.81 |  |
| coach main: chose act, better crest_draw (DZ-BT06/020 #3 Fire Regalis) | 1 | 1 | 8.59 | act_no DZ-BT06/020 3 |
| coach main: chose act, better act (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 8.49 | act_no D-BT11/047 2 |
| coach ab_option: chose option, better option (DZ-BT12/051 #0 Armed Arms, "StrongLeft") | 1 | 1 | 8.41 |  |
| coach ab_select: chose pick, better pick (DZ-BT12/028 #1 Armed Arms, "StrongRight") | 1 | 1 | 7.9 |  |
| coach main: chose call to front, better call to front | 1 | 1 | 7.86 |  |
| coach main: chose crest_draw, better call to front | 1 | 1 | 7.61 |  |
| coach ab_select: chose pick, better stop (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 5.25 |  |
| coach main: chose act, better end main phase (D-BT11/047 #2 Machineries Factory) | 1 | 1 | 4.04 | act_no D-BT11/047 2 |
| coach attack: chose end battle, better RG attacks VG unboosted | 1 | 2 | 2.35 |  |
| coach main: chose act, better act (DZ-BT12/008 #0 Grand Arms, Silhouette) | 1 | 1 | 1.56 | act_no DZ-BT12/008 0 |
| coach ab_select: chose stop, better pick (DZ-BT06/020 #3 Fire Regalis) | 1 | 1 | 1.52 | pick DZ-BT06/020 3 best |
| coach attack: chose end battle, better RG attacks VG boosted | 1 | 1 | 1.44 |  |
| coach main: chose act, better swap (DZ-BT06/032 #1 Wolfuld Genius) | 1 | 1 | 1.07 | act_no DZ-BT06/032 1 |
| coach main: chose order, better call to back | 1 | 1 | 1.05 |  |
