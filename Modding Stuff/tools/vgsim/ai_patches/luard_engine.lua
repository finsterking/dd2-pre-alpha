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
