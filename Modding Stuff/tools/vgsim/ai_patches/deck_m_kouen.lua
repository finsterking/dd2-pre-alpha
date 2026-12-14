-- Matt 58, vintage G CPU deck "Blademaster" = Dragonic Blademaster "Kouen" (Kagero, Dragon Knight build; yuyu-tei staff list
-- 2017-11-29). Read by stride.lua / gguard.lua / gk_ride.lua (listed after this one). Ids as installed (author pool).
-- How humans play it (research_matt.md): Kouen CB1 retire on every Stride; first Stride Accend Grave (or Ziegenburg),
-- then Taiten (retire N), GB3 Ziegenburg restand; Drachma only as the finisher (opponent at 4+, 2 CB, spare Kouen).
local KOUEN = {[25507] = true}
function VGFIX_STRIDE_SCORE(id)
  local cb, soul, gb = Fight.GetCounterNum(), Fight.GetSoulNum(), Fight.GetGbreakNum()
  local odmg, orear = RFight.GetDamageNum(), RFight.GetRearguardNum()
  if id == 25801 then return (gb >= 3 and cb >= 2 and odmg >= 4) and 100 or 1 end     -- Drachma: finisher only
  if id == 25307 then return gb >= 8 and 95 or 1 end                                  -- Blazing Burst: GB8
  if id == 25803 then return 2 end                                                     -- The Purge: needs an Overlord in hand
  if id == 25836 then return gb == 0 and (cb >= 2 and 95 or 60) or 40 end             -- Accend Grave: first Stride
  if id == 23005 then return gb >= 1 and (orear >= 1 and 90 or 60) or 35 end          -- Taiten: retire N from GB1 on
  if id == 25506 then                                                                  -- Ziegenburg: GB3 restand
    if gb >= 2 then return (orear <= 1 and cb >= 1) and 92 or 70 end
    return soul >= 1 and 75 or 40
  end
  return 50
end
VGFIX_STRIDE_FIRST = {[25836] = true, [25506] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = KOUEN
