do local __vgfix_patch = function()
VGFIX_PICK = {[19112] = {[1] = "self"}}
-- Picks for abilities whose choice the generic AI scores all 0 ("choose nothing"): the CPU paid or triggered the ability
-- and then took nothing. Found by scanning every vintage CPU deck (notes/ai_training_20261107.md). VGFIX_PICK comes from
-- the patch before this one: {[card id] = {[ability index] = "self" | "best"}}; "self" = the card itself (forerunner
-- calls), "best" = the highest grade offered (searches). Only the CPU's own abilities, only when nothing is weighted.
local P = VGFIX_PICK or {}

local function fix()
  local src = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
  local how = P[src] and P[src][Ability.GetAbilityIndex()]
  if not how or LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local best, best_grade
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 then
      if LuaCardList.GetWeight(i) > 0 then return end
      if how == "self" and id == src and best == nil then best = i end
      if how == "best" and (best == nil or LuaCardList.GetGrade(i) > best_grade) then
        best, best_grade = i, LuaCardList.GetGrade(i)
      end
    end
  end
  if best then LuaCardList.SetWeight(best, 100) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_pick_" .. name] then
    local w = function(...)
      cur(...)
      pcall(fix)
    end
    _G["__vgfix_pick_" .. name] = w
    _G[name] = w
  end
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Guard budget at 4 and 5 damage (variant of guard_budget.lua: at 4 damage one more hit is allowed, so the cards left
-- must stop all but one of the attacks still standing, the cheapest ones).
-- Found by the look-ahead coach (2026-11-07): at 5 damage the CPU guards a vanguard attack against two triggers
-- (e.g. 19000 vs 11000 guarded to 31000) and then has no shield for the rear-guard attacks still to come, and loses to
-- a 12000 attack it could have stopped. After the game's own Guard answer, this takes guardians back out of that answer
-- (never adds any) when the cards left in the list could not stop the attacks that are still standing: it keeps the
-- smallest part of the answer that stops this attack with one trigger to spare (vanguard attacks), else without.
local function shield_of(i)
  if LuaCardList.IsSentinel(i) then return 1000000 end
  return LuaCardList.GetShield(i)
end

local function covers(idx, needs)
  -- can the cards idx stop every attack in needs? A perfect guard stops one attack and costs a discard (another card
  -- of idx: a spare perfect guard first, else the smallest shield); shields cover the rest in steps of 5000.
  local sent, shields = 0, {}
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then sent = sent + 1 else shields[#shields + 1] = LuaCardList.GetShield(i) end
  end
  table.sort(shields)
  local left = {}
  for _, n in ipairs(needs) do left[#left + 1] = n end
  table.sort(left, function(a, b) return a > b end)
  for u = math.min(sent, #left), 0, -1 do
    if 2 * u <= #idx then
      local discards = math.max(0, u - (sent - u))
      local sum = 0
      for k = discards + 1, #shields do sum = sum + shields[k] end
      local want = 0
      for k = u + 1, #left do want = want + math.ceil(left[k] / 5000) * 5000 end
      if sum >= want then return true end
    end
  end
  return false
end

local function smallest_reaching(idx, target)
  -- the fewest / smallest cards of idx whose shields reach target (nil when they cannot)
  if target <= 0 then return {} end
  local one
  for _, i in ipairs(idx) do
    local s = shield_of(i)
    if s >= target and not LuaCardList.IsSentinel(i) and (one == nil or s < shield_of(one)) then one = i end
  end
  if one then return {one} end
  local sorted = {}
  for _, i in ipairs(idx) do if not LuaCardList.IsSentinel(i) then sorted[#sorted + 1] = i end end
  table.sort(sorted, function(a, b) return shield_of(a) > shield_of(b) end)
  local out, sum = {}, 0
  for _, i in ipairs(sorted) do
    out[#out + 1] = i
    sum = sum + shield_of(i)
    if sum >= target then return out end
  end
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then return {i} end
  end
  return nil
end

function __vgfix_guard_budget()
  local allowed = Fight.GetLoseDamageNum() - 1 - Fight.GetDamageNum()       -- hits that do not lose: 0 at 5 damage
  if allowed > 1 then return end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return end
  local n = LuaCardList.GetSize()
  local chosen, rest = {}, {}
  for i = 0, n - 1 do
    if LuaCardList.GetCurrentPosition(i) == ePosition_GenerationZone then return end   -- standard G guards: untested
    if LuaCardList.GetCardId(i) ~= -1 and LuaCardList.GetCardId(i) ~= 4294967295 then
      if LuaCardList.GetWeight(i) > 0 then chosen[#chosen + 1] = i else rest[#rest + 1] = i end
    end
  end
  if #chosen == 0 then return end
  local atk = LuaCard.GetPower(eLuaCard_Attacker)
  local def = LuaCard.GetPower(eLuaCard_Target)          -- with the guardians already placed (exe 0x1401173e0)
  local gc = 0
  for i = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    gc = gc + PosCardList.GetShield(ePosition_GuardianCircle, i)
  end
  local vg = def - gc
  local apos = LuaCard.GetCurrentPosition(eLuaCard_Attacker)
  local later = {}
  for _, pos in ipairs({ePosition_VanguardCircle, ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}) do
    if pos ~= apos and RPosCardList.GetSize(pos) > 0 and RPosCardList.IsStand(pos, 0) then
      local p = RPosCardList.GetPower(pos, 0)
      local back = Util.GetPositionToBackCircle(pos)
      if back ~= 0 and RPosCardList.GetSize(back) > 0 and RPosCardList.IsStand(back, 0)
          and RPosCardList.IsSkill(back, 0, eSkillKind_Boost) then
        p = p + RPosCardList.GetPower(back, 0)
      end
      if p >= vg then later[#later + 1] = p - vg + 1 end
    end
  end
  table.sort(later)
  while #later > 0 and allowed > 0 do                 -- the most expensive attacks are the ones let through
    table.remove(later)
    allowed = allowed - 1
  end
  if #later == 0 or covers(rest, later) then return end
  local need = atk - def + 1
  local levels = {need}
  if LuaCard.IsVanguard(eLuaCard_Attacker) then levels = {need + 5000, need} end
  for _, target in ipairs(levels) do
    local keep = smallest_reaching(chosen, target)
    if keep then
      local kept = {}
      for _, i in ipairs(keep) do kept[i] = true end
      local left = {}
      for _, i in ipairs(rest) do left[#left + 1] = i end
      for _, i in ipairs(chosen) do if not kept[i] then left[#left + 1] = i end end
      if covers(left, later) then
        for _, i in ipairs(chosen) do
          if not kept[i] then LuaCardList.SetWeight(i, 0) end
        end
        return
      end
    end
  end
end

if FightLuaUpdate_Guard and FightLuaUpdate_Guard ~= __vgfix_guard_wrapper then
  local orig = FightLuaUpdate_Guard
  __vgfix_guard_wrapper = function(...)
    orig(...)
    pcall(__vgfix_guard_budget)
  end
  FightLuaUpdate_Guard = __vgfix_guard_wrapper
end

end __vgfix_patch() end