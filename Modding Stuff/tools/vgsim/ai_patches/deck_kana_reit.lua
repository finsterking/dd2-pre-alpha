-- Kana 9, vintage CPU Fight deck "Reit" (recipe 750, own AI 6750; Bermuda Triangle, Meer -> Reit Break Ride + Peace loop).
-- Rules from output/vintage_npc_20261213/briefs/kana_reit.md (the user's 5 replays + videos). Ability indexes from the vgsim db.
-- B (168xx) and W (169xx) prints share a name: id % 100 is the name key. List after the S0 stack, before ability_rules. Credit: Tristen.
local function nk(id) return (id >= 16800 and id < 17000) and id % 100 or nil end
local REIT, MEER, DARLING, PEACE, RICCA = 2, 3, 27, 14, 19

-- ability_rules.lua: Meer #3 (granted CB1 return + re-call) and Peace #0 (CB1 draw / unflip) always (B2, P4). Merged.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("yes", {[16803] = {[3] = true}, [16903] = {[3] = true}, [16814] = {[0] = true}, [16914] = {[0] = true}})

local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local function hand_keys()
  local n = {}
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    local k = nk(PosCardList.GetCardId(ePosition_Hand, j))
    if k then n[k] = (n[k] or 0) + 1 end
  end
  return n
end
local function on_rc(key)
  local c = 0
  for _, p in ipairs(RCS) do
    if PosCardList.GetSize(p) > 0 and nk(PosCardList.GetCardId(p, 0)) == key then c = c + 1 end
  end
  return c
end
local function vg_key() return nk(PosCardList.GetCardId(ePosition_VanguardCircle, 0)) end
local function ability_key(idx)
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival or Ability.GetAbilityIndex() ~= idx then return nil end
  return nk(LuaCard.GetCardId(eLuaCard_AbilityPlayer))
end

-- B4: the pair Reit #0 discards (the discard comes before the name check): Reit+Reit > same triggers > G2 > Peace > rest;
-- never the last two Arias at 5 damage.
local PAIR_RANK = {[REIT] = 100000, [29] = 10000, [30] = 10000, [31] = 10000, [32] = 10000, [34] = 10000,
                   [5] = 1000, [10] = 1000, [RICCA] = 1000, [PEACE] = 100}
local function best_pair()
  local best, bw = nil, 0
  for k, c in pairs(hand_keys()) do
    local w = PAIR_RANK[k] or ((k == 8 and Fight.GetDamageNum() >= 5) and 0 or 10)
    if c >= 2 and w > bw then best, bw = k, w end
  end
  return best
end

-- Rides R1-R6 (the game draws by weight: steep).
local RIDE_RANK = {
  [1] = {[21] = 100000, [PEACE] = 10000, [8] = 1000, [26] = 0},           -- Parana > Peace > Aria, never Kura
  [2] = {[5] = 100000, [10] = 10000, [RICCA] = 1000},                     -- Rhone > Syr Darya > Ricca
  [3] = {[MEER] = 100000, [REIT] = 10000},                                -- first G3 = Meer
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __kana_ride then
  __kana_ride = function(...)
    cur(...)
    pcall(function()
      local vg, want = PosCardList.GetGrade(ePosition_VanguardCircle, 0), nil
      if vg == 3 then
        local h = hand_keys()
        if vg_key() == MEER then
          want = Fight.GetDamageNum() >= 4 and REIT or nil              -- R4 stay on Meer at <= 3, R5 Break Ride at 4+
        elseif vg_key() == REIT and h[MEER] and h[REIT] and not best_pair() then
          want = MEER                                                   -- R6 re-set for another Break Ride next turn
        end
        for i = 0, LuaCardList.GetSize() - 1 do
          LuaCardList.SetWeight(i, (want and nk(LuaCardList.GetCardId(i)) == want) and 100000 or 0)
        end
        return
      end
      local rank = RIDE_RANK[vg + 1]
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if (rank[nk(LuaCardList.GetCardId(i)) or -1] or 0) > 0 then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[nk(LuaCardList.GetCardId(i)) or -1] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __kana_ride
end

local function reit_ban(idx)
  if idx == 1 then return PosCardList.GetPower(ePosition_VanguardCircle, 0) >= 21000 end
  return Fight.GetCounterNum() < 2 or not best_pair()
end
-- B3: Reit #1 (SB1 bounce) never while Meer's +10000 is on Reit (Meer #3 returns everything anyway).
-- shortcut: "Meer live" = vanguard power >= 21000 at the attack (Reit 11000 + 10000); a restood Reit (+3000) with a 7000 boost
-- also reads 21000 and skips one bounce. Upgrade if the board shows Reit #1 declined off Break Ride turns.
-- B4: Reit #0 restand only with a same-name pair in hand and CB2.
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __kana_auto then
  __kana_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if nk(AbilityList.GetCardId(i)) == REIT then
          local idx = AbilityList.GetAbilityIdx(i)
          if (idx == 0 or idx == 1) and reit_ban(idx) then AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0) end
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __kana_auto
end

-- The same two bans at the "pay this cost?" window: the exe's AUTO draw still gives a 0-weight FIRST entry one roll.
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __kana_sw then
  __kana_sw = function(...)
    sw(...)
    pcall(function()
      for _, idx in ipairs({0, 1}) do
        if ability_key(idx) == REIT and reit_ban(idx) then Command.SetIndex(1) end
      end
    end)
  end
  FightLuaUpdate_SelectWindow = __kana_sw
end

-- Picks: Reit #0 discards the best pair; Darling #1 returns Peace > Ricca (P1 / P2).
local function pick()
  local k = ability_key(0)
  if k == REIT then
    local want = best_pair()
    if not want then return end
    for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, nk(LuaCardList.GetCardId(i)) == want and 100000 or 0) end
  elseif ability_key(1) == DARLING then
    for i = 0, LuaCardList.GetSize() - 1 do
      local n = nk(LuaCardList.GetCardId(i))
      LuaCardList.SetWeight(i, n == PEACE and 100000 or (n == RICCA and 10000 or 1))
    end
  end
end
for _, name in ipairs({"FightLuaUpdate_Cost", "FightLuaUpdate_AbilityTarget"}) do
  local c = _G[name]
  if c == nil or c ~= _G["__kana_pick_" .. name] then
    local w = function(...)
      if type(c) == "function" then c(...) end
      pcall(pick)
    end
    _G["__kana_pick_" .. name] = w
    _G[name] = w
  end
end

-- P1 / P2: Darling's ACT (soul itself, return every unit of one name) only with 2+ Peace on RC (the Peace loop) or Ricca on RC.
local function darling_ok() return on_rc(PEACE) >= 2 or on_rc(RICCA) >= 1 end
local sa = StartupAbility_Special
if type(sa) == "function" and sa ~= __kana_sa then
  __kana_sa = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, ban = pcall(function() return nk(AbilityList.GetCardId(cardIdx)) == DARLING and abilityIdx == 1 and not darling_ok() end)
    if ok and ban then AbilityList.SetWeightAbility(cardIdx, 0) return false end
    return sa(cardEnum, cardIdx, abilityIdx, ...)
  end
  StartupAbility_Special = __kana_sa
end
-- The exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero the banned one, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __kana_st then
  __kana_st = function(...)
    st(...)
    pcall(function()
      local ok = darling_ok()
      for i = 0, AbilityList.GetSize() - 1 do
        if nk(AbilityList.GetCardId(i)) == DARLING and AbilityList.GetAbilityIdx(i) == 1 and not ok then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __kana_st
end

-- P5: with both front circles taken, the next call is a booster (Peace > Darling > Parana > Kura), not a G2 / G3 behind
-- (board 2026-12-13: Meer #3 refills the hand and "non-booster behind, booster in hand" rose 0.26 -> 0.64 per fight).
local BOOST = {[PEACE] = 1000, [DARLING] = 100, [21] = 10, [26] = 1}
local ncall = FightLuaUpdate_Call_Card
if type(ncall) == "function" and ncall ~= __kana_ncall then
  __kana_ncall = function(...)
    ncall(...)
    pcall(function()
      if PosCardList.GetSize(ePosition_RearguardCircle_LF) == 0 or PosCardList.GetSize(ePosition_RearguardCircle_RF) == 0 then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if BOOST[nk(LuaCardList.GetCardId(i)) or -1] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, BOOST[nk(LuaCardList.GetCardId(i)) or -1] or 0) end
    end)
  end
  FightLuaUpdate_Call_Card = __kana_ncall
end
