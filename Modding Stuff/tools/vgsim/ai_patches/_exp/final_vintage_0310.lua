do local __vgfix_patch = function()
VGFIX_RULES = {
  yes = {},
  no = {[15250] = {[0] = true}},
  act_no = {},
  act_yes = {},
}
-- Per-card ability rules (by card id, so other decks on the same AI file are untouched; a rule that errors falls back
-- to the game's own answer). The table VGFIX_RULES comes from the patch before this one (a deck's rule file):
--   yes    = {[card id] = {[ability index] = true}}  AUTO abilities with a cost / "you may": always use when offered
--   no     = {[card id] = {[ability index] = true}}  AUTO abilities: never
--   act_no = {[card id] = {[ability index] = true}}  ACT abilities: never (the main phase picks something else)
--   act_yes = {[card id] = {[ability index] = true}} ACT abilities: when the CPU would end its main phase and one is
--             offered, it plays that ACT (once per offer; costs and 1/Turn limits still apply)
-- Same mechanism as the AI 0099 rules (tools/mod_pipeline/ai_debug.py: allowed / gate).
local R = VGFIX_RULES or {}
local function has(t, id, idx) return t and t[id] and t[id][idx] end

local function gate(name, list)
  local cur = _G[name]
  if type(cur) ~= "function" or cur == _G["__vgfix_gate_" .. name] then return end
  local g = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, banned = pcall(function() return has(list, AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and banned then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return cur(cardEnum, cardIdx, abilityIdx, ...)
  end
  _G["__vgfix_gate_" .. name] = g
  _G[name] = g
end
gate("AutoAbility_Special", R.no)
gate("StartupAbility_Special", R.act_no)

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_auto_wrapper then
  __vgfix_auto_wrapper = function(...)
    cur(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
        if has(R.yes, id, idx) then
          AbilityList.SetWeight(i, 100)
          AbilityList.SetWeightAbility(i, 1)
        elseif has(R.no, id, idx) then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_auto_wrapper
end

-- act_yes: the main phase is about to end (SelectMainPhase answers Move with nothing weighted and no move planned)
if R.act_yes and next(R.act_yes) then
  if not rawget(Command, "__vgfix_type") then
    local set = Command.SelectMainPhaseType
    rawset(Command, "__vgfix_type", true)
    Command.SelectMainPhaseType = function(t, ...)
      __vgfix_main_type = t
      return set(t, ...)
    end
  end
  local smp = FightLuaUpdate_SelectMainPhase
  if type(smp) == "function" and smp ~= __vgfix_actyes_smp then
    __vgfix_actyes_smp = function(...)
      __vgfix_main_type = nil
      smp(...)
      __vgfix_act_pick = nil
      pcall(function()
        if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
        if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end
        for i = 0, LuaCardList.GetSize() - 1 do
          if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
        end
        for i = 0, AbilityList.GetSize() - 1 do
          local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
          if has(R.act_yes, id, idx) then
            __vgfix_act_pick = {id, idx}
            Command.SelectMainPhaseType(eMainPhaseSelect_Startup)
            return
          end
        end
      end)
    end
    FightLuaUpdate_SelectMainPhase = __vgfix_actyes_smp
  end
  local sa = FightLuaUpdate_StartupAbility
  if type(sa) == "function" and sa ~= __vgfix_actyes_sa then
    __vgfix_actyes_sa = function(...)
      sa(...)
      pcall(function()
        if not __vgfix_act_pick then return end
        local done = false
        for i = 0, AbilityList.GetSize() - 1 do
          local hit = not done and AbilityList.GetCardId(i) == __vgfix_act_pick[1]
            and AbilityList.GetAbilityIdx(i) == __vgfix_act_pick[2]
          AbilityList.SetWeight(i, hit and 100 or 0)
          AbilityList.SetWeightAbility(i, hit and 1 or 0)
          if hit then done = true end
        end
        __vgfix_act_pick = nil
      end)
    end
    FightLuaUpdate_StartupAbility = __vgfix_actyes_sa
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
do local __vgfix_patch = function()
-- Boost the vanguard (standard + vintage: the same rule; it reads only the board and the hand).
-- Found by the look-ahead coach (2026-11-07): the CPU keeps its grade 0 / 1 units in hand as shields and ends its main
-- phase with the circle behind its vanguard empty, so the vanguard attacks without a boost (e.g. Phantom Blaster
-- Overlord with 8 cards in hand). When the CPU is about to end its main phase (SelectMainPhase answers Move with no
-- move planned and no card weighted) and that circle is empty, it calls one booster there instead: a Boost unit of the
-- vanguard's grade or lower, not a perfect guard, only with 5+ cards in hand; grade 1 before grade 0, then the smallest
-- shield. Call_Card / Call_Position then answer that card and that circle.
local function pick_booster()
  if PosCardList.GetSize(ePosition_RearguardCircle_CB) > 0 then return nil end
  if PosCardList.GetSize(ePosition_Hand) < 5 then return nil end
  local vg_grade = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local best, best_score
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand
        and LuaCardList.IsSkill(i, eSkillKind_Boost) and not LuaCardList.IsSentinel(i)
        and LuaCardList.GetGrade(i) <= vg_grade then
      local score = LuaCardList.GetGrade(i) * 100000 - LuaCardList.GetShield(i) + LuaCardList.GetPower(i) / 10
      if best == nil or score > best_score then best, best_score = id, score end
    end
  end
  return best
end

if not rawget(Command, "__vgfix_type") then          -- remember the type the CPU chose (once per Lua state)
  local set = Command.SelectMainPhaseType
  rawset(Command, "__vgfix_type", true)
  Command.SelectMainPhaseType = function(t, ...)
    __vgfix_main_type = t
    return set(t, ...)
  end
end

local function wrap(name, after)
  local cur = _G[name]
  if cur and cur ~= _G["__vgfix_wrap_" .. name] then
    local w = function(...)
      cur(...)
      local ok, err = pcall(after)
    end
    _G["__vgfix_wrap_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __vgfix_call_bc = nil
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end          -- a real Move is planned
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
  end
  local id = pick_booster()
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCardId(i) == id then LuaCardList.SetWeight(i, 100) break end
  end
  __vgfix_call_bc = id
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_call_bc then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_call_bc
    LuaCardList.SetWeight(i, hit and 100 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_call_bc then return end
  for i = 0, PosList.GetSize() - 1 do
    PosList.SetWeight(i, PosList.Get(i) == ePosition_RearguardCircle_CB and 100 or 0)
  end
  __vgfix_call_bc = nil
end)

end __vgfix_patch() end