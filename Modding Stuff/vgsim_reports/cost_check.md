# Cost legality check

verdicts: LOOSE 2, STRICT 4, ok 771, skipped 510

LOOSE = vgsim lets the cost be paid with a card the zone / filters do not allow (FINDING); STRICT = it leaves out an allowed card (check by hand). Grouped by (verdict, cost type, zone).

- **LOOSE** type 15 zone 0x30001: 2 entries, e.g. BT09/005#0, BT09/S05#0; extra ['Crimson Impact, Metatron']; missing ['Crimson Impact, Metatron']
- **STRICT** type 16 zone 0x40001: 1 entries, e.g. D-BT04/051#0; missing ['Star-vader, Meteor Liger', 'Star-vader, Stellar Garage', 'Star-vader, Weiss Soldat']
- **STRICT** type 41 zone 0x30009: 1 entries, e.g. D-LBT04/079#1; missing ['LèVre♡SœurS, Haudia']
- **STRICT** type 23 zone 0x30001: 1 entries, e.g. D-PR/092#0; missing ['Blaze Maiden, Elba']
- **STRICT** type 8 zone 0x40009: 1 entries, e.g. D-SS01/036#0; missing ['Barrier Star-vader, Promethium', 'Barrier Star-vader, Promethium', 'Hollow Twin Blades, Binary Star']
