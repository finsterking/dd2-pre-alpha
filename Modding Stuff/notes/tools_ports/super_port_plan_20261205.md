# Super -> ours port plan (card-fixer, 2026-12-05)

User 2026-12-05: "use as much of super as u can port just make sure its in our code not theirs as super has different ids
and stuff from our mod". Source list: `super_vintage_usable_20261205.md` (same folder).

Rules for every port
- Our code only: rows go into our set specs (`sets/<set>/_data/hand_encodings.py` / `g_gaps_rows.py` / `g_grants.py`) with OUR
  card ids, OUR name parts (incl. PART_REMAP / race +2 in the add-on), OUR action / condition / event numbers. A Super number we
  lack = a new number in OUR engine (engine_g_test/*.c, our free ranges), never their DLL code or their number copied blind.
- Engine: re-implement from the exe facts (address + behaviour) in our C, own hooks, own self test; mirror in vgsim same turn.
- Each batch: vgsim red test first -> fix -> green -> set rebuild (lane) -> eot_check-style diff -> I: (small fixes straight in).
- Starts AFTER 1.8.45-T is on I: (no edits under a running pack build).

Batches (small first)
1. Rulings on rows we already have: Dust G-BT14/003 + SR04 (no self-damage when opp at 5, FIX18-11), Drachma side targeting
   (FIX18-12) check, Ultima keeps the 2 called units (FIX18-13) check, Neon Gyze deck rule (FIX15-5).
2. Ultima G-BT14/002 #1 + SR01: native select mode 5 order over the top cards + action 39 instead of 1040 (FIX45-5); 998 left.
3. Lock ring VFX left behind (FIX52-1, CardView::ClearLock 0x14033FC50) - engine, small.
4. 132 imported G/PR cards changed in Super since 11-13: dump Super's current rows (`super:<id>#n`, capped light lane, 406 MB
   pkl), diff vs ours, re-encode only real fixes by hand (never re-import over hand edits). Per set, biggest first:
   G-BT14, G-CB06, G-EB03, G-CB07, G-EB02, pr06, G-FC01.
5. Mouse click in the simultaneous-AUTO order popup (FIX11-1, exe 0x1401A7B85) - engine, medium.
6. op 65 delayed snapshot (B1, exe 0x1400B14A7) -> Wily Revenger, Mana BT15/023, EB11/021 - engine, medium.
7. Parked rows: 1053 Sandy G-CB07/015, 1306 face-up of face-down (G-EB03/024 #2, /055 #0, G-BT13/047 #2), 1328 Drachma +
   Dominate queue priority 0x1400D4E6A, 982 Gehourakan (Card::CanMoveTo 0x140118A50).
8. Dragfall G-BT14/008 #0 (+S03, PR/0735): keyword 22 empty-param gate + CB-1-per-G1 + alt cost (two-part cost in P2).
9. Ideal Ego Messiah G-EB03/009 #0 (+S05, /070 #0): lock-to-RC cost, FIX38-7 / FIX55-3 traps.
10. Gyze G-BT14/001 #1 #2 whole card (FIX12-3/4/5, 13-1/2, 14-1, 7-1) + CPU Ultimate Stride.
11. Reprint specs (MBD3, TD15, MBT01 ...) so more Super deck lists build; `vgsim.super_decks build`.

Status: plan only (2026-12-05 evening).

## Batch 1 done (card-fixer, 2026-12-06 ~02:30)
- Dust FIX18-11: ours already right. Damage only when opp <= 4 (step-2 condition 0x7000E), no self damage, and 203 = base power so
  [Shield] / trigger power add on top. Test line added: test_g_gaps_zeroth_20261129 (+5000 on 1 = 5001), 5/5 OK.
- Drachma FIX18-12 / Ultima FIX18-13: #1 rows still PARKED (g_parked_abilities.json), nothing to check yet: fold into batch 7 / 2.
- Neon Gyze FIX15-5: we have no Zeroth Dragon G deck rule in the deck builder at all: fold into batch 10 (Gyze).
