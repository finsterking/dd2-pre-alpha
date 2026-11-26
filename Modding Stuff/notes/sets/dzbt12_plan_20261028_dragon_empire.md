# DZ-BT12 Dragon Empire encoding (started 2026-10-28)

## Tools (all read-only on the project game copy, never the Steam game)
- `tools/ro_modtool.py` = donor modtool wrapper: `search-text`, `show-abilities`, `ability-catalog`, `build-card` (always dry run).
  Home (labels, `ability_catalog.md`) = `output/work/ro_modtool_home/`.
- `sets/dzbt12/_data/match_abilities.py NATION` -> `matches_<nation>.md`: top-4 closest real abilities per spec ability
  (names/numbers blanked). Start every ability from these.
- `_data/abilities_<nation>.py` = the encodings (ABILITIES {code: {visible index: from/entries/clear/set/_note}},
  EXTRA hidden rows, BASES overrides, NAME_PARTS + owners); `_data/apply_abilities.py NATION` merges them into the specs
  (texts kept, `_status` encoded/partial). Re-run after `make_specs.py --force` (which regenerates texts/stats).
- `_data/pair_jp.py`: EN and JP numbers differ (EN-only Gargrex cards shift the list); JP data is paired by card image
  (`jp_pairs.json`, `official_jp_paired.json`, threshold 25). EN-only: Gargrex 042/066/070/075/076, Re01-09, EX/EXS.
- `make_specs.py` keeps "･" bullet lines with the ability above them.

