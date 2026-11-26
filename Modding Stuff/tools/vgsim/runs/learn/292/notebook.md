# What the CPU AI learned: 292 Omniscience Regalia, Minerva (vintage) (AI 6292, vintage)

100 games reviewed vs greedy (292), won 67. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 3 |  |
| 2 | 10 | 5 | 0 |  |
| 3 | 10 | 4 | 2 |  |
| 4 | 10 | 8 | 2 |  |
| 5 | 10 | 4 | 1 |  |
| 6 | 10 | 3 | 2 |  |
| 7 | 10 | 10 | 1 |  |
| 8 | 10 | 10 | 0 |  |
| 9 | 10 | 7 | 3 |  |
| 10 | 10 | 9 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch boost_vanguard | 9 | 144/200 | 147 | 11 | 8 | 0.69 |  |  |
| act_yes BT14/074 0 | 2 | 136/200 | 136 | 0 | 0 | 0.0 |  |  |
| no BT14/029 1 | 4 | 150/200 | 150 | 0 | 0 | 0.0 |  |  |
| patch call_front | 12 | 155/200 | 155 | 0 | 0 | 0.0 |  |  |
| no BT14/013 1 | 2 | 163/200 | 161 | 5 | 7 | -0.58 |  |  |
| patch guard_at4 | 7 | 155/200 | 153 | 2 | 4 | -0.82 |  |  |
| no TD13/001 0 | 4 | 150/200 | 143 | 7 | 14 | -1.53 |  |  |
| act_no BT14/074 0 | 2 | 163/200 | 158 | 0 | 5 | -2.24 |  |  |
| no BT10/068 0 | 2 | 163/200 | 149 | 6 | 20 | -2.75 |  |  |
| patch no_reride3 | 11 | 152/200 | 112 | 3 | 43 | -5.9 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 14 | 14 | 387.59 | patch no_reride3 |
| coach main: chose end main phase, better call to back | 13 | 16 | 221.6 | patch boost_vanguard |
| coach ride: chose ride, better ride | 12 | 16 | 395.02 |  |
| coach main: chose end main phase, better call to front | 12 | 12 | 152.31 | patch call_front |
| coach guard: chose no (more) guard, better guard | 9 | 9 | 180.97 | patch guard_at4 |
| coach guard: chose guard, better no (more) guard | 6 | 11 | 249.33 |  |
| coach main: chose call to front, better call to back | 5 | 6 | 133.59 |  |
| coach ab_cost: chose cost, better cost (TD13/001 #0 Regalia of Wisdom, Angelica) | 5 | 5 | 131.79 |  |
| coach main: chose call to back, better call to back | 5 | 5 | 63.53 |  |
| coach ab_use: chose yes, better no (TD13/001 #0 Regalia of Wisdom, Angelica) | 4 | 4 | 279.6 | no TD13/001 0 |
| coach trigger: chose power to a standing unit, better power to the attacker | 4 | 5 | 117.8 |  |
| coach guard: chose guard, better guard | 4 | 5 | 98.97 |  |
| coach ab_use: chose yes, better no (BT14/029 #1 Battle Maiden, Amenohoakari) | 4 | 4 | 61.98 | no BT14/029 1 |
| coach main: chose call to back, better act (BT14/074 #0 Ordain Owl) | 3 | 3 | 140.52 | act_yes BT14/074 0 |
| coach main: chose act, better call to back (BT14/074 #0 Ordain Owl) | 3 | 3 | 136.67 | act_no BT14/074 0 |
| coach main: chose call to front, better act (BT14/074 #0 Ordain Owl) | 3 | 3 | 86.88 | act_yes BT14/074 0 |
| coach ab_use: chose yes, better no (BT10/068 #0 Witch of Cats, Cumin) | 3 | 3 | 80.7 | no BT10/068 0 |
| coach guard: chose intercept, better no (more) guard | 3 | 3 | 58.16 |  |
| coach main: chose swap, better call to back | 3 | 3 | 28.79 |  |
| coach ab_use: chose yes, better no (BT14/013 #1 Shield Goddess, Aegis) | 2 | 2 | 101.92 | no BT14/013 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 89.6 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 2 | 3 | 24.57 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 2 | 2 | 15.82 |  |
| coach guard: chose no (more) guard, better intercept | 2 | 2 | 9.05 |  |
| coach main: chose call to back, better end main phase | 1 | 1 | 107.68 |  |
| coach ab_use: chose yes, better no (BT14/005 #0 Omniscience Regalia, Minerva) | 1 | 1 | 97.69 | no BT14/005 0 |
| coach main: chose call to front, better call to front | 1 | 2 | 24.67 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 22.91 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 15.64 |  |
| coach ab_select: chose pick, better pick (BT14/074 #0 Ordain Owl) | 1 | 1 | 15.15 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 8.04 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 7.92 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 7.19 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 2.24 |  |
