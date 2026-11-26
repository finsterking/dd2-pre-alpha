-- Ride the next grade (2026-11-24, coach: Leon 721 rides Light Signals Penguin Soldier at grade 2 time x11, Harvey 293
-- rides a grade 1 (Wyvern Guard Guld / Stormy) as the grade 2 ride x8). With a vanguard below grade 3 and a unit of the
-- next grade among the ride choices, only next-grade units keep a weight (+1000 on top of the AI's own); lower or same
-- grade choices go to 0. Grade 3 vanguards are left to the AI (no_reride3 handles them). No position check: vintage ride
-- choices are hand cards, and the game's Ride list position is not proven to read ePosition_Hand.
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_ride_grade then
  __vgfix_ride_grade = function(...)
    cur(...)
    pcall(function()
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      if vg >= 3 then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) == vg + 1 then any = true break end
      end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) == vg + 1 then
          LuaCardList.SetWeight(i, math.max(0, LuaCardList.GetWeight(i)) + 1000)
        else
          LuaCardList.SetWeight(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_ride_grade
end
