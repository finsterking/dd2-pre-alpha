# Card bug report, 2026-11-18_g_all


## Summary

| Set (mod) | Cards | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced | Triggered, condition never held | Never fired | Not played | Card-data findings | Inferred | Behaviour flags (unread) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Customs (D-IB01, TD08/TD09 reprints) | 34 | 26 | 24 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| BT10 + TD08/TD09 | 114 | 160 | 133 | 0 | 10 | 0 | 17 | 0 | 0 | 0 | 0 |
| BT11 | 114 | 169 | 133 | 0 | 11 | 2 | 23 | 0 | 0 | 0 | 0 |
| BT12 | 114 | 196 | 162 | 0 | 16 | 2 | 16 | 0 | 0 | 0 | 0 |
| BT13 + TD13 | 131 | 233 | 200 | 0 | 19 | 2 | 12 | 0 | 0 | 0 | 0 |
| BT14 | 114 | 214 | 185 | 0 | 13 | 1 | 15 | 0 | 0 | 0 | 2 |
| BT15 + TD14 | 132 | 219 | 166 | 0 | 20 | 3 | 30 | 0 | 0 | 0 | 0 |
| vintage_bt16 | 181 | 260 | 240 | 0 | 4 | 3 | 13 | 0 | 0 | 0 | 0 |
| vintage_bt17 | 181 | 258 | 243 | 0 | 2 | 0 | 13 | 0 | 0 | 0 | 2 |
| EB06 + EB09 | 80 | 121 | 85 | 0 | 13 | 2 | 21 | 0 | 0 | 0 | 0 |
| EB07 + EB08 + TD12 | 95 | 121 | 97 | 0 | 6 | 1 | 17 | 0 | 0 | 0 | 0 |
| vintage_eb10 | 86 | 122 | 95 | 0 | 3 | 0 | 24 | 0 | 0 | 0 | 0 |
| vintage_eb11 | 43 | 60 | 56 | 0 | 1 | 0 | 3 | 0 | 0 | 0 | 0 |
| vintage_eb12 | 43 | 70 | 64 | 0 | 3 | 0 | 3 | 0 | 0 | 0 | 0 |
| vintage_fc02 | 90 | 201 | 3 | 0 | 0 | 1 | 0 | 197 | 0 | 0 | 0 |
| vintage_g_bt01 | 115 | 149 | 135 | 0 | 4 | 3 | 7 | 0 | 0 | 0 | 0 |
| vintage_g_bt02 | 115 | 162 | 129 | 0 | 14 | 7 | 12 | 0 | 0 | 0 | 1 |
| vintage_g_bt03 | 116 | 160 | 136 | 0 | 3 | 8 | 13 | 0 | 0 | 0 | 1 |
| vintage_g_bt04 | 122 | 172 | 141 | 0 | 9 | 10 | 12 | 0 | 0 | 0 | 0 |
| vintage_g_bt05 | 117 | 164 | 143 | 0 | 8 | 5 | 8 | 0 | 0 | 0 | 6 |
| vintage_g_cb01 | 60 | 95 | 74 | 0 | 5 | 10 | 6 | 0 | 0 | 0 | 0 |
| vintage_g_cb02 | 46 | 68 | 51 | 0 | 2 | 11 | 4 | 0 | 0 | 0 | 0 |
| vintage_g_cmb01 | 51 | 73 | 61 | 0 | 1 | 7 | 4 | 0 | 0 | 0 | 0 |
| vintage_g_eb01 | 39 | 53 | 37 | 0 | 8 | 3 | 5 | 0 | 0 | 0 | 0 |
| vintage_g_fc01 | 50 | 102 | 82 | 0 | 13 | 5 | 2 | 0 | 0 | 0 | 1 |
| vintage_g_fc02 | 48 | 80 | 57 | 0 | 5 | 13 | 5 | 0 | 0 | 0 | 2 |
| vintage_g_ld01 | 15 | 17 | 15 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| vintage_g_tcb01 | 87 | 165 | 114 | 0 | 12 | 9 | 30 | 0 | 0 | 0 | 0 |
| vintage_g_td01_td03 | 57 | 57 | 50 | 0 | 1 | 0 | 6 | 0 | 0 | 0 | 0 |
| vintage_g_td04 | 19 | 19 | 15 | 0 | 1 | 1 | 2 | 0 | 0 | 0 | 0 |
| vintage_g_td05 | 19 | 20 | 18 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| vintage_g_td06 | 19 | 18 | 16 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 3 |
| vintage_g_td07 | 19 | 20 | 17 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 |
| vintage_mt01 | 7 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 |
| TD10 + TD11 | 34 | 26 | 25 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |


