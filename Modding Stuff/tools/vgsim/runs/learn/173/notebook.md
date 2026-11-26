# What the CPU AI learned: 173 Goddess of the Full Moon, Tsukuyomi (vintage) (AI 6173, vintage)

102 games reviewed vs greedy (173), won 64. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 3 | 4 |  |
| 2 | 10 | 7 | 4 |  |
| 3 | 10 | 7 | 3 | pick BT03/071 0 best |
| 4 | 2 | 2 | 0 |  |
| 5 | 10 | 7 | 4 | pick BT03/038 0 best |
| 6 | 10 | 8 | 1 |  |
| 7 | 10 | 3 | 0 |  |
| 8 | 10 | 7 | 0 |  |
| 9 | 10 | 5 | 2 |  |
| 10 | 10 | 6 | 2 |  |
| 11 | 10 | 9 | 0 |  |

## Learned (kept)

- pick BT03/071 0 best
- pick BT03/038 0 best

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| pick BT03/071 0 best | 4 | 122/200 | 129 | 8 | 1 | 2.33 | 1.94 | yes |
| pick BT03/038 0 best | 15 | 117/200 | 126 | 12 | 3 | 2.32 | 4.04 | yes |
| pick BT03/007 1 best | 12 | 120/200 | 124 | 4 | 0 | 2.0 | 0.58 |  |
| act_yes BT03/006 1 | 2 | 122/200 | 122 | 0 | 0 | 0.0 |  |  |
| patch call_front | 17 | 148/200 | 148 | 0 | 0 | 0.0 |  |  |
| patch guard_at4 | 4 | 148/200 | 147 | 3 | 4 | -0.38 |  |  |
| patch no_reride3 | 14 | 120/200 | 118 | 8 | 10 | -0.47 |  |  |
| act_no BT03/006 1 | 6 | 136/200 | 134 | 4 | 6 | -0.63 |  |  |
| patch boost_vanguard | 7 | 126/200 | 118 | 10 | 18 | -1.51 |  |  |
| pick BT05/068 0 best | 50 | 146/200 | 137 | 2 | 11 | -2.5 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| took nothing from an 'up to' pick: BT05/068 #0 White Hare of Inaba | 58 | 63 | 0.0 | pick BT05/068 0 best |
| coach ride: chose ride, better no ride | 26 | 32 | 238.78 | patch no_reride3 |
| took nothing from an 'up to' pick: BT03/007 #1 Goddess of the Half Moon, Tsukuyomi | 23 | 23 | 0.0 | pick BT03/007 1 best |
| coach main: chose end main phase, better call to front | 20 | 24 | 541.19 | patch call_front |
| coach trigger: chose power to a standing unit, better power to the attacker | 15 | 15 | 366.57 |  |
| took nothing from an 'up to' pick: BT03/038 #0 Godhawk, Ichibyoshi | 15 | 15 | 0.0 | pick BT03/038 0 best |
| coach guard: chose guard, better no (more) guard | 13 | 15 | 296.58 |  |
| coach main: chose end main phase, better call to back | 11 | 14 | 307.29 | patch boost_vanguard |
| coach guard: chose intercept, better no (more) guard | 9 | 9 | 219.75 |  |
| coach main: chose call to front, better call to back | 9 | 9 | 143.22 |  |
| coach guard: chose guard, better guard | 7 | 9 | 264.65 |  |
| coach main: chose act, better call to back (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 7 | 7 | 116.26 | act_no BT03/006 1 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 7 | 7 | 103.09 |  |
| coach main: chose call to back, better call to back | 6 | 7 | 101.84 |  |
| coach main: chose call to back, better call to front | 4 | 5 | 154.56 |  |
| coach main: chose act, better call to front (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 4 | 5 | 100.43 | act_no BT03/006 1 |
| coach guard: chose no (more) guard, better guard | 4 | 4 | 48.04 | patch guard_at4 |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 4 | 4 | 42.54 |  |
| coach main: chose call to front, better act (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 4 | 4 | 13.27 | act_yes BT03/006 1 |
| took nothing from an 'up to' pick: BT03/071 #0 Goddess of the Crescent Moon, Tsukuyomi | 4 | 4 | 0.0 | pick BT03/071 0 best |
| coach ride: chose ride, better ride | 3 | 3 | 46.7 |  |
| coach main: chose call to front, better call to front | 3 | 3 | 16.88 |  |
| coach main: chose call to back, better act (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 3 | 3 | 4.39 | act_yes BT03/006 1 |
| coach g_assist: chose g_assist, better pass | 3 | 3 | 3.96 |  |
| coach ab_cost: chose cost, better cost (BT01/019 #1 Battle Sister, Chocolat) | 2 | 2 | 126.42 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks VG boosted | 2 | 2 | 23.54 |  |
| coach main: chose call to front, better end main phase | 2 | 2 | 12.98 |  |
| coach guard: chose no (more) guard, better intercept | 2 | 2 | 10.18 |  |
| coach ab_select: chose stop, better pick (BT03/071 #0 Goddess of the Crescent Moon, Tsukuyomi) | 2 | 2 | 3.09 | pick BT03/071 0 best |
| coach ab_select: chose stop, better pick (BT03/007 #1 Goddess of the Half Moon, Tsukuyomi) | 2 | 2 | 2.6 | pick BT03/007 1 best |
| coach ab_select: chose pick, better pick (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 2 | 2 | 2.25 |  |
| coach attack: chose end battle, better RG attacks VG unboosted | 1 | 1 | 49.05 |  |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 16.92 |  |
| coach main: chose swap, better end main phase | 1 | 1 | 16.58 |  |
| coach main: chose call to back, better end main phase | 1 | 1 | 14.52 |  |
| coach main: chose swap, better call to front | 1 | 1 | 8.93 |  |
| coach guard: chose intercept, better guard | 1 | 1 | 8.4 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 7.88 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 7.72 |  |
| coach main: chose act, better end main phase (BT03/006 #1 Goddess of the Full Moon, Tsukuyomi) | 1 | 1 | 6.57 | act_no BT03/006 1 |
| coach g_assist: chose g_assist, better g_assist | 1 | 1 | 1.64 |  |
