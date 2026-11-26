-- Blue Wave drive triggers (Leon's Anger-boil deck, 2026-11-24; research note rule 5): the vanguard's attack is the one the
-- opponent perfect-guards, and Foivos / the re-stood rear-guards still attack after it, so humans put drive-check triggers
-- (critical and power) on a standing Foivos, else on a standing front rear-guard, not on the vanguard. Only for decks that set
-- VGFIX_WAVE = true, only during our vanguard's attack. Steep weights (the game draws): 1000 / 1.
local FOIVOS = {[21107] = true}
local function wave_target()
  if not VGFIX_WAVE then return end
  if not LuaCard.IsExist(eLuaCard_Attacker) or LuaCard.GetSide(eLuaCard_Attacker) == eSide_Rival then return end
  if not LuaCard.IsVanguard(eLuaCard_Attacker) then return end
  local want
  for i = 0, LuaCardList.GetSize() - 1 do
    local pos = LuaCardList.GetCurrentPosition(i)
    local front = pos == ePosition_RearguardCircle_LF or pos == ePosition_RearguardCircle_RF
    if front and LuaCardList.IsStand(i) then
      if FOIVOS[LuaCardList.GetCardId(i)] then want = i break end
      if want == nil or LuaCardList.GetPower(i) > LuaCardList.GetPower(want) then want = i end
    end
  end
  if want == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == want and 1000 or 1) end
end
for _, name in ipairs({"FightLuaUpdate_Power", "FightLuaUpdate_Critical"}) do
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_wave_trig_" .. name] then
    local w = function(...) cur(...) pcall(wave_target) end
    _G["__vgfix_wave_trig_" .. name] = w
    _G[name] = w
  end
end
