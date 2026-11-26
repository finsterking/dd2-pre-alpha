# Card bug report, 2026-11-06: your vintage decks

## Abilities that do nothing in the game (no real row)

The hunt only watches rows that exist, so these never show up in fights. **0 vintage abilities do nothing as printed** (a placeholder row copied from D-BT05/039#1 with keyword 0 counts, even if that row fires). Plus 4 reminder-text rows (nothing to do) and 55 standard abilities (DZ-BT12 and others, for the standard report later).


Reminder-text rows (no ability, nothing to fix): BT15/005 #1, BT15/008 #1, BT15/S05 #1, BT15/S08 #1.

## Rows that cannot work as printed (shape check)

The fights play a row exactly as the game does, so a row that is wrong in the same way in both never looks broken there. This check reads each mod row against its printed text: an "if you did" condition needs an earlier step that does that thing (VGDD2.exe's per-ability result list, retail's pairings), and "placed on {RC} from your deck / hand / soul / drop" needs an event that only fires from there. **0 vintage rows** fail it (plus 2 standard: DZ-BT11/118 #0, DZ-BT12/073 #0).


**Scope: only your own vintage decks in DD2** — the 34 vintage decks in your deck library (`Saved Games/VGDD2/DeckLibrary/library.bin`, read only, written 15:20 today). CPU recipes, deck lists and generated decks are left out (their results stay on disk).

- **Fights:** each deck played 1000 checked fights against itself (a mirror), both sides by vgsim's greedy AI: **34,000 fights**. vgsim is our own Vanguard engine that runs the game's ability rows; it checks the game state after every move.
- **Cards reviewed:** every card of our mods in these decks (BT10-BT15, TD08-TD14, EB06-EB09). The author's sets (DZ-BT11, PR) are standard, so none are in your vintage decks. Retail cards in your decks were played but are not reviewed here.
- **Abilities the AI never used** were replayed in your decks with an AI that always uses them (50 fights each, the *eager* pass) and resolved once on a set-up board (the *forced* pass). Abilities that still never fired say why.

Findings are sorted by where the fault lives: our card data, the author's data, rows copied from retail, and simulator gaps (listed separately: not card bugs). **(inferred)** = read from the rows and retail evidence, not seen in the game; check it in the game.

## Summary

| Set (mod) | Cards in your decks | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced | Triggered, condition never held | Never fired | Findings | Inferred |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Customs (D-IB01, TD08/TD09 reprints) | 12 | 5 | 3 | 0 | 1 | 0 | 1 | 0 | 0 |
| BT10 + TD08/TD09 | 9 | 14 | 9 | 0 | 2 | 0 | 3 | 0 | 0 |
| BT11 | 17 | 22 | 12 | 1 | 3 | 0 | 6 | 0 | 0 |
| BT12 | 21 | 23 | 17 | 0 | 1 | 0 | 5 | 0 | 0 |
| BT13 + TD13 | 57 | 87 | 43 | 11 | 15 | 1 | 17 | 0 | 0 |
| BT14 | 91 | 131 | 91 | 11 | 9 | 0 | 20 | 1 | 0 |
| BT15 + TD14 | 64 | 85 | 51 | 10 | 7 | 5 | 12 | 4 | 0 |
| EB06 + EB09 | 49 | 67 | 46 | 6 | 4 | 1 | 10 | 0 | 0 |
| EB07 + EB08 + TD12 | 26 | 27 | 16 | 2 | 5 | 0 | 4 | 0 | 0 |
| TD10 + TD11 | 13 | 10 | 6 | 0 | 3 | 0 | 1 | 0 | 0 |

In short: in 34,000 fights of your decks (engine 10.6.87, vintage_bt15 0.1.11) vgsim saw **no crash, no broken game state, no 1/Turn ability resolving twice and no Counter / Soul Blast paid beyond the printed cost**. Your known bugs: **Venus Luquier** now calls from the soul (fixed in 0.1.10 + 10.6.86); **Rubidium** still does nothing (its row is a placeholder, see the top table). **Omega Glendios's win** (10.6.87, action 561) works on a set-up board (test), but in your Glendios deck the opponent never had five locked cards at the start of your main phase: 629 checks, 0 wins; even with an AI that always uses Glendios's no-unlock ACT, 52 checks in 80 fights, 0 wins (five locked rear-guards is a full board). **Cold Death** (10.6.87, action 562) works on a set-up board (test: the opponent's top card goes face down onto the RC they pick, locked, with no placement events); it is not in your decks. **The Re-birth** now counts only your locked cards (0x10064). Grand Ezel Scissors still counts any player's (harmless in normal play).

Why abilities did not fire (details per card in the per-set files): Break Ride ("when X rides this unit" at LB4) needs a re-ride with four damage, which these fights rarely had; Legion never happened because the greedy AI does not Legion (with an AI that does, the TD14 Legion ACTs worked); Aqua Force's "Nth battle" abilities need the vanguard to attack late, and the greedy AI attacks with the vanguard first (Tetra-drive #0 was cancelled 2815 of 2815 times for that reason, not a card bug). Each of those abilities resolved correctly on a set-up board.

Other vintage findings from the earlier all-cards run (cards that are not in your decks: BT15/001 markup, EB08/027 text cost, BT12/062 duration) are kept in `card_bug_report_20261106/findings.json`.

**Withdrawn: the 0x20093 item (Chatnoir BT13/020 #3, Tetra-drive BT13/008 #3) is a FALSE ALARM, not a card bug.** It was checked against VGDD2.exe: zone low 0x93 swaps the player and runs the same code as 0x2c, which looks the card up in the game's global battle list and never at the unit holding the ability. So 0x20093 = "the opponent's vanguard is in the current battle" = it is being attacked, exactly "when your rear-guard attacks a vanguard". Retail Psychic Grey BT08/050 agrees (it reads 0x10093 from the booster). vgsim's reading was wrong and is fixed (simulator gap 6); the Chatnoir and Tetra-drive decks were re-run on the fixed reading: 0 crashes. Chatnoir, Tetra-drive, Cobalt Wave BT13/018 and Dolgal BT14/056 are fine on this point.

**Mirror audit** (`notes/vgsim/vgsim_mirror_audit_20261106.md`): every code and field shape the vintage mod rows use, with where vgsim's meaning comes from. 65 codes are read from VGDD2.exe, 23 come from our engine hooks, **187 are still UNVERIFIED (from text / intent only) and are not proven in game**. No vintage row uses a code that no retail card uses, but **34 field combinations are mod-only** (the code is retail, this use of it is not: e.g. 0x77 with a grade, 0x20093, a REST cost on the vanguard) and **85 card specs are marked GUESS / APPROX**; both lists are in the audit and are not proven in game until checked against the exe. Checked against the exe this round: zone lows 0x77, 0x2c, 0x93, 0x65, 0x66, 4 and 0xB.

vgsim reads the engine version from `mods/shared/native/dinput8_test.dll` (now 10.6.86, built 19:34) and applies our hooks only from the version that has them (0xFD needs 10.6.86). If the game runs an older engine than that file, tell me and I will pin it.

### Fix these first

1. **BT15/003 + BT15/S03 (#0) Liberator, Monarch Sanctuary Alfred** (United Sanctuary / Gold Paladin): FIXED in vintage_bt15 0.1.14 (2026-11-06). Was (reported by you in the game): the LB5 AUTO (+10000 / critical +1) also fired when you called Blaster Blade Liberator from your HAND, because the row triggered on event 64 ("another of your units is placed on RC", from anywhere). Now event 256 ("your other unit is placed on RC from the deck"), as retail D-BT12/082 and our BT12/052 / BT12/054; it shares event 64's trigger case, so the Blaster Blade Liberator name filter still works. A call from among the cards Alfred's own ACT looks at counts as from the deck (markers.c).
2. **BT15/014 + BT15/S10 (#0) Dragonic Burnout** (Dragon Empire / Kagero): FIXED in vintage_bt15 0.1.13. Was: it put the Overlord on the bottom but never asked for the Soul Blast 1, so nothing was retired. Step 1 used condition 45, which in VGDD2.exe is "this ability CALLED a card" (result type 3 from FightActCall / CallGuardian), and Burnout never calls. Now: condition 28 = "this ability put a card into the deck" (result type 0x24 from FightActReturnDeck), as retail DZ-LBT01/023 #0. vgsim had read 45 too loosely (any chosen card), so the fights never showed it; vgsim now reads 45/33/28/134 exactly as the exe does.
3. **BT15/032 (#0) Taboo Star-vader, Rubidium** (Star Gate / Link Joker): FIXED in vintage_bt15 0.1.12 + engine 10.6.88 (action 563, redirect.c). Was: it never did anything (no real row). Now vgsim mirrors action 563: the defender's attacked record (its vanguard's) becomes the chosen Я rear-guard and the guardians already called guard that unit. In 200 fights of deck 73 with 4 Rubidium it redirected in the very first fight (3 times); the redirected attack then hit and retired the rear-guard instead of damaging the vanguard.
4. **BT15/007 (#0) Silver Thorn Dragon Empress, Venus Luquier** (Dark Zone / Pale Moon): FIXED in vintage_bt15 0.1.10 + engine 10.6.86. Was: the LB4 ACT Soul-Charged 2 but never let you call from the soul, because the row used zone 0x80077 (the game's 0x77 takes its limit from the last card returned to hand, never from the select's grade 6). Now: zone 0x800FD (our 10.6.86 hook: total grade <= the select's grade).
5. **BT14/003 (#0) Salvation Lion, Grand Ezel Scissors** (United Sanctuary / Gold Paladin): "Unlock all of **your** locked cards" selects all of zone 0x10066, which in the game is ANY player's locked cards (exe 0x1400b7d71 sets both players; retail D-SS04/017 prints "any player's"), so it would also unlock the opponent's locked cards. In normal play the opponent has no locked cards during your turn unless you locked them, which Gold Paladin does not, so this did not show in your fights.

## Our card data (mods/<id>, specs in Modding Stuff/sets/<set>/cards)

| Code | Card | Nation / clan | Your decks | What is wrong | How often | Printed text vs what happened | Row / step | Suggested fix | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| BT15/003 + BT15/S03 (#0) | Liberator, Monarch Sanctuary Alfred | United Sanctuary / Gold Paladin | BT15 Sanctuary Alfred (71) | FIXED in vintage_bt15 0.1.14 (2026-11-06). Was (reported by you in the game): the LB5 AUTO (+10000 / critical +1) also fired when you called Blaster Blade Liberator from your HAND, because the row triggered on event 64 ("another of your units is placed on RC", from anywhere). Now event 256 ("your other unit is placed on RC from the deck"), as retail D-BT12/082 and our BT12/052 / BT12/054; it shares event 64's trigger case, so the Blaster Blade Liberator name filter still works. A call from among the cards Alfred's own ACT looks at counts as from the deck (markers.c). | every hand call of Blaster Blade Liberator with Alfred on VC at 5 damage (vgsim plays it exactly like the game, so the fights never looked wrong; the new shape check finds it) | printed: when your Blaster Blade Liberator is placed on RC from your deck; row: from anywhere | #0 event 64 -> 256, same trigger filter (name Blaster Blade Liberator); BT15/003 and BT15/S03 | Done in 0.1.14. Check it once in the game: a hand call gives nothing, a call from the deck (his ACT) gives +10000 / +1. | your report + screenshot (turn 13, VC 26000 / critical 2 after a hand call); vgsim test test_alfred_lb5_only_from_the_deck (hand call: critical 1; deck call: critical 2) |
| BT15/014 + BT15/S10 (#0) | Dragonic Burnout | Dragon Empire / Kagero | BT15 The Яe-birth (72) | FIXED in vintage_bt15 0.1.13. Was: it put the Overlord on the bottom but never asked for the Soul Blast 1, so nothing was retired. Step 1 used condition 45, which in VGDD2.exe is "this ability CALLED a card" (result type 3 from FightActCall / CallGuardian), and Burnout never calls. Now: condition 28 = "this ability put a card into the deck" (result type 0x24 from FightActReturnDeck), as retail DZ-LBT01/023 #0. vgsim had read 45 too loosely (any chosen card), so the fights never showed it; vgsim now reads 45/33/28/134 exactly as the exe does. | every resolution before 0.1.13 | printed: if you put a card on the bottom this way, [SB1] retire; was: never asked | #0 step 1 condition 45 -> 28 (flags 0x10000) | Done. Check it once in the game. | your report; vgsim test test_result_list_conditions_45_and_28 (Overlord to the bottom, SB1 paid, rear-guard retired) |
| BT15/032 (#0) | Taboo Star-vader, Rubidium | Star Gate / Link Joker | BT15 Omega Glendios (73), with 4 Rubidium for the test | FIXED in vintage_bt15 0.1.12 + engine 10.6.88 (action 563, redirect.c). Was: it never did anything (no real row). Now vgsim mirrors action 563: the defender's attacked record (its vanguard's) becomes the chosen Я rear-guard and the guardians already called guard that unit. In 200 fights of deck 73 with 4 Rubidium it redirected in the very first fight (3 times); the redirected attack then hit and retired the rear-guard instead of damaging the vanguard. | fight 1 of the test: 3 redirects (turns 8 onward) | printed: the attack moves to your Я rear-guard; now in vgsim: exactly that | #0 event 6, cost retire this unit (0x210000, 7), condition VC = Omega Glendios, select 0x30001 part 273 (Я), action 563 | Done. Check it once in the game with engine 10.6.88 installed. | viewer rubidium_redirect_deck73.html (turn 8: Rubidium guards, Яeverse Cradle on FR is attacked instead and retired); vgsim test test_engine_10_6_88_rubidium_redirects_the_attack |
| BT15/007 (#0) | Silver Thorn Dragon Empress, Venus Luquier | Dark Zone / Pale Moon | BT15 Venus Luquier (75) | FIXED in vintage_bt15 0.1.10 + engine 10.6.86. Was: the LB4 ACT Soul-Charged 2 but never let you call from the soul, because the row used zone 0x80077 (the game's 0x77 takes its limit from the last card returned to hand, never from the select's grade 6). Now: zone 0x800FD (our 10.6.86 hook: total grade <= the select's grade). | before: 69 of 69 activations called nothing. Now, in your deck with an AI that always uses it: 75 of 75 activations called Pale Moon units from the soul, grade sums 0-6 (never above 6) | printed: Soul-Charge 2, call up to five Pale Moon with total grade 6 or less from the soul; now in vgsim: exactly that | #0 step 1 select: was 0x80077 + place 4, now 0x800FD grade 6 compare 2 number 0x50022 place 0 (BT15/007 and S07) | Done. Check it once in the game with engine 10.6.86 installed. | your deck, an AI that always uses the ACT (viewer: turn 11, it calls from the soul) [viewer](card_bug_report_20261106/venus_luquier_fixed_calls.html) |
| BT14/003 (#0) | Salvation Lion, Grand Ezel Scissors | United Sanctuary / Gold Paladin | Grand Ezel Scissors (58) | "Unlock all of **your** locked cards" selects all of zone 0x10066, which in the game is ANY player's locked cards (exe 0x1400b7d71 sets both players; retail D-SS04/017 prints "any player's"), so it would also unlock the opponent's locked cards. In normal play the opponent has no locked cards during your turn unless you locked them, which Gold Paladin does not, so this did not show in your fights. | never visible in your deck's fights (70 activations, the opponent never had a locked card then) | printed: your locked cards; row: any player's locked cards | #0 step 0 select zone 0x10066 (all), action 247 unlock | Low priority. A 'your locked cards' selector does not exist in the retail codes vgsim knows; leave it, or limit it with an engine hook if it ever matters. | VGDD2.exe zone low case + retail rows (not seen in a fight) |

## The author's data

None in your decks.

## Copied from retail rows

None in your decks.

## Your decks

| Library id | Deck | Fights | Crashes | Our cards in it | Their abilities: fired / AI never used / forced only / never | Findings |
|---:|---|---:|---:|---:|---|---|
| 29 | Deck(1) | 1000 | 0 | 0 | 0 / 0 / 0 / 0 | - |
| 44 | Galaxy Blau (MY) | 1000 | 0 | 14 | 10 / 0 / 3 / 3 | - |
| 45 | Chatnoir Break Ride | 1000 | 0 | 6 | 5 / 1 / 1 / 1 | - |
| 46 | Kabukicongo | 1000 | 0 | 14 | 9 / 3 / 2 / 2 | - |
| 47 | Leo-pald Reverse | 1000 | 0 | 6 | 8 / 1 / 1 / 0 | - |
| 48 | Seven Seas Nightmist | 1000 | 0 | 5 | 6 / 1 / 4 / 1 | - |
| 49 | Chaos Breaker (EU) | 1000 | 0 | 15 | 12 / 0 / 3 / 1 | - |
| 50 | Daiyusha Reverse (EU) | 1000 | 0 | 14 | 7 / 3 / 3 / 5 | - |
| 51 | Ethics Reverse (ID) | 1000 | 0 | 14 | 10 / 1 / 3 / 6 | - |
| 52 | Ramiel Reverse (ID) | 1000 | 0 | 12 | 9 / 1 / 2 / 5 | - |
| 53 | Tetra-drive (DE) | 1000 | 0 | 9 | 6 / 2 / 1 / 4 | - |
| 54 | Tetra-drive (SG) | 1000 | 0 | 9 | 5 / 3 / 1 / 4 | - |
| 55 | Ashlei Reverse | 1000 | 0 | 15 | 12 / 1 / 2 / 5 | - |
| 56 | Dauntless Reverse | 1000 | 0 | 16 | 12 / 2 / 2 / 4 | - |
| 57 | Eradicator Ignition | 1000 | 0 | 14 | 10 / 1 / 1 / 2 | - |
| 58 | Grand Ezel Scissors | 1000 | 0 | 15 | 13 / 1 / 0 / 2 | BT14/003 Grand Ezel Scissors (#0) |
| 59 | Hyakki Vogue Reverse | 1000 | 0 | 11 | 9 / 3 / 1 / 5 | - |
| 60 | Sanctuary of Light | 1000 | 0 | 15 | 16 / 0 / 0 / 1 | - |
| 61 | Venus Trap Reverse | 1000 | 0 | 11 | 13 / 1 / 2 / 2 | - |
| 62 | Omniscience Minerva | 1000 | 0 | 16 | 14 / 1 / 4 / 1 | - |
| 63 | Gancelot Zenith | 1000 | 0 | 14 | 8 / 1 / 2 / 3 | - |
| 64 | EB06 Coral Prism | 1000 | 0 | 17 | 17 / 1 / 1 / 2 | - |
| 65 | EB09 Nouvelle Vague | 1000 | 0 | 16 | 14 / 3 / 0 / 6 | - |
| 66 | EB06 Pacifica Return | 1000 | 0 | 12 | 9 / 0 / 2 / 2 | - |
| 67 | EB09 Cruel Dragon | 1000 | 0 | 15 | 12 / 3 / 0 / 5 | - |
| 68 | EB06 Labrador Prism | 1000 | 0 | 16 | 12 / 1 / 3 / 2 | - |
| 69 | (no name, library id 69) | 1000 | 0 | 17 | 8 / 3 / 1 / 3 | - |
| 70 | BT15 Maelstrom Я | 1000 | 0 | 10 | 7 / 0 / 1 / 4 | - |
| 71 | BT15 Sanctuary Alfred | 1000 | 0 | 14 | 12 / 1 / 1 / 3 | BT15/003 Alfred (#0) |
| 72 | BT15 The Яe-birth | 1000 | 0 | 12 | 8 / 1 / 2 / 5 | BT15/014 Dragonic Burnout (#0) |
| 73 | BT15 Omega Glendios | 1000 | 0 | 17 | 23 / 3 / 2 / 2 | not in the deck: a copy with 4 Rubidium in place of 4 Ruin Magician was played |
| 74 | BT15 Spark Hercules | 1000 | 0 | 9 | 7 / 2 / 1 / 2 | - |
| 75 | BT15 Venus Luquier | 1000 | 0 | 13 | 9 / 2 / 2 / 3 | BT15/007 Venus Luquier (#0) |
| 76 | BT15 Phantom Revenger | 1000 | 0 | 18 | 15 / 1 / 2 / 4 | - |

## Simulator gaps (not card bugs)

Eleven simulator fixes found by this hunt were fixed before the final numbers (none of them was a card bug; each has a test):

1. "When this unit boosts a unit named X / a <<clan>> with LB4": vgsim tested the booster instead of the boosted unit, so all 47 such abilities (retail Wingal too) never fired.
2. Name parts on mod cards: vgsim compared the English name part ("BattleSister") with the English name. The game's loader uses its own English needle for mod cards ("Battle Sister"); vgsim now does the same.
3. Rest costs with a zone ("choose one of your rear-guards and {REST} it", Cruel Dragon's "{REST} your vanguard") rested the card itself.
4. The bind action only bound cards from the top of the deck; "bind all of your opponent's rear-guards" (Kabukicongo) bound nothing.
5. Abilities given "until end of that battle" were never taken back (Immortal, Asura Kaiser stood its vanguard after every later battle).
6. Zone lows 0x2c / 0x93 were read relative to the ability's holder ("this unit's battle opponent"). VGDD2.exe reads them from the global battle list: 0x2c = your unit in the current battle, 0x93 = the opponent's unit in the current battle (the exe swaps the player, then runs 0x2c's code), the zone high gives the circle; 0x20093 = the opponent's vanguard is being attacked. Retail Psychic Grey BT08/050 reads it from the booster. Fixed (test: Psychic Grey + Cobalt Wave). This also withdrew the 0x20093 finding: Chatnoir, Tetra-drive, Cobalt Wave and Dolgal are fine on this point.
7. ACTs from the soul and the order zone were never offered (Dimension Creeper, TD12 Daimariner / Daibattles / Daibrave, and 20 retail cards).
8. Zone low 0x77 used the select's grade as a fixed limit (from the card text). The exe never reads that field: the limit is the grade of the last card returned to hand this turn (history kind 0x11), none = nothing can be chosen. This hid the Venus Luquier bug. Fixed, with a test (Venus Luquier calls nothing; Alden D-BT13/011 calls off the card it returned).
9. Zone low 0x66 was read as "your locked cards"; the exe reads any player's. Fixed, with a test.
10. Zone low 0xFD (ours, engine 10.6.86, dzbt11_e5.c): fixed X = the select's grade, each card grade <= X, total <= X, X <= 0 = nothing; vgsim applies it only when the installed engine (mods/shared/native/dinput8_test.dll) is 10.6.86 or newer.
11. Dragonic Nouvelle Vague (EB09/001, S01) #1 is a placeholder row, but our hook eb09.c (engine 10.6.64+, keyed on the card id) nullifies the other player's trigger effects during the Nouvelle Vague player's turn. vgsim did not apply it; now it does (test).
12. Engine 10.6.87: action 561 (winaction.c, the effect's player wins), action 562 (facedown.c, the target's next RC placement this turn fires no placement events), zone low 0x64 (your locked cards, exe 0x1400b7d49). Also action 174 (remember cards, 64 retail rows) + zone high 0x3F (the remembered cards), the opponent's deck top (0x19000E) and a call onto the card owner's RC chosen by the opponent (chooser 1), which vgsim did not have. Test: Glendios wins, Cold Death puts a locked card face down without events.

Codes vgsim does not know, met while your mod cards resolved: none.

## Crashes and broken game states

None in 34000 fights (the game state is checked after every move).

## Every ability of every card in your decks

One file per set, only the cards in your decks: each ability, whether it fired in the fights, and if not, why (gate never met in these decks / never offered / the AI never chose it), with the eager and forced results.

- [Customs (D-IB01, TD08/TD09 reprints)](card_bug_report_20261106/coverage_customs.md)
- [BT10 + TD08/TD09](card_bug_report_20261106/coverage_vintage_bt10.md)
- [BT11](card_bug_report_20261106/coverage_vintage_bt11.md)
- [BT12](card_bug_report_20261106/coverage_vintage_bt12.md)
- [BT13 + TD13](card_bug_report_20261106/coverage_vintage_bt13.md)
- [BT14](card_bug_report_20261106/coverage_vintage_bt14.md)
- [BT15 + TD14](card_bug_report_20261106/coverage_vintage_bt15.md)
- [EB06 + EB09](card_bug_report_20261106/coverage_vintage_eb06_eb09.md)
- [EB07 + EB08 + TD12](card_bug_report_20261106/coverage_vintage_eb07_eb08_td12.md)
- [TD10 + TD11](card_bug_report_20261106/coverage_vintage_td10_td11.md)

## How this was made

- Tools (all in `Modding Stuff/tools/vgsim`): `python -E -X utf8 -m vgsim hunt --mine -n 1000 -j 15` (reads the deck library read only, plays each vintage deck; results in `runs/hunt_mine/`), the eager pass (`runs/eager_mine.json`), `vgsim force` (`runs/force.json`), `vgsim bugreport --mine` (this file).
- Deck ids are `mine_<library id>_<name>`; the first vanguard is taken out of the 50 as in a vintage recipe.
- vgsim reads the same ability rows the game reads, but it is not the game: where the two could differ, the finding says (inferred).
