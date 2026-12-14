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
