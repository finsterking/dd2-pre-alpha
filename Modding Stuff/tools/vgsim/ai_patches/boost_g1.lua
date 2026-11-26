-- Boost the vanguard with a grade 1+ unit only (variant of boost_vanguard.lua: grade 0s, mostly triggers, stay in hand
-- as shields).
-- Found by the look-ahead coach (2026-11-07): the CPU keeps its grade 0 / 1 units in hand as shields and ends its main
-- phase with the circle behind its vanguard empty, so the vanguard attacks without a boost (e.g. Phantom Blaster
-- Overlord with 8 cards in hand). When the CPU is about to end its main phase (SelectMainPhase answers Move with no
-- move planned and no card weighted) and that circle is empty, it calls one booster there instead: a Boost unit of the
-- vanguard's grade or lower, not a perfect guard, only with 5+ cards in hand; grade 1 before grade 0, then the smallest
-- shield. Call_Card / Call_Position then answer that card and that circle.
local function pick_booster()
  if PosCardList.GetSize(ePosition_RearguardCircle_CB) > 0 then return nil end
  if PosCardList.GetSize(ePosition_Hand) < 5 then return nil end
  local vg_grade = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local best, best_score
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand
        and LuaCardList.IsSkill(i, eSkillKind_Boost) and not LuaCardList.IsSentinel(i)
        and LuaCardList.GetGrade(i) <= vg_grade and LuaCardList.GetGrade(i) >= 1 then
      local score = LuaCardList.GetGrade(i) * 100000 - LuaCardList.GetShield(i) + LuaCardList.GetPower(i) / 10
      if best == nil or score > best_score then best, best_score = id, score end
    end
  end
  return best
end

if not rawget(Command, "__vgfix_type") then          -- remember the type the CPU chose (once per Lua state)
  local set = Command.SelectMainPhaseType
  rawset(Command, "__vgfix_type", true)
  Command.SelectMainPhaseType = function(t, ...)
    __vgfix_main_type = t
    return set(t, ...)
  end
end

local function wrap(name, after)
  local cur = _G[name]
  if cur and cur ~= _G["__vgfix_wrap_" .. name] then
    local w = function(...)
      cur(...)
      local ok, err = pcall(after)
    end
    _G["__vgfix_wrap_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __vgfix_call_bc = nil
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end          -- a real Move is planned
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
  end
  local id = pick_booster()
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCardId(i) == id then LuaCardList.SetWeight(i, 100) break end
  end
  __vgfix_call_bc = id
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_call_bc then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_call_bc
    LuaCardList.SetWeight(i, hit and 100 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_call_bc then return end
  for i = 0, PosList.GetSize() - 1 do
    PosList.SetWeight(i, PosList.Get(i) == ePosition_RearguardCircle_CB and 100 or 0)
  end
  __vgfix_call_bc = nil
end)
