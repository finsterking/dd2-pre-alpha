-- Take or guard by damage budget (2026-12-04, Commander: Super mod AI write-up port_to_ours.md #2, agVgProb / verdict, as our own
-- patch). A player takes early vanguard hits and saves the hand: before guarding the VANGUARD, count the hits still coming this turn
-- (this attack + every STANDING rival front unit; a vanguard hit counts critical + 0.3 for its drive), budget = lose - 1 - damage - 0.4.
-- Take the hits that would cost the most shield to stop while the budget lasts; if this attack is one of them, no guard now.
-- Only when the AI wanted to guard and the attack hits as things stand; at lose-2+ damage the budget is below one hit, so it never
-- takes a hit that loses. Rear-guard targets are untouched. Counted in __vgfix_guard_take_n (debug).
__vgfix_guard_take_n = __vgfix_guard_take_n or 0
local FRONT = {ePosition_VanguardCircle, ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}

local function decide()
  if not (LuaCard.IsExist(eLuaCard_Attacker) and LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival) then return end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return end
  local any = false
  for i = 0, LuaCardList.GetSize() - 1 do if LuaCardList.GetWeight(i) > 0 then any = true end end
  if not any then return end
  local def = LuaCard.GetPower(eLuaCard_Target)
  local apow = LuaCard.GetPower(eLuaCard_Attacker)
  if apow < def then return end                                   -- misses already
  local budget = Fight.GetLoseDamageNum() - 1 - Fight.GetDamageNum() - 0.4
  local function dmg(vc, crit) return math.max(1, crit) + (vc and 0.3 or 0) end
  local hits = {{cost = apow - def + 1, d = dmg(LuaCard.IsVanguard(eLuaCard_Attacker), LuaCard.GetCritical(eLuaCard_Attacker)), me = true}}
  for _, pos in ipairs(FRONT) do                                  -- the rival's other attacks still to come (standing front units)
    if RPosCardList.GetSize(pos) > 0 and RPosCardList.IsStand(pos, 0) then
      local p = RPosCardList.GetPower(pos, 0)
      if p >= def then
        hits[#hits + 1] = {cost = p - def + 1, d = dmg(pos == ePosition_VanguardCircle, RPosCardList.GetCritical(pos, 0))}
      end
    end
  end
  table.sort(hits, function(a, b) if a.cost ~= b.cost then return a.cost > b.cost end return a.me == true end)
  local used = 0
  for _, h in ipairs(hits) do                                     -- the dearest to stop first, while the budget lasts
    if used + h.d <= budget then
      used = used + h.d
      if h.me then
        for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
        __vgfix_guard_take_n = __vgfix_guard_take_n + 1
        return
      end
    end
  end
end

local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_guard_take then
  __vgfix_guard_take = function(...)
    local r = table.pack(cur(...))
    pcall(decide)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Guard = __vgfix_guard_take
end
