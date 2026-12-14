-- Card table rows for the RP CPU deck t_bigbelly (rp_vintage_decks_20261202/tools/rows.py: super_decks.deck_fix, card_tags values). Credit: Tristen.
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
add({id=16264, no="BT07/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16264"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=16441, no="BT08/042", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16441"}, {11, 10, 16, 0, 1, 1, 1, 16})
add({id=16501, no="BT08/102", grade=0, prio=1, guardPrio=29, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card16501"}, {0, 0, 2, 0, 1, 1, 1, 2})
add({id=22197, no="G-FC02/047", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22197"}, {10, 9, 17, 0, 1, 1, 1, 17})
add({id=22588, no="G-FC03/047", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22588"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=22590, no="G-FC03/049", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card22590"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23303, no="G-TCB02/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23303"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23318, no="G-TCB02/018", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23318"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=23321, no="G-TCB02/021", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card23321"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=24253, no="G-CHB02/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24253"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24268, no="G-CHB02/018", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24268"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24286, no="G-CHB02/036", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24286"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=24289, no="G-CHB02/039", grade=1, prio=10, guardPrio=14, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card24289"}, {9, 8, 17, 0, 1, 1, 1, 17})
add({id=25323, no="G-FC04/023", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25323"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=25347, no="G-FC04/047", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card25347"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26003, no="G-EB02/003", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26003"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26007, no="G-EB02/007", grade=3, prio=33, guardPrio=1, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26007"}, {33, 25, 11, 0, 1, 1, 1, 11})
add({id=26008, no="G-EB02/008", grade=2, prio=25, guardPrio=21, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26008"}, {25, 24, 21, 0, 1, 1, 1, 21})
add({id=26017, no="G-EB02/017", grade=1, prio=29, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26017"}, {11, 0, 0, 0, 1, 1, 1, 0})
add({id=26018, no="G-EB02/018", grade=0, prio=1, guardPrio=52, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26018"}, {0, 0, 1, 0, 1, 1, 1, 1})
add({id=26031, no="G-EB02/031", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26031"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=26034, no="G-EB02/034", grade=1, prio=13, guardPrio=11, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26034"}, {14, 13, 13, 0, 1, 1, 1, 13})
add({id=26035, no="G-EB02/035", grade=1, prio=12, guardPrio=12, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26035"}, {13, 12, 14, 0, 1, 1, 1, 14})
add({id=26055, no="G-EB02/055", grade=3, prio=32, guardPrio=2, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26055"}, {32, 24, 12, 0, 1, 1, 1, 12})
add({id=26065, no="G-EB02/065", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26065"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=26122, no="G-EB02/Re:02", grade=0, prio=1, guardPrio=53, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card26122"}, {0, 0, 3, 0, 1, 1, 1, 3})
add({id=31307, no="G-BT02/007", grade=4, prio=1, guardPrio=0, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31307"}, {0, 0, 0, 0, 1, 1, 1, 0})
add({id=31319, no="G-BT02/019", grade=2, prio=24, guardPrio=22, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31319"}, {24, 25, 22, 0, 1, 1, 1, 22})
add({id=31337, no="G-BT02/037", grade=1, prio=11, guardPrio=13, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31337"}, {12, 11, 15, 0, 1, 1, 1, 15})
add({id=31383, no="G-BT02/083", grade=2, prio=23, guardPrio=23, Skl0_prio=1, Skl1_prio=1, Skl2_prio=1, Commonflag=0, name="Card31383"}, {23, 23, 23, 0, 1, 1, 1, 23})
if last then put(last) end
end
if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then
  local o = TableSetInit
  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end
  TableSetInit = __vgsim_deckfix_w
end
__vgsim_deckfix()
