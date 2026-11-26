-- Blue Wave attack order (Leon's Anger-boil deck, 2026-11-24; notes/ai/leon_anger_boil_research_20261124.md). Wave skills
-- count battles: Anger-boil / its Tetra-boil skill are "2nd battle only", Foivos "3rd only", Tetra-boil stands the vanguard
-- at the end of the 4th (a rear-guard's), Lambros / Sokrates want the 3rd-4th+. Humans: 1st a rear-guard pokes, 2nd the
-- vanguard, 3rd Foivos, 4th a rear-guard, 5th the vanguard again, 6th Foivos again. The AI picks by weight (drawn), so the
-- wanted attacker gets 1000 and every other candidate 1. Only for decks that set VGFIX_WAVE = true.
-- Fight.GetBattleNum() = battles so far this turn (LUA_API.md; no battle is running while the attacker is chosen).
local FOIVOS = {[21107] = true}
local function wave_pick()
  if not VGFIX_WAVE then return end
  local n = Fight.GetBattleNum() + 1
  local vg, foivos, rear, rear_any = nil, nil, nil, nil
  for i = 0, LuaCardList.GetSize() - 1 do
    if LuaCardList.IsVanguard(i) then vg = i
    elseif FOIVOS[LuaCardList.GetCardId(i)] then foivos = foivos or i
    else
      rear_any = rear_any or i
      -- the poke: the rear-guard the AI likes most (its own weight), Foivos kept for the 3rd battle
      if rear == nil or LuaCardList.GetWeight(i) > LuaCardList.GetWeight(rear) then rear = i end
    end
  end
  local want
  if n == 1 or n == 4 then want = rear or (n == 4 and foivos) or nil        -- never the vanguard 1st; 4th = a rear-guard
  elseif n == 2 or n == 5 then want = vg
  elseif n == 3 or n == 6 then want = foivos or (n == 3 and rear) or nil    -- 3rd: Foivos, else a rear-guard (keeps the vg for 5th)
  end
  if want == nil then return end
  for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == want and 1000 or 1) end
end

local cur = FightLuaUpdate_Attacker
if type(cur) == "function" and cur ~= __vgfix_wave_order then
  __vgfix_wave_order = function(...)
    cur(...)
    pcall(wave_pick)
  end
  FightLuaUpdate_Attacker = __vgfix_wave_order
end
