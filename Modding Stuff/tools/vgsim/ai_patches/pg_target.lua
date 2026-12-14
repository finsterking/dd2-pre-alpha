-- Perfect guard protects the attacked unit (2026-12-04, the user in game: "when they use their new pgs they're not selecting
-- anything to defend so they take the damage"; replay 20261204-165938, Big Belly 6724 T12: Revision Scientist, Delibelly's
-- "choose one of your units, it cannot be hit" weighted the attacked vanguard Talented Rhinos 12 and the back-row booster
-- Mikesaburo 17 (x2), so the game drew the booster twice and the vanguard took the hit).
-- Rule: OUR ability choosing among OUR units on the field during the RIVAL's turn, with the attacked unit in the list -> the
-- attacked unit 1000, the rest 0. A list without it (G guardian "choose one of your rear-guards" while the vanguard is attacked)
-- is left to the AI. List last in the stack (after pick_fix / upto_pick).
local FIELD = {[ePosition_VanguardCircle] = true, [ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_LB] = true,
               [ePosition_RearguardCircle_RF] = true, [ePosition_RearguardCircle_RB] = true,
               [ePosition_RearguardCircle_CB] = true, [ePosition_GuardianCircle] = true}

local function fix()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival or Fight.GetTurnSide() ~= eSide_Rival then return end
  if not LuaCard.IsExist(eLuaCard_Target) or LuaCard.GetSide(eLuaCard_Target) == eSide_Rival then return end
  local vg = LuaCard.IsVanguard(eLuaCard_Target)
  local tpos = not vg and LuaCard.GetCurrentPosition(eLuaCard_Target)
  local n, hit = LuaCardList.GetSize(), nil
  if n < 2 then return end
  for i = 0, n - 1 do
    local p = LuaCardList.GetCurrentPosition(i)
    if LuaCardList.GetSide(i) == eSide_Rival or not FIELD[p] then return end
    if hit == nil and (vg and p == ePosition_VanguardCircle or not vg and p == tpos) then hit = i end
  end
  if hit == nil then return end
  for i = 0, n - 1 do LuaCardList.SetWeight(i, i == hit and 1000 or 0) end
end

local cur = FightLuaUpdate_AbilityTarget
if type(cur) == "function" and cur ~= __vgfix_pg_target then
  __vgfix_pg_target = function(...) pcall(cur, ...) pcall(fix) end
  FightLuaUpdate_AbilityTarget = __vgfix_pg_target
end
