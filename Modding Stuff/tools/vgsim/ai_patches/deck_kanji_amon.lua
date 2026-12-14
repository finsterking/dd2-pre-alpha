-- Kanji 4, vintage CPU Fight deck "AMON" (recipe 745, own AI 6745; Dark Irregulars: Astaroth Legion with Amon, soul charge).
-- Rules from output/vintage_npc_20261213/briefs/kanji_amon.md (guides + videos; no replay of this deck). Ability indexes from
-- the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local ASTAROTH, AMON, DEAL, DRAW, PG, RON, PHU = 32080, 15401, 14279, 14276, 14236, 14237, 14280
local VLAD, FC, SHIRLEY, DKNIGHT, DQUEEN = 14217, 14283, 15876, 16291, 15446
local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function deck_low() return PosCardList.GetSize(ePosition_Deck) <= 10 end   -- P8: no optional soul charge
local function opp_rgs()
  local n = 0
  for _, p in ipairs(RCS) do n = n + RPosCardList.GetSize(p) end
  return n
end
local function amons_seen()                     -- Amons outside the deck (the Legion searches the mate from the deck)
  local n = 0
  for _, z in ipairs({ePosition_Hand, ePosition_Drop, ePosition_Soul, ePosition_Damage, ePosition_VanguardCircle}) do
    for j = 0, PosCardList.GetSize(z) - 1 do if PosCardList.GetCardId(z, j) == AMON then n = n + 1 end end
  end
  return n
end

-- Amon #1 cost (the unit put into the soul): triggers first, then a Hell's Deal / Draw (its SC2 already resolved), Fate
-- Collector, Phu; never Ron, Psycho Grave or the back-centre booster.
local COST = {[SHIRLEY] = 10000, [DKNIGHT] = 10000, [DQUEEN] = 10000, [DEAL] = 1000, [DRAW] = 1000, [FC] = 100, [PHU] = 10}
local function cost_ok()
  for _, p in ipairs(RCS) do
    if p ~= ePosition_RearguardCircle_CB and PosCardList.GetSize(p) > 0 and COST[PosCardList.GetCardId(p, 0)] then return true end
  end
  return false
end
-- P4: at most once a turn. Legion (Astaroth on VC, Amon the mate): until Astaroth #2 (1/turn SC3) fired this turn (vgsim never
-- offers the mate's ACT, 0 of 18 offers on a Legioned Astaroth, 2026-12-13; kept for the game). Amon alone: only vs exactly 1
-- rear-guard with CB >= 2. shortcut: the brief allows 1-2 there, but the Lua state is fresh per decision, so "== 1" is what
-- keeps it once a turn; widen with a turn flag if one turns up.
local function amon_ok()
  if not cost_ok() then return false end
  local cb, vg, n = Fight.GetCounterNum(), vg_id(), opp_rgs()
  if vg == ASTAROTH then return cb >= 1 and n >= 1 and not PosCardList.IsUseTurnOnce(ePosition_VanguardCircle, 0, 2) end
  return cb >= 2 and n == 1
end
local function act_ban(id, idx)
  if id == AMON and idx == 1 then return not amon_ok() end
  if id == SHIRLEY and idx == 0 then return deck_low() end
  return false
