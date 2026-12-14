-- Hao 60, vintage G CPU deck "Nubatama, hand version" = Stealth Dragon, Shiranui afterimage (G-TCB01; Trigger Capital blog
-- 2017-01-15). No Dominate cards. Read by stride.lua / gguard.lua / gk_ride.lua. Ids as installed (author pool).
-- Human pattern (research_hao.md): 1st Stride Gounrakan vs 3+ rear-guards else Gedatsurakan; Tsukumorakan at GB2 when their
-- hand is 6+ (kill-turn opener); Atagolord when their hand is 4 or less; Shiranui's CB1 on every Stride.
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local ohand, orear = RPosCardList.GetSize(ePosition_Hand), RFight.GetRearguardNum()
  if id == 22211 then return (gb >= 2 and cb >= 2 and ohand >= 6) and 100 or 5 end   -- Tsukumorakan
  if id == 22555 then return orear >= 3 and (gb == 0 and 95 or 80) or 30 end         -- Gounrakan
  if id == 31502 then return gb == 0 and 85 or 55 end                                 -- Gedatsurakan
  if id == 22214 then return gb >= 1 and (ohand <= 4 and 92 or 70) or 40 end          -- Atagolord
  if id == 22232 then return gb >= 1 and 60 or 35 end                                 -- Zaramerakan
  return 50
end
VGFIX_STRIDE_FIRST = {[22555] = true, [31502] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[22215] = true}                                                     -- Stealth Dragon, Shiranui
