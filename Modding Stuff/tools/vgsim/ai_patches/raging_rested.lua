-- Revenger, Raging Form Dragon (BT12/001, id 14201) #0, vintage deck 170 (AI 0099): retire three rear-guards at the end
-- of the vanguard's battle to ride another Raging Form as stand (+10000). The CPU attacks with its vanguard first, so the
-- rear-guards it retires had not attacked yet. Use it only when three rear-guards have already attacked (are rested).
local function rested_rear()
  local n = 0
  for _, pos in ipairs({ePosition_RearguardCircle_LF, ePosition_RearguardCircle_RF, ePosition_RearguardCircle_LB,
                        ePosition_RearguardCircle_CB, ePosition_RearguardCircle_RB}) do
    if PosCardList.GetSize(pos) > 0 and PosCardList.IsRest(pos, 0) then n = n + 1 end
  end
  return n
end

local cur = FightLuaUpdate_AutoAbility
if type(cur) == "function" and cur ~= __vgfix_raging_wrapper then
  __vgfix_raging_wrapper = function(...)
    cur(...)
    pcall(function()
      for i = 0, AbilityList.GetSize() - 1 do
        if AbilityList.GetCardId(i) == 14201 and AbilityList.GetAbilityIdx(i) == 0 and rested_rear() < 3 then
          AbilityList.SetWeight(i, 0)
          AbilityList.SetWeightAbility(i, 0)
        end
      end
    end)
  end
  FightLuaUpdate_AutoAbility = __vgfix_raging_wrapper
end
