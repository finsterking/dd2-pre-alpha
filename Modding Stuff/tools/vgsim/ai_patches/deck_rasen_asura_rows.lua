-- Card table rows for the vintage NPC deck rasen_asura (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=14751, no="EB08/001", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14751"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=14753, no="EB08/003", grade=3, prio=30, guardPrio=4, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14753"}, {30, 23, 14, 0, 1, 1, 1, 14})
add({id=14758, no="EB08/008", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14758"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=14763, no="EB08/013", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14763"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=14774, no="EB08/024", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14774"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=14781, no="EB08/031", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14781"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=14801, no="EB08/S01", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14801"}, {32, 1, 12, 0, 1, 1, 1, 12})
add({id=14857, no="BT13/027", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14857"}, {11, 11, 16, 0, 1, 1, 1, 16})
add({id=15007, no="BT01/008", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15007"}, {31, 25, 13, 0, 1, 1, 1, 13})
add({id=15031, no="BT01/032", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15031"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15061, no="BT01/062", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15061"}, {12, 10, 15, 0, 1, 1, 1, 15})
add({id=15064, no="BT01/065", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15064"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=15217, no="BT02/018", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15217"}, {25, 24, 21, 0, 1, 1, 1, 21})
add({id=15273, no="BT02/074", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15273"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15438, no="BT03/039", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15438"}, {24, 25, 22, 0, 1, 1, 1, 22})
add({id=15439, no="BT03/040", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15439"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=15675, no="BT04/076", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15675"}, {10, 9, 17, 0, 1, 1, 1, 17})
add({id=19311, no="EB04/034", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19311"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
