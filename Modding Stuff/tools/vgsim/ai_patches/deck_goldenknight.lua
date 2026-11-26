-- Tristen's vintage G CPU deck "GoldenKnight" (the user's own list, deck library 175, 2026-11-23): Gold Paladin, Sunrise Ray
-- Knight Gurguit. Card ids as installed (Tristen's pack). Read by stride.lua / unite.lua / gguard.lua (listed after this one).
-- Stride order: the 3DS G game's Gurguit AI (vgg 060) strides Cambell before Spearcross Dragon (Spearcross needs a face-up G
-- card); Radiant Sword Gurguit (G-BT07) is the deck's finisher.
VGFIX_STRIDE = {[23001] = 90,                       -- Sunrise Ray Radiant Sword, Gurguit
                [31535] = 80, [31653] = 80,         -- Golden Dragon, Spearcross Dragon (+ BT03/S03)
                [22552] = 70,                       -- Golden Knight of Incandescence, Ebraucus
                [31556] = 65,                       -- Fast Chase Golden Knight, Cambell
                [31499] = 60,                       -- Golden Dragon, Scourge Point Dragon
                [22507] = 55,                       -- Golden Dragon, Ray Breath Dragon
                [31473] = 20}                       -- Absolution Lion King, Mithril Ezel (needs an Ezel heart)
VGFIX_STRIDE_FIRST = {[22552] = true, [31556] = true, [31499] = true}   -- no face-up G card yet
VGFIX_STRIDE_PLUS2 = {[31558] = true, [22517] = true, [23215] = true}   -- Dawning Knight, Gorboduc: grade +2 while paying
VGFIX_UNITE_LAST = {[23001] = true}
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[23214] = true, [31536] = true, [22508] = true}   -- Sunrise Ray Knight, Gurguit (every printing)
-- The Stride a player picks for the board (2026 play test + the 2016 write-ups: finish with Radiant Sword or Scourge Point).
local EZEL = {[17423] = true, [17403] = true}
function VGFIX_STRIDE_SCORE(id)
  local rear, empty = Fight.GetRearguardNum(), Fight.GetEmptyRearguardCircleNum()
  local cb, soul, gb = Fight.GetCounterNum(), Fight.GetSoulNum(), Fight.GetGbreakNum()
  if id == 23001 then return (rear >= 3 and cb >= 1) and 100 or 30 end          -- Radiant Sword: +5000 per rear-guard
  if id == 31535 or id == 31653 then return (gb >= 1 and empty >= 2 and cb >= 1) and 90 or 25 end   -- Spearcross: fills the board
  if id == 22552 then return (empty >= 1 and cb >= 1 and soul >= 1) and (gb == 0 and 95 or 70) or 35 end   -- Ebraucus: calls one
  if id == 31499 then return 80 end                                             -- Scourge Point: +5000 on every call from deck
  if id == 31556 then return 60 end                                             -- Cambell: on hit
  if id == 22507 then return 55 end                                             -- Ray Breath
  if id == 31473 then return EZEL[PosCardList.GetCardId(ePosition_VanguardCircle, 0)] and 65 or 5 end   -- Mithril Ezel: Ezel heart
  return 50
end
VGFIX_GUARD_AUTO = {[23214] = 0, [31536] = 0, [22508] = 0}   -- Gurguit #0: GB2, CB1 + SB1, a guardian from the top 4
-- Radiant Sword's Unite ACT (#1): played when the CPU would otherwise end its main phase (ability_rules.lua act_yes), i.e. after its calls
VGFIX_RULES = {act_yes = {[23001] = {[1] = true}}}
