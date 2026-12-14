-- Card table rows for the vintage NPC deck tatsuki_machining (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=15616, no="BT04/017", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15616"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=15663, no="BT04/064", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15663"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=15664, no="BT04/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card15664"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=17618, no="BT15/018", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17618"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=17619, no="BT15/019", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17619"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=17641, no="BT15/041", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17641"}, {23, 25, 23, 0, 1, 1, 1, 23})
add({id=17695, no="BT15/095", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17695"}, {25, 24, 21, 0, 1, 1, 1, 21})
add({id=17696, no="BT15/096", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17696"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=17697, no="BT15/097", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17697"}, {13, 13, 14, 0, 1, 1, 1, 14})
add({id=17698, no="BT15/098", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17698"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=17700, no="BT15/100", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17700"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=17701, no="BT15/101", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card17701"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=19027, no="EB01/029", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19027"}, {24, 23, 22, 0, 1, 1, 1, 22})
add({id=19028, no="EB01/030", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19028"}, {14, 12, 13, 0, 1, 1, 1, 13})
add({id=19225, no="EB03/026", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card19225"}, {0, 0, 2, 0, 1, 1, 1, 2})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
