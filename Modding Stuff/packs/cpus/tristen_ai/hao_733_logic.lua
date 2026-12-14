-- Hao's CPU deck (his recipe 733): the game's generic AI 0099 inside Tristen's rules wrapper with his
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
VGFIX_PICK = {[14854] = {[0] = "foe"}, [16618] = {[0] = "foe"}}
-- Picks for abilities whose choice the generic AI scores all 0 ("choose nothing"): the CPU paid or triggered the ability
-- and then took nothing. Found by scanning every vintage CPU deck (notes/ai_training_20261107.md). VGFIX_PICK comes from
-- the patch before this one: {[card id] = {[ability index] = how}}. Only the CPU's own abilities, only when nothing is
-- weighted. how:
--   "self"  = the card itself (forerunner calls)            "best"  = the highest grade offered (searches)
-- 2026-12-11 (coach survey, all 16 vintage CPU decks: these skills drew a RANDOM unit, e.g. Gelgja stood a standing unit):
--   "stand" = stand / stand + power: a rested front rear-guard (one that attacked), then a rested back one, then a front
--             unit still to attack                         "power" = a front unit still to attack, a rear-guard first
--   "spare" = power + retired at end of turn: the cheapest front rear-guard still to attack
--   "foe"   = an opponent's rear-guard to retire / bind: the highest grade, front row first
--   "drop"  = the rear-guard with the most same-name cards in the drop zone (Tagwoot's soul refill + shield)
--   "high"  = the highest power rear-guard (Sankalpa's +power, draw at 20000)
local P = VGFIX_PICK or {}
local FRONT = {[ePosition_RearguardCircle_LF] = true, [ePosition_RearguardCircle_RF] = true}

local function drop_count(id)
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_DropZone) - 1 do
    if PosCardList.GetCardId(ePosition_DropZone, j) == id then c = c + 1 end
  end
  return c
end

local function score(how, i)
  local p, g, pw = LuaCardList.GetCurrentPosition(i), LuaCardList.GetGrade(i), LuaCardList.GetPower(i)
  local front, vc, rest = FRONT[p], p == ePosition_VanguardCircle, LuaCardList.IsRest(i)
  if how == "stand" then
    if rest then return (front and 3000 or 2000) + pw / 1000 end
    return (front or vc) and 1000 + pw / 1000 or 1
  elseif how == "power" then
    if rest then return 1 end
    return front and 300 or (vc and 200 or 50)
  elseif how == "spare" then
    if rest or vc then return 1 end
    return (front and 300 or 100) - g * 10
  elseif how == "foe" then
    return g * 100 + (front and 50 or 0) + pw / 1000
  elseif how == "drop" then
    return drop_count(LuaCardList.GetCardId(i)) * 100 + g
  elseif how == "high" then
    return pw
  end
  return 0
end

local function fix()
  local src = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
  local how = P[src] and P[src][Ability.GetAbilityIndex()]
  if not how or LuaCard.GetSide(eLuaCard_AbilityPlayer) == eSide_Rival then return end
  local best, best_grade, order = nil, nil, {}
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if id ~= 4294967295 and id ~= -1 then
      if LuaCardList.GetWeight(i) > 0 then return end
      if how == "self" and id == src and best == nil then best = i end
      if how == "best" and (best == nil or LuaCardList.GetGrade(i) > best_grade) then
        best, best_grade = i, LuaCardList.GetGrade(i)
      end
      if how ~= "self" and how ~= "best" then order[#order + 1] = {i = i, s = score(how, i)} end
    end
  end
  if best then LuaCardList.SetWeight(best, 100) return end
  -- the game draws by weight: steep 1000 / 100 / 10 / 1 by rank
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

for _, name in ipairs({"FightLuaUpdate_AbilityTarget", "FightLuaUpdate_AbilityCall_Card"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_pick_" .. name] then
    local w = function(...)
      cur(...)
      pcall(fix)
    end
    _G["__vgfix_pick_" .. name] = w
    _G[name] = w
  end
end

end __vgfix_patch() end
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
-- Card table rows for the RP CPU deck h_luard (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=13509, no="TD10/009", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card13509"}, {10, 11, 15, 0, 1, 1, 1, 15})
add({id=15623, no="BT04/024", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15623"}, {25, 23, 21, 0, 1, 1, 1, 21})
add({id=15645, no="BT04/046", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15645"}, {14, 10, 16, 0, 1, 1, 1, 16})
add({id=15647, no="BT04/048", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15647"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15650, no="BT04/051", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15650"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=15863, no="BT05/064", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15863"}, {13, 9, 17, 0, 1, 1, 1, 17})
add({id=22385, no="G-BT06/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22385"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22590, no="G-FC03/049", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22590"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22833, no="G-BT09/013", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22833"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22834, no="G-BT09/014", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22834"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=22849, no="G-BT09/029", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22849"}, {11, 12, 14, 0, 1, 1, 1, 14})
add({id=24751, no="G-BT12/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24751"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24780, no="G-BT12/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24780"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25101, no="G-BT10/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25101"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25304, no="G-FC04/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25304"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25328, no="G-FC04/028", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25328"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26402, no="G-BT14/002", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26402"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26407, no="G-BT14/007", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26407"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26408, no="G-BT14/008", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26408"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=26417, no="G-BT14/017", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26417"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=26432, no="G-BT14/032", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26432"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26433, no="G-BT14/033", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26433"}, {24, 25, 22, 0, 1, 1, 1, 22})
add({id=26434, no="G-BT14/034", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26434"}, {9, 8, 17, 0, 1, 1, 1, 17})
add({id=26460, no="G-BT14/060", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26460"}, {12, 13, 13, 0, 1, 1, 1, 13})
add({id=26462, no="G-BT14/062", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26462"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=31451, no="G-LD01/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31451"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31584, no="G-BT03/054", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31584"}, {0, 0, 3, 0, 1, 1, 1, 3})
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
-- Hao 60, vintage G CPU deck "Luard" = Dragfall, Luard (Shadow Paladin, Ritual; WGP2018 Fighters Climax Tokyo 3rd, official
-- list; 4 Darkside Trumpeter -> Grim Reaper stand-ins, the V-series crit print is not in our pool). Read by stride.lua /
-- gguard.lua / gk_ride.lua / ability_rules.lua / pick_fix.lua / luard_engine.lua. Ids as installed.
-- v2 2026-12-02 from research_luard_play.md: Ritual = grade 1s in the drop (Slaptail not counted under Dragfall);
-- 1st Stride Dragabyss, 2nd Dragabyss (GB3) or Dragstrider at Ritual 7 vs 4+ damage; Ultima only on a lethal turn (3+ face-up,
-- 2 CB, opponent at 4+); PB "Diablo" finisher only; Irgahn GB8; Stride EVERY legal turn (Dragfall's Ritual X cost is free at 4+).
local SLAPTAIL = 26417
local function g1_drop()
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_DropZone) - 1 do
    if PosCardList.GetGrade(ePosition_DropZone, j) == 1 and PosCardList.GetCardId(ePosition_DropZone, j) ~= SLAPTAIL then c = c + 1 end
  end
  return c
end
function VGFIX_STRIDE_SCORE(id)
  local cb, gb, rear = Fight.GetCounterNum(), Fight.GetGbreakNum(), Fight.GetRearguardNum()
  local odmg, r = RFight.GetDamageNum(), g1_drop()
  local hand = PosCardList.GetSize(ePosition_Hand)
  if id == 26402 then return (gb >= 3 and cb >= 2 and odmg >= 4) and 100 or 1 end              -- Ultima
  if id == 25304 then return gb >= 8 and 95 or 1 end                                            -- Irgahn Vert
  if id == 24751 then return (gb >= 2 and r >= 7 and odmg >= 4 and rear >= 2 and hand >= 2) and 98 or 15 end   -- Dragstrider
  if id == 26407 then return gb <= 1 and 95 or (r >= 8 and 90 or 75) end                       -- Dragabyss (GB3: +10000 per 4)
  if id == 31451 then return (gb >= 2 and cb >= 1 and rear >= 3 and odmg >= 4) and 85 or 5 end  -- PB "Diablo": finisher only
  if id == 25101 then return (gb >= 1 and cb >= 1 and r >= 5) and 60 or 20 end                  -- Ogma (Ritual 5)
  return 50
end
VGFIX_STRIDE_FIRST = {[26407] = true}
VGFIX_STRIDE_KEEP = {[22834] = true, [15650] = true}                                           -- Esras (PG), Abyss Healer
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[26408] = true}                                                             -- Dragfall, Luard
VGFIX_RITUAL = true                                                                             -- pick_fix.lua: drop grade 1s first
VGFIX_LUARD = true                                                                              -- luard_engine.lua
-- ability gates (ability_rules.lua; row = ability index): Dragfall's on-Stride CB1 call, Vicreau / Owl CC, Dagda: always;
-- Javelin (our print discards a Dragfall for a card the deck lacks) and Blaster Dark's CB2: never; Dragabyss ACT: play it
VGFIX_RULES = {yes = {[26408] = {[1] = true}, [26462] = {[1] = true}, [22849] = {[1] = true}, [26433] = {[0] = true}},
               no = {[15645] = {[1] = true}, [15623] = {[1] = true}},
               act_no = {[15645] = {[1] = true}},
               act_yes = {[26407] = {[1] = true}}}
-- retire costs (retire_pick.lua, research R12 / R14 / R19): Arsur first (counts as 2), Vicreau / Owl (CC1 when a ritual cost retires
-- them), Cursed Eye Raven, vanilla grade 1s; never Slaptail / Dagda / Fuamnach / Daellad while others are there
VGFIX_RETIRE_PREF = {[22385] = 40, [26462] = 35, [22849] = 33, [31584] = 30, [15645] = 20, [15863] = 20, [13509] = 20}
VGFIX_RETIRE_KEEP = {[26417] = true, [26433] = true, [26460] = true, [26434] = true}

end __vgfix_patch() end
do local __vgfix_patch = function()
-- CPU Stride (user 2026-11-23: "learn how to stride"; schedule B3). The game asks FightLuaUpdate_Stride in the Stride step
-- (request 41, LuaCardList = the face-down G units; LUA_API.md section 2). Our vintage AIs (retail 0099) have no such
-- function: every weight stays 0 and, the choice being "up to", the CPU never strode. Retail 0098 / 1700-1702 / 1800 answer
-- through Common_RidePhase + StrideStep_Special (always stride, the deck's own G unit first); the 3DS G game's Gurguit AI
-- (output/rom_research/vgg_ai_decompiled/060.txt) pays the cost with what counts as grade 3:
-- 10 x (grade + 2 if "grade +2 while paying for Stride") + 1 for a printed grade 3, lower power first (its sub_398).
-- The deck file gives the choice: VGFIX_STRIDE_SCORE(card id) -> number (the board decides), else VGFIX_STRIDE[id], else 50.
-- The game DRAWS cards by weight (0x1401395d0), so a 90 vs 80 score is a coin flip (2026-11-23 play test: Mithril Ezel most,
-- the finisher once in four fights): the best gets 1000, the rest 1. Costs the same way: 1000 / 100 / 10 / 1 by rank.
-- VGFIX_STRIDE_KEEP = {[card id] = true}: never paid for the cost while another payment is left.
local function steep(score)
  local n = LuaCardList.GetSize()
  local order = {}
  for i = 0, n - 1 do order[#order + 1] = {i = i, s = score(i)} end
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

local function stride_pick()
  steep(function(i)
    local id = LuaCardList.GetCardId(i)
    if VGFIX_STRIDE_SCORE then
      local ok, v = pcall(VGFIX_STRIDE_SCORE, id)
      if ok and v then return v end
    end
    return (VGFIX_STRIDE and VGFIX_STRIDE[id]) or 50
  end)
  Command.SetCancelFlag(false)
end

local function pay_grade(list, i)
  local g = list.GetGrade(i)
  if VGFIX_STRIDE_PLUS2 and VGFIX_STRIDE_PLUS2[list.GetCardId(i)] then g = g + 2 end
  return g
end

local need = 3                                   -- grade still to pay (set per call by stride_cost)
local function cost_value(i)
  local id = LuaCardList.GetCardId(i)
  if VGFIX_STRIDE_KEEP and VGFIX_STRIDE_KEEP[id] then return 1 end
  if LuaCardList.IsSentinel(i) then return 2 end
  local g = pay_grade(LuaCardList, i)
  local v = 10 * g + (LuaCardList.GetGrade(i) == 3 and 1 or 0)
  if g >= need then v = 50 - g end               -- one card finishes the payment: the lowest such grade first
  if LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal then v = math.min(v, 3) end   -- heals pay G guardians
  local p = LuaCardList.GetPower(i)
  return v * 100 + (99 - math.min(99, math.max(0, math.floor((p or 0) / 1000))))
end

-- 2026-11-25 (user's fight log: Leon paid 5 cards = his whole hand for one Stride). Two faults: (1) in the game
-- GetRidePhaseStep is not 2 while the cost is asked, so this function never ran and the base AI's weights paid; retail 0098
-- tests Ability.GetAbilityKind() == eAbilityKind_Stride. (2) the game asks for one more card after every pick, also past
-- the total, and only stops when no weight is above 0: once the picked cards (SelectCardList) reach grade 3, all weights 0.
-- 2026-11-26 (bug-desk; I: fight 11-26 07:44, AI 6722 WITH the fix above): still the whole hand (8 cards). ai_debug: the Stride
-- pick had steep's weights, every Cost answer the base ones = stride_cost returned at its gate: in the game's Stride cost
-- neither GetAbilityKind() == Stride nor GetRidePhaseStep() == Stride holds (a Stride is no ability). The game builds a NEW
-- Lua state for every think ("AI loaded" before each call), so the mark lives in the engine's Fan memory (aibridge.c,
-- per fight and AI player): the Stride pick sets it, every OTHER FightLuaUpdate_* hook clears it (Stride cancelled, Stride
-- step over, turn change all reach another hook first). The grade paid = the cards that left the offered list since the
-- first ask (kept in Fan memory too), or SelectCardList's, whichever is more (its content in this ask is not proven).
local MARK, FIRST = "vgfix_striding", "vgfix_stride_first"
local function mem_get(k)
  if type(Fan) == "table" and Fan.Get then local ok, v = pcall(Fan.Get, k) if ok then return v end end
  return nil
end
local function mem_set(k, v)
  if type(Fan) == "table" and Fan.Set then pcall(Fan.Set, k, v) end
end
local function stride_end() mem_set(MARK, nil) mem_set(FIRST, nil) end

local function offered()                         -- {[card id] = {n = copies offered, g = pay grade}}
  local t = {}
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    local e = t[id] or {n = 0, g = pay_grade(LuaCardList, i)}
    e.n = e.n + 1
    t[id] = e
  end
  return t
end
local function pack(t)
  local s = {}
  for id, e in pairs(t) do s[#s + 1] = id .. ":" .. e.n .. ":" .. e.g end
  return table.concat(s, ";")
end
local function unpack_list(s)
  local t = {}
  for id, n, g in string.gmatch(s or "", "(%-?%d+):(%d+):(%-?%d+)") do t[tonumber(id)] = {n = tonumber(n), g = tonumber(g)} end
  return t
end

local function stride_cost()
  local ok, kind = pcall(Ability.GetAbilityKind)
  if not (mem_get(MARK) or (ok and kind == eAbilityKind_Stride)
          or Command.GetRidePhaseStep() == eRidePhaseStep_Stride) then return end
  local now = offered()
  local first = mem_get(FIRST)
  if first then first = unpack_list(first) else first = now mem_set(FIRST, pack(now)) end
  local left, sel = 0, 0
  for id, e in pairs(first) do left = left + e.g * math.max(0, e.n - ((now[id] and now[id].n) or 0)) end
  for i = 0, SelectCardList.GetSize() - 1 do sel = sel + pay_grade(SelectCardList, i) end
  local paid = math.max(left, sel)
  if paid >= 3 then
    for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
    return
  end
  need = 3 - paid
  steep(cost_value)
end

if type(FightLuaUpdate_Stride) ~= "function" or not __vgfix_stride_ours then
  __vgfix_stride_ours = true
  FightLuaUpdate_Stride = function(...)
    pcall(stride_pick)
    mem_set(MARK, "1") mem_set(FIRST, nil)
  end
end

-- every other hook ends a Stride cost (a hook re-defined by a reloaded AI file is wrapped again; PhaseInit made if the AI
-- lacks it: the game calls it each phase)
__vgfix_stride_wrappers = __vgfix_stride_wrappers or setmetatable({}, {__mode = "k"})
if type(FightLuaUpdate_PhaseInit) ~= "function" then FightLuaUpdate_PhaseInit = function() end end
do
  local names = {}
  for name, fn in pairs(_G) do
    if type(fn) == "function" and type(name) == "string" and name:sub(1, 15) == "FightLuaUpdate_"
       and name ~= "FightLuaUpdate_Stride" and name ~= "FightLuaUpdate_Cost" and not __vgfix_stride_wrappers[fn] then
      names[#names + 1] = name
    end
  end
  for _, name in ipairs(names) do
    local fn = _G[name]
    local w = function(...) stride_end() return fn(...) end
    __vgfix_stride_wrappers[w] = true
    _G[name] = w
  end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_stride_cost then
  __vgfix_stride_cost = function(...)
    local r = table.pack(cur(...))
    pcall(stride_cost)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Cost = __vgfix_stride_cost
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- CPU G guard (user 2026-11-23: "want it to know how to g-guard"). Ours: the 3DS G game had no G guardians.
-- The engine (gunits.c gp_cpu_offer, Tristen's pack vt73+) re-fires event 311 for a CPU defender once per guard step, before
-- its guard select: each G guardian's call row (AUTO, cost usually "discard a heal") waits in FightLuaUpdate_AutoAbility. A
-- costed AUTO with weight <= 0 is dropped (auto_ability_exe_20261115.md), so this decides: take a G guardian when the attack
-- on the vanguard would hit and the hit would leave us at VGFIX_GGUARD_AT damage or more (default 4), or at any damage when it
-- would lose. The G guardian's shield (15000+) then stands on GC before the hand guard select, which counts it.
-- Unite (G-BT07 Gold Paladin): a G guardian is a call to GC, so it also turns on "called two or more" skills (Marcia).
local AT = VGFIX_GGUARD_AT or 4

local function wanted()
  if not (LuaCard.IsExist(eLuaCard_Attacker) and LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival) then return false end
  if not LuaCard.IsVanguard(eLuaCard_Target) then return false end
  local atk, tgt = LuaCard.GetPower(eLuaCard_Attacker), LuaCard.GetPower(eLuaCard_Target)
  if atk < tgt then return false end                                   -- misses already
  local after = Fight.GetDamageNum() + math.max(1, LuaCard.GetCritical(eLuaCard_Attacker))
  return after >= Fight.GetLoseDamageNum() or after >= AT
end

local function decide()
  local want = wanted()
  for i = 0, AbilityList.GetSize() - 1 do
    if AbilityList.GetCurrentPosition(i) == ePosition_GenerationZone then
      AbilityList.SetWeight(i, want and 100 or 0)
    elseif VGFIX_GUARD_AUTO and VGFIX_GUARD_AUTO[AbilityList.GetCardId(i)] == AbilityList.GetAbilityIdx(i) then
      AbilityList.SetWeight(i, want and 100 or 0)      -- the vanguard's own guard-step skill (Gurguit GB2): same rule
    end
  end
end

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_gguard then
  __vgfix_gguard = function(...)
    local r = table.pack(cur(...))
    pcall(decide)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_AutoAbility = __vgfix_gguard
end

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
-- Hao's Dragfall Luard (Shadow Paladin Ritual) played like its players (2026-12-02, research_luard_play.md). Only for decks
-- that set VGFIX_LUARD = true. Lookups only.
--  A. Dragfall's Ritual X Stride cost (CB4 minus grade 1s in the drop + return a NORMAL unit from the drop to the deck
--     bottom): stride.lua only weighs hand cards, so this ask went unanswered (the mirror strode in 20 of 40 fights). Drop
--     list: a non-grade-1 normal unit first (G2 > G3 > G0 Vicreau), grade 1s last (they are the Ritual count). A damage list
--     (the CB part) with nothing weighted: any card (the game would draw at random anyway).
--  B. Attack order: Dagda (Ritual 5 pseudo-stand) before the vanguard; on Dragstrider / Ultima turns every rear-guard first.
local DAGDA = 26433
local VG_LAST = {[24751] = true, [26402] = true}                                              -- Dragstrider, Ultima

local function steep(n, score)
  local order = {}
  for i = 0, n - 1 do order[#order + 1] = {i = i, s = score(i)} end
  table.sort(order, function(a, b) if a.s ~= b.s then return a.s > b.s end return a.i < b.i end)
  for r, x in ipairs(order) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

local function ritual_cost()
  if not VGFIX_LUARD then return end
  local n = LuaCardList.GetSize()
  if n == 0 then return end
  local all_drop, all_dmg, any_w = true, true, false
  for i = 0, n - 1 do
    local p = LuaCardList.GetCurrentPosition(i)
    if p ~= ePosition_DropZone then all_drop = false end
    if p ~= ePosition_DamageZone then all_dmg = false end
    if LuaCardList.GetWeight(i) > 0 then any_w = true end
  end
  if all_drop then
    steep(n, function(i)
      if LuaCardList.GetTriggerKind(i) ~= 0 then return 0 end                                  -- triggers are not normal units
      local g = LuaCardList.GetGrade(i)
      return ({[2] = 90, [3] = 80, [0] = 70})[g] or 10
    end)
  elseif all_dmg and not any_w then
    steep(n, function(i) return LuaCardList.IsFaceUp and (LuaCardList.IsFaceUp(i) and 0 or 1) or 1 end)
  end
end

local function attack_order()
  if not VGFIX_LUARD then return end
  local n, rear = LuaCardList.GetSize(), false
  for i = 0, n - 1 do if not LuaCardList.IsVanguard(i) and LuaCardList.GetWeight(i) > 0 then rear = true end end
  if not rear then return end
  local vg_last = VG_LAST[PosCardList.GetCardId(ePosition_VanguardCircle, 0)]
  for i = 0, n - 1 do
    if LuaCardList.IsVanguard(i) then
      if vg_last then LuaCardList.SetWeight(i, 0) end
    elseif LuaCardList.GetCardId(i) == DAGDA and LuaCardList.GetWeight(i) > 0 then LuaCardList.SetWeight(i, 1000) end
  end
end

local function wrap(name, fn, tag)
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_luard_" .. tag] then
    local w = function(...) local r = table.pack(cur(...)) pcall(fn) return table.unpack(r, 1, r.n) end
    _G["__vgfix_luard_" .. tag] = w
    _G[name] = w
  end
end
wrap("FightLuaUpdate_Cost", ritual_cost, "cost")
wrap("FightLuaUpdate_Attacker", attack_order, "atk")

end __vgfix_patch() end
do local __vgfix_patch = function()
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

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Build columns like a player, v2 (2026-12-02). v1 (column_call.lua: every booster to any empty back circle, attackers
-- forced front) LOST on the 862-list test (Blau 754 -> 721, z -3.3; Big Belly 664 -> 642): it parked boosters behind EMPTY
-- front circles (they boost nothing) and took front attackers away from restand decks. v2 only fixes the user's case (Coel
-- 5000 called to a front circle while a booster spot behind a real attacker was free): a main-phase booster (Boost skill,
-- grade 0 / 1, power <= 7000) goes to an empty back circle that has something to boost - behind the vanguard first, then
-- behind an occupied front circle. No such circle: the AI's own answer stands. Attackers are left to the AI.
local IN_FRONT = {[ePosition_RearguardCircle_LB] = ePosition_RearguardCircle_LF,
                  [ePosition_RearguardCircle_RB] = ePosition_RearguardCircle_RF}

local function fix()
  if not LuaCard.IsExist(eLuaCard_TmpCallCard) then return end
  if not (LuaCard.IsSkill(eLuaCard_TmpCallCard, eSkillKind_Boost) and LuaCard.GetGrade(eLuaCard_TmpCallCard) <= 1
          and LuaCard.GetPower(eLuaCard_TmpCallCard) <= 7000) then return end
  local s, top = {}, 0
  for i = 0, PosList.GetSize() - 1 do
    local p, v = PosList.Get(i), 0
    if PosCardList.GetSize(p) == 0 then
      if p == ePosition_RearguardCircle_CB then v = 1000
      elseif IN_FRONT[p] and PosCardList.GetSize(IN_FRONT[p]) > 0 then v = 900 end
    end
    s[i] = v
    if v > top then top = v end
  end
  if top == 0 then return end
  for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, s[i] == top and 1000 or 0) end
end

local cur = FightLuaUpdate_Call_Position
if type(cur) == "function" and cur ~= __vgfix_column_call2 then
  __vgfix_column_call2 = function(...) cur(...) pcall(fix) end
  FightLuaUpdate_Call_Position = __vgfix_column_call2
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- Build columns like a player, v4 (2026-12-03). v1 / v2 LOST on the 862-list test: the 300-fight diagnosis
-- (output/rp_vintage_decks_20261202/tools/diag_columns.py) showed v2 overrode calls the AI already made well (a booster
-- behind a rear-guard moved behind the vanguard - Blau's boosted vanguard then attacked first and its battle-count skills
-- missed; Big Belly's attacking grade 1s sent back: -7 % attacks). v3 (only a booster the AI sends to a front circle where it
-- cannot hit) was even on every deck but NEVER fired for GoldenKnight: its calls come from skills (AbilityCall_Position).
-- v4 = v3 on calls from the hand AND from skills ("why did he call Coel to there"): when the AI's top pick for a booster
-- (Boost, grade 0 / 1) is a FRONT circle where it cannot reach the rival vanguard's power, even with what stands behind it,
-- it goes to the empty back circle where its boost gains the most shield steps (5000 each) against that vanguard; the
-- vanguard's column on a tie (drive checks). No gain anywhere, or the AI chose a back circle / a column that hits: the AI's
-- own answer stands. Circles already chosen in a multi-card call (ReturnPosList) are not free.
local IN_FRONT = {[ePosition_RearguardCircle_LB] = ePosition_RearguardCircle_LF,
                  [ePosition_RearguardCircle_CB] = ePosition_VanguardCircle,
                  [ePosition_RearguardCircle_RB] = ePosition_RearguardCircle_RF}
local BEHIND = {[ePosition_RearguardCircle_LF] = ePosition_RearguardCircle_LB,
                [ePosition_RearguardCircle_RF] = ePosition_RearguardCircle_RB}

local function steps(p, vg)                       -- 0 = cannot hit, 1 = needs a 5000 shield, 2 = 10000 ...
  if p < vg then return 0 end
  return math.floor((p - vg) / 5000) + 1
end

local function free(p) return PosCardList.GetSize(p) == 0 and ReturnPosList.GetIndex(p) < 0 end

local function fix()
  if not LuaCard.IsExist(eLuaCard_TmpCallCard) then return end
  if not (LuaCard.IsSkill(eLuaCard_TmpCallCard, eSkillKind_Boost) and LuaCard.GetGrade(eLuaCard_TmpCallCard) <= 1) then return end
  if RPosCardList.GetSize(ePosition_VanguardCircle) == 0 then return end
  local vg, me, n, top = RPosCardList.GetPower(ePosition_VanguardCircle, 0), LuaCard.GetPower(eLuaCard_TmpCallCard), PosList.GetSize(), 0
  vg = math.max(vg, VGFIX_COLUMN_FLOOR or 0)        -- rear-guards stay: measure against the vanguard you will face
  for i = 0, n - 1 do
    if PosList.GetSide(i) ~= eSide_Rival and PosList.GetWeight(i) > top then top = PosList.GetWeight(i) end
  end
  if top == 0 then return end
  local dead = false                              -- a top pick = a front circle where this booster cannot hit
  for i = 0, n - 1 do
    local back = BEHIND[PosList.Get(i)]
    if back and PosList.GetSide(i) ~= eSide_Rival and PosList.GetWeight(i) == top then
      local col = me
      if PosCardList.GetSize(back) > 0 and PosCardList.IsSkill(back, 0, eSkillKind_Boost) then
        col = col + PosCardList.GetPower(back, 0)
      end
      if col < vg then dead = true end
    end
  end
  if not dead then return end
  local best, bi = 0, nil
  for i = 0, n - 1 do
    local p = PosList.Get(i)
    local f = IN_FRONT[p]
    if f and PosList.GetSide(i) ~= eSide_Rival and free(p) and PosCardList.GetSize(f) > 0 then
      local fp = PosCardList.GetPower(f, 0)
      local gain = steps(fp + me, vg) - steps(fp, vg)
      local s = gain > 0 and (gain * 10 + (p == ePosition_RearguardCircle_CB and 1 or 0)) or 0
      if s > best then best, bi = s, i end
    end
  end
  if not bi then return end
  for i = 0, n - 1 do PosList.SetWeight(i, i == bi and 1000 or 0) end
end

for _, name in ipairs({"FightLuaUpdate_Call_Position", "FightLuaUpdate_AbilityCall_Position"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_cc4_" .. name] then
    local w = function(...) cur(...) pcall(fix) end
    _G["__vgfix_cc4_" .. name] = w
    _G[name] = w
  end
end

end __vgfix_patch() end
do local __vgfix_patch = function()
-- With column_call4: a booster on a front circle counts as "cannot hit" below 11000 (a grade 3 vanguard), not below the
-- rival's vanguard of the moment (2026-12-03: Coel 5000 went front on turn 1 because the rival was still a 5000 grade 0;
-- it stays there all game). Deck files may set their own floor.
VGFIX_COLUMN_FLOOR = VGFIX_COLUMN_FLOOR or 11000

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
-- G assist: remove the two cards a player lets go (2026-12-03 watch pass, Hao's Blau stuck at grade 1 for 7 turns: three G assists in a
-- row "takes Extreme Battler, Arashid ... removes Red Lightning, Extreme Battler, Arashid" - it threw away the grade 1 it had just
-- fetched; Fenrir removed Tahro, its engine card; Blau removed a heal). The game asks FightLuaUpdate_GAssistRemove with the hand.
-- Keep, in order: the first unit of the next grade (the ride you just fetched), the boss (VGFIX_RIDE_FIRST), the first unit of the grade
-- after that, sentinels, heals, the first grade 3; remove spare copies and plain grade 1-2s first. Steep weights (the game draws by
-- weight): 1000 / 100 / 10 / 1 by rank, so the two lowest keep scores go.
local function fix()
  local n = LuaCardList.GetSize()
  if n < 3 then return end
  local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local seen, score = {}, {}
  for i = 0, n - 1 do
    local id, g = LuaCardList.GetCardId(i), LuaCardList.GetGrade(i)
    local first = not seen[g]
    seen[g] = true
    local s = 30 + g
    if VGFIX_RIDE_FIRST and VGFIX_RIDE_FIRST[id] then s = seen["boss"] and 60 or 98; seen["boss"] = true
    elseif g == vg + 1 and first then s = 99
    elseif g == vg + 2 and g <= 3 and first then s = 93
    elseif LuaCardList.IsSentinel(i) then s = 90
    elseif LuaCardList.GetTriggerKind(i) == eTriggerKind_Heal then s = 85
    elseif g >= 3 then s = first and 88 or 45
    elseif g == 0 then s = 50 end
    score[#score + 1] = {i = i, s = s}
  end
  table.sort(score, function(a, b) if a.s ~= b.s then return a.s < b.s end return a.i < b.i end)
  for r, x in ipairs(score) do LuaCardList.SetWeight(x.i, ({1000, 100, 10})[r] or 1) end
end

-- 2026-12-04: the game re-runs this file in the same Lua state each think and AI 0099 never redefines this hook (ai_debug makes
-- it once), so wrap the first-run hook once per state (as stand_rested.lua), not last think's wrapper.
-- shortcut: assumes the AI's game chunk does not define FightLuaUpdate_GAssistRemove itself (true for base-0099 AIs).
__vgfix_gassist_base = __vgfix_gassist_base or FightLuaUpdate_GAssistRemove
local cur = __vgfix_gassist_base
if type(cur) == "function" then
  __vgfix_gassist_keep = function(...)
    pcall(cur, ...)
    pcall(fix)
    pcall(function()                              -- a forced pick: never leave the game with nothing weighted
      local n, sum = LuaCardList.GetSize(), 0
      for i = 0, n - 1 do sum = sum + math.max(0, LuaCardList.GetWeight(i)) end
      if sum == 0 then for i = 0, n - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_GAssistRemove = __vgfix_gassist_keep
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
-- Never pay a Stride with grade 0 cards (2026-12-03 watch pass, Matt's Kouen T7: hand Shakur G2, Aermo G1 (sentinel) + 4 grade 0s
-- incl. 2 heals, and the Stride took all six). stride.lua's mark works (stride_probe.py: mark set, its weights in every Cost ask),
-- but its steep() ranks every card: grade 0s (they pay nothing towards grade 3) got 100 / 10 / 1 while the sentinel, needed to
-- finish the payment, ranked last; the game draws by weight and asks again after each pick until grade 3 is paid, so the grade 0s
-- went first. Rule (after stride.lua): in a Stride cost ask, a card whose pay grade is 0 gets weight 0 (the ask only comes when a
-- payment exists, so the grade 1+ cards left still finish it). VGFIX_STRIDE_PLUS2 cards count +2 as in stride.lua.
local function striding()
  if type(Fan) == "table" and Fan.Get then
    local ok, v = pcall(Fan.Get, "vgfix_striding")
    if ok and v then return true end
  end
  local ok, kind = pcall(Ability.GetAbilityKind)
  return (ok and kind == eAbilityKind_Stride) or Command.GetRidePhaseStep() == eRidePhaseStep_Stride
end

local function fix()
  if not striding() then return end
  local any = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local g = LuaCardList.GetGrade(i)
    if VGFIX_STRIDE_PLUS2 and VGFIX_STRIDE_PLUS2[LuaCardList.GetCardId(i)] then g = g + 2 end
    if g > 0 and LuaCardList.GetWeight(i) > 0 then any = true end
  end
  if not any then return end                       -- stride.lua cleared the list (paid) or nothing else can pay: leave it
  for i = 0, LuaCardList.GetSize() - 1 do
    local g = LuaCardList.GetGrade(i)
    if VGFIX_STRIDE_PLUS2 and VGFIX_STRIDE_PLUS2[LuaCardList.GetCardId(i)] then g = g + 2 end
    if g <= 0 then LuaCardList.SetWeight(i, 0) end
  end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_stride_nozero then
  __vgfix_stride_nozero = function(...)
    local r = table.pack(cur(...))
    pcall(fix)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Cost = __vgfix_stride_nozero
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
