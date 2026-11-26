# What the CPU AI learned: 248 Avaricious Demonic Dragon King, Greedon Masques (standard) (AI 6248, standard)

30 games reviewed vs greedy (s248), won 21. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 4 |  |
| 2 | 10 | 6 | 4 | patch call_front |
| 3 | 10 | 8 | 4 |  |

## Learned (kept)

- patch call_front

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| patch call_front | 8 | 103/200 | 124 | 57 | 36 | 2.18 | 2.49 | yes |
| pick D-BT10/021 0 best | 14 | 122/200 | 127 | 8 | 3 | 1.51 |  |  |
| patch guard_enough5 | 7 | 122/200 | 123 | 6 | 5 | 0.3 |  |  |
| patch boost_vanguard | 7 | 122/200 | 120 | 29 | 31 | -0.26 |  |  |
| patch no_reride3 | 4 | 124/200 | 122 | 22 | 24 | -0.29 |  |  |
| patch guard_at4 | 6 | 124/200 | 122 | 7 | 9 | -0.5 |  |  |
| pick D-BT10/043 0 best | 13 | 114/200 | 109 | 16 | 21 | -0.82 |  |  |
| no D-BT11/004 3 | 4 | 124/200 | 86 | 15 | 53 | -4.61 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| took nothing from an 'up to' pick: D-BT10/043 #0 Desire Devil, Guutaran | 20 | 29 | 0.0 | pick D-BT10/043 0 best |
| took nothing from an 'up to' pick: D-BT10/021 #0 Desire Devil, Fuujo | 14 | 26 | 0.0 | pick D-BT10/021 0 best |
| coach main: chose call to front, better call to back | 11 | 14 | 186.24 |  |
| coach main: chose end main phase, better call to back | 10 | 11 | 226.16 | patch boost_vanguard |
| coach main: chose end main phase, better call to front | 10 | 12 | 94.15 |  |
| coach guard: chose guard, better no (more) guard | 10 | 12 | 36.47 | patch guard_enough5 |
| coach guard: chose guard, better guard | 8 | 9 | 240.18 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 8 | 10 | 135.8 |  |
| coach main: chose call to back, better call to back | 6 | 7 | 112.45 |  |
| coach guard: chose no (more) guard, better guard | 6 | 7 | 38.26 | patch guard_at4 |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 5 | 6 | 57.99 |  |
| coach ab_use: chose yes, better no (D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques) | 4 | 4 | 173.67 | no D-BT11/004 3 |
| coach main: chose crest_draw, better call to back | 4 | 4 | 48.36 |  |
| coach main: chose order, better call to back | 4 | 4 | 45.17 |  |
| coach main: chose order, better call to front | 4 | 4 | 41.73 |  |
| coach ride: chose ride, better no ride | 4 | 4 | 26.11 | patch no_reride3 |
| coach ab_use: chose yes, better no (D-BT03/003 #1 Avaricious Demonic Dragon, Greedon) | 4 | 4 | 5.1 | no D-BT03/003 1 |
| coach main: chose crest_draw, better end main phase | 3 | 4 | 197.86 |  |
| coach main: chose call to back, better end main phase | 3 | 3 | 153.6 |  |
| coach ab_cost: chose cost, better cost (D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques) | 3 | 3 | 86.82 |  |
| coach main: chose call to front, better call to front | 3 | 3 | 62.73 |  |
| coach ab_circle: chose circle, better circle (D-BT04/019 #0 Desire Devil, Kenen) | 3 | 3 | 45.65 |  |
| coach ab_circle: chose circle, better circle (D-BT10/022 #0 Dragontree Wretch, Skull Chemdah) | 3 | 4 | 30.73 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 3 | 3 | 29.17 |  |
| coach ab_use: chose yes, better no (D-BT10/022 #0 Dragontree Wretch, Skull Chemdah) | 3 | 3 | 11.75 | no D-BT10/022 0 |
| coach main: chose call to back, better call to front | 3 | 3 | 3.64 |  |
| took nothing from an 'up to' pick: D-BT09/022 #0 Clean-sweep Dragon | 3 | 3 | 0.0 | pick D-BT09/022 0 best |
| coach main: chose call to front, better end main phase | 2 | 3 | 232.11 |  |
| coach trigger: chose power to a standing unit, better power to a standing unit | 2 | 2 | 87.2 |  |
| coach main: chose act, better crest_draw (D-BT09/022 #0 Clean-sweep Dragon) | 2 | 2 | 51.73 | act_no D-BT09/022 0 |
| coach main: chose act, better call to back (D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques) | 2 | 2 | 40.84 | act_no D-BT11/004 2 |
| coach ab_select: chose pick, better pick (D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques) | 2 | 2 | 29.11 |  |
| coach ab_select: chose pick, better stop (D-BT10/022 #0 Dragontree Wretch, Skull Chemdah) | 2 | 2 | 25.74 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 2 | 2 | 17.91 |  |
| coach main: chose act, better call to front (D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques) | 2 | 2 | 16.36 | act_no D-BT11/004 2 |
| coach main: chose act, better call to back (D-BT10/036 #1 Masque of Hydragrum) | 2 | 2 | 16.23 | act_no D-BT10/036 1 |
| coach main: chose call to back, better crest_draw | 2 | 2 | 8.46 |  |
| coach main: chose act, better call to back (D-BT09/022 #0 Clean-sweep Dragon) | 1 | 1 | 47.57 | act_no D-BT09/022 0 |
| coach main: chose act, better end main phase (D-BT09/022 #0 Clean-sweep Dragon) | 1 | 1 | 34.8 | act_no D-BT09/022 0 |
| coach ab_select: chose pick, better stop (D-BT10/036 #0 Masque of Hydragrum) | 1 | 1 | 24.98 |  |
| coach main: chose call to front, better crest_draw | 1 | 1 | 22.9 |  |
| coach ab_use: chose no, better yes (D-BT10/022 #0 Dragontree Wretch, Skull Chemdah) | 1 | 1 | 16.88 | yes D-BT10/022 0 |
| coach ab_select: chose pick, better pick (D-BT10/021 #0 Desire Devil, Fuujo) | 1 | 1 | 15.42 |  |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 8.33 |  |
| coach ab_select: chose stop, better pick (D-BT10/021 #0 Desire Devil, Fuujo) | 1 | 1 | 8.13 | pick D-BT10/021 0 best |
| coach guard: chose intercept, better no (more) guard | 1 | 1 | 8.02 |  |
| coach main: chose order, better act (D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques) | 1 | 1 | 7.66 | act_yes D-BT11/004 2 |
| coach main: chose order, better end main phase | 1 | 1 | 7.18 |  |
| coach ab_use: chose yes, better no (D-BT04/019 #0 Desire Devil, Kenen) | 1 | 1 | 7.17 | no D-BT04/019 0 |
| coach ride: chose ride, better ride | 1 | 2 | 2.95 |  |
| coach ab_select: chose pick, better pick (D-BT01/036 #1 Recusal Hate Dragon) | 1 | 1 | 2.59 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 1 | 1 | 2.33 |  |
| coach ab_cost: chose cost, better cost (D-BT10/022 #0 Dragontree Wretch, Skull Chemdah) | 1 | 1 | 1.46 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG boosted | 1 | 1 | 1.42 |  |
| coach ab_cost: chose cost, better cost (D-BT03/034 #0 Desire Devil, Boshokku) | 1 | 1 | 1.23 |  |
| coach guard: chose no (more) guard, better intercept | 1 | 1 | 1.23 |  |
| coach ab_select: chose pick, better stop (D-BT11/004 #2 Avaricious Demonic Dragon King, Greedon Masques) | 1 | 1 | 1.18 |  |
