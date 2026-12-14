-- Card table rows for the RP CPU deck t_sisters (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=14662, no="EB07/012", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14662"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=14679, no="EB07/029", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14679"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=14684, no="EB07/034", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14684"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=19408, no="EB05/028", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19408"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=22026, no="G-BT05/026", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22026"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=22056, no="G-BT05/056", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22056"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22590, no="G-FC03/049", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22590"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24254, no="G-CHB02/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24254"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24260, no="G-CHB02/010", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24260"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24261, no="G-CHB02/011", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24261"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=24294, no="G-CHB02/044", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24294"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=24299, no="G-CHB02/049", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24299"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=24753, no="G-BT12/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24753"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24754, no="G-BT12/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24754"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24762, no="G-BT12/012", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24762"}, {33, 24, 11, 0, 1, 1, 1, 11})
add({id=24763, no="G-BT12/013", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24763"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=24775, no="G-BT12/025", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24775"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24777, no="G-BT12/027", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24777"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=24779, no="G-BT12/029", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24779"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=24809, no="G-BT12/059", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24809"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=25326, no="G-FC04/026", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25326"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25375, no="G-FC04/075", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25375"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31343, no="G-BT02/043", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31343"}, {0, 0, 0, 0, 1, 1, 1, 0})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
