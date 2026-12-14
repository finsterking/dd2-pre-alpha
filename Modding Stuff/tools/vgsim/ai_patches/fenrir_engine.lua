-- Tristen's Fenrir (Genesis soul engine) played like its players (2026-12-02; user: "fenrir is a combo deck that is hard to
-- play, u need to research before trying to get the ai to play it right"; research_fenrir_combo.md: BCS 2017 Texas list,
-- Japanese / English guides). Only for decks that set VGFIX_FENRIR = true. Deck-specific rules:
--  A. Soul blast picks (every SB cost, all candidates in the soul): Tahro first when a stand pays (battle phase / a rested
--     rear-guard, GB1+), Grappa / Valencia next (free SC2) while the deck has 3+, then the call-back targets (Gjoll, Wiseman,
--     Fenrir, Dark Wolf, Gleipnir, Kotonoha) while a CB is there for Fenrir's call, then filler; the last Kibitsuhime and
--     GELGJA (its ACT only works from the soul) last.
--  B. Call-backs from the drop (Fenrir #2 / Leyding #2) take the big unit: Gjoll > Wiseman > Fenrir / Dark Wolf > Gleipnir >
--     any grade 2+; to an empty front circle, else over a RESTED front unit (one that already attacked).
--  C. Attack order: rear-guards first, Angelic Wiseman first of them, the vanguard last (its Ishtar / Vanargandr / Pallas
--     blasts stand the rear-guards that already attacked).
local TAHRO, GELGJA, KIBI = 22735, 22729, 25515
local REFILL = {[17368] = true, [17371] = true}                                            -- Grappa, Valencia
local BIG = {[22699] = 100, [17366] = 95, [31747] = 90, [25514] = 90, [31756] = 80, [22727] = 70}   -- call-back value
local FILLER_LOW_DECK = {[31822] = true}                                                   -- Dreaming Dragon: keep when deck <= 12
local WISEMAN = 17366
local FRONT = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}

local function steep(n, score, set)
  local order = {}
  for i = 0, n - 1 do order[#order + 1] = {i = i, s = score(i)} end
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do set(x.i, ({1000, 100, 10})[r] or 1) end
end

local function rested_rear()
  for _, p in ipairs({ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
                      ePosition_RearguardCircle_RB, ePosition_RearguardCircle_CB}) do
    if PosCardList.GetSize(p) > 0 and PosCardList.IsRest(p, 0) then return true end
  end
  return false
end

local function soul_count(id)
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_Soul) - 1 do if PosCardList.GetCardId(ePosition_Soul, j) == id then c = c + 1 end end
  return c
end

local function sb_pick()                                                                    -- A
  if VGFIX_FEN_OFF and VGFIX_FEN_OFF.cost then return end   -- ablation switch (tests only)
  if not VGFIX_FENRIR then return end
  local n = LuaCardList.GetSize()
  if n == 0 then return end
  for i = 0, n - 1 do if LuaCardList.GetCurrentPosition(i) ~= ePosition_Soul then return end end
  local gb, cb, deck = Fight.GetGbreakNum(), Fight.GetCounterNum(), PosCardList.GetSize(ePosition_Deck)
  local stand_pays = gb >= 1 and ((Fight.GetTurnSide() == eSide_Self and Fight.GetPhase() == 5) or rested_rear())
  local kibis = soul_count(KIBI)
  steep(n, function(i)
    local id = LuaCardList.GetCardId(i)
    if id == GELGJA then return 1 end
    if id == TAHRO then return stand_pays and 100 or 30 end
    if REFILL[id] then return deck >= 3 and 90 or 20 end
    if BIG[id] then return cb >= 1 and 80 or 40 end
    if id == KIBI then return kibis <= 1 and 2 or 50 end
    if FILLER_LOW_DECK[id] and deck <= 12 then return 10 end
    return 60
  end, LuaCardList.SetWeight)
end

