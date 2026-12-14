-- Matt 58, vintage G CPU deck "Altmile, the brave build" = Higher Deity Knight, Altmile (Royal Paladin, Brave; yuyu-tei staff
-- list 2018-03-01). Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_matt.md): first Stride Blazing Sword Fides (search a grade 2), then Luminous Hope, finisher
-- Immortal Holy Sword Fides at opponent 4+ with CB; brave = 3 or fewer cards in hand.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local odmg = RFight.GetDamageNum()
  if id == 26404 then return (odmg >= 4 and cb >= 2) and 100 or (gb >= 2 and 55 or 10) end   -- Immortal Holy Sword Fides
  if id == 22673 then return gb == 0 and 95 or 60 end                                 -- Blazing Sword Fides: first Stride
  if id == 25103 then return gb >= 1 and 85 or 40 end                                 -- Luminous Hope
  if id == 24101 then return (gb >= 2 and cb >= 1) and 75 or 30 end                   -- Brave Lancer: GB3 backup finisher
  if id == 25001 then return gb == 0 and 70 or 45 end                                 -- Selfes
  return 50
end
VGFIX_STRIDE_FIRST = {[22673] = true, [25001] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[26406] = true}                                                     -- Higher Deity Knight, Altmile
