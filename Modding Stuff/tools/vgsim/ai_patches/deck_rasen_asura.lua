-- Rasen 2, vintage CPU Fight deck "asura kaiser" (recipe 743, own AI 6743; Nova Grappler: Asura Kaiser / Mond Blaukluger, then the
-- Immortal, Asura Kaiser Break Ride with Mond's stand-all and Immortal's restand). Rules from
-- output/vintage_npc_20261213/briefs/rasen_asura.md (guides + 4 videos; no replay of this deck). Ability indexes from the vgsim db
-- (Mond #3 / Immortal #3 = the granted skills, as seen on the board). List after the S0 stack, before ability_rules. Credit: Tristen.
local MOND, ASURA, KIRARA = 14753, 15007, 15217
local IMMORTAL = {[14751] = true, [14801] = true}

-- ability_rules.lua: Mond #3 (granted CB1, stand all NG rear-guards on each vanguard attack) and Immortal #3 (granted CB2 + discard 2,
-- restand) always. Merged, never reassigned.
VGFIX_RULES = VGFIX_RULES or {}
local function merge(k, t)
  VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, v in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}; for i, b in pairs(v) do VGFIX_RULES[k][id][i] = b end end
end
merge("yes", {[MOND] = {[3] = true}, [14751] = {[3] = true}, [14801] = {[3] = true}})

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function in_hand(set)
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do if set[PosCardList.GetCardId(ePosition_Hand, j)] then return true end end
  return false
end

-- Rides (the game draws by weight: steep).
local RIDE_RANK = {
  [1] = {[14774] = 100000, [15675] = 10000, [15061] = 1000, [15439] = 100, [14857] = 10, [14758] = 1},   -- Bear Down ... never Blau
  [2] = {[KIRARA] = 100000, [14763] = 10000, [15438] = 1000},                                          -- Kirara > Daredevil
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __rasen_ride then
  __rasen_ride = function(...)
    cur(...)
    pcall(function()
      local vg, dmg, rank = PosCardList.GetGrade(ePosition_VanguardCircle, 0), Fight.GetDamageNum(), nil
      if vg == 2 then
        -- first G3: Asura Kaiser at damage <= 2 (Immortal +2000 from the soul), Mond at 3+; Immortal never first
        rank = {[ASURA] = dmg <= 2 and 100000 or 10000, [MOND] = dmg <= 2 and 10000 or 100000, [14751] = 1, [14801] = 1}
      elseif vg == 3 then
        local v, want = vg_id(), nil
        if v == MOND then
          want = dmg >= 4 and "immortal" or nil                                  -- Break Ride only at 4+
        elseif v == ASURA then
          if dmg >= 3 and in_hand({[MOND] = true}) and in_hand(IMMORTAL) then want = MOND
          elseif dmg >= 4 and not in_hand({[MOND] = true}) then want = "immortal" end
        else
          return                                                                -- Immortal: the AI's choice
        end
        for i = 0, LuaCardList.GetSize() - 1 do
          local id = LuaCardList.GetCardId(i)
          local hit = (want == "immortal" and IMMORTAL[id]) or (want ~= nil and want == id)
          LuaCardList.SetWeight(i, hit and 100000 or 0)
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
  FightLuaUpdate_Ride = __rasen_ride
end

-- Kirara #0 (CB2 draw on hit): only with CB >= 5 (3+ stay free) and not on the Mond / Immortal turns (the kill turn and the one
-- before it need the CB). Set both in the AUTO weights and at the "pay this cost?" window (sw_gate.lua: the game asks there).
local function kirara_ban()
  local v = vg_id()
  return Fight.GetCounterNum() < 5 or v == MOND or IMMORTAL[v] == true
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __rasen_auto then
  __rasen_auto = function(...)
    auto(...)
    pcall(function()
      if not kirara_ban() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == KIRARA and AbilityList.GetAbilityIdx(i) == 0 then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __rasen_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __rasen_sw then
  __rasen_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival and LuaCard.GetCardId(eLuaCard_AbilityPlayer) == KIRARA
          and Ability.GetAbilityIndex() == 0 and kirara_ban() then
        Command.SetIndex(1)
      end
    end)
  end
  FightLuaUpdate_SelectWindow = __rasen_sw
end
