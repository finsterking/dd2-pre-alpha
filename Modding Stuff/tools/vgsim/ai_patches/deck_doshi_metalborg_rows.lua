-- Card table rows for the vintage NPC deck doshi_metalborg (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=12705, no="BT17/005", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12705"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=12719, no="BT17/019", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12719"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=12739, no="BT17/039", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12739"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=12740, no="BT17/040", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12740"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=12742, no="BT17/042", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12742"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=12805, no="BT17/105", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12805"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=12808, no="BT17/108", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12808"}, {14, 12, 13, 0, 1, 1, 1, 13})
add({id=12810, no="BT17/110", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12810"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=12813, no="BT17/113", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12813"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=12814, no="BT17/114", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12814"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=12815, no="BT17/115", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card12815"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=14601, no="TD12/001", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14601"}, {31, 23, 13, 0, 1, 1, 1, 13})
add({id=14844, no="BT13/014", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14844"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=15614, no="BT04/015", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15614"}, {13, 13, 14, 0, 1, 1, 1, 14})
add({id=16456, no="BT08/057", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16456"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
