-- Ride the boss as the grade 3 (2026-12-03 watch pass, Leon 720 x3 of 4: "rides Storm Rider, Diamantes" holding two Blue Storm
-- Dragon, Maelstrom; Diamantes' skill works only on a rear-guard circle and the 9000 vanguard missed). gk_ride adds 1000 to the boss
-- only when the AI already weighted it; ride_grade then adds 1000 to every grade 3, so the game's weighted draw is near a coin flip.
-- Rule: with a grade 2 vanguard and a VGFIX_RIDE_FIRST card among the ride choices, that card gets a weight no other choice comes
-- near (the game draws by weight). List after ride_grade.
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_ride_boss then
  __vgfix_ride_boss = function(...)
    cur(...)
    pcall(function()
      local first = VGFIX_RIDE_FIRST
      if not first or PosCardList.GetGrade(ePosition_VanguardCircle, 0) ~= 2 then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if first[LuaCardList.GetCardId(i)] then LuaCardList.SetWeight(i, 100000) end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_ride_boss
end
