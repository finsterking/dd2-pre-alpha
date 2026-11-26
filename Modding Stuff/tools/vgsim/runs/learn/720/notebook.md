# What the CPU AI learned: 720 Blue Storm Dragon, Maelstrom (vintage) (AI 6720, vintage)

30 games reviewed vs greedy (720), won 20. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 3 | 4 | patch guard_enough5, patch no_reride3 |
| 2 | 10 | 8 | 3 | pick BT08/093 1 best |
| 3 | 10 | 9 | 1 |  |

## Learned (kept)

- patch guard_enough5
- patch no_reride3
- pick BT08/093 1 best

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch no_reride3 | 3 | 132/200 | 152 | 28 | 8 | 3.33 | 4.16 | yes |
| patch guard_enough5 | 4 | 117/200 | 132 | 18 | 3 | 3.27 | 4.12 | yes |
| pick BT08/093 1 best | 10 | 146/200 | 156 | 14 | 4 | 2.36 | 2.52 | yes |
| patch call_front | 4 | 164/200 | 164 | 0 | 0 | 0.0 |  |  |
| patch boost_vanguard | 2 | 164/200 | 163 | 7 | 8 | -0.26 |  |  |
| no BT08/019 1 | 2 | 152/200 | 147 | 3 | 8 | -1.51 |  |  |
| act_no TD07/009 0 | 2 | 164/200 | 161 | 0 | 3 | -1.73 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| took nothing from an 'up to' pick: BT08/093 #1 Officer Cadet, Erikk | 10 | 10 | 0.0 | pick BT08/093 1 best |
| coach guard: chose guard, better no (more) guard | 7 | 10 | 308.79 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 4 | 4 | 210.97 |  |
| coach main: chose end main phase, better call to front | 4 | 5 | 94.31 | patch call_front |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 3 | 3 | 76.41 |  |
| coach main: chose act, better call to front (TD07/009 #0 Tear Knight, Cyprus) | 3 | 3 | 69.81 | act_no TD07/009 0 |
| coach ride: chose ride, better no ride | 3 | 5 | 22.17 | patch no_reride3 |
| coach ab_use: chose yes, better no (BT08/019 #1 Emerald Shield, Paschal) | 2 | 2 | 172.47 | no BT08/019 1 |
| coach main: chose end main phase, better call to back | 2 | 2 | 47.05 | patch boost_vanguard |
| coach guard: chose guard, better guard | 1 | 2 | 167.61 |  |
| coach ab_cost: chose cost, better cost (BT08/019 #1 Emerald Shield, Paschal) | 1 | 1 | 87.74 |  |
| coach ab_select: chose pick, better pick (TD07/010 #0 Accelerated Command) | 1 | 1 | 23.35 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 15.67 |  |
| coach main: chose swap, better call to front | 1 | 1 | 15.26 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 1 | 1 | 15.12 |  |
| coach main: chose act, better act (TD07/009 #0 Tear Knight, Cyprus) | 1 | 1 | 8.09 | act_no TD07/009 0 |
| coach main: chose act, better call to back (BT08/093 #1 Officer Cadet, Erikk) | 1 | 1 | 1.4 | act_no BT08/093 1 |
