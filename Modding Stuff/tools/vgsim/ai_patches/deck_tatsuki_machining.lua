-- Tatsuki 5, vintage CPU Fight deck "machining" (recipe 746, own AI 6746; Megacolony: Cyclomatooth Break Ride, Spark Hercules
-- finisher, stuns). Rules from output/vintage_npc_20261213/briefs/tatsuki_machining.md (guides + videos; no replay of this deck).
-- Ability indexes from the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local CYCLO, HERC, CAUC, TARANTULA, PAPILIO, BATTLER = 17619, 17618, 17698, 17695, 17696, 19225
local MADONNA, BLACK, HORNET, RED, MANTIS = 15616, 17697, 19028, 17641, 19027
local MACHINING = {[17700] = true, [17701] = true, [BLACK] = true, [CAUC] = true, [HORNET] = true, [RED] = true, [TARANTULA] = true,
                   [PAPILIO] = true, [MANTIS] = true, [HERC] = true}
local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end

-- Rides (steep: the game draws by weight). G1 Black Soldier > Hornet > Caucasus, never Paralyze Madonna with another G1; G2
-- Mantis > Red Soldier > Tarantula > Papilio. Left out until vgsim's Cyclomatooth #0 is fixed (it rests and stuns OUR units, so a
-- Break Ride ends our turn): Cyclomatooth as the first G3 (lists 2026-12-13: 691 -> 719 of 858 without it) and the Break Ride
-- chain (board: wins 82 -> 46-65 of 100 with it). shortcut: add both back after that engine fix.
local RIDE_RANK = {
  [1] = {[BLACK] = 100000, [HORNET] = 10000, [CAUC] = 1000, [MADONNA] = 1},
  [2] = {[MANTIS] = 100000, [RED] = 10000, [TARANTULA] = 1000, [PAPILIO] = 100},
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __tatsuki_ride then
  __tatsuki_ride = function(...)
    cur(...)
    pcall(function()
      local g = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      local rank = RIDE_RANK[g + 1]
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __tatsuki_ride
end

-- P2: Hercules #1 (SB1 Machining: rest every opponent rear-guard, +2000) only with a Machining card in the soul AND (the opponent's
-- vanguard rested and a rear-guard standing, which turns on #0, OR the opponent at 5 damage with a standing front rear-guard).
-- Once it resolved every opponent rear-guard is rested, so it is never offered a 2nd time a turn, nor on a Break Ride turn.
local function herc1_ok()
  local soul = false
  for j = 0, PosCardList.GetSize(ePosition_Soul) - 1 do if MACHINING[PosCardList.GetCardId(ePosition_Soul, j)] then soul = true end end
  if not soul then return false end
  local stand, front = false, false
  for _, p in ipairs(RCS) do
    if RPosCardList.GetSize(p) > 0 and not RPosCardList.IsRest(p, 0) then
      stand = true
      if FRONT[p] then front = true end
    end
  end
  if RPosCardList.IsRest(ePosition_VanguardCircle, 0) and stand then return true end
  return RPosCardList.GetSize(ePosition_DamageZone) >= 5 and front
end
local function act_ban(id, idx) return id == HERC and idx == 1 and not herc1_ok() end
local sa = StartupAbility_Special
if type(sa) == "function" and sa ~= __tatsuki_sa then
  __tatsuki_sa = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, ban = pcall(function() return act_ban(AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and ban then AbilityList.SetWeightAbility(cardIdx, 0) return false end
    return sa(cardEnum, cardIdx, abilityIdx, ...)
  end
  StartupAbility_Special = __tatsuki_sa
end
-- The exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero the banned one, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __tatsuki_st then
  __tatsuki_st = function(...)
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
  FightLuaUpdate_StartupAbility = __tatsuki_st
end

-- The draw still rolls once for a weight-0 FIRST entry, so a lone banned ACT gets played: when the main phase picks Startup and
-- every offered ACT is banned, take a weighted call instead (else Move).
if not rawget(Command, "__vgfix_type") then                 -- the same type capture ability_rules installs (shared guard)
  local set = Command.SelectMainPhaseType
  rawset(Command, "__vgfix_type", true)
  Command.SelectMainPhaseType = function(t, ...)
    __vgfix_main_type = t
    return set(t, ...)
  end
end
local smp = FightLuaUpdate_SelectMainPhase
if type(smp) == "function" and smp ~= __tatsuki_smp then
  __tatsuki_smp = function(...)
    __vgfix_main_type = nil
    smp(...)
    pcall(function()
      if __vgfix_main_type ~= eMainPhaseSelect_Startup then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if not act_ban(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)) then return end
      end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetWeight(i) > 0 then Command.SelectMainPhaseType(eMainPhaseSelect_Call) return end
      end
      Command.SelectMainPhaseType(eMainPhaseSelect_Move)
    end)
  end
  FightLuaUpdate_SelectMainPhase = __tatsuki_smp
end

-- P6: Hercules #0 (LB CB2, all opponent units rested): always pay. The brief's CB1 reserve for Tarantula #0 / Battler C #1 is
-- left out (lists 2026-12-13: it cost ~6 of 858). true = pay, nil = the AI's own answer.
local function answer(id, idx)
  if id == HERC and idx == 0 then return true end
  return nil
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __tatsuki_auto then
  __tatsuki_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local a = answer(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i))
        if a == true then AbilityList.SetWeight(i, 100); AbilityList.SetWeightAbility(i, 1)
        elseif a == false then AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0) end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __tatsuki_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __tatsuki_sw then
  __tatsuki_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      local a = answer(LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex())
      if a ~= nil then Command.SetIndex(a and 0 or 1) end
    end)
  end
  FightLuaUpdate_SelectWindow = __tatsuki_sw
