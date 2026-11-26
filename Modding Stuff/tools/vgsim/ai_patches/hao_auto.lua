-- Hao (recipe 295): Cloudwater Flitfoot Stealth Rogue, Shojodoji's AUTO (when it attacks or is attacked: put two rear-guards into
-- soul, call up to two Stealth cards from bind) was paid every time it was offered, even with an empty bind zone: two rear-guards
-- lost for nothing. It is only used when the bind zone holds at least VGFIX_HAO_BIND Stealth units and (optionally) the field
-- keeps VGFIX_HAO_KEEP rear-guards afterwards. Same gate mechanism as ability_rules.lua.
local MIN_BIND = VGFIX_HAO_BIND or 2
local CLOUD, IDX = 6700, 2
local function allowed()
  local bind = PosCardList.GetSize(ePosition_Bind or 14)
  return bind >= MIN_BIND
end
local cur = AutoAbility_Special
if type(cur) == "function" and cur ~= __vgfix_hao_gate then
  __vgfix_hao_gate = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, banned = pcall(function()
      return AbilityList.GetCardId(cardIdx) == CLOUD and abilityIdx == IDX and not allowed()
    end)
    if ok and banned then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return cur(cardEnum, cardIdx, abilityIdx, ...)
  end
  AutoAbility_Special = __vgfix_hao_gate
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __vgfix_hao_auto then
  __vgfix_hao_auto = function(...)
    auto(...)
    pcall(function()
      if allowed() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == CLOUD and AbilityList.GetAbilityIdx(i) == IDX then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_hao_auto
end
