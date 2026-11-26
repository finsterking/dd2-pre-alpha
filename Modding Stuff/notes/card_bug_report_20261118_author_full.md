# Card bug report, 2026-11-18_author_full


## Summary

| Set (mod) | Cards | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced | Triggered, condition never held | Never fired | Not played | Card-data findings | Inferred | Behaviour flags (unread) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| collabs | 90 | 159 | 65 | 0 | 11 | 14 | 58 | 11 | 0 | 0 | 0 |
| Customs (D-IB01, TD08/TD09 reprints) | 44 | 51 | 41 | 0 | 2 | 0 | 6 | 2 | 0 | 0 | 0 |
| DZ-BT09 | 253 | 447 | 252 | 0 | 59 | 21 | 111 | 4 | 0 | 0 | 0 |
| DZ-BT10 | 237 | 393 | 217 | 0 | 84 | 41 | 45 | 6 | 0 | 0 | 0 |
| DZ-BT11 (author's) | 273 | 520 | 302 | 0 | 71 | 45 | 96 | 6 | 0 | 0 | 4 |
| DZ-BT12 | 234 | 443 | 243 | 0 | 78 | 42 | 73 | 7 | 0 | 0 | 1 |
| dzlbt02 | 213 | 380 | 205 | 0 | 77 | 32 | 66 | 0 | 0 | 0 | 0 |
| PR promos (author's) | 273 | 430 | 252 | 0 | 51 | 16 | 101 | 10 | 0 | 0 | 1 |
| BT10 + TD08/TD09 | 114 | 160 | 130 | 0 | 9 | 0 | 21 | 0 | 0 | 0 | 0 |
| BT11 | 114 | 169 | 132 | 0 | 11 | 2 | 24 | 0 | 0 | 0 | 1 |
| BT12 | 114 | 196 | 163 | 0 | 15 | 1 | 17 | 0 | 0 | 0 | 2 |
| BT13 + TD13 | 131 | 233 | 198 | 1 | 19 | 1 | 14 | 0 | 0 | 0 | 4 |
| BT14 | 114 | 214 | 184 | 0 | 14 | 0 | 16 | 0 | 0 | 0 | 7 |
| BT15 + TD14 | 132 | 201 | 162 | 0 | 7 | 7 | 25 | 0 | 0 | 0 | 1 |
| vintage_bt16 | 181 | 260 | 240 | 0 | 4 | 4 | 12 | 0 | 0 | 0 | 0 |
| vintage_bt17 | 181 | 258 | 238 | 0 | 2 | 4 | 14 | 0 | 0 | 0 | 2 |
| EB06 + EB09 | 80 | 121 | 88 | 0 | 14 | 3 | 16 | 0 | 0 | 0 | 0 |
| EB07 + EB08 + TD12 | 95 | 121 | 95 | 0 | 6 | 3 | 17 | 0 | 0 | 0 | 1 |
| vintage_eb10 | 86 | 122 | 93 | 1 | 3 | 2 | 23 | 0 | 0 | 0 | 4 |
| vintage_eb11 | 43 | 60 | 55 | 0 | 1 | 1 | 3 | 0 | 0 | 0 | 0 |
| vintage_eb12 | 43 | 70 | 61 | 0 | 4 | 0 | 5 | 0 | 0 | 0 | 0 |
| vintage_fc02 | 90 | 201 | 162 | 1 | 5 | 8 | 25 | 0 | 0 | 0 | 0 |
| vintage_g_bt01 | 115 | 149 | 137 | 0 | 2 | 3 | 7 | 0 | 0 | 0 | 0 |
| vintage_g_bt02 | 115 | 162 | 141 | 0 | 7 | 4 | 10 | 0 | 0 | 0 | 0 |
| vintage_g_eb01 | 39 | 53 | 43 | 0 | 6 | 1 | 3 | 0 | 0 | 0 | 0 |
| vintage_g_td01_td03 | 57 | 57 | 51 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 |
| vintage_g_td04 | 19 | 19 | 16 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 |
| vintage_g_td05 | 19 | 20 | 18 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| vintage_mt01 | 7 | 10 | 9 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| TD10 + TD11 | 34 | 26 | 24 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |


## Behaviour flags from the hunt (28 abilities)

What happened in the fights unlike the printed text (1/Turn twice, CB/SB above the printed cost, once per battle twice, more cards moved than printed, INVARIANT state checks) or a delayed part the game drops. Each is a lead to read, not a verdict; `Card-data findings` above counts only hand-checked findings.

| Set | Code | Card | # | Flag | Times |
|---|---|---|---:|---|---:|
| DZ-BT11 (author's) | DZ-BT11/011 | Knight of Severance, Selivant | 0 | NOT IMPLEMENTED: delayed row on a card this resolution moved: lost in game Knight of Severance, Selivant | 56 |
| DZ-BT11 (author's) | DZ-BT11/114 | Arise Harmony, Fortarna | 2 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Arise Harmony, Fortarna | 1 |
| DZ-BT11 (author's) | DZ-BT11/FFR11 | Knight of Severance, Selivant | 0 | NOT IMPLEMENTED: delayed row on a card this resolution moved: lost in game Knight of Severance, Selivant | 65 |
| DZ-BT11 (author's) | DZ-BT11/SR23 | Knight of Severance, Selivant | 0 | NOT IMPLEMENTED: delayed row on a card this resolution moved: lost in game Knight of Severance, Selivant | 65 |
| DZ-BT12 | DZ-BT12/082 | Nocti Vagant | 0 | NOT IMPLEMENTED: delayed row on a card this resolution moved: lost in game Nocti Vagant | 68 |
| PR promos (author's) | D-PR/1385 | Imagine This! Snapshot with Marlean! Miss Downer | 3 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Imagine This! Snapshot with Marlean! Miss Downer | 66 |
| BT11 | BT11/061 | Breath of Demise, Vulcan | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Breath of Demise, Vulcan | 2 |
| BT12 | BT12/041 | Silver Thorn Beast Tamer, Maricica | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Silver Thorn Beast Tamer, Maricica | 2 |
| BT12 | BT12/093 | Silver Thorn Beast Tamer, Ana | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Silver Thorn Beast Tamer, Ana | 10 |
| BT13 + TD13 | BT13/002 | Shura Stealth Dragon, Kujikiricongo | 3 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Shura Stealth Dragon, Kujikiricongo | 42 |
| BT13 + TD13 | BT13/016 | Lord of the Seven Seas, Nightmist | 3 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Lord of the Seven Seas, Nightmist | 18 |
| BT13 + TD13 | BT13/053 | Tempest Stealth Rogue, Fuuki | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Tempest Stealth Rogue, Fuuki | 269 |
| BT13 + TD13 | BT13/S02 | Shura Stealth Dragon, Kujikiricongo | 3 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Shura Stealth Dragon, Kujikiricongo | 3 |
| BT14 | BT14/006 | Dauntless Dominate Dragon "Яeverse" | 3 | 1/Turn printed, resolved twice in a turn | 120 |
| BT14 | BT14/014 | Covert Demonic Dragon, Kagura Bloome | 3 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Covert Demonic Dragon, Kagura Bloome | 4 |
| BT14 | BT14/036 | Demonic Hair Stealth Rogue, Grenjin | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Demonic Hair Stealth Rogue, Grenjin | 2 |
| BT14 | BT14/045 | Jewel Knight, Tranmy | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Jewel Knight, Tranmy | 11 |
| BT14 | BT14/047 | Jewel Knight, Melmy | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Jewel Knight, Melmy | 1 |
| BT14 | BT14/060 | Sacred Twin Beast, White Lion | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Sacred Twin Beast, White Lion | 1 |
| BT14 | BT14/S06 | Dauntless Dominate Dragon "Яeverse" | 3 | 1/Turn printed, resolved twice in a turn | 36 |
| BT15 + TD14 | BT15/023 | Wily Revenger, Mana | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Wily Revenger, Mana | 11 |
| vintage_bt17 | BT17/007 | Star-vader, Venom Dancer | 2 | Counter Blast 2 paid, 1 printed | 29 |
| vintage_bt17 | BT17/S10 | Star-vader, Venom Dancer | 2 | Counter Blast 2 paid, 1 printed | 92 |
| EB07 + EB08 + TD12 | EB07/018 | Battle Sister, Caramel | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Battle Sister, Caramel | 2 |
| vintage_eb10 | EB10/003B | Duo True Sister, Meer | 3 | INVARIANT: one effect moved 5 cards, the text counts at most 4 | 8 |
| vintage_eb10 | EB10/003W | Duo True Sister, Meer | 3 | INVARIANT: one effect moved 5 cards, the text counts at most 4 | 4 |
| vintage_eb10 | EB10/S03B | Duo True Sister, Meer | 3 | INVARIANT: one effect moved 5 cards, the text counts at most 4 | 1 |
| vintage_eb10 | EB10/S03W | Duo True Sister, Meer | 3 | INVARIANT: one effect moved 5 cards, the text counts at most 4 | 4 |

## Simulator gaps (not card bugs)


Codes vgsim does not know, met while our cards resolved (19 codes; the abilities that use them are marked `gap` in the per-set files):

| Code | Times met | Sets |
|---|---:|---|
| action 606 | 834 | collabs |
| delayed row held by a card that moved since: not run (as the game) Tempest Stealth Rogue, Fuuki | 269 | BT13 + TD13 |
| delayed row on a card this resolution moved: lost in game Knight of Severance, Selivant | 186 | DZ-BT11 (author's) |
| condition 1225 | 163 | collabs |
| delayed row on a card this resolution moved: lost in game Nocti Vagant | 68 | DZ-BT12 |
| delayed row held by a card that moved since: not run (as the game) Imagine This! Snapshot with Marlean! Miss Downer | 66 | PR promos (author's) |
| delayed row held by a card that moved since: not run (as the game) Shura Stealth Dragon, Kujikiricongo | 45 | BT13 + TD13 |
| delayed row held by a card that moved since: not run (as the game) Lord of the Seven Seas, Nightmist | 18 | BT13 + TD13 |
| delayed row held by a card that moved since: not run (as the game) Jewel Knight, Tranmy | 11 | BT14 |
| delayed row held by a card that moved since: not run (as the game) Wily Revenger, Mana | 11 | BT15 + TD14 |
| delayed row held by a card that moved since: not run (as the game) Silver Thorn Beast Tamer, Ana | 10 | BT12 |
| delayed row held by a card that moved since: not run (as the game) Covert Demonic Dragon, Kagura Bloome | 4 | BT14 |
| delayed row held by a card that moved since: not run (as the game) Breath of Demise, Vulcan | 2 | BT11 |
| delayed row held by a card that moved since: not run (as the game) Silver Thorn Beast Tamer, Maricica | 2 | BT12 |
| delayed row held by a card that moved since: not run (as the game) Demonic Hair Stealth Rogue, Grenjin | 2 | BT14 |
| delayed row held by a card that moved since: not run (as the game) Battle Sister, Caramel | 2 | EB07 + EB08 + TD12 |
| delayed row held by a card that moved since: not run (as the game) Arise Harmony, Fortarna | 1 | DZ-BT11 (author's) |
| delayed row held by a card that moved since: not run (as the game) Jewel Knight, Melmy | 1 | BT14 |
| delayed row held by a card that moved since: not run (as the game) Sacred Twin Beast, White Lion | 1 | BT14 |

## Crashes and broken game states

None in 154500 fights (the game state is checked after every move).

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

- [collabs](card_bug_report_20261118_author_full/coverage_collabs.md)
- [Customs (D-IB01, TD08/TD09 reprints)](card_bug_report_20261118_author_full/coverage_customs.md)
- [DZ-BT09](card_bug_report_20261118_author_full/coverage_dzbt09.md)
- [DZ-BT10](card_bug_report_20261118_author_full/coverage_dzbt10.md)
- [DZ-BT11 (author's)](card_bug_report_20261118_author_full/coverage_dzbt11.md)
- [DZ-BT12](card_bug_report_20261118_author_full/coverage_dzbt12.md)
- [dzlbt02](card_bug_report_20261118_author_full/coverage_dzlbt02.md)
- [PR promos (author's)](card_bug_report_20261118_author_full/coverage_pr.md)
- [BT10 + TD08/TD09](card_bug_report_20261118_author_full/coverage_vintage_bt10.md)
- [BT11](card_bug_report_20261118_author_full/coverage_vintage_bt11.md)
- [BT12](card_bug_report_20261118_author_full/coverage_vintage_bt12.md)
- [BT13 + TD13](card_bug_report_20261118_author_full/coverage_vintage_bt13.md)
- [BT14](card_bug_report_20261118_author_full/coverage_vintage_bt14.md)
- [BT15 + TD14](card_bug_report_20261118_author_full/coverage_vintage_bt15.md)
- [vintage_bt16](card_bug_report_20261118_author_full/coverage_vintage_bt16.md)
- [vintage_bt17](card_bug_report_20261118_author_full/coverage_vintage_bt17.md)
- [EB06 + EB09](card_bug_report_20261118_author_full/coverage_vintage_eb06_eb09.md)
- [EB07 + EB08 + TD12](card_bug_report_20261118_author_full/coverage_vintage_eb07_eb08_td12.md)
- [vintage_eb10](card_bug_report_20261118_author_full/coverage_vintage_eb10.md)
- [vintage_eb11](card_bug_report_20261118_author_full/coverage_vintage_eb11.md)
- [vintage_eb12](card_bug_report_20261118_author_full/coverage_vintage_eb12.md)
- [vintage_fc02](card_bug_report_20261118_author_full/coverage_vintage_fc02.md)
- [vintage_g_bt01](card_bug_report_20261118_author_full/coverage_vintage_g_bt01.md)
- [vintage_g_bt02](card_bug_report_20261118_author_full/coverage_vintage_g_bt02.md)
- [vintage_g_eb01](card_bug_report_20261118_author_full/coverage_vintage_g_eb01.md)
- [vintage_g_td01_td03](card_bug_report_20261118_author_full/coverage_vintage_g_td01_td03.md)
- [vintage_g_td04](card_bug_report_20261118_author_full/coverage_vintage_g_td04.md)
- [vintage_g_td05](card_bug_report_20261118_author_full/coverage_vintage_g_td05.md)
- [vintage_mt01](card_bug_report_20261118_author_full/coverage_vintage_mt01.md)
- [TD10 + TD11](card_bug_report_20261118_author_full/coverage_vintage_td10_td11.md)

## How this was made

