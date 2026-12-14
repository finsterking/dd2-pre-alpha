-- Doshi 8, vintage CPU Fight deck "metalborgh" (recipe 749, own AI 6749; Dimension Police Metalborg: Daikaiser -> Sin Buster
-- Break Ride + Legion with Ur Buster, the 30000 lock, Commander Laurel restand). Rules from
-- output/vintage_npc_20261213/briefs/doshi_metalborg.md (guides + videos; no replay of this deck). Ability indexes from the vgsim
-- db. List after the S0 stack, before ability_rules. Credit: Tristen.
local SIN, DRION, DAIKAISER, URB, LIONETTER, RUSSELL = 12705, 12719, 14601, 12739, 12740, 12805
local MIST, DEATH, LAUREL, BLACKBOI = 12808, 12810, 15614, 12742
local DP = 14

-- ability_rules.lua: Daikaiser #0 (CB1 Break Ride bonus) and Laurel #0 (rest 4, stand the vanguard) always; Blackboi #1 (CB2 +
-- 4 rear-guards into the soul) never (P6). Merged, never reassigned.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("yes", {[DAIKAISER] = {[0] = true}, [LAUREL] = {[0] = true}})
merge("act_no", {[BLACKBOI] = {[1] = true}})

local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}
local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function ability_is(id, idx)
  return LuaCard.GetCardId(eLuaCard_AbilityPlayer) == id and Ability.GetAbilityIndex() == idx
    and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end

-- Rides R1-R6 (the game draws by weight: steep).
local RIDE_RANK = {
  [1] = {[DEATH] = 100000, [MIST] = 10000, [LAUREL] = 1000, [14844] = 1},      -- Death Blade > Mist Ghost > Laurel; Daishield last
  [2] = {[RUSSELL] = 100000, [LIONETTER] = 10000, [URB] = 1},                  -- keep Ur Buster for RC (Sin Buster's Legion)
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __doshi_ride then
  __doshi_ride = function(...)
    cur(...)
    pcall(function()
      local vg, dmg, rank = PosCardList.GetGrade(ePosition_VanguardCircle, 0), Fight.GetDamageNum(), nil
      if vg == 2 then
        -- R3: Daikaiser at damage <= 3 (the Break Ride base), else Sin Buster (Legion at once), Drion the backup
        rank = {[DAIKAISER] = dmg <= 3 and 100000 or 1000, [SIN] = dmg <= 3 and 10000 or 100000, [DRION] = 100}
      elseif vg == 3 then
        if vg_id() ~= DAIKAISER then return end
        -- R4 / R5: on Daikaiser, Break Ride Sin Buster (else Drion) only at damage 4+
        local go = dmg >= 4
        for i = 0, LuaCardList.GetSize() - 1 do
          local id = LuaCardList.GetCardId(i)
          LuaCardList.SetWeight(i, go and (id == SIN and 100000 or (id == DRION and 1000 or 0)) or 0)
        end
        return
      else
        rank = RIDE_RANK[vg + 1]
      end
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __doshi_ride
end

-- P3: Mist Ghost #0 (CB1, +4000 to the units on VC = +8000 to a Legion) only with Sin Buster / Drion as the vanguard (their Legion
-- turn). shortcut: the host has no "is Legioned" call, so a not-yet-Legioned Sin Buster counts too. Banned both in the AUTO weights
-- and at the "pay this cost?" window (sw_gate.lua: the game asks there).
local function mist_ban() local v = vg_id(); return v ~= SIN and v ~= DRION end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __doshi_auto then
  __doshi_auto = function(...)
    auto(...)
    pcall(function()
      if not mist_ban() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == MIST and AbilityList.GetAbilityIdx(i) == 0 then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __doshi_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __doshi_sw then
  __doshi_sw = function(...)
    sw(...)
    pcall(function() if ability_is(MIST, 0) and mist_ban() then Command.SetIndex(1) end end)
  end
  FightLuaUpdate_SelectWindow = __doshi_sw
end

-- P6 backstop: the exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero Blackboi #1, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __doshi_st then
  __doshi_st = function(...)
    st(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == BLACKBOI and AbilityList.GetAbilityIdx(i) == 1 then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __doshi_st
end

-- B1, Laurel loop: with Laurel standing on RC and 4+ standing DP rear-guards, the vanguard attacks first; Laurel then rests 4
-- rear-guards (back row first) and the vanguard stands to attack again. Only with a 2+ crit or 30000+ vanguard (Kenji's board
-- 2026-12-13: the loop on every turn trades two boosted rear-guard attacks for one vanguard attack and cost 19 points).
local function laurel_ready()
  if PosCardList.GetCritical(ePosition_VanguardCircle, 0) < 2 and PosCardList.GetPower(ePosition_VanguardCircle, 0) < 30000 then
    return false
  end
  local laurel, n = false, 0
  for _, p in ipairs(RCS) do
    if PosCardList.GetSize(p) > 0 and PosCardList.IsStand(p, 0) and PosCardList.GetClan(p, 0) == DP then
      n = n + 1
      if PosCardList.GetCardId(p, 0) == LAUREL then laurel = true end
    end
  end
  return laurel and n >= 4
end
local atk = FightLuaUpdate_Attacker
if type(atk) == "function" and atk ~= __doshi_atk then
  __doshi_atk = function(...)
    atk(...)
    pcall(function()
      if not laurel_ready() then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, LuaCardList.IsVanguard(i) and 100000 or 0) end
    end)
  end
  FightLuaUpdate_Attacker = __doshi_atk
end
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __doshi_cost then
  __doshi_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not ability_is(LAUREL, 0) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        LuaCardList.SetWeight(i, FRONT[LuaCardList.GetCurrentPosition(i)] and 1 or 1000)   -- back row first
      end
    end)
  end
  FightLuaUpdate_Cost = __doshi_cost
end
