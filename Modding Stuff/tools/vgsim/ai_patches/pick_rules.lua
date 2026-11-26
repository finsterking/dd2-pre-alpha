-- Picks for abilities whose choice the generic AI scores all 0 ("choose nothing"): the CPU paid or triggered the ability
-- and then took nothing. Found by scanning every vintage CPU deck (notes/ai_training_20261107.md). VGFIX_PICK comes from
-- the patch before this one: {[card id] = {[ability index] = "self" | "best"}}; "self" = the card itself (forerunner
-- calls), "best" = the highest grade offered (searches). Only the CPU's own abilities, only when nothing is weighted.
local P = VGFIX_PICK or {}

local function fix()
  local src = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
  local how = P[src] and P[src][Ability.GetAbilityIndex()]
  if not how or LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local best, best_grade
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 then
      if LuaCardList.GetWeight(i) > 0 then return end
      if how == "self" and id == src and best == nil then best = i end
      if how == "best" and (best == nil or LuaCardList.GetGrade(i) > best_grade) then
        best, best_grade = i, LuaCardList.GetGrade(i)
      end
    end
  end
  if best then LuaCardList.SetWeight(best, 100) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_pick_" .. name] then
    local w = function(...)
      cur(...)
      pcall(fix)
    end
    _G["__vgfix_pick_" .. name] = w
    _G[name] = w
  end
end
