-- With column_call4: a booster on a front circle counts as "cannot hit" below 11000 (a grade 3 vanguard), not below the
-- rival's vanguard of the moment (2026-12-03: Coel 5000 went front on turn 1 because the rival was still a 5000 grade 0;
-- it stays there all game). Deck files may set their own floor.
VGFIX_COLUMN_FLOOR = VGFIX_COLUMN_FLOOR or 11000