## Behaviour flags from the hunt (18 abilities)

What happened in the fights unlike the printed text (1/Turn twice, CB/SB above the printed cost, once per battle twice, more cards moved than printed, INVARIANT state checks) or a delayed part the game drops. Each is a lead to read, not a verdict; `Card-data findings` above counts only hand-checked findings.

| Set | Code | Card | # | Flag | Times |
|---|---|---|---:|---|---:|
| BT14 | BT14/006 | Dauntless Dominate Dragon "Яeverse" | 3 | 1/Turn printed, resolved twice in a turn | 420 |
| BT14 | BT14/S06 | Dauntless Dominate Dragon "Яeverse" | 3 | 1/Turn printed, resolved twice in a turn | 122 |
| vintage_bt17 | BT17/007 | Star-vader, Venom Dancer | 2 | Counter Blast 2 paid, 1 printed | 142 |
| vintage_bt17 | BT17/S10 | Star-vader, Venom Dancer | 2 | Counter Blast 2 paid, 1 printed | 214 |
| vintage_g_bt02 | G-BT02/033 | Immortality Professor, Phoeniciax | 1 | NOT IMPLEMENTED: delayed row held by a G unit on 'this card' (0x23): lost in game Immortality Professor, Phoeniciax | 407 |
| vintage_g_bt03 | G-BT03/051 | Demon World Castle, Streitenturm | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Demon World Castle, Streitenturm | 3 |
| vintage_g_bt05 | G-BT05/008 | Jester Demonic Dragon, Lunatec Dragon | 2 | INVARIANT: a card in the soul kept a bonus | 2 |
| vintage_g_bt05 | G-BT05/010 | Clockfencer Dragon | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Clockfencer Dragon | 14 |
| vintage_g_bt05 | G-BT05/037 | Flying Peryton | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Flying Peryton | 9 |
| vintage_g_bt05 | G-BT05/078 | Fullsmile Wyvern | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Fullsmile Wyvern | 1 |
| vintage_g_bt05 | G-BT05/082 | Hellsgate Magician | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Hellsgate Magician | 2 |
| vintage_g_bt05 | G-BT05/S08 | Clockfencer Dragon | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Clockfencer Dragon | 14 |
| vintage_g_fc01 | G-FC01/012 | Rikudo Stealth Dragon, Jorurirakan | 1 | NOT IMPLEMENTED: delayed row held by a G unit on 'this card' (0x23): lost in game Rikudo Stealth Dragon, Jorurirakan | 197 |
| vintage_g_fc02 | G-FC02/042 | Reform-calling Gear Eagle | 2 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Reform-calling Gear Eagle | 1 |
| vintage_g_fc02 | G-FC02/043 | Seven Seas Sage, Plegeton | 2 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Seven Seas Sage, Plegeton | 90 |
| vintage_g_td06 | G-TD06/002 | Classicgun Dragon | 1 | NOT IMPLEMENTED: delayed row held by a G unit on 'this card' (0x23): lost in game Interdimensional Beast, Metallica Phoenix | 11 |
| vintage_g_td06 | G-TD06/007 | History-maker Dragon | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) History-maker Dragon | 3 |
| vintage_g_td06 | G-TD06/011 | Timebreak Dragon | 1 | NOT IMPLEMENTED: delayed row held by a card that moved since: not run (as the game) Timebreak Dragon | 5 |

## Simulator gaps (not card bugs)


Codes vgsim does not know, met while our cards resolved (12 codes; the abilities that use them are marked `gap` in the per-set files):

| Code | Times met | Sets |
|---|---:|---|
| delayed row held by a G unit on 'this card' (0x23): lost in game Immortality Professor, Phoeniciax | 407 | vintage_g_bt02 |
| delayed row held by a G unit on 'this card' (0x23): lost in game Rikudo Stealth Dragon, Jorurirakan | 197 | vintage_g_fc01 |
| delayed row held by a card that moved since: not run (as the game) Seven Seas Sage, Plegeton | 90 | vintage_g_fc02 |
| delayed row held by a card that moved since: not run (as the game) Clockfencer Dragon | 28 | vintage_g_bt05 |
| delayed row held by a G unit on 'this card' (0x23): lost in game Interdimensional Beast, Metallica Phoenix | 11 | vintage_g_td06 |
| delayed row held by a card that moved since: not run (as the game) Flying Peryton | 9 | vintage_g_bt05 |
| delayed row held by a card that moved since: not run (as the game) Timebreak Dragon | 5 | vintage_g_td06 |
| delayed row held by a card that moved since: not run (as the game) Demon World Castle, Streitenturm | 3 | vintage_g_bt03 |
| delayed row held by a card that moved since: not run (as the game) History-maker Dragon | 3 | vintage_g_td06 |
| delayed row held by a card that moved since: not run (as the game) Hellsgate Magician | 2 | vintage_g_bt05 |
| delayed row held by a card that moved since: not run (as the game) Fullsmile Wyvern | 1 | vintage_g_bt05 |
| delayed row held by a card that moved since: not run (as the game) Reform-calling Gear Eagle | 1 | vintage_g_fc02 |

