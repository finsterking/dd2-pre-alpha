-- TEMP smoke test (delete after)
local pcall = function(f, ...) local r = {_G.pcall(f, ...)} if not r[1] then print("PCALL ERR", r[2]) end return table.unpack(r) end
