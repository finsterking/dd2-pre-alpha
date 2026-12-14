-- Never pay a Stride with grade 0 cards (2026-12-03 watch pass, Matt's Kouen T7: hand Shakur G2, Aermo G1 (sentinel) + 4 grade 0s
-- incl. 2 heals, and the Stride took all six). stride.lua's mark works (stride_probe.py: mark set, its weights in every Cost ask),
-- but its steep() ranks every card: grade 0s (they pay nothing towards grade 3) got 100 / 10 / 1 while the sentinel, needed to
-- finish the payment, ranked last; the game draws by weight and asks again after each pick until grade 3 is paid, so the grade 0s
-- went first. Rule (after stride.lua): in a Stride cost ask, a card whose pay grade is 0 gets weight 0 (the ask only comes when a
-- payment exists, so the grade 1+ cards left still finish it). VGFIX_STRIDE_PLUS2 cards count +2 as in stride.lua.
local function striding()
  if type(Fan) == "table" and Fan.Get then
    local ok, v = pcall(Fan.Get, "vgfix_striding")
    if ok and v then return true end
  end
  local ok, kind = pcall(Ability.GetAbilityKind)
  return (ok and kind == eAbilityKind_Stride) or Command.GetRidePhaseStep() == eRidePhaseStep_Stride
end

local function fix()
  if not striding() then return end
  local any = false
  for i = 0, LuaCardList.GetSize() - 1 do
    local g = LuaCardList.GetGrade(i)
    if VGFIX_STRIDE_PLUS2 and VGFIX_STRIDE_PLUS2[LuaCardList.GetCardId(i)] then g = g + 2 end
    if g > 0 and LuaCardList.GetWeight(i) > 0 then any = true end
  end
  if not any then return end                       -- stride.lua cleared the list (paid) or nothing else can pay: leave it
  for i = 0, LuaCardList.GetSize() - 1 do
    local g = LuaCardList.GetGrade(i)
    if VGFIX_STRIDE_PLUS2 and VGFIX_STRIDE_PLUS2[LuaCardList.GetCardId(i)] then g = g + 2 end
    if g <= 0 then LuaCardList.SetWeight(i, 0) end
  end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_stride_nozero then
  __vgfix_stride_nozero = function(...)
    local r = table.pack(cur(...))
    pcall(fix)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Cost = __vgfix_stride_nozero
end
