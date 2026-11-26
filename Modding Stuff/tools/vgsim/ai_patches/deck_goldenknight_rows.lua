-- Card table rows for Tristen's GoldenKnight deck (vgsim.gk_check --rows: super_decks.deck_fix, card_tags values)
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
add({id=16618, no="BT09/019", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16618"}, {24, 23, 22, 0, 1, 1, 1, 22})
add({id=17423, no="BT14/S03", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17423"}, {32, 1, 12, 0, 1, 1, 1, 12})
add({id=31473, no="G-FC01/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20473"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31499, no="G-FC01/029", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20499"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31542, no="G-BT03/012", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20542"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=31543, no="G-BT03/013", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20543"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=31556, no="G-BT03/026", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20556"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31598, no="G-BT03/068", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20598"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31653, no="G-BT03/S03", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20653"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22507, no="G-SD02/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22507"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22520, no="G-SD02/014", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22520"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=22524, no="G-SD02/018", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22524"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=22525, no="G-SD02/019", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22525"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22552, no="G-FC03/011", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22552"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22570, no="G-FC03/029", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22570"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22697, no="G-BT08/027", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22697"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=23001, no="G-BT07/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23001"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23004, no="G-BT07/004", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23004"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=23014, no="G-BT07/014", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23014"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23015, no="G-BT07/015", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23015"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=23029, no="G-BT07/029", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23029"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=23055, no="G-BT07/055", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23055"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=23061, no="G-BT07/061", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23061"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=23214, no="G-BT07/S14", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23214"}, {33, 24, 11, 0, 1, 1, 1, 11})
add({id=23215, no="G-BT07/S15", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23215"}, {12, 11, 15, 0, 1, 1, 1, 15})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
