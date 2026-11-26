local __new = {
  yes = {},
  no = {},
  act_no = {[15405] = {[1] = true}},
  act_yes = {},
}
if VGFIX_RULES then for k, t in pairs(__new) do VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, ix in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}
    for i, b in pairs(ix) do VGFIX_RULES[k][id][i] = b end end end
else VGFIX_RULES = __new end
local __newp = {[15470] = {[0] = "best"}}
VGFIX_PICK = VGFIX_PICK or {}
for id, ix in pairs(__newp) do VGFIX_PICK[id] = VGFIX_PICK[id] or {}
  for i, h in pairs(ix) do VGFIX_PICK[id][i] = h end end
