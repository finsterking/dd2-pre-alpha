# Questionable moves: board_base (49 fights, P1 lua)

## By kind (all decks)

| kind | total | per fight |
|---|---|---|
| main ended with empty circles + callable units | 48 | 0.98 |
| cost used a front rear-guard that had not attacked | 13 | 0.27 |
| attack not boosted (boost possible) | 6 | 0.12 |
| lethal hit taken with enough shield | 2 | 0.04 |
| fight broke (AI hang / freeze / error) | 1 | 0.02 |

## By deck (worst first)

| deck | fights | blunders / fight | top kinds |
|---|---|---|---|
| s248 | 10 | 2.60 | cost used a front rear-guard that had not attacked 12, main ended with empty circles + callable units 10, attack not boosted (boost possible) 2 |
| s247 | 10 | 1.50 | main ended with empty circles + callable units 10, attack not boosted (boost possible) 4, cost used a front rear-guard that had not attacked 1 |
| s249 | 10 | 1.40 | main ended with empty circles + callable units 13, fight broke (AI hang / freeze / error) 1 |
| s295 | 9 | 1.11 | main ended with empty circles + callable units 10 |
| s294 | 10 | 0.50 | main ended with empty circles + callable units 5 |

## Examples (worst deck per kind)

- **main ended with empty circles + callable units** (deck s249): 
- **cost used a front rear-guard that had not attacked** (deck s248): T9 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Desire Devil, Kenen, Dragontree Wretch, Skull Chemdah / T7 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Clean-sweep Dragon / T9 D-BT11/004 #3 Avaricious Demonic Dragon King, Greedon Masques: Masque of Hydragrum
- **attack not boosted (boost possible)** (deck s247): T8 attack VC with VC Chronodragon Nextage / T8 attack VC with VC Chronodragon Nextage / T8 attack VC with VC Chronodragon Nextage
- **lethal hit taken with enough shield** (deck s248): T10 33000 vs 13000, damage 5, shield in hand 15000 / T8 15000 vs 13000, damage 5, shield in hand 20000
- **fight broke (AI hang / freeze / error)** (deck s249): lupa.lua53.LuaMemoryError