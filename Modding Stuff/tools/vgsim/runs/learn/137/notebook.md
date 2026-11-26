# What the CPU AI learned: 137 Enigman Storm (vintage) (AI 810, vintage)

40 games reviewed vs greedy (137), won 25. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 1 |  |
| 2 | 10 | 7 | 1 |  |
| 3 | 10 | 7 | 1 |  |
| 4 | 10 | 5 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 7 | 138/200 | 142 | 6 | 2 | 1.41 |  |  |
| patch trigger_hit | 2 | 125/200 | 125 | 0 | 0 | 0.0 |  |  |
| act_yes BT04/029 0 | 2 | 125/200 | 79 | 5 | 51 | -6.15 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 13 | 14 | 462.83 | patch guard_enough5 |
| coach main: chose end main phase, better call to front | 6 | 9 | 127.58 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 5 | 5 | 112.32 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 5 | 6 | 47.0 |  |
| coach main: chose end main phase, better call to back | 4 | 4 | 56.95 |  |
| coach ab_cost: chose cost, better cost (BT04/014 #1 Diamond Ace) | 3 | 3 | 89.16 |  |
| coach main: chose call to front, better call to back | 3 | 3 | 27.99 |  |
| coach main: chose end main phase, better act (BT04/029 #0 Cosmo Roar) | 2 | 2 | 71.39 | act_yes BT04/029 0 |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 45.72 | patch trigger_hit |
| coach ab_select: chose pick, better pick (BT04/013 #0 Cosmo Beak) | 2 | 2 | 22.98 |  |
| coach guard: chose intercept, better no (more) guard | 2 | 2 | 10.84 |  |
| coach main: chose call to front, better call to front | 2 | 2 | 2.45 |  |
| coach guard: chose no (more) guard, better intercept | 2 | 2 | 2.1 |  |
| coach ride: chose ride, better no ride | 1 | 1 | 49.92 | patch no_reride3 |
| coach main: chose call to back, better call to front | 1 | 1 | 32.12 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 30.19 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 15.8 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG boosted | 1 | 1 | 6.77 |  |
| coach main: chose act, better call to back (BT05/075 #0 Guide Dolphin) | 1 | 1 | 1.04 | act_no BT05/075 0 |
