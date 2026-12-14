-- Hao 60, vintage G CPU deck "Blau" = Mond / Galaxy / Vollmond Blaukluger + Sonne (Nova Grappler; yuyu-tei article 2017-02-09).
-- Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_hao.md): first Stride Sonne (search a Blau G3, Ultimate Break at LB5), GB1 Bustered, Victoplasma
-- when the opponent's damage is high, GB2+ Favorite Champ Victor finisher; restands need cards to discard.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local hand, odmg = PosCardList.GetSize(ePosition_Hand), RFight.GetDamageNum()
  if id == 25120 then return gb == 0 and 95 or 50 end                                 -- Sonne Blaukluger
  if id == 22544 then return (gb >= 1 and cb >= 1) and 85 or 45 end                   -- Meteokaiser Bustered
  if id == 31107 then return (gb >= 2 and cb >= 2 and hand >= 3 and odmg >= 4) and 92 or 20 end   -- Victoplasma
  if id == 25102 then return (gb >= 2 and cb >= 2 and hand >= 3) and 95 or 15 end     -- Favorite Champ, Victor
  if id == 22326 then return (gb >= 2 and cb >= 1) and 70 or 25 end                   -- Meteokaiser Victor
  return 50
end
VGFIX_STRIDE_FIRST = {[25120] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[14753] = true}                                                     -- Mond Blaukluger
