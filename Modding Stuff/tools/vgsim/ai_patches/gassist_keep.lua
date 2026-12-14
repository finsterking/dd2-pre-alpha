-- G assist: remove the two cards a player lets go (2026-12-03 watch pass, Hao's Blau stuck at grade 1 for 7 turns: three G assists in a
-- row "takes Extreme Battler, Arashid ... removes Red Lightning, Extreme Battler, Arashid" - it threw away the grade 1 it had just
-- fetched; Fenrir removed Tahro, its engine card; Blau removed a heal). The game asks FightLuaUpdate_GAssistRemove with the hand.
-- Keep, in order: the first unit of the next grade (the ride you just fetched), the boss (VGFIX_RIDE_FIRST), the first unit of the grade
-- after that, sentinels, heals, the first grade 3; remove spare copies and plain grade 1-2s first. Steep weights (the game draws by
-- weight): 1000 / 100 / 10 / 1 by rank, so the two lowest keep scores go.
local function fix()
  local n = LuaCardList.GetSize()
  if n < 3 then return end
  local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local seen, score = {}, {}
  for i = 0, n - 1 do
    local id, g = LuaCardList.GetCardId(i), LuaCardList.GetGrade(i)
    local first = not seen[g]
    seen[g] = true
    local s = 30 + g
    if VGFIX_RIDE_FIRST and VGFIX_RIDE_FIRST[id] then s = seen["boss"] and 60 or 98; seen["boss"] = true
    elseif g == vg + 1 and first then s = 99
    elseif g == vg + 2 and g <= 3 and first then s = 93
    elseif LuaCardList.IsSentinel(i) then s = 90
    elseif LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal then s = 85
    elseif g >= 3 then s = first and 88 or 45
    elseif g == 0 then s = 50 end
    score[#score + 1] = {i = i, s = s}
  end
  table.sort(score, function(a, b) if a.s ~= b.s then return a.s < b.s end return a.i < b.i end)
  for r, x in ipairs(score) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

-- 2026-12-04: the game re-runs this file in the same Lua state each think and AI 0099 never redefines this hook (ai_debug makes
-- it once), so wrap the first-run hook once per state (as stand_rested.lua), not last think's wrapper.
-- shortcut: assumes the AI's game chunk does not define FightLuaUpdate_GAssistRemove itself (true for base-0099 AIs).
__vgfix_gassist_base = __vgfix_gassist_base or FightLuaUpdate_GAssistRemove
local cur = __vgfix_gassist_base
if type(cur) == "function" then
  __vgfix_gassist_keep = function(...)
    pcall(cur, ...)
    pcall(fix)
    pcall(function()                              -- a forced pick: never leave the game with nothing weighted
      local n, sum = LuaCardList.GetSize(), 0
      for i = 0, n - 1 do sum = sum + math.max(0, LuaCardList.GetWeight(i)) end
      if sum == 0 then for i = 0, n - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_GAssistRemove = __vgfix_gassist_keep
end
