-- Grand Arms, Silhouette (DZ-BT12/008 id 18208; 18108 until 2026-11-13) #2: at the end of the battle the vanguard attacked, move one attached
-- Armed Arms to an RC as stand. Played live the CPU put it on a back circle (no attack). Only a front-row unit can
-- attack again, so weight the front circles for that move, whatever card the hook says is being placed.
local cur = FightLuaUpdate_AbilityCall_Position
if type(cur) == "function" and cur ~= __vgfix_unequip_front then
  __vgfix_unequip_front = function(...)
    cur(...)
    pcall(function()
      if LuaCard.GetCardId(eLuaCard_AbilityPlayer) ~= 18208 or Ability.GetAbilityIndex() ~= 2 then return end
      for i = 0, PosList.GetSize() - 1 do
        local p = PosList.Get(i)
        local w = 1
        if p == ePosition_RearguardCircle_LF then w = 120
        elseif p == ePosition_RearguardCircle_RF then w = 110 end
        PosList.SetWeight(i, w)
      end
    end)
  end
  FightLuaUpdate_AbilityCall_Position = __vgfix_unequip_front
end
