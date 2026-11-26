-- Test only (2026-11-15): switch off guard_budget4 (it calls the global __vgfix_guard_budget after the Guard answer).
-- The BLOOD decks place far fewer guardians than greedy on the same deck (502 vs 891 in 80 fights, perfect guards 27 vs 94).
__vgfix_guard_budget = function() end
