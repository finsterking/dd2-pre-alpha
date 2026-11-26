-- Fix: the trigger hooks (common function_trigger.lua: Common_PowerUp, Common_PowerUp_DamageCheck and the critical /
-- stand closures) add GetTotalShield_FromGCircle(_R) to the defender's power, but the game's card power already
-- counts the guardians (exe 0x1401173e0: status kind 4 = the shield of a guardian on GC). After a guard the CPU counts
-- every shield twice, decides its vanguard cannot hit even with the trigger, and gives the power to a rear-guard.
-- Only the trigger code reads these two functions, so they answer 0. Same code for standard and vintage (a bug fix).
GetTotalShield_FromGCircle = function() return 0 end
GetTotalShield_FromGCircle_R = function() return 0 end
