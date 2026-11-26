-- CPU G guard (user 2026-11-23: "want it to know how to g-guard"). Ours: the 3DS G game had no G guardians.
-- The engine (gunits.c gp_cpu_offer, Tristen's pack vt73+) re-fires event 311 for a CPU defender once per guard step, before
-- its guard select: each G guardian's call row (AUTO, cost usually "discard a heal") waits in FightLuaUpdate_AutoAbility. A
-- costed AUTO with weight <= 0 is dropped (auto_ability_exe_20261115.md), so this decides: take a G guardian when the attack
-- on the vanguard would hit and the hit would leave us at VGFIX_GGUARD_AT damage or more (default 4), or at any damage when it
-- would lose. The G guardian's shield (15000+) then stands on GC before the hand guard select, which counts it.
-- Unite (G-BT07 Gold Paladin): a G guardian is a call to GC, so it also turns on "called two or more" skills (Marcia).
local AT = VGFIX_GGUARD_AT or 4

local function wanted()
  if not (LuaCard.IsExist(eLuaCard_Attacker) and LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival) then return false end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return false end
  local atk, tgt = LuaCard.GetPower(eLuaCard_Attacker), LuaCard.GetPower(eLuaCard_Target)
  if atk < tgt then return false end                                   -- misses already
  local after = Fight.GetDamageNum() + math.max(1, LuaCard.GetCritical(eLuaCard_Attacker))
  return after >= Fight.GetLoseDamageNum() or after >= AT
end

local function decide()
  local want = wanted()
  for i = 0, AbilityList.GetSize() - 1 do
    if AbilityList.GetCurrentPosition(i) == ePosition_GenerationZone then
      AbilityList.SetWeight(i, want and 100 or 0)
    elseif VGFIX_GUARD_AUTO and VGFIX_GUARD_AUTO[AbilityList.GetCardId(i)] == AbilityList.GetAbilityIdx(i) then
      AbilityList.SetWeight(i, want and 100 or 0)      -- the vanguard's own guard-step skill (Gurguit GB2): same rule
    end
  end
end

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_gguard then
  __vgfix_gguard = function(...)
    local r = table.pack(cur(...))
    pcall(decide)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_AutoAbility = __vgfix_gguard
end
