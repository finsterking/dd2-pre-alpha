# CPU AI file bugs and vgsim measurement fixes (2026-11-15)

Offline work only: nothing installed and nothing launched.

## Check: `python -E -X utf8 -m vgsim.ai_table_gaps` → `vgsim/runs/ai_table_gaps/report.md`
1. **Deck cards without a DeckCardTbl row** in the deck's own AI file. None in 149 CPU decks. s280 (AI 9100) is a FAN brain without a DeckCardTbl; it uses `Fan.Card` instead.
2. **eCardName names the AI code reads but its own table lacks.** `DeckCardTbl[eCardName.X].id` with X missing indexes nil, and that whole decision errors in game too:

| deck | AI | missing name | what it probably meant |
|---|---|---|---|
| 130 (vintage) | 0110 | Gunsrod | Gancelot: IsSkill_1 = Gancelot ACT #0 cost check. Fix candidate `ai_patches/gunsrod_fix.lua` (alias), errors gone in the failing fight; paired test pending |
| s60 | 0802 | Gibrabrachiothen | table has `Gibrabrachio` |
| s68 | 1100 | PathofLightThegrea | table has `PathOfLightThegrea` (case) |
| s72 | 1201 | Idosfaro, Pentagleam, TierSquare | ? |
| s86 | 1601 | Ordeal, Wingal | table has `WingalBrave` |
| s90 | 1702 | Maple, PainkillerAngel | ? |
| s99 | 2301 | Moonlight, OrfistLegis | ? |
| s101 | 2401 | Bobalmine | ? |
| s107 | 2701 | MarchLianorn | ? |
| s115 | 3101 | GratiasGradale | ? |

The standard ones belong to the author's AIs (we do vintage): pass the list on, not fixed here. How the names were found: `enum_names_used` reads every Lua chunk in the file (0110 keeps its code as an embedded chunk) and collects `_ENV.eCardName[X]` reads.

## Gunsrod fix test (`runs/train/super_compare_31`, seed 31)
`lua@gunsrod_fix` vs `lua` on deck 130, 80 fights vs greedy and 80 vs CPU decks: 0 flipped games. The crash path is rare in normal play, so it is a correctness fix with no measurable win effect. Candidate for AI 0110 in plan.json; nothing installed.

## Bug hunt over the Super deck pool (`python -E -X utf8 -m vgsim.ai_hunt` → `runs/train/ai_hunt_41/report.md`)
3,761 lists, one fight each, Lua AI (0099 plus deck fix) on P1 vs greedy:
- **0 vgsim crashes and 0 AI hook errors.**
- 42 fallbacks:
  - 33 cost picks: the AI picked a set that was no legal option, because vgsim offered every candidate at each step. **Fixed:** each step now offers only cards that still complete a legal payment, as the game does.
  - 9 guard: with "guard with two or more" (status 22 / 161), vgsim calls guardians one by one and, after the first, allows no "done". The AI's "done" falls back to the first guardian, which completes the minimum. Rules corner, left as is.
  - 1 Move.
- 3,529 fights had a forced pick that took nothing (653 kinds, mostly D-era abilities AI 0099 has no logic for). That is an AI weakness on unknown cards, not a vgsim bug, and it is where `lua+srows` and better deck rows would help.

## vgsim recorder fixes (`train.Recorder`)
- **"attack below the target's power" was mostly normal play.** It was counted at declaration without the attack effects, and it included vanguard attacks, which still drive-check. Now split, measured at the first guard question of the battle (after the boost and "when this unit attacks" effects). 48 mirror fights, our CPU AIs:
  - old counter: 0.77 per player per fight
  - vanguard below the target: 0.49 (normal)
  - **rear-guard below the target: 0.01** (the real mistake, nearly never)
- **"guard decisions (battles)" never counted.** The game sets `guard_started` before it asks the first guard question. It is now tracked per battle object.

## Installed 2026-11-15 (user: "ok update and install")
- plan.json vintage files "110": ["gunsrod_fix"]; `ai_training.py build` (126 overrides, only fight_ai_0110.bla differs
  from the live cache), `verify` OK (130 / AI 0110: 6 fights identical, all vintage decks identical), then
  `quick_install.py --changed shared` (game closed): pins OK, live cache mix_e3897424d2c6c55f, loader rebuilt.
  Live fight_ai_0110.bla sha256 57a492f8... Not seen in game yet. Not in the tester add-on (waits for Buddyfight).
- Engine 10.6.178 + shared / dz_tb_buddyfight were already live (Buddyfight session, 17:42-17:47 same day,
  core 8bfc69a8 / fighters 344e5485): not reinstalled.
