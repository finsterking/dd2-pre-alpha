-- vgsim test (2026-11-13): the make_ai_table.rows_for G3 fix on an already built table. Rows made by the old rows_for
-- gave every grade 3 NCall 0 (never called); the fix gives prio - 10. Rows with NCall 0 and grade 3 get that value.
-- Re-applied after TableSetInit, which the AI runs again inside some thinks (as super_decks.deck_fix).
function __vgsim_g3call()
  local T, C = DeckCardTbl, ComPrioList
  if type(T) ~= 'table' or type(C) ~= 'table' or not eComPrioName then return end
  local k = eComPrioName.NCall
  for i = 1, #T do
    local d, c = T[i], C[i]
    if d and c and d.grade == 3 and c[k] == 0 and type(d.prio) == 'number' and d.prio > 10 then c[k] = d.prio - 10 end
  end
end
if TableSetInit and TableSetInit ~= __vgsim_g3call_w then
  local o = TableSetInit
  __vgsim_g3call_w = function(...) local r = o(...); pcall(__vgsim_g3call); return r end
  TableSetInit = __vgsim_g3call_w
end
__vgsim_g3call()
