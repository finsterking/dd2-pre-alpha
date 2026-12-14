-- Card table rows for the RP CPU deck m_claret (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=22324, no="G-BT06/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22324"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22378, no="G-BT06/058", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22378"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=22384, no="G-BT06/064", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22384"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=22385, no="G-BT06/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22385"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22826, no="G-BT09/006", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22826"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=22833, no="G-BT09/013", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22833"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22834, no="G-BT09/014", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22834"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=22961, no="G-TD10/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22961"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22974, no="G-TD10/014", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22974"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=24751, no="G-BT12/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24751"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24755, no="G-BT12/005", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24755"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24764, no="G-BT12/014", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24764"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=24780, no="G-BT12/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24780"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24781, no="G-BT12/031", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24781"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=24814, no="G-BT12/064", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24814"}, {10, 9, 17, 0, 1, 1, 1, 17})
add({id=24816, no="G-BT12/066", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24816"}, {9, 8, 17, 0, 1, 1, 1, 17})
add({id=24818, no="G-BT12/068", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24818"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=24819, no="G-BT12/069", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24819"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=25101, no="G-BT10/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25101"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25304, no="G-FC04/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25304"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31451, no="G-LD01/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31451"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31534, no="G-BT03/004", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31534"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=31555, no="G-BT03/025", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31555"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=31579, no="G-BT03/049", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31579"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=31580, no="G-BT03/050", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31580"}, {11, 10, 16, 0, 1, 1, 1, 16})
add({id=31755, no="G-BT04/015", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31755"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31803, no="G-BT04/063", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31803"}, {23, 23, 23, 0, 1, 1, 1, 23})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
