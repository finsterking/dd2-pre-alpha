# G-TD15 Messiah Dragon of Rebirth = mod vintage_g_td15 0.1.1 (C3 builder A, 2026-11-27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_td15. Folder sets/g_td15_messiah_dragon_of_rebirth (new_g_set.py from the
current g_bt01 template + setup_c3_set.py). Checked by the tools only. Rebalanced to builder A from builder B's queue (commander).
18 cards (Link Joker trial deck, Messiah), ids 24727-24744 (the gap after G-TD14). No SP of its own. Faces 36 / 0 errors.

## How it is built
- DingDongDB 18 codes; Super drafts 15 cards (18 rows imported, 3 + 1 hidden flagged), 1 auto Stride-grade row (map_833).
- Reprints of cards we build (reprints.py): 007 = G-BT05/016 Arrester Messiah, 018 = G-TD05/019 Beloved Child of Superstring
  Theory (their rows). 004 / 010 = game cards D-PV01/114 / 138 (make_specs).
- No new name parts. vgsim overlay (run_set.json 'with') = the CB05 list (all G sets so far + vintage_pr + G-CB03).
- Hand rows:
  - 003 #0: the Super's hand select had mode 1 on a call (check_refs refused 0.1.0): mode 2, chooser 256 ('up to one'); step 1
    = retail lock 242 on up to one rear-guard of each fighter.
  - 008 #1 "when another card is locked or unlocked" (their event 499 sub-events 17 / 16): three triggers = gc1.c 918 + 0x103
    (another rear-guard locked, either player) / 233 (your other card unlocked) / 242 (your opponent's card unlocked).
    INEXACT: vgsim's END-PHASE unlock fires 242 only, so your own card unlocking in your end phase is not caught (engine
    question sent to g-engine / bug-desk).
  - 003 #1 / 008 #0: text rows, PARKED (pieces below).

## Audit (audit_lines.py on 0.1.1, VGSIM_G_TEST=1): 28 rows = 25 ok / 3 INEXACT (+ 008 #1)
- 003 #1 (text: "if a locked card was unlocked this turn by your card's effect", their 891), 008 #0 (text: "cannot be locked by
  card effects", their 935 amount 4). Labels in sets/.../_data/audit_verdicts.json.

## Fights (run_set --only vgsim --no-legion -n 450)
- 0.1.0: check_refs FAIL on 003 #0 (above); name_parts blocked by builder B's G-FC04/042 (fixed by builder B).
- **0.1.1: 3 decks, 1350 fights, 0 crashes, coverage 28 / 28, negatives 3 / 0 failed, unknown codes none, never completed 3,
  name parts 0, check_refs OK, text gate 0 unparked (2 parked).** 003 #0 completed 2430, 008 #1 completed 2027.
- Never completed: 002 #2 / #3 (Lady Healer as a G guardian: the CPU never G-guarded with it, as G-TD14/002), 014 #0
  (Forerunner: the generated deck holding Aurion fills grade 1 with BT01 Royal Paladins, "not the same clan" 900 / 900).
- Header keyword > 34 (not 45): 0 rows. vgsim keyword gate: OPEN (G test engine).

## For g-engine
- "this unit cannot be locked by card effects" (008 #0, their 935 amount 4).
- history "a locked card was unlocked this turn by your card's effect" (003 #1, their 891).

## vgsim end-phase unlock fix (2026-11-27, no rebuild)
- vgsim engine._phase_end now fires 242 + 233 + 231 like the exe (g-engine RE). Recheck 0.1.1: 1350 fights, 0 crashes;
  008 #1 2539 completed (was 2027): **008 #1 exact now** (audit 26 ok / 2 INEXACT).
