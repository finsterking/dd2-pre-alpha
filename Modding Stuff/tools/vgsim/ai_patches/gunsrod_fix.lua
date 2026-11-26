-- AI 0110 (Royal Paladin, deck 130): IsSkill_Gancelot's IsSkill_1 (Solitary Knight, Gancelot ACT #0: [CB2] +5000/+1
-- with "Blaster Blade" in the soul) checks the cost with DeckCardTbl[eCardName.Gunsrod].id, a name this AI's table
-- does not have (a copy left from another AI): with Blaster Blade in the soul it indexes nil and the whole main-phase
-- decision errors (found 2026-11-15, vgsim super_compare_21). The cost meant is Gancelot's own.
if type(eCardName) == 'table' and eCardName.Gunsrod == nil and eCardName.Gancelot ~= nil then
  eCardName.Gunsrod = eCardName.Gancelot
end
