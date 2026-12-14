-- Kanji's CPU deck (his recipe 745): the game's generic AI 0099 inside Tristen's rules wrapper with his
-- trained changes (measured in his rules simulator). Fan contribution by Tristen.
local LOGGING = {{LOGGING}}
local RETAIL = {{GAME_SCRIPT:logic:99}}

local log = LOGGING and io and io.open("vgdd2_ai_debug.log", "a")
local function w(...)
  if not log then return end
  local parts = {...}
  for i = 1, #parts do parts[i] = tostring(parts[i]) end
  log:write(table.concat(parts, " "), "\n")
  log:flush()
end
w("=== AI loaded", _VERSION)
local retail, err = load(RETAIL, "=fight_ai_0099", "b")
if not retail then w("LOAD ERROR", err) return end
local ok, e = xpcall(retail, debug and debug.traceback or tostring)
if not ok then w("MAIN ERROR", e) end
w("DeckCardTbl", DeckCardTbl and #DeckCardTbl, "ComPrioList", ComPrioList and #ComPrioList)

-- Revengers (Taiji Arakawa). Conditions read from the card text; ride order as the 3DS AI's Mordred decks (084): Mordred first, LB4 ride over it.
local RAGING, MORDRED, TARTU, BLASTER_DARK, BAAL, CLAUDAS = 14201, 13501, 14210, 13506, 13510, 14223
local function counter() return Fight.GetCounterNum() end
local function damage() return Fight.GetDamageNum() end
local function vg_grade() return PosCardList.GetGrade(ePosition_VanguardCircle, 0) end
local function own_rear() return GetNum_Unit_FromCircleList(RCircleList) end
local function free_rc() return GetNum_Empty_FromCircleList(RCircleList) end
local RULES = {
  -- retire three rear-guards, ride a Raging Form from hand: paying without one in hand throws the board away
  [RAGING] = {[0] = function() return own_rear() >= 3 and GetNum_CardIdFromPos(ePosition_Hand, RAGING) >= 1 end,
              -- CB1 for +3000: keep the last counter blast
              [1] = function() return counter() >= 2 end},
  [TARTU] = {[0] = function() return counter() >= 2 and free_rc() >= 1 end},  -- needs a circle for the unit it calls
  [BLASTER_DARK] = {[0] = function() return counter() >= 2 and GetNum_Unit_FromCircleList_R(FrontRCircleList) >= 1 end},  -- needs a target
  [BAAL] = {[0] = function() return counter() >= 4 end},  -- +1000 is a poor use of a counter blast
  [CLAUDAS] = {[1] = function() return counter() >= 3 and vg_grade() >= eGradeKind_3 end},  -- CB1, then Blaster Dark's CB2
}
-- Misaki Tokura's anime deck (Ride to Victory, decks/top_misaki_anime.txt). Rules from the card text and Lock On Victory's AI (notes/ai/lov_ai_rules_20261101.md).
local CEO, GODDESS, LIBRA, LOZENGE, KAGUYA, HARE = 15005, 16602, 15016, 15026, 16668, 15867
local CHOCOLAT, SUSANOO, SAYORI, WISEMAN, GEMINI, DARK_CAT = 15018, 16628, 16629, 15025, 15053, 14093
local function in_hand(id) return GetNum_CardIdFromPos(ePosition_Hand, id) end
local function g3_in_hand() return in_hand(CEO) + in_hand(GODDESS) end
RULES[LIBRA] = {[0] = function() return counter() >= 4 or (counter() >= 2 and damage() < 3) end}  -- CB2 for one card: keep two for Goddess's search at LB4
local BIRD, NIKE, ALARMER = 15267, 15055, 15266
local TRIGGERS = {[BIRD] = true, [NIKE] = true, [ALARMER] = true, [LOZENGE] = true}
local NEXT_GRADE = {[0] = {GEMINI, DARK_CAT, SAYORI, HARE, CHOCOLAT}, [1] = {WISEMAN, SUSANOO, LIBRA}, [2] = {CEO, GODDESS}}
local function ride_accident()     -- as check_ride_accident: no card of the next grade in hand
  local want = NEXT_GRADE[vg_grade()]
  if not want then return false end
  for _, id in ipairs(want) do
    if in_hand(id) > 0 then return false end
  end
  return true
end
RULES[BIRD] = {[0] = ride_accident}      -- ACT into soul to draw: only to find a ride (Lock On Victory deck 037)
RULES[KAGUYA] = {[1] = function() return false end}      -- the clan script gives this ACT no value: never
-- Chocolat is -6, not the clan's -3 scaled: its table weight is high, and in the 2026-11-02 fight -3 tied it with Dark Cat on the first ride.
local RIDE_OFFSET = {[SUSANOO] = -2, [SAYORI] = -2, [LIBRA] = -1, [HARE] = -1, [DARK_CAT] = -1, [CHOCOLAT] = -6}
local GUARD_OFFSET = {[BIRD] = -1, [LOZENGE] = -1, [KAGUYA] = -1, [WISEMAN] = 1}
-- Reverse Kai's normal deck = Lock On Victory's Kai deck "Link Joker 1" (decks/top_kai_reverse_chaos.txt, user 2026-11-03: "take his ai from" it).
-- Rides: Lock On Victory's Link Joker values / 1000 (clan/15 calc_ride_value); Kai's favourites Infinite Zero and Chaos Breaker (chara/018,
-- ride value x1.5) above Nebula Lord, Infinite Zero first (its deck script's +2000 vs Chaos Breaker's +1000); the AI table's base ride
-- weights are 23 / 25 / 24 for Infinite Zero / Chaos Breaker / Nebula Lord, so the offsets make 29 / 28 / 26. Guards: its Link Joker deck script (recipe/052) guards with the triggers first (+10000).
-- Not ported: Chaos Breaker's lock only while the opponent has 2 or fewer locked cards (no rival lock count in Dear Days 2's AI calls).
for id, v in pairs({[13601] = 6, [14837] = 3, [14205] = 2, [13606] = -2, [14845] = -2, [14214] = -3, [14268] = -2, [13611] = -2,
                    [14271] = 5}) do RIDE_OFFSET[id] = v end      -- Infinite Zero, Chaos Breaker, Nebula Lord, Radon, Colony Maker, Promethium, Lanthanum, Neon, Fenrir
for id, v in pairs({[13614] = 10, [14272] = 10, [13615] = 10, [13617] = 10}) do GUARD_OFFSET[id] = v end   -- Meteor Liger, Weiss Soldat, Nebula Captor, Stellar Garage
-- Matt's Greedon Masques (sets/fighters/matt/deck.txt), from the card text and his first fights' log (2026-11-02): Masques went into the soul as Boshokku's
-- cost, rear-guards attacked before the vanguard so Greedon had none standing for his restand, and searches scored every card 0, which takes nothing.
local GREEDON, MASQUES, HYDRAGRUM, CHEMDAH = 1902, 4903, 4635, 4621
local DEVILS = {1979, 1977, 1933, 2218, 4620, 4940, 4642}      -- "Desire Devil" cards of the deck
local function soul_devils()
  local n = 0
  for _, id in ipairs(DEVILS) do n = n + GetNum_CardIdFromPos(ePosition_Soul, id) end
  return n
end
-- Rules below follow Dear Days 1's own Greedon CPU (fight_ai_1000: IsUseGreedonSkill, CallList_Special, IsUseBooster_Special, Attacker_Special, AbilityCost_Special).
local function stand_rears() return GetNum_Stand_FromCircleList(RCircleList) end
local function restand_cost()
  local vg = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
  return vg == MASQUES and 3 or vg == GREEDON and 4 or nil
end
local function greedon_restand_ready()       -- Greedon also pays SB2; a Greedon in the soul stays for his seven damage
  local vg = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
  if vg == MASQUES then return soul_devils() >= 3 and stand_rears() >= 3 end
  if vg == GREEDON then
    return PosCardList.GetSize(ePosition_Soul) - math.min(GetNum_CardIdFromPos(ePosition_Soul, GREEDON), 1) >= 2 and stand_rears() >= 4
  end
  return false
end
local MATT_SEARCH = {[4620] = 30, [4940] = 28, [4642] = 26, [2218] = 24, [4635] = 20, [4903] = 18, [4621] = 16}
local function matt_target(source, id)
  if id == MASQUES and in_hand(MASQUES) == 0 then return 40 end
  if id == HYDRAGRUM then return in_hand(HYDRAGRUM) == 0 and 35 or 12 end
  return MATT_SEARCH[id] or 5
end
local MATT_SOURCES = {[MASQUES] = true, [HYDRAGRUM] = true, [CHEMDAH] = true, [1933] = true}
local MATT_RIDE = {[1979] = true, [1977] = true, [1933] = true, [GREEDON] = true, [MASQUES] = true}
local FUUJO, KENEN, CLEAN_SWEEP = 4620, 2218, 4321
local MATT_TRIGGERS = {[3168] = true, [1334] = true, [12236] = true, [12239] = true}
-- The list CallList_Special names: the common code then also puts these grade 2s behind a front unit, where it otherwise leaves them in hand.
local MATT_BODIES = {KENEN, CLEAN_SWEEP, FUUJO, CHEMDAH, 4940, 4642, 3168, 1334, 12236, 12239}
local function is_devil(id)
  for _, d in ipairs(DEVILS) do if d == id then return true end end
  return false
end
local function matt_vg() return MATT_RIDE[PosCardList.GetCardId(ePosition_VanguardCircle, 0)] end
RULES[GREEDON] = {[1] = greedon_restand_ready}
RULES[MASQUES] = {[3] = greedon_restand_ready}
RULES[KENEN] = {[0] = function() return GetNum_Empty_FromCircleList(RCircleList) > 0 end}      -- calls the top card: needs a free circle
RULES[FUUJO] = {[1] = function() return soul_devils() >= 4 end}      -- binds itself from the soul: keeps three devils for Masques
RULES[CHEMDAH] = {[0] = function()
  return in_hand(HYDRAGRUM) == 0 and (soul_devils() >= 4 or PosCardList.GetSize(ePosition_Soul) > soul_devils())      -- SB1 must not cost the third devil
end}
RULES[CLEAN_SWEEP] = {[0] = function() return not greedon_restand_ready() end}      -- may take his own rear-guards: not when they pay the restand
local function allowed(id, skill)
  local rule = RULES[id] and RULES[id][skill]
  if not rule then return true end
  local fine, answer = pcall(rule)
  if not fine then w("  RULE ERROR", id, skill, answer) return true end
  w("  rule", id, "skill", skill, "->", answer, "cb", counter(), "dmg", damage())
  return answer
