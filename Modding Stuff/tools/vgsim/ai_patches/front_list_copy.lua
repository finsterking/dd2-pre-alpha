-- Fix: CheckFrontCircle_G1Over (common function_select_mainphase.lua:706) drops front circles from the GLOBAL
-- FrontCircleList with table.remove while it looks for a front circle whose back circle is free. global_list.lua builds
-- that list once, so over a fight it shrinks from 3 circles to 0: later calls, attacks and guards that read it see
-- fewer circles, and once it is empty the function errors (GetString_Position(nil)). The fix runs the original on a
-- copy and answers 0 (its own "no circle") instead of erroring. Same code for standard and vintage (a bug fix).
local orig = __vgfix_front_orig or CheckFrontCircle_G1Over
__vgfix_front_orig = orig
CheckFrontCircle_G1Over = function(...)
  local real = FrontCircleList
  local copy = {}
  for i, v in ipairs(real) do copy[i] = v end
  FrontCircleList = copy
  local ok, r = pcall(orig, ...)
  FrontCircleList = real
  if not ok then return 0 end
  return r
end
