-- Ishtar's cost flips an Ishtar (2026-12-03 watch pass, Tristen's Fenrir: "Ishtar#2 pays SB 3, turn N face-down cards of the zone face
-- up ... power +3000 -> nothing", 13-17 times in 20 fights). Goddess of Investigation, Ishtar (G-BT11/004): "[SB3 & choose a face down
-- card from your G zone, turn it face up] ... choose up to the same number of your units as the number of face up Ishtar in your G zone"
-- - the Ishtar on the vanguard circle does not count, so on the first Ishtar Stride the flip must be ANOTHER Ishtar or the SB3 buys
-- nothing (research_fenrir_combo.md, Q4084). Rule: in Ishtar's cost pick from the G zone, Ishtar copies first (steep weights).
local ISHTAR = 25504

local function fix()
  if LuaCard.GetCardId(eLuaCard_AbilityPlayer) ~= ISHTAR then return end
  local n, any = LuaCardList.GetSize(), false
  for i = 0, n - 1 do
    if LuaCardList.GetCurrentPosition(i) ~= ePosition_GenerationZone then return end
    if LuaCardList.GetCardId(i) == ISHTAR then any = true end
  end
  if not any then return end
  for i = 0, n - 1 do LuaCardList.SetWeight(i, LuaCardList.GetCardId(i) == ISHTAR and 1000 or 1) end
end

local cur = FightLuaUpdate_Cost
if type(cur) == "function" and cur ~= __vgfix_ishtar_flip then
  __vgfix_ishtar_flip = function(...)
    local r = table.pack(cur(...))
    pcall(fix)
    return table.unpack(r, 1, r.n)
  end
  FightLuaUpdate_Cost = __vgfix_ishtar_flip
end
