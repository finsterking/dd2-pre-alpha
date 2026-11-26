-- Trigger power during the CPU's own attack (2026-11-15). The learn notebooks of 12 vintage decks show "power to a
-- standing unit, better power to the attacker" as one of the costliest unfixed habits: the retail trigger code adds the
-- guardians' shield to a defender whose power already counts them (see trigger_no_double_shield.lua), decides the
-- attack cannot hit, and powers a rear-guard. Rule: when the attack misses now and the trigger's power makes it hit,
-- the attacker gets it (counting the drive checks still to come). Else the AI decides. Vintage 5000, standard 10000.
local cur = FightLuaUpdate_Power
if type(cur) == "function" and cur ~= __vgfix_trigger_hit then
  __vgfix_trigger_hit = function(...)
    cur(...)
    pcall(function()
      if not LuaCard.IsExist(eLuaCard_Attacker) or not LuaCard.IsExist(eLuaCard_Target) then return end
      if LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival then return end
      local t = (Fight.GetRuleKind() == eRuleKind_Vintage) and 5000 or 10000
      local atk, def = LuaCard.GetPower(eLuaCard_Attacker), LuaCard.GetPower(eLuaCard_Target)
      -- drive checks still to come can add a trigger each (twin drive: the first one to the vanguard sets up the hit)
      local left = 0
      if LuaCard.IsVanguard(eLuaCard_Attacker) then
        left = math.max(0, LuaCard.GetDriveNum(eLuaCard_Attacker) - Fight.GetDriveCheckNum())
      end
      if atk >= def or atk + t * (1 + left) < def then return end
      local pos = LuaCard.GetCurrentPosition(eLuaCard_Attacker)
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetCurrentPosition(i) == pos then
          LuaCardList.SetWeight(i, 1000)
          return
        end
      end
    end)
  end
  FightLuaUpdate_Power = __vgfix_trigger_hit
end
