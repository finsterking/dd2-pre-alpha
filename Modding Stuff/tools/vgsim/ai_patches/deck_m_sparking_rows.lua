-- Card table rows for the RP CPU deck m_sparking (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=22005, no="G-BT05/005", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22005"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22014, no="G-BT05/014", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22014"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=22015, no="G-BT05/015", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22015"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22032, no="G-BT05/032", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22032"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=22576, no="G-FC03/035", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22576"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22821, no="G-BT09/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22821"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22835, no="G-BT09/015", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22835"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22853, no="G-BT09/033", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22853"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=24756, no="G-BT12/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24756"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24758, no="G-BT12/008", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24758"}, {32, 1, 12, 0, 1, 1, 1, 12})
add({id=24768, no="G-BT12/018", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24768"}, {23, 22, 23, 0, 1, 1, 1, 23})
add({id=24769, no="G-BT12/019", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24769"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=24788, no="G-BT12/038", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24788"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24789, no="G-BT12/039", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24789"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=24790, no="G-BT12/040", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24790"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=24792, no="G-BT12/042", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24792"}, {11, 10, 16, 0, 1, 1, 1, 16})
add({id=24828, no="G-BT12/078", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24828"}, {22, 21, 24, 0, 1, 1, 1, 24})
add({id=24829, no="G-BT12/079", grade=2, prio=21, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24829"}, {21, 23, 25, 0, 1, 1, 1, 25})
add({id=24832, no="G-BT12/082", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24832"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=24833, no="G-BT12/083", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24833"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=24835, no="G-BT12/085", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24835"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=24891, no="G-BT12/Re:01", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24891"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=25311, no="G-FC04/011", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25311"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25335, no="G-FC04/035", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25335"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25359, no="G-FC04/059", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25359"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=31303, no="G-BT02/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31303"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31360, no="G-BT02/060", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31360"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
