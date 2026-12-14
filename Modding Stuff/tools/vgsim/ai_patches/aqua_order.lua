-- Aqua Force battle count (user 2026-12-03 watching Leon: "leon needs to learn to multi attack and play towards getting his numbers high
-- with effects that switch positions even if they don't hit"). Leon 720 / 721 ended turns with front units standing because they
-- could not hit (scan: 0.8 per fight), attacked with the vanguard whenever, and boosted the Storm Rider opener. Their cards count
-- battles: Maelstrom +5000 and draw + retire "if it is the fourth battle or more", Algos draws on a 4th+ battle hit, the Storm Riders
-- (Diamantes / Basil / Eugen) get +2000 in the FIRST battle and then swap with the unit behind them, Tetra-drive gets its restand
-- only when the vanguard is the SECOND battle, Tidal Assault / Benedict stand again after attacking a vanguard.
-- A player's turn (720): 1st a Storm Rider unboosted (the unit behind stays standing and comes forward), 2nd that unit, 3rd the other
-- column, 4th Maelstrom boosted. (721): 1st a restanding rear-guard, 2nd Tetra-drive, then the rest. Every unit attacks, hit or not.
-- Deck file: VGFIX_AQUA = {vc = battle no. for the vanguard, more = true ("that battle or later"), first = {[id] = true} (open
-- with it, no boost), restand = {[id] = true} (attack early: they stand again)}. Not with wave_order (722 has its own plan).
local function attacker()
  local A = VGFIX_AQUA
  if not A then return end
  local n = Fight.GetBattleNum() + 1
  local nf = n == 1 and A.no_first or {}                  -- units that must not open (a Storm Rider's forced swap breaks its column)
  local vg, first, re, rear, rears, others = nil, nil, nil, nil, 0, 0
  for i = 0, LuaCardList.GetSize() - 1 do
    local id = LuaCardList.GetCardId(i)
    if LuaCardList.IsVanguard(i) then vg = i
    else
      rears = rears + 1
      if not nf[id] then others = others + 1 end
      if A.first and A.first[id] and first == nil then first = i end
      if A.restand and A.restand[id] and re == nil then re = i end
      if not nf[id] and (rear == nil or LuaCardList.GetWeight(i) > LuaCardList.GetWeight(rear)) then rear = i end
    end
  end
  if A.lb and Fight.GetDamageNum() < A.lb then           -- the vanguard's battle skill is not on yet: the AI's own order, but
    for i = 0, LuaCardList.GetSize() - 1 do               -- every unit attacks, and no no_first unit opens while another can
      local w = math.max(1, LuaCardList.GetWeight(i))
      if nf[LuaCardList.GetCardId(i)] and (others > 0 or vg) and not LuaCardList.IsVanguard(i) then w = 1 end
      LuaCardList.SetWeight(i, w)
    end
    return
  end
  local want
  if vg and (n == A.vc or (A.more and n >= A.vc) or rears == 0) then want = vg
  elseif n == 1 and first then want = first
  else want = re or rear or vg end
  if want == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == want and 1000 or 1) end   -- everyone attacks
end

local function booster()                                -- the first-battle Storm Rider opens alone: its swap partner stays up
  local A = VGFIX_AQUA
  if not (A and A.first and Fight.GetBattleNum() == 0) then return end
  if A.first[LuaCard.GetCardId(eLuaCard_TmpAttacker)] then
    for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 0) end
  end
end

local function target()                                 -- every battle-count skill here says "attacks a vanguard"
  if not VGFIX_AQUA then return end
  local vc
  for i = 0, LuaCardList.GetSize() - 1 do if LuaCardList.IsVanguard(i) then vc = i end end
  if vc == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == vc and 1000 or 0) end
end

for name, fn in pairs({FightLuaUpdate_Attacker = attacker, FightLuaUpdate_Booster = booster, FightLuaUpdate_Target = target}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_aqua_" .. name] then
    local w = function(...) cur(...) pcall(fn) end
    _G["__vgfix_aqua_" .. name] = w
    _G[name] = w
  end
end
