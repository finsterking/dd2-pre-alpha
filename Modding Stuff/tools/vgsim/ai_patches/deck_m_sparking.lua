-- Matt 58, vintage G CPU deck Dragonic Vanquisher "SPARKING" (Narukami, Thunderstrike; Cardfighters Club profile 2017-09-20).
-- Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_matt.md): first Stride VBUSTER (has thunderstrike, so SPARKING's on-stride CB1 also retires+binds),
-- GB1-2 VOLTAGE, GB3 VBUSTER / VMAX ping when the opponent sits at 5; never VOLTAGE as the first Stride.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local odmg, orear = RFight.GetDamageNum(), RFight.GetRearguardNum()
  if id == 25311 then return gb >= 8 and 95 or 1 end                                   -- Closer: GB8
  if id == 24756 then return gb == 0 and 100 or (gb >= 2 and 85 or 60) end             -- VBUSTER
  if id == 22005 then return gb == 0 and 5 or (gb >= 2 and 80 or 90) end               -- VOLTAGE: not first
  if id == 22821 then return (gb >= 2 and cb >= 2 and (odmg >= 5 or (odmg >= 4 and orear == 0))) and 100 or 10 end   -- VMAX ping
  if id == 31303 then return gb >= 2 and 70 or 20 end                                  -- Conquest: needs 2 face-up G
  return 50
end
VGFIX_STRIDE_FIRST = {[24756] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[24758] = true}                                                     -- SPARKING
