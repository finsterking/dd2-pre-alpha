# Hand-off: touken-builder, Touken Ranbu sets G-TB01 / G-TTD01 / G-TB02 (2026-11-29)

Test builds only (`output/test_mods`), checked by the tools. Nothing installed, nothing committed, nothing sent out, no park-file or
pack-tool edits. User asked for the Touken Ranbu cards on 2026-11-29; the Hanamaru deck sets (G-THD01 / G-THD02, Japan only) were
asked about in this session and the user said **skip them** ("skip it if its not needed and if its not english").

## Hand-off lines (brief format)
- `G-TB01 0.1.1 HANDED`: mod `output/test_mods/vintage_g_tb01`, folder `sets/g_tb01_touken_ranbu_online`, 47 cards (42 mains +
  S01-S05), 87 rows, vgsim **7 decks, 2,100 fights, 0 crashes**, name parts 0 findings, check_refs OK, 0 visual findings,
  **1 parked** (015 #1, text only), 0 INEXACT. Text gate FAILS until the one park key is merged.
- `G-TTD01 0.1.0 HANDED`: mod `output/test_mods/vintage_g_ttd01`, folder `sets/g_ttd01_touken_ranbu_online`, 16 cards, 19 rows,
  vgsim **3 decks (2 generated + the printed list), 900 fights, 0 crashes**, every AUTO / ACT completed, text gate 0 unparked,
  name parts 0 findings. Printed deck list: `sets/g_ttd01_touken_ranbu_online/decks/g_ttd01_touken_ranbu.txt` (50 main + 4 G).
- `G-TB02 0.1.3 HANDED`: mod `output/test_mods/vintage_g_tb02`, folder `sets/g_tb02_touken_ranbu_online_2`, 51 cards (46 mains +
  S01-S05), 101 rows, vgsim **7 decks, 2,100 fights, 0 crashes**, text gate 0 unparked, name parts
  0 findings, **1 INEXACT** (005 #1 + its SP S02 #1), 0 parked.

## Ids (g_ids_free.py 2026-11-29: free against retail, the author's 13.1.1 + 13.1.2 packages, all mods + test mods + set specs)
- G-TB01/NNN = 28000 + N (28001-28042), S01-S05 = 28061-28065
- G-TTD01/NNN = 28100 + N (28101-28116)
- G-TB02/NNN = 28200 + N (28201-28246), S01-S05 = 28261-28265
- Block 28000-28399 is mine; 28043-28060, 28066-28100, 28117-28200, 28247-28260, 28266-28399 are free inside it.

## Nation / clan / races (as the Super mod marks them; the author's 13.1.2 has no Touken card)
- **nation 16** (Touken Ranbu, collabnat.c), **clan 27**, regulation Vintage (as every G set), races 43-49 = the game's own
  "Touken Danshi - Uchigatana / Ootachi / Tachi / Tantou / Naginata / Yari / Wakizashi" rows (76 Tsurugi unused).
  make_specs.py of the three folders: `TOUKEN_NATION, TOUKEN_CLAN = 16, 27` (DingDongDB has clan "Touken Ranbu", no nation).
- Race fix: the EN G-TB01 printing of 011 / 016 / 027 prints "Touken Danshi - Tachi" (read off the EN scans); the JP printing and the
  EN G-TTD01 reprints of the same cards say Uchigatana, as the Super does -> race 43 (make_specs OLD_STATS). Matters for G-TB02's
  "boosts a <Touken Danshi - Uchigatana>" rows.
- Stats, EN names and JP names of all 113 cards in the Super pool match the specs (G-TB01/027 Ookurikara is not in the Super:
  DingDongDB only, vanilla).

## What the commander has to add (exact entries)
### tools/addon/make_tester_addon.py
```python
# SETS (English release order is the commander's call: JP dates are Nov 2015 for G-TB01, Feb 2017 for G-TTD01 + G-TB02; I did
# not check the EN dates)
("G-TB01", ["g_tb01_touken_ranbu_online"], "vintage_g_tb01", None),
("G-TTD01", ["g_ttd01_touken_ranbu_online"], "vintage_g_ttd01", None),
("G-TB02", ["g_tb02_touken_ranbu_online_2"], "vintage_g_tb02", None),
# G_PACKS (JP titles = DingDongDB JP printings' setName in sets/<folder>/_data/dingdongdb.json; "others" sort 11NN: next free
# after G-CB07's 1133; rates_from EB05 as the other title boosters; art stems gtb01 / gtb02)
("G-TB01", "g_tb01_touken_ranbu_online", "Touken Ranbu -ONLINE-", "「刀剣乱舞-ONLINE-」", 1134, "EB05", "gtb01"),
("G-TB02", "g_tb02_touken_ranbu_online_2", "Touken Ranbu -ONLINE- 2", "「刀剣乱舞-ONLINE-」弐", 1135, "EB05", "gtb02"),
# trial deck (the _missing / G_DECKS_AFTER_MT01 shape; memory g-shop-decks-1831: next index 157, next recipe 199)
("G-TTD01", "g_ttd01_touken_ranbu_online", "g_ttd01_touken_ranbu", "Touken Ranbu", "刀剣乱舞", 199,
 "Touken Ranbu -ONLINE-", "「刀剣乱舞-ONLINE-」"),
```
- The three mods need the C3_MODS-style gate / TRISTEN_ONLY as the commander decides (Tristen's pack; testers not asked).
- Pack art is staged: `sets/g_tb01_touken_ranbu_online/pack/gtb01_logo.png` + `gtb01_pack.png`,
  `sets/g_tb02_touken_ranbu_online_2/pack/gtb02_logo.png` + `gtb02_pack.png` (copied unchanged from
  `B:\Cardfight Vanguard\Hd Cardfight logos\Legos\gtbt01.png` / `gtbt02.png` and `\Packs\gtb01.png` / `gtb02.png`). pack_step.py of
  both folders has the names, titles and a one-line description (the descriptions are my own wording, EN + JP).
- **No deck tile art for G-TTD01** on B: (`Hd Cardfight logos\Decks` has gtd01-gtd15 only): use G-TTD01/001's face as G-LD03 did,
  or the user's art.
- Park key to merge into notes/sets/g_parked_abilities.json: `output/touken/touken_parked_20261129.json` (1 key, G-TB01/015#1).
- name_part_not lines: none needed (no part matches a card it should not).

### Name parts (g_new_parts.py, in sets/g_era_parts.json + output/test_mods/_test_name_part_mod_jp.h; move to the shared header at install)
523 Toushirou = 藤四郎, 524 Jiroutachi = 次郎太刀, 525 Taroutachi = 太郎太刀, 526 Ichigo Hitofuri = 一期一振, 527 Honebami Toushirou =
骨喰藤四郎, 528 Namazuo Toushirou = 鯰尾藤四郎, 529 Maeda Toushirou = 前田藤四郎, 530 Hirano Toushirou = 平野藤四郎. Every JP string was
checked against the JP card texts (「…」を含む) and is part of the JP names; name-part check 0 findings on all three sets.

### Engine / shared pieces
| what | file | why |
|---|---|---|
| header keywords **148** Shinken Hissatsu, **149** Homare, **70** Nitou Kaigan, **204** Homare-paid marker | none (inside KW_OPEN 50-99 / 146-255) | the Super's 48 / 49 are the author's next numbers (he owns 45 / 46 / 47); ours +100 as Harmony |
| collab nation page: Touken Ranbu showcase | collabnat.c `g_cn_ext` entry `{16, L"Touken Ranbu", 219, {220, 221, 222}, {0}}` | showcase `{0}` = not listed on the new-deck nation page; put 4 of our ids there, e.g. `{28001, 28002, 28003, 28005}` (Mikazuki Munechika, Hotarumaru, Ichigo Hitofuri, Kogitsunemaru) + engine rebuild |
| clan 27 name (optional) | clanfmt.c `g_cf_clan_names[27]` / `g_cf_clan_jp[27]` are NULL | only the engine log and the One Clan popup read them; clan 27 is in no Vintage nation row so the popup never offers it. `L"Touken Ranbu"` / `L"刀剣乱舞"` if wanted. NOT seen in game: which flag / nation a Touken deck gets in the deck list (the editor works the nation out from the first vanguard's clan) |
| Legion ids | gen_legion_ids.py rerun (gc1_legion_ids.h) | G-TB02/012 Jiroutachi Toku 28212 + 013 Taroutachi Toku 28213 are a Legion pair (legion_act rows, filter 909 users) |
| **missing piece: action 1971 (proposed)** | gunits.c Stride cost + vgsim | G-TB01/015 #1 "{CONT}{VC}: while you are paying the cost for Stride, if the G unit you Stride has "Taroutachi" in its card name, the cards in your hand get grade +2" (Super action 984, target 0x40001, amount 2). The Stride cost reads only a hand card's own action-206 row. Wanted: while a vanguard row with action 1971 (amount = +grade, name-part filter 525) is on, every hand card counts +amount when the G unit being stridden passes the filter. Parked until then |
Engine numbers of ours the rows already use (all existing pieces): actions 918 (G-TB02/006 #1, 031 #0), 1948 (Legion helper rows
012 #2, 013 #3); conditions 1006 / 1007 (Legion), 1011 (your turn), 1077 (did not hit); filters 907, 908, 913 (G-TTD01/012 #1).

### vgsim (exact patch, main vgsim: I did not touch it)
`tools/vgsim/interp.py`, `_zone_cards`, the `hi == 3` rear-guard branch has `elif lo == 0xB and holder is not None:` (your other
rear-guards in this unit's column) but no low 0xA, so a select on zone 0x3000a offers every rear-guard (found on G-TB02/046's
Super row). Patch, right above that line:
```python
        elif lo == 0xA and holder is not None:            # your rear-guards in this unit's column, this unit too (flag 0x61f)
            col = COLUMN.get(g.pos_of(holder))
            out = [u for u in out if COLUMN.get(g.pos_of(u)) == col]
```
(G-TB02/046 itself now uses the retail 0x3000b, so no built row depends on the patch.)
Coverage: header keywords 148 / 149 / 204 / 70 are listed as "missing codes" by vgsim_coverage (no `@covers(("keyword", N))`
test). Proof instead: `output/touken/probes/homare_probe.py` (0 failed) and `touken_scan.py` (0 findings); a unit test from the
probe can go into vgsim tests if the commander wants the coverage number up.

## Keywords (notes/sets/g_keywords_basics.md "Touken Ranbu keywords")
- Shinken Hissatsu = condition kind 7 on the damage zone 0x70001, count 3, >= (native) + header keyword 148.
- Homare = the Blaze shape, native rows only: every Homare row has a step-0 condition kind 6 "no vanguard of yours has a row with
  keyword 204" and a last step action 88 that gives your vanguard(s) the card's own marker row (keyword 204) until end of turn;
  header keyword 149. Probe on the real cards: A paid once -> the second Homare is refused; B two Homare AUTOs waiting together ->
  exactly one pays; C the marker lasts until the end of the turn. Shortcut: the marker sits on the vanguard (a vanguard that
  leaves VC in the battle phase after a payment would lose it; no Touken card does that).
- Nitou Kaigan = name-only keyword, header keyword 70, read by filter 8.
- "Hissatsu" alone is not a keyword on any card.
- Importer (the three folders' import_super.py, patched by `output/touken/scripts/patch_importer.py`, `patch_importer2.py`,
  `patch_importer3.py`): keywords 48 / 49 -> 148 / 149 (also every filter 8 value), the keyword of a PRINTED paragraph comes from
  its printed text (the Super's marks are inconsistent), KEEP_KEYWORDS + 48 / 49 / 70 (a GB row keeps the Touken keyword, GB
  becomes "kind 7 on 0x470002"), cond 897 / action 997 -> the Homare pieces, STATE_ROWS[4] = the keyword-204 marker row.

## Hand rows (hand_encodings.py blocks ABOVE `HAND = {}`, each with its reason)
- G-TB01: 015 #1 text row (parked); 031 #0 event 25 + trigger filter 19 (grade <= 3) + "3 or more {REST} rear-guards" (zone 0x30004).
- G-TTD01: 002 #0 event 12 + "this unit is boosted" (kind 5 on 0x320000); 007 #0 event 83 + trigger filter 19 (grade <= 2).
  Reprints (reprints.py SOURCE): 004 / 005 / 006 / 009 / 010 / 013 / 014 / 015 take rows + JP text from G-TB01 027 / 011 / 016 / 019 /
  032 / 036 / 037 / 038 (016 Gokotai prints the Heal reminder line, G-TB01/039 does not: its own spec).
- G-TB02: 005 #1 (INEXACT, below); 008 #0 column stand (zone low 0x1D) + marker row; 017 #2 three steps (reveal; not a trigger ->
  CC1; trigger -> hand / else deck bottom); 018 #0 + granted row 1 = retail action 281 amount 0 (no grade 0 from hand to GC);
  046 #0 select zone 0x3000b; 012 / 013 #0 = `_auto_legion`. fix_texts.py: two DingDongDB bracket slips (027 #0, 038 #1).
- DingDongDB slip: the JP printings of G-TB02 018 / 022 / 029 / 036 are not linked to their EN pages; their JP pages were fetched
  and merged (`output/touken/scripts/merge_tb02_jp.py`, `output/touken/tb02_jp_pages.json`).

## Parked / inexact rows
| row | state | why |
|---|---|---|
| G-TB01/015 #1 Jiroutachi | **parked, text only** | Super action 984: no engine piece (see the table above) |
| G-TB02/005 #1 Tsurumaru Kuninaga Toku (+ S02 #1) | **INEXACT** | "at the end of that turn, choose one unit called with this effect, you may return it to hand": a G unit cannot hold the end-of-turn row (G-BT02/033 lesson), so the unit is chosen when the ACT resolves and it gets the end-of-turn "you may return this unit to hand" row. Possible upgrade: give the row to both called units + a "returned" marker like Homare's |
| Homare | shortcut | marker on the vanguard (above) |
Rows never completed in the fights: see "Builds / tests".

## Faces / text
- EN faces: 47 + 16 + 51 from `B:\Cardfight Vanguard\Cardfight Sets FIxed\G-TB01`, `G-TTD1`, `G-TB02`
  (`output/touken/scripts/touken_faces.py`); no Touken card is in Updated Removed Erratas and no DingDongDB text says "Updated".
  JP faces: official cf-vanguard.com PNGs via fetch_images.py (94 / 32 / 102 handled, 0 errors). vgsim_visual: 0 findings on all three.
- `output/fixed_faces/wm_scan.py` was NOT run by me (it scans every set; the EN faces come straight from the fixed folder).

## Builds / tests (2026-11-29, heavy lane, VGSIM_G_TEST=1, 300 fights per deck)
| set | version | build | decks / fights / crashes | never completed | scenario check | text gate | name parts |
|---|---|---|---|---|---|---|---|
| G-TB01 | 0.1.1 | 10:51, check_refs OK, 0 visual, exe checks 0 | 7 / 2,100 / **0** (run 20261129_111336) | 3: 023 #0 + 024 #0 (Forerunners never used as first vanguard / ridden by a filler), S02 #1 (SP copy not in a deck) | 62 abilities, 5 flagged (read) | **1 unparked: 015 #1** | 0 findings |
| G-TTD01 | 0.1.0 | 10:55, check_refs OK, 0 visual, exe checks 0 | 3 / 900 / **0** (run 20261129_105611) | 0 | 14 abilities, 2 flagged (001 #1 = the Stride text row, 009 #0 = no grade 4 unit on the test board) | 0 unparked | 0 findings |
| G-TB02 | 0.1.3 | 11:35, check_refs OK, 0 visual, exe checks 0 | 7 / 2,100 / **0**, unknown codes none (run 20261129_113540) | 3: 012 #2 + 013 #3 (Legion helper rows, gu_heart_row_off stopgap), S02 #1 (SP copy) | 76 abilities, 2 flagged (015 #0, 028 #1: read) | 0 unparked | 0 findings |
Row counts (built, vgsim): 87 + 19 + 101 = 207 rows on 114 cards. `touken_scan.py`: 0 findings (no keyword / filter value 48 / 49
left, every printed Shinken Hissatsu / Homare / Nitou Kaigan paragraph has its header keyword, every Homare row has both marker
pieces, every Shinken Hissatsu row its damage condition). `homare_probe.py`: 0 failed (rerun on the final builds).
Build history: G-TB01 0.1.0 -> 0.1.1 (filter 8 values 48 / 49 -> 148 / 149); G-TB02 0.1.0 -> 0.1.1 (005 target, text slips, test decks)
-> 0.1.2 (005 as the given end-of-turn row) -> 0.1.3 (046 column select). vgsim coverage: 49 / 87, 11 / 19, 63 / 101 rows; the
uncovered ones are the header-keyword rows (148 / 149 / 204 / 70 have no `@covers` test in main vgsim).
RAM note: between 10:41 and 10:47 the heavy lane waited because the user's Card Image Fixer window held 16.5 GB; nothing was forced.

## How to rebuild
- One set after the other (specs + import on the light lane, build + audit + vgsim on the heavy lane, visible Terminal tab):
  `& 'output\touken\scripts\chain_all.ps1' -V1 <G-TB01 version> -V2 <G-TTD01 version> -V3 <G-TB02 version> [-Only tb01,ttd01,tb02]`
  (order matters: G-TTD01 reads G-TB01's applied rows, G-TB02's overlay holds both). Fights only:
  `& 'output\touken\scripts\set_check.ps1' -Set <folder> -Mod <mod> -N 300 -SkipAudit`.
- Logs: `output/touken/logs`, run folders `output/vgsim/<folder>_vgsim/runs/`, audit records `output/vgsim/<folder>_vgsim/audit/clan27.md`.
- TEST decks (vgsim only, NOT printed lists, not for the shop): `sets/g_tb01_touken_ranbu_online/decks/test_g_tb01_homare.txt`,
  `test_g_tb01_shinken.txt`, `sets/g_tb02_touken_ranbu_online_2/decks/test_g_tb02_nitou_legion.txt`,
  `test_g_tb02_shinken_toushirou.txt`. The generated decks mix filler cards of other clans (so "forerunner: not the same clan"
  counts are deck content).

## Review state (honest)
- Every row's forced resolution in the audit records was read: G-TB01 and G-TTD01 in full, G-TB02 in full over two builds
  (0.1.0 record). The SP printings copy their mains.
- The "describe" check lists 20 / 2 / 23 concept mismatches: read, all are the heuristic's (cost wording, states); none changed a row.
- Scenario-check flags left: G-TB01 006 #0, 019 #0, 026 #1, 028 #0; G-TB02 015 #0, 028 #1: each is the test board's content
  (no grade 3 in the drop, no grade 4 unit, column content, a CONT-given row), read against the rows.
- Not seen in the game: everything (test builds). The first in-game looks I would ask for: a Touken deck in the deck editor
  (clan 27 / nation 16 filter and flag), Homare twice in one turn, G-TB02/005's end-of-turn return, the Legion pair 012 / 013.


## UPDATE 2026-11-29 ~12:45: user "i want nothing as text only or inexact if u need engine pieces do them"
Both open rows are now EXACT in the set sources (hand_encodings.py); the builds G-TB01 0.1.2 / G-TB02 0.1.4 are queued on the heavy
lane (waiting for free RAM: a 13 GB Minecraft java process; nothing was closed). Park file `output/touken/touken_parked_20261129.json`
is now obsolete: **nothing to merge** once 0.1.2 is built.
- **G-TB01/015 #1 Jiroutachi = new engine piece action 1971 -> status 622** (bench `bench_touken/engine_g` = copy of
  `output/engines/engine_g_test`, base `.base_engine_g`; built with `bench_touken/engine_g/build_touken.ps1` on the heavy lane,
  **self test 0 failed**, 6 new lines "1971: ..."). A sibling of 956: VC CONT on your player card (target 0x260001), Stride-cost
  discards count grade +2, not bound, only while the request is the Stride row of a Taroutachi G unit (`g_gc1_taroutachi_gunits`
  = {28008} G-TB01/008; no other Taroutachi G unit in the three sets). Numbers: action 1971 (ours, 19xx), status 622 (after our
  620 / 621; the author's statuses end at 609 before 643). Hunks: `output/touken/engine_1971_gc1.diff`,
  `output/touken/engine_1971_vgdd2_engine.diff` (vgdd2_engine.c: 1971 in the CONT-status NULL list + `if (a == 1971) return 622;`).
  Add-on port: gc1.c is already shipped in Tristen's add-on with 955 / 956, so the same two files carry it (g-gaps / commander).
  In-game check for Tristen: Jiroutachi on VC, stride Taroutachi: grade 1 cards from hand count as 3 (one grade 1 + nothing else
  pays the Stride); striding another G unit: no bonus.
  Hand row: `super:5791#1` with action 1971 on 0x260001 (their 984 = the same family as G-LD01/003's -> 956).
- **G-TB02/005 #1 Tsurumaru Kuninaga Toku (+ S02) = exact, no engine piece**: the ACT gives row 2 to EACH unit it called (action 88
  on 0x1f0000 until end of turn, only with 2+ face-up G cards); row 2 = event 70 on RC, "you may", return this unit to hand, only
  while no vanguard of yours holds marker row 3 (keyword 205), and a return gives the vanguard row 3 until end of turn. So exactly
  one called unit can return (declining one = choosing the other). The end phase's AUTOs resolve before the G unit returns, so the
  vanguard is the same card for both checks. (Retail-style alternative rejected: the delayed row on the G unit is lost, the
  G-BT02/033 in-game report; the author's DZ-SS02/017 / 018 use that shape and are on our "looks wrong" list.)
- **Homare marker = exact** (was called a shortcut): the marker sits on your vanguard and every Homare cost is paid in your battle
  phase (all are "when this unit's attack hits a vanguard"); no Touken card changes the vanguard after that in the same turn, and the
  marker ends with the turn as the rule does.
- **G-TB02/046 column** (vgsim gap): row uses retail 0x3000b; vgsim fix for 0x3000a in the bench.
- **vgsim mirror (bench_touken/vgsim)**: action 1971 (engine.py pflags `stride_p2_taroutachi`, interp.py `stride_grade` +
  `TAROUTACHI_GUNITS`, action table line) + the 0x3000a rear-guard zone fix + test `tests/test_touken_20261129.py` (2 tests OK).
  Full bench suite: 988 tests, the failures are the ones main already has (main run of the same ids: 6 failures; bench-only error =
  test_text_only_gate import path). Patch: `output/touken/vgsim_touken.diff` (15 changed lines). **My `lane.py bench push touken`
  was refused by this session's permission check**: the commander (or the user) pushes it. Until then main vgsim reports action 1971
  as unknown in run_set's checks; my proof runs use the bench vgsim (`output/touken/scripts/bench/*_fights.py`,
  `output/touken/probes/pieces_probe.py`).
- Number claims: action 1971, status 622, marker keyword 205 (and 204 from before).

## FINAL 2026-11-29 evening (after "go now"): all three sets exact, green with the bench vgsim
- Builds: G-TB01 **0.1.2**, G-TTD01 **0.1.0**, G-TB02 **0.1.4** (output/test_mods). No text-only, no INEXACT, no parked rows left in the
  built specs (the Heal-reminder paragraphs of G-TTD01/016 and G-TB02/044 are reminder text, as the text gate counted them before).
  Park file obsolete: **nothing to merge**. name-part check 0 findings.
- Fights with the BENCH vgsim (`output/touken/scripts/bench_fights.ps1`, results output/touken/bench_hunt): G-TB01 7 decks / 2,100 /
  **0 crashes**, G-TTD01 3 / 900 / **0**, G-TB02 7 / 2,100 / **0**, unknown codes none. Only never-completed rows: G-TB02/012 #2 and
  013 #3 (Legion helper rows, the known `gu_heart_row_off` stopgap that 13 rows in 8 other sets share).
- `output/touken/probes/pieces_probe.py` on the real built cards: **0 failed** (J1-J4: Jiroutachi on VC -> grade 1 counts as 3 for
  Taroutachi's Stride, 1 for Mikazuki Munechika's, no bonus on RC; T0-T2: Tsurumaru gives row 2 to both called units, exactly one
  returns, also when the first is declined). `homare_probe.py` 0 failed, `touken_scan.py` 0 findings.
- Needs from others (not mine to do): (1) engine 1971 / status 622 hunks to g-gaps-3 (output/touken/engine_1971_*.diff); (2) the
  vgsim bench push (output/touken/vgsim_touken.diff), the user is asked by the commander; until it lands, main vgsim run_set steps
  call 1971 an unknown code, so run these sets' vgsim half with the bench scripts; (3) the pack-tool entries listed above.
- 2026-11-29 16:58, after the commander pushed the vgsim bench to main: **main vgsim run_set (vgsim half)** G-TB01 0.1.2 run
  20261129_165104 and G-TB02 0.1.4 run 20261129_165...: both 7 decks / 2,100 fights / **0 crashes**, unknown codes none, text gate 0
  unparked, negatives 0 failed, name parts 0. Coverage lists the marker keyword 205 rows (no @covers test, like 148 / 149 / 204 / 70).
