# gfix-sets-b handoff (2026-11-21)

Builder B of the gfix team. My sets: G-TCB01, TCB02, CB01, CB04, FC01, FC02, FC03, CMB01, EB01, LD01, LD02, SD01, SD02 and TD04-TD10.
The source list is `notes/sets/g_missing_effects_20261121.md`. The team board is `gfix_board.md` in the side-session notes folder.
- Every result here is checked by the tools only. Nothing is installed and nothing is committed.
- All test builds are in `output/test_mods`. The build scripts are in `output/gfix_sets_b/`.

## Builds (version bumps, minor only)
| Set | Mod | Version | Rows changed |
|---|---|---|---|
| G-TCB01 | vintage_g_tcb01 | 0.1.1 | 001, 003, 025, 028, 040, 053, 060 |
| G-TCB02 | vintage_g_tcb02 | 0.1.6 | 004, 006, 008, 014, 018, 019, 035, 046, 047, and the SP prints S01, S03, S05, S09, S11 |
| G-CB04 | vintage_g_cb04 | 0.1.6 | 010, 021, 041 |
| G-FC02 | vintage_g_fc02 | 0.1.2 | 002, 007 |

- TCB02 0.1.5 was superseded by 0.1.6.
- Status: check_refs OK on all four builds. The vgsim check is pending at gfix-checker; its results go on the board's verdict table.
- `audit_verdicts.json` still needs rewriting from the checker records once they arrive (recipe in `handoff_c2_sets_b_final_20261120.md`).

