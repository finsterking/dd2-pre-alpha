-- Leon 69, recipe 721 "Blue Wave Dragon, Tetra-drive Dragon" (installed AI 6721). Ids as installed (author pool).
-- ability_rules.lua: Tetra-drive's "[CB1] this unit gets +2000" ACT never (watch pass 2026-12-03: bought twice when the vanguard
-- already hit, 17000 vs 10000; its LB4 2nd-battle restand needs CB2 that the pumps spent).
VGFIX_RULES = {act_no = {[14838] = {[1] = true}}}
-- aqua_order.lua: Tetra-drive attacks as the SECOND battle (its LB4 restand needs that); Tidal Assault / Benedict (stand again after
-- attacking a vanguard) open.
VGFIX_AQUA = {vc = 2, restand = {[14868] = true, [21069] = true}}
