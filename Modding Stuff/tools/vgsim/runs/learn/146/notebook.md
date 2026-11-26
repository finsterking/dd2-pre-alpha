# What the CPU AI learned: 146 Phantom Blaster Overlord (vintage) (AI 1810, vintage)

40 games reviewed vs greedy (146), won 31. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 5 | 1 |  |
| 2 | 10 | 9 | 1 |  |
| 3 | 10 | 9 | 1 |  |
| 4 | 10 | 8 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_at4 | 2 | 156/200 | 156 | 3 | 3 | 0.0 |  |  |
| patch trigger_hit | 2 | 156/200 | 143 | 1 | 14 | -3.36 |  |  |
| act_yes BT04/001 1 | 2 | 156/200 | 130 | 2 | 28 | -4.75 |  |  |
| patch no_reride3 | 2 | 156/200 | 126 | 0 | 30 | -5.48 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose end main phase, better call to front | 13 | 19 | 340.84 |  |
| coach main: chose end main phase, better call to back | 10 | 16 | 183.38 |  |
| coach guard: chose guard, better no (more) guard | 5 | 8 | 72.51 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 3 | 3 | 46.74 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 3 | 3 | 40.01 | patch trigger_hit |
| coach guard: chose no (more) guard, better guard | 3 | 3 | 33.89 | patch guard_at4 |
| coach ride: chose ride, better no ride | 3 | 3 | 10.85 | patch no_reride3 |
| coach guard: chose guard, better guard | 2 | 2 | 48.18 |  |
| coach main: chose call to back, better call to back | 2 | 2 | 23.72 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 23.21 |  |
| coach main: chose call to back, better act (BT04/001 #1 Phantom Blaster Dragon) | 2 | 2 | 21.34 | act_yes BT04/001 1 |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 2 | 2 | 15.67 |  |
| coach main: chose call to front, better call to front | 2 | 3 | 11.53 |  |
| coach main: chose call to front, better call to back | 1 | 1 | 16.16 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.22 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 7.76 |  |
