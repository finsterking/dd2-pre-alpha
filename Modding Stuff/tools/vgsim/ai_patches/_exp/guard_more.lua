-- Guard at 4-5 damage with a big hand (2026-11-15). The learn notebooks' costliest guard habit with no fix was
-- "no (more) guard, better guard": 72 games over 10 decks, mostly at 4-5 damage holding 5+ cards, letting a hit that one
-- or two cards would stop go through (rear-guard attacks as often as the vanguard's). After the AI's own Guard answer:
-- if the vanguard would still be hit, the CPU is at 4+ damage and holds 5+ cards, add the fewest / smallest shields that
-- stop it (a vanguard attacker: with one trigger to spare). A perfect guard only at 5 damage, only when shields can't.
local function stops(cands, need)
  local one
  for _, i in ipairs(cands) do
    local s = LuaCardList.GetShield(i)
    if s >= need and (one == nil or s < LuaCardList.GetShield(one)) then one = i end
  end
  if one then return {one} end
  table.sort(cands, function(a, b) return LuaCardList.GetShield(a) > LuaCardList.GetShield(b) end)
  local out, sum = {}, 0
  for _, i in ipairs(cands) do
    out[#out + 1] = i
    sum = sum + LuaCardList.GetShield(i)
    if sum >= need then return out end
  end
  return nil
end

local function guard_at4()
  if Fight.GetDamageNum() < 3 or not LuaCard.IsVanguard(eLuaCard_Target) then return end
  if PosCardList.GetSize(ePosition_Hand) < 4 then return end
  local n, shields, sentinel = LuaCardList.GetSize(), {}, nil
  for i = 0, n - 1 do
    if LuaCardList.GetCurrentPosition(i) == ePosition_GenerationZone then return end
    local id = LuaCardList.GetCardId(i)
    if id ~= -1 and id ~= 4294967295 then
      if LuaCardList.GetWeight(i) > 0 then return end          -- the AI guards this step: its own answer stands
      if LuaCardList.IsSentinel(i) then sentinel = sentinel or i
      elseif LuaCardList.GetShield(i) > 0 then shields[#shields + 1] = i end
    end
  end
  local need = LuaCard.GetPower(eLuaCard_Attacker) - LuaCard.GetPower(eLuaCard_Target) + 1
  if need <= 0 then return end
  if LuaCard.IsVanguard(eLuaCard_Attacker) then need = need + 5000 end
  local pick = stops(shields, need)
  if (pick == nil or #pick > 2) and sentinel and Fight.GetDamageNum() >= 4 then pick = {sentinel} end
  if pick == nil or #pick > 2 then return end
  for _, i in ipairs(pick) do LuaCardList.SetWeight(i, 100) end
end

local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_guard_more then
  __vgfix_guard_more = function(...)
    cur(...)
    pcall(guard_at4)
  end
  FightLuaUpdate_Guard = __vgfix_guard_more
end
