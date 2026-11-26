# What the CPU AI learned: 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) (AI 6295, standard)

30 games reviewed vs greedy (s295), won 24. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 8 | 4 |  |
| 2 | 10 | 9 | 4 |  |
| 3 | 10 | 7 | 4 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch guard_enough5 | 5 | 170/200 | 173 | 6 | 3 | 1.0 |  |  |
| act_no D-BT08/055 1 | 3 | 170/200 | 173 | 7 | 4 | 0.9 |  |  |
| no D-PR/629 0 | 3 | 170/200 | 174 | 12 | 8 | 0.89 |  |  |
| no DZ-BT03/061 0 | 5 | 173/200 | 175 | 10 | 8 | 0.47 |  |  |
| patch call_front | 7 | 170/200 | 170 | 0 | 0 | 0.0 |  |  |
| act_yes DZ-BT03/001 1 | 5 | 170/200 | 170 | 0 | 0 | 0.0 |  |  |
| act_no D-BT08/058 1 | 7 | 173/200 | 168 | 2 | 7 | -1.67 |  |  |
| patch no_reride3 | 5 | 170/200 | 160 | 9 | 19 | -1.89 |  |  |
| yes DZ-BT03/001 2 | 8 | 173/200 | 159 | 15 | 29 | -2.11 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach main: chose call to back, better act (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 14 | 18 | 392.75 | act_yes DZ-BT03/001 1 |
| coach main: chose end main phase, better call to front | 14 | 17 | 296.56 | patch call_front |
| coach ab_circle: chose circle, better circle (D-BT08/058 #1 Sakura Romance Stealth Rogue, Shojodoji) | 12 | 12 | 162.63 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 11 | 13 | 312.06 |  |
| coach ab_cost: chose cost, better cost (DZ-BT03/061 #0 Fulgent Stealth Rogue, Kinran) | 11 | 11 | 199.56 |  |
| coach ab_use: chose no, better yes (DZ-BT03/001 #2 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 10 | 12 | 134.6 | yes DZ-BT03/001 2 |
| coach ab_cost: chose cost, better cost (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 10 | 13 | 98.07 |  |
| coach main: chose call to front, better act (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 9 | 12 | 242.66 | act_yes DZ-BT03/001 1 |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 8 | 8 | 85.92 |  |
| coach main: chose act, better end main phase (D-BT08/058 #1 Sakura Romance Stealth Rogue, Shojodoji) | 7 | 8 | 99.58 | act_no D-BT08/058 1 |
| coach ride: chose ride, better ride | 7 | 7 | 53.43 |  |
| coach ride: chose ride, better no ride | 7 | 7 | 46.0 | patch no_reride3 |
| coach ab_select: chose pick, better pick (D-BT08/055 #0 World-shaper Stealth Rogue, Shojodoji) | 7 | 10 | 14.8 |  |
| coach guard: chose guard, better no (more) guard | 6 | 6 | 33.18 | patch guard_enough5 |
| coach ab_use: chose yes, better no (DZ-BT03/061 #0 Fulgent Stealth Rogue, Kinran) | 5 | 7 | 70.22 | no DZ-BT03/061 0 |
| coach guard: chose guard, better guard | 5 | 5 | 58.7 |  |
| coach main: chose call to back, better end main phase | 5 | 5 | 22.25 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 4 | 4 | 108.46 |  |
| coach ab_circle: chose circle, better circle (D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji) | 4 | 4 | 107.21 |  |
| coach ab_use: chose yes, better no (D-PR/629 #0 Stealth Dragon, Raidon Kunai) | 3 | 3 | 47.29 | no D-PR/629 0 |
| coach main: chose call to front, better crest_draw | 3 | 3 | 31.8 |  |
| coach main: chose swap, better end main phase | 3 | 3 | 19.17 |  |
| coach main: chose call to front, better call to front | 3 | 3 | 16.02 |  |
| coach main: chose act, better end main phase (D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji) | 3 | 3 | 4.89 | act_no D-BT08/055 1 |
| coach main: chose call to back, better call to back | 3 | 3 | 4.07 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG boosted | 2 | 2 | 62.24 |  |
| coach main: chose act, better call to front (D-BT08/058 #1 Sakura Romance Stealth Rogue, Shojodoji) | 2 | 3 | 51.02 | act_no D-BT08/058 1 |
| coach ab_use: chose yes, better no (D-PR/486 #1 Stealth Dragon, Tsukuyodachi) | 2 | 2 | 46.86 | no D-PR/486 1 |
| coach main: chose act, better crest_draw (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 2 | 2 | 36.03 | act_no DZ-BT03/001 1 |
| coach main: chose end main phase, better call to back | 2 | 2 | 32.34 | patch boost_vanguard |
| coach trigger: chose power to a standing unit, better power to the attacker | 2 | 2 | 30.58 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 2 | 2 | 29.13 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 24.06 |  |
| coach main: chose act, better call to back (D-BT08/058 #1 Sakura Romance Stealth Rogue, Shojodoji) | 2 | 2 | 23.27 | act_no D-BT08/058 1 |
| coach main: chose call to front, better end main phase | 2 | 2 | 15.97 |  |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 61.56 |  |
| coach ab_use: chose yes, better no (D-PR/647 #1 Stealth Fiend, Shenryi) | 1 | 1 | 30.77 | no D-PR/647 1 |
| coach ab_circle: chose circle, better circle (D-PR/486 #1 Stealth Dragon, Tsukuyodachi) | 1 | 1 | 23.82 |  |
| coach ab_use: chose yes, better no (D-PR/486 #0 Stealth Dragon, Tsukuyodachi) | 1 | 1 | 19.1 | no D-PR/486 0 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 16.66 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 1 | 1 | 15.73 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG unboosted | 1 | 1 | 15.43 |  |
| coach main: chose act, better call to front (D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji) | 1 | 1 | 14.77 | act_no D-BT08/055 1 |
| coach main: chose act, better end main phase (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 1 | 1 | 13.9 | act_no DZ-BT03/001 1 |
| coach main: chose call to back, better crest_draw | 1 | 1 | 8.71 |  |
| coach main: chose act, better swap (D-BT08/055 #1 World-shaper Stealth Rogue, Shojodoji) | 1 | 1 | 8.05 | act_no D-BT08/055 1 |
| coach attack: chose VG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 8.05 |  |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 1 | 1 | 7.75 |  |
| coach ab_select: chose pick, better stop (D-BT05/020 #0 Stealth Fiend, Forktail) | 1 | 1 | 7.62 |  |
| coach main: chose call to back, better call to front | 1 | 1 | 7.26 |  |
| coach main: chose crest_draw, better call to front | 1 | 1 | 6.59 |  |
| coach main: chose act, better call to back (DZ-BT03/001 #1 Cloudwater Flitfoot Stealth Rogue, Shojodoji) | 1 | 1 | 2.31 | act_no DZ-BT03/001 1 |
| coach ab_select: chose pick, better pick (DZ-SS01/011 #0 Soaring Sun Presence, Forwd&Revertis) | 1 | 1 | 1.86 |  |
| coach attack: chose RG attacks VG unboosted, better VG attacks VG boosted | 1 | 1 | 1.52 |  |
| coach attack: chose end battle, better RG attacks VG boosted | 1 | 1 | 1.34 |  |
| coach ab_circle: chose circle, better circle (D-BT08/055 #0 World-shaper Stealth Rogue, Shojodoji) | 1 | 1 | 1.11 |  |
| coach ab_select: chose pick, better pick (DZ-BT03/003 #1 Stealth Dragon, Ougijishi) | 1 | 1 | 1.05 |  |
| coach main: chose swap, better call to front | 1 | 1 | 1.01 |  |