end
local function gate(name)
  local original = _G[name]
  if type(original) ~= "function" then return end
  _G[name] = function(cardEnum, cardIdx, abilityIdx, ...)
    if not allowed(AbilityList.GetCardId(cardIdx), abilityIdx) then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return original(cardEnum, cardIdx, abilityIdx, ...)
  end
end
gate("AutoAbility_Special")
gate("StartupAbility_Special")
-- G assist: the game asks these (FightGAssistStep, requests 0x1b / 0x1c) when no next grade is in hand. Retail 0099 lacks them, so the CPU never assisted;
-- same bodies as retail 0097, on the helpers of lua/common/function_ride
if not FightLuaUpdate_GAssistPlaying and Common_IsGAssist then
  FightLuaUpdate_GAssistPlaying = function() Common_IsGAssist() end
  FightLuaUpdate_GAssistAppend = function() Common_GAssist_AppendHand() end
  FightLuaUpdate_GAssistRemove = function() Common_GAssist_RemoveCard() end
end
-- Stand trigger: retail 0099 (a standard AI, no stand triggers there) lacks it, so a vintage CPU on this AI waited forever after revealing one
-- (Misaki, user 2026-11-03). Same body as retail 0097, on lua/common/function_trigger's helper.
if not FightLuaUpdate_StandTrigger then      -- looked up when called: the common files may load after this chunk
  FightLuaUpdate_StandTrigger = function()
    if Common_StandTrigger then Common_StandTrigger() else w("  NO Common_StandTrigger") end
  end
end
local ride_original = RidePhase_Special
RidePhase_Special = function(targetEnum, targetIdx, ...)
  ride_original(targetEnum, targetIdx, ...)
  local id = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
  if id == MASQUES then            -- can only be ridden from a Greedon, so the game offers it only then; over itself it is a persona ride
    pcall(function() LuaCardList.SetWeight(targetIdx, PosCardList.GetCardId(ePosition_VanguardCircle, 0) == GREEDON and 40 or 33) end)
    return
  end
  if RIDE_OFFSET[id] then          -- Lock On Victory's clan ride values / 1000; a last resort stays rideable
    pcall(function() LuaCardList.SetWeight(targetIdx, math.max(1, LuaCardList.GetWeight(targetIdx) + RIDE_OFFSET[id])) end)
    return
  end
  if id ~= RAGING and id ~= MORDRED and id ~= CEO and id ~= GODDESS then return end
  local fine, weight = pcall(function()
    local vg = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
    if id == CEO or id == GODDESS then
      -- CEO first: +4000 and a soul charge every turn. Goddess over it from 3 damage: +2000 with CEO in soul, and her search at LB4.
      if vg_grade() < eGradeKind_3 then return id == CEO and 33 or 31 end
      return vg == CEO and id == GODDESS and damage() >= 3 and 33 or 0
    end
    if vg_grade() < eGradeKind_3 then return id == MORDRED and 33 or 31 end
    if vg == MORDRED and id == RAGING and damage() >= 4 then return 33 end
    return 0  -- already grade 3: Mordred's ride skill needs LB4, and a spare Raging Form is for its own skill
  end)
  if fine then
    LuaCardList.SetWeight(targetIdx, weight)
    w("  ride", id, "weight", weight, "dmg", damage())
  else
    w("  RIDE RULE ERROR", weight)
  end
end

-- The generic AI scores every card an ability offers to call as 0, and 0 means "call nothing": no forerunner, and a paid deck search calls no one.
local CALL_SOURCES = {[CLAUDAS] = true, [MORDRED] = true, [TARTU] = true, [LOZENGE] = true, [KAGUYA] = true}
local CALL_SCORE = {[BLASTER_DARK] = 30, [13505] = 25, [TARTU] = 20, [13511] = 15, [14221] = 12, [CLAUDAS] = 11, [BAAL] = 10,
                    [14249] = 5, [13514] = 5, [13515] = 5, [13517] = 5, [14211] = 1, [LOZENGE] = 11, [KAGUYA] = 11}
-- Reverse Kai (user 2026-11-03: forerunners not called, Colony Maker paid and called nothing): White Night Fenrir and Soh Koh call
-- themselves; Colony Maker's search calls Neon or Lanthanum, a trigger only if nothing else; Promethium (perfect guard) keeps score 0.
for _, id in ipairs({14271, 16697, 14845}) do CALL_SOURCES[id] = true end
for id, s in pairs({[14271] = 11, [16697] = 11, [13611] = 20, [14268] = 18, [13614] = 2, [14272] = 2, [13615] = 2, [13617] = 2}) do CALL_SCORE[id] = s end

-- Same weight-0 problem on searches and chosen cards: Goddess paid CB2 and took nothing (log, 2026-11-01). Perfect guard first if none is held, then a grade 3.
local SEARCH_SCORE = {[GODDESS] = 30, [SUSANOO] = 28, [CEO] = 24, [SAYORI] = 20, [WISEMAN] = 18, [LIBRA] = 17, [GEMINI] = 12, [DARK_CAT] = 11}
local function target_score(source, id)
  if source == HARE then    -- hand to soul: CEO under Goddess, or a spare grade 3; nothing else is worth a card
    if id == CEO and PosCardList.GetCardId(ePosition_VanguardCircle, 0) == GODDESS and GetNum_CardIdFromPos(ePosition_Soul, CEO) == 0 then return 30 end
    if (id == CEO or id == GODDESS) and in_hand(id) >= 2 then return 20 end
    return 0
  end
  if id == CHOCOLAT then return in_hand(CHOCOLAT) == 0 and 40 or damage() >= 4 and 29 or 12 end
  if id == GODDESS or id == CEO then
    if g3_in_hand() == 0 then return 35 end
    if vg_grade() >= eGradeKind_3 then return 8 end      -- already on grade 3 with a spare: a Susanoo or a guard does more
  end
  return SEARCH_SCORE[id] or 5
end
-- Harvey's Dungaree (decks/top_harvey_dungaree.txt, user 2026-11-05: "harveys ai needs work"): the abilities that choose one of the RIVAL's
-- rear-guards scored every choice 0, so the pick was arbitrary. Shiden / Raien (cannot intercept until end of turn): a front-row grade 2,
-- the units that intercept, strongest first; back row last (it cannot intercept anyway). Sealed Demon Dragon Dungaree's ACT and Dungaree
-- "Unlimited"'s attack AUTO retire a front-row rear-guard: the strongest, an interceptor a little ahead. Kai Reverse's Vermillion deck runs Raien too.
local RIVAL_TARGET = {[16006] = "no_intercept", [16038] = "no_intercept", [16407] = "retire", [14204] = "retire"}
local function rival_target_score(kind, idx)
  local pos = LuaCardList.GetCurrentPosition(idx)
  local power = math.min(LuaCardList.GetPower(idx) // 1000, 40)
  local g2 = LuaCardList.GetGrade(idx) == eGradeKind_2
  if not Util.IsFrontCircle(pos) then return 1 end
  if kind == "no_intercept" then return (g2 and 100 or 40) + power end
  return 50 + power + (g2 and 10 or 0)
end
RIVAL_TARGET[12410] = "retire"     -- Hao: Soaring Sun Presence, Forwd&Revertis retires an opponent's grade 2+ rear-guard
-- Hao's Shojodoji (sets/fighters/hao/deck_shojodoji.txt, user 2026-11-05: "hao's ai isnt playing the deck right"): his searches scored every
-- card 0 and took nothing, so the bind zone held only ride cards for Cloudwater Flitfoot to call. Sakura Romance / World-shaper (top five:
-- one Stealth unit to soul, the other bound / called), Ougijishi and Forktail (one Stealth card into soul), Izasaou (one into hand): the
-- engine pieces first. Tsukuyodachi pays itself back from soul and bind, Raidon Kunai guards from bind, Ougijishi and Unpreceden refill.
local HAO_SOURCES = {[4057] = true, [4054] = true, [6702] = true, [2819] = true, [4916] = true}
local HAO_PICK = {[13084] = 30, [13109] = 28, [6702] = 26, [4001] = 24, [4916] = 22, [6744] = 18, [2819] = 14, [13115] = 12, [12410] = 10, [6700] = 8}
local function hao_score(source, id)
  if source == 4916 and id == 6700 and in_hand(6700) == 0 then return 40 end      -- Izasaou: Cloudwater Flitfoot if none is held
  return HAO_PICK[id] or 2
end
-- Hao's turn as Shojodoji players run it (Bushiroad DZ-BT03 notes: persona ride, an Ougijishi in the front row, a 7-attack chain):
-- Cloudwater Flitfoot's ACT binds three Stealth cards from SOUL (they are what its attack AUTO calls later), the front rear-guards
-- attack, then the vanguard's AUTO puts two RESTED rear-guards into soul (Ougijishi going there in the battle phase gives the front row
-- +5000, Tsukuyodachi binds itself back, Unpreceden gets +10000 from two going there) and calls two fresh Stealth units from bind.
HAO_SOURCES[6744] = true            -- Kinran: a grade 2+ Stealth unit from drop to hand
local HAO_BIND = {[13084] = 30, [6702] = 28, [4001] = 26, [13109] = 24, [4054] = 20, [4057] = 20, [6744] = 18, [4916] = 16, [13115] = 14, [4059] = 5, [6700] = 3}
local HAO_ROW = {[6702] = 25, [13084] = 20, [13115] = 8}
local HAO_CALL = {[6702] = 30, [4001] = 28, [6744] = 22, [13109] = 20, [13115] = 18, [4054] = 15, [4057] = 14, [13084] = 12, [4916] = 10, [4059] = 2}
local function hao_cost(position, id)
  if position == ePosition_Soul then return HAO_BIND[id] or 10 end                -- ACT: bind three Stealth cards from soul
  if Util.IsRearguardCircle(position) then                                         -- AUTO: two rear-guards into soul, rested ones first
    local stand = PosCardList.IsStand(position, 0)
    return (stand and 10 or 60) + (HAO_ROW[id] or 0)
  end
