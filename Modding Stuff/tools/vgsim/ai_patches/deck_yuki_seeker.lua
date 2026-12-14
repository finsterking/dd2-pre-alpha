-- Yuki 1, vintage CPU Fight deck "seeker" (recipe 742, own AI 6742; Royal Paladin Seekers: Alfred Exiv Legion, then the Thing Saver
-- Dragon finisher and its re-ride). Rules from output/vintage_npc_20261213/briefs/yuki_seeker.md (guides + 3 videos; no replay of
-- this deck). Ability indexes from the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local SAVER, ALFRED, FILE, GILDAS, BBS = 17802, 17801, 17832, 17828, 17445

-- ability_rules.lua: File #1 (soul itself, call BBS when the vanguard Legions) always (P2); Alfred #2 (ACT CB2, call a Seeker) never
-- (P5: it burns the re-ride's CB2). Merged, never reassigned.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("yes", {[FILE] = {[1] = true}})
merge("act_no", {[ALFRED] = {[2] = true}})

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function in_hand(id)
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do if PosCardList.GetCardId(ePosition_Hand, j) == id then return true end end
  return false
end
local function ability_is(id, idx)
  return LuaCard.GetCardId(eLuaCard_AbilityPlayer) == id and Ability.GetAbilityIndex() == idx
    and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end

-- Rides R1-R4 (the game draws by weight: steep).
local RIDE_RANK = {
  [1] = {[17450] = 100000, [17830] = 10000, [15042] = 1000, [17831] = 10, [17814] = 1, [17815] = 1},  -- Cynric > Isbuzzard > Lien
  [2] = {[17446] = 100000, [GILDAS] = 10000, [BBS] = 1},                                             -- Cerdic > Gildas > BBS last
  [3] = {[ALFRED] = 100000, [SAVER] = 10000},                                                        -- Alfred Exiv first
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __yuki_ride then
  __yuki_ride = function(...)
    cur(...)
    pcall(function()
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      if vg == 3 then
        if vg_id() ~= ALFRED then return end
        -- R4: on Alfred, ride Thing Saver only once the opponent is at 4+ damage; otherwise stay on Alfred
        local go = RFight.GetDamageNum() >= 4
        for i = 0, LuaCardList.GetSize() - 1 do
          LuaCardList.SetWeight(i, (go and LuaCardList.GetCardId(i) == SAVER) and 100000 or 0)
        end
        return
      end
      local rank = RIDE_RANK[vg + 1]
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __yuki_ride
end

-- "You may" answers, both in the AUTO weights and at the "pay this cost?" window (sw_gate.lua: the game asks there).
--   B1 / B3 Thing Saver #1 re-ride (CB2 SB3 discard 2): yes from opponent damage 3, never at 0-2 (the game checks the costs).
--   P4 BBS #0 retire (CB1): only with CB >= 4 (3 left) or when no re-ride is planned (no Thing Saver on VC or in hand).
--   P3 Gildas #0 (CB1, call a Seeker when the vanguard Legions): CB >= 3 (2 left for the re-ride), or on a Thing Saver Legion.
-- Returns true = pay, false = decline, nil = the AI's own answer.
local function answer(id, idx)
  local cb = Fight.GetCounterNum()
  if id == SAVER and idx == 1 then return RFight.GetDamageNum() >= 3 end
  if id == BBS and idx == 0 then return cb >= 4 or not (vg_id() == SAVER or in_hand(SAVER)) end
  if id == GILDAS and idx == 0 then return cb >= 3 or vg_id() == SAVER end
  return nil
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __yuki_auto then
  __yuki_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local a = answer(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i))
        if a == true then AbilityList.SetWeight(i, 100); AbilityList.SetWeightAbility(i, 1)
        elseif a == false then AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0) end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __yuki_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __yuki_sw then
  __yuki_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      local a = answer(LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex())
      if a ~= nil then Command.SetIndex(a and 0 or 1) end
    end)
  end
  FightLuaUpdate_SelectWindow = __yuki_sw
end

-- P5 backstop: the exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero Alfred #2, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __yuki_st then
  __yuki_st = function(...)
    st(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == ALFRED and AbilityList.GetAbilityIdx(i) == 2 then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __yuki_st
end
