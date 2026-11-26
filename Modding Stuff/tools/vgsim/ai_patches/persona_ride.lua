-- Persona ride: riding a card from hand with the vanguard's own name (Persona Ride on both) draws cards and gives the
-- front row +10000. The ride list is weighted from the table; make a hand card with the vanguard's card id the top pick.
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_persona_wrapper then
  __vgfix_persona_wrapper = function(...)
    cur(...)
    pcall(function()
      local vg = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetCardId(i) == vg and LuaCardList.GetCurrentPosition(i) == ePosition_Hand then
          LuaCardList.SetWeight(i, 500)
        end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_persona_wrapper
end
