VGFIX_ARMED_MODE = 2
-- Armed Arms (DZ-BT12/028 id 18228, DZ-BT12/051 id 18251; +12000 since 2026-11-13) have no boost: only a front-row Armed Arms attacks, and
-- Grand Arms attaches them / moves them back to RC as stand. The generic AI calls the grade 1 boosters first (they
-- take both front circles, ComPrioList call order) and then weights the back row for an Armed Arms (BL 53, BR 50).
-- 1) Call_Card: an Armed Arms in hand is called first (weight 150).
-- 2) Call_Position / AbilityCall_Position: front circles for an Armed Arms (FL 120, FR 110, back 20, BC 10).
local ARMED = {[18228] = true, [18251] = true}
local MODE = VGFIX_ARMED_MODE or 3
local function wrap(name, fn)
  local key = "__vgfix_armed_" .. name
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G[key] then
    _G[key] = function(...)
      cur(...)
      pcall(fn, ...)
    end
    _G[name] = _G[key]
  end
end
if MODE == 1 or MODE == 3 then
  wrap("FightLuaUpdate_Call_Card", function()
    for i = 0, LuaCardList.GetSize() - 1 do
      if ARMED[LuaCardList.GetCardId(i)] then LuaCardList.SetWeight(i, 150) end
    end
  end)
end
if MODE == 2 or MODE == 3 then
  local function front_first()
    local ok, id = pcall(function() return LuaCard.GetCardId(eLuaCard_TmpCallCard) end)
    if not ok or not ARMED[id] then return end
    for i = 0, PosList.GetSize() - 1 do
      local p = PosList.Get(i)
      local w = 1
      if p == ePosition_RearguardCircle_LF then w = 120
      elseif p == ePosition_RearguardCircle_RF then w = 110
      elseif p == ePosition_RearguardCircle_LB or p == ePosition_RearguardCircle_RB then w = 20
      elseif p == ePosition_RearguardCircle_CB then w = 10 end
      PosList.SetWeight(i, w)
    end
  end
  wrap("FightLuaUpdate_Call_Position", front_first)
  wrap("FightLuaUpdate_AbilityCall_Position", front_first)
end
