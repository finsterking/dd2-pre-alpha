# TD10 + TD11: every ability of the cards in your decks

`fired` = started / applied in the fights; `cancelled` = it triggered, but its condition never held when it resolved; `eager` = the greedy AI never chose it, an AI that always uses it did; `forced` = never in the fights, resolved on a set-up board; `never` = did not fire, with the reasons the engine gave; `gap` = needs a code vgsim does not know; [STATUS] = the set's own coverage note. Hidden rows (abilities another row gives) are left out; they count with their giver.

| Code | Card | # | Kind | Your decks | Fights | Result | Detail |
|---|---|---:|---|---|---:|---|---|
| TD10/001 | Illusionary Revenger, Mordred Phantom | 0 | AUTO | BT15 Phantom Revenger | 1000 | forced | never in the fights (its event never happened in these decks); forced on a set-up board: resolved [hand] |
| TD10/001 | Illusionary Revenger, Mordred Phantom | 1 | AUTO | BT15 Phantom Revenger | 1000 | fired | started 1771x, completed 1771 [exact] |
| TD10/001 | Illusionary Revenger, Mordred Phantom | 2 | CONT | BT15 Phantom Revenger | 1000 | never | its condition never held; forced: condition false [exact] |
| TD10/005 | Nullity Revenger, Masquerade | 0 | AUTO | BT15 Phantom Revenger | 1000 | fired | started 812x, completed 812 [shape] |
| TD10/011 | Transient Revenger, Masquerade | 0 | AUTO | BT15 Phantom Revenger | 1000 | fired | started 117x, completed 117 [shape] |
| TD11/001 | Star-vader, Infinite Zero Dragon | 0 | AUTO | Chaos Breaker (EU) | 1000 | forced | never in the fights (its event never happened in these decks); forced on a set-up board: resolved [hand] |
| TD11/001 | Star-vader, Infinite Zero Dragon | 1 | AUTO | Chaos Breaker (EU) | 1000 | fired | started 3687x, completed 3687 [exact] |
| TD11/001 | Star-vader, Infinite Zero Dragon | 2 | CONT | Chaos Breaker (EU) | 1000 | forced | never in the fights (its condition never held in these decks); forced on a set-up board: applied [exact] |
| TD11/006 | Unrivaled Star-vader, Radon | 0 | AUTO | Chaos Breaker (EU) | 1000 | fired | started 1740x, completed 1740 [shape] |
| TD11/011 | Mana Shot Star-vader, Neon | 0 | AUTO | Chaos Breaker (EU) | 1000 | fired | started 144x, completed 144 [shape] |
