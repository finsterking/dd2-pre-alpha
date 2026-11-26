# Card bug report, 2026-11-18_author


## Summary

| Set (mod) | Cards | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced | Triggered, condition never held | Never fired | Not played | Card-data findings | Inferred |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| collabs | 90 | 159 | 0 | 0 | 0 | 0 | 0 | 159 | 0 | 0 |
| Customs (D-IB01, TD08/TD09 reprints) | 44 | 51 | 24 | 0 | 0 | 0 | 2 | 25 | 0 | 0 |
| DZ-BT09 | 253 | 447 | 8 | 0 | 0 | 1 | 1 | 437 | 0 | 0 |
| DZ-BT10 | 237 | 393 | 0 | 0 | 0 | 0 | 0 | 393 | 0 | 0 |
| DZ-BT11 (author's) | 273 | 520 | 0 | 0 | 0 | 0 | 0 | 520 | 0 | 0 |
| DZ-BT12 | 234 | 443 | 8 | 0 | 0 | 0 | 0 | 435 | 0 | 0 |
| dzlbt02 | 213 | 380 | 7 | 0 | 0 | 1 | 2 | 370 | 0 | 0 |
| PR promos (author's) | 273 | 430 | 4 | 0 | 0 | 0 | 3 | 423 | 0 | 0 |
| BT10 + TD08/TD09 | 114 | 160 | 4 | 0 | 0 | 0 | 1 | 155 | 0 | 0 |
| BT11 | 114 | 169 | 0 | 0 | 0 | 0 | 0 | 169 | 0 | 0 |
| BT12 | 114 | 196 | 18 | 0 | 0 | 0 | 7 | 171 | 0 | 0 |
| BT13 + TD13 | 131 | 233 | 16 | 0 | 0 | 0 | 2 | 215 | 0 | 0 |
| BT14 | 114 | 214 | 7 | 0 | 0 | 0 | 2 | 205 | 0 | 0 |
| BT15 + TD14 | 132 | 201 | 15 | 0 | 0 | 0 | 0 | 186 | 0 | 0 |
| vintage_bt16 | 181 | 260 | 16 | 0 | 0 | 0 | 1 | 243 | 0 | 0 |
| vintage_bt17 | 181 | 258 | 14 | 0 | 0 | 2 | 1 | 241 | 0 | 0 |
| EB06 + EB09 | 80 | 121 | 0 | 0 | 0 | 0 | 0 | 121 | 0 | 0 |
| EB07 + EB08 + TD12 | 95 | 121 | 13 | 0 | 0 | 0 | 2 | 106 | 0 | 0 |
| vintage_eb10 | 86 | 122 | 0 | 0 | 0 | 0 | 0 | 122 | 0 | 0 |
| vintage_eb11 | 43 | 60 | 0 | 0 | 0 | 0 | 0 | 60 | 0 | 0 |
| vintage_eb12 | 43 | 70 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 |
| vintage_fc02 | 90 | 201 | 0 | 0 | 0 | 0 | 0 | 201 | 0 | 0 |
| vintage_g_bt01 | 115 | 149 | 0 | 0 | 0 | 0 | 0 | 149 | 0 | 0 |
| vintage_g_bt02 | 115 | 162 | 0 | 0 | 0 | 0 | 0 | 162 | 0 | 0 |
| vintage_g_eb01 | 39 | 53 | 0 | 0 | 0 | 0 | 0 | 53 | 0 | 0 |
| vintage_g_td01_td03 | 57 | 57 | 49 | 0 | 0 | 0 | 8 | 0 | 0 | 0 |
| vintage_g_td04 | 19 | 19 | 16 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| vintage_g_td05 | 19 | 20 | 17 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| vintage_mt01 | 7 | 10 | 9 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| TD10 + TD11 | 34 | 26 | 24 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |


## Simulator gaps (not card bugs)


## Crashes and broken game states

None in 19000 fights (the game state is checked after every move).

## Cards no deck could hold

27 cards: vgsim cannot build a legal deck around these card types yet, so they were not tested.

| Set | Code | Card | Why |
|---|---|---|---|
| collabs | D-BT11/EX20 | Mushiking: King of the Beetles Machine | card type 23: vgsim cannot put it in a deck |
| collabs | D-BT12/EX31 | The Quintuplets' Memories | card type 23: vgsim cannot put it in a deck |
| collabs | DZ-BT05/EX36 | Love and Berry: Fashionable Witches Machine | card type 23: vgsim cannot put it in a deck |
| Customs (D-IB01, TD08/TD09 reprints) | D-IB01/T01 | Bomb | marker: vgsim cannot put it in a deck |
| DZ-BT09 | DZ-BT09/EX32 | Brave Knights Assemble! | token set order: vgsim cannot put it in a deck |
| DZ-BT09 | DZ-BT09/EX33 | Soul-Stirring Clash | token set order: vgsim cannot put it in a deck |
| DZ-BT10 | DZ-BT10/054 | Alfini Svatobogi | Lunarite order: vgsim cannot put it in a deck |
| DZ-BT10 | DZ-BT10/T01 | Noblesserose "Rosarossa" | token: vgsim cannot put it in a deck |
| DZ-BT10 | DZ-BT10/T02 | Plant | token: vgsim cannot put it in a deck |
| DZ-BT10 | DZ-BT10/FR24 | Alfini Svatobogi | Lunarite order: vgsim cannot put it in a deck |
| DZ-BT11 (author's) | DZ-BT11/093 | Galaxy Eternal Prison, Galactolus | Prison set order: vgsim cannot put it in a deck |
| DZ-BT11 (author's) | DZ-BT11/EX34 | Plant | token: vgsim cannot put it in a deck |
| DZ-BT11 (author's) | DZ-BT11/EX35 | A Silly But Fun Journey | token set order: vgsim cannot put it in a deck |
| DZ-BT12 | DZ-BT12/055 | Slaying Strategy: Raging Strike | card type 27: vgsim cannot put it in a deck |
| DZ-BT12 | DZ-BT12/T01 | Idealize Queen's Fort | token set order: vgsim cannot put it in a deck |
| DZ-BT12 | DZ-BT12/FR26 | Slaying Strategy: Raging Strike | card type 27: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1199 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1200 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1210 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1211 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1222 | Twilight Boundary | World set order: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1246 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1367 | Coming of Origin | Blessing order: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1368 | Auspicious Transmogrification | Blessing order: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1369 | A New Beginning | Blessing order: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1496 | Energy Generator | ride deck crest: vgsim cannot put it in a deck |
| PR promos (author's) | D-PR/1513 | Galaxy Eternal Prison, Galactolus | Prison set order: vgsim cannot put it in a deck |

## Every ability of every card

One file per set: each ability, whether it fired in the fights, and if not, why (gate never met in these decks / never offered / the AI never chose it), with the eager and forced results.

- [collabs](card_bug_report_20261118_author/coverage_collabs.md)
- [Customs (D-IB01, TD08/TD09 reprints)](card_bug_report_20261118_author/coverage_customs.md)
- [DZ-BT09](card_bug_report_20261118_author/coverage_dzbt09.md)
- [DZ-BT10](card_bug_report_20261118_author/coverage_dzbt10.md)
- [DZ-BT11 (author's)](card_bug_report_20261118_author/coverage_dzbt11.md)
- [DZ-BT12](card_bug_report_20261118_author/coverage_dzbt12.md)
- [dzlbt02](card_bug_report_20261118_author/coverage_dzlbt02.md)
- [PR promos (author's)](card_bug_report_20261118_author/coverage_pr.md)
- [BT10 + TD08/TD09](card_bug_report_20261118_author/coverage_vintage_bt10.md)
- [BT11](card_bug_report_20261118_author/coverage_vintage_bt11.md)
- [BT12](card_bug_report_20261118_author/coverage_vintage_bt12.md)
- [BT13 + TD13](card_bug_report_20261118_author/coverage_vintage_bt13.md)
- [BT14](card_bug_report_20261118_author/coverage_vintage_bt14.md)
- [BT15 + TD14](card_bug_report_20261118_author/coverage_vintage_bt15.md)
- [vintage_bt16](card_bug_report_20261118_author/coverage_vintage_bt16.md)
- [vintage_bt17](card_bug_report_20261118_author/coverage_vintage_bt17.md)
- [EB06 + EB09](card_bug_report_20261118_author/coverage_vintage_eb06_eb09.md)
- [EB07 + EB08 + TD12](card_bug_report_20261118_author/coverage_vintage_eb07_eb08_td12.md)
- [vintage_eb10](card_bug_report_20261118_author/coverage_vintage_eb10.md)
- [vintage_eb11](card_bug_report_20261118_author/coverage_vintage_eb11.md)
- [vintage_eb12](card_bug_report_20261118_author/coverage_vintage_eb12.md)
- [vintage_fc02](card_bug_report_20261118_author/coverage_vintage_fc02.md)
- [vintage_g_bt01](card_bug_report_20261118_author/coverage_vintage_g_bt01.md)
- [vintage_g_bt02](card_bug_report_20261118_author/coverage_vintage_g_bt02.md)
- [vintage_g_eb01](card_bug_report_20261118_author/coverage_vintage_g_eb01.md)
- [vintage_g_td01_td03](card_bug_report_20261118_author/coverage_vintage_g_td01_td03.md)
- [vintage_g_td04](card_bug_report_20261118_author/coverage_vintage_g_td04.md)
- [vintage_g_td05](card_bug_report_20261118_author/coverage_vintage_g_td05.md)
- [vintage_mt01](card_bug_report_20261118_author/coverage_vintage_mt01.md)
- [TD10 + TD11](card_bug_report_20261118_author/coverage_vintage_td10_td11.md)

## How this was made

