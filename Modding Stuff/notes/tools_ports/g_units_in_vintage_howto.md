# G units in vintage: how it was done (test removed 2026-10-31)
User: "we can remove all the test gear stuff keep note on how its done tho". It worked in game; removed because it was only a test.
Everything is kept in `Modding Stuff/references/gear_gunits_archive/`: `gunits.c` (engine, v10.6.35 form), `sets_gtd/` (specs, art, encodings, build script), `gtd_gear_chronicle.txt` (deck), `g_units_vintage_test_20261030.md` (the day-by-day log).

## Confirmed in game by the user
Vintage deck builder takes G units; they show in the game's own G DECK section; Stride works in a vintage fight; a G guardian can be called to the guard circle; the prompt-free G key flow was built after that.

## The pieces
1. **Cards.** G units have no vintage base, so build on a retail G unit (DZ-BT06/005) and force regulation (+0x18) to vintage (2) in cards.json and card_rows.bin after make_mod (`sets_gtd/_data/build_mods.py`). Grade 4, type 22. Stride row: `{"from": "DZ-BT06/005#0"}`. Ids were 14501-14542.
2. **Deck builder accepts them.** Hook 0x140366870(menu, card): "is this G unit in a ride deck combination?" Say yes for the fan ids, or adding gives the ride deck popup.
3. **Native G DECK section.** It already exists in the vintage screen, only locked. In the editor's update (DeckCustom vf28 0x140360c50), for format +0xd2a8 == 2: set +0xd2a4 = 1, call 0x140073d60(menu + 0xD0E8, 1, 2) to enable cursor tab 2, set its count with 0x140073490(menu + 0xD0E8, 2, count, 0). NOP the jne at 0x140368177 so the tab cycle reaches tab 2 (format 1 runs as before). Use this, not an overlay panel or a list swap.
4. **Stride in a vintage fight.** Hook 0x1401332f0: in vintage (game + 0x6A4 == 2) skip the status 0x65 test, keep 0xa7, and pass if the G list (fighter +0x74c count, +0x758 array) has a face-down card. Fight setup already fills zone 0x12 in every format.
5. **Generation Break.** Use the row's keyword field: 15 = GB1, 16 = GB2. It counts face-up G units on the VC and in the G zone. Do not build it from a zone condition: that misses the VC.
6. **G guardian rows** (Uluru G-FC03/042): no Stride row. Call: EB01/025#0 (event 311, action 299) with circle 22; conditions both vanguards grade 3+, at most 3 face-up in the G zone; cost discard a heal (filter 17 value 4, cost from D-BT11/051#0). Skill on GC: event 6 with **circle 3** (without it every G zone copy fires). Return: event 47 (put into drop from GC, BT01/073#0) with **circle 9**, action 207, target 0x230000: never confirmed in game.
7. **Engine for guardians.** Circle code 22 in circle_hook = position 0x12 and not face up, and only the first face-down copy (one offer per guard step). Stride list: the select screen lists the whole G zone, so while FightStrideStep (0x1400de080) is in state 3, take cards with no kind 8 row off the zone list and put it back after. No prompt unless asked: gate circle 22; G key or the overlay button during FightBtlGuardStep (0x1400d42b0) state 4 arms it; at state 5 (no guard chosen) fire event 311 again and go back to state 2.

## Known limits when removed
AI cannot Stride (generic script has no Stride hooks). G guard only offline, no on-screen confirmation besides the button. Guarding one chosen unit when several are attacked: not built. G-TD01/001's extra turn has no retail row. The G guard return and the G GUARD button were not reported working.