## Crashes and broken game states

None in 270700 fights (the game state is checked after every move).

## Cards no deck could hold

None: every playable card of these sets could be put in a legal deck.

## Every ability of every card

One file per set: each ability, whether it fired in the fights, and if not, why (gate never met in these decks / never offered / the AI never chose it), with the eager and forced results.

- [Customs (D-IB01, TD08/TD09 reprints)](card_bug_report_20261118_g_all/coverage_customs.md)
- [BT10 + TD08/TD09](card_bug_report_20261118_g_all/coverage_vintage_bt10.md)
- [BT11](card_bug_report_20261118_g_all/coverage_vintage_bt11.md)
- [BT12](card_bug_report_20261118_g_all/coverage_vintage_bt12.md)
- [BT13 + TD13](card_bug_report_20261118_g_all/coverage_vintage_bt13.md)
- [BT14](card_bug_report_20261118_g_all/coverage_vintage_bt14.md)
- [BT15 + TD14](card_bug_report_20261118_g_all/coverage_vintage_bt15.md)
- [vintage_bt16](card_bug_report_20261118_g_all/coverage_vintage_bt16.md)
- [vintage_bt17](card_bug_report_20261118_g_all/coverage_vintage_bt17.md)
- [EB06 + EB09](card_bug_report_20261118_g_all/coverage_vintage_eb06_eb09.md)
- [EB07 + EB08 + TD12](card_bug_report_20261118_g_all/coverage_vintage_eb07_eb08_td12.md)
- [vintage_eb10](card_bug_report_20261118_g_all/coverage_vintage_eb10.md)
- [vintage_eb11](card_bug_report_20261118_g_all/coverage_vintage_eb11.md)
- [vintage_eb12](card_bug_report_20261118_g_all/coverage_vintage_eb12.md)
- [vintage_fc02](card_bug_report_20261118_g_all/coverage_vintage_fc02.md)
- [vintage_g_bt01](card_bug_report_20261118_g_all/coverage_vintage_g_bt01.md)
- [vintage_g_bt02](card_bug_report_20261118_g_all/coverage_vintage_g_bt02.md)
- [vintage_g_bt03](card_bug_report_20261118_g_all/coverage_vintage_g_bt03.md)
- [vintage_g_bt04](card_bug_report_20261118_g_all/coverage_vintage_g_bt04.md)
- [vintage_g_bt05](card_bug_report_20261118_g_all/coverage_vintage_g_bt05.md)
- [vintage_g_cb01](card_bug_report_20261118_g_all/coverage_vintage_g_cb01.md)
- [vintage_g_cb02](card_bug_report_20261118_g_all/coverage_vintage_g_cb02.md)
- [vintage_g_cmb01](card_bug_report_20261118_g_all/coverage_vintage_g_cmb01.md)
- [vintage_g_eb01](card_bug_report_20261118_g_all/coverage_vintage_g_eb01.md)
- [vintage_g_fc01](card_bug_report_20261118_g_all/coverage_vintage_g_fc01.md)
- [vintage_g_fc02](card_bug_report_20261118_g_all/coverage_vintage_g_fc02.md)
- [vintage_g_ld01](card_bug_report_20261118_g_all/coverage_vintage_g_ld01.md)
- [vintage_g_tcb01](card_bug_report_20261118_g_all/coverage_vintage_g_tcb01.md)
- [vintage_g_td01_td03](card_bug_report_20261118_g_all/coverage_vintage_g_td01_td03.md)
- [vintage_g_td04](card_bug_report_20261118_g_all/coverage_vintage_g_td04.md)
- [vintage_g_td05](card_bug_report_20261118_g_all/coverage_vintage_g_td05.md)
- [vintage_g_td06](card_bug_report_20261118_g_all/coverage_vintage_g_td06.md)
- [vintage_g_td07](card_bug_report_20261118_g_all/coverage_vintage_g_td07.md)
- [vintage_mt01](card_bug_report_20261118_g_all/coverage_vintage_mt01.md)
- [TD10 + TD11](card_bug_report_20261118_g_all/coverage_vintage_td10_td11.md)

## How this was made

