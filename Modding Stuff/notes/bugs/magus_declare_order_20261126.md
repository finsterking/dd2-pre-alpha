# Magus "declare a card name" shows the deck in order (Discord testers, 2026-11-26)

Report: every Magus declare (EB07/004 Stellar, EB07/014 Crescent, FC02/005 Floral, G-BT05 Magus) asks to choose a card
from the deck and the list shows the deck IN ORDER, so the top card is known.

## What we have
- declare.c (ours, v10.6.43, now also in his engine source): condition 1050 sorts the fighter's deck list by card id
  (decl_hide_order), action 520 records the pick + restores, 1051 restores. Self test passes on a fake fighter only.
- NEVER confirmed in game (no note says so).
- Rows checked 2026-11-26 (EB07/004, G-BT05/050): step 1 = condition 1050 + the deck select + action 520; step 2 = 1051;
  step 3 = 1052 (EB07/004 also step 4 = 1053). Same shape everywhere: not a row bug.
- I:\Dear Days 2 Author\vgdd2_engine.log(.prev) has no "declare" lines: no Magus played on I: in the last two sessions.
  The log speaks only on a failed scan ("deck list of player N not found") and at 1052/1053 ("declared X, revealed Y").

## Suspects (need one in-game Magus use + vgdd2_engine.log)
1. "deck list ... not found" in the log: the 0x400-0xA00 scan of mk_fighter misses the list -> fix the scan.
2. "declared/revealed" but no "not found": the sort ran on SOME list -> the pick screen reads another list, or its
   candidate list is built before step 1's condition runs. Then one instrumented build (elog on hide: offset, n, first
   ids; elog in decl_restore: which caller). Mind the 2-cycle limit.

## 3DS reference (user's screenshots, G Stride to Victory, Raincloud-calling Nine-headed Dragon King stride)
"Choose a card name to declare." list =
1. first entry: a card NOT in the deck, with its own prompt "Declare a card that isn't in the deck." (the miss option);
2. then the G zone cards (strides);
3. then ONE copy of every card name in the deck (forerunner too), in a fixed order unrelated to the deck order.
User: a G zone card is also "not in the deck", but declaring one would show your strides and fails with an empty G zone,
so the 3DS keeps its own "not in the deck" entry.

## USER PICK 2026-11-27: one copy per name, fixed order (option 1 below). bug-desk-2 builds it after the 1.8.27 packs,
with hide / restore elog lines; install only on the user's yes. Still no declare lines in I:'s engine log.

## Fix options (user to choose)
- fits the existing deck pick: one copy per name in a fixed order (hides top card + copy counts). decl_restore must then
  also put the count back (today it skips the restore when the count changed).
- full 3DS list: needs non-deck cards (a "not in deck" dummy + G zone) inside a deck pick: maybe not possible in the exe.
  Matters for EB07/004 (1053 miss branch: a player cannot force a miss today).

## 2026-11-27 bug-desk-3: one card per name BUILT (bench_bugdesk, not installed)
declare.c: 1050 sorts by id + keeps one card per name; every restore rebuilds the real order from the cards still in the
deck (full count back); hide / restore elog lines; 7 self-test checks; 10.6.211+vt77 self test 0 failed. vgsim mirrored
(test_declare_one_per_name_20261127.py). Handed to g-engine-2 for the 13.0.x port (make_addon_engine OUR_FILES + md5 guard).
Root cause still NOT confirmed in game: first Magus use after 1.8.28 -> vgdd2_engine.log "deck hidden (list +0x..)" or
"not found". Details: side-session-notes/local_550abfd4.../bug_desk_3_20261127.md.
Next (user 2026-11-27 "Quick fix, then zone"): Tristen's fake declare zone, notes/bugs/magus_declare_zone_research_20261127.md.
