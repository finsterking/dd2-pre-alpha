-- Card table rows for the RP CPU deck t_fenrir (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=17366, no="BT14/066", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17366"}, {31, 24, 13, 0, 1, 1, 1, 13})
add({id=17368, no="BT14/068", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17368"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=17371, no="BT14/071", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17371"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=22571, no="G-FC03/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22571"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22590, no="G-FC03/049", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22590"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22671, no="G-BT08/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22671"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22685, no="G-BT08/015", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22685"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22699, no="G-BT08/029", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22699"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=22727, no="G-BT08/057", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22727"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=22729, no="G-BT08/059", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22729"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=22735, no="G-BT08/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22735"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=25306, no="G-FC04/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25306"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25330, no="G-FC04/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25330"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25354, no="G-FC04/054", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25354"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=25504, no="G-BT11/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25504"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25514, no="G-BT11/014", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25514"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=25515, no="G-BT11/015", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25515"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=25527, no="G-BT11/027", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25527"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31500, no="G-FC01/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31500"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31746, no="G-BT04/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31746"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31747, no="G-BT04/007", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31747"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=31756, no="G-BT04/016", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31756"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=31774, no="G-BT04/034", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31774"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=31817, no="G-BT04/077", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31817"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=31821, no="G-BT04/081", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31821"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31822, no="G-BT04/082", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31822"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
