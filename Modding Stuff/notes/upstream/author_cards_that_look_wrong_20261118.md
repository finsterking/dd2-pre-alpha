# The author's cards that look wrong (vgsim, 2026-11-18): a list for him, nothing changed in his data

Found by vgsim in author mode (`VGSIM_POOL=author`, his install I:\Dear Days 2 Author = DZ-BT12.1.5 + tester pack 1.8.12),
no game launched. "Likely" = vgsim's model of the game, not seen in game. Each line: code, what, why we think so.

## End-of-turn parts the game most likely drops
| Code | Card | What | Why |
|---|---|---|---|
| DZ-SS02/017 | Harri | a G unit schedules its delayed row on "this card" (0x23) | glint L1; the same shape lost its end-of-turn retire in game on our G-BT02/033 Phoeniciax (user, 2026-11-18). Fix that worked for us: give the row to the units it acts on (action 88) as an event-70 row on RC acting on "this unit" |
| DZ-SS02/018 | Lunatec | the same (L1) | the same |
| DZ-BT11/011 (+FFR11, SR23) | Knight of Severance, Selivant | "call this card ..., and at the end of that turn, bind this unit": the delayed row is held by the card this resolution just called | hunt: "delayed row on a card this resolution moved" 56-65x a printing; BT13/048 Gadriel (in game 2026-11-12) and BT15/079 (donor recheck 2026-11-15) lost theirs this way |
| DZ-BT12/082 | Nocti Vagant | "call this card to RC, and at the end of that turn, put this unit into soul": the same | 68x |
| DZ-SS02/005 | Flying Manticore | Magia row: the same | 97x |
| DZ-BT11/114 | Arise Harmony, Fortarna | "at the end of that turn, put this unit into soul": held by this unit; lost when it moved before the end of the turn | 1x (only after it moved) |
| D-PR/1385 | Marlean, Miss Downer | "At the end of that turn, ride Love Call, Marlean": held by a card that moved since | 66x |

## Rows that differ from the text
| Code | Card | What |
|---|---|---|
| DZ-BT11/090 | Snoop Sentient | glint L2: attacker zone 0x200011 in a condition ("for each grade of the attacking unit"); the game ignores a qualifier low on the attacker zone 0x20 (our G-BT02/008 Bigbelly drew for the wrong column in game, 2026-11-18). Check what the 0x11 is meant to do |
| DZ-BT10/004 | | textcheck: Soul Blast 4 "different grades": the row's SB amount / filter does not match the printed cost |
| DZ-BT11/014 | | textcheck: the row pays one more Soul Blast than printed (+SB1 not printed) |
| D-PR/1404 | | textcheck: the cost text uses {i:9} where the row has a CB/SB cost (printed-text markup) |
| DZ-BT09/040, DZ-BT09/EX03, DZ-BT09/EXS03 | | textcheck: the row's cost differs from the printed cost |
| BT11/025 | Sariel | his row 0 lacks our kind-5 fix (the damage card leaves with no Angel Feather found); vgsim test_codes_m3 keeps failing on purpose (PR candidate) |

## Not his (for the record)
- Retail rows with the same "held by a card that moved since" limit: D-BT02/105 Charon, D-BT04/019 Kenen, D-BT13/022 Zagan,
  D-SS09/001 Oboro, D-SS10/009 Semias, D-BT07/042 Freischutz Maximum, D-PR/500 Eingarten: the game's own behaviour.
- Ours: see notes/tools_ports/switch_to_author_way_20261117.md (2026-11-18 night section).
