-- Push damage like the deck's players ("prioritize dealing damage", 2016 write-ups): the opponent's vanguard is the target
-- whenever it can be attacked. VGFIX_FACE_FROM = opponent damage from which this holds (default 0 = always; 4 = only to close
-- out a fight).
local function face()
  if RFight.GetDamageNum() < (VGFIX_FACE_FROM or 0) then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.IsVanguard(i) then
      for j = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(j, j == i and 1000 or 0) end
      return
    end
  end
end
local cur = FightLuaUpdate_Target
if type(cur) == "function" and cur ~= __vgfix_gk_face then
  __vgfix_gk_face = function(...) cur(...) pcall(face) end
  FightLuaUpdate_Target = __vgfix_gk_face
end
