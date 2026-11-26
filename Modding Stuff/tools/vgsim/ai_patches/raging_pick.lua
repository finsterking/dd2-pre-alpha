-- Revenger, Raging Form Dragon (BT12/001 id 14201, BT12/S01 id 14401) #0, vintage deck 170 (AI 0099; vintage only, the
-- card is vintage): after paying "retire three rear-guards" the CPU is asked which Raging Form in hand to ride as stand,
-- scores them all 0 (the generic AI's "choose nothing", the same problem ai_debug.py's target rules fix for other cards)
-- and rides none, so it threw three rear-guards away. Pick a Raging Form from hand there.
local RAGING = {[14201] = true, [14401] = true}
local cur = FightLuaUpdate_AbilityTarget
if type(cur) == "function" and cur ~= __vgfix_raging_pick then
  __vgfix_raging_pick = function(...)
    cur(...)
    pcall(function()
      if not RAGING[LuaCard.GetCardId(eLuaCard_AbilityPlayer)] or Ability.GetAbilityIndex() ~= 0 then return end
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if RAGING[LuaCardList.GetCardId(i)] and LuaCardList.GetCurrentPosition(i) == ePosition_Hand then
          LuaCardList.SetWeight(i, 100)
          return
        end
      end
    end)
  end
  FightLuaUpdate_AbilityTarget = __vgfix_raging_pick
end
