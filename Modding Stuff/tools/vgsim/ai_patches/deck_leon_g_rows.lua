-- Card table rows for Leon's Anger-boil G deck (super_decks.deck_fix, card_tags values; 2026-11-24)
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
add({id=14838, no="BT13/008", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14838"}, {32, 25, 12, 0, 1, 1, 1, 12})
add({id=14868, no="BT13/038", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14868"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=14870, no="BT13/040", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14870"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=14928, no="BT13/098", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card14928"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16661, no="BT09/062", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16661"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31306, no="G-BT02/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20306"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31318, no="G-BT02/018", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20318"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=31331, no="G-BT02/031", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20331"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=31377, no="G-BT02/077", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20377"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=31379, no="G-BT02/079", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20379"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31515, no="G-FC01/045", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card20515"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=21102, no="G-CB02/002", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21102"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=21103, no="G-CB02/003", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21103"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=21105, no="G-CB02/005", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21105"}, {31, 23, 13, 0, 1, 1, 1, 13})
add({id=21107, no="G-CB02/007", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21107"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=21124, no="G-CB02/024", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21124"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=21131, no="G-CB02/031", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21131"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=21138, no="G-CB02/038", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card21138"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=22563, no="G-FC03/022", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22563"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22586, no="G-FC03/045", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22586"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22822, no="G-BT09/002", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22822"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22841, no="G-BT09/021", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22841"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22955, no="G-BT09/Re:01", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22955"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31061, no="G-TD04/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31061"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31067, no="G-TD04/007", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31067"}, {23, 23, 23, 0, 1, 1, 1, 23})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
