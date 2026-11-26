-- (v2 2026-11-23: v1 picked field / soul cards too and lost 10 % in 100 paired fights: searches and forced discards only)
-- GoldenKnight (Tristen 297): picks the generic AI scores all 0 (2026-11-23 play test: Gorboduc revealed a grade 3, "searched"
-- nothing and still discarded; "look at the top N, call one" skills called nothing). Only our own abilities, only when nothing
-- is weighted. From the hand (a discard): the card a player lets go first - never the last grade 3 (Stride cost), a heal (G
-- guardian cost) or a sentinel while anything else is there. From anywhere else (search / call): VGFIX_RIDE_FIRST cards
-- (Gurguit) first, then the highest grade.
local function hand_keep(i, g3s)
  local g = LuaCardList.GetGrade(i)
  if LuaCardList.IsSentinel(i) then return 90 end
  if LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal then return 80 end
  if g == 3 then return g3s <= 1 and 85 or 20 end
  if g == 0 then return 50 end          -- 10000 shield
  return 30 + g                          -- grade 1 / 2: attackers and 5000 shield
end

local function fix()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local n = LuaCardList.GetSize()
  if n == 0 then return end
  local from_hand, g3s = true, 0
  for i = 0, n - 1 do
    if LuaCardList.GetWeight(i) > 0 then return end
    if LuaCardList.GetSide(i) == eSide_Rival then return end           -- targets on the other side: the AI's own business
    if LuaCardList.GetCurrentPosition(i) ~= ePosition_Hand then from_hand = false end
    if LuaCardList.GetGrade(i) == 3 then g3s = g3s + 1 end
  end
  if from_hand then
    if Command.IsUpTo() then return end                                -- an optional pick from the hand: leave it
  else
    for i = 0, n - 1 do                                                -- a search / look only: never units on the field,
      local p = LuaCardList.GetCurrentPosition(i)                      -- soul or damage (taking nothing can be right there)
      if p ~= ePosition_Deck and p ~= ePosition_Look and p ~= 21 then return end   -- 21: vgsim reports looked-at cards there
    end
  end
  local first = VGFIX_RIDE_FIRST or {}
  local best, score
  for i = 0, n - 1 do
    local s
    if from_hand then s = 100 - hand_keep(i, g3s)
    else s = LuaCardList.GetGrade(i) * 10 + (first[LuaCardList.GetCardId(i)] and 100 or 0) + 1 end
    if best == nil or s > score then best, score = i, s end
  end
  if best then LuaCardList.SetWeight(best, 100) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_gkpick2_" .. name] then
    local w = function(...) cur(...) pcall(fix) end
    _G["__vgfix_gkpick2_" .. name] = w
    _G[name] = w
  end
end
