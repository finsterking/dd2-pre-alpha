-- AUTO yes / no rules (VGFIX_RULES, see ability_rules.lua) on the question the game really asks: "pay this cost?" is
-- FightLuaUpdate_SelectWindow (index 0 = yes, 1 = no). FightLuaUpdate_AutoAbility only orders the waiting AUTOs and
-- never declines one (VGDD2.exe, notes/ai/auto_ability_exe_20261115.md), so a gate there alone does nothing in game.
local R = VGFIX_RULES or {}
local cur = SelectWindow_Special
if cur ~= __vgfix_sw_gate then
  __vgfix_sw_gate = function(cardEnum, def, ...)
    local ok, ans = pcall(function()
      if Ability.GetAbilityKind() ~= eAbilityKind_Auto then return nil end
      local id, idx = LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex()
      if R.no and R.no[id] and R.no[id][idx] then return 1 end
      if R.yes and R.yes[id] and R.yes[id][idx] then return 0 end
    end)
    if ok and ans ~= nil then return ans end
    if type(cur) == "function" then return cur(cardEnum, def, ...) end
    return def or 0
  end
  SelectWindow_Special = __vgfix_sw_gate
end
