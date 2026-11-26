-- Per-card ability rules (by card id, so other decks on the same AI file are untouched; a rule that errors falls back
-- to the game's own answer). The table VGFIX_RULES comes from the patch before this one (a deck's rule file):
--   yes    = {[card id] = {[ability index] = true}}  AUTO abilities with a cost / "you may": always use when offered
--   no     = {[card id] = {[ability index] = true}}  AUTO abilities: never
--   act_no = {[card id] = {[ability index] = true}}  ACT abilities: never (the main phase picks something else)
--   act_yes = {[card id] = {[ability index] = true}} ACT abilities: when the CPU would end its main phase and one is
--             offered, it plays that ACT (once per offer; costs and 1/Turn limits still apply)
-- Same mechanism as the AI 0099 rules (tools/mod_pipeline/ai_debug.py: allowed / gate).
local R = VGFIX_RULES or {}
local function has(t, id, idx) return t and t[id] and t[id][idx] end

local function gate(name, list)
  local cur = _G[name]
  if type(cur) ~= "function" or cur == _G["__vgfix_gate_" .. name] then return end
  local g = function(cardEnum, cardIdx, abilityIdx, ...)
    local ok, banned = pcall(function() return has(list, AbilityList.GetCardId(cardIdx), abilityIdx) end)
    if ok and banned then
      AbilityList.SetWeightAbility(cardIdx, 0)
      return false
    end
    return cur(cardEnum, cardIdx, abilityIdx, ...)
  end
  _G["__vgfix_gate_" .. name] = g
  _G[name] = g
end
gate("AutoAbility_Special", R.no)
gate("StartupAbility_Special", R.act_no)

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_auto_wrapper then
  __vgfix_auto_wrapper = function(...)
    cur(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
        if has(R.yes, id, idx) then
          AbilityList.SetWeight(i, 100)
          AbilityList.SetWeightAbility(i, 1)
        elseif has(R.no, id, idx) then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_auto_wrapper
end

-- act_yes: the main phase is about to end (SelectMainPhase answers Move with nothing weighted and no move planned)
if R.act_yes and next(R.act_yes) then
  if not rawget(Command, "__vgfix_type") then
    local set = Command.SelectMainPhaseType
    rawset(Command, "__vgfix_type", true)
    Command.SelectMainPhaseType = function(t, ...)
      __vgfix_main_type = t
      return set(t, ...)
    end
  end
  local smp = FightLuaUpdate_SelectMainPhase
  if type(smp) == "function" and smp ~= __vgfix_actyes_smp then
    __vgfix_actyes_smp = function(...)
      __vgfix_main_type = nil
      smp(...)
      __vgfix_act_pick = nil
      pcall(function()
        if __vgfix_main_type ~= nil and __vgfix_main_type ~= eMainPhaseSelect_Move then return end
        if Gro_CallPos ~= nil and Gro_CallPos ~= ePosition_None then return end
        for i = 0, LuaCardList.GetSize() - 1 do
          if LuaCardList.GetWeight(i) > 0 and LuaCardList.GetCardId(i) ~= 4294967295 then return end
        end
        for i = 0, AbilityList.GetSize() - 1 do
          local id, idx = AbilityList.GetCardId(i), AbilityList.GetAbilityIdx(i)
          if has(R.act_yes, id, idx) then
            __vgfix_act_pick = {id, idx}
            Command.SelectMainPhaseType(eMainPhaseSelect_Startup)
            return
          end
        end
      end)
    end
    FightLuaUpdate_SelectMainPhase = __vgfix_actyes_smp
  end
  local sa = FightLuaUpdate_StartupAbility
  if type(sa) == "function" and sa ~= __vgfix_actyes_sa then
    __vgfix_actyes_sa = function(...)
      sa(...)
      pcall(function()
        if not __vgfix_act_pick then return end
        local done = false
        for i = 0, AbilityList.GetSize() - 1 do
          local hit = not done and AbilityList.GetCardId(i) == __vgfix_act_pick[1]
            and AbilityList.GetAbilityIdx(i) == __vgfix_act_pick[2]
          AbilityList.SetWeight(i, hit and 100 or 0)
          AbilityList.SetWeightAbility(i, hit and 1 or 0)
          if hit then done = true end
        end
        __vgfix_act_pick = nil
      end)
    end
    FightLuaUpdate_StartupAbility = __vgfix_actyes_sa
  end
end