end
local sa = StartupAbility_Special
if type(sa) == "function" and sa ~= __kanji_sa then
  __kanji_sa = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, ban = pcall(function() return act_ban(AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and ban then AbilityList.SetWeightAbility(cardIdx, 0) return false end
    return sa(cardEnum, cardIdx, abilityIdx, ...)
  end
  StartupAbility_Special = __kanji_sa
end
-- The exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero the banned one, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __kanji_st then
  __kanji_st = function(...)
    st(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if act_ban(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)) then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __kanji_st
end

-- Rides (steep: the game draws by weight). G1 Phu > Hell's Deal, never Vlad Specula (the only perfect guard) with another G1;
-- G2 Ron > Psycho Grave > Hell's Draw; G3 Astaroth first; over an Amon vanguard, Astaroth while an Amon is still in the deck.
local RIDE_RANK = {
  [1] = {[PHU] = 100000, [DEAL] = 1000, [VLAD] = 1},
  [2] = {[RON] = 100000, [PG] = 1000, [DRAW] = 10},
  [3] = {[ASTAROTH] = 100000, [AMON] = 1},
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __kanji_ride then
  __kanji_ride = function(...)
    cur(...)
    pcall(function()
      local g = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      local rank = RIDE_RANK[g + 1]
      if g == 3 then
        if vg_id() ~= AMON or amons_seen() >= 3 then return end
        rank = {[ASTAROTH] = 100000}
      end
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __kanji_ride
end

-- "You may" answers (AUTO weights and the "pay this cost?" window). true = pay, false = decline, nil = the AI's own answer.
--   Hell's Deal / Draw #0 (SC2), Dark Queen #0 (SC1): stop at deck <= 10.
--   Psycho Grave #0 (CB1: SC1 +5000): keep CB1 for Amon #1 on an Amon / Astaroth vanguard; stop at deck <= 10.
local function answer(id, idx)
  if (id == DEAL or id == DRAW or id == DQUEEN) and idx == 0 and deck_low() then return false end
  if id == PG and idx == 0 then
    if deck_low() then return false end
    local vg = vg_id()
    if (vg == AMON or vg == ASTAROTH) and Fight.GetCounterNum() < 2 then return false end
  end
  return nil
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __kanji_auto then
  __kanji_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if answer(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)) == false then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __kanji_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __kanji_sw then
  __kanji_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      local a = answer(LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex())
      if a ~= nil then Command.SetIndex(a and 0 or 1) end
    end)
  end
  FightLuaUpdate_SelectWindow = __kanji_sw
end

-- Amon #1 cost pick (COST above; the back-centre booster last).
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __kanji_cost then
  __kanji_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not (LuaCard.GetCardId(eLuaCard_AbilityPlayer) == AMON and Ability.GetAbilityIndex() == 1
              and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local w = COST[LuaCardList.GetCardId(i)] or 1
        if LuaCardList.GetCurrentPosition(i) == ePosition_RearguardCircle_CB then w = 1 end
        LuaCardList.SetWeight(i, w)
      end
    end)
  end
  FightLuaUpdate_Cost = __kanji_cost
end

-- P7 board. With 4+ cards in hand, a main phase that would end with an empty circle and a callable unit calls instead (probe: 2.4
-- such main phases per fight); a forced call with no pick of the AI's own takes a unit that fits an empty circle. A G3 the AI would
-- call behind is dropped when it has another pick, or swapped for a non-trigger G0-G2 unit; with only triggers left it still goes
-- behind (board 2026-12-13: 22 of 31 such picks; a trigger swap cut it to 16 but lost 14 of 858 in the lists). Lists 2026-12-13
-- (kanji_v* in bench_vnpc_kanji): filling at any hand size cost ~40 of 858 (v8 631 -> v13 673 with the hand gate); calling a
-- G2 / G3 over a front unit cost ~10 (620 -> 631).
local function empties()
  local f, b = false, false
  for _, p in ipairs(RCS) do
    if PosCardList.GetSize(p) == 0 then if FRONT[p] then f = true else b = true end end
  end
  return f, b
end
local function fits(grade, trig, sent, f, b)
  if trig ~= 0 or sent or grade > PosCardList.GetGrade(ePosition_VanguardCircle, 0) then return false end
  if grade == 3 then return f end
  return f or b
end
local function fill_wanted()
  if PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 1 then return false end
  local f, b = empties()
  if not (f or b) then return false end
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetCardKind(ePosition_Hand, j) == eCardKind_Unit and fits(PosCardList.GetGrade(ePosition_Hand, j),
        PosCardList.GetTriggerKind(ePosition_Hand, j), PosCardList.IsSentinel(ePosition_Hand, j), f, b) then
      return true
    end
  end
  return false
end
if not rawget(Command, "__vgfix_type") then                 -- the same type capture ability_rules installs (shared guard)
  local set = Command.SelectMainPhaseType
  rawset(Command, "__vgfix_type", true)
  Command.SelectMainPhaseType = function(t, ...)
    __vgfix_main_type = t
    return set(t, ...)
  end
end
local smp = FightLuaUpdate_SelectMainPhase
if type(smp) == "function" and smp ~= __kanji_smp then
  __kanji_smp = function(...)
    __vgfix_main_type = nil
    smp(...)
    pcall(function()
      if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
      if PosCardList.GetSize(ePosition_Hand) >= 4 and fill_wanted() then Command.SelectMainPhaseType(eMainPhaseSelect_Call) end
    end)
  end
  FightLuaUpdate_SelectMainPhase = __kanji_smp
end
local ccard = FightLuaUpdate_Call_Card
if type(ccard) == "function" and ccard ~= __kanji_ccard then
  __kanji_ccard = function(...)
    ccard(...)
    pcall(function()
      local f, b = empties()
      local function behind_only(g) return not f and b and g == 3 end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetWeight(i) > 0 and not behind_only(LuaCardList.GetGrade(i)) then any = true end
      end
      if any then                                             -- the AI's own pick, minus a G3 that could only go behind
        for i = 0, LuaCardList.GetSize() - 1 do if behind_only(LuaCardList.GetGrade(i)) then LuaCardList.SetWeight(i, 0) end end
        return
      end
      local g3 = false                                        -- the AI's only pick is a G3 for the back row: a G0-G2 unit instead
      for i = 0, LuaCardList.GetSize() - 1 do if LuaCardList.GetWeight(i) > 0 then g3 = true end end
      if g3 then
        local alt = false
        for i = 0, LuaCardList.GetSize() - 1 do
          local ok = LuaCardList.GetGrade(i) < 3 and fits(LuaCardList.GetGrade(i), LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
          if ok then alt = true end
        end
        if alt then
          for i = 0, LuaCardList.GetSize() - 1 do
            local g = LuaCardList.GetGrade(i)
            local ok = g < 3 and fits(g, LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
            LuaCardList.SetWeight(i, ok and 10 ^ (2 - math.min(g, 2)) or 0)
          end
        end
        return
      end
      if PosCardList.GetSize(ePosition_Hand) < 4 then return end
      if not (f or b) then return end
      local hit = false
      for i = 0, LuaCardList.GetSize() - 1 do
        local g = LuaCardList.GetGrade(i)
        local ok = fits(g, LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
        if ok then hit = true end
        LuaCardList.SetWeight(i, ok and (g >= 2 and f and 1000 or 10 ^ (2 - math.min(g, 2))) or 0)
      end
      if not hit then for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_Call_Card = __kanji_ccard
end
local cpos = FightLuaUpdate_Call_Position
if type(cpos) == "function" and cpos ~= __kanji_cpos then
  __kanji_cpos = function(...)
    cpos(...)
    pcall(function()
      local g = LuaCard.GetGrade(eLuaCard_TmpCallCard)
      if g < 3 then return end
      local want = {}
      for i = 0, PosList.GetSize() - 1 do
        local p = PosList.Get(i)
        if FRONT[p] and PosCardList.GetSize(p) == 0 then want[i] = 100000 end   -- only an empty front circle: never call over a unit
      end
      if next(want) == nil then return end
      for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, want[i] or 0) end
    end)
  end
  FightLuaUpdate_Call_Position = __kanji_cpos
end
