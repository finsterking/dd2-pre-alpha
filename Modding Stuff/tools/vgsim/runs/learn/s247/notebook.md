# What the CPU AI learned: 247 Chronojet Dragon (standard) (AI 6247, standard)

30 games reviewed vs greedy (s247), won 17. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 6 | 3 |  |
| 2 | 10 | 5 | 2 |  |
| 3 | 10 | 6 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 9 | 110/200 | 115 | 7 | 2 | 1.67 |  |  |
| patch boost_vanguard | 4 | 110/200 | 118 | 43 | 35 | 0.91 |  |  |
| patch guard_at4 | 2 | 108/200 | 109 | 5 | 4 | 0.33 |  |  |
| act_no D-SS03/009 1 | 7 | 108/200 | 108 | 0 | 0 | 0.0 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose act, better end main phase (D-SS03/009 #1 Steam Breath Dragon) | 17 | 62 | 638.88 | act_no D-SS03/009 1 |
| coach guard: chose guard, better no (more) guard | 13 | 18 | 598.21 | patch guard_enough5 |
| coach main: chose act, better call to back (D-SS03/009 #1 Steam Breath Dragon) | 8 | 10 | 67.84 | act_no D-SS03/009 1 |
| coach guard: chose guard, better guard | 4 | 5 | 202.37 |  |
| coach main: chose act, better call to front (D-SS03/009 #1 Steam Breath Dragon) | 4 | 5 | 47.65 | act_no D-SS03/009 1 |
| coach main: chose end main phase, better call to back | 4 | 4 | 24.51 | patch boost_vanguard |
| coach ab_cost: chose cost, better cost (D-SS03/009 #1 Steam Breath Dragon) | 4 | 5 | 14.33 |  |
| coach guard: chose no (more) guard, better guard | 3 | 3 | 33.16 | patch guard_at4 |
| coach main: chose act, better crest_draw (D-SS03/009 #1 Steam Breath Dragon) | 3 | 4 | 32.7 | act_no D-SS03/009 1 |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 22.71 |  |
| coach ride: chose ride, better ride | 2 | 2 | 2.99 |  |
| coach ab_select: chose pick, better pick (D-SS03/008 #1 Steam Maiden, Arlim) | 1 | 1 | 40.0 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 17.36 |  |
| coach ab_select: chose pick, better pick (D-SS03/002 #0 Smokegear Dragon) | 1 | 1 | 16.22 |  |
| coach ab_use: chose yes, better no (D-SS03/011 #0 Steam Scara, Gigi) | 1 | 1 | 14.45 | no D-SS03/011 0 |
| coach ab_select: chose pick, better stop (D-SS03/002 #0 Smokegear Dragon) | 1 | 1 | 14.39 |  |
| coach main: chose call to back, better call to front | 1 | 1 | 9.43 |  |
| coach ab_select: chose pick, better pick (D-SS03/009 #1 Steam Breath Dragon) | 1 | 1 | 8.75 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.33 |  |
| coach ride: chose no ride, better ride | 1 | 1 | 8.3 |  |
| coach main: chose crest_draw, better call to back | 1 | 1 | 8.29 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.25 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 8.06 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 8.03 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 1 | 1 | 7.63 |  |
| coach ab_select: chose pick, better stop (D-SS03/009 #1 Steam Breath Dragon) | 1 | 1 | 7.16 |  |
| coach main: chose crest_draw, better call to front | 1 | 1 | 6.42 |  |
| coach main: chose call to back, better call to back | 1 | 1 | 1.2 |  |
