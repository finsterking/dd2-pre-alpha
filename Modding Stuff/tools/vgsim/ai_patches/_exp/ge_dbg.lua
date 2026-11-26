-- Stop guarding once the attack is already stopped (vintage; found by the look-ahead coach 2026-11-10 on Misaki 173,
-- Reverse Kai 290, Harvey 293): the game calls Guard again after each guardian, and at 4-5 damage the CPU kept adding a
-- perfect guard or another shield to an attack that could not hit (or that its guardians already stopped), then had no hand for the next turn.
-- When the defender's power (guardians included, exe 0x1401173e0) beats the attacker's with every drive trigger still to
-- come (vanguard attacker: two drive checks, 5000 each), the answer is cleared: no more guardians.
function __vgfix_guard_enough()
  local margin = 0
  if LuaCard.IsVanguard(eLuaCard_Attacker) then margin = 10000 end   -- twin drive (Fight.GetDriveCheckNum = checks done)
  if LuaCard.GetPower(eLuaCard_Target) <= LuaCard.GetPower(eLuaCard_Attacker) + margin then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 then LuaCardList.SetWeight(i, 0) end
  end
end

if FightLuaUpdate_Guard and FightLuaUpdate_Guard ~= __vgfix_guard_enough_wrapper then
  local orig = FightLuaUpdate_Guard
  __vgfix_guard_enough_wrapper = function(...)
    orig(...)
    local ok, e = pcall(__vgfix_guard_enough); print("GE", ok, e, LuaCard.GetPower(eLuaCard_Target), LuaCard.GetPower(eLuaCard_Attacker), LuaCard.IsVanguard(eLuaCard_Attacker))
  end
  FightLuaUpdate_Guard = __vgfix_guard_enough_wrapper
end
