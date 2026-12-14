# PR summary: EB11 Witch overcall fix (for the user's yes; NOT pushed)

**Branch:** `eb11-witch-overcall` in `authors_repo/wt-eb11-witch`, off his main 42c56cee (DZ-BT13.3.4). Nothing is committed
or pushed. Builder: `tools/mod_pipeline/make_upstream_eb11_witch.py`.

**What changes (5 card files, one ability each, no engine file):**

| Card | Ability | Was | Now |
|---|---|---|---|
| EB11/001 Fianna + EB11/S01 | 1 (CB2 ACT, Legion) | retire up to 2 rear-guards, opponent looks at 10, MAY call grade 0s to ANY RC | opponent REVEALS 10, MUST choose a grade 0 per chosen RC, called OVER those RCs, shuffle |
| EB11/004 Rias | 2 (CB2 ACT) | the same with 1 RC / 5 cards | the same, 1 RC / reveal 5 |
| EB11/006 Deirdre, EB11/014 Dana | 0 (placed, SB1) | retire, then the opponent calls a grade 0 from drop to any RC | the call lands over the chosen rear-guard |

**How:** his own shape from G-FC02/028 / PR/0209:
- action 8 reveals;
- action 174 stores the chosen unit;
- select place 20 (his place_hook) puts the call on that unit's RC;
- the opponent picks (chooser 1), and the pick is mandatory.

Fianna's second circle: a second 174 into slot 1 from zone 0x3F, then place 21. The exe's case 174 was read at 0x1402f59f3:
it clears slot [amount], then stores. Each call step is guarded so that no call can land on an open RC. His texts, his Witch
part 488 and every other field stay as they are.

**Checks:**
- pr_check: PASS. 5 files, all inside the allow list; 0 private words; his modtool builds all 11 abilities; 0 unknown
  engine numbers. No engine file, so no engine self test.
- vgsim: `test_eb11_witch_overcall_20261206`, 5 tests with a hostile opponent (skips, other circles). They were red on the
  old rows and are 5/5 green now.
- Cold review (fresh agent): rebuilt the rows with his modtool and traced the edge cases; nothing serious. Fixed after it:
  "choose one" made mandatory (chooser 0), plus one wrong zone in a note.
- Risk left: the opponent picks from the revealed list of a reveal of their own deck. The same shape is in his
  G-FC02/028 / PR/0209, but no retail row does it, so one real game test is the proof.

**Why vgsim missed it:** vgsim plays rows as built (retire, look, optional pick, any circle are all modelled correctly), and
nothing compared the row with the card text. New class check: `vgsim/tests/test_text_call_shape_20261206.py` (reveal /
"to that RC" / "chooses" without "up to", against the row). It was red on the old EB11 rows.

**Class check over all cards (installed pool + new EB11):**
- Ours, fixed: EB11/001, S01, 004, 006, 014. 006 and 014 were found by the check.
- Ours, open: G-CB03/008 #2 and S08 ("choose one of your RCs ... call it to that RC"; the call can land on any RC). The
  chosen RC may be empty, so 174 + place 20 cannot hold it. The only piece for that is our private gc1.c place 39, so it
  needs a decision.
- Author / retail: none.

**Our side the same round (1.8.48):** sets/eb11 source fixed. make_tester_addon has 5 REPLACE "ability" entries (his spec +
our ability, his texts / parts kept, plus his Legion heart row). adopt-1334 has been told to build the testers' 1.8.48 with
it. test_mods vintage_eb11 is 0.1.12 (vgsim only). source/mods was not rebuilt: it is an installed-set trap, and EB11 is his
now.

Notes: `notes/bugs/eb11_witch_overcall_20261206.md`.
