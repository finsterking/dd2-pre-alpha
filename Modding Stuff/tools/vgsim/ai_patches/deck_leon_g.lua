-- Leon Soryu's vintage G CPU deck "Anger-boil" (Aqua Force, Blue Wave; 2026-11-24, notes/ai/leon_anger_boil_research_20261124.md).
-- Card ids as installed (Tristen's pack). Read by stride.lua / gguard.lua / gk_ride.lua (listed after this one).
-- How humans play it: ride Anger-boil; first Stride = a cheap G unit (no Generation Break yet); from GB1 on, Tetra-boil on
-- Anger-boil (its GB2 skill flips a second Tetra-boil: two Tetra-boil turns per game); Lambros (4th battle) as the finisher.
-- Christos wants the vanguard to attack FIRST (Wave-1st), against Anger-boil's 2nd: last pick.
local ANGER = {[21103] = true}
local BLUE_WAVE_VG = {[21103] = true, [14838] = true}       -- Anger-boil, Tetra-drive
function VGFIX_STRIDE_SCORE(id)
  local cb, gb = Fight.GetCounterNum(), Fight.GetGbreakNum()
  local heart = PosCardList.GetCardId(ePosition_VanguardCircle, 0)
  if id == 21102 then                                                    -- Tetra-boil: GB2 + CB1, flips another Tetra-boil
    if gb >= 1 and cb >= 1 then return ANGER[heart] and 100 or (BLUE_WAVE_VG[heart] and 85 or 40) end
    return 15
  end
  if id == 31306 then return gb >= 1 and 70 or 40 end                    -- Lambros: 4th battle, two rear-guards stand
  if id == 31061 then return gb == 0 and 90 or 30 end                    -- Tidal Bore: cheap first Stride
  if id == 22955 then return gb == 0 and 80 or 45 end                    -- Commander Thavas
  if id == 31515 then return cb >= 1 and 60 or 35 end                    -- Sokrates: 3rd battle+, CB1 +5000
  if id == 22822 then return gb >= 2 and 65 or 20 end                    -- Wailing Thavas: GB2 / GB3
  if id == 22563 then return 10 end                                      -- Christos: Wave-1st, fights Anger-boil
  return 50
end
VGFIX_STRIDE_FIRST = {[31061] = true, [22955] = true, [31515] = true}   -- no face-up G card yet
VGFIX_STRIDE_KEEP = {[21107] = true}                                     -- Foivos is the 3rd battle: not a Stride cost
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[21103] = true}                                      -- the grade 3 to ride (gk_ride.lua)
VGFIX_WAVE = true                                                         -- wave_order.lua: count battles
