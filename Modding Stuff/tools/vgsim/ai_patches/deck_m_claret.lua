-- Matt 58, vintage G CPU deck "Claret Sword" = Supremacy Dragon, Claret Sword Dragon Revolt (Shadow Paladin, Ritual;
-- Cardfighters Club profile 2017-09-05). Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_matt.md): Helheim from the first Stride, Carnivore when the opponent has 2+ rear-guards,
-- Phantom Blaster "Diablo" (needs 2+ face-up) / Dragstrider Luard (Ritual 7) to finish; Spectral Diablo / Irgahn Vert last.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local odmg, orear = RFight.GetDamageNum(), RFight.GetRearguardNum()
  local rear = Fight.GetRearguardNum()
  if id == 25304 then return gb >= 8 and 95 or 1 end                                    -- Irgahn Vert: GB8
  if id == 24755 then return gb == 0 and 90 or 75 end                                   -- Helheim
  if id == 22961 then return orear >= 2 and (gb == 0 and 92 or 70) or 30 end           -- Carnivore Dragon
  if id == 31451 then return (gb >= 2 and cb >= 1 and rear >= 3 and odmg >= 3) and 100 or 20 end   -- Phantom Blaster "Diablo"
  if id == 24751 then return (gb >= 2 and rear >= 2 and odmg >= 3) and 88 or 15 end    -- Dragstrider Luard (Ritual 7)
  if id == 25101 then return (gb >= 1 and cb >= 1) and 65 or 20 end                    -- Ogma
  if id == 22324 then return 10 end                                                      -- Spectral Blaster "Diablo"
  return 50
end
VGFIX_STRIDE_FIRST = {[24755] = true, [22961] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[24764] = true}                                                      -- Claret Sword Dragon Revolt

VGFIX_RITUAL = true                                                                      -- pick_fix.lua: grade 1s in the drop count (Ritual)
