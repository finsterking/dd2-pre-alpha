VGFIX_PICK = {[14854] = {[0] = "foe"}, [16618] = {[0] = "foe"}, [22544] = {[1] = "stand"}, [24819] = {[0] = "power"}, [24832] = {[2] = "power"}, [25001] = {[2] = "power"}, [25013] = {[2] = "power"}, [25504] = {[2] = "stand"}, [25506] = {[2] = "foe"}, [25507] = {[1] = "power"}, [25527] = {[1] = "drop"}, [25836] = {[4] = "foe"}, [26008] = {[1] = "spare"}, [26031] = {[1] = "high"}, [26408] = {[1] = "foe"}, [26456] = {[0] = "power"}, [31319] = {[0] = "stand"}, [31383] = {[0] = "spare"}}
-- Picks for abilities whose choice the generic AI scores all 0 ("choose nothing"): the CPU paid or triggered the ability
-- and then took nothing. Found by scanning every vintage CPU deck (notes/ai_training_20261107.md). VGFIX_PICK comes from
-- the patch before this one: {[card id] = {[ability index] = how}}. Only the CPU's own abilities, only when nothing is
-- weighted. how:
--   "self"  = the card itself (forerunner calls)            "best"  = the highest grade offered (searches)
-- 2026-12-11 (coach survey, all 16 vintage CPU decks: these skills drew a RANDOM unit, e.g. Gelgja stood a standing unit):
--   "stand" = stand / stand + power: a rested front rear-guard (one that attacked), then a rested back one, then a front
--             unit still to attack                         "power" = a front unit still to attack, a rear-guard first
--   "spare" = power + retired at end of turn: the cheapest front rear-guard still to attack
--   "foe"   = an opponent's rear-guard to retire / bind: the highest grade, front row first
--   "drop"  = the rear-guard with the most same-name cards in the drop zone (Tagwoot's soul refill + shield)
--   "high"  = the highest power rear-guard (Sankalpa's +power, draw at 20000)
local P = VGFIX_PICK or {}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}

local function drop_count(id)
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_DropZone) - 1 do
    if PosCardList.GetCardId(ePosition_DropZone, j) == id then c = c + 1 end
  end
  return c
end

local function score(how, i)
  local p, g, pw = LuaCardList.GetCurrentPosition(i), LuaCardList.GetGrade(i), LuaCardList.GetPower(i)
  local front, vc, rest = FRONT[p], p == ePosition_VanguardCircle, LuaCardList.IsRest(i)
  if how == "stand" then
    if rest then return (front and 3000 or 2000) + pw / 1000 end
    return (front or vc) and 1000 + pw / 1000 or 1
  elseif how == "power" then
    if rest then return 1 end
    return front and 300 or (vc and 200 or 50)
  elseif how == "spare" then
    if rest or vc then return 1 end
    return (front and 300 or 100) - g * 10
  elseif how == "foe" then
    return g * 100 + (front and 50 or 0) + pw / 1000
  elseif how == "drop" then
    return drop_count(LuaCardList.GetCardId(i)) * 100 + g
  elseif how == "high" then
    return pw
  end
  return 0
end

local function fix()
  local src = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
  local how = P[src] and P[src][Ability.GetAbilityIndex()]
  if not how or LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local best, best_grade, order = nil, nil, {}
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 then
      if LuaCardList.GetWeight(i) > 0 then return end
      if how == "self" and id == src and best == nil then best = i end
      if how == "best" and (best == nil or LuaCardList.GetGrade(i) > best_grade) then
        best, best_grade = i, LuaCardList.GetGrade(i)
      end
      if how ~= "self" and how ~= "best" then order[#order + 1] = {i = i, s = score(how, i)} end
    end
  end
  if best then LuaCardList.SetWeight(best, 100) return end
  -- the game draws by weight: steep 1000 / 100 / 10 / 1 by rank
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_pickT_" .. name] then
    local w = function(...)
      cur(...)
      pcall(fix)
    end
    _G["__vgfix_pickT_" .. name] = w
    _G[name] = w
  end
end
