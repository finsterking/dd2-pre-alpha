-- Take early damage like a player: while a hit leaves us at 3 damage or less, no guard from hand against a critical-1 attack on
-- the vanguard (damage is counter blast; the hand is for Stride and the late turns).
local function fix()
  if not LuaCard.IsVanguard(eLuaCard_Target) then return end
  local crit = math.max(1, LuaCard.GetCritical(eLuaCard_Attacker))
  if crit > 1 or Fight.GetDamageNum() + crit > (VGFIX_EARLY_DAMAGE or 3) then return end
  for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
end
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_gk_early then
  __vgfix_gk_early = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_gk_early
end
