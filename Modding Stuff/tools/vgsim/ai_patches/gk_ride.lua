-- GoldenKnight (Tristen 297): ride like its player. Gurguit (VGFIX_RIDE_FIRST) is the grade 3 to ride (its GB2 skill, Scarface
-- Lion and Henrinus need a Gurguit vanguard); with a grade 3 vanguard, only Gurguit over a non-Gurguit one, and only with 5+
-- cards in hand (a re-ride spends a card the Stride cost and the guard need).
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_gk_ride then
  __vgfix_gk_ride = function(...)
    cur(...)
    pcall(function()
      local first = VGFIX_RIDE_FIRST or {}
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      local vg_first = first[PosCardList.GetCardId(ePosition_VanguardCircle, 0)]
      local hand = PosCardList.GetSize(ePosition_Hand)
      for i = 0, LuaCardList.GetSize() - 1 do
        local is_first = first[LuaCardList.GetCardId(i)]
        if vg >= 3 then
          if LuaCardList.GetGrade(i) >= 3 and not (is_first and not vg_first and hand >= 5) then LuaCardList.SetWeight(i, 0) end
        elseif vg == 2 and is_first and LuaCardList.GetWeight(i) > 0 then
          LuaCardList.SetWeight(i, LuaCardList.GetWeight(i) + 1000)
        end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_gk_ride
end
