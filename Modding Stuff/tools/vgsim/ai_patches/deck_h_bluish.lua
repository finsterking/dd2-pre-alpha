-- Hao 60, vintage G CPU deck "Blush Flames" (read as Bluish Flame = Gold Paladin Prominence Core Liberators; BCF2015 Nagoya EF
-- 2nd main deck, G zone composed). Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_hao.md): Legion Core + Glare first; Holy Flame strides (each face-up copy calls more); Scourge Point
-- on big call turns; Glorious Reigning Dragon GB2+ finisher.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  if id == 22152 then return cb >= 1 and 95 or 60 end                                -- Holy Flame
  if id == 22674 then return (gb >= 2 and cb >= 1) and 90 or 25 end                  -- Glorious Reigning Dragon
  if id == 31499 then return 70 end                                                   -- Scourge Point Dragon
  if id == 25833 then return cb == 0 and 75 or 55 end                                 -- Solemn Glitter
  return 50
end
VGFIX_STRIDE_FIRST = {[22152] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[17804] = true}                                                     -- Prominence Core
