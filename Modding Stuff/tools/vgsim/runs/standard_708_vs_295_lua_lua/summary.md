# vgsim: standard 708 vs 295

- P1 708 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) (lua)
- P2 295 Cloudwater Flitfoot Stealth Rogue, Shojodoji (standard) (lua)
- fights: 3 played, 3 finished, 0 errors, 0.6 s
- wins: P1 0, P2 3, draws 0; the player going first won 1
- average turns 5.7, decisions 58, attacks 5.7, sentinels used 0.00, persona rides 0.00, G assists 0.00, orders 0.00, ACTs 2.33, locks 0.00, multi-target attacks 0.00
- end reasons: 6 damage 3
- triggers revealed: critical 8, draw 4, over 3, heal 1

- codes the interpreter met but does not know: none

## Abilities resolved (AUTO, ACT, order, trigger text)

| card | ability | times | name |
|---|---|---|---|
| D-BT08/055 | #0 | 6 | World-shaper Stealth Rogue, Shojodoji |
| D-BT08/058 | #0 | 6 | Sakura Romance Stealth Rogue, Shojodoji |
| D-BT08/060 | #0 | 6 | Can't Quit Sake Stealth Rogue, Shojodoji |
| DZ-BT03/001 | #2 | 5 | Cloudwater Flitfoot Stealth Rogue, Shojodoji |
| D-BT08/058 | #1 | 3 | Sakura Romance Stealth Rogue, Shojodoji |
| DZ-BT03/001 | #1 | 3 | Cloudwater Flitfoot Stealth Rogue, Shojodoji |
| DZ-BT03/003 | #0 | 3 | Stealth Dragon, Ougijishi |
| D-PR/858 | #2 | 2 | Union the Sky |
| D-BT01/013 | #0 | 1 | Dragon Deity King of Resurgence, Dragveda |
| D-BT05/020 | #0 | 1 | Stealth Fiend, Forktail |
| D-BT08/055 | #1 | 1 | World-shaper Stealth Rogue, Shojodoji |
| D-PR/486 | #0 | 1 | Stealth Dragon, Tsukuyodachi |
| D-PR/629 | #0 | 1 | Stealth Dragon, Raidon Kunai |
| D-PR/647 | #0 | 1 | Stealth Fiend, Shenryi |
| DZ-BT03/061 | #0 | 1 | Fulgent Stealth Rogue, Kinran |

## P1: game CPU AI 9708 (lua_ai)

- AI files: fight_ai_var_9708.bla (override cbcb392824); fight_ai_9708.bla (override c490db4717)
- fights 3; hook calls 105; hook errors 3 (in 3 fights); missing hooks 69; took nothing (forced, first candidate taken) 12; answers vgsim could not use 0
- cards without a row in the AI's tables (the game pre-weights 0): none
- host calls vgsim answers 0 / false: none

| hook | calls | errors | missing | took nothing | passed (all 0, may pass) |
|---|---|---|---|---|---|
| PhaseInit | 36 | 0 | 0 | 0 | 0 |
| Guard | 17 | 0 | 17 | 0 | 17 |
| AbilityTarget | 9 | 0 | 9 | 3 | 6 |
| Ride | 8 | 0 | 8 | 0 | 0 |
| RideRemove | 8 | 0 | 8 | 8 | 0 |
| SelectMainPhase | 8 | 0 | 8 | 0 | 0 |
| Move | 8 | 0 | 8 | 0 | 0 |
| Attacker | 6 | 0 | 6 | 0 | 6 |
| ChangeCard | 3 | 0 | 3 | 0 | 0 |
| AbilitySelect | 1 | 0 | 1 | 1 | 0 |
| AutoAbility | 1 | 0 | 1 | 0 | 1 |

### Hook errors

- load: lua/fight_ai/fight_ai_9708.bla: does not load

### Took nothing (candidates)

