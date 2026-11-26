# What the CPU AI learned: 135 General Seifried (vintage) (AI 610, vintage)

40 games reviewed vs greedy (135), won 27. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 1 |  |
| 2 | 10 | 4 | 1 | patch guard_enough5 |
| 3 | 10 | 10 | 0 |  |
| 4 | 10 | 7 | 0 |  |

## Learned (kept)

- patch guard_enough5

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 7 | 132/200 | 138 | 7 | 1 | 2.12 | 1.63 | yes |
| patch boost_vanguard | 3 | 132/200 | 132 | 0 | 0 | 0.0 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose end main phase, better call to back | 9 | 10 | 192.14 | patch boost_vanguard |
| coach main: chose call to front, better call to back | 8 | 8 | 138.39 |  |
| coach guard: chose guard, better no (more) guard | 7 | 8 | 269.84 | patch guard_enough5 |
| coach trigger: chose power to a standing unit, better power to the attacker | 4 | 4 | 77.8 |  |
| coach guard: chose intercept, better no (more) guard | 3 | 3 | 105.12 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 3 | 3 | 39.88 |  |
| coach guard: chose guard, better guard | 3 | 3 | 17.23 |  |
| coach main: chose call to front, better end main phase | 3 | 3 | 14.36 |  |
| coach ab_cost: chose cost, better cost (BT02/010 #1 Cheer Girl, Marilyn) | 2 | 2 | 153.21 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 2 | 2 | 79.78 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 2 | 2 | 24.15 |  |
| coach main: chose end main phase, better call to front | 2 | 2 | 23.75 |  |
| coach ab_use: chose yes, better no (BT02/010 #1 Cheer Girl, Marilyn) | 1 | 1 | 72.45 | no BT02/010 1 |
| coach ab_use: chose no, better yes (BT02/001 #1 Sky Diver) | 1 | 1 | 61.88 | yes BT02/001 1 |
| coach attack: chose RG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 46.89 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 31.14 |  |
| coach main: chose end main phase, better swap | 1 | 1 | 24.83 |  |
| coach ab_select: chose pick, better pick (BT02/023 #0 Dudley Dan) | 1 | 1 | 16.75 |  |
| coach ab_use: chose yes, better no (BT01/020 #1 Juggernaut Maximum) | 1 | 1 | 8.54 | no BT01/020 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 7.51 |  |
| coach guard: chose no (more) guard, better guard | 1 | 1 | 7.49 |  |
| coach main: chose swap, better call to front | 1 | 1 | 7.4 |  |
| coach main: chose call to back, better call to back | 1 | 1 | 2.16 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 1.3 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 1.03 |  |
| coach ab_use: chose yes, better no (BT02/001 #1 Sky Diver) | 1 | 1 | 1.02 | no BT02/001 1 |
