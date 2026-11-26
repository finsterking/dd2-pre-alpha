# Card bug report, 2026-11-11


## Summary

| Set (mod) | Cards | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced | Triggered, condition never held | Never fired | Not played | Card-data findings | Inferred |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Customs (D-IB01, TD08/TD09 reprints) | 34 | 26 | 24 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| BT10 + TD08/TD09 | 114 | 160 | 133 | 0 | 10 | 0 | 17 | 0 | 0 | 0 |
| BT11 | 114 | 169 | 133 | 0 | 11 | 2 | 23 | 0 | 0 | 0 |
| BT12 | 114 | 196 | 161 | 0 | 10 | 3 | 22 | 0 | 0 | 0 |
| BT13 + TD13 | 131 | 232 | 197 | 0 | 10 | 3 | 22 | 0 | 0 | 0 |
| BT14 | 114 | 216 | 185 | 0 | 7 | 1 | 23 | 0 | 0 | 0 |
| BT15 + TD14 | 132 | 207 | 162 | 0 | 8 | 3 | 34 | 0 | 0 | 0 |
| vintage_bt16 | 181 | 260 | 235 | 0 | 5 | 7 | 13 | 0 | 0 | 0 |
| vintage_bt17 | 181 | 258 | 235 | 0 | 5 | 3 | 15 | 0 | 0 | 0 |
| EB06 + EB09 | 80 | 115 | 83 | 0 | 14 | 1 | 17 | 0 | 0 | 0 |
| EB07 + EB08 + TD12 | 95 | 121 | 95 | 0 | 6 | 2 | 18 | 0 | 0 | 0 |
| vintage_eb10 | 86 | 122 | 92 | 0 | 4 | 2 | 24 | 0 | 0 | 0 |
| vintage_eb11 | 43 | 60 | 55 | 0 | 1 | 1 | 3 | 0 | 0 | 0 |
| vintage_eb12 | 43 | 70 | 64 | 0 | 3 | 0 | 3 | 0 | 0 | 0 |
| vintage_fc02 | 90 | 201 | 158 | 0 | 6 | 10 | 27 | 0 | 0 | 0 |
| TD10 + TD11 | 34 | 26 | 25 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |


## Simulator gaps (not card bugs)


## Crashes and broken game states

None in 33640 fights (the game state is checked after every move).

## Cards no deck could hold

None: every playable card of these sets could be put in a legal deck.

## Every ability of every card

One file per set: each ability, whether it fired in the fights, and if not, why (gate never met in these decks / never offered / the AI never chose it), with the eager and forced results.

- [Customs (D-IB01, TD08/TD09 reprints)](card_bug_report_20261111/coverage_customs.md)
- [BT10 + TD08/TD09](card_bug_report_20261111/coverage_vintage_bt10.md)
- [BT11](card_bug_report_20261111/coverage_vintage_bt11.md)
- [BT12](card_bug_report_20261111/coverage_vintage_bt12.md)
- [BT13 + TD13](card_bug_report_20261111/coverage_vintage_bt13.md)
- [BT14](card_bug_report_20261111/coverage_vintage_bt14.md)
- [BT15 + TD14](card_bug_report_20261111/coverage_vintage_bt15.md)
- [vintage_bt16](card_bug_report_20261111/coverage_vintage_bt16.md)
- [vintage_bt17](card_bug_report_20261111/coverage_vintage_bt17.md)
- [EB06 + EB09](card_bug_report_20261111/coverage_vintage_eb06_eb09.md)
- [EB07 + EB08 + TD12](card_bug_report_20261111/coverage_vintage_eb07_eb08_td12.md)
- [vintage_eb10](card_bug_report_20261111/coverage_vintage_eb10.md)
- [vintage_eb11](card_bug_report_20261111/coverage_vintage_eb11.md)
- [vintage_eb12](card_bug_report_20261111/coverage_vintage_eb12.md)
- [vintage_fc02](card_bug_report_20261111/coverage_vintage_fc02.md)
- [TD10 + TD11](card_bug_report_20261111/coverage_vintage_td10_td11.md)

## How this was made