- RideRemove: hand Cloudwater Flitfoot Stealth Rogue, Shojodoji, hand Stealth Dragon, Unpreceden, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Utsuroi, hand Light Elemental, Pachiri, hand Light Elemental, Pachiri
- RideRemove: hand Stealth Dragon, Unpreceden, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Shenryi, hand Light Elemental, Pachiri, hand Light Elemental, Pachiri
- RideRemove: hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Forktail, hand Stealth Fiend, Shenryi, hand Light Elemental, Pachiri, hand Light Elemental, Pachiri
- RideRemove: hand Cloudwater Flitfoot Stealth Rogue, Shojodoji, hand Cloudwater Flitfoot Stealth Rogue, Shojodoji, hand Fulgent Stealth Rogue, Kinran, hand Fulgent Stealth Rogue, Kinran, hand Elementaria Sanctitude, hand Stealth Dragon, Shikintan
- RideRemove: hand Cloudwater Flitfoot Stealth Rogue, Shojodoji, hand Stealth Dragon, Ougijishi, hand Fulgent Stealth Rogue, Kinran, hand Fulgent Stealth Rogue, Kinran, hand Elementaria Sanctitude, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Shikintan, hand Stealth Dragon, Shikintan
- AbilityTarget: DZ-BT03/001#1: hand Stealth Dragon, Utsuroi, hand Light Elemental, Pachiri, hand Light Elemental, Pachiri, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Ougijishi, hand Stealth Fiend, Shenryi, hand Stealth Fiend, Forktail
- AbilityTarget: DZ-BT03/001#1: hand Fulgent Stealth Rogue, Kinran, hand Stealth Dragon, Shikintan, hand Fulgent Stealth Rogue, Kinran, hand Elementaria Sanctitude, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Shikintan
- AbilityTarget: DZ-BT03/001#1: hand Light Elemental, Pachiri, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Forktail, hand Stealth Dragon, Shikintan, hand Light Elemental, Pachiri, hand Flare Veil Dragon
- AbilitySelect: D-PR/858#2: 0, 1

## P2: game CPU AI 6295 (lua_ai)

- AI files: fight_ai_var_6295.bla (override cbcb392824); fight_ai_6295.bla (override c21121273e)
- fights 3; hook calls 218; hook errors 0 (in 0 fights); missing hooks 0; took nothing (forced, first candidate taken) 9; answers vgsim could not use 0
- cards without a row in the AI's tables (the game pre-weights 0): none
- host calls vgsim answers 0 / false: none

| hook | calls | errors | missing | took nothing | passed (all 0, may pass) |
|---|---|---|---|---|---|
| PhaseInit | 29 | 0 | 0 | 0 | 0 |
| SelectMainPhase | 27 | 0 | 0 | 0 | 0 |
| AbilityTarget | 19 | 0 | 0 | 0 | 0 |
| Attacker | 19 | 0 | 0 | 0 | 2 |
| Target | 17 | 0 | 0 | 0 | 0 |
| Move | 11 | 0 | 0 | 0 | 8 |
| Cost | 11 | 0 | 0 | 0 | 0 |
| Ride | 9 | 0 | 0 | 0 | 0 |
| RideRemove | 9 | 0 | 0 | 9 | 0 |
| Call_Card | 9 | 0 | 0 | 0 | 0 |
| Call_Position | 9 | 0 | 0 | 0 | 0 |
| Power | 9 | 0 | 0 | 0 | 0 |
| StartupAbility | 7 | 0 | 0 | 0 | 0 |
| AutoAbility | 6 | 0 | 0 | 0 | 2 |
| Booster | 6 | 0 | 0 | 0 | 0 |
| AbilityCall_Card | 6 | 0 | 0 | 0 | 0 |
| AbilityCall_Position | 6 | 0 | 0 | 0 | 0 |
| Critical | 5 | 0 | 0 | 0 | 0 |
| ChangeCard | 3 | 0 | 0 | 0 | 0 |
| OverTrigger | 1 | 0 | 0 | 0 | 0 |

### Took nothing (candidates)

- RideRemove: hand Stealth Dragon, Unpreceden, hand Stealth Dragon, Unpreceden, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Tsukuyodachi, hand Fulgent Stealth Rogue, Kinran, hand Stealth Dragon, Madowazu
- RideRemove: hand Stealth Dragon, Unpreceden, hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Tsukuyodachi, hand Stealth Dragon, Utsuroi, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Shikintan
- RideRemove: hand Union the Sky, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Shenryi, hand Stealth Fiend, Shenryi, hand Flare Veil Dragon, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Madowazu, hand Stealth Dragon, Shikintan
- RideRemove: hand Stealth Dragon, Ougijishi, hand Stealth Dragon, Tsukuyodachi, hand Stealth Dragon, Tsukuyodachi, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Forktail, hand Flare Veil Dragon
- RideRemove: hand Stealth Dragon, Tsukuyodachi, hand Stealth Dragon, Tsukuyodachi, hand Stealth Dragon, Utsuroi, hand Stealth Fiend, Forktail, hand Flare Veil Dragon, hand Flare Veil Dragon
