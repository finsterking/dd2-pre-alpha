-- Build columns like a player, v2 (2026-12-02). v1 (column_call.lua: every booster to any empty back circle, attackers
-- forced front) LOST on the 862-list test (Blau 754 -> 721, z -3.3; Big Belly 664 -> 642): it parked boosters behind EMPTY
-- front circles (they boost nothing) and took front attackers away from restand decks. v2 only fixes the user's case (Coel
-- 5000 called to a front circle while a booster spot behind a real attacker was free): a main-phase booster (Boost skill,
-- grade 0 / 1, power <= 7000) goes to an empty back circle that has something to boost - behind the vanguard first, then
-- behind an occupied front circle. No such circle: the AI's own answer stands. Attackers are left to the AI.
local IN_FRONT = {[ePosition_RearguardCircle_LB] = ePosition_RearguardCircle_LF,
                  [ePosition_RearguardCircle_RB] = ePosition_RearguardCircle_RF}

local function fix()
  if not LuaCard.IsExist(eLuaCard_TmpCallCard) then return end
  if not (LuaCard.IsSkill(eLuaCard_TmpCallCard, eSkillKind_Boost) and LuaCard.GetGrade(eLuaCard_TmpCallCard) <= 1
          and LuaCard.GetPower(eLuaCard_TmpCallCard) <= 7000) then return end
  local s, top = {}, 0
  for i = 0, PosList.GetSize() - 1 do
    local p, v = PosList.Get(i), 0
    if PosCardList.GetSize(p) == 0 then
      if p == ePosition_RearguardCircle_CB then v = 1000
      elseif IN_FRONT[p] and PosCardList.GetSize(IN_FRONT[p]) > 0 then v = 900 end
    end
    s[i] = v
    if v > top then top = v end
  end
  if top == 0 then return end
  for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, s[i] == top and 1000 or 0) end
end

local cur = FightLuaUpdate_Call_Position
if type(cur) == "function" and cur ~= __vgfix_column_call2 then
  __vgfix_column_call2 = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Call_Position = __vgfix_column_call2
end