end

-- P3 stun target (Papilio #0, Tarantula #0, Caucasus #0, Battler C #1, Hercules #0): a rested opponent rear-guard (a stun only
-- matters on one), front row by power first, then the back centre, then any; with none rested, the strongest front one.
-- shortcut: the Lua side can't see "already stunned", so a 2nd stun the same turn may land on the same unit.
local STUN = {[PAPILIO] = 0, [TARANTULA] = 0, [CAUC] = 0, [BATTLER] = 1, [HERC] = 0}
local function stun_pick()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  if STUN[LuaCard.GetCardId(eLuaCard_AbilityPlayer)] ~= Ability.GetAbilityIndex() then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    local w = 1
    if LuaCardList.GetSide(i) ~= eSide_Rival then w = 0
    else
      local p, pw = LuaCardList.GetCurrentPosition(i), LuaCardList.GetPower(i) / 1000
      if LuaCardList.IsRest(i) then
        w = FRONT[p] and 1000000 + pw or (p == ePosition_RearguardCircle_CB and 100000 or 10000)
      elseif FRONT[p] then w = 100 + pw end
    end
    LuaCardList.SetWeight(i, w)
  end
end
local tg = FightLuaUpdate_AbilityTarget
if tg == nil or tg ~= __tatsuki_tg then
  __tatsuki_tg = function(...)
    if type(tg) == "function" then tg(...) end
    pcall(stun_pick)
  end
  FightLuaUpdate_AbilityTarget = __tatsuki_tg
end

-- P5: never Caucasus behind a Cyclomatooth vanguard (not Machining: its stun needs a Machining booster target).
local cpos = FightLuaUpdate_Call_Position
if type(cpos) == "function" and cpos ~= __tatsuki_cpos then
  __tatsuki_cpos = function(...)
    cpos(...)
    pcall(function()
      if LuaCard.GetCardId(eLuaCard_TmpCallCard) ~= CAUC or vg_id() ~= CYCLO then return end
      local other = false
      for i = 0, PosList.GetSize() - 1 do if PosList.Get(i) ~= ePosition_RearguardCircle_CB then other = true end end
      if not other then return end
      for i = 0, PosList.GetSize() - 1 do
        if PosList.Get(i) == ePosition_RearguardCircle_CB then PosList.SetWeight(i, 0)
        elseif PosList.GetWeight(i) <= 0 then PosList.SetWeight(i, 1) end
      end
    end)
  end
  FightLuaUpdate_Call_Position = __tatsuki_cpos
end
