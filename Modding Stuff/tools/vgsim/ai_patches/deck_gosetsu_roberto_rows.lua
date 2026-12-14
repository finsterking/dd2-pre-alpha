-- Card table rows for the vintage NPC deck gosetsu_roberto (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=12723, no="BT17/023", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12723"}, {33, 25, 11, 0, 1, 1, 1, 11})
add({id=12724, no="BT17/024", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12724"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=12751, no="BT17/051", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12751"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=12752, no="BT17/052", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12752"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=12753, no="BT17/053", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12753"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=12830, no="BT17/130", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12830"}, {13, 10, 14, 0, 1, 1, 1, 14})
add({id=14867, no="BT13/037", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14867"}, {10, 9, 17, 0, 1, 1, 1, 17})
add({id=14915, no="BT13/085", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14915"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=14917, no="BT13/087", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14917"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15076, no="BT01/077", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15076"}, {14, 12, 13, 0, 1, 1, 1, 13})
add({id=15202, no="BT02/003", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15202"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=15213, no="BT02/014", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15213"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=15224, no="BT02/025", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15224"}, {12, 13, 15, 0, 1, 1, 1, 15})
add({id=15250, no="BT02/051", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15250"}, {11, 11, 16, 0, 1, 1, 1, 16})
add({id=15254, no="BT02/055", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15254"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16070, no="BT06/071", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16070"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=16072, no="BT06/073", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16072"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16074, no="BT06/075", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16074"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=24042, no="G-RC01/042", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24042"}, {9, 8, 17, 0, 1, 1, 1, 17})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
