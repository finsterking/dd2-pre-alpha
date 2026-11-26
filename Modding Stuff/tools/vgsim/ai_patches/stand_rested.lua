-- Stand trigger: stand a RESTED front unit (2026-11-24, coach on Leon 720: "trigger effect to FL (standing), better FR
-- (rested)" x5). Standing a unit that has not attacked yet wastes the trigger. Rule: if a rested front-row unit (FL / FR,
-- or the vanguard) is in the list, the one with the most power gets 1000 and the rest 0; rear-guards before the vanguard.
-- No rested unit = the AI decides.
local cur = FightLuaUpdate_StandTrigger
if type(cur) == "function" and cur ~= __vgfix_stand_rested then
  __vgfix_stand_rested = function(...)
    cur(...)
    pcall(function()
      local best, best_s
      for i = 0, LuaCardList.GetSize() - 1 do
        local pos = LuaCardList.GetCurrentPosition(i)
        local front = pos == ePosition_RearguardCircle_LF or pos == ePosition_RearguardCircle_RF
        if (front or pos == ePosition_VanguardCircle) and not LuaCardList.IsStand(i) then
          local s = (front and 1000000 or 0) + LuaCardList.GetPower(i)
          if best == nil or s > best_s then best, best_s = i, s end
        end
      end
      if best == nil then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == best and 1000 or 0) end
    end)
  end
  FightLuaUpdate_StandTrigger = __vgfix_stand_rested
end
