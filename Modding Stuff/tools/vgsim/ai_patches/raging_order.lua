-- Revenger, Raging Form Dragon (BT12/001 id 14201, BT12/S01 id 14401) #0, vintage deck 170 (Ren / Taiji): at the end of
-- the vanguard's battle it retires three rear-guards to ride another Raging Form as stand. Testers 2026-11-15: the CPU
-- swung one rear-guard, then the vanguard, then retired its whole front row, so the other rear-guard never attacked.
-- 1. Attacker: while the ability is ready, every front rear-guard that can attack goes before the vanguard.
-- 2. Cost: retire rear-guards that already attacked (rested), then standing back-row ones, front attackers last.
local RAGING = {[14201] = true, [14401] = true}
local REARS = {ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
               ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}

local function raging_ready()
  if not RAGING[PosCardList.GetCardId(ePosition_VanguardCircle, 0)] or Fight.GetDamageNum() < 4 then return false end
  local rears = 0
  for _, pos in ipairs(REARS) do rears = rears + PosCardList.GetSize(pos) end
  if rears < 3 then return false end
  for i = 0, PosCardList.GetSize(ePosition_Hand) - 1 do
    if RAGING[PosCardList.GetCardId(ePosition_Hand, i)] then return true end
  end
  return false
end

local atk = FightLuaUpdate_Attacker
if type(atk) == "function" and atk ~= __vgfix_raging_order then
  __vgfix_raging_order = function(...)
    atk(...)
    pcall(function()
      if not raging_ready() then return end
      local vw
      for i = 0, LuaCardList.GetSize() - 1 do
        if LuaCardList.IsVanguard(i) then vw = LuaCardList.GetWeight(i) end
      end
      if not vw or vw <= 0 then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        if not LuaCardList.IsVanguard(i) and LuaCardList.GetWeight(i) <= vw then LuaCardList.SetWeight(i, vw + 1) end
      end
    end)
  end
  FightLuaUpdate_Attacker = __vgfix_raging_order
end

local cost = FightLuaUpdate_Cost
if type(cost) == "function" and cost ~= __vgfix_raging_cost then
  __vgfix_raging_cost = function(...)
    cost(...)
    pcall(function()
      if not RAGING[LuaCard.GetCardId(eLuaCard_AbilityPlayer)] or Ability.GetAbilityIndex() ~= 0 then return end
      for i = 0, LuaCardList.GetSize() - 1 do
        local pos = LuaCardList.GetCurrentPosition(i)
        local front = pos == ePosition_RearguardCircle_LF or pos == ePosition_RearguardCircle_RF
        LuaCardList.SetWeight(i, LuaCardList.IsRest(i) and 100 or (front and 1 or 50))
      end
    end)
  end
  FightLuaUpdate_Cost = __vgfix_raging_cost
end
