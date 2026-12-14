-- Never kill yourself with your own skill (2026-12-03 watch pass, Hao's Blau x2: "P1 calls Stoic Hani ... pays CB 1 ... Vollmond
-- Blaukluger into the damage zone (damage 6) / P1 loses"). Stoic Hani (Nova Grappler) and Reliable Strategic Commander (Aqua Force,
-- Leon) say "you MAY pay CB1: put the top card of your deck into your damage zone" - the CB engine at 2-4 damage, a loss at 5.
-- Rule: at damage >= lose - 1 those AUTO abilities are never used (same weights as ability_rules' "no").
local SELF = {[16672] = true, [16491] = true}   -- BT09/073 Stoic Hani, BT08/092 Reliable Strategic Commander (author ids)
local function at5() return Fight.GetDamageNum() >= Fight.GetLoseDamageNum() - 1 end

local sp = AutoAbility_Special
if type(sp) == "function" and sp ~= __vgfix_selfkill_sp then
  __vgfix_selfkill_sp = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, hit = pcall(function() return at5() and SELF[AbilityList.GetCardId(cardIdx)] end)
    if ok and hit then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return sp(cardEnum, cardIdx, abilityIdx, ...)
  end
  AutoAbility_Special = __vgfix_selfkill_sp
end

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_selfkill then
  __vgfix_selfkill = function(...)
    cur(...)
    pcall(function()
      if not at5() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if SELF[AbilityList.GetCardId(i)] then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_selfkill
end
