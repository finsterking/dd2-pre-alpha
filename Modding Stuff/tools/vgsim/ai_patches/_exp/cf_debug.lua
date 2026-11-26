-- Call an attacker to an empty front circle (2026-11-15; the twin of boost_vanguard.lua).
-- The learn notebooks' costliest unfixed main-phase note: "end main phase, better call to front" (130 games over 12
-- vintage decks). The CPU keeps grade 2 / 3 units in hand and attacks with fewer columns. When it is about to end its
-- main phase (SelectMainPhase answers Move with no move planned and no card weighted), a front rear-guard circle is
-- empty and it holds 5+ cards (2+ when the opponent is at 4+ damage), it calls one attacker there: grade 2+ of the
-- vanguard's grade or lower, not a perfect
-- guard; grade 3 (shield 0) before grade 2, then the highest power. The circle with a booster behind it goes first.
local function pick_attacker()
  local pos
  for _, p in ipairs({{ePosition_RearguardCircle_LF, ePosition_RearguardCircle_LB},
                      {ePosition_RearguardCircle_RF, ePosition_RearguardCircle_RB}}) do
    if PosCardList.GetSize(p[1]) == 0 and (pos == nil or PosCardList.GetSize(p[2]) > 0) then pos = p[1] end
  end
  local hand = PosCardList.GetSize(ePosition_Hand)
  -- the coach's cases are mostly late: the opponent at 4-5 damage, where one more attacker can end the fight
  if pos == nil or hand < 2 or (hand < 5 and RFight.GetDamageNum() < 4) then return nil end
  local vg_grade = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local best, best_score
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    local g = LuaCardList.GetGrade(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand and g >= 2
        and g <= vg_grade and not LuaCardList.IsSentinel(i) then
      local score = -LuaCardList.GetShield(i) * 10 + LuaCardList.GetPower(i)
      if best == nil or score > best_score then best, best_score = id, score end
    end
  end
  return best, pos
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
  if cur and cur ~= _G["__vgfix_cf_" .. name] then
    local w = function(...)
      cur(...)
      pcall(after)
    end
    _G["__vgfix_cf_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __cf_n = (__cf_n or 0) + 1
  __cf_t = tostring(__vgfix_main_type) .. "/" .. tostring(Gro_CallPos)
  __vgfix_call_front = nil
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end          -- a real Move is planned
  -- no "no card weighted" gate (boost_vanguard has one): the hand comes with the call table's weights already set
  __cf_m = (__cf_m or 0) + 1
  local id, pos = pick_attacker()
  if id then __cf_p = (__cf_p or 0) + 1 end
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCardId(i) == id then LuaCardList.SetWeight(i, 100) break end
  end
  __vgfix_call_front = {id, pos}
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_call_front then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_call_front[1]
    LuaCardList.SetWeight(i, hit and 100 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_call_front then return end
  for i = 0, PosList.GetSize() - 1 do
    PosList.SetWeight(i, PosList.Get(i) == __vgfix_call_front[2] and 100 or 0)
  end
  __vgfix_call_front = nil
end)
