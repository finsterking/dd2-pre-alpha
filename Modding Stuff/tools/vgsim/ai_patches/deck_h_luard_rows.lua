-- Card table rows for the RP CPU deck h_luard (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=13509, no="TD10/009", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card13509"}, {10, 11, 15, 0, 1, 1, 1, 15})
add({id=15623, no="BT04/024", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15623"}, {25, 23, 21, 0, 1, 1, 1, 21})
add({id=15645, no="BT04/046", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15645"}, {14, 10, 16, 0, 1, 1, 1, 16})
add({id=15647, no="BT04/048", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15647"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15650, no="BT04/051", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15650"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=15863, no="BT05/064", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15863"}, {13, 9, 17, 0, 1, 1, 1, 17})
add({id=22385, no="G-BT06/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22385"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=22590, no="G-FC03/049", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22590"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22833, no="G-BT09/013", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22833"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22834, no="G-BT09/014", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22834"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=22849, no="G-BT09/029", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22849"}, {11, 12, 14, 0, 1, 1, 1, 14})
add({id=24751, no="G-BT12/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24751"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24780, no="G-BT12/030", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24780"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25101, no="G-BT10/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25101"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25304, no="G-FC04/004", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25304"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25328, no="G-FC04/028", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25328"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26402, no="G-BT14/002", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26402"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26407, no="G-BT14/007", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26407"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26408, no="G-BT14/008", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26408"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=26417, no="G-BT14/017", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26417"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=26432, no="G-BT14/032", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26432"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26433, no="G-BT14/033", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26433"}, {24, 25, 22, 0, 1, 1, 1, 22})
add({id=26434, no="G-BT14/034", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26434"}, {9, 8, 17, 0, 1, 1, 1, 17})
add({id=26460, no="G-BT14/060", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26460"}, {12, 13, 13, 0, 1, 1, 1, 13})
add({id=26462, no="G-BT14/062", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26462"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=31451, no="G-LD01/001", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31451"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31584, no="G-BT03/054", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31584"}, {0, 0, 3, 0, 1, 1, 1, 3})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
