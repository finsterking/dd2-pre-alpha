-- Leon 69, recipe 720 "Blue Storm Dragon, Maelstrom" (installed AI 6720). Ids as installed (author pool).
-- ride_boss.lua: every Maelstrom print the deck could hold (BT08/005, BT08/S05, G-CB02/004, G-CB02/S03).
VGFIX_RIDE_FIRST = {[16404] = true, [16506] = true, [21104] = true, [21153] = true}
-- ability_rules.lua (only when listed): Tear Knight, Cyprus "[CB1] +1000" never (watch pass 2026-12-03: 13 uses in 4 fights, once
-- four in a row on a booster, CB 4 -> 0, while Maelstrom's hit needs CB1).
VGFIX_RULES = {act_no = {[14186] = {[0] = true}}}
