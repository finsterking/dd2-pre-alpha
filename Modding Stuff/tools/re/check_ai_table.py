import sys
from pathlib import Path

SP = Path(__file__).parent
sys.path.insert(0, str(SP / "pylibs"))
import lupa.lua53 as L53

D = SP / "vgg" / "dd2"
L = L53.LuaRuntime(unpack_returned_tuples=True)
L.globals()["var_path"] = sys.argv[1]
L.globals()["logic_path"] = str(D / "fight_ai_0099.bla")
print(L.execute(r"""
Enum = function(...) local t = {} for i, n in ipairs({...}) do t[n] = i end return t end
eWentSelect_First = 0
CreatePrisonInDeckCardList = function(t) return t end
Print_FnkBox_Start = function() end
Print_FnkBox_End = function() end
weights = {}
LuaCardList = {SetWeight = function(i, w) weights[i] = w end, GetWeight = function(i) return weights[i] or 0 end}
assert(loadfile(var_path, 'b'))()
TableSetInit()
assert(loadfile(logic_path, 'b'))()
local out = {#DeckCardTbl .. ' table, ' .. #ComPrioList .. ' ComPrioList, ' .. #UniquePrioList .. ' UniquePrioList'}
local bad = 0
for i = 1, #DeckCardTbl do
  local ok, e = pcall(RidePhase_Special, i, i)
  if not ok then bad = bad + 1; out[#out + 1] = 'card ' .. i .. ' ' .. tostring(e) end
  if #ComPrioList[i] ~= 8 or #UniquePrioList[i] ~= 1 then bad = bad + 1; out[#out + 1] = 'row shape ' .. i end
end
out[#out + 1] = 'ride errors/bad rows: ' .. bad
out[#out + 1] = 'retail row 1 ride ' .. ComPrioList[1][eComPrioName.Ride] .. ' (' .. DeckCardTbl[1].no .. ')'
for _, i in ipairs({16, 17, 18, 21, 25, 29}) do
  local c, r = DeckCardTbl[i], ComPrioList[i]
  out[#out + 1] = c.no .. ' id ' .. c.id .. ' prio ' .. c.prio .. ' ride ' .. r[eComPrioName.Ride] .. ' call ' .. r[eComPrioName.NCall] .. ' hand ' .. r[eComPrioName.HandCost] .. ' weight ' .. weights[i]
end
return table.concat(out, '\n')
"""))
