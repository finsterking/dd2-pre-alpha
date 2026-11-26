# What the CPU AI learned: 296 Cosmic Regalia, CEO Yggdrasil (vintage) (AI 6296, vintage)

200 games reviewed vs greedy (296), won 143. Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then quick_install.py with the game closed).

## Rounds

| round | games | won | tested | kept |
|---|---|---|---|---|
| 1 | 10 | 7 | 2 |  |
| 2 | 10 | 6 | 2 |  |
| 3 | 10 | 8 | 4 |  |
| 4 | 10 | 8 | 2 |  |
| 5 | 10 | 7 | 2 |  |
| 6 | 10 | 6 | 1 |  |
| 7 | 10 | 7 | 1 |  |
| 8 | 10 | 5 | 2 |  |
| 9 | 10 | 8 | 0 |  |
| 10 | 10 | 8 | 0 |  |
| 11 | 10 | 6 | 0 |  |
| 12 | 10 | 8 | 0 |  |
| 13 | 10 | 6 | 2 |  |
| 14 | 10 | 7 | 1 |  |
| 15 | 10 | 7 | 0 |  |
| 16 | 10 | 7 | 3 |  |
| 17 | 10 | 9 | 4 |  |
| 18 | 10 | 8 | 3 |  |
| 19 | 10 | 7 | 0 |  |
| 20 | 10 | 8 | 1 |  |

## Learned (kept)

- nothing yet

## Tested

| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |
|---|---|---|---|---|---|---|---|---|
| act_no EB12/005 0 | 4 | 141/200 | 154 | 27 | 14 | 2.03 | -0.33 |  |
| patch call_front | 18 | 141/200 | 150 | 23 | 14 | 1.48 |  |  |
| act_no EB12/005 2 | 4 | 141/200 | 146 | 24 | 19 | 0.76 |  |  |
| act_no BT14/074 0 | 2 | 132/200 | 133 | 2 | 1 | 0.58 |  |  |
| patch guard_at4 | 13 | 141/200 | 143 | 8 | 6 | 0.53 |  |  |
| patch no_reride3 | 52 | 141/200 | 142 | 10 | 9 | 0.23 |  |  |
| act_yes EB12/005 0 | 4 | 132/200 | 132 | 0 | 0 | 0.0 |  |  |
| act_yes EB12/001 0 | 4 | 132/200 | 132 | 0 | 0 | 0.0 |  |  |
| patch boost_vanguard | 39 | 161/200 | 159 | 6 | 8 | -0.53 |  |  |
| act_no EB12/001 0 | 5 | 141/200 | 139 | 4 | 6 | -0.63 |  |  |
| no EB12/008 1 | 2 | 132/200 | 130 | 3 | 5 | -0.71 |  |  |
| act_yes EB12/016 1 | 31 | 141/200 | 128 | 18 | 31 | -1.86 |  |  |

## Mistakes noted (most games first)

