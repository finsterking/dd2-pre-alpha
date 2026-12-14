-- Tristen 59, vintage G CPU deck "Fenrir" = Mythic Beast, Fenrir (Genesis soul engine; Hank Hwang, BCS 2017 Autumn Texas
-- champion). Read by stride.lua / gguard.lua / gk_ride.lua / ability_rules.lua / fenrir_engine.lua. Ids as installed.
-- v2 2026-12-02 from research_fenrir_combo.md (user: "fenrir is a combo deck ... research before training"): Stride EVERY
-- turn (Fenrir's SC3 + call-back only exist on a Stride turn); 1st Ishtar, GB1+ Vanargandr with 6 soul after the SC3,
-- Hellsky with a CB, Doom Brace when the soul is low, Pallas Athena at GB8; Skoll pays a Stride alone (grade +2).
local ISHTAR, VANA, HELL, DOOM, PALLAS, SEBREEZE = 25504, 31746, 22671, 31500, 25306, 22590
function VGFIX_STRIDE_SCORE(id)
  local soul, gb, cb = Fight.GetSoulNum() + 3, Fight.GetGbreakNum(), Fight.GetCounterNum()   -- Fenrir adds SC3 at the Stride
  local rear = Fight.GetRearguardNum()
  if id == PALLAS then return (gb >= 7 and soul >= 3) and 100 or 1 end
  if id == VANA then return (gb >= 1 and soul >= 6) and 95 or 30 end
  if id == ISHTAR then return gb == 0 and 98 or (soul >= 3 and 70 or 40) end
  if id == HELL then return (gb >= 1 and cb >= 1) and 75 or 35 end
  if id == DOOM then return (soul <= 5 and rear >= 2) and 80 or 40 end                       -- soul <= 2 before the SC3
  if id == SEBREEZE then return 10 end
  return 50
end
VGFIX_STRIDE_FIRST = {[ISHTAR] = true}
VGFIX_STRIDE_PLUS2 = {[31774] = true}                                                     -- Skoll: grade +2 while paying
VGFIX_STRIDE_KEEP = {[25515] = true, [25354] = true}                                       -- Kibitsuhime, Laurier (heal)
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[31747] = true}                                                        -- Mythic Beast, Fenrir
VGFIX_FENRIR = true                                                                         -- fenrir_engine.lua
-- ride preference among same-grade choices (fenrir_engine.lua): Gelgja / Grappa / Valencia go to the soul by riding
VGFIX_RIDE_PREF = {[22729] = 3, [17371] = 2, [31774] = -5, [25515] = -6, [17368] = 4, [22727] = 0, [22699] = -1,
                   [31756] = -1, [31747] = 5, [25514] = 1, [17366] = -4}
-- ability gates (ability_rules.lua): Shiroma's ACT sends it to the deck for nothing; Leyding #1 (into soul, free call-back)
-- and Gelgja #1 (restand + SC2 from the soul) are played before the main phase ends
VGFIX_RULES = {act_no = {[31821] = {[0] = true}}, act_yes = {[31817] = {[1] = true}, [22729] = {[1] = true}}}
-- 2026-12-02 ablation on the 862-list test (all on = 524): soul-blast picker +25 (kept); call-back pick -10, VG-last attack order -8,
-- ride preference -15 (switched off here: they lose in vgsim; maybe vgsim misses part of the call-back engine, see notes)
VGFIX_FEN_OFF = {call = true, atk = true, ride = true}
