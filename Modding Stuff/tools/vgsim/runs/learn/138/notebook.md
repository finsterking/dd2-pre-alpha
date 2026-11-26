# What the CPU AI learned: 138 Top Idol, Pacifica (vintage) (AI 910, vintage)

40 games reviewed vs greedy (138), won 27. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 2 |  |
| 2 | 10 | 5 | 3 |  |
| 3 | 10 | 10 | 2 |  |
| 4 | 10 | 5 | 0 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 4 | 145/200 | 147 | 2 | 0 | 1.41 |  |  |
| patch boost_vanguard | 4 | 145/200 | 145 | 11 | 11 | 0.0 |  |  |
| patch trigger_hit | 2 | 132/200 | 132 | 0 | 0 | 0.0 |  |  |
| patch guard_at4 | 4 | 145/200 | 141 | 1 | 5 | -1.63 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach guard: chose guard, better no (more) guard | 7 | 10 | 294.41 | patch guard_enough5 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 7 | 7 | 95.81 |  |
| coach main: chose end main phase, better call to back | 7 | 7 | 80.83 | patch boost_vanguard |
| coach guard: chose guard, better guard | 6 | 6 | 50.99 |  |
| coach ride: chose no ride, better ride | 5 | 6 | 80.46 |  |
| coach main: chose end main phase, better call to front | 5 | 5 | 68.35 |  |
| coach main: chose call to back, better call to back | 5 | 5 | 27.58 |  |
| coach guard: chose no (more) guard, better guard | 4 | 4 | 45.46 | patch guard_at4 |
| coach trigger: chose power to a standing unit, better power to the attacker | 4 | 4 | 38.69 | patch trigger_hit |
| coach ride: chose ride, better ride | 4 | 5 | 6.74 |  |
| coach guard: chose intercept, better no (more) guard | 3 | 3 | 154.14 |  |
| coach main: chose call to front, better call to front | 2 | 2 | 48.34 |  |
| coach ab_select: chose pick, better pick (EB02/001 #1 Top Idol, Pacifica) | 2 | 2 | 18.05 |  |
| coach ab_cost: chose cost, better cost (EB02/007 #1 Mermaid Idol, Elly) | 1 | 1 | 89.04 |  |
| coach ab_use: chose yes, better no (EB02/007 #1 Mermaid Idol, Elly) | 1 | 1 | 80.31 | no EB02/007 1 |
| coach ab_use: chose no, better yes (EB02/002 #1 Top Idol, Riviere) | 1 | 1 | 38.21 | yes EB02/002 1 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 24.24 |  |
| coach ab_circle: chose circle, better circle (EB02/001 #2 Top Idol, Pacifica) | 1 | 1 | 24.19 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 17.39 |  |
| coach ride: chose ride, better no ride | 1 | 1 | 7.07 | patch no_reride3 |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 1.14 |  |
