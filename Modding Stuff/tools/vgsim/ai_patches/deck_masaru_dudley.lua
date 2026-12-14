-- Masaru 6, vintage CPU Fight deck "DUDLEY" (recipe 747, own AI 6747; Spike Brothers, Bad End Dragger -> Lucifer Break Ride).
-- Rules from output/vintage_npc_20261213/briefs/masaru_dudley.md (IF/THEN play rules). Ability indexes from the vgsim card db.
-- List after the S0 stack and before ability_rules (it reads VGFIX_RULES); its Ride wrapper must be the outermost one. Credit: Tristen.
local LUCIFER, DRAGGER, EMPEROR, JELLY, TRAINER = 32020, 10019, 19200, 19207, 15223
local DOUGLASS, DAISY, DAN, MASON, PHANTOM = 19215, 19208, 15222, 10042, 10100

-- ability_rules.lua: Lucifer ACT CB1 +2000 never (A1: it burned the kill turn's CB, 16 uses in 9 main phases); Douglass / Daisy
-- battle-phase CB1 +5000 always (A6); Jelly Beans search from hand always (A3). Merged, never reassigned.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("act_no", {[LUCIFER] = {[1] = true}})
merge("yes", {[DOUGLASS] = {[0] = true}, [DAISY] = {[0] = true}})
merge("act_yes", {[JELLY] = {[0] = true}})

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function in_hand(id)
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetCardId(ePosition_Hand, j) == id then return true end
  end
  return false
end
local CALL_RANK = {[DOUGLASS] = 100000, [DAISY] = 10000, [DAN] = 1000, [MASON] = 100, [PHANTOM] = 10}   -- L1
local function dudley_in_hand()
  for id in pairs(CALL_RANK) do if in_hand(id) then return true end end
  return false
end
local function g3_ride_in_hand()
  return in_hand(DRAGGER) or in_hand(LUCIFER) or in_hand(EMPEROR)
end
-- L2: a rear-guard Lucifer's cost may take: one that is rested (attacked / boosted) or one in the back row
local function spare_rg()
  for _, p in ipairs({ePosition_RearguardCircle_LB, ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}) do
    if PosCardList.GetSize(p) > 0 then return true end
  end
  for _, p in ipairs({ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}) do
    if PosCardList.GetSize(p) > 0 and PosCardList.IsRest(p, 0) then return true end
  end
  return false
end
local function ability_is(id, idx)
  return LuaCard.GetCardId(eLuaCard_AbilityPlayer) == id and Ability.GetAbilityIndex() == idx
    and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end

-- Rides R1-R5: weights by the grade the ride goes to (the game draws by weight, so steep).
local RIDE_RANK = {
  [1] = {[PHANTOM] = 100000, [15209] = 10000, [DAISY] = 100, [DAN] = 10},                      -- Phantom > Marilyn > Daisy > Dan
  [2] = {[MASON] = 100000, [15241] = 10000, [15073] = 1000, [DOUGLASS] = 10},                  -- Mason > Devil Summoner > Brakki > Douglass
  [3] = {[DRAGGER] = 100000, [LUCIFER] = 10000, [EMPEROR] = 1000, [JELLY] = 1},                -- Dragger first, never Jelly Beans
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __masaru_ride then
  __masaru_ride = function(...)
    cur(...)
    pcall(function()
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      if vg == 3 then
        if vg_id() ~= DRAGGER then return end
        -- R4 / R5: Break Ride Lucifer on Dragger at damage 4+ (the kill turn), never at 0-3 (other re-rides left to the AI)
        local go = Fight.GetDamageNum() >= 4
        for i = 0, LuaCardList.GetSize() - 1 do
          if LuaCardList.GetCardId(i) == LUCIFER then LuaCardList.SetWeight(i, go and 100000 or 0) end
        end
        return
      end
      local rank = RIDE_RANK[vg + 1]
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      -- a ranked next-grade card is offered: it rides; off-grade choices drop to 0 (Jelly Beans rides only as the last G3)
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __masaru_ride
end

-- L1 / L2: Lucifer's LB4 (put a rear-guard into the soul, call from hand) only with a Dudley in hand to call and a spare rear-guard
-- to pay with (the cost is forced: with only standing front units it would eat one that has not attacked).
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __masaru_auto then
  __masaru_auto = function(...)
    auto(...)
    pcall(function()
      if dudley_in_hand() and spare_rg() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == LUCIFER and AbilityList.GetAbilityIdx(i) == 0 then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __masaru_auto
end

-- L2: Lucifer's soul cost takes a rested rear-guard (attacked / boosted) first, then a back-row one, a standing front one last.
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __masaru_cost then
  local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}
  __masaru_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not ability_is(LUCIFER, 0) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local w = LuaCardList.IsRest(i) and 1000 or (FRONT[LuaCardList.GetCurrentPosition(i)] and 1 or 100)
        LuaCardList.SetWeight(i, w)
      end
    end)
  end
  FightLuaUpdate_Cost = __masaru_cost
end

-- L1: Lucifer's call from hand: Douglass > Daisy > Dan > Mason > Phantom (a Dudley gets +10000; Douglass / Daisy then pay CB1 +5000).
local acall = FightLuaUpdate_AbilityCall_Card
if acall == nil or acall ~= __masaru_acall then
  __masaru_acall = function(...)
    if type(acall) == "function" then acall(...) end
    pcall(function()
      if not ability_is(LUCIFER, 0) then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, CALL_RANK[LuaCardList.GetCardId(i)] or 1) end
    end)
  end
  FightLuaUpdate_AbilityCall_Card = __masaru_acall
end

-- C2: keep Douglass / Daisy in hand for Lucifer's battle-phase call (their +5000 needs the battle phase) once Lucifer is the
-- vanguard or Dragger is with Lucifer in hand, from damage 3 (LB4 is a turn away). Intended: "empty circles" may rise. shortcut: if the AI already chose "Call" and they are the only callable cards the
-- game's all-zero draw still calls one; upgrade by gating SelectMainPhase if the board shows it.
local ncall = FightLuaUpdate_Call_Card
if type(ncall) == "function" and ncall ~= __masaru_ncall then
  __masaru_ncall = function(...)
    ncall(...)
    pcall(function()
      local v = vg_id()
      if Fight.GetDamageNum() < 3 or not (v == LUCIFER or (v == DRAGGER and in_hand(LUCIFER))) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local id = LuaCardList.GetCardId(i)
        if id == DOUGLASS or id == DAISY then LuaCardList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_Call_Card = __masaru_ncall
end

-- A2: Mecha Trainer's ACT (CB1 + retire, search) only while damage <= 2 and the vanguard is below grade 3.
-- A3: Jelly Beans (bottom of the deck from hand, search) only when the vanguard is grade 3 or another G3 ride is in hand.
local sa = StartupAbility_Special
if type(sa) == "function" and sa ~= __masaru_sa then
  __masaru_sa = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, ban = pcall(function()
      local id, vg = AbilityList.GetCardId(cardIdx), PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      if id == JELLY then return vg < 3 and not g3_ride_in_hand() end
      return id == TRAINER and abilityIdx == 1 and (Fight.GetDamageNum() > 2 or vg >= 3)
    end)
    if ok and ban then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return sa(cardEnum, cardIdx, abilityIdx, ...)
  end
  StartupAbility_Special = __masaru_sa
end

-- A1 backstop: the _Special gate above still let Lucifer's ACT through 24 of 177 offers (board 2026-12-13). The exe's draw gives the
-- FIRST entry w + 1 rolls (lua_ai.exe_ability_pick off-by-one), so a 0 there still won vs Jelly Beans at 1: zero the banned ACTs and
-- scale the rest x1000. shortcut: when no other ACT has weight the exe draws at random among all; gate SelectMainPhase if that shows.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __masaru_st then
  __masaru_st = function(...)
    st(...)
    pcall(function()
      local dmg, vg = Fight.GetDamageNum(), PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      for i = 0, AbilityList.GetSize() - 1 do
        local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
        if (id == LUCIFER and idx == 1) or (id == TRAINER and idx == 1 and (dmg > 2 or vg >= 3)) then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __masaru_st
end

-- A3: ability_rules' act_yes for Jelly Beans only while it is allowed (its SelectMainPhase wrapper runs this one first).
local smp = FightLuaUpdate_SelectMainPhase
if type(smp) == "function" and smp ~= __masaru_smp then
  __masaru_smp = function(...)
    smp(...)
    pcall(function()
      VGFIX_RULES.act_yes[JELLY] = (PosCardList.GetGrade(ePosition_VanguardCircle, 0) >= 3 or g3_ride_in_hand())
        and {[0] = true} or nil
    end)
  end
  FightLuaUpdate_SelectMainPhase = __masaru_smp
end
