-- Unite (G-BT07 Gold Paladin; user 2026-11-23: "a smart ai that also understands unite"). Unite skills work once two or more
-- cards were called to RC / GC this turn; the game only lists such an ACT once that holds. Some pay off per rear-guard
-- (Sunrise Ray Radiant Sword, Gurguit: +5000 for each of your rear-guards, then +5000 to up to five rear-guards), so using
-- them on the second call wastes the circles still empty. VGFIX_UNITE_LAST = {[card id] = true}: their ACT waits (weight 0)
-- while a rear-guard circle is empty and the hand still holds a unit to call there; then the AI's own weight stands.
local function hand_has_unit()
  local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    local g = PosCardList.GetGrade(ePosition_Hand, j)
    if g >= 1 and g <= vg and not PosCardList.IsSentinel(ePosition_Hand, j) then return true end
  end
  return false
end

local function hold()
  if not VGFIX_UNITE_LAST then return end
  local wait = Fight.GetEmptyRearguardCircleNum() > 0 and hand_has_unit()
  for i = 0, AbilityList.GetSize() - 1 do          -- 2026-11-23: offered = Unite is on; once the board is set it is always
    if VGFIX_UNITE_LAST[AbilityList.GetCardId(i)] then AbilityList.SetWeight(i, wait and 0 or 1000) end   -- used (the AI scored it 0)
  end
end

local cur = FightLuaUpdate_StartupAbility
if type(cur) == "function" and cur ~= __vgfix_unite then
  __vgfix_unite = function(...)
    local r = table.pack(cur(...))
    pcall(hold)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_StartupAbility = __vgfix_unite
end
