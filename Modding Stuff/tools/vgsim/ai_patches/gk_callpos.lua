-- NOT SHIPPED (2026-11-24: mirror 68 % vs 64 %, CPU decks 78 % vs 73 %, but 844 fights vs all deck lists 628 vs 626 = no gain).
-- GoldenKnight: a unit called by a skill goes to an empty circle that fits it (2026-11-23, look-ahead room run: of 96
-- corrected skill calls 52 were "front right" where an empty circle elsewhere was better). Grade 2+ / no Boost: an empty
-- front circle; Boost units: an empty back circle, behind the vanguard first. While a circle is empty no unit is called
-- over. No empty circle among the choices: the AI's own answer stands. Lookups only.
local function fix()
  if not LuaCard.IsExist(eLuaCard_TmpCallCard) then return end
  local boost = LuaCard.IsSkill(eLuaCard_TmpCallCard, eSkillKind_Boost) and LuaCard.GetGrade(eLuaCard_TmpCallCard) <= 1
  local s, any = {}, false
  for i = 0, PosList.GetSize() - 1 do
    local p = PosList.Get(i)
    if PosCardList.GetSize(p) == 0 and ReturnPosList.GetIndex(p) < 0 then
      local front = p == ePosition_RearguardCircle_LF or p == ePosition_RearguardCircle_RF
      s[i] = (front ~= boost) and ((p == ePosition_RearguardCircle_CB) and 1000 or 900) or 30
      any = true
    else
      s[i] = 0
    end
  end
  if not any then return end
  local top = 0
  for i = 0, PosList.GetSize() - 1 do if s[i] > top then top = s[i] end end
  for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, s[i] == top and 1000 or 0) end
end
local cur = FightLuaUpdate_AbilityCall_Position
if type(cur) == "function" and cur ~= __vgfix_gk_callpos then
  __vgfix_gk_callpos = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_AbilityCall_Position = __vgfix_gk_callpos
end
