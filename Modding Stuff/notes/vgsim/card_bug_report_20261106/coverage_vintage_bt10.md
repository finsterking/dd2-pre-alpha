# BT10 + TD08/TD09: every ability of the cards in your decks

`fired` = started / applied in the fights; `cancelled` = it triggered, but its condition never held when it resolved; `eager` = the greedy AI never chose it, an AI that always uses it did; `forced` = never in the fights, resolved on a set-up board; `never` = did not fire, with the reasons the engine gave; `gap` = needs a code vgsim does not know; [STATUS] = the set's own coverage note. Hidden rows (abilities another row gives) are left out; they count with their giver.

| Code | Card | # | Kind | Your decks | Fights | Result | Detail |
|---|---|---:|---|---|---:|---|---|
| BT10/001 | Pure Heart Jewel Knight, Ashlei | 0 | AUTO | Ashlei Reverse | 1000 | forced | never in the fights (its event never happened in these decks); forced on a set-up board: resolved |
| BT10/001 | Pure Heart Jewel Knight, Ashlei | 1 | AUTO | Ashlei Reverse | 1000 | fired | started 1633x, completed 1633 |
| BT10/001 | Pure Heart Jewel Knight, Ashlei | 2 | CONT | Ashlei Reverse | 1000 | never | its condition never held; forced: condition false |
| BT10/008 | Beast Deity, Ethics Buster | 0 | AUTO | Ethics Reverse (ID) | 1000 | forced | never in the fights (its event never happened in these decks); forced on a set-up board: resolved |
| BT10/008 | Beast Deity, Ethics Buster | 1 | AUTO | Ethics Reverse (ID) | 1000 | fired | started 3111x, completed 3111 |
| BT10/008 | Beast Deity, Ethics Buster | 2 | CONT | Ethics Reverse (ID) | 1000 | never | its condition never held; forced: condition false |
| BT10/011 | Halo Liberator, Mark | 0 | CONT | BT15 Sanctuary Alfred, Gancelot Zenith | 2000 | never | never in a zone where it works; forced: not read (not on a circle where it works) |
| BT10/011 | Halo Liberator, Mark | 1 | AUTO | BT15 Sanctuary Alfred, Gancelot Zenith | 2000 | fired | started 4397x, completed 4397 |
| BT10/012 | Liberator of the Flute, Escrad | 0 | AUTO | BT15 Sanctuary Alfred, Gancelot Zenith | 2000 | fired | started 2267x, completed 2267 |
| BT10/023 | Jewel Knight, Prizmy | 0 | AUTO | Ashlei Reverse, Sanctuary of Light | 2000 | fired | started 2330x, completed 726, cancelled 1604x (its condition did not hold) |
| BT10/040 | Beast Deity, Hatred Chaos | 0 | AUTO | Ethics Reverse (ID) | 1000 | fired | started 1724x, completed 1724 |
| BT10/045 | Knight of Details, Claudin | 0 | AUTO | Sanctuary of Light | 1000 | fired | started 1718x, completed 606, cancelled 1112x (its condition did not hold) |
| BT10/092 | Beast Deity, Riot Horn | 0 | AUTO | Ethics Reverse (ID) | 1000 | fired | started 2000x, completed 2000 |
| BT10/092 | Beast Deity, Riot Horn | 1 | AUTO | Ethics Reverse (ID) | 1000 | fired | started 3x, completed 3 |
