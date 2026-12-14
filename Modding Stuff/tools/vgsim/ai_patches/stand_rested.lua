-- Stand trigger: stand a RESTED front unit (2026-11-24, coach on Leon 720: "trigger effect to FL (standing), better FR
-- (rested)" x5). Standing a unit that has not attacked yet wastes the trigger. Rule: if a rested front-row unit (FL / FR,
-- or the vanguard) is in the list, the one with the most power gets 1000 and the rest 0; rear-guards before the vanguard.
-- No rested unit = the AI decides.
-- 2026-12-04 crash fix (Matt Kouen 6728, output/crash_20261204_0858): the game runs this file again in the SAME Lua state on
-- every think, and AI 0099 never redefines this hook, so the old `cur = FightLuaUpdate_StandTrigger` wrapped the last think's
-- wrapper: one more layer per think (52-233 deep in the log). Now the hook as it was on the first run is wrapped, once per state.
-- The game's own Common_StandTrigger throws on some lists (function_trigger.lua:736, SetWeight nil): pcall, and if nothing ends
-- up weighted every entry gets 1, so the game always gets an answer.
-- shortcut: assumes the AI's game chunk does not define FightLuaUpdate_StandTrigger itself (true for every base-0099 AI);
-- one that does would keep its first-run copy.
__vgfix_stand_base = __vgfix_stand_base or FightLuaUpdate_StandTrigger
local cur = __vgfix_stand_base
if type(cur) == "function" then
  __vgfix_stand_rested = function(...)
    pcall(cur, ...)
    pcall(function()
      local best, best_s
      for i = 0, LuaCardList.GetSize() - 1 do
        local pos = LuaCardList.GetCurrentPosition(i)
        local front = pos == ePosition_RearguardCircle_LF or pos == ePosition_RearguardCircle_RF
        if (front or pos == ePosition_VanguardCircle) and not LuaCardList.IsStand(i) then
          local s = (front and 1000000 or 0) + LuaCardList.GetPower(i)
          if best == nil or s > best_s then best, best_s = i, s end
        end
      end
      if best == nil then return end
      for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, i == best and 1000 or 0) end
    end)
    pcall(function()
      local n, sum = LuaCardList.GetSize(), 0
      for i = 0, n - 1 do sum = sum + math.max(0, LuaCardList.GetWeight(i)) end
      if sum == 0 then for i = 0, n - 1 do LuaCardList.SetWeight(i, 1) end end
    end)
  end
  FightLuaUpdate_StandTrigger = __vgfix_stand_rested
end
