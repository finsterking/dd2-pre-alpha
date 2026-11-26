VGFIX_ATTACH_FRONT = 100
-- Grand Arms, Silhouette (DZ-BT12/008 id 18208; 18108 until 2026-11-13) #1: at the start of the attack step, SB1, attach up to two Armed Arms
-- rear-guards. The generic pick takes the first Armed Arms in the list = the front row ones (seen in a replay: both front
-- Armed Arms attached, both back ones left standing where they cannot attack). Attach the back row ones first.
-- VGFIX_ATTACH_FRONT (default 0): weight left for front row Armed Arms (0 = never attach a front one).
local FRONT = VGFIX_ATTACH_FRONT or 0
local cur = FightLuaUpdate_AbilityTarget
if type(cur) == "function" and cur ~= __vgfix_attach_back then
  __vgfix_attach_back = function(...)
    cur(...)
    pcall(function()
      if LuaCard.GetCardId(eLuaCard_AbilityPlayer) ~= 18208 or Ability.GetAbilityIndex() ~= 1 then return end
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local p = LuaCardList.GetCurrentPosition(i)
        if p == ePosition_RearguardCircle_LF or p == ePosition_RearguardCircle_RF then
          LuaCardList.SetWeight(i, FRONT)
        elseif p == ePosition_RearguardCircle_LB or p == ePosition_RearguardCircle_RB or p == ePosition_RearguardCircle_CB then
          LuaCardList.SetWeight(i, 150)
        end
      end
    end)
  end
  FightLuaUpdate_AbilityTarget = __vgfix_attach_back
end
