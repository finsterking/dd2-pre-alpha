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
