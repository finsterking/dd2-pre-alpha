-- Play set orders. make_ai_table.py rows a grade 1 order with 0 shield like a perfect guard (NCall 0), so the generic
-- main phase (Common_MainPhase: the highest-weighted card in hand; an order there = PlayOrder) never plays a set order:
-- Tristen (recipe 294) held Machineries Factory all fight in every traced game (2026-11-08). This gives every set order
-- in the main-phase list a call weight when its table weight is 0, so it is played before the calls (it costs nothing).
local W = VGFIX_SET_ORDER_WEIGHT or 40
local cur = MainPhaseUseCardSelect_Special
if type(cur) == "function" and cur ~= __vgfix_set_order_wrapper then
  __vgfix_set_order_wrapper = function(targetEnum, targetIdx, ...)
    cur(targetEnum, targetIdx, ...)
    pcall(function()
      if LuaCardList.GetCardKind(targetIdx) == eCardKind_Order and LuaCardList.GetOrderKind(targetIdx) == 3
         and LuaCardList.GetWeight(targetIdx) <= 0 then
        LuaCardList.SetWeight(targetIdx, W)
      end
    end)
  end
  MainPhaseUseCardSelect_Special = __vgfix_set_order_wrapper
end
