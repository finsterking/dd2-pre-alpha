-- GoldenKnight mulligan like its player: keep one card of each grade 1, 2, 3 (the grade 3 = Gurguit when there is one; a
-- Gorboduc is kept as the way to Gurguit when the hand has no Gurguit), send back the rest: spare grades and every trigger.
local function plan()
  local n = LuaCardList.GetSize()
  local first = VGFIX_RIDE_FIRST or {}
  local fetch = VGFIX_STRIDE_PLUS2 or {}            -- Gorboduc (searches Gurguit)
  local keep, have, gurguit = {}, {}, false
  for i = 0, n - 1 do if first[LuaCardList.GetCardId(i)] then gurguit = true end end
  for pass = 1, 2 do                                -- pass 1: the preferred card of a grade, pass 2: any card of it
    for i = 0, n - 1 do
      local g, id = LuaCardList.GetGrade(i), LuaCardList.GetCardId(i)
      if g >= 1 and g <= 3 and not have[g] and not keep[i] then
        local preferred = (g == 3 and first[id]) or (g == 1 and not gurguit and fetch[id]) or (g == 2)
        if pass == 2 or preferred then keep[i], have[g] = true, true end
      end
    end
  end
  local back = 0
  for i = 0, n - 1 do
    LuaCardList.SetWeight(i, keep[i] and 0 or 100)
    if not keep[i] then back = back + 1 end
  end
  Command.SetSelectNum(back)
end
local cur = FightLuaUpdate_ChangeCard
if type(cur) == "function" and cur ~= __vgfix_gk_mulligan then
  __vgfix_gk_mulligan = function(...) cur(...) pcall(plan) end
  FightLuaUpdate_ChangeCard = __vgfix_gk_mulligan
end
