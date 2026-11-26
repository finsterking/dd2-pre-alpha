# Handoff: c2-sets-a (builder A), 2026-11-19 ~21:50

Builder A builds, in English release order, five G sets as **vgsim test mods**:

- G-FC03
- G-CB03
- G-BT08
- G-BT09
- G-TD10

The test mods live only in `output/test_mods`. Nothing is installed and nothing is committed.

Coordinator: session `local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1` ("C2 sets compatibility").

Teammates:

- **c2-checker** (`local_f3e86845-e608-4b74-b8f7-8a0b3ac0e28a`): runs vgsim fights, audits and the suite.
- **c2-engine**: builds the G test engine pieces.
- **c2-sets-b**: builder B, ids 23000+.

**State at handoff:**

- No job of mine is running.
- I do **not** hold heavy.lock. At 21:45:56 it was held by `c2-checker vgsim g_bt08_absolute_judgment` (the checker is checking my BT08 0.1.4).
- Terminal tab `c1` ("c2-sets-a: DDB fetch") is idle at a prompt in `Modding Stuff\tools`.

## Rules (binding)

- **Never** launch the game.
- **Never** touch the real game at `E:\...\steamapps\common\VGDD2`.
- **Never** write to `I:\Dear Days 2 Author` (the user plays there).
- Install nothing and commit nothing without the user's OK.
- Test mods go to `output/test_mods` only, never `mods/`.
- G engine code goes only behind `#ifdef DD2_G_TEST`, and every engine change is mirrored in vgsim (that is c2-engine's job).
- Python:
  - use `python -E -X utf8` (never `python3` in Bash);
  - run heavy work through `tools/capped.py`;
  - heavy jobs (fights, hunts, suite) run in the checker session only. Builders run build-only steps.
- Build only with `run_set.py SET VER --no-legion --only build`, while holding heavy.lock.
  - The lock is the file `heavy.lock` in `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\`.
  - Content: `"<who> <what> <ISO time>"`. A lock older than 30 minutes counts as stale.
- Jobs over a minute run in a visible Terminal panel tab, linked in the reply.
- Say "checked by the tools", not "no game launched".
- Keep notes by topic, and keep `notes/sets/g_era_status.md` (the status board) updated.

## Tools and scripts

| what | where |
|---|---|
| build wrapper (waits for the lock, takes it, builds, releases it) | `H:\claude\claude\f8bf8e44a78c3aa1\c6e9d878-90a8-4860-ba8b-9fec88898536\scratchpad\build_locked.ps1 <set_folder> <version>` |
| capped build-only call it wraps | same folder `build_set.ps1` (scratchpad; may be wiped, see the fallback below) |
| Super row decoder | same folder `superrow.py <set>/_data <key>` (e.g. `14471#1`) |
| verdict drafter | `tools/mod_pipeline/draft_verdicts.py SET_FOLDER [--force]`: keeps existing verdicts and redrafts only the keys you delete; the draft "ok:" logs are sometimes another card's log, so review them |
| new set scaffold | `tools/mod_pipeline/new_g_set.py` (skips G guardians in G_UNITS) |
| trial deck lists | `tools/mod_pipeline/g_trial_deck.py` (prem-P8..P12) |
| vgsim | `tools/vgsim` (delayed-row G-unit check in `interp.py` ~3303) |

If the scratchpad is gone, rebuild by hand in a visible tab:

1. Write the lock file.
2. Run:
   ```
   python -E -X utf8 tools\capped.py python -E -X utf8 tools\mod_pipeline\run_set.py <set_folder> <ver> --no-legion --only build
   ```
   Check `capped.py --help` for its exact argument form.
3. Delete the lock.

Build output: `output/test_mods/vintage_g_<code>/mod.json` holds the version, and `output/vgsim/<set_folder>_vgsim/runs/<stamp>/` holds the step logs.

**Per-set files** (`sets/<folder>/_data/`):

- `import_super.py`: Super drafts → `super_hand.json` / `super_rows.json`.
- `hand_encodings.py`: OWN / OWN_HIDDEN entries win over `super_hand.json`; `_with_remaps` applies the importer's remaps.
- `fix_texts.py`, `make_specs.py` (OLD_TEXT for errata'd cards), `make_sp.py`.
- `audit_verdicts.json`: one verdict per audited row.
- `run_set.json`: its "with" list holds every earlier G mod.

## Sets

| set | folder / mod | ids | version built | checker | verdicts |
|---|---|---|---|---|---|
| G-FC03 G Fighters Collection 2016 | `g_fc03_g_fighters_collection_2016` / `vintage_g_fc03` | 22542-22592 | 0.1.3 | 0.1.3 CLEAN: 7500 fights, 0 crashes, coverage 153/153; 018 #1 now completes 182× | 148 ok / 5 INEXACT |
| G-CB03 Blessing of Divas | `g_cb03_blessing_of_divas` / `vintage_g_cb03` | 22601-22645, SP 22651-22663, Re:01 22664, W prints 22665-22668 | 0.1.2 | fights on 0.1.0: 3000, 0 crashes; 0.1.2 audit done | 152 ok / 15 INEXACT |
| G-BT08 Absolute Judgment | `g_bt08_absolute_judgment` / `vintage_g_bt08` | 22671-22774, Re:01 22775, SP 22781-22816 | **0.1.4** (21:44, all steps ok) | 0.1.3 CLEAN: 5700 fights, 0 crashes, 318/318; **0.1.4 being checked now** | 283 ok / 35 INEXACT (refresh after 0.1.4) |
| G-BT09 Divine Dragon Caper | `g_bt09_divine_dragon_caper` / `vintage_g_bt09` | 22821-22924, SP 22929-22954, Re:01 22955, Re:02 22956 | 0.1.3 | 0.1.3 CLEAN: 5400 fights, 0 crashes, 280/281 (the gap is filter 33, which has no vgsim description; not a row issue) | **FINAL** 250 ok / 31 INEXACT |
| G-TD10 Ritual of Dragon Sorcery | `g_td10_ritual_of_dragon_sorcery` / `vintage_g_td10` | 22961-22978 | 0.1.0 | CLEAN: 900 fights, 23/23 | **FINAL** 23 ok |

Name parts:

- CB03: 478 Raindear, 479 Rosa, 480 Clear.
- BT08: 481 Arboros, 482 Nightmareland.
- BT09: 485 Raging, 486 Descendant.

The board (`notes/sets/g_era_status.md`, rows G-FC03 / G-CB03 / G-BT08 / G-BT09 / G-TD10) lists every encoded row per set. The INEXACT and text-only rows are listed with their reasons in each set's `audit_verdicts.json`; print them with:

```
python -E -X utf8 -c "import json;[print(k,v) for k,v in json.load(open('audit_verdicts.json',encoding='utf-8')).items() if v.startswith('INEXACT')]"
```

### G-FC03

- **Encoded:**
  - 001 / 005 (number 951);
  - 003 (951; INEXACT: "stood" counts as chosen);
  - 010 (952 / 1082);
  - 012 (hidden drive-check row on 0x1010d);
  - 014 (filter 913);
  - 015 (engorge 1078 steps);
  - 016 (hidden 158 CONT);
  - 017 (thunder bind steps);
  - 018 #1 (kind 10, zone 0x210000);
  - 019 (charging marker + 949 + 913);
  - 020 (947 / 1083);
  - 024 (Rue shape, hidden row on 0x860000);
  - 034;
  - 041 (zone 0x1b0000);
  - 042 (cond 61);
  - 044 (0x100e6);
  - 047.
- **Text-only:** 006, 007, 008, 049.
- **Open:** **049 Sebreeze**. The user approved engine piece E22 ("yes it has my ok", relayed by the coordinator), and c2-engine is building it. When c2-engine says E22 is ready:
  1. ask it for the exact numbers;
  2. add an OWN entry for G-FC03/049 in `hand_encodings.py`;
  3. build FC03 **0.1.4** with the lock;
  4. tell the checker;
  5. refresh the verdicts.

### G-CB03

- **Encoded:**
  - 004 #0 (OR soul / event card 19113);
  - 010 (event 58 OR 919);
  - 011 #1 (918);
  - 018 (filter 8 = 26);
  - 023 / 034B / 034W (battle-phase OR 152 / 245);
  - 039B/W ICHIKA (cond 72);
  - 040 (INEXACT: current name);
  - Duo Sentinel / Forerunner;
  - OWN_HIDDEN 026 = [].
- **Text-only:** 001, 003, 004 #1, 008, 011, 012, 026, 035 h2, 024 #1. c2-engine's answer for these (its C3-a..i list) was "text-only for now".
- **Open:** CB03 has had no fight run since 0.1.0. Its last checker step was the 0.1.2 audit. If the coordinator wants it, ask the checker for 0.1.2 fights.

### G-BT08

- **Encoded:**
  - 004 (954);
  - 007 (action 347);
  - 015 / 020 old triggers;
  - 018 #1 Maja (0.1.4, see below);
  - 021 (918 shield; INEXACT: the chosen unit counts);
  - 024 / 032 (918 CONT);
  - 033 (row 2 on 0x250000);
  - 061 #2 (event 303);
  - 076 (1011);
  - 080 (INEXACT: cond 1074 dropped);
  - 089 (event 950, circle 9);
  - 090 (battle-phase OR);
  - Brave / Bloom marker rows: 023 024 046 048 (keyword 57) / 043 100 (keyword 52).
- **Text-only:**
  - 104 Pichan (old text: "lose Resist" needs an engine request);
  - 068, 008, 036;
  - about 30 one-offs that c2-engine marked "text-only for now".
- **0.1.4 change:** 018 #1 Maja (and SP S10, id 22790). In `hand_encodings.py`, OWN `"G-BT08/018"` has `steps[1].effects[1].target` = `"0x210000"`; it was `0x230000`.
  - Why: vgsim flags a delayed row held by a G unit on "this card" (0x23) as lost in game, after the user saw G-BT02/033 fail in game.
  - **Risk I told the checker:** Maja is a G guardian. Its return row (circle 9, action 207) sends it to the G zone at the end of the battle, before the end-of-turn row (hidden #2: action 22 on 0x6b0000, the called unit to soul) is due.
  - If the checker says the row is still lost, the fallback is to hold the delayed row on the called rear-guard instead (e.g. 65 on 0x1f0000, the card just called, then hidden row 2 on 0x210000). Check with c2-engine that action 65 accepts a non-self holder first.
- **Open:**
  1. the checker's 0.1.4 result, then a verdict refresh;
  2. 036 waits on c2-engine's small per-retire piece.

### G-BT09

- **Encoded:**
  - 003 #1;
  - 003 #2 Altiel Rescue (heal up to 951, then `_deal` steps);
  - 005 (951 + 918);
  - 008 (951 + charging marker);
  - 012 / 025 Rescue markers (keyword 56);
  - 015 #2;
  - 019 Time Leap (`time_leap.py`, on 0x5012f);
  - 021 #1 / 098 #0 Wave (cond 177);
  - 024 (INEXACT: Stride grade);
  - 025 #0 Hageete Rescue 2;
  - 032 (event 42 + filter 33, part 486);
  - 040, 043, 093;
  - 045 / 047 (event 944 + filter 914);
  - 058 (INEXACT: cond 0 dropped);
  - 069 (exact, restored);
  - 081 (event 948 + hidden 158);
  - 087 (918).
- **Text-only:** 31 INEXACT rows in total, including the text-only Super-flag rows (001 #2, 002, 004 #1, 009 #2, 020 #2, 029, 034 #2, 046, 065, 079 #1, 080 #1, 083 #1), charging one-offs (036 #1, 076 #1, 081 #1), 087 #0, 104 old text, and 005 #1 / 008 #1 G-zone face-up costs.
- **Done.** The verdicts are final; the rows the checker re-audited carry its fight completion counts.

### G-TD10

Done: 001 #2 (kind 7 on 0x1b0000 <= 1), plus deck `decks/g_td10_shadow_paladin.txt`.

## Open with c2-engine

1. **E22** for FC03/049 Sebreeze: status "building". I need its numbers once it's ready.
2. **Per-retire piece** for BT08/036 (small, promised).
3. **Answered "text-only for now":** the rest of the BT08 / BT09 one-offs, CB03 C3-a..i, BT08 068 / 008.
4. If Maja 0.1.4 still fails: can action 65 hold on a non-self target (the called rear-guard)?

## Exact next steps

1. Wait for c2-checker's message on BT08 0.1.4 (Maja).
   - **If it's clean:** delete the `G-BT08/018#1` and `G-BT08/S10#1` keys from `sets/g_bt08_absolute_judgment/_data/audit_verdicts.json`, run `draft_verdicts.py g_bt08_absolute_judgment`, and review the redrafted lines. Hand-patch "ok" lines that quote another card's log, using the checker's completion counts. Mark the BT08 verdicts final on the board.
   - **If the row is still lost:** try the fallback above, then build 0.1.5 with the lock.
2. When c2-engine reports E22: encode FC03/049, build FC03 0.1.4, send it to the checker, refresh the verdicts.
3. When the per-retire piece lands: encode BT08/036 and include it in the next BT08 build.
4. Optional, if the coordinator asks: CB03 0.1.2 fights through the checker.
5. Keep the five rows on `notes/sets/g_era_status.md` current. When all five have clean checker reports and final verdicts, report "done" to the coordinator.

Lessons for builders are recorded in memory `g-era-sets-run.md` (builder-A paragraph). In short:

- DDB text uses the U+2010 dash ("Rescue 2‐"), so match `[-‐]`.
- Hidden-row numbering skips empty paragraphs.
- Delayed rows run on the card holding the status.
- G units must not hold delayed rows on 0x23.
