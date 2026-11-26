-- Ability costs the AI weighted all 0 ("took nothing", ~11 per fight on our own AIs, 0 on the author's fan AI; 2026-11-18):
-- the AI already chose to use the ability, so pay with the least valuable cards instead of the first one offered.
-- Higher weight = paid first. Only the CPU's own abilities, only when the AI's own Cost weights are all <= 0.
-- Hand: keep shield, sentinels and the only card for the next ride. Rear-guards: rested first, then back row, then low power.
-- Soul / damage / drop: all equal. The game DRAWS by weight (0x1401395d0: r = rand[0, sum)) and with all weights 0 on a
-- forced cost it shuffles and pays with RANDOM cards, so the weights are steep by rank: 1000 / 100 / 10 / 1.
local REARS = {[ePosition_RearguardCircle_LF] = "front", [ePosition_RearguardCircle_RF] = "front",
               [ePosition_RearguardCircle_LB] = "back", [ePosition_RearguardCircle_CB] = "back",
               [ePosition_RearguardCircle_RB] = "back"}

local function only_next_ride(i)
  local want = PosCardList.GetGrade(ePosition_VanguardCircle, 0) + 1
  if LuaCardList.GetGrade(i) ~= want then return false end
  local n = 0
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetGrade(ePosition_Hand, j) == want then n = n + 1 end
  end
  return n <= 1
end

local function cheap(i)
  local pos = LuaCardList.GetCurrentPosition(i)
  if pos == ePosition_Hand then
    local keep = LuaCardList.GetShield(i) / 1000
    if LuaCardList.IsSentinel(i) then keep = keep + 30 end
    if only_next_ride(i) then keep = keep + 30 end
    return math.max(1, 80 - keep)
  end
  local row = REARS[pos]
  if row then
    return (LuaCardList.IsRest(i) and 60 or 0) + (row == "back" and 30 or 1) + math.max(0, 9 - LuaCardList.GetPower(i) / 2000)
  end
  return 10
end

local function fix()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local n = LuaCardList.GetSize()
  for i = 0, n - 1 do
    if LuaCardList.GetWeight(i) > 0 then return end
  end
  local order = {}
  for i = 0, n - 1 do order[#order + 1] = {i = i, c = cheap(i)} end
  table.sort(order, function(a, b) if a.c ~= b.c then return a.c > b.c end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_cost_cheap then
  __vgfix_cost_cheap = function(...)
    local r = table.pack(cur(...))
    pcall(fix)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Cost = __vgfix_cost_cheap
end
