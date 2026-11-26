# vgsim test: DZ-LBT02 Lyrical Monasterio + DZ-BT12 Chasm of Lost Souls (2026-11-10)

No game launched. Tools: `tools/vgsim_std/hunt_sets.py N DZ-LBT02/ DZ-BT12/` (every hunt deck holding a card of the
sets, N mirror fights each, greedy + every ACT once) and `python -E -X utf8 -m vgsim force --only "^DZ-(LBT02|BT12)/"`.

- Force: 772 abilities, no errors, no gaps. DZ-LBT02/020 #0 "did not start": an over-trigger text row, which only runs
  from a real drive check.
- Fights: 138 decks (63 hold DZ-LBT02 cards, 75 DZ-BT12 incl. CPU recipe 294), 20 fights each = 2760 fights: 0 crashes.
  One unknown code: CONT action 417 (DZ-BT12/019 #3, status 233 CanPlayOrderNotPayCost). vgsim already reads it as a
  card rule; the CONT pass only did not list it as handled. Fixed (engine.py), rerun of DZ-BT12 (375 fights): clean.
- Coverage in those fights (base prints only): DZ-LBT02 89 of 158 abilities worked at least once, DZ-BT12 91 of 168.
  The rest never met their timing or condition with these decks (wrong zone, condition false, trigger filter): that
  is a deck / AI coverage limit, not a found bug. No card bug was found.

## Targeted check of the abilities that never worked in the fights

`tools/vgsim_std/scen_sets.py HUNTDIR DZ-LBT02/ DZ-BT12/`: vgsim scenario (a board built to meet the ability's
conditions, outcome vs text; up to 4 boards each) on every base-print ability that never completed or applied in the
2760 fights. 156 abilities (the alt-print filter missed LSR prints): resolved 57, CONT applied 47, cancelled 30, not
playable 6, did not start 2, CONT not checked 2, **no row 12**. No crash.

**Card bugs found (our mod `dzbt12`, all 12 "no row"):** the printed ability has only an empty placeholder row in
`mods/dzbt12/compiled/ability_rows.bin` (card id + row number, nothing else), so it never does anything in game:
DZ-BT12/013 #1 Knight of Sustenance, Aiden; /014 #1 Deeplands, Reguregnus; /015 #0 Deeplands, Reguregnus
Athanasios; /017 #1 Dragontree Wretch, Eleme Daat; /035 #1 Knight of Sword Force, Caerdif; /036 #1 Divine Sister,
Crostata; /038 #1 Valgrowth of Expansive Summer; /058 #0 Water Slash Nebula Knight, Kanacus; /059 #0 Liegaon; /063 #0
Brisk Mustelid; /064 #1 Call of Deep Lands; /100 #0 Altruism Eagle. (Same kind as DZ-BT12/061, found earlier.)

**Not settled by this check:** the cancelled / not playable / did-not-start ones and the 17 resolved ones whose text
says more than happened all carry "condition kind N not set up" or "not that phase": the scenario could not build a
board for them (e.g. DZ-BT12/021 needs a "Big Bang Knuckle" in the ride deck). They are neither shown working nor
shown broken.

## The 12 empty rows encoded (2026-11-10, `mods/dzbt12` 1.2.2, spliced, NOT installed)

11 of 12 encoded in `sets/dzbt12/_data/abilities_{keter_sanctuary,stoicheia}.py` (each `_note` / `_close` says the
base rows and what is not exact), applied, then `splice_card_rows.py` (backup `output/backups/before_splice_dzbt12_1.2.1_27f97c`).
Each was run in vgsim on a scratch build (`tools/vgsim_std/try_specs.py`, hand-made boards where the scenario had no
fitting card): Aiden (hidden row with action 458 granted), Liegaon (+5000 shield to a grade 3 Royal Paladin guardian),
Kanacus (binds 2, CC1), Caerdif (grant, bind, to hand, ability lost), Call of Deep Lands (+5000 only on the unit from
the drop), Crostata / Altruism Eagle / Valgrowth / Brisk Mustelid (scenario check), Reguregnus 014 #1 (rides a
different-name grade 3 Reguregnus from drop as STAND, drive -2; refuses a same-name one; zone low 0x5c), Athanasios
015 #0 (event 4 "rode from" a Reguregnus + condition 102, SB1, calls a Reguregnus from drop, action 65 -> hidden row
#3 at end of turn rides it as REST, action 167 on 0x86).
Not exact: 014 does not carry the trigger power / critical over; 015 counts any ride FROM a Reguregnus by an effect.
**017 #1 stays empty:** no exe action and none of ours reduces a "remove" cost (560 CB, 561 discard, 454 EB); needs a
new engine action.
Checks: the 4 earlier restored specs (011 041 103 112) build byte-identical rows; check_refs_all OK, check_name_parts 0,
no leftovers on these cards, vgsim 495 tests OK.
Tool fixes: `apply_abilities.py` now keeps choice label ids pinned in a spec (adopt_donor_lbt02.py moved DZ-BT12
labels +1000; a re-run had reset T01's 3108/3109 to 1108/1109, restored); T01 got `_texts` (split of its joined text).
- 2026-11-10: dzbt12 1.2.2 INSTALLED (quick_install --changed dzbt12, 610 s, refs + name parts clean; vgsim build-db rebuilt).