end
local TARGET_SOURCES = {[GODDESS] = true, [HARE] = true}
local target_original = AbilityTarget_Special
AbilityTarget_Special = function(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  target_original(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  local fine, e3 = pcall(function()
    local source = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
    local id = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
    if MATT_SOURCES[source] and id and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, matt_target(source, id))
      w("  target from", source, "card", id)
    elseif source == 1035 and id == MASQUES and in_hand(MASQUES) == 1 and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, 1)      -- Recusal Hate Dragon's discard: not the only Masques
    elseif HAO_SOURCES[source] and id and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, hao_score(source, id))
      w("  Hao target from", source, "card", id, "score", hao_score(source, id))
    elseif RIVAL_TARGET[source] and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      local score = rival_target_score(RIVAL_TARGET[source], targetIdx)
      LuaCardList.SetWeight(targetIdx, score)
      w("  rival target from", source, "card", LuaCardList.GetCardId(targetIdx, 0), "score", score)
    elseif TARGET_SOURCES[source] and id and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, target_score(source, id))
      w("  target from", source, "card", id)
    end
  end)
  if not fine then w("  TARGET RULE ERROR", e3) end
end
local call_original = AbilityCallCard_Special
AbilityCallCard_Special = function(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  call_original(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  local fine, e2 = pcall(function()
    local source = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
    local score = CALL_SCORE[DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id]
    local hid = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
    if (source == 6700 or source == 4054) and hid and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, HAO_CALL[hid] or 6)       -- Hao: Cloudwater Flitfoot's bind-zone call, World-shaper's call
      w("  Hao call from", source, "target", hid, "score", HAO_CALL[hid] or 6)
    elseif CALL_SOURCES[source] and score and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      LuaCardList.SetWeight(targetIdx, score)
      w("  call from", source, "target", DeckCardTbl[targetEnum].id, "score", score)
    elseif not CALL_SOURCES[source] and LuaCardList.GetWeight(targetIdx) == 0 and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then
      -- Every other ability call scored 0 = "call nothing" (Harvey's Dan Dan forerunner, 2026-11-05; Alestiel's deck calls): a default
      -- by the AI table's own values. Perfect guards (guardPrio 0) stay in the deck, triggers (guardPrio 50+) only if nothing else.
      local c = DeckCardTbl[targetEnum]
      local default = 0
      if c and c.guardPrio and c.guardPrio > 0 then
        if c.grade == 0 then default = c.guardPrio >= 50 and 1 or 11
        else default = math.max(2, (c.prio or 0) // 3) end
      end
      if default > 0 then
        LuaCardList.SetWeight(targetIdx, default)
        w("  default call from", source, "target", c.id, "score", default)
      end
    end
  end)
  if not fine then w("  CALL RULE ERROR", e2) end
end

-- Top or bottom (think_top_or_bottom): a trigger stays on top. Option 0 = top: in the 2026-11-02 fight a card given weight 50 on option 0 was the next card drawn.
local select_original = AbilitySelect_Special
AbilitySelect_Special = function(cardEnum, abilityIdx, selectIdx, targetIdx, ...)
  select_original(cardEnum, abilityIdx, selectIdx, targetIdx, ...)
  local fine, e4 = pcall(function()
    local id = DeckCardTbl[cardEnum] and DeckCardTbl[cardEnum].id
    if id ~= CEO or abilityIdx ~= 1 then return end
    local top = PosCardList.GetCardId(ePosition_Deck, 0)
    if selectIdx == 0 then
      IndexList.SetWeight(targetIdx, TRIGGERS[top] and 100 or 1)
    elseif selectIdx == 1 then
      IndexList.SetWeight(targetIdx, 50)
    end
    w("  top or bottom", top, "option", selectIdx)
  end)
  if not fine then w("  SELECT RULE ERROR", e4) end
end
-- Guard: runs after the retail choice; assumes a higher weight guards first, as the retail table's trigger values do.
local guard_original = FightLuaUpdate_Guard
if guard_original then
  FightLuaUpdate_Guard = function(...)
    local result = table.pack(guard_original(...))
    pcall(function()
      for i = 0, LuaCardList.GetSize() - 1 do
        local offset = GUARD_OFFSET[LuaCardList.GetCardId(i, 0)]
        local weight = LuaCardList.GetWeight(i)
        if offset and weight > 1 then LuaCardList.SetWeight(i, math.max(1, weight + offset)) end
      end
    end)
    return table.unpack(result, 1, result.n)
  end
end

-- Calling: no calls under grade 3 (DD1's rule: the hand guards until then), the order Hydragrum first, triggers only as the fourth rear-guard when that pays a restand.
local main_select_original = MainPhaseUseCardSelect_Special
MainPhaseUseCardSelect_Special = function(targetEnum, targetIdx, ...)
  main_select_original(targetEnum, targetIdx, ...)
  local fine, e5 = pcall(function()
    if not matt_vg() then return end
    local id = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
    if vg_grade() < eGradeKind_3 then
      LuaCardList.SetWeight(targetIdx, 0)
    elseif id == HYDRAGRUM then
      LuaCardList.SetWeight(targetIdx, 50)
    elseif GetNum_Empty_FromCircleList(RCircleList) == 0 then
      LuaCardList.SetWeight(targetIdx, 0)
    elseif MATT_TRIGGERS[id] and own_rear() == 3 and (soul_devils() >= 3 or PosCardList.GetSize(ePosition_Soul) >= 2) then
      LuaCardList.SetWeight(targetIdx, 1)
    end
  end)
  if not fine then w("  MAIN RULE ERROR", e5) end
end
local call_list_original = CallList_Special
CallList_Special = function(...)
  local fine, cost = pcall(restand_cost)
  if fine and cost then return MATT_BODIES end
  return call_list_original(...)
end
-- Riding from the ride deck discards a card. Every card's table value is 0, and in the 2026-11-02 fights the game then took Masques (log, RideRemove): a higher weight goes first.
local RIDE_DISCARD = {[CLEAN_SWEEP] = 30, [FUUJO] = 26, [KENEN] = 24, [4642] = 22, [4940] = 20, [CHEMDAH] = 14, [HYDRAGRUM] = 5, [1035] = 3, [12201] = 2, [MASQUES] = 1}
local ride_cost_original = RideCost_Special
RideCost_Special = function(targetEnum, targetIdx, ...)
  ride_cost_original(targetEnum, targetIdx, ...)
  local fine, e7 = pcall(function()
    if not matt_vg() then return end
    local id = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
    LuaCardList.SetWeight(targetIdx, RIDE_DISCARD[id] or 8)      -- 8: the triggers
  end)
  if not fine then w("  RIDE COST RULE ERROR", e7) end
end
-- Retail gives a startup ability weight 1, so it waits behind every call. Hydragrum's ride from the drop and Masques' search come before calling.
local startup_gated = StartupAbility_Special
StartupAbility_Special = function(cardEnum, cardIdx, abilityIdx, ...)
  local result = startup_gated(cardEnum, cardIdx, abilityIdx, ...)
  local fine, e8 = pcall(function()
    local id = AbilityList.GetCardId(cardIdx)
    if id == HYDRAGRUM then
      local can = in_hand(MASQUES) >= 1
      AbilityList.SetWeightAbility(cardIdx, can and 60 or 0)
      result = can
      w("  Hydragrum from the drop", can)
    elseif id == MASQUES and result then
      AbilityList.SetWeightAbility(cardIdx, 40)
    end
  end)
  if not fine then w("  STARTUP RULE ERROR", e8) end
  return result
end
-- A booster rests, so it cannot pay: no boost when the stand rear-guards are exactly the restand's cost.
local booster_original = IsUseBooster_Special
IsUseBooster_Special = function(isUseBooster, boosterEnum, ...)
  local result = booster_original(isUseBooster, boosterEnum, ...)
  local fine, stop = pcall(function()
    return LuaCard.GetCurrentPosition(eLuaCard_TmpAttacker) == ePosition_VanguardCircle and greedon_restand_ready() and stand_rears() - 1 < restand_cost()
  end)
  if fine and stop then
    w("  no boost, stand", stand_rears())
    return false
  end
  return result
end
-- What pays: the restand takes units that retire at end of turn, then Fuujo (retires a rival rear-guard from the soul), the back row, then the weakest front unit;
-- the soul pays with other cards before devils, and Boshokku's hand cost feeds a devil to the soul.
local ability_cost_original = AbilityCost_Special
AbilityCost_Special = function(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  ability_cost_original(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  local fine, e6 = pcall(function()
    if LuaCard.GetCardId(eLuaCard_AbilityPlayer) == 6700 and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival then   -- Hao
      local hid = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
      local weight = hao_cost(LuaCardList.GetCurrentPosition(targetIdx), hid)
      if weight then LuaCardList.SetWeight(targetIdx, weight); w("  Hao cost", hid, "weight", weight) end
      return
    end
    if not matt_vg() or LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
    local source = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
    local id = DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
    local position = LuaCardList.GetCurrentPosition(targetIdx)
    local weight
    if position == ePosition_Soul then
      if id == GREEDON and PosCardList.GetCardId(ePosition_VanguardCircle, 0) == GREEDON then weight = 1
      elseif is_devil(id) then weight = soul_devils() > 3 and 5 or 2
      else weight = 20 end
    elseif position == ePosition_Hand then
      if source == 1933 then weight = id == MASQUES and 0 or is_devil(id) and 30 or MATT_TRIGGERS[id] and 1 or 10
      elseif source == HYDRAGRUM and id == MASQUES then weight = 100 end
    elseif (source == GREEDON or source == MASQUES) and Util.IsRearguardCircle(position) then
      if LuaCardList.IsAdditional(targetIdx, eAdditionalKind_AppendThatTurnEndAutoAbility) then weight = 120
      elseif id == FUUJO then weight = 110
      elseif Util.IsBackCircle(position) then weight = 100
      else weight = 90 - math.min(LuaCardList.GetPower(targetIdx) // 1000, 50) end
      if is_devil(id) then weight = weight + 2 end
    end
    if weight then LuaCardList.SetWeight(targetIdx, weight) end
  end)
  if not fine then w("  COST RULE ERROR", e6) end
end
-- Costs: a higher weight is paid first. Never Masques while there is no Masques on the vanguard circle and this is the only copy in hand.
local cost_original = FightLuaUpdate_Cost
if cost_original then
  FightLuaUpdate_Cost = function(...)
    local result = table.pack(cost_original(...))
    pcall(function()
      if PosCardList.GetCardId(ePosition_VanguardCircle, 0) == MASQUES and in_hand(MASQUES) >= 2 then return end
      if LuaCard.GetCardId(eLuaCard_AbilityPlayer) == HYDRAGRUM then return end      -- its cost reveals Masques and rides it
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetCardId(i, 0) == MASQUES and in_hand(MASQUES) >= 1 then
          LuaCardList.SetWeight(i, 0)
          w("  cost keeps Masques")
        end
      end
    end)
    return table.unpack(result, 1, result.n)
  end
end
-- Attack order: the highest weight attacks first. Greedon and Masques restand at the end of their own battle by putting STAND rear-guards into the soul.
local attacker_original = FightLuaUpdate_Attacker
if attacker_original then
  FightLuaUpdate_Attacker = function(...)
    local result = table.pack(attacker_original(...))
    pcall(function()
      local vg = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
      -- Harvey: Dungaree "Unlimited" retires a front-row rear-guard when it attacks (LB4, CB2), so it goes before the rear-guards
      -- (Dungaree guide, urgametips: attacking with a rear-guard first cost the retire)
      local unlimited = vg == 14204 and damage() >= 4 and counter() >= 2
      if not greedon_restand_ready() and not unlimited then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetCardId(i, 0) == vg then
          LuaCardList.SetWeight(i, 100)
          w("  vanguard attacks first", vg, "stand", stand_rears(), "devils", soul_devils())
        end
      end
    end)
    return table.unpack(result, 1, result.n)
  end
end

local function cards()
  if not LuaCardList then return "no LuaCardList" end
  local got, size = pcall(LuaCardList.GetSize)
  if not got then return "GetSize failed: " .. tostring(size) end
  local out = {"size " .. tostring(size)}
  for i = 0, size do
    local a, id = pcall(LuaCardList.GetCardId, i, 0)
    local b, weight = pcall(LuaCardList.GetWeight, i)
    out[#out + 1] = i .. ":" .. tostring(a and id or "?") .. "/" .. tostring(b and weight or "?")
  end
  return table.concat(out, " ")
end
if log then
  local names = {}
  for name, f in pairs(_G) do
    if type(name) == "string" and name:find("^FightLuaUpdate_") and type(f) == "function" then names[name] = f end
  end
  for name, f in pairs(names) do
    _G[name] = function(...)
      w("call", name)
      local result = table.pack(xpcall(f, debug and debug.traceback or tostring, ...))
      if result[1] then
        w("  ok", cards())
        return table.unpack(result, 2, result.n)
      end
      w("  ERROR", name, result[2])
      w("  cards", cards())
    end
  end
end

-- CPU AI training (Modding Stuff/notes/ai/ai_training_20261107.md, tools/vgsim/ai_patches)
if Fight.GetRuleKind() == eRuleKind_Vintage then
do local __vgfix_patch = function()
-- Guard budget at 4 and 5 damage (variant of guard_budget.lua: at 4 damage one more hit is allowed, so the cards left
-- must stop all but one of the attacks still standing, the cheapest ones).
-- Found by the look-ahead coach (2026-11-07): at 5 damage the CPU guards a vanguard attack against two triggers
-- (e.g. 19000 vs 11000 guarded to 31000) and then has no shield for the rear-guard attacks still to come, and loses to
-- a 12000 attack it could have stopped. After the game's own Guard answer, this takes guardians back out of that answer
-- (never adds any) when the cards left in the list could not stop the attacks that are still standing: it keeps the
-- smallest part of the answer that stops this attack with one trigger to spare (vanguard attacks), else without.
local function shield_of(i)
  if LuaCardList.IsSentinel(i) then return 1000000 end
  return LuaCardList.GetShield(i)
end

local function covers(idx, needs)
  -- can the cards idx stop every attack in needs? A perfect guard stops one attack and costs a discard (another card
  -- of idx: a spare perfect guard first, else the smallest shield); shields cover the rest in steps of 5000.
  local sent, shields = 0, {}
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then sent = sent + 1 else shields[#shields + 1] = LuaCardList.GetShield(i) end
  end
  table.sort(shields)
  local left = {}
  for _, n in ipairs(needs) do left[#left + 1] = n end
  table.sort(left, function(a, b) return a > b end)
  for u = math.min(sent, #left), 0, -1 do
    if 2 * u <= #idx then
      local discards = math.max(0, u - (sent - u))
      local sum = 0
      for k = discards + 1, #shields do sum = sum + shields[k] end
      local want = 0
      for k = u + 1, #left do want = want + math.ceil(left[k] / 5000) * 5000 end
      if sum >= want then return true end
    end
  end
  return false
end

local function smallest_reaching(idx, target)
  -- the fewest / smallest cards of idx whose shields reach target (nil when they cannot)
  if target <= 0 then return {} end
  local one
  for _, i in ipairs(idx) do
    local s = shield_of(i)
    if s >= target and not LuaCardList.IsSentinel(i) and (one == nil or s < shield_of(one)) then one = i end
  end
  if one then return {one} end
  local sorted = {}
  for _, i in ipairs(idx) do if not LuaCardList.IsSentinel(i) then sorted[#sorted + 1] = i end end
  table.sort(sorted, function(a, b) return shield_of(a) > shield_of(b) end)
  local out, sum = {}, 0
  for _, i in ipairs(sorted) do
    out[#out + 1] = i
    sum = sum + shield_of(i)
    if sum >= target then return out end
  end
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then return {i} end
  end
  return nil
end

function __vgfix_guard_budget()
  local allowed = Fight.GetLoseDamageNum() - 1 - Fight.GetDamageNum()       -- hits that do not lose: 0 at 5 damage
  if allowed > 1 then return end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return end
  local n = LuaCardList.GetSize()
  local chosen, rest = {}, {}
  for i = 0, n - 1 do
    if LuaCardList.GetCurrentPosition(i) == ePosition_GenerationZone then return end   -- standard G guards: untested
    if LuaCardList.GetCardId(i) ~= -1 and LuaCardList.GetCardId(i) ~= 4294967295 then
      if LuaCardList.GetWeight(i) > 0 then chosen[#chosen + 1] = i else rest[#rest + 1] = i end
    end
  end
  if #chosen == 0 then return end
  local atk = LuaCard.GetPower(eLuaCard_Attacker)
  local def = LuaCard.GetPower(eLuaCard_Target)          -- with the guardians already placed (exe 0x1401173e0)
  local gc = 0
  for i = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    gc = gc + PosCardList.GetShield(ePosition_GuardianCircle, i)
  end
  local vg = def - gc
  local apos = LuaCard.GetCurrentPosition(eLuaCard_Attacker)
  local later = {}
  for _, pos in ipairs({ePosition_VanguardCircle, ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}) do
    if pos ~= apos and RPosCardList.GetSize(pos) > 0 and RPosCardList.IsStand(pos, 0) then
      local p = RPosCardList.GetPower(pos, 0)
      local back = Util.GetPositionToBackCircle(pos)
      if back ~= 0 and RPosCardList.GetSize(back) > 0 and RPosCardList.IsStand(back, 0)
          and RPosCardList.IsSkill(back, 0, eSkillKind_Boost) then
        p = p + RPosCardList.GetPower(back, 0)
      end
      if p >= vg then later[#later + 1] = p - vg + 1 end
    end
  end
  table.sort(later)
  while #later > 0 and allowed > 0 do                 -- the most expensive attacks are the ones let through
    table.remove(later)
    allowed = allowed - 1
  end
  if #later == 0 or covers(rest, later) then return end
  local need = atk - def + 1
  local levels = {need}
  if LuaCard.IsVanguard(eLuaCard_Attacker) then levels = {need + 5000, need} end
  for _, target in ipairs(levels) do
    local keep = smallest_reaching(chosen, target)
    if keep then
      local kept = {}
      for _, i in ipairs(keep) do kept[i] = true end
      local left = {}
      for _, i in ipairs(rest) do left[#left + 1] = i end
      for _, i in ipairs(chosen) do if not kept[i] then left[#left + 1] = i end end
      if covers(left, later) then
        for _, i in ipairs(chosen) do
          if not kept[i] then LuaCardList.SetWeight(i, 0) end
        end
        return
      end
    end
  end
end

if FightLuaUpdate_Guard and FightLuaUpdate_Guard ~= __vgfix_guard_wrapper then
  local orig = FightLuaUpdate_Guard
  __vgfix_guard_wrapper = function(...)
    orig(...)
    pcall(__vgfix_guard_budget)
  end
  FightLuaUpdate_Guard = __vgfix_guard_wrapper
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Card table rows for the vintage NPC deck kanji_amon (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
function __vgsim_deckfix()
local T, C, U = DeckCardTbl, ComPrioList, UniquePrioList
if type(T) ~= 'table' or type(C) ~= 'table' then return end
if type(U) ~= 'table' then U = nil end
local keep = {}
for i = 1, #T do local d = T[i]; if d and not d.af then keep[#keep + 1] = {d, C[i], U and U[i]} end end
for k in pairs(T) do T[k] = nil end; for k in pairs(C) do C[k] = nil end
if U then for k in pairs(U) do U[k] = nil end end
local last = table.remove(keep)
local at, ulen = {}, 1
for i = 1, #keep do at[keep[i][1].id] = true; local u = keep[i][3]; if type(u) == 'table' and #u > ulen then ulen = #u end end
local function put(e) local n = #T + 1; T[n], C[n] = e[1], e[2]; if U then U[n] = e[3] end end
for i = 1, #keep do put(keep[i]) end
local function add(d, c)
  if at[d.id] then return end
  at[d.id] = true; d.af = true
  local r = {}; for j = 1, ulen do r[j] = 0 end
  put({d, c, r})
end
add({id=14217, no="BT12/017", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14217"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=14236, no="BT12/036", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14236"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=14237, no="BT12/037", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14237"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=14276, no="BT12/076", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14276"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=14279, no="BT12/079", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14279"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=14280, no="BT12/080", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14280"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=14283, no="BT12/083", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14283"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=15401, no="BT03/002", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15401"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=15446, no="BT03/047", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15446"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15876, no="BT05/077", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15876"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16290, no="BT07/091", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16290"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=16291, no="BT07/092", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16291"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=32080, no="PR/0164", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card32080"}, {33, 1, 11, 0, 1, 1, 1, 11})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Stop guarding once the attack is already stopped (vintage; found by the look-ahead coach 2026-11-10 on Misaki 173,
-- Reverse Kai 290, Harvey 293): the game calls Guard again after each guardian, and at 4-5 damage the CPU kept adding a
-- perfect guard or another shield to an attack that could not hit (or that its guardians already stopped), then had no hand for the next turn.
-- When the defender's power (guardians included, exe 0x1401173e0) beats the attacker's with one drive trigger still to
-- come (vanguard attacker: one trigger, 5000), the answer is cleared: no more guardians.
function __vgfix_guard_enough()
  local margin = 0
  if LuaCard.IsVanguard(eLuaCard_Attacker) then margin = 5000 end    -- one drive trigger to spare (the look-ahead's choice)
  if LuaCard.GetPower(eLuaCard_Target) <= LuaCard.GetPower(eLuaCard_Attacker) + margin then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 then LuaCardList.SetWeight(i, 0) end
  end
end

if FightLuaUpdate_Guard and FightLuaUpdate_Guard ~= __vgfix_guard_enough_wrapper then
  local orig = FightLuaUpdate_Guard
  __vgfix_guard_enough_wrapper = function(...)
    orig(...)
    pcall(__vgfix_guard_enough)
  end
  FightLuaUpdate_Guard = __vgfix_guard_enough_wrapper
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- GoldenKnight (Tristen 297): ride like its player. Gurguit (VGFIX_RIDE_FIRST) is the grade 3 to ride (its GB2 skill, Scarface
-- Lion and Henrinus need a Gurguit vanguard); with a grade 3 vanguard, only Gurguit over a non-Gurguit one, and only with 5+
-- cards in hand (a re-ride spends a card the Stride cost and the guard need).
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_gk_ride then
  __vgfix_gk_ride = function(...)
    cur(...)
    pcall(function()
      local first = VGFIX_RIDE_FIRST or {}
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      local vg_first = first[PosCardList.GetCardId(ePosition_VanguardCircle, 0)]
      local hand = PosCardList.GetSize(ePosition_Hand)
      for i = 0, LuaCardList.GetSize() - 1 do
        local is_first = first[LuaCardList.GetCardId(i)]
        if vg >= 3 then
          if LuaCardList.GetGrade(i) >= 3 and not (is_first and not vg_first and hand >= 5) then LuaCardList.SetWeight(i, 0) end
        elseif vg == 2 and is_first and LuaCardList.GetWeight(i) > 0 then
          LuaCardList.SetWeight(i, LuaCardList.GetWeight(i) + 1000)
        end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_gk_ride
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- A perfect guard already stops the attack: no more guardians on top of it (2026-11-23 GoldenKnight play test: a sentinel
-- plus four more cards on one 31000 attack; guard_enough5 compares powers, which a "cannot be hit" does not change). Also, in
-- one answer, a chosen sentinel goes alone.
local function fix()
  for j = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    if PosCardList.IsSentinel(ePosition_GuardianCircle, j) then
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
      return
    end
  end
  local pg
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.IsSentinel(i) then pg = i break end
  end
  if pg then
    for i = 0, LuaCardList.GetSize() - 1 do if i ~= pg then LuaCardList.SetWeight(i, 0) end end
    Command.SetSelectNum(1)
  end
end
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_gk_guard_pg then
  __vgfix_gk_guard_pg = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_gk_guard_pg
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Ride the next grade (2026-11-24, coach: Leon 721 rides Light Signals Penguin Soldier at grade 2 time x11, Harvey 293
-- rides a grade 1 (Wyvern Guard Guld / Stormy) as the grade 2 ride x8). With a vanguard below grade 3 and a unit of the
-- next grade among the ride choices, only next-grade units keep a weight (+1000 on top of the AI's own); lower or same
-- grade choices go to 0. Grade 3 vanguards are left to the AI (no_reride3 handles them). No position check: vintage ride
-- choices are hand cards, and the game's Ride list position is not proven to read ePosition_Hand.
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __vgfix_ride_grade then
  __vgfix_ride_grade = function(...)
    cur(...)
    pcall(function()
      local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      if vg >= 3 then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) == vg + 1 then any = true break end
      end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetGrade(i) == vg + 1 then
          LuaCardList.SetWeight(i, math.max(0, LuaCardList.GetWeight(i)) + 1000)
        else
          LuaCardList.SetWeight(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_Ride = __vgfix_ride_grade
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Stand trigger: stand a RESTED front unit (2026-11-24, coach on Leon 720: "trigger effect to FL (standing), better FR
-- (rested)" x5). Standing a unit that has not attacked yet wastes the trigger. Rule: if a rested front-row unit (FL / FR,
-- or the vanguard) is in the list, the one with the most power gets 1000 and the rest 0; rear-guards before the vanguard.
-- No rested unit = the AI decides.
-- 2026-12-04 crash fix (Matt Kouen 6728, output/crash_20261204_0858): the game runs this file again in the SAME Lua state on
-- every think, and AI 0099 never redefines this hook, so the old `cur = FightLuaUpdate_StandTrigger` wrapped the last think's
-- wrapper: one more layer per think (52-233 deep in the log). Now the hook as it was on the first run is wrapped, once per state.
-- The game's own Common_StandTrigger throws on some lists (function_trigger.lua:736, SetWeight nil): pcall, and if nothing ends
-- up weighted every entry gets 1, so the game always gets an answer.
-- shortcut: assumes the AI's game chunk does not define FightLuaUpdate_StandTrigger itself (true for every base-0099 AI);
-- one that does would keep its first-run copy.
__vgfix_stand_base = __vgfix_stand_base or FightLuaUpdate_StandTrigger
local cur = __vgfix_stand_base
if type(cur) == "function" then
  __vgfix_stand_rested = function(...)
    pcall(cur, ...)
    pcall(function()
      local best, best_s
      for i = 0, LuaCardList.GetSize() - 1 do
        local pos = LuaCardList.GetCurrentPosition(i)
        local front = pos == ePosition_RearguardCircle_LF or pos == ePosition_RearguardCircle_RF
        if (front or pos == ePosition_VanguardCircle) and not LuaCardList.IsStand(i) then
          local s = (front and 1000000 or 0) + LuaCardList.GetPower(i)
          if best == nil or s > best_s then best, best_s = i, s end
        end
      end
      if best == nil then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == best and 1000 or 0) end
    end)
    pcall(function()
      local n, sum = LuaCardList.GetSize(), 0
      for i = 0, n - 1 do sum = sum + math.max(0, LuaCardList.GetWeight(i)) end
      if sum == 0 then for i = 0, n - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_StandTrigger = __vgfix_stand_rested
end

end __vgfix_patch() end
do local __vgfix_patch = function()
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

end __vgfix_patch() end
do local __vgfix_patch = function()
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

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Never kill yourself with your own skill (2026-12-03 watch pass, Hao's Blau x2: "P1 calls Stoic Hani ... pays CB 1 ... Vollmond
-- Blaukluger into the damage zone (damage 6) / P1 loses"). Stoic Hani (Nova Grappler) and Reliable Strategic Commander (Aqua Force,
-- Leon) say "you MAY pay CB1: put the top card of your deck into your damage zone" - the CB engine at 2-4 damage, a loss at 5.
-- Rule: at damage >= lose - 1 those AUTO abilities are never used (same weights as ability_rules' "no").
local SELF = {[16672] = true, [16491] = true}   -- BT09/073 Stoic Hani, BT08/092 Reliable Strategic Commander (author ids)
local function at5() return Fight.GetDamageNum() >= Fight.GetLoseDamageNum() - 1 end

local sp = AutoAbility_Special
if type(sp) == "function" and sp ~= __vgfix_selfkill_sp then
  __vgfix_selfkill_sp = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, hit = pcall(function() return at5() and SELF[AbilityList.GetCardId(cardIdx)] end)
    if ok and hit then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return sp(cardEnum, cardIdx, abilityIdx, ...)
  end
  AutoAbility_Special = __vgfix_selfkill_sp
end

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_selfkill then
  __vgfix_selfkill = function(...)
    cur(...)
    pcall(function()
      if not at5() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if SELF[AbilityList.GetCardId(i)] then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_selfkill
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- "Choose up to N of your units" with nothing chosen (2026-12-03 watch pass + scan of 300 fights: "Flame of Victory pays this into
-- soul ... power +3000 -> nothing", Fenrir's Ishtar paid SB3 + a G zone card for nothing 13 times in 20 fights, Anger-boil's
-- Wave-2nd stand stood nobody, Seagull / Nibikatabira paid SB / CB for nothing, Bigbelly's free call + draw called nothing). The
-- generic AI weights nothing there, and the game picks nothing on an all-zero "up to" list (exe 0x1401395d0, vgsim exe_card_pick).
-- Only the abilities below (card id -> mode; every one of them is a free gain for the chosen unit), only our own, only when nothing
-- is weighted. Modes: field "power" = units that can still attack (front, standing; the vanguard counts) by power, then standing
-- boosters; "stand" = rested front rear-guards first, then as power. A list from the hand = a call: a spare attacker (a 2nd+ grade 3
-- first, then grade 2 / 1), never sentinels, heals or triggers (guard cards), the last grade 3 only when nothing else.
local UP = {
  [22525] = "power", [23001] = "power",                 -- Flame of Victory, Sunrise Ray Radiant Sword Gurguit (GoldenKnight)
  [25504] = "stand", [31500] = "power",                 -- Goddess of Investigation Ishtar, Great Angel Doom Brace (Fenrir)
  [22056] = "power",                                     -- Battle Sister, Muffin
  [26007] = "power",                                     -- Amazing Professor, Bigbelly (its call from hand)
  [24756] = "power",                                     -- Dragonic Vanquisher "VBUSTER"
  [24105] = "power",                                     -- Knight of Heavenly Decree, Altmile (brave +4000 / call from hand)
  [22234] = "power", [22220] = "power",                 -- Stealth Dragon Kegareshinmyo / Nibikatabira
  [21103] = "stand", [21131] = "power", [22955] = "power",   -- Anger-boil Dragon, Dispatch Mission Seagull, Commander Thavas
  [21102] = "stand",   -- Tetra-boil Dragon: holds the Wave-2nd "stand up to two" Anger-boil GIVES it (the holder asks, not the giver)
}

local function front(i)
  local p = LuaCardList.GetCurrentPosition(i)
  return p == ePosition_RearguardCircle_LF or p == ePosition_RearguardCircle_RF
end

local function fix()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local mode = UP[LuaCard.GetCardId(eLuaCard_AbilityPlayer)]
  local n = LuaCardList.GetSize()
  if not mode or n == 0 then return end
  local hand, g3s = 0, 0
  for i = 0, n - 1 do
    if LuaCardList.GetWeight(i) > 0 or LuaCardList.GetSide(i) == eSide_Rival then return end
    if LuaCardList.GetCurrentPosition(i) == ePosition_Hand then hand = hand + 1 end
    if LuaCardList.GetGrade(i) >= 3 then g3s = g3s + 1 end
  end
  if hand > 0 and hand < n then return end                -- mixed lists: not one of ours
  local sc = {}
  for i = 0, n - 1 do
    local s, pw, g = 0, LuaCardList.GetPower(i), LuaCardList.GetGrade(i)
    if hand > 0 then                                       -- a call from the hand
      if LuaCardList.IsSentinel(i) or LuaCardList.GetTriggerKind(i) ~= 0 then s = 0
      elseif g >= 3 then s = g3s >= 2 and 3000 + math.floor(pw / 100) or 100
      else s = 1000 + g * 200 + math.floor(pw / 100) end
    else
      if mode == "stand" and front(i) and not LuaCardList.IsStand(i) then s = 5000 + math.floor(pw / 100)
      elseif (front(i) or LuaCardList.IsVanguard(i)) and LuaCardList.IsStand(i) then s = 3000 + math.floor(pw / 100) + (LuaCardList.IsVanguard(i) and 1 or 0)
      elseif LuaCardList.IsStand(i) and LuaCardList.IsSkill(i, eSkillKind_Boost) then s = 500 + math.floor(pw / 100) end
    end
    if s > 0 then sc[#sc + 1] = {i = i, s = s} end
  end
  table.sort(sc, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(sc) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_upto_" .. name] then
    local w = function(...) pcall(cur, ...) pcall(fix) end     -- pcall: a game error must not skip our pick (2026-12-04)
    _G["__vgfix_upto_" .. name] = w
    _G[name] = w
  end
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Keep the perfect guard and the G guardian for the vanguard (2026-12-03 watch pass: Hao's decks spent a G guardian / perfect guard
-- on a lone rear-guard attack in about 8 of 16 fights - "18000 vs 56000" on a FL attack at 3 damage - then the vanguard attack hit
-- with only plain cards left; Matt's Kouen spent Aermo on a rear-guard after taking the vanguard's hit). A rear-guard has no drive
-- check: a player takes it or blocks it with plain shield, and saves the sentinel / G guardian for the attack that can crit.
-- Rule: when a RIVAL REAR-GUARD attacks and its hit does not lose the fight, sentinels get no guard weight and G guardians (G zone
-- AUTOs from gguard.lua) are not called. List after gguard / guard_enough5 / gk_guard_pg.
local function rg_not_lethal()
  if not (LuaCard.IsExist(eLuaCard_Attacker) and LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival) then return false end
  if LuaCard.IsVanguard(eLuaCard_Attacker) then return false end
  local after = Fight.GetDamageNum() + math.max(1, LuaCard.GetCritical(eLuaCard_Attacker))
  return not LuaCard.IsVanguard(eLuaCard_Target) or after < Fight.GetLoseDamageNum()
end

local g = FightLuaUpdate_Guard
if type(g) == "function" and g ~= __vgfix_save_pg then
  __vgfix_save_pg = function(...)
    g(...)
    pcall(function()
      if not rg_not_lethal() then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.IsSentinel(i) then LuaCardList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_Guard = __vgfix_save_pg
end

local a = FightLuaUpdate_AutoAbility
if type(a) == "function" and a ~= __vgfix_save_pg_auto then
  __vgfix_save_pg_auto = function(...)
    a(...)
    pcall(function()
      if not rg_not_lethal() then return end
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCurrentPosition(i) == ePosition_GenerationZone then AbilityList.SetWeight(i, 0) end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_save_pg_auto
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Perfect guard protects the attacked unit (2026-12-04, the user in game: "when they use their new pgs they're not selecting
-- anything to defend so they take the damage"; replay 20261204-165938, Big Belly 6724 T12: Revision Scientist, Delibelly's
-- "choose one of your units, it cannot be hit" weighted the attacked vanguard Talented Rhinos 12 and the back-row booster
-- Mikesaburo 17 (x2), so the game drew the booster twice and the vanguard took the hit).
-- Rule: OUR ability choosing among OUR units on the field during the RIVAL's turn, with the attacked unit in the list -> the
-- attacked unit 1000, the rest 0. A list without it (G guardian "choose one of your rear-guards" while the vanguard is attacked)
-- is left to the AI. List last in the stack (after pick_fix / upto_pick).
local FIELD = {[ePosition_VanguardCircle] = true, [ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_LB] = true,
               [ePosition_RearguardCircle_RF] = true, [ePosition_RearguardCircle_RB] = true,
               [ePosition_RearguardCircle_CB] = true, [ePosition_GuardianCircle] = true}

local function fix()
  if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival or Fight.GetTurnSide() ~= eSide_Rival then return end
  if not LuaCard.IsExist(eLuaCard_Target) or LuaCard.GetSide(eLuaCard_Target) == eSide_Rival then return end
  local vg = LuaCard.IsVanguard(eLuaCard_Target)
  local tpos = not vg and LuaCard.GetCurrentPosition(eLuaCard_Target)
  local n, hit = LuaCardList.GetSize(), nil
  if n < 2 then return end
  for i = 0, n - 1 do
    local p = LuaCardList.GetCurrentPosition(i)
    if LuaCardList.GetSide(i) == eSide_Rival or not FIELD[p] then return end
    if hit == nil and (vg and p == ePosition_VanguardCircle or not vg and p == tpos) then hit = i end
  end
  if hit == nil then return end
  for i = 0, n - 1 do LuaCardList.SetWeight(i, i == hit and 1000 or 0) end
end

local cur = FightLuaUpdate_AbilityTarget
if type(cur) == "function" and cur ~= __vgfix_pg_target then
  __vgfix_pg_target = function(...) pcall(cur, ...) pcall(fix) end
  FightLuaUpdate_AbilityTarget = __vgfix_pg_target
end

end __vgfix_patch() end
do local __vgfix_patch = function()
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
  if need <= 0 then return end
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
if type(cur) == "function" and cur ~= __vgfix_guard_fit then
  __vgfix_guard_fit = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Guard = __vgfix_guard_fit
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Boost the vanguard (standard + vintage: the same rule; it reads only the board and the hand).
-- Found by the look-ahead coach (2026-11-07): the CPU keeps its grade 0 / 1 units in hand as shields and ends its main
-- phase with the circle behind its vanguard empty, so the vanguard attacks without a boost (e.g. Phantom Blaster
-- Overlord with 8 cards in hand). When the CPU is about to end its main phase (SelectMainPhase answers Move with no
-- move planned and no card weighted) and that circle is empty, it calls one booster there instead: a Boost unit of the
-- vanguard's grade or lower, not a perfect guard, only with 5+ cards in hand; grade 1 before grade 0, then the smallest
-- shield. Call_Card / Call_Position then answer that card and that circle.
local function pick_booster()
  if PosCardList.GetSize(ePosition_RearguardCircle_CB) > 0 then return nil end
  if PosCardList.GetSize(ePosition_Hand) < 5 then return nil end
  local vg_grade = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local best, best_score
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand
        and LuaCardList.IsSkill(i, eSkillKind_Boost) and not LuaCardList.IsSentinel(i)
        and LuaCardList.GetGrade(i) <= vg_grade then
      local score = LuaCardList.GetGrade(i) * 100000 - LuaCardList.GetShield(i) + LuaCardList.GetPower(i) / 10
      if best == nil or score > best_score then best, best_score = id, score end
    end
  end
  return best
end

if not rawget(Command, "__vgfix_type") then          -- remember the type the CPU chose (once per Lua state)
  local set = Command.SelectMainPhaseType
  rawset(Command, "__vgfix_type", true)
  Command.SelectMainPhaseType = function(t, ...)
    __vgfix_main_type = t
    return set(t, ...)
  end
end

local function wrap(name, after)
  local cur = _G[name]
  if cur and cur ~= _G["__vgfix_wrap_" .. name] then
    local w = function(...)
      cur(...)
      local ok, err = pcall(after)
    end
    _G["__vgfix_wrap_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __vgfix_call_bc = nil
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end          -- a real Move is planned
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
  end
  local id = pick_booster()
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCardId(i) == id then LuaCardList.SetWeight(i, 100) break end
  end
  __vgfix_call_bc = id
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_call_bc then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_call_bc
    LuaCardList.SetWeight(i, hit and 100 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_call_bc then return end
  for i = 0, PosList.GetSize() - 1 do
    PosList.SetWeight(i, PosList.Get(i) == ePosition_RearguardCircle_CB and 100 or 0)
  end
  __vgfix_call_bc = nil
end)

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Kanji 4, vintage CPU Fight deck "AMON" (recipe 745, own AI 6745; Dark Irregulars: Astaroth Legion with Amon, soul charge).
-- Rules from output/vintage_npc_20261213/briefs/kanji_amon.md (guides + videos; no replay of this deck). Ability indexes from
-- the vgsim db. List after the S0 stack, before ability_rules. Credit: Tristen.
local ASTAROTH, AMON, DEAL, DRAW, PG, RON, PHU = 32080, 15401, 14279, 14276, 14236, 14237, 14280
local VLAD, FC, SHIRLEY, DKNIGHT, DQUEEN = 14217, 14283, 15876, 16291, 15446
local RCS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
             ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}

local function vg_id() return PosCardList.GetCardId(ePosition_VanguardCircle, 0) end
local function deck_low() return PosCardList.GetSize(ePosition_Deck) <= 10 end   -- P8: no optional soul charge
local function opp_rgs()
  local n = 0
  for _, p in ipairs(RCS) do n = n + RPosCardList.GetSize(p) end
  return n
end
local function amons_seen()                     -- Amons outside the deck (the Legion searches the mate from the deck)
  local n = 0
  for _, z in ipairs({ePosition_Hand, ePosition_Drop, ePosition_Soul, ePosition_Damage, ePosition_VanguardCircle}) do
    for j = 0, PosCardList.GetSize(z) - 1 do if PosCardList.GetCardId(z, j) == AMON then n = n + 1 end end
  end
  return n
end

-- Amon #1 cost (the unit put into the soul): triggers first, then a Hell's Deal / Draw (its SC2 already resolved), Fate
-- Collector, Phu; never Ron, Psycho Grave or the back-centre booster.
local COST = {[SHIRLEY] = 10000, [DKNIGHT] = 10000, [DQUEEN] = 10000, [DEAL] = 1000, [DRAW] = 1000, [FC] = 100, [PHU] = 10}
local function cost_ok()
  for _, p in ipairs(RCS) do
    if p ~= ePosition_RearguardCircle_CB and PosCardList.GetSize(p) > 0 and COST[PosCardList.GetCardId(p, 0)] then return true end
  end
  return false
end
-- P4: at most once a turn. Legion (Astaroth on VC, Amon the mate): until Astaroth #2 (1/turn SC3) fired this turn (vgsim never
-- offers the mate's ACT, 0 of 18 offers on a Legioned Astaroth, 2026-12-13; kept for the game). Amon alone: only vs exactly 1
-- rear-guard with CB >= 2. shortcut: the brief allows 1-2 there, but the Lua state is fresh per decision, so "== 1" is what
-- keeps it once a turn; widen with a turn flag if one turns up.
local function amon_ok()
  if not cost_ok() then return false end
  local cb, vg, n = Fight.GetCounterNum(), vg_id(), opp_rgs()
  if vg == ASTAROTH then return cb >= 1 and n >= 1 and not PosCardList.IsUseTurnOnce(ePosition_VanguardCircle, 0, 2) end
  return cb >= 2 and n == 1
end
local function act_ban(id, idx)
  if id == AMON and idx == 1 then return not amon_ok() end
  if id == SHIRLEY and idx == 0 then return deck_low() end
  return false
end
local sa = StartupAbility_Special
if type(sa) == "function" and sa ~= __kanji_sa then
  __kanji_sa = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, ban = pcall(function() return act_ban(AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and ban then AbilityList.SetWeightAbility(cardIdx, 0) return false end
    return sa(cardEnum, cardIdx, abilityIdx, ...)
  end
  StartupAbility_Special = __kanji_sa
end
-- The exe's ACT draw gives the FIRST entry w + 1 rolls (lua_ai.exe_ability_pick): zero the banned one, scale the rest x1000.
local st = FightLuaUpdate_StartupAbility
if type(st) == "function" and st ~= __kanji_st then
  __kanji_st = function(...)
    st(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if act_ban(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)) then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        elseif AbilityList.GetWeight(i) > 0 then
          AbilityList.SetWeight(i, AbilityList.GetWeight(i) * 1000)
        end
      end
    end)
  end
  FightLuaUpdate_StartupAbility = __kanji_st
end

-- Rides (steep: the game draws by weight). G1 Phu > Hell's Deal, never Vlad Specula (the only perfect guard) with another G1;
-- G2 Ron > Psycho Grave > Hell's Draw; G3 Astaroth first; over an Amon vanguard, Astaroth while an Amon is still in the deck.
local RIDE_RANK = {
  [1] = {[PHU] = 100000, [DEAL] = 1000, [VLAD] = 1},
  [2] = {[RON] = 100000, [PG] = 1000, [DRAW] = 10},
  [3] = {[ASTAROTH] = 100000, [AMON] = 1},
}
local cur = FightLuaUpdate_Ride
if type(cur) == "function" and cur ~= __kanji_ride then
  __kanji_ride = function(...)
    cur(...)
    pcall(function()
      local g = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
      local rank = RIDE_RANK[g + 1]
      if g == 3 then
        if vg_id() ~= AMON or amons_seen() >= 3 then return end
        rank = {[ASTAROTH] = 100000}
      end
      if not rank then return end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do if rank[LuaCardList.GetCardId(i)] then any = true end end
      if not any then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, rank[LuaCardList.GetCardId(i)] or 0) end
    end)
  end
  FightLuaUpdate_Ride = __kanji_ride
end

-- "You may" answers (AUTO weights and the "pay this cost?" window). true = pay, false = decline, nil = the AI's own answer.
--   Hell's Deal / Draw #0 (SC2), Dark Queen #0 (SC1): stop at deck <= 10.
--   Psycho Grave #0 (CB1: SC1 +5000): keep CB1 for Amon #1 on an Amon / Astaroth vanguard; stop at deck <= 10.
local function answer(id, idx)
  if (id == DEAL or id == DRAW or id == DQUEEN) and idx == 0 and deck_low() then return false end
  if id == PG and idx == 0 then
    if deck_low() then return false end
    local vg = vg_id()
    if (vg == AMON or vg == ASTAROTH) and Fight.GetCounterNum() < 2 then return false end
  end
  return nil
end
local auto = FightLuaUpdate_AutoAbility
if type(auto) == "function" and auto ~= __kanji_auto then
  __kanji_auto = function(...)
    auto(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if answer(AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)) == false then
          AbilityList.SetWeight(i, 0); AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __kanji_auto
end
local sw = FightLuaUpdate_SelectWindow
if type(sw) == "function" and sw ~= __kanji_sw then
  __kanji_sw = function(...)
    sw(...)
    pcall(function()
      if LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
      local a = answer(LuaCard.GetCardId(eLuaCard_AbilityPlayer), Ability.GetAbilityIndex())
      if a ~= nil then Command.SetIndex(a and 0 or 1) end
    end)
  end
  FightLuaUpdate_SelectWindow = __kanji_sw
end

-- Amon #1 cost pick (COST above; the back-centre booster last).
local cost = FightLuaUpdate_Cost
if cost == nil or cost ~= __kanji_cost then
  __kanji_cost = function(...)
    if type(cost) == "function" then cost(...) end
    pcall(function()
      if not (LuaCard.GetCardId(eLuaCard_AbilityPlayer) == AMON and Ability.GetAbilityIndex() == 1
              and LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival) then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local w = COST[LuaCardList.GetCardId(i)] or 1
        if LuaCardList.GetCurrentPosition(i) == ePosition_RearguardCircle_CB then w = 1 end
        LuaCardList.SetWeight(i, w)
      end
    end)
  end
  FightLuaUpdate_Cost = __kanji_cost
end

-- P7 board. With 4+ cards in hand, a main phase that would end with an empty circle and a callable unit calls instead (probe: 2.4
-- such main phases per fight); a forced call with no pick of the AI's own takes a unit that fits an empty circle. A G3 the AI would
-- call behind is dropped when it has another pick, or swapped for a non-trigger G0-G2 unit; with only triggers left it still goes
-- behind (board 2026-12-13: 22 of 31 such picks; a trigger swap cut it to 16 but lost 14 of 858 in the lists). Lists 2026-12-13
-- (kanji_v* in bench_vnpc_kanji): filling at any hand size cost ~40 of 858 (v8 631 -> v13 673 with the hand gate); calling a
-- G2 / G3 over a front unit cost ~10 (620 -> 631).
local function empties()
  local f, b = false, false
  for _, p in ipairs(RCS) do
    if PosCardList.GetSize(p) == 0 then if FRONT[p] then f = true else b = true end end
  end
  return f, b
end
local function fits(grade, trig, sent, f, b)
  if trig ~= 0 or sent or grade > PosCardList.GetGrade(ePosition_VanguardCircle, 0) then return false end
  if grade == 3 then return f end
  return f or b
end
local function fill_wanted()
  if PosCardList.GetGrade(ePosition_VanguardCircle, 0) < 1 then return false end
  local f, b = empties()
  if not (f or b) then return false end
  for j = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if PosCardList.GetCardKind(ePosition_Hand, j) == eCardKind_Unit and fits(PosCardList.GetGrade(ePosition_Hand, j),
        PosCardList.GetTriggerKind(ePosition_Hand, j), PosCardList.IsSentinel(ePosition_Hand, j), f, b) then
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
if type(smp) == "function" and smp ~= __kanji_smp then
  __kanji_smp = function(...)
    __vgfix_main_type = nil
    smp(...)
    pcall(function()
      if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
      if PosCardList.GetSize(ePosition_Hand) >= 4 and fill_wanted() then Command.SelectMainPhaseType(eMainPhaseSelect_Call) end
    end)
  end
  FightLuaUpdate_SelectMainPhase = __kanji_smp
end
local ccard = FightLuaUpdate_Call_Card
if type(ccard) == "function" and ccard ~= __kanji_ccard then
  __kanji_ccard = function(...)
    ccard(...)
    pcall(function()
      local f, b = empties()
      local function behind_only(g) return not f and b and g == 3 end
      local any = false
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.GetWeight(i) > 0 and not behind_only(LuaCardList.GetGrade(i)) then any = true end
      end
      if any then                                             -- the AI's own pick, minus a G3 that could only go behind
        for i = 0, LuaCardList.GetSize() - 1 do if behind_only(LuaCardList.GetGrade(i)) then LuaCardList.SetWeight(i, 0) end end
        return
      end
      local g3 = false                                        -- the AI's only pick is a G3 for the back row: a G0-G2 unit instead
      for i = 0, LuaCardList.GetSize() - 1 do if LuaCardList.GetWeight(i) > 0 then g3 = true end end
      if g3 then
        local alt = false
        for i = 0, LuaCardList.GetSize() - 1 do
          local ok = LuaCardList.GetGrade(i) < 3 and fits(LuaCardList.GetGrade(i), LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
          if ok then alt = true end
        end
        if alt then
          for i = 0, LuaCardList.GetSize() - 1 do
            local g = LuaCardList.GetGrade(i)
            local ok = g < 3 and fits(g, LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
            LuaCardList.SetWeight(i, ok and 10 ^ (2 - math.min(g, 2)) or 0)
          end
        end
        return
      end
      if PosCardList.GetSize(ePosition_Hand) < 4 then return end
      if not (f or b) then return end
      local hit = false
      for i = 0, LuaCardList.GetSize() - 1 do
        local g = LuaCardList.GetGrade(i)
        local ok = fits(g, LuaCardList.GetTriggerKind(i), LuaCardList.IsSentinel(i), f, b)
        if ok then hit = true end
        LuaCardList.SetWeight(i, ok and (g >= 2 and f and 1000 or 10 ^ (2 - math.min(g, 2))) or 0)
      end
      if not hit then for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_Call_Card = __kanji_ccard
end
local cpos = FightLuaUpdate_Call_Position
if type(cpos) == "function" and cpos ~= __kanji_cpos then
  __kanji_cpos = function(...)
    cpos(...)
    pcall(function()
      local g = LuaCard.GetGrade(eLuaCard_TmpCallCard)
      if g < 3 then return end
      local want = {}
      for i = 0, PosList.GetSize() - 1 do
        local p = PosList.Get(i)
        if FRONT[p] and PosCardList.GetSize(p) == 0 then want[i] = 100000 end   -- only an empty front circle: never call over a unit
      end
      if next(want) == nil then return end
      for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, want[i] or 0) end
    end)
  end
  FightLuaUpdate_Call_Position = __kanji_cpos
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Per-card ability rules (by card id, so other decks on the same AI file are untouched; a rule that errors falls back
-- to the game's own answer). The table VGFIX_RULES comes from the patch before this one (a deck's rule file):
--   yes    = {[card id] = {[ability index] = true}}  AUTO abilities with a cost / "you may": always use when offered
--   no     = {[card id] = {[ability index] = true}}  AUTO abilities: never
--   act_no = {[card id] = {[ability index] = true}}  ACT abilities: never (the main phase picks something else)
--   act_yes = {[card id] = {[ability index] = true}} ACT abilities: when the CPU would end its main phase and one is
--             offered, it plays that ACT (once per offer; costs and 1/Turn limits still apply)
-- Same mechanism as the AI 0099 rules (tools/mod_pipeline/ai_debug.py: allowed / gate).
local R = VGFIX_RULES or {}
local function has(t, id, idx) return t and t[id] and t[id][idx] end

local function gate(name, list)
  local cur = _G[name]
  if type(cur) ~= "function" or cur == _G["__vgfix_gate_" .. name] then return end
  local g = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, banned = pcall(function() return has(list, AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and banned then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return cur(cardEnum, cardIdx, abilityIdx, ...)
  end
  _G["__vgfix_gate_" .. name] = g
  _G[name] = g
end
gate("AutoAbility_Special", R.no)
gate("StartupAbility_Special", R.act_no)

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_auto_wrapper then
  __vgfix_auto_wrapper = function(...)
    cur(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
        if has(R.yes, id, idx) then
          AbilityList.SetWeight(i, 100)
          AbilityList.SetWeightAbility(i, 1)
        elseif has(R.no, id, idx) then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_auto_wrapper
end

-- act_yes: the main phase is about to end (SelectMainPhase answers Move with nothing weighted and no move planned)
if R.act_yes and next(R.act_yes) then
  if not rawget(Command, "__vgfix_type") then
    local set = Command.SelectMainPhaseType
    rawset(Command, "__vgfix_type", true)
    Command.SelectMainPhaseType = function(t, ...)
      __vgfix_main_type = t
      return set(t, ...)
    end
  end
  local smp = FightLuaUpdate_SelectMainPhase
  if type(smp) == "function" and smp ~= __vgfix_actyes_smp then
    __vgfix_actyes_smp = function(...)
      __vgfix_main_type = nil
      smp(...)
      __vgfix_act_pick = nil
      pcall(function()
        if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
        if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end
        for i = 0, LuaCardList.GetSize() - 1 do
          if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
        end
        for i = 0, AbilityList.GetSize() - 1 do
          local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
          if has(R.act_yes, id, idx) then
            __vgfix_act_pick = {id, idx}
            Command.SelectMainPhaseType(eMainPhaseSelect_Startup)
            return
          end
        end
      end)
    end
    FightLuaUpdate_SelectMainPhase = __vgfix_actyes_smp
  end
  local sa = FightLuaUpdate_StartupAbility
  if type(sa) == "function" and sa ~= __vgfix_actyes_sa then
    __vgfix_actyes_sa = function(...)
      sa(...)
      pcall(function()
        if not __vgfix_act_pick then return end
        local done = false
        for i = 0, AbilityList.GetSize() - 1 do
          local hit = not done and AbilityList.GetCardId(i) == __vgfix_act_pick[1]
            and AbilityList.GetAbilityIdx(i) == __vgfix_act_pick[2]
          AbilityList.SetWeight(i, hit and 100 or 0)
          AbilityList.SetWeightAbility(i, hit and 1 or 0)
          if hit then done = true end
        end
        __vgfix_act_pick = nil
      end)
    end
    FightLuaUpdate_StartupAbility = __vgfix_actyes_sa
  end
end


end __vgfix_patch() end
else
do local __vgfix_patch = function()
-- Guard budget at 4 and 5 damage (variant of guard_budget.lua: at 4 damage one more hit is allowed, so the cards left
-- must stop all but one of the attacks still standing, the cheapest ones).
-- Found by the look-ahead coach (2026-11-07): at 5 damage the CPU guards a vanguard attack against two triggers
-- (e.g. 19000 vs 11000 guarded to 31000) and then has no shield for the rear-guard attacks still to come, and loses to
-- a 12000 attack it could have stopped. After the game's own Guard answer, this takes guardians back out of that answer
-- (never adds any) when the cards left in the list could not stop the attacks that are still standing: it keeps the
-- smallest part of the answer that stops this attack with one trigger to spare (vanguard attacks), else without.
local function shield_of(i)
  if LuaCardList.IsSentinel(i) then return 1000000 end
  return LuaCardList.GetShield(i)
end

local function covers(idx, needs)
  -- can the cards idx stop every attack in needs? A perfect guard stops one attack and costs a discard (another card
  -- of idx: a spare perfect guard first, else the smallest shield); shields cover the rest in steps of 5000.
  local sent, shields = 0, {}
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then sent = sent + 1 else shields[#shields + 1] = LuaCardList.GetShield(i) end
  end
  table.sort(shields)
  local left = {}
  for _, n in ipairs(needs) do left[#left + 1] = n end
  table.sort(left, function(a, b) return a > b end)
  for u = math.min(sent, #left), 0, -1 do
    if 2 * u <= #idx then
      local discards = math.max(0, u - (sent - u))
      local sum = 0
      for k = discards + 1, #shields do sum = sum + shields[k] end
      local want = 0
      for k = u + 1, #left do want = want + math.ceil(left[k] / 5000) * 5000 end
      if sum >= want then return true end
    end
  end
  return false
end

local function smallest_reaching(idx, target)
  -- the fewest / smallest cards of idx whose shields reach target (nil when they cannot)
  if target <= 0 then return {} end
  local one
  for _, i in ipairs(idx) do
    local s = shield_of(i)
    if s >= target and not LuaCardList.IsSentinel(i) and (one == nil or s < shield_of(one)) then one = i end
  end
  if one then return {one} end
  local sorted = {}
  for _, i in ipairs(idx) do if not LuaCardList.IsSentinel(i) then sorted[#sorted + 1] = i end end
  table.sort(sorted, function(a, b) return shield_of(a) > shield_of(b) end)
  local out, sum = {}, 0
  for _, i in ipairs(sorted) do
    out[#out + 1] = i
    sum = sum + shield_of(i)
    if sum >= target then return out end
  end
  for _, i in ipairs(idx) do
    if LuaCardList.IsSentinel(i) then return {i} end
  end
  return nil
end

function __vgfix_guard_budget()
  local allowed = Fight.GetLoseDamageNum() - 1 - Fight.GetDamageNum()       -- hits that do not lose: 0 at 5 damage
  if allowed > 1 then return end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return end
  local n = LuaCardList.GetSize()
  local chosen, rest = {}, {}
  for i = 0, n - 1 do
    if LuaCardList.GetCurrentPosition(i) == ePosition_GenerationZone then return end   -- standard G guards: untested
    if LuaCardList.GetCardId(i) ~= -1 and LuaCardList.GetCardId(i) ~= 4294967295 then
      if LuaCardList.GetWeight(i) > 0 then chosen[#chosen + 1] = i else rest[#rest + 1] = i end
    end
  end
  if #chosen == 0 then return end
  local atk = LuaCard.GetPower(eLuaCard_Attacker)
  local def = LuaCard.GetPower(eLuaCard_Target)          -- with the guardians already placed (exe 0x1401173e0)
  local gc = 0
  for i = 0, PosCardList.GetSize(ePosition_GuardianCircle) - 1 do
    gc = gc + PosCardList.GetShield(ePosition_GuardianCircle, i)
  end
  local vg = def - gc
  local apos = LuaCard.GetCurrentPosition(eLuaCard_Attacker)
  local later = {}
  for _, pos in ipairs({ePosition_VanguardCircle, ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF}) do
    if pos ~= apos and RPosCardList.GetSize(pos) > 0 and RPosCardList.IsStand(pos, 0) then
      local p = RPosCardList.GetPower(pos, 0)
      local back = Util.GetPositionToBackCircle(pos)
      if back ~= 0 and RPosCardList.GetSize(back) > 0 and RPosCardList.IsStand(back, 0)
          and RPosCardList.IsSkill(back, 0, eSkillKind_Boost) then
        p = p + RPosCardList.GetPower(back, 0)
      end
      if p >= vg then later[#later + 1] = p - vg + 1 end
    end
  end
  table.sort(later)
  while #later > 0 and allowed > 0 do                 -- the most expensive attacks are the ones let through
    table.remove(later)
    allowed = allowed - 1
  end
  if #later == 0 or covers(rest, later) then return end
  local need = atk - def + 1
  local levels = {need}
  if LuaCard.IsVanguard(eLuaCard_Attacker) then levels = {need + 5000, need} end
  for _, target in ipairs(levels) do
    local keep = smallest_reaching(chosen, target)
    if keep then
      local kept = {}
      for _, i in ipairs(keep) do kept[i] = true end
      local left = {}
      for _, i in ipairs(rest) do left[#left + 1] = i end
      for _, i in ipairs(chosen) do if not kept[i] then left[#left + 1] = i end end
      if covers(left, later) then
        for _, i in ipairs(chosen) do
          if not kept[i] then LuaCardList.SetWeight(i, 0) end
        end
        return
      end
    end
  end
end

if FightLuaUpdate_Guard and FightLuaUpdate_Guard ~= __vgfix_guard_wrapper then
  local orig = FightLuaUpdate_Guard
  __vgfix_guard_wrapper = function(...)
    orig(...)
    pcall(__vgfix_guard_budget)
  end
  FightLuaUpdate_Guard = __vgfix_guard_wrapper
end

end __vgfix_patch() end
end
