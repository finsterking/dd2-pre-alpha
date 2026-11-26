-- Test (2026-11-15): on its own turn the CPU gives a trigger's power to the attacking unit. The learn notebooks'
-- "trigger: chose power to a standing unit, better power to the attacker" (121 games over 25 of 26 decks). Retail
-- Common_PowerUp gives it elsewhere once the attacker's power already reaches the target's.
local cur = FightLuaUpdate_Power
if type(cur) == "function" and cur ~= __vgfix_power_attacker then
  __vgfix_power_attacker = function(...)
    cur(...)
    pcall(function()
      if Fight.GetTurnSide() ~= eSide_Self or not LuaCard.IsExist(eLuaCard_Attacker) then return end
      local atk = LuaCard.GetAccessIndex(eLuaCard_Attacker)
      local hit
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetAccessIndex(i) == atk then hit = i end
      end
      if hit == nil then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        LuaCardList.SetWeight(i, i == hit and 100 or 0)
      end
    end)
  end
  FightLuaUpdate_Power = __vgfix_power_attacker
end
