-- Card table rows for the RP CPU deck h_nubatama (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
function __vgsim_deckfix()
local T, C, U = DeckCardTbl, ComPrioList, UniquePrioList
if type(T) ~= 'table' or type(C) ~= 'table' then return end
if type(U) ~= 'table' then U = nil end
local keep = {}
for i = 1, #T do local d = T[i]; if d and not d.af then keep[#keep + 1] = {d, C[i], U and U[i]} end end
for k in pairs(T) do T[k] = nil end; for k in pairs(C) do C[k] = nil end
if U then for k in pairs(U) do U[k] = nil end end
local last = table.remove(keep)
local at, ulen = {}, 1
for i = 1, #keep do at[keep[i][1].id] = true; local u = keep[i][3]; if type(u) == 'table' and #u > ulen then ulen = #u end end
local function put(e) local n = #T + 1; T[n], C[n] = e[1], e[2]; if U then U[n] = e[3] end end
for i = 1, #keep do put(keep[i]) end
local function add(d, c)
  if at[d.id] then return end
  at[d.id] = true; d.af = true
  local r = {}; for j = 1, ulen do r[j] = 0 end
  put({d, c, r})
end
add({id=14854, no="BT13/024", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14854"}, {25, 23, 22, 0, 1, 1, 1, 22})
add({id=14883, no="BT13/053", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14883"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=14889, no="BT13/059", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14889"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=22211, no="G-TCB01/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22211"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22214, no="G-TCB01/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22214"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22215, no="G-TCB01/005", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22215"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=22220, no="G-TCB01/010", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22220"}, {24, 25, 21, 0, 1, 1, 1, 21})
add({id=22221, no="G-TCB01/011", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22221"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=22222, no="G-TCB01/012", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22222"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=22223, no="G-TCB01/013", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22223"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22232, no="G-TCB01/022", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22232"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22234, no="G-TCB01/024", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22234"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=22236, no="G-TCB01/026", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22236"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=22238, no="G-TCB01/028", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22238"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=22257, no="G-TCB01/047", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22257"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=22260, no="G-TCB01/050", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22260"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22263, no="G-TCB01/053", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22263"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22555, no="G-FC03/014", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22555"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22573, no="G-FC03/032", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22573"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31502, no="G-FC01/032", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31502"}, {0, 0, 0, 0, 1, 1, 1, 0})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