local function callback_card()                                                              -- B (card)
  if VGFIX_FEN_OFF and VGFIX_FEN_OFF.call then return end   -- ablation switch (tests only)
  if not VGFIX_FENRIR then return end
  local n = LuaCardList.GetSize()
  if n == 0 then return end
  for i = 0, n - 1 do if LuaCardList.GetCurrentPosition(i) ~= ePosition_DropZone then return end end
  steep(n, function(i)
    local id = LuaCardList.GetCardId(i)
    return (BIG[id] or 0) * 10 + LuaCardList.GetGrade(i) * 5 + math.floor(LuaCardList.GetPower(i) / 1000)
  end, LuaCardList.SetWeight)
end

local function callback_pos()                                                               -- B (circle)
  if VGFIX_FEN_OFF and VGFIX_FEN_OFF.call then return end   -- ablation switch (tests only)
  if not VGFIX_FENRIR then return end
  local s, top = {}, 0
  for i = 0, PosList.GetSize() - 1 do
    local p, v = PosList.Get(i), 0
    if p == FRONT[1] or p == FRONT[2] then
      if PosCardList.GetSize(p) == 0 then v = 1000 elseif PosCardList.IsRest(p, 0) then v = 900 end
    end
    s[i] = v
    if v > top then top = v end
  end
  if top == 0 then return end
  for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, s[i] == top and 1000 or 0) end
end

local VG_LAST = {[25504] = true, [31746] = true, [25306] = true}                            -- Ishtar, Vanargandr, Pallas Athena
local function attack_order()                                                               -- C
  if VGFIX_FEN_OFF and VGFIX_FEN_OFF.atk then return end   -- ablation switch (tests only)
  if not VGFIX_FENRIR then return end
  local n, rear = LuaCardList.GetSize(), false
  for i = 0, n - 1 do if not LuaCardList.IsVanguard(i) and LuaCardList.GetWeight(i) > 0 then rear = true end end
  if not rear then return end
  local vg_last = VG_LAST[PosCardList.GetCardId(ePosition_VanguardCircle, 0)]
  for i = 0, n - 1 do
    if LuaCardList.IsVanguard(i) then
      if vg_last then LuaCardList.SetWeight(i, 0) end
    elseif LuaCardList.GetCardId(i) == WISEMAN and LuaCardList.GetWeight(i) > 0 then LuaCardList.SetWeight(i, 1000) end
  end
end

local function ride_pref()                                                                  -- D: which same-grade card to ride
  if VGFIX_FEN_OFF and VGFIX_FEN_OFF.ride then return end   -- ablation switch (tests only)
  local pref = VGFIX_RIDE_PREF
  if not (VGFIX_FENRIR and pref) then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    local w = LuaCardList.GetWeight(i)
    if w > 0 then LuaCardList.SetWeight(i, math.max(1, w + 100 * (pref[LuaCardList.GetCardId(i)] or 0))) end
  end
end

local function stand_target()                                                               -- E
  if not VGFIX_FENRIR or Ability.GetAbilityIndex() ~= 1 then return end
  local id = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
  if id ~= GELGJA and id ~= TAHRO then return end
  local n = LuaCardList.GetSize()
  if n < 2 then return end
  steep(n, function(i)
    if not LuaCardList.IsRest(i) then return 0 end
    local p = LuaCardList.GetCurrentPosition(i)
    if p == FRONT[1] or p == FRONT[2] then
      local power = LuaCardList.GetPower(i)
      return 2 + power / (1 + math.abs(power))
    end
    return 1
  end, LuaCardList.SetWeight)
end

local function wrap(name, fn, tag)
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_fenrir_" .. tag] then
    local w = function(...) local r = table.pack(cur(...)) pcall(fn) return table.unpack(r, 1, r.n) end
    _G["__vgfix_fenrir_" .. tag] = w
    _G[name] = w
  end
end
wrap("FightLuaUpdate_Cost", sb_pick, "cost")
wrap("FightLuaUpdate_AbilityCall_Card", callback_card, "callc")
wrap("FightLuaUpdate_AbilityCall_Position", callback_pos, "callp")
wrap("FightLuaUpdate_Attacker", attack_order, "atk")
wrap("FightLuaUpdate_Ride", ride_pref, "ride")
wrap("FightLuaUpdate_AbilityTarget", stand_target, "stand")
