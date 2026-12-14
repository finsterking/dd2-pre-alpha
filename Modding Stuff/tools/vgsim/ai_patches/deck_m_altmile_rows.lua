-- Card table rows for the RP CPU deck m_altmile (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=22323, no="G-BT06/003", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22323"}, {24, 25, 22, 0, 1, 1, 1, 22})
add({id=22673, no="G-BT08/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22673"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24101, no="G-CHB01/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24101"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24105, no="G-CHB01/005", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24105"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=24111, no="G-CHB01/011", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24111"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24112, no="G-CHB01/012", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24112"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=25001, no="G-TD11/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25001"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25013, no="G-TD11/013", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25013"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=25103, no="G-BT10/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25103"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25551, no="G-BT11/051", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25551"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=26404, no="G-BT14/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26404"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26406, no="G-BT14/006", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26406"}, {33, 25, 11, 0, 1, 1, 1, 11})
add({id=26415, no="G-BT14/015", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26415"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=26416, no="G-BT14/016", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26416"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=26428, no="G-BT14/028", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26428"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26429, no="G-BT14/029", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26429"}, {25, 24, 21, 0, 1, 1, 1, 21})
add({id=26430, no="G-BT14/030", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26430"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=26431, no="G-BT14/031", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26431"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=26454, no="G-BT14/054", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26454"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=26455, no="G-BT14/055", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26455"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=26456, no="G-BT14/056", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26456"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=27377, no="PR/0394", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card27377"}, {11, 10, 16, 0, 1, 1, 1, 16})
add({id=31311, no="G-BT02/011", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31311"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
