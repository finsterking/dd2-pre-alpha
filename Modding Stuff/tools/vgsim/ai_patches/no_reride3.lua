-- No re-ride at grade 3: with a grade 3+ vanguard, riding another grade 3 from hand only spends a card (vgsim.learn
-- 2026-11-11, 296 Yggdrasil: "ride, better no ride" in 15 of 40 games, late turns). All grade 3+ ride weights -> 0 =
-- the CPU passes the ride (unless a ride-deck card or a lower grade is still weighted).
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_no_reride3_wrapper then
  __vgfix_no_reride3_wrapper = function(...)
    cur(...)
    pcall(function()
      if PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 3 then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) >= 3 then LuaCardList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_no_reride3_wrapper
end
