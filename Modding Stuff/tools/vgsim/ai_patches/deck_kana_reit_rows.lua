-- Card table rows for the vintage NPC deck kana_reit (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=16802, no="EB10/002B", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16802"}, {33, 1, 11, 0, 1, 1, 1, 11})
add({id=16803, no="EB10/003B", grade=3, prio=31, guardPrio=3, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16803"}, {31, 24, 13, 0, 1, 1, 1, 13})
add({id=16805, no="EB10/005B", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16805"}, {25, 25, 21, 0, 1, 1, 1, 21})
add({id=16808, no="EB10/008B", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16808"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=16810, no="EB10/010B", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16810"}, {23, 24, 23, 0, 1, 1, 1, 23})
add({id=16814, no="EB10/014B", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16814"}, {12, 9, 15, 0, 1, 1, 1, 15})
add({id=16819, no="EB10/019B", grade=2, prio=21, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16819"}, {21, 21, 25, 0, 1, 1, 1, 25})
add({id=16821, no="EB10/021B", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16821"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=16826, no="EB10/026B", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16826"}, {11, 11, 16, 0, 1, 1, 1, 16})
add({id=16827, no="EB10/027B", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16827"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=16829, no="EB10/029B", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16829"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16830, no="EB10/030B", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16830"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16831, no="EB10/031B", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16831"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16832, no="EB10/032B", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16832"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16834, no="EB10/034B", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16834"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=16902, no="EB10/002W", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16902"}, {32, 1, 12, 0, 1, 1, 1, 12})
add({id=16903, no="EB10/003W", grade=3, prio=30, guardPrio=4, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16903"}, {30, 22, 14, 0, 1, 1, 1, 14})
add({id=16905, no="EB10/005W", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16905"}, {24, 23, 22, 0, 1, 1, 1, 22})
add({id=16908, no="EB10/008W", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16908"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=16910, no="EB10/010W", grade=2, prio=22, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16910"}, {22, 22, 24, 0, 1, 1, 1, 24})
add({id=16914, no="EB10/014W", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16914"}, {10, 8, 17, 0, 1, 1, 1, 17})
add({id=16919, no="EB10/019W", grade=2, prio=20, guardPrio=24, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16919"}, {20, 20, 25, 0, 1, 1, 1, 25})
add({id=16921, no="EB10/021W", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16921"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=16926, no="EB10/026W", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16926"}, {9, 10, 17, 0, 1, 1, 1, 17})
add({id=16927, no="EB10/027W", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16927"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=16929, no="EB10/029W", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16929"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16930, no="EB10/030W", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16930"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16931, no="EB10/031W", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16931"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16932, no="EB10/032W", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16932"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16934, no="EB10/034W", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16934"}, {0, 0, 1, 0, 1, 1, 1, 1})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
