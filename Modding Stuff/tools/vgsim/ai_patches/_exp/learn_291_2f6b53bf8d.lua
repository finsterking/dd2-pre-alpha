local __new = {
  yes = {},
  no = {[16019] = {[1] = true}},
  act_no = {[16607] = {[0] = true}},
  act_yes = {},
}
if VGFIX_RULES then for k, t in pairs(__new) do VGFIX_RULES[k] = VGFIX_RULES[k] or {}
  for id, ix in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}
    for i, b in pairs(ix) do VGFIX_RULES[k][id][i] = b end end end
else VGFIX_RULES = __new end
