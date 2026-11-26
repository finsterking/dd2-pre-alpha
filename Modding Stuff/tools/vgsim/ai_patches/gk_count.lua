-- Count the opponent's triggers like a player: once 14 of their 16 are in the open (drop, damage, guardian circle, soul),
-- a drive check will not save the attack, so a guard that already stops it needs no trigger to spare: the rest of the answer
-- is cleared at margin 0 (guard_enough5 keeps 5000 for one trigger).
local ZONES = {ePosition_DropZone, ePosition_DamageZone, ePosition_GuardianCircle, ePosition_Soul}
local function seen()
  local n = 0
  for _, z in ipairs(ZONES) do
    for j = 0, RPosCardList.GetSize(z) - 1 do
      local t = RPosCardList.GetTriggerKind(z, j)
      if t and t ~= 0 and t ~= eTriggerKind_None then n = n + 1 end
    end
  end
  return n
end
local function fix()
  if seen() < 14 then return end
  if LuaCard.GetPower(eLuaCard_Target) <= LuaCard.GetPower(eLuaCard_Attacker) then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 then LuaCardList.SetWeight(i, 0) end
  end
end
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_gk_count then
  __vgfix_gk_count = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_gk_count
end
