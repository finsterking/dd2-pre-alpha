-- Keep enough shield in hand (ported 2026-11-13 from the Super mod's AI, aigood.lua agNeedForGuard; user has the OK to use it).
-- In the main phase the CPU does not call a unit from hand when the shield left in hand would drop below what its damage
-- needs: 10000 at 3 damage, 20000 at 4, 25000 at 5 (a sentinel in hand counts 15000). Below 3 damage, or when the
-- opponent sits at 5 damage while the CPU has 4 or fewer, it calls as before (the Super mod's own exceptions).
local NEED = {[3] = 10000, [4] = 20000, [5] = 25000}

function __vgfix_keep_guard(i)
  if LuaCardList.GetCurrentPosition(i) ~= ePosition_Hand or LuaCardList.GetWeight(i) <= 0 then return end
  if LuaCardList.GetCardKind(i) ~= eCardKind_Unit then return end
  local d, rd = Fight.GetDamageNum() or 0, (RFight and RFight.GetDamageNum and RFight.GetDamageNum()) or 0
  if d > 5 then d = 5 end
  local need = NEED[d]
  if need == nil or (rd >= 5 and d <= 4) then return end
  local sh = LuaCardList.GetShield(i) or 0
  if sh < 10000 then return end                              -- calling a no-shield card costs no defence
  local sum, sent = 0, false
  for k = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.IsSentinel(ePosition_Hand, k) == true then sent = true
    else sum = sum + (PosCardList.GetShield(ePosition_Hand, k) or 0) end
  end
  if sent then need = need - 15000 end
  if sum - sh < need then LuaCardList.SetWeight(i, 0) end
end

local cur = MainPhaseUseCardSelect_Special
if type(cur) == "function" and cur ~= __vgfix_keep_guard_wrapper then
  __vgfix_keep_guard_wrapper = function(targetEnum, targetIdx, ...)
    cur(targetEnum, targetIdx, ...)
    pcall(__vgfix_keep_guard, targetIdx)
  end
  MainPhaseUseCardSelect_Special = __vgfix_keep_guard_wrapper
end
