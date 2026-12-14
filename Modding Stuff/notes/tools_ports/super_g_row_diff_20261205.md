# Super G-era row changes vs our rows (2026-12-05)

Read only. 132 codes from `super_vintage_usable_20261205.md` #3. Per Super ability row: a 3-way diff of
**the Super row as we imported it** (`sets/*/_data/super_rows.json`, written by each set's import_super.py from the
`carddb_super.pkl` of that day) -> **Super now** (`F:\DD2 Super mod` data.lpkg as installed, FIX56) -> **our BUILT row**
(`output/test_mods/*/compiled/ability_rows.bin`, `vintage_*` wins). Rows are paired by the card JSON `from: super:<id>#<n>`
(or the `_note` 'Super row <id>#<n> flagged' of a text-only fallback), not by index. Only fields Super changed are judged.
Card-id filters (types 1/3/9) map by code, name parts (2/15) by the Japanese string. Scripts:
`H:/claude/claude/f8bf8e44a78c3aa1/ccb5c952-794c-45b3-bc58-41f322d32630/scratchpad/` dump_super.py, known_retail.py, diff_rows.py, report.py.
[field in our hand set] = ours still holds the old Super value but our hand `set` writes that field: review before porting.

## Counts

| verdict | rows | meaning |
|---|---|---|
| REAL FIX | 45 | Super changed it, our built row still has the old value, the new numbers are retail (or have our map): port |
| REAL FIX (partial: other changed fields are ours) | 9 | as REAL FIX for the PORT fields; the others we set ourselves |
| NEEDS ENGINE | 12 | the port needs a Super-only number (not in any retail row: inferred from vgsim carddb.pkl) or a filter-9 sentinel we never use |
| OUR EDIT | 24 | our row holds a different value on purpose (hand `set`/`clear`, or a text-only fallback row): see note |
| ALREADY OURS | 36 | our row already holds Super's new value (we fixed it ourselves / via our map) = NOISE |
| UNCHANGED | 149 | Super row identical to our import snapshot = NOISE (the card's change is elsewhere) |
| NOT USED | 63 | Super row we never took (their Stride machinery / kind 0 / flagged) = NOISE for us; deltas listed when known |
| total | 338 | 338 Super rows of the 132 cards (assert-checked) |

Per card (worst row wins): REAL FIX 53, ALREADY OURS 32, no row change we use 20, OUR EDIT 18, NEEDS ENGINE 9.

Four-way (task verdicts): NOISE 248, REAL FIX 54, OUR EDIT 24, NEEDS ENGINE 12.

## Caveats (inferred parts)

- Our snapshots are NOT pristine Super: `g_era_race_fix_20261202.py` rewrote race filters (type 7) 15/19/34/37/39/63 -> 131/132/
  127/128/130/129 in every super_rows.json, and `author_kw.py` / `renumber_author_1303.py` header keyword 46/47 -> 146/147 and
  filter 8/916 value 47 -> 147. Super-now rows are pushed through the same maps before the diff, so those show as nothing.
  No other writer of sets/*/_data/super_rows.json found (grep); other repeated deltas (cond 19->160, event 16->11) are
  taken as Super's own changes (inferred, not checked against carddb_super_20261113.pkl).
- Fix ids: pinned to a row when the changelog/fixes_vs_ours gives `<super id>#n`, else on every row of the card. `(scan)` = only
  matched through fixes_vs_ours super_ids / our_imported_rows (not named in Super's own text).
- Refs not judged (they point at another Super card): G-CB07/045W #1 from super:17711#1 (Super id of G-CB07/045W is 17712); G-TD09/002 #2 from super:31435#2 (Super id of G-TD09/002 is 14592).
- NOT USED without snapshot = 21 kind 8, 17 kind 3 Stride-machinery, 17 kind 1 Stride-machinery (no kind 1/2/3 ability row left unjudged).
- 'Retail number' = used by a retail/donor row in `tools/vgsim/cache/carddb.pkl` (may lag the test mods). Retail numbers are
  taken to mean the same in our exe; Super-only numbers are NEEDS ENGINE unless import_super.py maps them
  (cond 376 cmp 5 -> our 1077, cond 890 -> our 1085, cond 382 -> our 1011). `CLASH` = our pool uses that number for something else (e.g. Super
  action 492 = 'remember chosen in zone 63' vs our/author's 492 order-zone action).
- The baseline is the Super row from the set's last import_super.py run (date unknown: the file mtimes 12-02 12:00 and
  11-27 21:06 are the race / keyword rewrites, not imports). A Super change made before that run is in our row or our edits.
- 'NOT USED' rows without a snapshot (mostly Super's kind 0 / Stride rows: cond 748, actions 848/950/951) can't show whether
  they changed. The cards with no judged row change changed only there (or in text/master rows): nothing to port in rows.
- Field meanings (zone words, select numbers) are not decoded here: 'what changes' lists raw values (decimal). Check each
  REAL FIX against the fix text before porting.
- Recurring Super sweeps seen (inferred link): cond 19 -> 160 on step 2 (7 ported rows + G-BT13/105 text-only: G-BT09/029, G-CB05/014, G-CHB02/012,
  G-LD03/010, G-TCB02/026, G-TD14/011, G-THD01/022; FIX21-4 names G-BT09/029); race filter 127 -> 34 (FIX20-5/6/9,
  FIX38-4) was our own race renumber, now NOISE; event 16 -> 11 (G-BT11/006, G-EB02/007, G-EB02/015); circle 11 -> 9 / 4 -> 6 / 4 -> 9; cond 7 -> 890 'unlocked N'.

## G-BT14 (`g_bt14_divine_dragon_apocrypha`): UNCHANGED 16, ALREADY OURS 7, OUR EDIT 4, REAL FIX (partial: other changed fields are ours) 4, REAL FIX 3, NOT USED 1, NEEDS ENGINE 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT14/003 | S0 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[0].conditions[0].count None->3; steps[0].conditions[0].count_compare None->1; steps[0].conditions[0].kind None->734; steps[0].conditions_count None->1; steps[0].costs[0].cost 196635->65539; steps[0].costs[0].zone 262145->262190 | FIX21-7 |
| G-BT14/003 | S1->#1 | OUR EDIT | ours differs: steps[0].effects[0].target: Super 2->14, ours 1572878; steps[1].conditions[0].zone: Super 786434->458766, ours None; steps[1].selects[0].zone: Super 131074->131086, ours None / ours already: triggers[0].event=1 / note: Super row 17522#1 by hand: their 1050 = 203 (power becomes 1) + 197 / 300 (CONT / AUTO abilities lost) + 205 (grade becomes 1) on the opponent's units until end of turn; their 1026 = 26 (one damage, damage check). The Super's VC low 2 (their late rows: the opponent's) is the game's 0xE; the opponent's damage zone is 0x7000E (their 0xc0002); exact (203 / 197 / 300 / 205 on the opponent's units + 26; forced test Dust) | FIX21-7 |
| G-BT14/008 | S0->#0 | OUR EDIT | ours differs: steps[0].effects[1].action: Super None->1283, ours None; steps[0].effects[1].amount: Super None->1, ours None; steps[0].effects[1].index: Super None->1, ours None; steps[0].effects[1].target: Super None->2490369, ours None; steps[0].effects_count: Super 1->2, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17527#0 flagged INEXACT: text only (numbers our cards never use: action 936) / Super-only numbers: action 1283 | FIX21-6 FIX28-1 FIX28-2 |
| G-BT14/008 | S1->#1 | OUR EDIT | ours differs: steps[1].conditions[0].zone: Super 1769472->7012352, ours 2031616; steps[1].selects[0].zone: Super 196622->196626, ours 196671 / ours already: steps[1].selects[0].filter=None, steps[1].selects[0].filter_value=None, steps[1].selects[0].filters=None / note: your G unit Strides (186), [CB1] you may pay: search for up to one grade 1 or lower card (filter 19 = 1), call (4), shuffle (12); 'if that unit has the ritual ability' = kind 5 on 0x1f0000 (the unit this ability called) + filter 8 = 22; 'one of your opponent's rear-guards in the same column as that unit' = zone low 0x3F (in the column of the card chosen in select 0, the other player's); retire (15) | FIX21-6 FIX28-1 FIX28-2 |
| G-BT14/008 | S2->#2 | REAL FIX | PORT: steps[0].costs[0].zone 458753->None | FIX21-6 FIX28-1 FIX28-2 |
| G-BT14/010 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[0].selects[0].number 131073->131074 [field in our hand set]; steps[1].effects[0].target 1769472->7012352 [field in our hand set] / ours differs: steps[0].effects[1].target: Super 1769472->7012352, ours None; steps[0].effects[2].action: Super 291->290, ours None; steps[0].effects[2].target: Super 1769472->7012352, ours None; steps[0].selects[0].zone: Super 262158->262168, ours 262145; steps[1].effects[0].action: Super 921->291, ours 4; steps[1].effects[0].amount: Super 2->1, ours None; steps[1].effects[1].action: Super None->921, ours 1; steps[1].effects[1].amount: Super None->-2, ours 5000; steps[1].effects[1].target: Super None->7012352, ours 2031616; steps[1].effects_count: Sup ... (full text in the .tsv) | FIX36-4 |
| G-BT14/010 | S2->#2 | OUR EDIT | ours differs: steps[0].effects[0].target: Super 196633->65561, ours 7077888; steps[0].effects[1].target: Super 196633->65561, ours 7077888 / note: [CONT](VC) GB3: 'all dominated units get +10000 / critical +1' = actions 1 / 3 on zone high 0x6C (the units you dominate, retail D-SS09/018#2's target); near: 0x6C holds the units YOU dominate (a unit your opponent dominates gets nothing; only Nubatama dominates) | FIX36-4 |
| G-BT14/011 | S0->#0 | NEEDS ENGINE | PORT: steps[0].effects[0].action 1->492; steps[0].effects[0].amount 2000->None; steps[0].effects[0].duration 1->None; steps[0].effects[1].action None->1; steps[0].effects[1].amount None->2000; steps[0].effects[1].duration None->1; steps[0].effects[1].index None->1; steps[0].effects[1].target None->1769472; steps[0].effects_count 1->2; steps[1].conditions[1].zone None->4128768 [field in our hand set]; steps[1].effects[0].target 1769472->4128768 [field in our hand set]; steps[1].effects[1].target 1769472->4128768 [field in our hand set] / ours differs: steps[1].conditions[0].zone: Super 1769472->4128768, ours 196622; steps[1].effects[1].amount: Super 3->1, ours None / ours already: steps[1].ef ... (full text in the .tsv) | FIX36-4(scan) FIX38-3 FIX41-3(scan) |
| G-BT14/011 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[2].selects[0].number 65537->65538 [field in our hand set] / ours differs: steps[2].effects[1].amount: Super 2->-2, ours None; steps[2].effects[1].target: Super 1769472->7012352, ours None; steps[2].selects[0].zone: Super 262158->262168, ours 262145 / ours already: steps[1].selects[0].number=65538 | FIX36-4(scan) |
| G-BT14/013 | S1->#1 | ALREADY OURS | ours already: steps[0].selects[0].zone=196632 |  |
| G-BT14/014 | S1->#1 | ALREADY OURS | ours already: steps[1].conditions[0].zone=None | FIX20-6 |
| G-BT14/020 | S1->#1 | ALREADY OURS | ours already: steps[1].effects[0].action=10 |  |
| G-BT14/025 | S2->#2 | ALREADY OURS | ours already: circle=9 |  |
| G-BT14/048 | S1->#1 | ALREADY OURS | ours already: triggers[0].event=107 | FIX38-4 |
| G-BT14/049 | S1->#1 | ALREADY OURS | ours already: triggers[0].event=7 | FIX20-5 |
| G-BT14/060 | S0->#0 | REAL FIX | PORT: circle 4->6 |  |
| G-BT14/077 | S0->#0 | ALREADY OURS | ours already: steps[0].selects[0].zone=262168 |  |
| G-BT14/081 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[0].effects[1].index 1->None [field in our hand set]; steps[0].effects[1].target 1769472->None [field in our hand set]; steps[0].selects[0].number 65537->None [field in our hand set]; steps[0].selects[0].zone 393230->None [field in our hand set]; steps[0].selects_count 1->None [field in our hand set]; steps[1].selects[0].filter None->10 [field in our hand set]; steps[1].selects[0].filter_value None->1 [field in our hand set]; steps[1].selects[0].filters None->1 [field in our hand set]; steps[2].effects[0].action None->4 [field in our hand set]; steps[2].effects[0].step None->2 [field in our hand set]; steps[2].effects[0].target None->1769472 [field in our hand set]; steps[2].effec ... (full text in the .tsv) |  |
| G-BT14/081 | S2->#2 | REAL FIX | PORT: steps[0].effects[0].target 3014656->7012352; triggers[0].event 70->35 |  |
| G-BT14/098 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: triggers[0].filter 18->65554 / ours differs: steps[1].effects[0].action: Super 26->11, ours 10 / ours already: triggers[0].event=119 |  |

UNCHANGED (no delta to judge): G-BT14/010 S0, G-BT14/013 S0, G-BT14/014 S0, G-BT14/014 S2, G-BT14/020 S0, G-BT14/025 S0, G-BT14/025 S1, G-BT14/048 S0, G-BT14/049 S0, G-BT14/049 S2, G-BT14/060 S1, G-BT14/060 S2, G-BT14/077 S1, G-BT14/081 S0, G-BT14/098 S0, G-BT14/098 S2

## G-CB06 (`g_cb06_rondeau_of_chaos_and_salvation`): UNCHANGED 18, REAL FIX 8, OUR EDIT 5, ALREADY OURS 4, REAL FIX (partial: other changed fields are ours) 3, NEEDS ENGINE 2, NOT USED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CB06/001 | S1->#1 | REAL FIX | PORT: steps 4->3; steps[0].effects[0].target 1769472->65638; steps[0].selects[0].number -65535->None; steps[0].selects[0].zone 65638->None; steps[0].selects_count 1->None; steps[1].effects[0].action 249->1; steps[1].effects[0].amount 1->5000; steps[1].effects[0].amount2 5000->None; steps[1].effects[0].target 2162688->65537; steps[1].effects[1].action None->249; steps[1].effects[1].amount None->1; steps[1].effects[1].amount2 None->5000; steps[1].effects[1].duration None->1; steps[1].effects[1].index None->1; steps[1].effects[1].step None->1; steps[1].effects[1].target None->2162688; steps[1].effects_count 1->2; steps[2].conditions[0].count None->5; steps[2].conditions[0].count_compare None->1 ... (full text in the .tsv) |  |
| G-CB06/002 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[0].effects[0].amount2 None->2 [field in our hand set]; steps[0].effects[1].index 1->None [field in our hand set]; steps[0].effects_count 2->1 [field in our hand set] / ours differs: steps[0].effects[0].amount: Super 1->2, ours None; steps[0].effects[1].action: Super 911->None, ours 4; steps[0].effects[1].target: Super 2490382->None, ours 1769472 / ours already: steps[0].effects[1].amount=None | FIX38-7(scan) FIX52-1 |
| G-CB06/005 | S1->#1 | OUR EDIT | ours differs: steps[0].effects[0].target: Super 196610->196622, ours 1769472 / note: Super row 16973#1: heart with Star-vader (their 733 -> kind 5 on the heart 0x360006, part 217); cost SB1 + a face-down G card named as this unit (filter 1 = 24897) face up; their 1057 = your OPPONENT chooses (zone 0x30018 = the opponent's rear-guards, the opponent chooses; chooser 1) one rear-guard per face-up card of your G zone (number 954) and those are locked (242) | FIX38-6 |
| G-CB06/007 | S0->#0 | REAL FIX | PORT: triggers[1].join None->2 / ours already: steps[0].selects[0].zone=196632 |  |
| G-CB06/007 | S1->#1 | NEEDS ENGINE | PORT: steps[0].conditions[0].filter None->9 [field in our hand set]; steps[0].conditions[0].filter_value None->1409286144 [field in our hand set]; steps[0].conditions[0].filters None->1 [field in our hand set]; steps[0].conditions[0].zone None->196622 [field in our hand set]; steps[0].effects[0].target 3014656->1769472; steps[0].selects[0].filter None->9; steps[0].selects[0].filter_value None->1409286144; steps[0].selects[0].filters None->1; steps[0].selects[0].number None->65537; steps[0].selects[0].zone None->196622; steps[0].selects_count None->1 / ours differs: steps[0].conditions[0].kind: Super 382->5, ours None; steps[0].conditions_count: Super 2->1, ours None / ours already: steps[0]. ... (full text in the .tsv) |  |
| G-CB06/008 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[2].selects[0].chooser None->1 [field in our hand set] / ours differs: steps[2].selects[0].number: Super 131074->131073, ours 65537; steps[2].selects[0].zone: Super 393230->393240, ours 65537 |  |
| G-CB06/009 | S0->#0 | REAL FIX | PORT: circle 2->None; circle_count 1->None; triggers[1].join None->2 / ours already: triggers[0].event=2, triggers[0].filter=None, triggers[0].filter_value=None, triggers[0].filters=None, triggers[0].join=2, triggers[1].event=231, triggers[1].index=1 |  |
| G-CB06/011 | S0->#0 | OUR EDIT | ours differs: steps[0].effects[0].action: Super 18->88, ours None / note: Super mod row G-CB06/011#0 (their card 16979), imported as is; remapped steps[0].conditions[0].filter_value = 454; INEXACT: the granted / scheduled row is left out (its Super row was flagged) |  |
| G-CB06/011 | S2 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[0].conditions[0].filter None->9; steps[0].conditions[0].filter_value None->33554434; steps[0].conditions[0].filters None->1; steps[0].conditions[0].kind None->5; steps[0].conditions[0].zone None->2424846; steps[0].conditions_count None->1; steps[0].selects[0].zone 196622->196632; steps[1].conditions[0].filter None->9; steps[1].conditions[0].filter_value None->33554434; steps[1].conditions[0].filters None->1; steps[1].conditions[0].kind 1333->5; steps[1].conditions[0].zone None->2424846; steps[1].conditions[1].index None->1; steps[1].conditions[1].kind None->1333; steps[1].conditions[1].step None->1; steps[1].conditions_count ... (full text in the .tsv) |  |
| G-CB06/013 | S0->#0 | OUR EDIT | ours differs: steps[0].effects[1].action: Super 18->25, ours 88 / note: Super mod row G-CB06/013#0 (their card 16981), imported as is; remapped steps[0].conditions[0].kind = 7, steps[0].conditions[0].zone = 0x470002 |  |
| G-CB06/013 | S1->#1 | REAL FIX | PORT: circle 2->None; circle_count 1->None; steps[0].conditions[0].count None->1; steps[0].conditions[0].count_compare None->1; steps[0].conditions[0].kind None->376; steps[0].conditions[0].zone None->131086; steps[0].conditions_count None->1; steps[0].effects[0].amount 1->None; triggers[0].event 8->16 / note: re-encode with our number: cond 376 (our map -> 1077) |  |
| G-CB06/014 | S2->#2 | REAL FIX | PORT: circle 11->9 |  |
| G-CB06/016 | S2->#2 | REAL FIX | PORT: circle 11->9 |  |
| G-CB06/017 | S1->#1 | ALREADY OURS | ours already: steps[0].effects[0].action=88 |  |
| G-CB06/017 | S2->#2 | REAL FIX | PORT: triggers[0].event 8->14 |  |
| G-CB06/025 | S0->#0 | OUR EDIT | ours differs: steps[0].effects[1].action: Super 18->88, ours None / note: Super mod row G-CB06/025#0 (their card 16993), imported as is; remapped steps[0].costs[0].filter_value = 406, steps[0].conditions[0].kind = 1065; INEXACT: the granted / scheduled row is left out (its Super row was flagged) |  |
| G-CB06/025 | S1->#1 | REAL FIX | PORT: steps[0].conditions[0].count None->3; steps[0].conditions[0].count_compare None->5; steps[0].conditions[0].filter 4->None; steps[0].conditions[0].filter_value 3->None; steps[0].conditions[0].filters 1->None; steps[0].conditions[0].kind 5->39; triggers[0].event 8->14 / ours already: steps[0].effects[0].duration=4 |  |
| G-CB06/026 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: triggers[0].filter 2->131074 [field in our hand set] / ours differs: triggers[0].filter2: Super 131074->2, ours None / ours already: steps[0].selects[0].zone=196632 |  |
| G-CB06/027 | S0->#0 | ALREADY OURS | ours already: steps[0].conditions[0].zone=131073 |  |
| G-CB06/029 | S0->#0 | ALREADY OURS | ours already: steps[0].conditions[0].zone=131073 |  |
| G-CB06/035 | S0->#0 | NEEDS ENGINE | PORT: steps[0].effects[0].target 3014656->1769472; steps[0].selects[0].filter None->9; steps[0].selects[0].filter_value None->1409286144; steps[0].selects[0].filters None->1; steps[0].selects[0].number None->65537; steps[0].selects[0].zone None->196622; steps[0].selects_count None->1 / note: Super numbers not in retail rows (inferred): filter9 0x54000000 |  |
| G-CB06/038 | S1->#1 | OUR EDIT | ours differs: steps[1].effects[0].target: Super 2162688->2293760, ours 1769472 / note: g-engine-3 Delete row (G-CB06/038#1), Super row 17006#1; exact (vgsim probe) |  |
| G-CB06/039 | S1->#1 | ALREADY OURS | ours already: steps[2].selects[0].zone=196632 |  |

UNCHANGED (no delta to judge): G-CB06/001 S0, G-CB06/002 S0, G-CB06/005 S0, G-CB06/005 S2, G-CB06/008 S0, G-CB06/009 S1, G-CB06/009 S2, G-CB06/011 S1, G-CB06/014 S0, G-CB06/014 S1, G-CB06/016 S0, G-CB06/016 S1, G-CB06/017 S0, G-CB06/026 S0, G-CB06/027 S1, G-CB06/029 S1, G-CB06/038 S0, G-CB06/039 S0

## G-EB03 (`g_eb03_the_galaxy_star_gate`): UNCHANGED 13, NEEDS ENGINE 4, REAL FIX 3, OUR EDIT 2, ALREADY OURS 2, NOT USED 1, REAL FIX (partial: other changed fields are ours) 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-EB03/001 | S0 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[0].costs[0].zone 262231->262190 |  |
| G-EB03/001 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: steps[0].effects[2].action 88->None [field in our hand set]; steps[0].effects[2].duration 1->None [field in our hand set]; steps[0].effects[2].index 2->None; steps[0].effects[2].target 2162688->None [field in our hand set]; steps[0].effects_count 3->2 [field in our hand set] / ours differs: steps[0].effects[2].amount: Super 2->None, ours 3 | FIX41-3 |
| G-EB03/007 | S0->#0 | OUR EDIT | ours differs: circle: Super 9->6, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17434#0 flagged INEXACT: text only (filter 9 value 0x2040002 is not a card id (a Super-only meaning: G sentinels' 0x2000002)) |  |
| G-EB03/009 | S1->#1 | NEEDS ENGINE | PORT: steps[1].effects[0].action 241->1273; steps[1].selects[0].number 65561->65537; steps[1].selects[0].place 1->None / note: Super numbers not in retail rows (inferred): action 1273 | FIX38-7(scan) |
| G-EB03/010 | S1->#1 | NEEDS ENGINE | PORT: steps[0].effects[0].action 241->911; steps[0].effects[0].amount None->1; steps[0].effects[0].amount2 None->2; steps[0].effects[0].target 1769472->2490382; steps[0].selects[0].chooser 1->None; steps[0].selects[0].number 65561->None; steps[0].selects[0].place 1->None; steps[0].selects[0].zone 262158->None; steps[0].selects_count 1->None / note: Super numbers not in retail rows (inferred): action 911 | FIX38-7(scan) |
| G-EB03/017 | S2->#2 | REAL FIX | PORT: circle 4->9 |  |
| G-EB03/020 | S1->#1 | ALREADY OURS | ours already: steps[0].selects[0].zone=196632 |  |
| G-EB03/024 | S2->#2 | OUR EDIT | ours differs: circle: Super 6->22, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17451#2 flagged INEXACT: text only (numbers our cards never use: action 1306) | FIX44-7 |
| G-EB03/037 | S1->#1 | ALREADY OURS | ours already: steps[0].selects[0].zone=196632 |  |
| G-EB03/038 | S0->#0 | NEEDS ENGINE | PORT: steps[1].effects[0].action 241->1273; steps[1].selects[0].number 65561->65537; steps[1].selects[0].place 1->None / note: Super numbers not in retail rows (inferred): action 1273 | FIX38-7(scan) |
| G-EB03/039 | S0->#0 | REAL FIX | PORT: steps[0].selects[0].zone 196622->196632 |  |
| G-EB03/039 | S1->#1 | NEEDS ENGINE | PORT: steps[0].effects[0].action 241->911; steps[0].effects[0].amount None->1; steps[0].effects[0].amount2 None->3; steps[0].effects[0].target 1769472->2490382; steps[0].selects[0].chooser 257->None; steps[0].selects[0].number 65561->None; steps[0].selects[0].place 1->None; steps[0].selects[0].zone 262158->None; steps[0].selects_count 1->None / note: Super numbers not in retail rows (inferred): action 911 | FIX38-7(scan) |
| G-EB03/041 | S0->#0 | REAL FIX | PORT: triggers[1].event 242->231 |  |

UNCHANGED (no delta to judge): G-EB03/001 S2, G-EB03/007 S1, G-EB03/009 S0, G-EB03/010 S0, G-EB03/017 S0, G-EB03/017 S1, G-EB03/017 S3, G-EB03/020 S0, G-EB03/024 S0, G-EB03/024 S1, G-EB03/037 S0, G-EB03/038 S1, G-EB03/041 S1

## G-CB07 (`g_cb07_divas_festa`): UNCHANGED 17, ALREADY OURS 3, OUR EDIT 3, NOT USED 2, REAL FIX (partial: other changed fields are ours) 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CB07/002 | S2->#2 | ALREADY OURS | ours already: triggers[0].event=11 |  |
| G-CB07/013 | S2 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[1].selects[0].number 65537->65538 |  |
| G-CB07/014 | S1->#1 | REAL FIX (partial: other changed fields are ours) | PORT: triggers[1].join None->2 / ours differs: steps[1].effects[1].target: Super 1769472->7012352, ours 2031616 / ours already: steps[1].selects[0].number=65538 |  |
| G-CB07/016 | S1->#1 | ALREADY OURS | ours already: steps[1].selects[0].number=65538 |  |
| G-CB07/019 | S2->#2 | OUR EDIT | ours differs: circle: Super 4->9, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17683#2 flagged INEXACT: text only (numbers our cards never use: action 819) |  |
| G-CB07/035 | S0->#0 | ALREADY OURS | ours already: steps[1].selects[0].number=131074 |  |
| G-CB07/045B | S1->#1 | OUR EDIT | ours differs: steps[2].effects[0].action: Super 26->11, ours None / note: Super row 17711#1, their timing 765 = retail event 30 (an attack this unit boosted hits a vanguard). 'Choose a Duo rear-guard, you may return it to hand. If you do' = a 'you may pay' cost (flags 0x10000): return one Duo rear-guard (407) to hand (cost 0x1A); look at seven (9); up to seven of them with the same name as a card paid for this cost (zone low 0x28, exe case 40) revealed into the hand (11); shuffle (12); near: the return is a cost, not an effect (a 'when returned by an effect' ability would not hear it); the seven cards are looked at, not revealed |  |
| G-CB07/045W | S1 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[2].effects[0].action 26->11 |  |
| G-CB07/046 | S1->#1 | OUR EDIT | ours differs: triggers[0].event: Super 269->303, ours 104 / note: Super row 17713#1: their event 269 (this UNIT's drive check, wrong for a rear-guard) -> retail 104 your drive check reveals a card, trigger filter 22 = 3 (grade 3) kept; up to one Raindear card (478) of your drop zone to hand (10) / Super-only numbers: event 303 |  |

UNCHANGED (no delta to judge): G-CB07/002 S0, G-CB07/002 S1, G-CB07/002 S3, G-CB07/013 S0, G-CB07/013 S1, G-CB07/014 S0, G-CB07/014 S2, G-CB07/014 S3, G-CB07/014 S4, G-CB07/016 S0, G-CB07/019 S0, G-CB07/019 S1, G-CB07/035 S1, G-CB07/045B S0, G-CB07/045W S0, G-CB07/046 S0, G-CB07/046 S2

## G-EB02 (`g_eb02_the_awakening_zoo`): UNCHANGED 11, REAL FIX 4, ALREADY OURS 3, OUR EDIT 3, NOT USED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-EB02/001 | S0 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[0].costs[0].zone 262231->262190 |  |
| G-EB02/001 | S1->#1 | ALREADY OURS | ours already: steps[1].effects[1].target=7012352, steps[1].effects[2].action=88, steps[1].effects[2].target=7012352, steps[1].selects[0].number=65538 |  |
| G-EB02/001 | S2->#2 | OUR EDIT | ours differs: steps[0].effects[1].action: Super 1303->1336, ours 203 / note: hidden, granted by #1: [CONT](RC) cannot be chosen (14) and its power becomes 99999 (203 ChangeBasePower; their 1303) / Super-only numbers: action 1336 |  |
| G-EB02/006 | S0->#0 | OUR EDIT | ours differs: triggers[1].join: Super None->2, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17175#0 flagged INEXACT: text only (numbers our cards never use: action 1310) |  |
| G-EB02/006 | S1->#1 | OUR EDIT | ours differs: steps[0].selects[0].zone: Super 458766->458776, ours 458754 / note: [AUTO](VC) GB1 (keyword 15) [SB1] at the beginning of your ride phase (event 9), you may pay. Step 0 'your opponent chooses a face up card in his or her damage zone, turns it face down': chooser 1 = the opponent chooses from THEIR side, so the zone is 0x70002 (damage zone, face up; the Super's filter 9 0x28000003 on 0x7000e), 142 turns it over. Step 1 'you Counter-Charge 1': the retail shape, select a face-down damage card (0x70003) + action 6 (their 128); exact |  |
| G-EB02/007 | S2->#2 | REAL FIX | PORT: triggers[0].event 16->11 |  |
| G-EB02/015 | S1->#1 | REAL FIX | PORT: triggers[0].event 16->11 |  |
| G-EB02/050 | S1->#1 | ALREADY OURS | ours already: steps[0].effects[0].action=363 |  |
| G-EB02/058 | S1->#1 | ALREADY OURS | ours already: steps[0].effects[1].action=88 |  |
| G-EB02/058 | S2->#2 | REAL FIX | PORT: flags 65536->None |  |
| G-EB02/070 | S0->#0 | REAL FIX | PORT: circle 4->6 |  |

UNCHANGED (no delta to judge): G-EB02/001 S3, G-EB02/007 S0, G-EB02/007 S1, G-EB02/007 S3, G-EB02/015 S0, G-EB02/015 S2, G-EB02/050 S0, G-EB02/050 S2, G-EB02/050 S3, G-EB02/058 S0, G-EB02/070 S1

## pr06 (`pr06_vintage_promos`): UNCHANGED 10, REAL FIX 4, ALREADY OURS 2, OUR EDIT 2, NOT USED 1, NEEDS ENGINE 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| MB/028 | S0->#0 | REAL FIX | PORT: steps[1].conditions[0].kind 7->890; steps[1].conditions[0].zone 1769472->None / note: re-encode with our number: cond 890 (our map -> 1085) |  |
| MB/069 | S0->#0 | ALREADY OURS | ours already: steps[2].effects[0].action=88 |  |
| MB/074 | S0->#0 | REAL FIX | PORT: steps[0].selects[0].zone 262158->262168 |  |
| MB/079 | S0->#0 | REAL FIX | PORT: steps[0].selects[0].zone 196624->196616 |  |
| MB/083 | S0->#0 | REAL FIX | PORT: active_extra None->5; active_kind None->2; active_value None->1; keyword 15->23 |  |
| PR/0354 | S1 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[1].effects[0].target 1769472->2490369; steps[1].selects[0].chooser 256->None; steps[1].selects[0].number 131073->None; steps[1].selects[0].step 1->None; steps[1].selects[0].zone 2686977->None; steps[1].selects_count 1->None |  |
| PR/0576 | S0->#0 | OUR EDIT | ours differs: active_kind: Super None->1, ours None; active_value: Super None->3, ours None; keyword: Super 23->22, ours None; steps: Super 1->2, ours None; steps[0].conditions[0].filter: Super 4->22, ours None; steps[0].selects[0].filter: Super 4->22, ours None; steps[1].effects[0].action: Super None->41, ours None; steps[1].effects[0].step: Super None->1, ours None; steps[1].effects[0].target: Super None->1769472, ours None; steps[1].effects_count: Super None->1, ours None; steps[1].selects[0].chooser: Super None->256, ours None; steps[1].selects[0].filter: Super None->9, ours None; steps[1].selects[0].filter_value: Super None->687865856, ours None; steps[1].selects[0].filters: Super None- ... (full text in the .tsv) | FIX28-3 |
| PR/0583 | S0->#0 | ALREADY OURS | ours already: steps[0].effects[1].action=88 |  |
| PR/0685 | S1->#1 | OUR EDIT | ours differs: steps[1].effects[1].action: Super 18->88, ours None; steps[1].effects[1].target: Super 1769472->7012352, ours None; steps[1].selects[0].number: Super 196609->196610, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17424#1 flagged INEXACT: text only (numbers our cards never use: action 1318) | FIX11-2 |
| PR/0691 | S0->#0 | NEEDS ENGINE | PORT: circle None->131073; circle_count None->2; steps[1].effects[0].action 10->11; steps[1].selects[0].filter None->9; steps[1].selects[0].filter_value None->654311445; steps[1].selects[0].filters None->1; triggers[0].event 2->1; triggers[0].join 1->2; triggers[1].event None->2; triggers[1].index None->1; triggers[1].join None->2 / note: Super numbers not in retail rows (inferred): filter9 0x27000015 | FIX36-4(scan) |

UNCHANGED (no delta to judge): MB/069 S1, PR/0354 S0, PR/0354 S2, PR/0354 S3, PR/0576 S1, PR/0583 S1, PR/0685 S0, PR/0685 S2, PR/0685 S3, PR/0691 S1

## G-FC01 (`g_fc01_g_fighters_collection_2015`): NOT USED 23, UNCHANGED 9, ALREADY OURS 2, REAL FIX 1, OUR EDIT 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-FC01/004 | S1->#1 | REAL FIX | PORT: flags None->1 | FIX33-3 |
| G-FC01/008 | S1->#1 | ALREADY OURS | ours already: steps[1].conditions[0].kind=133 |  |
| G-FC01/008 | S2->#2 | ALREADY OURS | ours already: steps[1].conditions[0].kind=61 |  |
| G-FC01/027 | S3->#1 | OUR EDIT | ours differs: steps[2].conditions[0].kind: Super 227->110, ours 1084 / note: Super row 5397#3 (attack hits: look 3, one to the damage zone face up (137), shuffle; then, if one was put, a face-up damage card grade <= 2 called +2000): their 227 -> 1084 (this ability's put-into-damage); exact (G test engine condition 1084) |  |

NOT USED (no delta to judge): G-FC01/004 S0, G-FC01/008 S0, G-FC01/027 S0, G-FC01/027 S1, G-FC01/027 S2, G-FC01/032 S0, G-FC01/032 S1, G-FC01/032 S2, G-FC01/033 S0, G-FC01/033 S1, G-FC01/033 S2, G-FC01/039 S0, G-FC01/039 S1, G-FC01/039 S2, G-FC01/041 S0, G-FC01/041 S1, G-FC01/041 S2, G-FC01/046 S0, G-FC01/046 S1, G-FC01/046 S2, G-FC01/047 S0, G-FC01/047 S1, G-FC01/047 S2

UNCHANGED (no delta to judge): G-FC01/004 S2, G-FC01/032 S3, G-FC01/033 S3, G-FC01/033 S4, G-FC01/039 S3, G-FC01/041 S3, G-FC01/046 S3, G-FC01/047 S3, G-FC01/047 S4

## G-BT01 (`g_bt01`): NOT USED 9, UNCHANGED 3

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|

NOT USED (no delta to judge): G-BT01/025 S0, G-BT01/025 S1, G-BT01/025 S2, G-BT01/030 S0, G-BT01/030 S1, G-BT01/030 S2, G-BT01/035 S0, G-BT01/035 S1, G-BT01/035 S2

UNCHANGED (no delta to judge): G-BT01/025 S3, G-BT01/030 S3, G-BT01/035 S3

## G-BT02 (`g_bt02_soaring_ascent_of_gale_and_blossom`): NOT USED 3, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|

NOT USED (no delta to judge): G-BT02/023 S0, G-BT02/023 S1, G-BT02/023 S2

UNCHANGED (no delta to judge): G-BT02/023 S3

## G-BT03 (`g_bt03_sovereign_star_dragon`): NOT USED 10, UNCHANGED 4, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT03/002 | S1->#1 | REAL FIX | PORT: steps[2].conditions[0].kind 7->890; steps[2].conditions[0].zone 1769472->None / note: re-encode with our number: cond 890 (our map -> 1085) |  |

NOT USED (no delta to judge): G-BT03/002 S0, G-BT03/026 S0, G-BT03/026 S1, G-BT03/026 S2, G-BT03/032 S0, G-BT03/032 S1, G-BT03/032 S2, G-BT03/039 S0, G-BT03/039 S1, G-BT03/039 S2

UNCHANGED (no delta to judge): G-BT03/026 S3, G-BT03/032 S3, G-BT03/032 S4, G-BT03/039 S3

## G-BT04 (`g_bt04_soul_strike_against_the_supreme`): UNCHANGED 7, ALREADY OURS 2, NOT USED 1, OUR EDIT 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT04/010 | S1->#1 | ALREADY OURS | ours already: steps[0].effects[0].action=363 |  |
| G-BT04/032 | S1 | NOT USED | Super changed it but no ability of ours comes from it; delta: steps[1].effects[0].target 1769472->2490369; steps[1].selects[0].chooser 256->None; steps[1].selects[0].number 131073->None; steps[1].selects[0].step 1->None; steps[1].selects[0].zone 2686977->None; steps[1].selects_count 1->None |  |
| G-BT04/035 | S1->#1 | ALREADY OURS | ours already: steps[0].effects[0].action=363 |  |
| G-BT04/082 | S0->#0 | OUR EDIT | ours differs: steps[2].conditions[0].kind: Super 227->51, ours 61 / note: Super mod row G-BT04/082#0 (their card 6062), imported as is. 2026-11-18 g_grants.py: their condition 227 -> the printed count |  |

UNCHANGED (no delta to judge): G-BT04/010 S0, G-BT04/010 S2, G-BT04/032 S0, G-BT04/032 S2, G-BT04/032 S3, G-BT04/035 S0, G-BT04/035 S2

## G-BT05 (`g_bt05_moonlit_dragonfang`): UNCHANGED 1, NEEDS ENGINE 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT05/001 | S1->#1 | NEEDS ENGINE | PORT: steps 2->3; steps[1].effects[0].target 1769473->65537; steps[1].effects[0].target_filter None->9; steps[1].effects[0].target_filter_value None->687865856; steps[1].effects[0].target_filters None->1; steps[1].effects[1].target 1769486->196622; steps[1].effects[1].target_filter None->9; steps[1].effects[1].target_filter_value None->687865856; steps[1].effects[1].target_filters None->1; steps[1].effects[2].action 3->None; steps[1].effects[2].amount 1->None; steps[1].effects[2].cond_count 3->None; steps[1].effects[2].cond_kind 65543->None; steps[1].effects[2].cond_zone 1769472->None; steps[1].effects[2].duration 2->None; steps[1].effects[2].index 2->None; steps[1].effects[2].step 1->None;  ... (full text in the .tsv) | FIX23-1 |
| G-BT05/017 | S0->#0 | REAL FIX | PORT: steps 1->2; steps[0].effects[1].action 1->None; steps[0].effects[1].amount 4000->None; steps[0].effects[1].duration 2->None; steps[0].effects[1].index 1->None; steps[0].effects[1].target 2818048->None; steps[0].effects_count 2->1; steps[1].conditions[0].count None->1; steps[1].conditions[0].count_compare None->1; steps[1].conditions[0].kind None->890; steps[1].conditions[0].step None->1; steps[1].conditions_count None->1; steps[1].effects[0].action None->1; steps[1].effects[0].amount None->4000; steps[1].effects[0].duration None->2; steps[1].effects[0].step None->1; steps[1].effects[0].target None->2818048; steps[1].effects_count None->1 / note: re-encode with our number: cond 890 (our ... (full text in the .tsv) |  |

UNCHANGED (no delta to judge): G-BT05/001 S0

## G-BT06 (`g_bt06_transcension_of_blade_and_blossom`): ALREADY OURS 1, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT06/103 | S0->#0 | ALREADY OURS | ours already: steps[0].effects[0].action=363 |  |

UNCHANGED (no delta to judge): G-BT06/103 S1

## G-BT07 (`g_bt07_glorious_bravery_of_radiant_sword`): UNCHANGED 1, REAL FIX 1, OUR EDIT 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT07/022 | S1->#1 | REAL FIX | PORT: steps[1].conditions[0].kind 227->51 |  |
| G-BT07/050 | S0->#0 | OUR EDIT | ours differs: steps[3].conditions[0].kind: Super 227->110, ours 1084 / note: Super row 31193#0 (placed on GC, Celestial VG: choose your VC card, up to one same-name card from the deck into damage face up (137), shuffle; if you did (1084 >= 1): heal one damage card); exact (test engine condition 1084; shortcut: a damage check in the same resolution counts too) |  |

UNCHANGED (no delta to judge): G-BT07/022 S0

## G-BT08 (`g_bt08_absolute_judgment`): UNCHANGED 3, REAL FIX 2

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT08/006 | S1->#1 | REAL FIX | PORT: steps[2].conditions[0].kind 7->890 [field in our hand set] / ours differs: steps[2].conditions[0].zone: Super 1769472->None, ours 4653058 / ours already: steps[3].conditions[0].kind (our map 1085), steps[3].conditions[0].zone (zeroed by our map) / note: re-encode with our number: cond 890 (our map -> 1085) |  |
| G-BT08/016 | S1->#1 | REAL FIX | PORT: steps[1].conditions[0].kind 7->890; steps[1].conditions[0].zone 1769472->None / note: re-encode with our number: cond 890 (our map -> 1085) |  |

UNCHANGED (no delta to judge): G-BT08/006 S0, G-BT08/006 S2, G-BT08/016 S0

## G-BT09 (`g_bt09_divine_dragon_caper`): REAL FIX 1, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT09/029 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 | FIX21-4 |

UNCHANGED (no delta to judge): G-BT09/029 S1

## G-BT11 (`g_bt11_demonic_advent`): UNCHANGED 5, REAL FIX 1, NEEDS ENGINE 1, ALREADY OURS 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT11/006 | S3->#3 | REAL FIX | PORT: triggers[0].event 16->11 |  |
| G-BT11/008 | S1->#1 | NEEDS ENGINE | PORT: steps[2].effects[1].target 196622->196633; steps[2].effects[1].target_filter2 None->9; steps[2].effects[1].target_filter2_value None->1778384896; steps[2].effects[1].target_filters 1->2 / ours differs: steps[2].effects[1].target_filter: Super 9->65545, ours 913 / note: Super numbers not in retail rows (inferred): filter9 0x6a000000 | FIX36-4(scan) |
| G-BT11/014 | S0->#0 | ALREADY OURS | ours already: steps[1].effects[0].action=10 |  |

UNCHANGED (no delta to judge): G-BT11/006 S0, G-BT11/006 S1, G-BT11/006 S2, G-BT11/006 S4, G-BT11/008 S0

## G-BT12 (`g_bt12_dragon_kings_awakening`): UNCHANGED 5, ALREADY OURS 2, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT12/003 | S1->#1 | REAL FIX | PORT: steps 3->5; steps[2].effects[0].action 41->None; steps[2].effects[0].step 2->None; steps[2].effects[0].target 1769472->None; steps[2].effects_count 1->None; steps[3].effects[0].action None->39; steps[3].effects[0].step None->3; steps[3].effects[0].target None->1769472; steps[3].effects_count None->1; steps[3].selects[0].number None->5; steps[3].selects[0].step None->3; steps[3].selects[0].zone None->1769472; steps[3].selects_count None->1; steps[4].effects[0].action None->41; steps[4].effects[0].step None->4; steps[4].effects[0].target None->1769472; steps[4].effects_count None->1; steps[4].selects[0].number None->5; steps[4].selects[0].step None->4; steps[4].selects[0].zone None->1703 ... (full text in the .tsv) |  |
| G-BT12/007 | S1->#1 | ALREADY OURS | ours already: steps[0].conditions[0].count_compare (zeroed by our map), steps[0].conditions[0].kind (our map 1077) / Super-only numbers: cond 376 (our map -> 1077) | FIX53-1 |
| G-BT12/077 | S1->#1 | ALREADY OURS | ours already: steps[0].conditions[0].count_compare (zeroed by our map), steps[0].conditions[0].kind (our map 1077) / Super-only numbers: cond 376 (our map -> 1077) | FIX53-2 |

UNCHANGED (no delta to judge): G-BT12/003 S0, G-BT12/003 S2, G-BT12/007 S0, G-BT12/007 S2, G-BT12/077 S0

## G-BT13 (`g_bt13_ultimate_stride`): UNCHANGED 8, ALREADY OURS 2, OUR EDIT 2, NEEDS ENGINE 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-BT13/009 | S2->#2 | ALREADY OURS | ours already: steps[0].conditions[0].count=None, steps[0].conditions[0].count_compare=None, steps[0].conditions[0].kind=None, steps[0].conditions_count=None |  |
| G-BT13/016 | S0->#0 | NEEDS ENGINE | PORT: triggers[0].filters 2->1; triggers[0].join 1->2; triggers[1].event None->186; triggers[1].filter None->9; triggers[1].filter_value None->536871683; triggers[1].filters None->1; triggers[1].index None->1; triggers[1].join None->2 / ours differs: triggers[0].filter: Super 131081->9, ours 2 / ours already: triggers[0].filter2=None, triggers[0].filter2_value=None / note: Super numbers not in retail rows (inferred): filter9 0x20000303 | FIX20-9 |
| G-BT13/047 | S2->#2 | OUR EDIT | ours differs: circle: Super 6->22, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17089#2 flagged INEXACT: text only (numbers our cards never use: action 1306) | FIX44-7(scan) |
| G-BT13/087 | S0->#0 | REAL FIX | PORT: steps[0].selects[0].zone 327767->327726 |  |
| G-BT13/105 | S0->#0 | OUR EDIT | ours differs: steps[2].conditions[0].kind: Super 19->160, ours None / note: our row is not Super's (D-BT05/039#1): text only: Super row 17147#0 flagged INEXACT: text only (action 905 amount 8388610 / 3: no mapping) |  |
| G-BT13/106 | S1->#1 | ALREADY OURS | ours already: steps[0].selects[0].zone=196632 |  |

UNCHANGED (no delta to judge): G-BT13/009 S0, G-BT13/009 S1, G-BT13/016 S1, G-BT13/047 S0, G-BT13/047 S1, G-BT13/087 S1, G-BT13/105 S1, G-BT13/106 S0

## G-CB01 (`g_cb01_academy_of_divas`): NOT USED 3, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|

NOT USED (no delta to judge): G-CB01/013 S0, G-CB01/013 S1, G-CB01/013 S2

UNCHANGED (no delta to judge): G-CB01/013 S3

## G-CB03 (`g_cb03_blessing_of_divas`): REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CB03/023 | S0->#0 | REAL FIX | PORT: steps[1].conditions[0].kind 227->116 |  |

## G-CB04 (`g_cb04_gear_of_fate`): UNCHANGED 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CB04/007 | S1->#1 | REAL FIX | PORT: steps[0].selects[0].zone 65560->196632 |  |

UNCHANGED (no delta to judge): G-CB04/007 S0

## G-CB05 (`g_cb05_prismatic_divas`): REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CB05/014 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |

## G-CHB02 (`g_chb02_we_are_trinity_dragon`): UNCHANGED 2, REAL FIX 1, ALREADY OURS 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-CHB02/012 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |
| G-CHB02/016 | S1->#1 | ALREADY OURS | ours already: steps[0].selects[0].zone=6225944 |  |

UNCHANGED (no delta to judge): G-CHB02/012 S1, G-CHB02/016 S0

## G-FC03 (`g_fc03_g_fighters_collection_2016`): UNCHANGED 3, REAL FIX 2, ALREADY OURS 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-FC03/018 | S1->#1 | ALREADY OURS | ours already: steps[0].conditions[0].zone=2162688 | FIX52-7(scan) |
| G-FC03/030 | S1->#1 | REAL FIX | PORT: steps[1].conditions[0].kind 227->235 |  |
| G-FC03/042 | S1->#1 | REAL FIX | PORT: steps[0].selects[0].number 131089->131101 / ours already: steps[1].conditions[0].kind=61 |  |

UNCHANGED (no delta to judge): G-FC03/018 S0, G-FC03/030 S0, G-FC03/042 S0

## G-LD01 (`g_ld01_the_dark_ren_suzugamori`): NOT USED 1, UNCHANGED 1, ALREADY OURS 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-LD01/001 | S2->#2 | ALREADY OURS | ours already: steps[1].conditions[0].kind=163 |  |

NOT USED (no delta to judge): G-LD01/001 S0

UNCHANGED (no delta to judge): G-LD01/001 S1

## G-LD03 (`g_ld03_the_blaster_aichi_sendou`): REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-LD03/010 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |

## G-TCB02 (`g_tcb02_the_genius_strategy`): REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-TCB02/026 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |

## G-TD04 (`g_td04_blue_cavalry_of_the_divine_marine_spirits`): NOT USED 3, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|

NOT USED (no delta to judge): G-TD04/001 S0, G-TD04/001 S1, G-TD04/001 S2

UNCHANGED (no delta to judge): G-TD04/001 S3

## G-TD05 (`g_td05_fateful_star_messiah`): NOT USED 3, UNCHANGED 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-TD05/010 | S0->#0 | REAL FIX | PORT: steps[1].conditions[0].kind 7->890; steps[1].conditions[0].zone 1769472->None / note: re-encode with our number: cond 890 (our map -> 1085) |  |

NOT USED (no delta to judge): G-TD05/001 S0, G-TD05/001 S1, G-TD05/001 S2

UNCHANGED (no delta to judge): G-TD05/001 S3

## G-TD09 (`g_td09_true_zodiac_time_beasts`): UNCHANGED 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-TD09/002 | S1->#1 | REAL FIX | PORT: steps[0].conditions[0].kind None->382 [field in our hand set]; steps[0].conditions_count None->1 [field in our hand set] / ours already: triggers[0].filter=7, triggers[0].filter2=None, triggers[0].filter2_value=None, triggers[0].filters=1, triggers[0].join=2, triggers[1].event=186, triggers[1].filter=7, triggers[1].filter_value=127, triggers[1].filters=1, triggers[1].index=1, triggers[1].join=2, triggers[1].scope=1 / note: re-encode with our number: cond 382 (our map -> 1011) | FIX20-9 |

UNCHANGED (no delta to judge): G-TD09/002 S0

## G-TD14 (`g_td14_debut_of_the_divas`): REAL FIX 1, UNCHANGED 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-TD14/011 | S0->#0 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |

UNCHANGED (no delta to judge): G-TD14/011 S1

## G-TD15 (`g_td15_messiah_dragon_of_rebirth`): ALREADY OURS 2, UNCHANGED 2, NEEDS ENGINE 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-TD15/003 | S0->#0 | ALREADY OURS | ours already: steps[0].selects[0].number=65538 |  |
| G-TD15/005 | S0->#0 | NEEDS ENGINE | PORT: steps[0].conditions[0].filter None->9; steps[0].conditions[0].filter_value None->1409286144; steps[0].conditions[0].filters None->1; steps[0].conditions[0].kind None->5; steps[0].conditions[0].zone None->196633; steps[0].conditions_count None->1; steps[0].effects[0].target 3014656->1769472; steps[0].selects[0].filter None->9; steps[0].selects[0].filter_value None->1409286144; steps[0].selects[0].filters None->1; steps[0].selects[0].number None->65537; steps[0].selects[0].zone None->196633; steps[0].selects_count None->1 / note: Super numbers not in retail rows (inferred): filter9 0x54000000 |  |
| G-TD15/013 | S0->#0 | ALREADY OURS | ours already: steps[0].selects[1].zone=196632 |  |

UNCHANGED (no delta to judge): G-TD15/003 S1, G-TD15/005 S1

## G-THD01 (`g_thd01_touken_ranbu_hanamaru`): UNCHANGED 1, REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| G-THD01/022 | S1->#1 | REAL FIX | PORT: steps[2].conditions[0].kind 19->160 |  |

UNCHANGED (no delta to judge): G-THD01/022 S0

## pr (`pr_vintage_promos`): REAL FIX 1

| code | row (Super -> ours) | verdict | what changes | Super fix |
|---|---|---|---|---|
| PR/0302 | S0->#0 | REAL FIX | PORT: steps[1].conditions[0].kind 7->890; steps[1].conditions[0].zone 1769472->None / note: re-encode with our number: cond 890 (our map -> 1085) |  |

## Super fix ids named above (their changelog, first words)

- FIX11-2: Alter Ego Neo Messiah & Superior-Call Destination Prompts: Alter Ego Neo Messiah now properly prompts for a rear-guard circle and calls up to one card from your
- FIX20-5: Pulsar, Merry Block Dragon (G-BT14/049): fixed its [AUTO](RC) power-gain skill to trigger mid-battle when it boosts (instead of at end of battle), and preserved
- FIX20-6: Chronojet Dragon Z (G-BT14/014): fixed its [AUTO](VC) Stride skill for human players so returning a rear-guard to deck properly tracks that card's last-known gr
- FIX20-9: Chronojet Dragon G (G-TD09/002, PR/0687 & PR/0820-0824) & Flash Fang Liberator, Garmore Excel (G-BT13/016 & S10): fixed their on-Stride [AUTO](VC) skills so Str
- FIX21-4: Belial Owl (G-BT10/011), Abyssal Owl (G-BT09/029, G-BT09/S14 & PR/0644), & Difarbau (G-BT13/051): fixed event-condition checks across pending [AUTO] activation 
- FIX21-6: Dragfall, Luard (G-BT14/008, G-BT14/S03 & PR/0735) & Dragabyss, Luard (G-BT14/007 & G-BT14/S02): fixed post-call Ritual keyword detection (including units with 
- FIX21-7: Missing Ritual Header Sweep: restored missing Ritual keyword headers and icons on Dragprincipal, Morfessa (G-BT14/003 & G-BT14/S01), Knight of Disruption, Caber
- FIX23-1: Genesis Dragon, Excelics Messiah (G-BT05/001): fixed unlocking cards via [AUTO](VC)[GB2] so units unlocked by Excelics Messiah are properly tracked across same-
- FIX28-1: Fixed Ritual X abilities (empty-parameter keyword 22 headers) failing to activate in native CheckKeyword (0x140319371), enabling Dragfall, Luard (G-BT14/008, G-
- FIX28-2: Fixed Dragfall, Luard (G-BT14/008, G-BT14/S03 #0) missing op 1283 CB(1)-per-drop-grade-1 Stride cost reduction, compacted reduced 0-CB cost rows so 0-CB Stride 
- FIX28-3: Fixed Dragwizard, Uscias (PR/0576 #0) [ACT](RC)[1/Turn] Ritual 3 header (keyword 22 param 3), drop-zone Grade 1 filter, and optional bottom-decking of the chose
- FIX33-3: Fixed Supreme Heavenly Emperor Dragon, Dragonic Overlord the Ace (G-FC01/004, PR/0371 #1/#2) and sibling multi-row physical-card costs (Chronofang Tiger PR/0718
- FIX36-4(scan): ?
- FIX36-4: Fixed Evil-eye Vidya Emperor, Shiranui Rinne (G-BT14/010 & S05 17529/17627) failing to perform its 2nd Dominate attack from a back-row (RC) (0x14014FB24 zeroed 
- FIX38-3: Blazing Demon Stealth Dragon, Shiranui Zanki (G-BT14/011, S06 17530/17628 #0): remembered the Step 0 chosen rear-guard into zone 63 (op 492) across the step bou
- FIX38-4: Pulsar, Metal Party Dragon (G-BT14/048 17567 #1): fixed trigger timing (21 -> 107) so [CB1 & Bind this unit face up] activates at the end of the battle that Met
- FIX38-6: Death Star-vader, Glueball Dragon (G-CB06/005, S03 16973/17020 #1): rewrote p12r_choices_1057 (w2_p12_req.inc.c) so the opponent chooses unlocked rear-guards vi
- FIX38-7(scan): ?
- FIX41-3: Zeroth Dragon of Inferno, Drachma (G-BT13/001 17043, G-BT14/SR02 17636 #1), Dominate Queue Check-Timing Priority (0x1400D4E6A), Zeroth Dragon of Zenith Peak, Ul
- FIX41-3(scan): ?
- FIX44-7: Meteokaiser, Dogantitan (G-EB03/024 17451 & D-PV01/088 24030 #2), Blue Wave Armor General, Galfilia (17089, 24039, 32270 #2), Saar Blauglanz (17482 #0), & Spira
- FIX44-7(scan): ?
- FIX52-1: Locked-Card Zone-Departure Lock Ring VFX & Flag Cleanup (w2_p9_gifts.inc.c, w2_p12_lockput.inc.c): fixed Death Star-vader, Chaos Breaker Deluge (G-CB06/002 1696
- FIX52-7(scan): ?
- FIX53-1: Eradicator, Dragonic Descendant Sigma (G-BT12/007 16809#1, G-BT12/S05 16912#1) (FX53ERR): replaced native DZ turn-data cond 250 (0x1402e7351 TurnDataQuery key=1
- FIX53-2: Tracking Eradicator, Dokukakuji (G-BT12/077 16878#1) (FX53ERR): replaced the same erroneous cond 250 with cond 376 cmp 5 on timing 129, fixing Dokukakuji#1 fail
