-- Keep the perfect guard and the G guardian for the vanguard (2026-12-03 watch pass: Hao's decks spent a G guardian / perfect guard
-- on a lone rear-guard attack in about 8 of 16 fights - "18000 vs 56000" on a FL attack at 3 damage - then the vanguard attack hit
-- with only plain cards left; Matt's Kouen spent Aermo on a rear-guard after taking the vanguard's hit). A rear-guard has no drive
-- check: a player takes it or blocks it with plain shield, and saves the sentinel / G guardian for the attack that can crit.
-- Rule: when a RIVAL REAR-GUARD attacks and its hit does not lose the fight, sentinels get no guard weight and G guardians (G zone
-- AUTOs from gguard.lua) are not called. List after gguard / guard_enough5 / gk_guard_pg.
local function rg_not_lethal()
  if not (LuaCard.IsExist(eLuaCard_Attacker) and LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival) then return false end
  if LuaCard.IsVanguard(eLuaCard_Attacker) then return false end
  local after = Fight.GetDamageNum() + math.max(1, LuaCard.GetCritical(eLuaCard_Attacker))
  return not LuaCard.IsVanguard(eLuaCard_Target) or after < Fight.GetLoseDamageNum()
end

local g = FightLuaUpdate_Guard
if type(g) == "function" and g ~= __vgfix_save_pg then
  __vgfix_save_pg = function(...)
    g(...)
    pcall(function()
      if not rg_not_lethal() then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.IsSentinel(i) then LuaCardList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_Guard = __vgfix_save_pg
end

local a = FightLuaUpdate_AutoAbility
if type(a) == "function" and a ~= __vgfix_save_pg_auto then
  __vgfix_save_pg_auto = function(...)
    a(...)
    pcall(function()
      if not rg_not_lethal() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCurrentPosition(i) == ePosition_GenerationZone then AbilityList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_save_pg_auto
end
