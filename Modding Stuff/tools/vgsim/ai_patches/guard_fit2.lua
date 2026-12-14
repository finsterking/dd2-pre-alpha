-- guard_fit2 (2026-12-05 night): guard_fit + clear the answer once the attack is already stopped (board: over-guard 0.48/fight
-- left with guard_fit, e.g. s248 20000 + 15000 on an 18000 vs 13000 attack: the CPU kept adding after enough).
-- Guard with the smallest shield that is enough (2026-12-05, blunder_board: "over-guard" was the top questionable move on
-- 19 of 21 own-AI decks, e.g. a 15000 trigger thrown at a 13000 vs 10000 attack with a 5000 grade 1 in hand). A player
-- keeps one drive trigger to spare against a vanguard (5000 vintage / 10000 standard, as guard_enough5) and pays it with
-- the cheapest card that covers it. Only when the AI already chose to guard and no perfect guard is in play: the card
-- with the smallest shield >= what is still needed gets the pick, alone; if no single card is enough, the AI's own
-- weights stay (the game asks again after each guardian).
local function fix()
  local n = LuaCardList.GetSize()
  local any = false
  for i = 0, n - 1 do
    if LuaCardList.GetWeight(i) > 0 then
      any = true
      if LuaCardList.IsSentinel(i) then return end
    end
  end
  if not any then return end
  for j = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    if PosCardList.IsSentinel(ePosition_GuardianCircle, j) then return end
  end
  local spare = 0
  if LuaCard.IsVanguard(eLuaCard_Attacker) then
    spare = 10000
    if Fight.GetRuleKind() == eRuleKind_Vintage then spare = 5000 end
  end
  local need = LuaCard.GetPower(eLuaCard_Attacker) + spare - LuaCard.GetPower(eLuaCard_Target) + 1
  if need <= 0 then                       -- already stopped (guardians count in the target power): no more guardians
    for i = 0, n - 1 do LuaCardList.SetWeight(i, 0) end
    return
  end
  local best, bs, big, gs, sum = nil, nil, nil, 0, 0
  for i = 0, n - 1 do
    local s = LuaCardList.GetShield(i)
    -- a card the AI chose, or a grade 0 (trigger, spare by nature): never a unit it meant to keep (next ride, boss)
    local ok = (LuaCardList.GetWeight(i) > 0 or LuaCardList.GetGrade(i) == 0) and not LuaCardList.IsSentinel(i)
    if ok then
      sum = sum + s
      if s >= need and (bs == nil or s < bs) then best, bs = i, s end
      if s > gs then big, gs = i, s end
    end
  end
  -- no single card is enough but a few are: the biggest now, the game asks again and the next pick closes the gap
  if best == nil and big ~= nil and sum >= need then best = big end
  if best == nil then return end
  for i = 0, n - 1 do LuaCardList.SetWeight(i, 0) end
  LuaCardList.SetWeight(best, 1000)
  Command.SetSelectNum(1)
end
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_guard_fit2 then
  __vgfix_guard_fit2 = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_guard_fit2
end
