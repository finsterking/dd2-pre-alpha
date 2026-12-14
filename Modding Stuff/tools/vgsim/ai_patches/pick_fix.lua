-- Picks a player makes without thinking (2026-12-02, the user watching Tristen's GoldenKnight in game, 1.8.40-T):
--  (a) "when he uses his GB2 he always calls grade 3s to the GC": Gurguit's GB2 guard skill looks at the top 4 and calls one
--      to GC; gk_pick2 takes Gurguit / the highest grade from any deck look (right for a ride search, wrong for a guardian).
--      Rule: a pick from the deck / a look during the OPPONENT's turn = a guardian -> the highest shield (sentinels last).
--  (b) "it used a search effect to look for its main grade 3 then discarded it instead of something else": with two grade 3s
--      in hand gk_pick2 scored a grade 3 as the card to drop first. Rule: a forced pick from the hand (a discard) drops the
--      card a player lets go first, every time (the AI's own weights too): never the boss (VGFIX_RIDE_FIRST) while anything
--      else is there, a spare grade 3 only after grade 0-2 cards (Stride cost), heals and sentinels last. VGFIX_RITUAL = true
--      (Ritual decks: grade 1s in the drop count) drops grade 1s first.
-- Only our own abilities' lists (side check), only lists the rule recognises; listed after gk_pick2 so it has the last word.
local function keep_score(i, g3s, bosses)
  local id, g = LuaCardList.GetCardId(i), LuaCardList.GetGrade(i)
  if VGFIX_RIDE_FIRST and VGFIX_RIDE_FIRST[id] then return bosses >= 3 and 60 or 98 end   -- the boss: keep (a 3rd copy may go)
  if LuaCardList.IsSentinel(i) then return 90 end
  if LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal then return 85 end
  if g >= 3 then return g3s <= 1 and 88 or 45 end                                         -- the last grade 3: Stride cost
  if g == 1 and VGFIX_RITUAL then return 10 end
  if g == 0 then return 50 end                                                            -- 10000 shield
  return 30 + g
end

local function steep(score)                      -- the game draws by weight: 1000 / 100 / 10 / 1 by rank
  local n, order = LuaCardList.GetSize(), {}
  for i = 0, n - 1 do order[#order + 1] = {i = i, s = score(i)} end
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

local function fix(hook)
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local n = LuaCardList.GetSize()
  if n < 2 then return end
  local from_hand, from_deck, g3s, bosses = true, true, 0, 0
  for i = 0, n - 1 do
    if LuaCardList.GetSide(i) == eSide_Rival then return end
    local p = LuaCardList.GetCurrentPosition(i)
    if p ~= ePosition_Hand then from_hand = false end
    if p ~= ePosition_Deck and p ~= ePosition_Look and p ~= 21 then from_deck = false end   -- 21: vgsim's looked-at cards
    if LuaCardList.GetGrade(i) >= 3 then g3s = g3s + 1 end
    if VGFIX_RIDE_FIRST and VGFIX_RIDE_FIRST[LuaCardList.GetCardId(i)] then bosses = bosses + 1 end
  end
  if from_deck and Fight.GetTurnSide() == eSide_Rival then                                 -- (a) a guardian from the deck
    steep(function(i)
      if LuaCardList.IsSentinel(i) then return 0 end
      return LuaCardList.GetShield(i) * 10 + (LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal and 0 or 1)
    end)
  elseif from_hand and hook == "FightLuaUpdate_AbilityTarget" and not Command.IsUpTo() then  -- (b) a discard from the hand
    -- (not AbilityCall_Card: "call a card from hand" skills - Amazing Professor, Heavenly Decree - want the BEST card)
    steep(function(i) return 100 - keep_score(i, g3s, bosses) end)
  end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_pickfix_" .. name] then
    local w = function(...) cur(...) pcall(fix, name) end
    _G["__vgfix_pickfix_" .. name] = w
    _G[name] = w
  end
end
