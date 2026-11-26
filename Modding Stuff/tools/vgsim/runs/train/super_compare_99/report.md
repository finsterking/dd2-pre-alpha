# Our CPU AI vs + the Super mod's AI layer (paired, same seeds)

`lua` = the deck's own AI file; `lua+superall` = + the Super chunk (gate open). Wins are P1's.

## vs greedy (same deck)

| deck | fights | ours wins | + Super wins | lost->won | won->lost | z |
|---|---|---|---|---|---|---|
| 170 | 4 | 2 | 3 | 1 | 0 | +1.00 |
| 132 | 4 | 4 | 3 | 0 | 1 | -1.00 |
| **all** | 8 | 6 | 6 | 1 | 1 | **+0.00** |

## vs CPU decks

| deck | fights | ours wins | + Super wins | lost->won | won->lost | z |
|---|---|---|---|---|---|---|
| 170 | 4 | 3 | 4 | 1 | 0 | +1.00 |
| 132 | 4 | 2 | 2 | 0 | 0 | +0.00 |
| **all** | 8 | 5 | 6 | 1 | 0 | **+1.00** |

## Blunder rates per fight (P1)

| counter | lua greedy | lua+superall greedy | lua cpu | lua+superall cpu |
|---|---|---|---|---|
| attack below the target's power | 0.12 | 0.38 | 0.38 | 0.25 |
| lethal hit taken (no shield) | 0.12 | 0.12 | 0.25 | 0.12 |
| over-guard >= 10000 | 0.25 | 0.50 | 0.62 | 1.00 |
| main ended with empty circles + callable units | 0.25 | 0.38 | 0.75 | 1.12 |

## Health of the Super side

- crashed fights: 0
- hook errors: none
- host gaps: none
- swallowed Lua errors (their agTry): 0
- their rule counters: shieldwrap 3456, vinnoride 17, posfull 1