| mistake | games | times | gap sum | change to try |
|---|---|---|---|---|
| coach ride: chose ride, better no ride | 59 | 69 | 622.36 | patch no_reride3 |
| coach main: chose end main phase, better act (EB12/016 #1 Regalia of Prayers, Pray Angel) | 45 | 53 | 1607.01 | act_yes EB12/016 1 |
| coach main: chose end main phase, better call to back | 39 | 52 | 689.06 | patch boost_vanguard |
| coach guard: chose guard, better no (more) guard | 22 | 32 | 606.74 |  |
| coach trigger: chose power to a standing unit, better power to the attacker | 18 | 18 | 330.46 |  |
| coach main: chose end main phase, better call to front | 18 | 20 | 229.26 | patch call_front |
| coach guard: chose no (more) guard, better guard | 16 | 18 | 210.08 | patch guard_at4 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG boosted | 15 | 15 | 206.05 |  |
| coach main: chose call to front, better act (EB12/005 #0 Midnight Regalia, Nyx) | 14 | 15 | 333.09 | act_yes EB12/005 0 |
| coach main: chose call to front, better call to back | 14 | 15 | 311.24 |  |
| coach main: chose call to back, better call to back | 13 | 15 | 246.69 |  |
| coach main: chose call to front, better act (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 13 | 13 | 238.78 | act_yes EB12/001 0 |
| coach trigger: chose power to a standing unit, better power to a standing unit | 11 | 11 | 440.84 |  |
| coach main: chose call to front, better act (EB12/016 #1 Regalia of Prayers, Pray Angel) | 10 | 10 | 260.58 | act_yes EB12/016 1 |
| coach ride: chose ride, better ride | 10 | 11 | 116.65 |  |
| coach guard: chose no (more) guard, better intercept | 10 | 10 | 17.88 |  |
| coach main: chose act, better act (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 9 | 9 | 353.61 | act_no EB12/001 0 |
| coach main: chose call to back, better act (EB12/005 #0 Midnight Regalia, Nyx) | 8 | 8 | 141.77 | act_yes EB12/005 0 |
| coach ab_cost: chose cost, better cost (EB12/005 #2 Midnight Regalia, Nyx) | 7 | 8 | 199.12 |  |
| coach trigger: chose power to a standing unit, better power to a rested unit | 7 | 8 | 167.75 |  |
| coach ab_cost: chose cost, better cost (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 7 | 7 | 124.69 |  |
| coach ab_select: chose pick, better stop (EB12/005 #0 Midnight Regalia, Nyx) | 7 | 7 | 112.32 |  |
| coach guard: chose guard, better guard | 7 | 11 | 103.55 |  |
| coach main: chose call to front, better call to front | 6 | 6 | 93.04 |  |
| coach main: chose act, better act (EB12/005 #0 Midnight Regalia, Nyx) | 5 | 5 | 124.53 | act_no EB12/005 0 |
| coach attack: chose end battle, better RG attacks VG unboosted | 5 | 5 | 112.97 |  |
| coach main: chose act, better call to back (EB12/005 #2 Midnight Regalia, Nyx) | 5 | 5 | 64.72 | act_no EB12/005 2 |
| coach ab_select: chose pick, better stop (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 5 | 5 | 50.13 |  |
| coach main: chose act, better act (EB12/005 #2 Midnight Regalia, Nyx) | 4 | 4 | 81.62 | act_no EB12/005 2 |
| coach ab_cost: chose cost, better cost (EB12/005 #0 Midnight Regalia, Nyx) | 4 | 4 | 58.0 |  |
| coach main: chose act, better end main phase (EB12/005 #0 Midnight Regalia, Nyx) | 4 | 4 | 39.32 | act_no EB12/005 0 |
| coach attack: chose RG attacks VG boosted, better VG attacks VG unboosted | 4 | 4 | 32.37 |  |
| coach guard: chose intercept, better no (more) guard | 3 | 3 | 117.79 |  |
| coach main: chose call to back, better act (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 3 | 3 | 56.24 | act_yes EB12/001 0 |
| coach main: chose act, better act (BT14/074 #0 Ordain Owl) | 3 | 3 | 50.08 | act_no BT14/074 0 |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG unboosted | 3 | 3 | 40.88 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks VG boosted | 3 | 3 | 40.16 |  |
| coach attack: chose VG attacks VG unboosted, better RG attacks RG unboosted | 3 | 3 | 39.9 |  |
| coach ab_use: chose yes, better no (EB12/008 #1 Cold Blast Regalia, Svalinn) | 3 | 3 | 39.84 | no EB12/008 1 |
| coach main: chose call to back, better act (EB12/016 #1 Regalia of Prayers, Pray Angel) | 2 | 2 | 61.96 | act_yes EB12/016 1 |
| coach main: chose call to front, better end main phase | 2 | 2 | 54.24 |  |
| coach main: chose call to back, better end main phase | 2 | 2 | 39.53 |  |
| coach main: chose act, better end main phase (EB12/001 #0 Cosmic Regalia, CEO Yggdrasil) | 2 | 2 | 31.99 | act_no EB12/001 0 |
| coach guard: chose intercept, better guard | 2 | 2 | 16.49 |  |
| coach main: chose swap, better act (EB12/016 #1 Regalia of Prayers, Pray Angel) | 2 | 2 | 15.64 | act_yes EB12/016 1 |
| coach main: chose act, better call to back (EB12/005 #0 Midnight Regalia, Nyx) | 2 | 2 | 9.67 | act_no EB12/005 0 |
| coach attack: chose RG attacks VG unboosted, better RG attacks VG unboosted | 1 | 1 | 70.6 |  |
| coach main: chose swap, better call to back | 1 | 1 | 25.29 |  |
| coach main: chose act, better call to back (EB12/016 #1 Regalia of Prayers, Pray Angel) | 1 | 1 | 24.93 | act_no EB12/016 1 |
| coach main: chose act, better swap (EB12/005 #2 Midnight Regalia, Nyx) | 1 | 1 | 24.85 | act_no EB12/005 2 |
| coach attack: chose RG attacks VG boosted, better RG attacks VG unboosted | 1 | 1 | 22.94 |  |
| coach attack: chose RG attacks VG boosted, better RG attacks VG boosted | 1 | 1 | 22.53 |  |
| coach guard: chose guard, better intercept | 1 | 1 | 17.11 |  |
| coach main: chose act, better call to front (BT14/074 #0 Ordain Owl) | 1 | 1 | 16.75 | act_no BT14/074 0 |
| coach main: chose call to front, better act (BT14/074 #0 Ordain Owl) | 1 | 1 | 16.35 | act_yes BT14/074 0 |
| coach main: chose swap, better call to front | 1 | 1 | 16.05 |  |
| coach main: chose act, better swap (EB12/005 #0 Midnight Regalia, Nyx) | 1 | 1 | 8.96 | act_no EB12/005 0 |
| coach main: chose act, better call to front (EB12/005 #2 Midnight Regalia, Nyx) | 1 | 1 | 8.85 | act_no EB12/005 2 |
| coach attack: chose VG attacks VG boosted, better RG attacks RG unboosted | 1 | 1 | 8.44 |  |
| coach attack: chose VG attacks VG boosted, better VG attacks VG unboosted | 1 | 1 | 8.07 |  |
