-- Kenji Mitsusada 72 (EX), vintage CPU Fight deck "TRUE dai" (recipe 734, own AI 6734; Dimension Police, Daikaiser -> PR/0163
-- Great Daikaiser Break Ride + Legion, Commander Laurel restand). Rules from output/vintage_npc_20261213/briefs/kenji_truedai.md
-- (the user's 3 replays + videos). Ability indexes from the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local GDK, GDY, DAIKAISER, DAIYUSHA, LAUREL, DRILLER, BRAVE = 32079, 16400, 14601, 14602, 15614, 14608, 14611
local DP = 14

-- ability_rules.lua: Daikaiser #0 (CB1 Break Ride bonus), Daibrave #1 (granted CB1 draw on hit) and Laurel #0 (rest 4, stand the
-- vanguard) always; Daibrave #0 (soul -> drop, grant the draw) every turn it is offered (P2). Merged, never reassigned.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("yes", {[DAIKAISER] = {[0] = true}, [BRAVE] = {[1] = true}, [LAUREL] = {[0] = true}})
merge("act_yes", {[BRAVE] = {[0] = true}})

local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}
local function hand_count(id)
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do if PosCardList.GetCardId(ePosition_Hand, j) == id then c = c + 1 end end
  return c
end
local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function ability_is(id, idx)
  return LuaCard.GetCardId(eLuaCard_AbilityPlayer) == id and Ability.GetAbilityIndex() == idx
    and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end

-- Rides R1-R5 (the game draws by weight: steep).
local RIDE_RANK = {
  [1] = {[BRAVE] = 100000, [14610] = 10000, [LAUREL] = 1000, [14844] = 1},     -- Daibrave > Daitiger > Laurel; Daishield last
  [2] = {[14605] = 100000, [DRILLER] = 10000, [14606] = 1000},                 -- Daidragon > Daidriller > Kaizard
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __kenji_ride then
  __kenji_ride = function(...)
    cur(...)
    pcall(function()
      local vg, dmg, rank = PosCardList.GetGrade(ePosition_VanguardCircle, 0), Fight.GetDamageNum(), nil
      if vg == 2 then
        -- R3: Daikaiser at damage <= 3 (the Break Ride base), else PR/0163 (Legion at once), else Daiyusha; Great Daiyusha (the
        -- Legion mate, 2 copies) only when nothing else is offered
        rank = {[DAIKAISER] = dmg <= 3 and 100000 or 10000, [GDK] = dmg <= 3 and 10000 or 100000, [DAIYUSHA] = 1000, [GDY] = 1}
      elseif vg == 3 then
        local want
        if vg_id() == DAIKAISER then
          want = dmg >= 4 and GDK or nil                                          -- R4 Break Ride only at 4+
        elseif vg_id() == GDK and dmg >= 4 and hand_count(DAIKAISER) > 0 and hand_count(GDK) > 0 and Fight.GetCounterNum() >= 2 then
          want = DAIKAISER                                                        -- R5 re-set for another Break Ride
        elseif vg_id() ~= GDK then
          return                                                                  -- other vanguards: the AI's choice
        end
        for i = 0, LuaCardList.GetSize() - 1 do
          LuaCardList.SetWeight(i, (want and LuaCardList.GetCardId(i) == want) and 100000 or 0)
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
  FightLuaUpdate_Ride = __kenji_ride
end

-- P5: Daidriller #0 (CB1 +4000 when placed) only before LB4 (damage <= 3) with CB >= 3 left; the Break Ride turn needs the CB.
-- Banned both in the AUTO weights and at the "pay this cost?" window (sw_gate.lua: the game asks there).
local function driller_ban() return Fight.GetDamageNum() >= 4 or Fight.GetCounterNum() < 3 end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __kenji_auto then
  __kenji_auto = function(...)
    auto(...)
    pcall(function()
      if not driller_ban() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == DRILLER and AbilityList.GetAbilityIdx(i) == 0 then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __kenji_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __kenji_sw then
  __kenji_sw = function(...)
    sw(...)
    pcall(function() if ability_is(DRILLER, 0) and driller_ban() then Command.SetIndex(1) end end)
  end
  FightLuaUpdate_SelectWindow = __kenji_sw
end

-- B1, Laurel loop: with a 2+ crit vanguard, Laurel standing on RC, 4+ standing DP rear-guards and an opponent front rear-guard, the vanguard attacks
-- first, at the weakest front rear-guard (an easy hit); Laurel then rests 4 rear-guards (back row first) and the vanguard stands
-- to attack the vanguard. After that fewer than 4 stand, so the second attack goes back to the AI's normal choice.
local function laurel_ready()
  -- board 2026-12-13: the loop on every turn cost 19 points of mirror wins (66 -> 47 %; 64 without it): resting 4 rear-guards
  -- trades two boosted rear-guard attacks for one vanguard attack, so only with a 2+ crit vanguard (Break Ride / Legion turn)
  if PosCardList.GetCritical(ePosition_VanguardCircle, 0) < 2 then return false end
  local laurel, n = false, 0
  for _, p in ipairs(RCS) do
    if PosCardList.GetSize(p) > 0 and PosCardList.IsStand(p, 0) and PosCardList.GetClan(p, 0) == DP then
      n = n + 1
      if PosCardList.GetCardId(p, 0) == LAUREL then laurel = true end
    end
  end
  if not laurel or n < 4 then return false end
  return RPosCardList.GetSize(ePosition_RearguardCircle_LF) + RPosCardList.GetSize(ePosition_RearguardCircle_RF) > 0
end
local atk = FightLuaUpdate_Attacker
if type(atk) == "function" and atk ~= __kenji_atk then
  __kenji_atk = function(...)
    atk(...)
    pcall(function()
      if not laurel_ready() then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, LuaCardList.IsVanguard(i) and 100000 or 0) end
    end)
  end
  FightLuaUpdate_Attacker = __kenji_atk
end
local tgt = FightLuaUpdate_Target
if type(tgt) == "function" and tgt ~= __kenji_tgt then
  __kenji_tgt = function(...)
    tgt(...)
    pcall(function()
      if not (LuaCard.IsVanguard(eLuaCard_Attacker) and laurel_ready()) then return end
      local ap = LuaCard.GetPower(eLuaCard_Attacker)
      local best, bp
      for i = 0, LuaCardList.GetSize() - 1 do
        local p = LuaCardList.GetPower(i)
        if not LuaCardList.IsVanguard(i) and p <= ap and (bp == nil or p < bp) then best, bp = i, p end
      end
      if best == nil then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == best and 100000 or 0) end
    end)
  end
  FightLuaUpdate_Target = __kenji_tgt
end
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __kenji_cost then
  __kenji_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not ability_is(LAUREL, 0) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        LuaCardList.SetWeight(i, FRONT[LuaCardList.GetCurrentPosition(i)] and 1 or 1000)   -- back row first
      end
    end)
  end
  FightLuaUpdate_Cost = __kenji_cost
end
