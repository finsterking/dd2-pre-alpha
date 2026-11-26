# G-FC01/005 Turbo: "for each of your heart cards, choose up to three" (gfix-engine-6, 2026-11-22)

Card: True Brawler, Big Bang Knuckle Turbo, id 20475. Mod vintage_g_fc01 0.1.10 (output/test_mods; not mods/).

## Exe facts
- Action 254 = status 128 AllBattleVCAndSelectRCUnit (effect dispatcher 0x1402f60dc -> status_apply).
- The attack request (sub_140129b60, 0x140129f30 .. 0x140129fbf) checks status 128. If it is there, request kind 0xA, and the count (+8) comes from sub_1401126a0(status list, 0x80).
  - sub_1401126a0 returns the MAX status_value of the live records of that kind.
- So two 254s on the same unit give the larger amount. vgsim Engine._do_attack already takes the max.
- battle_multi_attack_kind 0x14014df60 also reads 0x80, but for the field visual only.

## Encoding (sets/g_fc01_g_fighters_collection_2015/_data/hand_encodings.py, end of file)
- Step 0 is unchanged (Super 5375#1): CB1, SB1, flip a G-zone card; condition = a "Big Bang Knuckle" heart (kind 5, 0x360006, name part 287); 254 amount 2 + the +5000 per card.
- New step 1 (no cost):
  - conditions = the same Big Bang heart AND kind 7 on 0x360006 count 2 compare >= (2+ cards on VC other than this unit = hearts);
  - effect = 254 amount 5 on this unit, until end of turn.
- 1 heart: VC + 2. Stride onto a Legion (leader + mate are both hearts, gunits.c): VC + 5.
- Shortcut kept: status 128 always includes the VC.
- vgsim_shapes: a new UNSEEN condition (kind 7 on 0x360006). vgsim_exe_conditions reports 0 problems. Kind 7 uses the same query as retail kind 5 on 0x360006.

## Tests
- tools/vgsim/tests/test_gfix_engine6_20261122.TurboHearts:
  - 1 heart: the condition is false, amount 2;
  - Legion stride: the condition is true, amount 5.
- vgsim action 254 was already implemented (test_act_grants_20261118 covers it).
- Scenario `--only G-FC01/005` with the FC01 overlay: resolved, 0 missing. The built row has 2 steps, as encoded.
