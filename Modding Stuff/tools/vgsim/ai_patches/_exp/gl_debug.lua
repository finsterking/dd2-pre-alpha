-- Never lose to a hit the hand can stop (2026-11-15). Players laughed at CPUs that took their 6th damage holding plenty
-- of shield; vgsim shows it 0.18 times a fight (greedy 0.06), e.g. BLOOD at 5 damage with 50000 shield in hand let a
-- 17000 attack into 13000 through. After the AI's own Guard answer: when the attack would still hit and its critical
-- would be the losing damage, add the fewest / smallest shields that stop it (a vanguard attacker: one trigger to spare
-- when the hand can, else without), or a perfect guard when shields can't. Only adds guardians, only on a losing hit.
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

local function guard_lethal()
  __gl_exit = 0
  if not LuaCard.IsVanguard(eLuaCard_Target) then __gl_exit = 1; return end
  if Fight.GetDamageNum() + LuaCard.GetCritical(eLuaCard_Attacker) < Fight.GetLoseDamageNum() then __gl_exit = 2; return end
  local need = LuaCard.GetPower(eLuaCard_Attacker) - LuaCard.GetPower(eLuaCard_Target) + 1
  if need <= 0 then __gl_exit = 3; return end
  local shields, sentinel = {}, nil
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetCurrentPosition(i) == ePosition_GenerationZone then __gl_exit = 4; return end
    local id = LuaCardList.GetCardId(i)
    if id ~= -1 and id ~= 4294967295 then
      if LuaCardList.GetWeight(i) > 0 then __gl_exit = 5; return end          -- the AI guards this step: its own answer stands
      if LuaCardList.IsSentinel(i) then sentinel = sentinel or i
      elseif LuaCardList.GetShield(i) > 0 then shields[#shields + 1] = i end
    end
  end
  local pick
  if LuaCard.IsVanguard(eLuaCard_Attacker) then pick = stops({table.unpack(shields)}, need + 5000) end
  pick = pick or stops(shields, need)
  if pick == nil and sentinel then pick = {sentinel} end
  if pick == nil then __gl_exit = 6; return end
  for _, i in ipairs(pick) do LuaCardList.SetWeight(i, 100) end
end

  __gl_exit = 99
local cur = FightLuaUpdate_Guard
if type(cur) == "function" and cur ~= __vgfix_guard_lethal then
  __vgfix_guard_lethal = function(...)
    cur(...)
    pcall(guard_lethal)
  end
  FightLuaUpdate_Guard = __vgfix_guard_lethal
end
