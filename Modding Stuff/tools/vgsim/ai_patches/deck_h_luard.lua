-- Hao 60, vintage G CPU deck "Luard" = Dragfall, Luard (Shadow Paladin, Ritual; WGP2018 Fighters Climax Tokyo 3rd, official
-- list; 4 Darkside Trumpeter -> Grim Reaper stand-ins, the V-series crit print is not in our pool). Read by stride.lua /
-- gguard.lua / gk_ride.lua / ability_rules.lua / pick_fix.lua / luard_engine.lua. Ids as installed.
-- v2 2026-12-02 from research_luard_play.md: Ritual = grade 1s in the drop (Slaptail not counted under Dragfall);
-- 1st Stride Dragabyss, 2nd Dragabyss (GB3) or Dragstrider at Ritual 7 vs 4+ damage; Ultima only on a lethal turn (3+ face-up,
-- 2 CB, opponent at 4+); PB "Diablo" finisher only; Irgahn GB8; Stride EVERY legal turn (Dragfall's Ritual X cost is free at 4+).
local SLAPTAIL = 26417
local function g1_drop()
  local c = 0
  for j = 0, PosCardList.GetSize(ePosition_DropZone) - 1 do
    if PosCardList.GetGrade(ePosition_DropZone, j) == 1 and PosCardList.GetCardId(ePosition_DropZone, j) ~= SLAPTAIL then c = c + 1 end
  end
  return c
end
function VGFIX_STRIDE_SCORE(id)
  local cb, gb, rear = Fight.GetCounterNum(), Fight.GetGbreakNum(), Fight.GetRearguardNum()
  local odmg, r = RFight.GetDamageNum(), g1_drop()
  local hand = PosCardList.GetSize(ePosition_Hand)
  if id == 26402 then return (gb >= 3 and cb >= 2 and odmg >= 4) and 100 or 1 end              -- Ultima
  if id == 25304 then return gb >= 8 and 95 or 1 end                                            -- Irgahn Vert
  if id == 24751 then return (gb >= 2 and r >= 7 and odmg >= 4 and rear >= 2 and hand >= 2) and 98 or 15 end   -- Dragstrider
  if id == 26407 then return gb <= 1 and 95 or (r >= 8 and 90 or 75) end                       -- Dragabyss (GB3: +10000 per 4)
  if id == 31451 then return (gb >= 2 and cb >= 1 and rear >= 3 and odmg >= 4) and 85 or 5 end  -- PB "Diablo": finisher only
  if id == 25101 then return (gb >= 1 and cb >= 1 and r >= 5) and 60 or 20 end                  -- Ogma (Ritual 5)
  return 50
end
VGFIX_STRIDE_FIRST = {[26407] = true}
VGFIX_STRIDE_KEEP = {[22834] = true, [15650] = true}                                           -- Esras (PG), Abyss Healer
VGFIX_GGUARD_AT = 4
VGFIX_RIDE_FIRST = {[26408] = true}                                                             -- Dragfall, Luard
VGFIX_RITUAL = true                                                                             -- pick_fix.lua: drop grade 1s first
VGFIX_LUARD = true                                                                              -- luard_engine.lua
-- ability gates (ability_rules.lua; row = ability index): Dragfall's on-Stride CB1 call, Vicreau / Owl CC, Dagda: always;
-- Javelin (our print discards a Dragfall for a card the deck lacks) and Blaster Dark's CB2: never; Dragabyss ACT: play it
VGFIX_RULES = {yes = {[26408] = {[1] = true}, [26462] = {[1] = true}, [22849] = {[1] = true}, [26433] = {[0] = true}},
               no = {[15645] = {[1] = true}, [15623] = {[1] = true}},
               act_no = {[15645] = {[1] = true}},
               act_yes = {[26407] = {[1] = true}}}
-- retire costs (retire_pick.lua, research R12 / R14 / R19): Arsur first (counts as 2), Vicreau / Owl (CC1 when a ritual cost retires
-- them), Cursed Eye Raven, vanilla grade 1s; never Slaptail / Dagda / Fuamnach / Daellad while others are there
VGFIX_RETIRE_PREF = {[22385] = 40, [26462] = 35, [22849] = 33, [31584] = 30, [15645] = 20, [15863] = 20, [13509] = 20}
VGFIX_RETIRE_KEEP = {[26417] = true, [26433] = true, [26460] = true, [26434] = true}
