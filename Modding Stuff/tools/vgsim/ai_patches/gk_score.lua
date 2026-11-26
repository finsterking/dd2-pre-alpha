-- NOT SHIPPED (2026-11-23 A/B: mirror 54 % vs 64 %, field 57 % vs 73 %; main-phase half alone 52 % / 57 %, skill half alone 66 % / 77 % = noise).
-- GoldenKnight (Tristen 297) scoring table, fitted on the look-ahead player's choices (vgsim/gk_learn.py + gk_fit.py,
-- 2026-11-23). Main phase: when our AI is about to end its main phase (SelectMainPhase answers Move with no move and
-- no card weighted), a weighted sum over the board says whether one more call beats ending; then one card is called
-- (trigger grade 0, then grade 1, sentinel last; a grade 2+ only to an empty front circle) to an empty circle, else over
-- the weakest back-row unit. Only table lookups and sums: no search (the game builds a fresh Lua state per decision).
-- Weights: raw units (powers / shields in thousands). Shared steering globals with boost_vanguard.lua's Call hooks.
local W = { b = -4.696, efront = 0.770, eback = 0.252, hand = 0.264, dmg = -0.069, odmg = 0.389, vgrade = 0.954, hg3 = 0.425,
            hshield = 0.023, hsent = -0.037, cb = 0.248, soul = -0.008 }
-- skills, [card id] = {[ability index] = use?}: only rows the look-ahead agreed on in both the fit and the check seeds
-- (G-BT07/004 #1: mean gap -2.0 / -13.9 -> skip; G-FC03/029 #0: +1.3 / +2.1, our AI skipped half -> use)
local AB = { [23004] = { [1] = false }, [22570] = { [0] = true } }
local FRONT = { ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF }
local BACK = { ePosition_RearguardCircle_LB, ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB }

local function feats()
  local H = ePosition_Hand
  local f = { efront = 0, eback = 0, hand = PosCardList.GetSize(H), dmg = Fight.GetDamageNum(), odmg = RFight.GetDamageNum(),
              vgrade = PosCardList.GetGrade(ePosition_VanguardCircle, 0), hg3 = 0, hshield = 0, hsent = 0, soul = Fight.GetSoulNum() }
  f.cb = f.dmg - Fight.GetCounterChargeNum()
  for _, p in ipairs(FRONT) do if PosCardList.GetSize(p) == 0 then f.efront = f.efront + 1 end end
  for _, p in ipairs(BACK) do if PosCardList.GetSize(p) == 0 then f.eback = f.eback + 1 end end
  for j = 0, f.hand - 1 do
    if PosCardList.IsSentinel(H, j) then f.hsent = f.hsent + 1 else f.hshield = f.hshield + PosCardList.GetShield(H, j) / 1000 end
    if PosCardList.GetGrade(H, j) == 3 then f.hg3 = f.hg3 + 1 end
  end
  return f
end

local function pick(f)
  local vg = PosCardList.GetGrade(ePosition_VanguardCircle, 0)
  local best, bs
  for i = 0, LuaCardList.GetSize() - 1 do
    local id, g = LuaCardList.GetCardId(i), LuaCardList.GetGrade(i)
    if id ~= 4294967295 and id ~= -1 and LuaCardList.GetCurrentPosition(i) == ePosition_Hand and g <= vg
        and (g <= 1 or f.efront > 0) and Command.IsExistCatdInMainPhaseCardList(eMainPhaseSelect_Call, id) then
      local s = (g == 0 and LuaCardList.GetTriggerKind(i) ~= 0) and 400 or (g == 1 and not LuaCardList.IsSentinel(i)) and 300
                or LuaCardList.IsSentinel(i) and 100 or 200
      if best == nil or s > bs then best, bs = id, s end
    end
  end
  return best
end

local function wrap(name, after)
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_gks_" .. name] then
    local w = function(...) cur(...) pcall(after) end
    _G["__vgfix_gks_" .. name] = w
    _G[name] = w
  end
end

wrap("FightLuaUpdate_SelectMainPhase", function()
  __vgfix_gks_call = nil
  if __vgfix_call_bc then return end                                      -- boost_vanguard already calls a booster
  if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
  if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
  end
  local f = feats()
  local e = W.b
  for k, v in pairs(f) do e = e + (W[k] or 0) * v end
  if VGFIX_GKS_DUMP then VGFIX_GKS_DUMP(f, e) end                        -- vgsim parity check only
  if e <= 0 then return end
  local id = pick(f)
  if id == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do
    LuaCardList.SetWeight(i, LuaCardList.GetCardId(i) == id and 1000 or 0)
  end
  __vgfix_gks_call = id
  Command.SelectMainPhaseType(eMainPhaseSelect_Call)
end)

wrap("FightLuaUpdate_Call_Card", function()
  if not __vgfix_gks_call then return end
  local done = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local hit = not done and LuaCardList.GetCardId(i) == __vgfix_gks_call
    LuaCardList.SetWeight(i, hit and 1000 or 0)
    if hit then done = true end
  end
end)

wrap("FightLuaUpdate_Call_Position", function()
  if not __vgfix_gks_call then return end
  -- empty circle first (front for grade 2+), else over the weakest back-row unit
  local g = LuaCard.GetGrade(eLuaCard_TmpCallCard)
  local best, bs
  for i = 0, PosList.GetSize() - 1 do
    local p = PosList.Get(i)
    local front = p == ePosition_RearguardCircle_LF or p == ePosition_RearguardCircle_RF
    local s
    if PosCardList.GetSize(p) == 0 then s = 100000 + ((front == (g >= 2)) and 50000 or 0)
    elseif not front and g <= 1 then s = 50000 - PosCardList.GetPower(p, 0) / 1000
    else s = -1 end
    if s >= 0 and (best == nil or s > bs) then best, bs = i, s end
  end
  if best == nil then return end
  for i = 0, PosList.GetSize() - 1 do PosList.SetWeight(i, i == best and 1000 or 0) end
  __vgfix_gks_call = nil
end)

-- skills: the waiting AUTO's weight (a lone one is dropped at weight 0) and the "pay this cost?" window
wrap("FightLuaUpdate_AutoAbility", function()
  for i = 0, AbilityList.GetSize() - 1 do
    local r = AB[AbilityList.GetCardId(i)]
    local use = r and r[AbilityList.GetAbilityIdx(i)]
    if use ~= nil then AbilityList.SetWeight(i, use and 1000 or 0) end
  end
end)

wrap("FightLuaUpdate_SelectWindow", function()
  local r = AB[LuaCard.GetCardId(eLuaCard_AbilityPlayer)]
  local use = r and r[Ability.GetAbilityIndex()]
  if use ~= nil then Command.SetIndex(use and 0 or 1) end              -- index 0 = yes
end)
