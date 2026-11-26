# vgsim coverage: Legion in the fights, Legion pairs in decks, the "never completed" report (2026-11-10)
User: "so you're saying we need to update the vgsim's AI and give it a test deck with each gimmick?" -> "yes do that"
(after Tankraizer / Energyraizer, notes/sets/bt17_td17_20261109.md).

## What changed in the sim
- **players.py CuriousPlayer** (the hunt's player): a Legion ACT (action 441) is used whenever it is offered, once a turn.
  Until now it was skipped ("the Legion pass performs it": no such pass existed), so Legion happened 0 times in the fights
  and every "if your vanguard is Legion" row was untested there. The training baseline (GreedyPlayer) is unchanged.
- **hunt.py generate()**: a generated deck holds every card a Legion of its cards names (`legion_mates`, by NAME, both
  names for "X or Y" Legions). Generated decks keep their ids, and the hunt skips a deck id it has a result for: after a
  change to the generator delete runs/hunt/gen_* of the sets concerned.
- **interp.py _zone_cards**: the vanguard zone (zone high 2) includes the attached Legion mate, as the engine does for
  ability queries (vgdd2_engine.c dl_mark_vc_zones, "D-Legion v9: the mate counts as a vanguard"). BT16/001 Alfred Exiv's
  hidden row (+1000 with Blaster Blade Seeker as the mate) never applied in the sim; it applies now (22,278 times).
- **scenario.py natural_fire**: the booster of a forced "this unit boosted" event is stood (run_one rests every unit when
  the text has {STAND}, and a rested booster cannot boost). Energyraizer BT17/038 #1 now resolves when forced
  (CB1 paid, into the soul, a Raizer stood) and completed 55 times in the fights.
- **never.py** (new): `python -E -X utf8 -m vgsim.never` after `vgsim hunt --reg vintage`, `vgsim eager`,
  `vgsim scenario --all` -> notes/never_completed_<date>.md.
- Fresh runs: 608 vintage decks x 40 fights, 0 crashes. Unit tests 444 of 445 (the one failure is the meta test "codes
  without a test": condition 1067, actions 299 / 207 / 906 / 907 / 908, there before this change).

## notes/ai/never_completed_20261110.md: 151 of 2,497 rows never completed, 43 forced rows miss a printed effect
Read so far (about 25 rows): no new card bug. By kind:
- **78 hidden rows of the Яeverse units** ("also Link Joker" under Omega Glendios / Reverse Cradle): no generated deck
  holds Glendios with another set's Яeverse unit. Coverage hole (needs one mixed deck per clan).
- **about 45 Break Ride rows** (#3 / #4 of the BT10-BT15 / EB08 / EB10 break ride units, BT11/001 Ramiel #0): the fights never
  ride a grade 3 over a grade 3 at four damage. Coverage hole (needs an AI rule like the Legion one).
- **Triggered, condition never met** (rare boards; the conditions I dumped read as printed): BT14/031 Agni and BT16/117
  Gaon (battle opponent's power 12000+), BT15/037 Marinefall (fifth battle), BT16/031 Grynngal, BT17/139 Evelina,
  PR/0166EN Yvain, BT11/S12 Genovious, BT14/S04 Yatagarasu (their plain prints complete). Not dumped: BT13/029 #1, BT13/040
  #2, BT16/144 #2.
- **CONT penalties that rightly never apply in one-clan decks**: EB08/004 Asura Kaiser, EB09/004 Dragonic Overlord,
  FC02/S03 / S04 / S06.
- **NOT READ, the real to-do (never met and the forced run failed or was not run)**: BT17/001 + L01 + S01 #1 Overlord the
  Great, EB11/010 #0 ToteZiegel (Legion ACT never offered), BT17/053 #1 Ghoul Dragon, EB07/009 #1 Euryale, PR/0135 #1
  Kuzunoha, TD13/012 #1 Cider, BT12/056 #2 Cheer Up Trumpeter, BT14/039 #2 Nata, BT16/056 #1 Starless, BT16/S04 #3
  Prominence Glare, EB09/004 #2, FC02/024 #2 Demetrius, BT15/070 #1 Erbium.
- **43 forced rows with a printed effect missing**: BT17/094 Carvingraizer checked by hand = works (+2000 on a Raizer in its
  column; the forced board had none). Likely staging too: 7 Lock Break promos "unlock" (no locked card on the board), 11
  "counter charge". Known approximation: BT17/009 Blaster Joker (the mate leaves at the end phase). NOT READ: EB12/010
  Procyon, FC02/015 Merkur, FC02/011 Volcatops, EB12/022 Pure Angel, FC02/002 Shotgun Blow, FC02/013 Kasumi Rogue, BT17/044
  Astro-reaper, EB12/002 Mint, PR/0140 Tester Fox, PR/0142 Ohirume, PR/0163 Great Daikaiser, EB12/001 Yggdrasil, FC02/019.
- Text only: EB09/004 Dragonic Overlord's CONT reads "If you do not have a <<Kagero>> vanguard or rear-guard" (the row has
  "another", like retail BT01/004): the word is missing in the text.

## Later the same day (user: "Yes, close both"): Break Ride, Glendios decks, attack order, given leave-field rows
- **CuriousPlayer._ride**: at four or more damage it rides a grade 3 over a vanguard whose Limit Break 4 "when a <<clan>>
  rides this unit" row (event 5) that ride triggers. **CuriousPlayer._attack**: one turn in three the rear-guards attack
  before the vanguard, one in three the first attacker hits a rear-guard once (greedy only ever attacks the vanguard, vanguard
  first: "second / fourth battle", "first battle" and "attacked a rear-guard" rows never ran).
- **hunt.py**: decks `gen_lead<id>_N` led by a vanguard that OTHER clans' rows name (21 decks: "Omega" Glendios 17600,
  "Яeverse" Cradle 17606, Halcion 18018 with the Яeverse units as rear-guards).
- **engine.py retire()**: a row GIVEN to a unit until end of turn still sees it leave the field for event 390 ("during your
  end phase, this unit from RC to the drop zone"). Retail BT07/052 Tick Tock Flamingo's and BT07/024 Lox's given rows never
  ran in the sim either. BT13/019 Leo-pald "Яeverse" forced by hand: the two chosen units are retired at the end of the turn
  and called back (#3 then #4). In the fights its rows still never run: greedy uses the ACT until it has locked every unit
  it just gave the rows to.
- Result: **57 of 2,497 rows never completed** (was 151), 629 decks x 40 fights, 0 crashes, unit tests 458 of 459 (the same
  meta test as before).
- The 57, all read:
  - 28 Яeverse-unit rows #7 / #8 / #9 ("+5000 shield when placed on GC" under Halcion): the AI never guards with a grade 3.
    Forced by hand for BT12/003, BT13/004, BT15/005 with Halcion as the vanguard at four damage: +5000 each time.
  - Checked by hand, work: EB11/010 ToteZiegel (two Demon World Castle rear-guards retired, three units called), BT17/053
    Ghoul Dragon #1 (the given retire on a hit), BT16/003 Prominence Glare #1 (resolves when forced), BT13/019 #3 / #4.
  - Rare boards, conditions read as printed: BT15/037 Marinefall (fifth battle), BT13/040 #2 / BT16/144 #2 / FC02/024 #2 /
    BT13/008 #3 #4 (fourth battle), BT13/029 #1 (two grade 3 Dimensional Robo in hand), BT17/139 Evelina, PR/0166EN Yvain,
    BT14/S04 Yatagarasu SP, EB07/009 Euryale (six in soul; #1 is its scheduled row), BT14/039 Nata #2 and the like
    (the ACT is used last in the main phase, nothing is called after it).
  - Rightly never: the five "-2000 unless ..." CONTs (EB08/004, EB09/004, FC02/S03 / S04 / S06) in one-clan decks.
  - Known inexact, unchanged: TD13/012 Cider #1. BT15/070 Erbium #1 needs five different Я rear-guards (not forced).
- The 43 forced rows "a printed effect did not happen", all read: placeholders handled by the engine (the Limit Break 4
  enablers, Halcion's two CONTs), boards the forced test cannot stage (Alfred Exiv's five rear-guards, the name-filtered
  targets of Procyon / Merkur / Volcatops / Pure Angel, Shotgun Blow's opponent rear-guards, Kasumi Rogue's same-name card,
  the seven Lock Break "unlock" promos, the "counter charge" rows), the player status of action 74 that the observer does not
  see (CEO Yggdrasil, Echo of Nemesis), and the known Blaster Joker approximation. No card bug among them.

## Found on the way: retail name part 114 "Raizer" (engine 10.6.133, INSTALLED)
- FC02/S06 Perfect Raizer and the retail Raizer cards read the RETAIL part 114. In this game (English mod card names) the hook
  looked for the part's English text "Raizer" only, so "Phoenixraizer", "Gattlingraizer" ... did not count (10.6.132 fixed our
  own part 415 only). name_parts_en.c now also tries name_part_mod_jp.h's spellings for a retail part's English word.
  vgsim has_name_part: a retail part on a mod card must match in both installs too.
- output/engines/engine_10_6_133 (core be69b9f9, fighters d6ed901d), self test fighters 0 failed, installed with quick_install.

## Brawler, Yojin BT16/041 "did not go off when my vanguard was in Legion" (user, in game) - CLOSED, not a bug
- Row: event 908 (your vanguard performed Legion), on RC, choose up to one rear-guard in the opponent's front row, retire.
  The game's log shows event 908 fired at both Legions of that fight (Big Bang Knuckle 17805 + Slash 17819); nothing in it
  says whether Yojin was asked. In the sim it completes (23 times). 22 cards use event 908.
- Engine 10.6.133 logs every card the game asks for event 908 ("Legion: event 908 asked for card N (zone, player): matches"),
  60 lines a session. Next: the user's log after one more Legion with Yojin on RC and an opponent front-row rear-guard.
- User: Yojin was called AFTER the Legion. The row triggers when the vanguard performs Legion, so it had nothing to trigger on:
  as printed. Event 908 itself is still not seen working in the game; the 10.6.133 log line stays for the next Legion.

## Three bugs from the other session's hand-over (notes/vgsim/vgsim_last_29_handover_20261110.md "Found, not fixed"), 2026-11-10
- **DZ-BT12/061 + FR41 Impassive Brave Shooter**: FIXED, dzbt12 1.2.1 (splice_card_rows.py, INSTALLED). Condition
  "fourth battle of this turn or more" = kind 11 (the game's battle number, zone 1 as retail; not kind 53 = your own attacks)
  and Nuplip's hidden row #1 (retired from GC -> soul) given until end of that battle. abilities_stoicheia.py + EXTRA.
- **BT17/017 Phoenixraizer Drill-wing**: the stand select now needs a unit behind the chosen rear-guard: new filter 900
  (engine 10.6.135 bt17.c, query + record pairs; vgsim interp filter_ok), vintage_bt17 0.1.7 INSTALLED. Forced: 2 stood;
  fights 99 completed. The card number is RIGHT: the printed face reads BT17/017EN RR (BT17/007EN RRR is another card).
- **DZ-BT04/002 Aelquilibra** (sim only): vgsim now adds effect damage (action 26) as pending and checks it after the
  step's other effects (exe case 0x1402f5463 only adds to card+0x28), and an effect's damage check ends duration-7 effects
  (the -10000 no longer lasts until the next battle). test_codes_m3 updated. Game unchanged.
- Engine 10.6.134 in between was the other session's (name_part_not.h). 10.6.135 core 9eacebf5, fighters dfd0aa42, INSTALLED.

## FC02 faces from the user's newest images (Documents\Hd Cardfight logos\Cards), 2026-11-10
- Newest file per card across Cards\N.png (the numbers read from each face's printed code, 29 is missing), Previews\FC02 and
  Previews\FC02\Missing_Cards_Review_20261109: 48 cards, 31 already installed, 17 replaced (pixel compare): PR/0102EN-0107EN,
  0138, 0139, 0146EN-0148EN, 0166EN, 0167EN, 0211EN, 0217EN-0219EN (EN face only, JP printings kept). The new ones are
  348x508 (the earlier HD upscales were ~1035x1520). Backup output/backups/fc02_faces_before_20261110. vintage_fc02 0.3.15 INSTALLED.
- Tester add-on 1.6.0 rebuilt: add-on engine vt16 (+ filter 900), the faces, Shooter, Drill-wing; self test 0 failed, zip clean.
