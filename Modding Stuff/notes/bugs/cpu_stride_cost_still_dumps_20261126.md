# CPU Stride cost: hand dump still happens with the fixed AI (bug-desk, 2026-11-26)

User report (via commander): a CPU paid one Stride with Valeos + Plato + Dracokid.

## Evidence (I:\Dear Days 2 Author, fight of 2026-11-26 07:44, i.e. AFTER the 1.8.25-T install of 11-25 16:49)
- Only CPU recipe 722 (Leon, Anger-boil G deck, vintage) holds Ocean Keeper Plato (G-BT02/018) + Bubble Edge / Surge Breath
  Dracokid; 16661 = Supersonic Sailor. 722 runs AI 6722; the installed 1.8.25-T fight_ai_6722.bla contains the 11-25 fix.
- vgdd2_battlelog.txt T7: 8 discards (Mallika, Supersonic Sailor x2, Brutal Trooper, Surge Breath Dracokid x2, Plato, Foivos)
  then Stride Tidal Bore Dragon = the WHOLE hand again.
- vgdd2_ai_debug.log: FightLuaUpdate_Stride answered with stride.lua's steep weights (31061/1000, 22955/100, 22955/10): the
  patch IS loaded. The 8 FightLuaUpdate_Cost answers carry the base weights (3 / 0 / 22), never steep's 1000/100/10/1 nor the
  all-0 stop: **stride_cost() returned early every call**. Its gate = `Ability.GetAbilityKind() == eAbilityKind_Stride or
  Command.GetRidePhaseStep() == eRidePhaseStep_Stride`, then `LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival`:
  in the game's Stride cost one of these is false (a Stride is no ability: likely no ability kind / no AbilityPlayer).

## Where the choice lives
- Ours: tools/vgsim/ai_patches/stride.lua, appended to OUR AIs only (6297 Tristen, 6722 Leon G). The base AI (retail 0099)
  has no FightLuaUpdate_Stride, so a CPU without stride.lua never strides: fixing stride.lua once covers every Striding CPU.
- The author's AIs (brain.lua fan AIs 91xx, standard D decks) never Stride: no PR for him needed.

## Plan (smallest fix, one file + its vgsim test)
1. stride.lua: FightLuaUpdate_Stride sets `__vgfix_striding = true` (the game asks it right before the cost);
   stride_cost() runs when that flag is set (old gates kept as alternatives); the AbilityPlayer side test is dropped
   (the AI only answers for itself). The flag clears when the payment reaches grade 3 (weights all 0) and in
   FightLuaUpdate_PhaseInit / any non-cost callback wrapper, so a later ability cost is never mistaken for it.
2. vgsim lua_ai: model the game exactly as the log shows (GetAbilityKind not Stride, GetRidePhaseStep not 2, no ability
   player during the Stride cost); tests/test_stride_cost_stop_20261125.py must FAIL with the current stride.lua and pass
   with the new one.
3. Rebuild 6297 + 6722 into 1.8.27(-T). Proof in game after install: ai_debug shows steep weights then all-0 in the cost.
