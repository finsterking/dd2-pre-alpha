local __newp = {[15867] = {[0] = "best"}}
VGFIX_PICK = VGFIX_PICK or {}
for id, ix in pairs(__newp) do VGFIX_PICK[id] = VGFIX_PICK[id] or {}
  for i, h in pairs(ix) do VGFIX_PICK[id][i] = h end end
