"""Run the deck rules in fight_ai_0099.bla (ai_debug.py) in real Lua 5.3 with a fake game, and compare each decision with what it should be.

python -X utf8 check_ai_rules.py LOGIC.bla VAR.bla LUPA_FOLDER
"""
import sys

sys.path.insert(0, sys.argv[3])
import lupa.lua53 as L53  # noqa: E402

L = L53.LuaRuntime(encoding=None)
L.globals()[b"logic"] = sys.argv[1].encode()
L.globals()[b"var"] = sys.argv[2].encode()
print(L.execute(rb"""
Enum = function(...) local t = {} for i, n in ipairs({...}) do t[n] = i end return t end
eWentSelect_First = 0
CreatePrisonInDeckCardList = function(t) return t end
Print_FnkBox_Start = function() end
Print_FnkBox_End = function() end
Common_PrisonCallCard = function() end
ePosition_VanguardCircle, ePosition_Hand, eGradeKind_3 = 1, 2, 3
RCircleList, FrontRCircleList = {}, {}
S = {}
Fight = {GetCounterNum = function() return S.cb end, GetDamageNum = function() return S.dmg end, GetSoulNum = function() return S.soul end}
ePosition_Deck = 3
PosCardList = {GetGrade = function() return S.vgGrade end, GetCardId = function(pos) if pos == ePosition_Deck then return S.top end return S.vg end}
IndexList = {GetWeight = function() return 0 end, SetWeight = function(i, v) weights['i' .. i] = v end}
GetNum_Unit_FromCircleList = function() return S.rear end
GetNum_Empty_FromCircleList = function() return S.free end
GetNum_Unit_FromCircleList_R = function() return S.rivalFront end
ePosition_Soul = 4
GetNum_CardIdFromPos = function(pos, id) if pos == ePosition_Soul then return (S.soulCards or {})[id] or 0 end if S.hand then return S.hand[id] or 0 end return S.handRaging end
weights, abilityWeights = {}, {}
LuaCardList = {SetWeight = function(i, w) weights[i] = w end, GetWeight = function(i) return weights[i] or 0 end}
AbilityList = {GetCardId = function(i) return S.card end, SetWeightAbility = function(i, w) abilityWeights[i] = w end}
assert(loadfile(var, 'b'))()
TableSetInit()
assert(loadfile(logic, 'b'))()

local RAGING, MORDRED, TARTU, DARK, BAAL, CLAUDAS = 14201, 13501, 14210, 13506, 13510, 14223
local bad, out = 0, {}
local function skill(label, want, state)
  S = state
  local got = AutoAbility_Special(1, 0, state.skill)
  if got ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(got) end
end
local function ride(label, card, want, state)
  S = state
  local enum
  for i, c in ipairs(DeckCardTbl) do if c.id == card then enum = i end end
  RidePhase_Special(enum, enum)
  if weights[enum] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[enum]) end
end
skill('Raging retire, 3 rear + spare in hand', true, {card = RAGING, skill = 0, rear = 3, handRaging = 1, cb = 0, dmg = 4})
skill('Raging retire, no spare in hand', false, {card = RAGING, skill = 0, rear = 3, handRaging = 0, cb = 0, dmg = 4})
skill('Raging retire, 2 rear', false, {card = RAGING, skill = 0, rear = 2, handRaging = 1, cb = 0, dmg = 4})
skill('Raging +3000, 2 CB', true, {card = RAGING, skill = 1, cb = 2, dmg = 4})
skill('Raging +3000, last CB', false, {card = RAGING, skill = 1, cb = 1, dmg = 4})
skill('Tartu with room', true, {card = TARTU, skill = 0, cb = 2, free = 1, dmg = 2})
skill('Tartu board full', false, {card = TARTU, skill = 0, cb = 2, free = 0, dmg = 2})
skill('Blaster Dark with target', true, {card = DARK, skill = 0, cb = 2, rivalFront = 1, dmg = 2})
skill('Blaster Dark no target', false, {card = DARK, skill = 0, cb = 2, rivalFront = 0, dmg = 2})
skill('Baal 3 CB', false, {card = BAAL, skill = 0, cb = 3, dmg = 2})
skill('Baal 4 CB', true, {card = BAAL, skill = 0, cb = 4, dmg = 2})
skill('Claudas under grade 3', false, {card = CLAUDAS, skill = 1, cb = 3, vgGrade = 2, dmg = 2})
skill('Claudas on grade 3', true, {card = CLAUDAS, skill = 1, cb = 3, vgGrade = 3, dmg = 2})
skill('Claudas forerunner untouched', true, {card = CLAUDAS, skill = 0, cb = 0, dmg = 0})
skill('Mordred ride skill untouched', true, {card = MORDRED, skill = 0, cb = 1, dmg = 4})
skill('other deck untouched', true, {card = 1, skill = 0, cb = 0, dmg = 0})
ride('first G3 prefers Mordred', MORDRED, 33, {vg = 14210, vgGrade = 2, dmg = 1})
ride('first G3 Raging lower', RAGING, 31, {vg = 14210, vgGrade = 2, dmg = 1})
ride('Raging over Mordred at 4', RAGING, 33, {vg = MORDRED, vgGrade = 3, dmg = 4})
ride('stay on Mordred at 3', RAGING, 0, {vg = MORDRED, vgGrade = 3, dmg = 3})
ride('keep spare Raging', RAGING, 0, {vg = RAGING, vgGrade = 3, dmg = 5})
ride('no Mordred over Raging', MORDRED, 0, {vg = RAGING, vgGrade = 3, dmg = 5})
eLuaCard_AbilityPlayer, eSide_Rival, eSide_Self = 1, 1, 0
LuaCard = {GetCardId = function() return S.source end, GetSide = function() return S.side end}
local function call(label, target, want, state)
  S = state
  local enum
  for i, c in ipairs(DeckCardTbl) do if c.id == target then enum = i end end
  if not enum then out[#out + 1] = 'SKIP ' .. label .. ' (card ' .. target .. ' not in the AI card table)' return end
  weights[enum] = 0
  AbilityCallCard_Special(1, 0, enum, enum)
  if weights[enum] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[enum]) end
end
call('forerunner calls Claudas', CLAUDAS, 11, {source = CLAUDAS, side = eSide_Self})
call('Mordred search prefers Blaster Dark', DARK, 30, {source = MORDRED, side = eSide_Self})
call('Tartu search scores a G1', 13511, 15, {source = TARTU, side = eSide_Self})
call('Mac Lir kept last', 14211, 1, {source = TARTU, side = eSide_Self})
call('rival ability untouched', DARK, 0, {source = MORDRED, side = eSide_Rival})
do  -- an unlisted source gets the default call score (2026-11-05: 0 meant "call nothing")
  local e
  for i, c in ipairs(DeckCardTbl) do if c.id == DARK then e = c end end
  call('other source gets the default', DARK, math.max(2, (e.prio or 0) // 3), {source = 1, side = eSide_Self})
end
local CEO, GODDESS, LIBRA, LOZENGE, KAGUYA, HARE, CHOCOLAT, SUSANOO, GEMINI = 15005, 16602, 15016, 15026, 16668, 15867, 15018, 16628, 15053
skill('Libra early', true, {card = LIBRA, skill = 0, cb = 2, dmg = 1})
skill('Libra keeps CB at 3', false, {card = LIBRA, skill = 0, cb = 2, dmg = 3})
skill('Libra with spare CB', true, {card = LIBRA, skill = 0, cb = 4, dmg = 5})
skill('Goddess search untouched', true, {card = GODDESS, skill = 0, cb = 2, dmg = 4})
ride('first G3 CEO', CEO, 33, {vg = 1, vgGrade = 2, dmg = 1})
ride('first G3 Goddess lower', GODDESS, 31, {vg = 1, vgGrade = 2, dmg = 1})
ride('stay on CEO early', GODDESS, 0, {vg = CEO, vgGrade = 3, dmg = 2})
ride('Goddess over CEO at 3', GODDESS, 33, {vg = CEO, vgGrade = 3, dmg = 3})
ride('keep spare CEO', CEO, 0, {vg = GODDESS, vgGrade = 3, dmg = 5})
ride('no Goddess over Goddess', GODDESS, 0, {vg = GODDESS, vgGrade = 3, dmg = 5})
call('forerunner Lozenge', LOZENGE, 11, {source = LOZENGE, side = eSide_Self})
call('Kai forerunner Fenrir', 14271, 11, {source = 14271, side = eSide_Self})
call('Kai forerunner Soh Koh', 16697, 11, {source = 16697, side = eSide_Self})
call('Colony Maker calls Neon', 13611, 20, {source = 14845, side = eSide_Self})
call('Colony Maker calls a trigger last', 13614, 2, {source = 14845, side = eSide_Self})
call('Colony Maker leaves Promethium', 14214, 0, {source = 14845, side = eSide_Self})
call('forerunner Kaguya', KAGUYA, 11, {source = KAGUYA, side = eSide_Self})
local function target(label, source, card, want, state)
  S = state
  S.source, S.side = source, eSide_Self
  local enum
  for i, c in ipairs(DeckCardTbl) do if c.id == card then enum = i end end
  weights[enum] = 0
  AbilityTarget_Special(1, 0, enum, enum)
  if weights[enum] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[enum]) end
end
target('Goddess finds the perfect guard', GODDESS, CHOCOLAT, 40, {hand = {}, vg = GODDESS, dmg = 1})
target('guard already held', GODDESS, CHOCOLAT, 12, {hand = {[CHOCOLAT] = 1}, vg = GODDESS, dmg = 1})
target('grade 3 when none held', GODDESS, CEO, 35, {hand = {}, vg = GODDESS, vgGrade = 3, dmg = 1})
target('Susanoo otherwise', GODDESS, SUSANOO, 28, {hand = {[CEO] = 1}, vg = GODDESS, vgGrade = 3, dmg = 1})
target('low score for a grade 1', GODDESS, GEMINI, 12, {hand = {[CEO] = 1}, vg = GODDESS, vgGrade = 3, dmg = 1})
target('Hare puts CEO under Goddess', HARE, CEO, 30, {hand = {[CEO] = 1}, vg = GODDESS})
target('Hare keeps CEO when one is in soul', HARE, CEO, 0, {hand = {[CEO] = 1}, vg = GODDESS, soulCards = {[CEO] = 1}})
target('second guard at 4 damage', GODDESS, CHOCOLAT, 29, {hand = {[CHOCOLAT] = 1}, vg = GODDESS, dmg = 4})
target('no spare grade 3 needed', GODDESS, CEO, 8, {hand = {[GODDESS] = 1}, vg = GODDESS, vgGrade = 3, dmg = 2})
target('Hare keeps a single grade 3', HARE, GODDESS, 0, {hand = {[GODDESS] = 1}, vg = CEO})
target('Hare takes a spare', HARE, GODDESS, 20, {hand = {[GODDESS] = 2}, vg = CEO})
target('other source untouched', 1, CEO, 0, {hand = {}, vg = CEO})
local BIRD, NIKE = 15267, 15055
skill('Bird on a ride accident', true, {card = BIRD, skill = 0, vgGrade = 2, hand = {}, dmg = 1})
skill('Bird keeps boosting with a ride in hand', false, {card = BIRD, skill = 0, vgGrade = 2, hand = {[CEO] = 1}, dmg = 1})
skill('Bird at grade 3', false, {card = BIRD, skill = 0, vgGrade = 3, hand = {}, dmg = 1})
skill('Kaguya ACT off', false, {card = KAGUYA, skill = 1, dmg = 1})
skill('Kaguya forerunner untouched', true, {card = KAGUYA, skill = 0, dmg = 1})
local function pick(label, top, option, want, abilityIdx)
  S = {top = top}
  local enum
  for i, c in ipairs(DeckCardTbl) do if c.id == CEO then enum = i end end
  weights['i7'] = nil
  AbilitySelect_Special(enum, abilityIdx or 1, option, 7)
  if weights['i7'] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights['i7']) end
end
pick('trigger stays on top', NIKE, 0, 100)
pick('other card leaves the top', CEO, 0, 1)
pick('bottom option', NIKE, 1, 50)
do
  local cat, choc
  for i, c in ipairs(DeckCardTbl) do if c.id == 14093 then cat = i elseif c.id == CHOCOLAT then choc = i end end
  S = {vg = 1, vgGrade = 0, dmg = 0}
  weights[cat], weights[choc] = 9, 11
  local real = LuaCardList.GetWeight
  RidePhase_Special(cat, cat)
  RidePhase_Special(choc, choc)
  if not (weights[choc] < weights[cat]) then bad = bad + 1; out[#out + 1] = 'WRONG Chocolat ride ' .. tostring(weights[choc]) .. ' vs Dark Cat ' .. tostring(weights[cat]) end
end
ride('Masques over Greedon', 4903, 40, {vg = 1902, vgGrade = 3, dmg = 2})
ride('Masques over Masques', 4903, 33, {vg = 4903, vgGrade = 3, dmg = 2})
-- Matt, DD1's Greedon rules
GetNum_Stand_FromCircleList = function() return S.stand end
PosCardList.GetSize = function() return S.soulSize or 0 end
ePosition_Soul, eSide_Rival, eSide_Self = 4, 1, 0
Fight.GetFirstSide = function() return eSide_Rival end
Fight.IsFirstAction = function() return false end
eAdditionalKind_AppendThatTurnEndAutoAbility = 77
Util = {IsRearguardCircle = function(p) return p >= 10 end, IsBackCircle = function(p) return p >= 20 end}
LuaCardList.GetCurrentPosition = function() return S.pos end
LuaCardList.IsAdditional = function() return S.fodder or false end
LuaCardList.GetPower = function() return S.power or 10000 end
LuaCard.GetCurrentPosition = function() return S.attackerPos end
LuaCard.GetPower = function() return 13000 end
GetBoosterPower = function() return 10000 end
local matt_soul = {[1979] = 1, [1977] = 1, [1933] = 1}
local function enum_of(card)
  for i, c in ipairs(DeckCardTbl) do if c.id == card then return i end end
end
local checks = 0
local function main(label, card, want, state)
  checks = checks + 1
  S = state
  local e = enum_of(card)
  weights[e] = nil
  MainPhaseUseCardSelect_Special(e, e)
  local got = weights[e]
  if (want == 'keep' and not (got and got > 1)) or (want ~= 'keep' and got ~= want) then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(got) end
end
main('no calls under grade 3', 4620, 0, {vg = 1933, vgGrade = 2, free = 5, rear = 0, soulCards = matt_soul})
main('grade 2 under Greedon', 4620, 'keep', {vg = 1902, vgGrade = 3, free = 5, rear = 0, soulCards = matt_soul, soulSize = 3})
main('Hydragrum order first', 4635, 50, {vg = 1902, vgGrade = 3, free = 5, rear = 0, soulCards = matt_soul, soulSize = 3})
main('board full', 4620, 0, {vg = 4903, vgGrade = 3, free = 0, rear = 5, soulCards = matt_soul, soulSize = 4})
main('trigger as fourth rear-guard', 12239, 1, {vg = 4903, vgGrade = 3, free = 2, rear = 3, soulCards = matt_soul, soulSize = 4})
main('trigger stays with 1 rear-guard', 12239, 0, {vg = 4903, vgGrade = 3, free = 4, rear = 1, soulCards = matt_soul, soulSize = 4})
local function truth(label, got, want)
  checks = checks + 1
  if got ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(got) end
end
S = {vg = 4903, vgGrade = 3}
truth('list under Masques', table.concat(CallList_Special(), ','):find('4620') ~= nil, true)
S = {vg = 14201, vgGrade = 3}
CallList_Special_ok = pcall(CallList_Special)
truth('other decks keep their list', CallList_Special_ok, true)
local function boost(label, want, state)
  S = state
  S.attackerPos = state.attackerPos or ePosition_VanguardCircle
  truth(label, IsUseBooster_Special(true, 1), want)
end
boost('no boost at exactly 3 stand, Masques', false, {vg = 4903, stand = 3, soulCards = matt_soul})
boost('boost with 4 stand, Masques', true, {vg = 4903, stand = 4, soulCards = matt_soul})
boost('no boost at exactly 4 stand, Greedon', false, {vg = 1902, stand = 4, soulCards = matt_soul, soulSize = 4})
boost('rear-guard attack keeps its boost', true, {vg = 4903, stand = 3, soulCards = matt_soul, attackerPos = 10})
local function pay(label, card, want, state)
  S = state
  S.side = eSide_Self
  local e = enum_of(card)
  weights[e] = 1
  AbilityCost_Special(1, 3, e, e)
  truth(label, weights[e], want)
end
pay('restand pays a turn-end unit first', 12239, 120, {vg = 4903, source = 4903, pos = 10, fodder = true, soulCards = matt_soul})
pay('restand pays Fuujo next', 4620, 112, {vg = 4903, source = 4903, pos = 10, soulCards = matt_soul})
pay('restand pays the back row', 4321, 100, {vg = 4903, source = 4903, pos = 20, soulCards = matt_soul})
pay('restand keeps a strong front unit longest', 4321, 75, {vg = 4903, source = 4903, pos = 10, power = 15000, soulCards = matt_soul})
pay('Boshokku feeds a devil', 4620, 30, {vg = 1933, source = 1933, pos = ePosition_Hand, soulCards = matt_soul})
pay('Boshokku never Masques', 4903, 0, {vg = 1933, source = 1933, pos = ePosition_Hand, soulCards = matt_soul})
pay('soul pays non-devils first', 1902, 20, {vg = 4903, source = 4621, pos = ePosition_Soul, soulCards = matt_soul})
pay('third devil stays', 1933, 2, {vg = 4903, source = 4621, pos = ePosition_Soul, soulCards = matt_soul})
pay('Hydragrum reveals Masques', 4903, 100, {vg = 1902, source = 4635, pos = ePosition_Hand, soulCards = matt_soul})
local function discard(label, card, want)
  S = {vg = 1933, vgGrade = 2, soulCards = matt_soul}
  local e = enum_of(card)
  RideCost_Special(e, e)
  truth(label, weights[e], want)
end
discard('ride discard keeps Masques', 4903, 1)
discard('ride discard takes Clean-sweep first', 4321, 30)
local function startup(label, want, weight, state)
  S = state
  abilityWeights[3] = nil
  truth(label, StartupAbility_Special(1, 3, 2), want)
  truth(label .. ' weight', abilityWeights[3], weight)
end
startup('Hydragrum rides with Masques in hand', true, 60, {card = 4635, vg = 1902, vgGrade = 3, hand = {[4903] = 1}, soulCards = matt_soul})
startup('Hydragrum waits without Masques', false, 0, {card = 4635, vg = 1902, vgGrade = 3, hand = {}, soulCards = matt_soul})
startup('Masques searches before calling', true, 40, {card = 4903, vg = 4903, vgGrade = 3, soulCards = matt_soul})
-- Reverse Kai (Lock On Victory's Kai Link Joker values): his favourites over Nebula Lord, Promethium last
local function ride_weight(card, state)
  S = state
  for i, c in ipairs(DeckCardTbl) do if c.id == card then RidePhase_Special(i, i) return weights[i] end end
end
local base = {vg = 1, vgGrade = 2, dmg = 2}
local zero, chaos, nebula = ride_weight(13601, base), ride_weight(14837, base), ride_weight(14205, base)
truth('Kai rides Infinite Zero over Nebula Lord', zero and nebula and zero > nebula, true)
truth('Kai rides Chaos Breaker over Nebula Lord', chaos and nebula and chaos > nebula, true)
truth('Kai rides Infinite Zero over Chaos Breaker', zero and chaos and zero > chaos, true)
local stood = 0
Common_StandTrigger = function() stood = stood + 1 end      -- retail 0097's body; 0099 has no stand trigger answer (Misaki hung)
truth('stand trigger answered', type(FightLuaUpdate_StandTrigger) == 'function' and (FightLuaUpdate_StandTrigger() or true) and stood, 1)
-- Harvey's Dungaree: the rival's rear-guard to choose (Shiden / Raien cannot intercept, the two Dungarees retire)
eGradeKind_2 = 2
Util.IsFrontCircle = function(p) return p >= 10 and p < 20 end
LuaCardList.GetGrade = function() return S.grade end
LuaCardList.GetCardId = function() return S.card or 0 end
local function rival(label, source, want, state)
  checks = checks + 1
  S = state
  S.source, S.side = source, state.side or eSide_Self
  local e = enum_of(16038)
  weights[e] = 0
  AbilityTarget_Special(1, 0, e, e)
  if weights[e] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[e]) end
end
rival('Raien picks a front grade 2', 16038, 110, {pos = 10, grade = 2, power = 10000})
rival('Raien: front grade 1 lower', 16038, 48, {pos = 11, grade = 1, power = 8000})
rival('Raien: back row last', 16038, 1, {pos = 20, grade = 2, power = 10000})
rival('Shiden as Raien', 16006, 110, {pos = 10, grade = 2, power = 10000})
rival('Unlimited retires an interceptor', 14204, 70, {pos = 10, grade = 2, power = 10000})
rival('Unlimited: grade 3 by power', 14204, 61, {pos = 11, grade = 3, power = 11000})
rival('Sealed Dungaree as Unlimited', 16407, 70, {pos = 10, grade = 2, power = 10000})
rival('not for the rival side', 16038, 0, {pos = 10, grade = 2, power = 10000, side = eSide_Rival})
-- Hao's Shojodoji searches (target id = the deck card's own id, through DeckCardTbl)
local function hao(label, source, card, want, state)
  checks = checks + 1
  S = state
  S.source, S.side = source, state.side or eSide_Self
  local e = enum_of(card)
  if not e then out[#out + 1] = 'SKIP ' .. label; return end
  weights[e] = 0
  AbilityTarget_Special(1, 0, e, e)
  if weights[e] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[e]) end
end
hao('Sakura Romance takes Tsukuyodachi', 4057, 13084, 30, {hand = {}})
hao('World-shaper takes Ougijishi', 4054, 6702, 26, {hand = {}})
hao('Forktail: a trigger scores low', 2819, 16698, 2, {hand = {}})
hao('Izasaou finds Cloudwater when none in hand', 4916, 6700, 40, {hand = {}})
hao('Izasaou: Cloudwater low when held', 4916, 6700, 8, {hand = {[6700] = 1}})
hao('Hao rule not for the rival side', 4057, 13084, 0, {hand = {}, side = eSide_Rival})
rival('Forwd&Revertis retires the strongest front unit', 12410, 61, {pos = 11, grade = 3, power = 11000})
-- Hao: Cloudwater Flitfoot's costs (ACT binds from soul, AUTO puts rear-guards into soul) and its bind-zone call
PosCardList.IsStand = function() return S.stand end
local function hcost(label, card, want, state)
  checks = checks + 1
  S = state
  S.source, S.side = 6700, eSide_Self
  local e = enum_of(card)
  weights[e] = 0
  AbilityCost_Special(1, 0, e, e)
  if weights[e] ~= want then bad = bad + 1; out[#out + 1] = 'WRONG ' .. label .. ' got ' .. tostring(weights[e]) end
end
hcost('ACT binds Tsukuyodachi from soul first', 13084, 30, {pos = ePosition_Soul})
hcost('ACT keeps the ride card Can\'t Quit Sake late', 4059, 5, {pos = ePosition_Soul})
hcost('AUTO: a rested Ougijishi goes to soul first', 6702, 85, {pos = 10, stand = false})
hcost('AUTO: a standing unit stays', 4001, 10, {pos = 11, stand = true})
call('Cloudwater calls Ougijishi from bind', 6702, 30, {source = 6700, side = eSide_Self})
call('Cloudwater calls a ride card late', 4059, 2, {source = 6700, side = eSide_Self})
checks = checks + 4
call('Harvey forerunner Dan Dan', 14229, 11, {source = 14229, side = eSide_Self})
call('default leaves a perfect guard', 16019, 0, {source = 14229, side = eSide_Self})
call('default: trigger last', 16698, 1, {source = 14229, side = eSide_Self})
call('default not for the rival side', 14229, 0, {source = 14229, side = eSide_Rival})
out[#out + 1] = 'decisions wrong: ' .. bad .. ' of ' .. (68 + checks)
return table.concat(out, '\n')
""").decode())