## How each fixed row was encoded (existing pieces only)
- **Condition 1080** (this ability put a card into the drop) = "if a card was put": TCB01/025, TCB01/028.
- **Number 954** (all face-up G zone cards) as a select count: TCB01/003 (search and call) and TCB02/008's granted stand.
- **Number 951** (face-up G zone cards with this card's name) as a select count: TCB02/006.
- **Filter 913** (not chosen in list N), always in a later step than the choice:
  - TCB01/001: the opponent's hand cards they did not keep are bound face down (243). The end-of-turn row is #2. Same shape as FC03/014.
  - FC02/007: value 1 = the rear-guards you did not keep.
- **918** (stat × amount2 per counted card, per = amount bits 8-15):
  - TCB01/060: a CONT with filter 8 keyword 201 (engorged).
  - TCB02/019: per two Hammsuke.
  - TCB02/014: shield per two {REST} opponent's units (filter 912 1).
  - TCB02/006: per chosen unit.
- **Grants the importer had cleared, now restored with their hidden rows:**
  - TCB02/008: stand up to 954.
  - TCB02/004: Shadowstitch. Remembers the attacker with 174 on 0x2E, then searches on 0x5007F. Verdict is "inferred" because I assumed event 37's event card is the attacker.
  - TCB02/046: retail action 281, same as TCB01/057.
  - TCB02/047: action 330. INEXACT until engine piece E7 lands (330 attacks from the back centre circle only).
  - CB04/010: reveal 2, bind 1, CC when the bound card is a Zodiac Time Beast (kind 5 on 0x4B0001, race 34; the CC step is DZ-BT04/041).
  - CB04/021: `time_leap(..., grant=True)`, the same shape as G-BT05/041 Kug-Bau.
- **TCB02/035 and 006 "cannot intercept"** = retail action 71 on the chosen unit, duration 4 (DZ-BT02/105#0), not a granted CONT. The half "cannot be chosen by its OWNER's effects and costs" has no piece yet. Resist (status 8) points the wrong way: it blocks the other player's effects.
- **Super 909 (REPEAT) unrolled:**
  - TCB01/053: runs row 2 once.
  - FC02/002 Holy Flame: two repetitions gated on 1+ / 2+ face-up Holy Flame. INEXACT: capped at 2 by the 5-step limit.
- **The rest:**
  - TCB01/040: retail event 114 (same column). INEXACT: a normal call from hand also triggers it.
  - TCB02/018: number −65535 = "any number" (D-BT03/090), plus condition 94 for 3 or more open RCs.
  - CB04/041: event 128 + condition 1074, CC = action 6.

## Not engine work (false positives in the scan)
The LB4 enablers G-CB01/031B, 031W, G-EB01/025, G-TCB01/046 and 069 already work by card id (bt17.c), and their verdicts are already ok.
G-CMB01, LD02, SD02, TD04-08 and TD10 had no rows in the list.

## Still open (waiting on a named piece, or parked)
- **Waiting on gfix-engine:**
  - E7 (attack from any back-row RC): CB04/025, TCB02/025, TCB02/047.
  - E2 (Stride hand grade): LD01/003.
  - E3 (into the G zone from VC, plus turn face down): SD01/001 #3.
  - E9 (opponent calls N deck-top cards): FC01/042 and part of FC02/003.
  - E10 (deck top face down as a locked card): FC01/006.
  - GG Gear Groovy: CB04/003 and S02. The user said to build it after everything else.
- **Gaps sent to gfix-engine on 2026-11-21 (REQ posted, waiting for an E number or a P):**
  - The "cannot be chosen by its owner's effects + costs" status: TCB02/035, 006, S03 (INEXACT for now).
  - "Did not discard TWO": FC02/009.
  - A sum-of-grades ≤ 4 drop call: FC03/007.
  - "Grade ≤ the number of cards time leaped": FC03/006.
- **REQ posted to gfix-engine on 2026-11-21 ("Builder B open rows"), waiting for an E number or a P:**
  - Super 922 multi-zone costs: TCB02/001, CB04/002 + S01, FC03/008. Each needs 4 cost parts and a step has 3 cost slots; moving a part to a later step makes the cost non-atomic.
  - TCB02/002: opponent cannot call to RC. vgsim has no RC version of the GC-call statuses (73 / 119 / 189).
  - CB04/040: immune to being put into the deck by Chronoscommand cards.
  - CB04/016 #1: zone low "opponent's cards with the same grade as the chosen card". #2: "the milled cards have the same grade".
  - CB04/024: call deck-top cards to GC.
- **Parked by gfix-engine's own list** (`gfix_engine_groups_20261121.md`, P): FC02/041 (lose all ACT abilities), TD09/014 and TCB01/040 (rough rows kept as they are).
- **Parked on purpose (rough, with the reason in the row):**
  - TCB02/009 + S06 "cannot be chosen by trigger effects" (engine P2).
  - TCB01/030 (capped at 4).
  - TCB02/005 + S02 (no per-name cap).
  - FC02/017 (two searches instead of one search of two).
  - FC03/003 (counts chosen units, not stood ones).
  - FC03/049 Sebreeze (E22 timing, accepted by the user).

## Reprints (G-BT05 SR / G-BT09 Re:)
- Six are simple make_sp copies of cards we already have:
  - SR03 = BT10/007, SR04 = BT13/007, SR05 = BT03/003.
  - Re:03 = BT12/001, Re:04 = BT10/006, Re:05 = BT09/002.
- SR02 Pentagonal Magus = PR/0080, which we don't have, so it needs that promo built first.
- I asked the session that started me (the coordinator id local_f7455e70 was not reachable). None of the seven is made yet.

## Later on 2026-11-21
- Reprints: the coordinator ruled that gfix-sets-a makes the 6 simple copies, and SR02 Pentagonal Magus is parked because it needs vintage promo PR/0080 built first. Nothing for B to do.
- The add-on name part 410 "Witch" misses G-FC02/009 MiMi and 026 CooCoo: their official Japanese names use ウィッチ, but the add-on's only text is 魔女. This is the same class as KNOWN `ADDON G-BT01/065`. It is passed to gfix-engine as an add-on fix (a second Japanese text). The set files are correct, so no FC02 rebuild is needed for it.
- heavy.lock is left to gfix-checker until its queue has finished.
- gfix-engine's pieces are wired in hand_encodings but NOT built yet. Script `output/gfix_sets_b/build_batch3.ps1` builds TCB02 0.1.7, CB04 0.1.7, LD01 0.1.3 and SD01 0.1.1. It runs after gfix-checker gives a lock slot. TCB02 0.1.6 and CB04 0.1.6 are superseded.
  - Back-row attack = retail action 21: TCB02/025, 047, CB04/025 are now exact (E7 is no longer needed).
  - LD01/003 = 956. INEXACT: the Blaster G unit is not checked.
  - SD01/001 #3 = event 955 + action 957. INEXACT: the player may also choose this card.
  - CB04/003 + S02 Gear Groovy = 960 + two 88 grants of placeholder row #3 (event 0). INEXACT: the first AUTO of each card. Two engine confirmations are asked for (event 0 is safe; an "other face-up G" low exists).
  - Open: FC01/006 Glendios (engine's "try 902 + lock", not attempted).

## Batch 3 (user: "fix the ones with tough results and do gear groovy"), BUILT, check_refs OK, vgsim pending at gfix-checker
TCB01 0.1.2, FC02 0.1.3, FC03 0.1.5, TCB02 0.1.7, CB04 0.1.7, LD01 0.1.3 and SD01 0.1.1 replace every earlier version.
- Rough rows fixed with existing pieces:
  - TCB01/030: five steps, exact.
  - SD01/001 #3: low 0x06.
  - FC03/003: zone 0x6F, units stood this turn.
  - FC02/017: one search of two, using 174 + 0x3F + filter 913.
- Gear Groovy is built: 960 plus two grants. It is still INEXACT, giving the first AUTO with no choice; I asked gfix-engine for the choice.
- Asked gfix-engine for the rest:
  - Diablo: the Blaster check.
  - Holy Flame: a REPEAT.
  - Frog Raider: a by-effect column filter.
  - TD09/014: a not-from-hand filter.
  - Aragoto: a per-name cap.
  - TCB02/035 and 006: an owner-choose status. TCB02/009: a trigger-choose status.
  - Glendios E10: 902 + lock does not fit within 5 steps.
  - The 922 costs, TCB02/002, CB04/016 / 024 / 040, FC02/009 / 041 and FC03/006 / 007.
- Build log finding: the G-TCB02/017 en face shows an UPDATED-style red stamp. That is a face issue, not part of the rows.

## Batches 4 + 5 (BUILT, check_refs OK; vgsim queued at gfix-checker)
The current versions are TCB01 0.1.2, FC02 0.1.3, LD01 0.1.4, TCB02 0.1.9, CB04 0.1.8, FC03 0.1.6, SD01 0.1.2 and TD09 0.1.2.
- **User bug, G-LD01/001 #2 Phantom Blaster "Diablo":** the GC lock never fired. The fix is 163 < 5 (the cost's 3 + the opponent's 2), set in `tools/mod_pipeline/g_grants.py` CONDS, and the opponent now chooses exactly two (chooser 1). gfix-engine confirmed that cost retires write the 163 record.
- **G-LD01/003 Diablo:** exact. gfix-engine's 956 now checks the Blaster G unit.
- **Stamped face:** G-TCB02/017 EN is now the wiki scan G-TCB02-017EN-RR, resized to 350×510. The original is in `output/gfix_sets_b/replaced_faces/`. It was the only stamped face in my sets.
- **gfix-engine answers (07:45), wired in:**
  - Gear Groovy's placeholder is now a hidden kind-0 row. Choosing which AUTO is parked, so the row stays INEXACT on the first AUTO.
  - TD09/014 is exact: filter 908, mask 0xFFFFFDFE.
  - The 922 cost splits are INEXACT but encoded: TCB02/001, CB04/002 + S01, FC03/008.
  - SD01/001 #3 is back to 0x470002 (INEXACT).
- **Parked by gfix-engine:**
  - TCB02/002 (no player-wide "cannot call to RC" status).
  - The Holy Flame repeat.
  - Frog Raider's "by effect" column check.
  - The per-name caps (Aragoto).
  - The owner-choose and trigger-choose statuses (TCB02/035, 006, S03, 009, S06).
  - CB04/016, 024, 040; FC02/009, 041; FC03/006, 007.
  - Glendios E10.