## Values learned (not in the donor notes)
- condition kind 46 = your vanguard's attack hit this turn (D-BT03/062); kind 338 = your units did not stand by a card's
  ability this turn (DZ-BT07/090#3); event 348 = discarded from hand by your card's ability during your turn
  (DZ-LBT01/015); 353 = discarded during your turn (DZ-LBT01/058); 149 = attacks while not boosted; 370 = attacks a
  vanguard while not boosted (D-SS05/006); 7 = this unit boosts; target 0xc000b = other UNITS in this column
  (0xe000b = other rear-guards); filter 16 value 12 = only <Narukami>; race 41 Dinodragon.
- "at the end of that turn" = action 65 amount = helper row index + hidden row event 35 (DZ-BT04/070).
- D-BT04/003 as base fails the art step (not a 2NBF face): BASES override to DZ-BT07/104.
- Name parts: 204 Brawler 喧嘩屋, 205 Big Bang Knuckle ビッグバンナックル, 206 Gargrex (EN-only, EN string for both).
  The loader must learn parts 204+ (kDonorNameFragments is hard-coded to 184-203) before these cards can work.

## Status 2026-10-28
Encoded + dry-run clean (8): 043 Agony Claw, 044 Frenzy Feather, 045 Liquid Flow, 046 Suhltaan, 065 Storm Clad,
074 Fighting Dracokid, 075 Child Dragon Gargrex, 076 Searcannon. Partly: 003 (#1,#2 done), 004 (#0), 021 (#1),
023 (#0), 066 (#1), 069 (#1), 070 (#0).
To do: 001 Mujinlord (Stride + GB3 Dominate with G-zone count), 002 Big Bang Knuckle (D-Legion, reveal-compare,
attack all front row), 003#0 (discard in ride phase -> call), 004#1 (VC/RC header, "did not stand this battle phase"),
004#2 (VG is D-Legion), 020 (Shiranui "Oboro" crest, choice), 021#0/#2, 022 (Mental Pollution state), 023#1 (same name
as VG), 042 Gargrex (3 abilities), 066#0, 067 (attacks a G3+ unit while not boosted: event?), 068, 069#0 (cost: reveal
from ride deck), 070#1, 071 (VG with a clan icon), 072, 073, 077 set order, Re01 order.
JP ability texts: no JP converter yet (specs carry `_text_jp_raw`).

## Progress 2026-10-28 (after the 1.1.5 adoption)
19 of 27 Dragon Empire specs fully encoded, all dry-run clean (batches 2+3 in abilities_dragon_empire.py, merge()).
Encodings marked "_close" (not exact; listed in the spec): 023#1 (boosted a VG with Brawler), 067 (attacks a G3+ unit
while not boosted = attacks a VANGUARD while not boosted + opp VG G3+), 071 (VG "with a clan icon" = G3+ VG), 072 (hits a
G3+ unit / without Regalis Piece not checked), 021#0 (D-Legion rider not encoded), 042#1 (discarded-Dinodragon retire
rider missing), 042#2 (counts Dinodragon RGs, not different names; persona-rode not checked), 004#1 (did not stand this
battle phase ~ kind 338).
More values: event 1 placed on VC; 165 (+grade high half) attacks a grade N+ unit (0x100a5); 367 retired from RC by a
card's ability during your turn; 72 + trigger filter 5=1 you play a normal order; kind 22 played an order this turn;
kind 218 persona rode this turn; engine 1020 this unit is in [Mental Pollution]; zone qualifier 0x2e = same card name as
your vanguard (0x8002e soul, used 0x1a002e looked); target 0xe0007 your front row rear-guards (+ target filter 7 race);
ride-deck reveal cost = zone 0xb0003 cost 0x10005 (DZ-BT03/112); filter 18 = grade >= v; 'you have 2+ vanguards'
(kind 7 count 2 on 0x20001) stands in for 'your vanguard is D-Legion'.
Tool gotchas: `clear` cannot remove a trigger (use another real card's header via from + steps); `set` on an empty entry
slot is dropped -> copy a real entry there first (entries) and then set it.
Left: 001 Mujinlord (G unit), 002 Big Bang Knuckle (D-Legion ACT, reveal-compare, attack all front row), 003#0, 020
(Shiranui "Oboro" crest + choice), 069#0 (non-sentinel card with only one clan), 073 (your unit was retired this turn),
077 set order, Re01 modal order.

## Dragon Empire DONE 2026-10-28: 26/26 encoded, all dry-run clean (Re01 skipped)
- Re01 Blazing War Cry = game card D-PR/903 "Blazing Warcry", whose ability is HARD-CODED in the exe (no rows to copy):
  not built (SKIP in abilities_dragon_empire.py). New reprints needed by DZ-BT12: only Re08 Tarasubaki.
- Batch 4: 001 Mujinlord (Stride row = D-SS09/018#0; Dominate = D-SS09/018#1 with costs CB1 & SB1 & discard, header
  keyword 31 = GB3 (GUESS, DZ-BT06/005#1); the reminder paragraph is joined to the Stride text (_join_next)), 002 Big
  Bang Knuckle (D-Legion ACT = the author's DZ-BT09/008#0 recipe with mate 11121; SB1 +5000 look-top Brawler -> crit;
  CONT cond 1006 front row +5000 + action 58 battles all front row), 003#0 (event 132 ride-phase discard, per-effect
  REST/STAND), 020 (Oboro crest = zone 0x480001 card 463 D-SS09/T01; two choice rows, labels 1100-1103), 069#0
  (ride-deck reveal cost), 073 (kind 34 zone 1 = GUESS 'your unit retired this turn'), 077 set order (kind-4 play row
  + order-zone AUTO, cost EB3 & put this card into drop 0x1000c).
- Values: header keyword 15 = GB1, 31 = GB3, 21 = Dominate (D-SS09/018#1), 22/23 Ritual; action 58 = battles all of
  the opponent's front row units; 188 = drive becomes N; 93 = performs drive checks (DZ-SS11/026#3); event 132 discarded
  during your ride phase; action 29 call as REST; cost 0x1000c put into drop; per-effect cond_kind 6 = NOT (kind 5).
- Choice rows: abilities_<nation>.py "_choices" -> spec "choices" (ability = row index); labels from 1100 up.
- To test first in game (GUESSES): 073 (kind 34 zone 1), 001 (keyword 31 vs Dominate 21), 076/004 (kind 338).
- Close (not exact) list: see each spec's "_close" (003, 004, 020, 021, 023, 042, 067, 069, 071, 072, 073, 077, 001, 002).
- Before playing: loader name parts 204-206; no JP ability texts yet.
