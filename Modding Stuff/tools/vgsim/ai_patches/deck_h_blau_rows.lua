-- Card table rows for the RP CPU deck h_blau (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=14752, no="EB08/002", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14752"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=14753, no="EB08/003", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14753"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=14756, no="EB08/006", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14756"}, {24, 25, 21, 0, 1, 1, 1, 21})
add({id=14758, no="EB08/008", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14758"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=14761, no="EB08/011", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14761"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=14766, no="EB08/016", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14766"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=14779, no="EB08/029", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14779"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=14781, no="EB08/031", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14781"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=14783, no="EB08/033", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14783"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=15061, no="BT01/062", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15061"}, {13, 13, 13, 0, 1, 1, 1, 13})
add({id=15273, no="BT02/074", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15273"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15618, no="BT04/019", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15618"}, {25, 23, 22, 0, 1, 1, 1, 22})
add({id=16672, no="BT09/073", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16672"}, {14, 11, 14, 0, 1, 1, 1, 14})
add({id=22326, no="G-BT06/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22326"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22544, no="G-FC03/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22544"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22592, no="G-FC03/051", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22592"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25102, no="G-BT10/002", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25102"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25120, no="G-BT10/020", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25120"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25121, no="G-BT10/021", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25121"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25122, no="G-BT10/022", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25122"}, {31, 23, 13, 0, 1, 1, 1, 13})
add({id=27311, no="MB/044", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card27311"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31107, no="G-BT01/007", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31107"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31138, no="G-BT01/038", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31138"}, {12, 12, 15, 0, 1, 1, 1, 15})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
