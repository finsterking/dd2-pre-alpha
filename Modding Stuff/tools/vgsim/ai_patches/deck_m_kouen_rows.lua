-- Card table rows for the RP CPU deck m_kouen (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=15015, no="BT01/016", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15015"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=15263, no="BT02/064", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15263"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22536, no="G-LD02/011", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22536"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=23005, no="G-BT07/005", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23005"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23016, no="G-BT07/016", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23016"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23068, no="G-BT07/068", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23068"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=25307, no="G-FC04/007", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25307"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25331, no="G-FC04/031", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25331"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25506, no="G-BT11/006", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25506"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25507, no="G-BT11/007", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25507"}, {33, 24, 12, 0, 1, 1, 1, 12})
add({id=25533, no="G-BT11/033", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25533"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25534, no="G-BT11/034", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25534"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=25564, no="G-BT11/064", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25564"}, {32, 25, 11, 0, 1, 1, 1, 11})
add({id=25565, no="G-BT11/065", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25565"}, {24, 24, 22, 0, 1, 1, 1, 22})
add({id=25801, no="G-BT13/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25801"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25803, no="G-BT13/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25803"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25808, no="G-BT13/008", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25808"}, {31, 1, 13, 0, 1, 1, 1, 13})
add({id=25818, no="G-BT13/018", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25818"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=25836, no="G-BT13/036", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25836"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25871, no="G-BT13/071", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25871"}, {23, 23, 23, 0, 1, 1, 1, 23})
add({id=25877, no="G-BT13/077", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25877"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31131, no="G-BT01/031", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31131"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=31132, no="G-BT01/032", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31132"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=31177, no="G-BT01/077", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31177"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31544, no="G-BT03/014", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31544"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
