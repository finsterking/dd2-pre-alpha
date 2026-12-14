-- Tristen 59, vintage G CPU deck "Battle Sisters" = Battle Sister, Florentine (Oracle Think Tank; Taylor Tanba, BCS 2017
-- Autumn Honolulu champion). Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_tristen.md): first Stride Ichikishima (draw 2), then Stollen; Ichikishima's Oracle lock at GB3
-- with 5+ cards in hand; Miroir alternative finisher.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local hand = PosCardList.GetSize(ePosition_Hand)
  if id == 24754 then return gb == 0 and 95 or ((gb >= 2 and hand >= 5) and 92 or 60) end   -- Ichikishima
  if id == 24753 then return gb >= 1 and (cb >= 1 and 90 or 60) or 40 end                   -- Stollen
  if id == 24260 then return (gb >= 2 and cb >= 1) and 75 or 30 end                         -- Miroir
  if id == 25326 then return gb >= 8 and 95 or 1 end                                         -- Lozenge Magus Apex: GB8
  return 50
end
VGFIX_STRIDE_FIRST = {[24754] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[24762] = true}                                                     -- Battle Sister, Florentine
