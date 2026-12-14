# Parked G rows ledger (2026-12-07 night) - integrator: free-Stride side session of g-text-only-2

86 parked rows (notes/sets/g_parked_abilities.json) + Teruka (G-BT10/083 #3, row bug) -> real effects, one rebuild.
Status: todo / hand (encoded with existing numbers) / piece (new engine piece) / done (integrated, tested) / INEXACT.

## Number ranges (free in engine_g_test, vt127 src and the author's 13.3.5, checked 2026-12-07 with engine_numbers.claims)
| family | actions | conditions | events | statuses | dynamic numbers |
|---|---|---|---|---|---|
| F1 grants (integrator) | - | - | - | 659-660 | - |
| F2 counts | 1978-1980 | 1260-1264 | 1993-1995 | - | 973-985 |
| F3 events | - | 1265-1274 | 1978-1987 | - | - |
| F4 rules | 1981-1987 | 1275-1279 | - | 626-632 | - |
| F5 card mods | 1988-1993 | 1280-1284 | - | 633-639 | - |
| F6 flow | 1994-2004 | 1285-1289 | 1988-1992 | 652-658 | - |

## Rows
| row | family | status | how |
|---|---|---|---|
| G-FC04/036#1, G-BT06/014#2, G-BT10/036#2, G-FC04/047#1, G-FC03/047#1, G-BT03/077#0, G-BT06/018#2, G-BT06/S10#2, G-BT10/014#1, G-FC03/034#1 | F1 | worker 'grants' | GC grants (action 88 from a GC unit) outlive the giver |
| G-CB05/S52B#0, G-CB05/S52W#0 | F1 | done (engine) | ids 24672 / 24678 in engine/src + engine_g_test bt17.c g_bt17_lb_ids (DD2_G_TEST); gc1.c self-test marker LORETTA_S52_MARK; vgsim lb4_enablers gated; rows stay text rows (the engine reads the card id, as G-CB01/031B) |
| G-BT10/083#3 (Teruka) | F1 | done (JSON) | action 147 -> 14; built with the round; test_g_scan_rows_20261207 |
| G-BT12/010#1, S08#1, 020#1, S12#1, 023#1, 005#1, S03#1, 014#0, S10#0; G-FC04/003#1; G-BT13/028#1, 105#0; G-EB03/065#1, 002#2; G-EB02/011#1; G-BT14/019#2, 043#1, 053#0; G-CB07/013#1, 039#0 | F2 | todo | counts / per-X / reveal-until |
| G-BT12/104#0, 046#1; G-FC04/008#1; G-TD15/003#1; G-BT13/057#0, 065#0, 039#2, 059#1; G-BT10/069#1; G-EB03/040#0, 015#1, S09#1; G-CB07/043#2 | F3 | todo | events / history conditions / source filters |
| G-CHB02/037#0; G-BT14/004#1, 012#2, S07#2; G-EB02/006#0, S02#0, 044#0; G-EB03/071#1; G-BT11/104#0, 002#1; G-CB07/004#1, S03#1; G-FC04/046#1, 028#1 | F4 | todo | battle / call / stand rules |
| G-FC04/017#1; G-BT11/037#0; G-BT14/024#1, S12#1, 012#1, S07#1; G-CB07/006#1, S05#1, 019#2, 015#0, S11#0; G-EB03/035#0; G-BT13/013#1, S09#1 | F5 | todo | card / ability / power changes |
| G-FC04/018#1; G-BT11/018#1; G-BT13/110#0, 047#2, 066#1; G-EB03/024#2, 055#0; G-CB07/009#1, S08#1, 050#0; G-BT14/065#1, 071#1, 001#2 | F6 | todo | phases / moves / costs / flips |
