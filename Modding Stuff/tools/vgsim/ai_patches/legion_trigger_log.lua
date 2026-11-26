-- DIAGNOSTIC (2026-11-12, user: Misaki "gave all her triggers to the mate and that dont effect the vgs crit"): after the game's own
-- Critical / Power / StandTrigger hooks have weighted the trigger targets, write the candidate list to vgdd2_ai_debug.log (next to the exe):
-- id, position, unit id / kind, power, critical, weight. Changes no weight. Skipped inside vgsim (it has __vgsim_call), so hunts do not write files.
-- Read the log after a fight in which she revealed a trigger with a Legion pair on her vanguard circle, then write the real leader-first rule.
if __vgsim_call ~= nil or not io then return end

local function field(fn, i)
  local f = LuaCardList and LuaCardList[fn]
  if not f then return "-" end
  local ok, v = pcall(f, i)
  return ok and tostring(v) or "err"
end

local function dump(hook)
  local ok = pcall(function()
    local log = io.open("vgdd2_ai_debug.log", "a")
    if not log then return end
    local n = LuaCardList.GetSize()
    log:write("TRIGLOG ", hook, " n=", tostring(n), " triggerKind=", tostring(Fight.GetTrrigerCheckTriggerKind and Fight.GetTrrigerCheckTriggerKind() or "-"), "\n")
    for i = 0, n - 1 do
      log:write("  [", i, "] id=", field("GetCardId", i), " pos=", field("GetCurrentPosition", i), " unit=", field("GetUnitId", i),
                " ukind=", field("GetUnitKind", i), " side=", field("GetSide", i), " pow=", field("GetPower", i), " crit=", field("GetCritical", i),
                " dominate=", field("IsDominate", i), " w=", field("GetWeight", i), "\n")
    end
    log:flush()
    log:close()
  end)
end

for _, hook in ipairs({"Critical", "Power", "StandTrigger"}) do
  local name = "FightLuaUpdate_" .. hook
  local cur = _G[name]
  if type(cur) == "function" and cur ~= _G["__vgfix_triglog_" .. name] then
    local w = function(...)
      local r = cur(...)
      dump(hook)
      return r
    end
    _G["__vgfix_triglog_" .. name] = w
    _G[name] = w
  end
end
