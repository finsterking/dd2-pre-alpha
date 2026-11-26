-- GoldenKnight: keep the Stride cost. With a grade 2+ vanguard, the last grade 3 in hand is not called to a rear-guard circle
-- (2026-11-23 play test: the CPU called its only grade 3 and could not Stride next turn).
local cur = FightLuaUpdate_Call_Card
if type(cur) == "function" and cur ~= __vgfix_gk_call then
  __vgfix_gk_call = function(...)
    cur(...)
    pcall(function()
      if PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 2 then return end
      local g3 = 0
      for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
        if PosCardList.GetGrade(ePosition_Hand, j) == 3 then g3 = g3 + 1 end
      end
      if g3 ~= 1 then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) == 3 then LuaCardList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_Call_Card = __vgfix_gk_call
end
