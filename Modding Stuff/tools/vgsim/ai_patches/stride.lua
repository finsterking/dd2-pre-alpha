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
