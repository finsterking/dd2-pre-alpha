-- Fill the board before attacking (2026-11-23 coach on GoldenKnight: the most frequent finding, 10 of ~60, was "end main
-- phase" where a call was better: empty circles with 3-8 cards in hand at 3+ damage). Same mechanism as boost_vanguard.lua:
-- when the CPU is about to end its main phase with nothing planned, a grade 3 vanguard and VGFIX_FILL_HAND+ cards in hand
-- (default 4), it calls one more unit: an attacker (grade 2+, highest power) to an empty front circle, else a booster
-- (grade 0 / 1, smallest shield) to an empty back circle. Never a sentinel, a heal (G guardian cost) or the last grade 3
-- (Stride cost). One call per offer; the game asks again, so the board fills one unit at a time.
local FRONT = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}
local BACK = {ePosition_RearguardCircle_CB, ePosition_RearguardCircle_LB, ePosition_RearguardCircle_RB}

local function empty(list)
  for _, p in ipairs(list) do if PosCardList.GetSize(p) == 0 then return p end end
end

local function pick()
  if PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 3 then return end
  if PosCardList.GetSize(ePosition_Hand) < (VGFIX_FILL_HAND or 4) then return end
  local front, back = empty(FRONT), empty(BACK)
  if not front and not back then return end
  local g3 = 0
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetGrade(ePosition_Hand, j) == 3 then g3 = g3 + 1 end
  end
  local best, score, where
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand and not LuaCardList.IsSentinel(i)
        and LuaCardList.GetTriggerKind(i) ~= eTriggerKind_Heal then
      local g = LuaCardList.GetGrade(i)
      local s, w
      if front and g >= 2 and g <= 3 and not (g == 3 and g3 <= 1) then
        s, w = 100000 + LuaCardList.GetPower(i), front
      elseif back and g <= 1 and LuaCardList.IsSkill(i, eSkillKind_Boost) then
        s, w = 50000 - LuaCardList.GetShield(i) + g * 100, back
      end
      if s and (best == nil or s > score) then best, score, where = id, s, w end
    end
  end
  return best, where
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
  if cur and cur ~= _G["__vgfix_fill_" .. name] then
    local w = function(...) cur(...) pcall(after) end
    _G["__vgfix_fill_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __vgfix_fill_id, __vgfix_fill_pos = nil, nil
  if __vgfix_call_bc then return end                                              -- boost_vanguard already planned a call
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end          -- a real Move is planned
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
  end
  local id, where = pick()
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCardId(i) == id then LuaCardList.SetWeight(i, 100) break end
  end
  __vgfix_fill_id, __vgfix_fill_pos = id, where
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_fill_id then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_fill_id
    LuaCardList.SetWeight(i, hit and 100 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_fill_id then return end
  for i = 0, PosList.GetSize() - 1 do
    PosList.SetWeight(i, PosList.Get(i) == __vgfix_fill_pos and 100 or 0)
  end
  __vgfix_fill_id, __vgfix_fill_pos = nil, nil
end)
