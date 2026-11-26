# vgsim: the last 29 open codes (hand-over, 2026-11-10)

**Result (2026-11-10, passes twenty-three and twenty-four): all 29 are closed. `todo.py` lists nothing.** What the
exe showed for each code is in `notes/vgsim/vgsim_standard_gaps_20261109.md`, "Pass twenty-three" and "Pass twenty-four"
(actions 321 / 282, third attempt with the user's OK). The full history is in that note; this one is the short
version for whoever goes on.

## Rules (the user's, unchanged)

- Never touch the real Steam game folder. Never start VGDD2.exe. Using the exe as a FILE is fine.
- Every code's meaning comes from the exe file (disassembly, or `vgsim oracle`), never from card text alone. Our own
  engine numbers come from the engine C sources / `output/addon/engine/src/README.md`. Never leave a GUESS.
- After two failed attempts at one problem, stop and report.
- Keep printouts short. Commit only if asked (nothing is committed). Never stash, reset or switch branches.
- Do not edit `mods/vintage_bt17` (another session's files).
- All work goes in `I:\Dear Days 2 Modded\Modding Stuff`.

## Where things are

- vgsim: `Modding Stuff/tools/vgsim` (`interp.py`, `engine.py`, `carddb.py`). Tests:
  `vgsim/tests/test_standard_gaps.py` (helpers `board()`, `frame()`, `cond()`, `do()`, `cont()`; `@covers((kind, N))`).
- Helper scripts: `Modding Stuff/tools/vgsim_std/`
  - `todo.py OUT.json`: the open list. `hunt_std.py 2` (standard) / `hunt_std.py 1 all`: fresh hunts (together
    they take longer than two minutes: run them in the background).
  - `ctx.py ADDR[:before[:after]]`: disassembly around an address. `calls.py ADDR`: a function's calls and compares.
  - `card.py CODE`: a card's rows with its text.
  - `fires.py N ...`: the fire sites of an event (`mov edx, N` followed by a fire call).
- Disassembler: `Modding Stuff/authors_repo/VGDD2-Fan-Mod/re/vgre.py` with
  `VGDD2_EXE="I:/Dear Days 2 Modded/VGDD2.exe"`. Useful: `find "BA CF 00 00 00"` (an immediate),
  `switch ADDR --by-case`, `owner ADDR` (the act class of a function), `callers ADDR`, `names`.
- Exe data dumps: `vgsim/data/exe_*.json|txt`.
- Run from `Modding Stuff/tools`: `python -E -X utf8 -m unittest discover -s vgsim/tests -t .`,
  `python -E -X utf8 -m vgsim force`, `python -E -X utf8 -m vgsim oracle selects|triggers|trigfilters|conditions`.

## State on 2026-11-10 (after pass twenty-three)

- `todo.py`: nothing.
- Tests: 469, one known failure (`Coverage`: actions 299, 207, 906, 907, 908, condition 1067, added by other
  sessions).
- Standard hunt 794 decks: 0 crashes, 0 unknown codes.
- All formats 1415 decks: 0 crashes, 0 unknown codes (after pass twenty-six). Tests 476, all pass.
- Force 5123 abilities: no errors. The four exe checks: 0.

## Traps already paid for

- Write patches as a Python file (made with the Write tool) with an assert-replace helper and run it. Bash heredocs
  break on backslashes and quotes. Never `str.replace` without checking the count.
- `interp.py` and `tests/test_standard_gaps.py` have CRLF line ends, `engine.py` has LF: a patch helper must read
  with `newline=""` and convert its strings. Git Bash `grep -c $'\r'` reports 0 on CRLF files: count in Python.
- `data/exe_fire_sites.json` keeps its events under the top key `"events"`, and its scan misses sites. Search the
  event number as an immediate and read the function. An event with no `mov edx, N` at all is kept in another
  register across a loop (39 in r12, 30 in r13, 253 in ebx, 217 in edi, 249 in ebx): search
  `BB / BD / BE / BF <imm32>` and `41 BC / BD / BE / BF <imm32>`.
- fire_event(ecx = player, edx = event, r8 = event card); fire_event_source adds r9 = second card. In the acts the
  owner's events use register di, the other player's use bp.
- Zone highs with no case in zone_high_resolve are handled in target_collect 0x1400b2790 (switch 0x1400b28f1,
  value - 16), and a cost's zone can be tested by hand in cost_req_candidates 0x1402dcd80 (0x4F).
- Zone lows that only set query flags are automatic: add the flag's per-card test to `interp.FLAG_TESTS`
  (query_flag_checks 0x14011ce50) and `_low_auto` picks the low up.
- Statuses: the dispatcher only stores them. Find the READER with `vgre find "BA <status> 00 00 00"`; the status
  getters are sub_140112a30(list, status, card, 1), sub_140112340, sub_1401126a0 (value), sub_140119f30(card,
  status, ability row). Many hits are events with the same number: read the call that follows.
- Effect durations: the row's low word is mapped by 0x1402f6710 to an end kind (1 -> 4 turn, 2 -> 3 battle,
  3 -> 9 fight, 4 -> 8 opponent's next turn, 5 -> 7, 6 -> 0xa, 7 -> 0xb trigger check); FightActUpdateAdditional
  removes one end kind. Kinds 7 (duration 5) and 0xa (duration 6) have no reader read yet.
- A status amount has two halves: per_x_amount 0x1402f6780 (once, when the status is built) and
  status_amount_adjust 0x140302340 (per target, at resolution: "becomes N", "per grade of that unit"). An amount
  that depends on the target is in the second.
- Name routines take a mode: 1 equal, 2 contains, 3 not equal, 4 not contains.
- Position codes: 1 VC, 2 back centre, 3 / 4 front RCs, 5 behind 3, 6 behind 4. Previous-zone codes: 8 deck,
  9 hand, 0xA soul. Game +0x6a8 = who went first, +0x33d8 turn player, +0x33dc turn number, +0x33e0 phase.
- Moving a card between zones resets its mods and statuses (`Inst.reset`); what must survive a call lives in its own
  slot (`as_unit`, `placed`).
- A test board from `board()` has no pending decision: set `g.pending = (0, "main", None)` before `legal_moves()`.
  With no legal guard the guard step is skipped, so put the cards in hand before the attack.

## Still open

- Actions 321 and 282 are closed: their per-target half is in `status_amount_adjust` 0x140302340, not in
  per_x_amount (321 = + amount2 per `amount` grades of the target; 282 = the target's power becomes this card's).
- "call without circle": fixed in pass twenty-six (BT06/031 Deadly Nightmare).

## Left as shortcuts (each has a comment in the code; pass twenty-six in the gaps note)

- Action 490 (ours): stored and read, but vgsim has no Prison call ability (card 99999 has no ability rows; stopped
  after two attempts).
- Status 53 (action 95): an over trigger is not repeated.
- Effect damage: queued checks wait while a battle's own trigger check runs; the dominate attack still uses the old
  check without trigger effects.
- Action 410 and 297 are no longer shortcuts (410 matches the exe; 297 ends where the batch check ends).

## Found, not fixed (not in the 29)

- DZ-BT12/061 Impassive Brave Shooter #0 (our mod): an empty effect row where the text gives the unit an AUTO, and no
  "fourth battle or more" condition.
- DZ-BT04/002 Aelquilibra #1: damage (action 26) then action 237 with duration 7. vgsim checks effect damage at once
  and without trigger effects, so the -10000 stays until the opponent's next trigger check ends. The order in which
  the exe runs the two acts is not read.
- BT17 Phoenixraizer Drill-wing: number BT17/017 in the mod vs BT17/007 on the printed face; its stand select
  (zone 0x30007) lacks "with a unit in your back row of the same column".
- Name parts, settled from the files (gaps note, "Pass twenty-five"): in THIS game (ModLoader, English names and
  English needles) ten mod cards match a name part by accident: EB08/034 Starker Wind = "Stark", BT14/044 Mystical
  Hermit = "Hermit", D-PR/1234 Flauros = "Phantom", BT17/051 Witch Doctor and D-PR/1364 WitchingVibrato = "Witch",
  EB07/025 Battle Sister, Maple = "Maple", BT12/018 + S10 Miracle Pop, Eva = "Eva", D-PR/1283 / 1284 Verticalong =
  "Vert". The add-on install (Japanese names) does not. vgsim says "no" for them (its rule: both installs must
  agree). Fixed by engine 10.6.134 (name_part_not.h; BUILT in output/engines/engine_10_6_134, NOT installed yet). The 0x7F00 parts
  are used by no ability row.
- Event 249: XoverDress has its own act and fires only 153; vgsim now fires 249 for overDress only.
