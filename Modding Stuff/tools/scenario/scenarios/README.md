# Scenario fights (ours: engine v10.6.173, 2026-11-15)

The author's tool (donor DZ-BT12.1.1, their engine v10.6.124 / 126) on I:. Run from `Modding Stuff/tools/scenario`:

    python -E -X utf8 scenario.py check scenarios/glendios_lock_win.txt   # cards found, board printed
    python -E -X utf8 scenario.py set scenarios/glendios_lock_win.txt     # writes I:\Dear Days 2 Modded\vgdd2_scenario.ini

Cards resolve through vgsim's card database (every installed mod), the ini goes next to I:'s VGDD2.exe (never the Steam
game). The same file plays in vgsim first, no game needed:

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim board scenario/scenarios/glendios_lock_win.txt --games 3 --turns 1

Turn 1 is the first player's first turn in both: no draw and NO ATTACKS (rule 10.3.2). For an attack test use `--turns 3`
in vgsim, or write the board with `turn = cpu` so your first turn is turn 2.

---

# Scenario fights

A CPU fight that starts from a board written in a file (engine v10.6.124, `engine/scenario.c`). For testing card
interactions without playing until the right cards turn up.

1. `python -E scenario.py new my_test` writes `scenarios/my_test.txt` (a commented template). Edit it: both sides'
   vanguard, rear-guards, hand, soul, drop, damage (face up / down), bind, order zone, deck top, ride deck, G zone,
   energy. Cards by code (`DZ-BT12/005`), id or exact English name; `x3` = copies; `+2` = random cards from the deck.
2. `python -E scenario.py set scenarios/my_test.txt` checks it, prints the board and writes `vgdd2_scenario.ini`
   next to the game. (`check` only checks, `show` prints what is set, `off` deletes it.)
3. In the game: CPU FIGHT screen, **F6** (a line at the top says it is armed). Start a CPU fight as usual: any
   opponent (a NORMAL or harder deck slot: the EASY slots rig the CPU's triggers) and any deck of yours. Missing
   cards are put into the two decks for that fight only.
4. Rock-paper-scissors and the mulligan come up as usual (answer anything). The scenario's player goes first, and
   when its turn 1 starts both boards are laid out. Turn 1 = no draw; the turn player's units stand in the stand
   phase.

Edit the file, `set` again, start another CPU fight: the ini is read at every fight start. F6 again turns it off.
Scenario fights are not recorded. Not covered: overDress / Arms links, D-Legion pairs, markers, "this turn"
records, statuses; the turn number is 1.

Example: `example_alcasal.txt` (Eternal Idea Alcasal on VC, soul for its attack, Welkaina and Nocti Vagant on RC).
