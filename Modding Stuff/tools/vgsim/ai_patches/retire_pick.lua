-- Retire costs from our own rear-guards (2026-12-02, Hao's Luard debug run: Dagda / Dragabyss ACT retires (ability kind 3)
-- and Dragstrider / Ritual AUTO retires (kind 2) came back with NOTHING weighted - the generic AI has no score for "which of my
-- units to retire". In the game an all-zero pick is a weighted draw = random (memory cost-skipping-no-effect); in vgsim the
-- ability fizzles. Rule: a forced Cost ask whose candidates are all our rear-guards and that nobody weighted -> the unit a
-- player gives up first: VGFIX_RETIRE_PREF[id] (deck file) if set, else a trigger unit on RC, a rested unit (already
-- attacked / boosted), the lowest power; VGFIX_RETIRE_KEEP[id] last.
local RC = {[ePosition_RearguardCircle_CB] = true, [ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true,
            [ePosition_RearguardCircle_LB] = true, [ePosition_RearguardCircle_RB] = true}

local function fix()
  local n = LuaCardList.GetSize()
  if n == 0 or Command.IsUpTo() then return end                                           -- an optional pick: leave it
  for i = 0, n - 1 do
    if LuaCardList.GetWeight(i) > 0 then return end
    if not RC[LuaCardList.GetCurrentPosition(i)] or LuaCardList.GetSide(i) == eSide_Rival then return end
  end
  local pref, keep = VGFIX_RETIRE_PREF or {}, VGFIX_RETIRE_KEEP or {}
  local order = {}
  for i = 0, n - 1 do
    local id = LuaCardList.GetCardId(i)
    local s
    if keep[id] then s = 1
    elseif pref[id] then s = 100 + pref[id]
    else
      s = 50 + (LuaCardList.GetTriggerKind(i) ~= 0 and 20 or 0) + (LuaCardList.IsStand(i) and 0 or 15)
          - math.floor(LuaCardList.GetPower(i) / 2000)
    end
    order[#order + 1] = {i = i, s = s}
  end
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_retire_pick then
  __vgfix_retire_pick = function(...) local r = table.pack(cur(...)) pcall(fix) return table.unpack(r, 1, r.n) end
  FightLuaUpdate_Cost = __vgfix_retire_pick
end
