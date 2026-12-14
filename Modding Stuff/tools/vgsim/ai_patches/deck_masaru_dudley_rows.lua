-- Card table rows for the vintage NPC deck masaru_dudley (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=10019, no="BT10/019", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card10019"}, {31, 25, 13, 0, 1, 1, 1, 13})
add({id=10042, no="BT10/042", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card10042"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=10100, no="BT10/100", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card10100"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=15073, no="BT01/074", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15073"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=15209, no="BT02/010", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15209"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=15222, no="BT02/023", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15222"}, {12, 12, 15, 0, 1, 1, 1, 15})
add({id=15223, no="BT02/024", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15223"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=15241, no="BT02/042", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15241"}, {24, 23, 22, 0, 1, 1, 1, 22})
add({id=15244, no="BT02/045", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15244"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15245, no="BT02/046", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15245"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15246, no="BT02/047", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15246"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=15247, no="BT02/048", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15247"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=19200, no="EB03/001", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19200"}, {32, 23, 12, 0, 1, 1, 1, 12})
add({id=19207, no="EB03/008", grade=3, prio=30, guardPrio=4, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19207"}, {30, 22, 14, 0, 1, 1, 1, 14})
add({id=19208, no="EB03/009", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19208"}, {13, 11, 14, 0, 1, 1, 1, 14})
add({id=19215, no="EB03/016", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19215"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=32020, no="FC02/020", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card32020"}, {33, 24, 11, 0, 1, 1, 1, 11})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
