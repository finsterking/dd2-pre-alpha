# What the CPU AI learned: 133 Demon World Marquis, Amon (vintage) (AI 410, vintage)

40 games reviewed vs greedy (133), won 38. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 10 | 3 |  |
| 2 | 10 | 9 | 4 |  |
| 3 | 10 | 9 | 1 |  |
| 4 | 10 | 10 | 3 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 5 | 163/200 | 164 | 2 | 1 | 0.58 |  |  |
| patch boost_vanguard | 4 | 170/200 | 170 | 9 | 9 | 0.0 |  |  |
| act_no BT03/009 1 | 6 | 170/200 | 169 | 8 | 9 | -0.24 |  |  |
| patch no_reride3 | 5 | 170/200 | 167 | 4 | 7 | -0.9 |  |  |
| patch trigger_hit | 2 | 163/200 | 159 | 6 | 10 | -1.0 |  |  |
| act_no BT03/002 1 | 17 | 168/200 | 149 | 2 | 21 | -3.96 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose call to back, better end main phase | 22 | 48 | 299.32 |  |
| coach main: chose act, better end main phase (BT03/002 #1 Demon World Marquis, Amon) | 17 | 29 | 154.53 | act_no BT03/002 1 |
| coach ride: chose no ride, better ride | 13 | 19 | 309.07 |  |
| coach main: chose call to back, better call to back | 9 | 10 | 165.37 |  |
| coach guard: chose guard, better no (more) guard | 7 | 11 | 47.85 | patch guard_enough5 |
| coach main: chose call to front, better end main phase | 7 | 12 | 25.99 |  |
| coach main: chose act, better end main phase (BT03/009 #1 Edel Rose) | 6 | 6 | 21.55 | act_no BT03/009 1 |
| coach ride: chose ride, better ride | 6 | 6 | 12.61 |  |
| coach ride: chose ride, better no ride | 5 | 5 | 122.13 | patch no_reride3 |
| coach main: chose end main phase, better call to back | 4 | 4 | 59.41 | patch boost_vanguard |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 4 | 4 | 53.71 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 4 | 4 | 19.87 |  |
| coach guard: chose intercept, better no (more) guard | 3 | 4 | 111.69 |  |
| coach ab_cost: chose cost, better cost (BT03/002 #1 Demon World Marquis, Amon) | 3 | 3 | 85.72 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 3 | 3 | 54.91 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 3 | 3 | 47.16 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 3 | 3 | 17.98 |  |
| coach main: chose act, better call to back (BT03/002 #1 Demon World Marquis, Amon) | 2 | 2 | 46.24 | act_no BT03/002 1 |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 38.87 | patch trigger_hit |
| coach main: chose call to front, better call to back | 2 | 2 | 31.53 |  |
| coach guard: chose guard, better guard | 2 | 2 | 17.08 |  |
| coach main: chose swap, better end main phase | 2 | 2 | 2.87 |  |
| coach main: chose act, better act (BT03/002 #1 Demon World Marquis, Amon) | 1 | 1 | 74.17 | act_no BT03/002 1 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 22.98 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 16.2 |  |
| coach ab_use: chose yes, better no (BT03/024 #0 Alluring Succubus) | 1 | 1 | 15.85 | no BT03/024 0 |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 8.17 | patch guard_at4 |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.41 |  |
| coach main: chose act, better call to front (BT03/009 #1 Edel Rose) | 1 | 1 | 7.4 | act_no BT03/009 1 |
| coach main: chose end main phase, better act (BT03/002 #1 Demon World Marquis, Amon) | 1 | 1 | 7.36 | act_yes BT03/002 1 |
| coach attack: chose RG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 7.22 |  |
| coach main: chose end main phase, better act (BT03/001 #1 Stil Vampir) | 1 | 1 | 1.34 | act_yes BT03/001 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 1.29 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 1 | 1 | 1.1 |  |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 1.0 |  |
