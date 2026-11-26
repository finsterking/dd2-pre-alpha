-- A perfect guard already stops the attack: no more guardians on top of it (2026-11-23 GoldenKnight play test: a sentinel
-- plus four more cards on one 31000 attack; guard_enough5 compares powers, which a "cannot be hit" does not change). Also, in
-- one answer, a chosen sentinel goes alone.
local function fix()
  for j = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    if PosCardList.IsSentinel(ePosition_GuardianCircle, j) then
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
      return
    end
  end
  local pg
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.IsSentinel(i) then pg = i break end
  end
  if pg then
    for i = 0, LuaCardList.GetSize() - 1 do if i ~= pg then LuaCardList.SetWeight(i, 0) end end
    Command.SetSelectNum(1)
  end
end
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_gk_guard_pg then
  __vgfix_gk_guard_pg = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_gk_guard_pg
end
