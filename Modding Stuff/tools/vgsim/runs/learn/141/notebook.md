# What the CPU AI learned: 141 Covert Demonic Dragon, Mandala Lord (vintage) (AI 1210, vintage)

40 games reviewed vs greedy (141), won 35. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 9 | 1 |  |
| 2 | 10 | 9 | 2 | patch guard_enough5 |
| 3 | 10 | 9 | 1 |  |
| 4 | 10 | 8 | 2 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 5 | 162/200 | 168 | 6 | 0 | 2.45 | 2.12 | yes |
| yes BT05/001 1 | 2 | 158/200 | 159 | 7 | 6 | 0.28 |  |  |
| no BT05/013 1 | 2 | 158/200 | 155 | 4 | 7 | -0.9 |  |  |
| patch trigger_hit | 2 | 158/200 | 151 | 2 | 9 | -2.11 |  |  |
| patch no_reride3 | 2 | 158/200 | 152 | 1 | 7 | -2.12 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose end main phase, better call to front | 8 | 13 | 303.38 |  |
| coach guard: chose guard, better no (more) guard | 8 | 11 | 115.45 |  |
| coach main: chose end main phase, better call to back | 6 | 6 | 145.28 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 4 | 5 | 39.88 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 3 | 3 | 90.68 |  |
| coach main: chose call to back, better call to back | 3 | 3 | 49.29 |  |
| coach main: chose call to front, better call to back | 3 | 3 | 18.08 |  |
| coach ab_use: chose no, better yes (BT05/001 #1 Covert Demonic Dragon, Mandala Lord) | 2 | 2 | 172.38 | yes BT05/001 1 |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 52.25 | patch trigger_hit |
| coach ab_use: chose yes, better no (BT05/013 #1 Stealth Beast, Leaves Mirage) | 2 | 2 | 32.48 | no BT05/013 1 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 2 | 2 | 14.47 |  |
| coach main: chose call to front, better call to front | 2 | 2 | 9.9 |  |
| coach ride: chose ride, better no ride | 2 | 2 | 2.89 | patch no_reride3 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 67.15 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 58.85 |  |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 47.58 |  |
| coach guard: chose guard, better guard | 1 | 1 | 7.93 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 1.64 |  |
| coach ab_use: chose yes, better no (BT05/028 #0 Stealth Dragon, Voidgelga) | 1 | 1 | 1.54 | no BT05/028 0 |
| coach ab_select: chose pick, better stop (BT05/028 #0 Stealth Dragon, Voidgelga) | 1 | 1 | 1.25 |  |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 1.06 | patch guard_at4 |
