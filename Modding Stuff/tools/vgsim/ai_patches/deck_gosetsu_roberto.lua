-- Gosetsu 3, vintage CPU Fight deck "ROBERTO" (recipe 744, own AI 6744; Granblue: Negrobolt Legion with Ghoul Dragon, drop-zone
-- recursion; Pinot Noir the backup). Rules from output/vintage_npc_20261213/briefs/gosetsu_roberto.md (guides + 3 videos; no
-- replay of this deck). Ability indexes from the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local NEGRO, NOIR, BLANC, RUIN, EVIL = 12751, 12723, 12752, 15202, 15250
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}
local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}

local function ability_is(id, idx)
  return LuaCard.GetCardId(eLuaCard_AbilityPlayer) == id and Ability.GetAbilityIndex() == idx
    and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end
local function rested_rg()
  for _, p in ipairs(RCS) do if PosCardList.GetSize(p) > 0 and PosCardList.IsRest(p, 0) then return true end end
  return false
end

-- Rides (the game draws by weight: steep): G1 Romario first, never the sentinels; G2 Ruin Shade > Corrupt Dragon, never the
-- Legion mates (Pinot Blanc, Ghoul Dragon); G3 Negrobolt first, Pinot Noir only without it.
local RIDE_RANK = {
  [1] = {[15076] = 100000, [EVIL] = 10000, [12830] = 1000, [14867] = 100, [24042] = 100, [15224] = 10, [15213] = 1, [12724] = 1},
  [2] = {[RUIN] = 100000, [14915] = 10000, [BLANC] = 1, [12753] = 1},
  [3] = {[NEGRO] = 100000, [NOIR] = 1},             -- 10000 still drew Noir 4 of 71 times with Negrobolt in hand (board 2026-12-13)
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __gosetsu_ride then
  __gosetsu_ride = function(...)
    cur(...)
    pcall(function()
      local rank = RIDE_RANK[PosCardList.GetGrade(ePosition_VanguardCircle, 0) + 1]
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __gosetsu_ride
end

-- "You may" answers, in the AUTO weights and at the "pay this cost?" window (sw_gate.lua: the game asks there).
--   Pinot Noir #2 (retire your own rear-guard: +5000): no (a last resort in the guides; S0 paid it 25 of 25).
--   Negrobolt #1 (CB1 + retire your own rear-guard, call from the drop zone): yes when a rear-guard already attacked / boosted.
--   Pinot Blanc #0 (CB1 from the drop zone when the vanguard Legions): with CB >= 3 (2 left).
--   Ruin Shade #0 / Evil Shade #0 (mill 2): stop once the deck is down to 15 cards.
-- Returns true = pay, false = decline, nil = the AI's own answer.
local function answer(id, idx)
  if id == NOIR and idx == 2 then return false end
  if id == NEGRO and idx == 1 then return rested_rg() end
  if id == BLANC and idx == 0 then return Fight.GetCounterNum() >= 3 end
  if (id == RUIN or id == EVIL) and idx == 0 and ePosition_Deck then
    if PosCardList.GetSize(ePosition_Deck) <= 15 then return false end
  end
  return nil
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __gosetsu_auto then
  __gosetsu_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local a = answer(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i))
        if a == true then AbilityList.SetWeight(i, 100); AbilityList.SetWeightAbility(i, 1)
        elseif a == false then AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0) end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __gosetsu_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __gosetsu_sw then
  __gosetsu_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      local a = answer(LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex())
      if a ~= nil then Command.SetIndex(a and 0 or 1) end
    end)
  end
  FightLuaUpdate_SelectWindow = __gosetsu_sw
end

-- Negrobolt #1 / Pinot Noir #2 cost: retire a rear-guard that already attacked (rested), a front one first (its circle gets the
-- drop-zone call and can attack again); a standing front one only if nothing else.
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __gosetsu_cost then
  __gosetsu_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not (ability_is(NEGRO, 1) or ability_is(NOIR, 2)) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local front, rest = FRONT[LuaCardList.GetCurrentPosition(i)], LuaCardList.IsRest(i)
        LuaCardList.SetWeight(i, rest and (front and 1000 or 100) or (front and 1 or 10))
      end
    end)
  end
  FightLuaUpdate_Cost = __gosetsu_cost
end

-- Back centre (+3000 for Negrobolt #2): when the main phase would end (type Move) with the back centre empty and a non-trigger,
-- non-sentinel unit in hand that can be called, call instead; a G0 / G1 call (or any call with no empty front circle) goes to the back
-- centre (board 2026-12-13: 80 vanguard attacks had it empty, 31 of them with such a unit in hand). Stateless: the game builds a fresh
-- Lua state per decision. Triggers are not called for it (they stay guards).
local function bc_wanted()
  if PosCardList.GetSize(ePosition_RearguardCircle_CB) > 0 or PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 2 then return false end
  local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetCardKind(ePosition_Hand, j) == eCardKind_Unit and PosCardList.GetTriggerKind(ePosition_Hand, j) == 0
        and not PosCardList.IsSentinel(ePosition_Hand, j) and PosCardList.GetGrade(ePosition_Hand, j) <= vg then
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
if type(smp) == "function" and smp ~= __gosetsu_smp then
  __gosetsu_smp = function(...)
    __vgfix_main_type = nil
    smp(...)
    pcall(function()
      if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
      if bc_wanted() then Command.SelectMainPhaseType(eMainPhaseSelect_Call) end
    end)
  end
  FightLuaUpdate_SelectMainPhase = __gosetsu_smp
end
local ccard = FightLuaUpdate_Call_Card
if type(ccard) == "function" and ccard ~= __gosetsu_ccard then
  __gosetsu_ccard = function(...)
    ccard(...)
    pcall(function()
      if not bc_wanted() then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if LuaCardList.GetWeight(i) > 0 then any = true end end
      if any then return end                                  -- the AI already has a pick
      for i = 0, LuaCardList.GetSize() - 1 do                 -- nothing picked (our forced Call): the lowest-grade non-trigger
        local ok = LuaCardList.GetTriggerKind(i) == 0 and not LuaCardList.IsSentinel(i)
        LuaCardList.SetWeight(i, ok and (10 ^ (3 - LuaCardList.GetGrade(i))) or 0)
      end
    end)
  end
  FightLuaUpdate_Call_Card = __gosetsu_ccard
end
local cpos = FightLuaUpdate_Call_Position
if type(cpos) == "function" and cpos ~= __gosetsu_cpos then
  __gosetsu_cpos = function(...)
    cpos(...)
    pcall(function()
      if PosCardList.GetSize(ePosition_RearguardCircle_CB) > 0 then return end
      local bc, front_empty = nil, false
      for i = 0, PosList.GetSize() - 1 do
        local p = PosList.Get(i)
        if p == ePosition_RearguardCircle_CB then bc = i end
        if (p == ePosition_RearguardCircle_LF or p == ePosition_RearguardCircle_RF) and PosCardList.GetSize(p) == 0 then front_empty = true end
      end
      if bc == nil or (LuaCard.GetGrade(eLuaCard_TmpCallCard) >= 2 and front_empty) then return end
      for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, i == bc and 100000 or 0) end
    end)
  end
  FightLuaUpdate_Call_Position = __gosetsu_cpos
end
