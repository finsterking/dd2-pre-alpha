-- Tristen 59, vintage G CPU deck "Big Belly" = Amazing Professor, Bigbelly (Great Nature). List = user's pick 2026-12-02:
-- official recipe BSF2018_GR_3 (Bushiroad Spring Fest 2018 Athens, 3rd team, "Fat Koalas"). Read by stride.lua / gguard.lua /
-- gk_ride.lua. Ids as installed (author pool).
-- Stride plan: Omniscience Dragon Balaurl (4 copies) is the main Stride, Managarmr from GB1 (two RGs +4000 with 2+ face-up),
-- the single Omniscience Dragons as variety, Sahasrara Veera only at GB8. G guardians: Sankalpa, Kundalini, Spangled, Ardillo.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  if id == 25323 then return gb >= 8 and 98 or 1 end                                 -- Sahasrara Veera: GB8
  if id == 26003 then return 95 end                                                   -- Omniscience Dragon, Balaurl
  if id == 31307 then return (gb >= 1 and cb >= 1) and 90 or 45 end                  -- Omniscience Dragon, Managarmr
  if id == 23303 then return gb >= 1 and 70 or 40 end                                 -- Omniscience Dragon, Afanc
  if id == 24253 or id == 24286 or id == 24268 then return 55 end                     -- Fernyiges / Kieltimka / Al-mi-raj
  return 50
end
VGFIX_STRIDE_FIRST = {[26003] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[26007] = true}                                                     -- Amazing Professor, Bigbelly
