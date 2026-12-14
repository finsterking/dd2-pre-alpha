# G era: text-only / missing-part effects vs the Super mod (2026-12-07)

User 2026-12-07: "build the cards that have missing text only effects using super code for G era, make a list of them first
and if super has them". List made by `tools/g_text_only_list.py` (ship-gate rules = mod_pipeline/text_only_gate.gap_kinds:
TODO + text only, plus INEXACT rows whose label says a granted / part row is missing ("text row", "no row", "no piece")).
Full table: output/g_text_only_20261207/text_only.tsv (per ability: Super card matched by name + code, the numbers its row
uses, park reason). Families: output/g_text_only_20261207/families.tsv.

**Result: 113 abilities on 110 cards. Super has a row for every one (Gyze matched to their G-BT14/001B 17520).**
None drops in as is: each Super row uses a Super engine number ours lacks (that is why they were left text only).
93 are already parked in notes/sets/g_parked_abilities.json ("waiting engine piece"); 20 are "part missing" rows (not parked,
they run with a labelled gap).

Super numbers below that are ALREADY mapped by the importers (import_super.py): cond 699 (GB -> header keyword), 733 (heart ->
0x360006), 802 / 808 (some sub-forms), action 912 (-> 918), 905 (some forms). So "C699 / C733 / C808 only" rows are a
mapping job (round 0), the rest needs one engine piece per family (gc1.c, DD2_G_TEST, vgsim mirror, our own numbers).

| rows | Super numbers our pool never uses | abilities |
|---|---|---|
| 18 | (none new: by hand / mapping) | G-BT10/049#0, G-BT12/104#0, G-BT12/010#1, G-BT12/010#2, G-BT12/046#1, G-BT12/S08#1, G-BT12/S08#2, G-BT12/005#1, G-BT12/S03#1, G-BT13/105#0, G-CB05/009#4, G-CB05/S09#4, G-CB06/026#0, G-CB07/043#2, G-EB03/007#0, G-EB03/065#1, G-EB03/S03#0, G-FC04/021#3 |
| 4 | C699 | G-BT13/071#1, G-BT13/074#1, G-EB03/002#2, G-FC04/008#1 |
| 3 | C699 + C808 | G-BT11/002#1, G-FC04/046#1, G-FC04/028#1 |
| 3 | C733 + C808 | G-BT12/009#3, G-BT12/S07#3, G-BT13/028#1 |
| 3 | C733 | G-BT12/020#1, G-BT12/S12#1, G-EB02/011#1 |
| 3 | A938 | G-BT12/023#1, G-BT12/014#0, G-BT12/S10#0 |
| 3 | A935 | G-CHB03/035#3, G-CHB03/037#3, G-TD15/008#0 |
| 3 | K990 | G-EB03/009#0, G-EB03/070#0, G-EB03/S05#0 |
| 2 | C802 | G-BT10/069#1, G-EB03/040#0 |
| 2 | A936 | G-BT12/066#0, G-BT13/066#1 |
| 2 | A1336 | G-BT13/013#1, G-BT13/S09#1 |
| 2 | A1306 | G-BT13/047#2, G-EB03/024#2 |
| 2 | A1328 | G-BT13/001#1, G-BT14/SR02#1 |
| 2 | A1003 + A1027 | G-BT14/012#1, G-BT14/S07#1 |
| 2 | A1035 + C699 + C804 | G-BT14/024#1, G-BT14/S12#1 |
| 2 | C808 | G-BT14/071#1, G-EB03/060#0 |
| 2 | A936 + A1283 | G-BT14/008#0, G-BT14/S03#0 |
| 2 | A998 | G-BT14/002#1, G-BT14/SR01#1 |
| 2 | A924 + C699 | G-CB05/002#2, G-CB05/S02#2 |
| 2 | A950 + C733 | G-CB05/007#1, G-CB05/S07#1 |
| 2 | A818 | G-CB05/S52B#0, G-CB05/S52W#0 |
| 2 | A912 + A1047 | G-CB07/004#1, G-CB07/S03#1 |
| 2 | A1054 | G-CB07/006#1, G-CB07/S05#1 |
| 2 | A1036 + C699 | G-CB07/009#1, G-CB07/S08#1 |
| 2 | A1053 | G-CB07/015#0, G-CB07/S11#0 |
| 2 | A833 | G-CHB02/009#3, G-CHB02/S06#3 |
| 2 | A1310 | G-EB02/006#0, G-EB02/S02#0 |
| 2 | A936 + C699 | G-EB02/020#1, G-EB02/S11#1 |
| 1 | A988 + C699 | G-BT11/104#0 |
| 1 | A982 | G-BT11/018#1 |
| 1 | A985 + C369 + C699 | G-BT11/037#0 |
| 1 | A924 | G-BT12/018#2 |
| 1 | C1341 | G-BT13/057#0 |
| 1 | C805 | G-BT13/059#1 |
| 1 | A1059 + C699 | G-BT13/110#0 |
| 1 | C699 + C1061 | G-BT13/065#0 |
| 1 | C699 + C802 + C1338 | G-BT13/039#2 |
| 1 | A989 | G-BT14/001#1 |
| 1 | A1066 | G-BT14/001#2 |
| 1 | A912 + C804 + C808 | G-BT14/043#1 |
| 1 | A1052 + K1033 | G-BT14/005#1 |
| 1 | A1028 | G-BT14/019#2 |
| 1 | A1030 + C699 | G-BT14/065#1 |
| 1 | A1051 | G-BT14/004#1 |
| 1 | A912 + C699 | G-BT14/053#0 |
| 1 | C1333 | G-CB06/011#2 |
| 1 | A1039 + C369 | G-CB07/013#1 |
| 1 | A819 | G-CB07/019#2 |
| 1 | A1055 + A1056 + C699 | G-CB07/039#0 |
| 1 | A1024 + C699 | G-CB07/050#0 |
| 1 | A464 | G-CHB02/035#1 |
| 1 | A435 | G-CHB02/018#3 |
| 1 | A435 + C699 | G-CHB02/037#0 |
| 1 | A1313 + C699 | G-EB02/044#0 |
| 1 | A833 + A1309 | G-EB03/035#0 |
| 1 | A1314 + C699 | G-EB03/071#1 |
| 1 | A1306 + C699 | G-EB03/055#0 |
| 1 | A912 + A938 + C699 | G-FC04/003#1 |
| 1 | A688 + C699 | G-FC04/018#1 |
| 1 | A985 + C699 | G-FC04/017#1 |
| 1 | C699 + C891 | G-TD15/003#1 |

## Built so far
- Round 0 / 1 (2026-12-07): G-BT13/071 Ysaar #1 + 074 Naim #1 = Super 17113#1 / 17116#1 with name part **534 Blademaster**
  (ブレードマスター, sets/g_era_parts.json + g_bt13 new_name_parts.json; English "Dragonic Blademaster" holds it, no accidental
  hits). GB2 / GB1 -> keyword 16 / 15. vintage_g_bt13 **0.1.15** in output/test_mods. Unparked. Test:
  tools/vgsim/tests/test_g_text_only_super_20261207.py (red before, green after). Not seen in game.

- Round 2 (2026-12-07, mapping-only rows, retail numbers): **G-EB03/060 Daicrusher #0** (their 808 on the SC result -> kind 5 on
  0x350000 = soul-charged cards, retail D-BT05/041, + part 127), **G-EB03/007 + S03 Grandgallop #0** (their VC+G zone filter
  0x2040002 -> two kind 6 checks: grade 4 Gallop 421 on 0x20001 / face up on 0x470002; action 189), **G-CB06/026 Spiral Arm #0**
  (no "not clan" filter: shield +10000 to 0x10001 and -10000 to clan 15, INEXACT shortcut: guardians on GC unchecked).
  vintage_g_eb03 **0.1.10**, vintage_g_cb06 **0.1.14** in output/test_mods. Same test file (5 tests green). Unparked.
  Kept parked: **G-BT14/071 Daylight Angel #1** - the exe's put-into-soul result list holds COST puts too (retail Coral
  DZ-LBT01/002 #1 reads its cost that way) and its cost is itself (a Regalia), so a 0x58 check would always draw.
  Left for engine rounds (mapping rows that turned out to need a piece): 802 sub 9 "retired by your card with X" (G-BT10/069,
  G-EB03/040), 905 per-count / lowest-grade forms (G-BT12 x7, G-BT13/105, G-EB03/002, 065, G-FC04/021, 046, G-BT10/049),
  EV499 sub-events (G-BT12/104 17, G-BT12/046 18, G-CB07/043 0, G-FC04/008 24), 808 G guardian forms (G-FC04/028, 046,
  G-BT11/002), Big Sword Angel 912 hand compare, granted text rows (G-BT12/018 924, G-CB05/002 924, G-CB05/009 filter 9).
  Count now: 107 abilities on 104 cards.

## Plan for the rest (one family per round, this session only: gc1.c has one writer)
1. Mapping-only rows (no new Super number): the 18 "(none new)" + C699 / C733 / C808-only rows, one by one (Victor 905 form,
   FC04/008 EV499 sub-event 24, G-BT12 905 per-count rows ...).
2. Engine families, biggest first: A938 count store (3), A935 cannot be locked / put into soul (3, extend gc1.c 961), K990 (3),
   A936 alternative Stride cost (4 with A1283), then the 2-row families (1306, 1328, 1336, 998, 1003+1027, 1035, 1047, 1053,
   1054, 1036, 1310, 833 grade +1, 924 back-row attack ...), then the singles. Read Super FIX57-64 first for 936 / 1033+1052 /
   Gyze (fixed there); engine_dll/decompiled is FIX56.
3. Stay parked: G-EB03/015 + S09 Magna Daibird (Super's own row retires the vanguard).

## Gyze + Zeroth Dragons + Luard (user 2026-12-07: "what about having gyze and all the zeroth dragons working, the chronojet z
## bind to stride and luard's ritual x"; then "Yes, swap them" = Neon Gyze 26400 becomes the deck card, Gyze 26401 its back face)
Base design: notes/sets/g_gaps_plan_20261129.md section 1 (pieces G1-G5, T1, R1). State today:
- Working already: Megiddo, Dust, Zoa (all prints). Stark "near" (stands at end of battle instead of never resting).
- Chronojet Z #0 bind-to-Stride: built on P2 1972 (user bug 12-04, fixed in vt111 = 1.8.45-T); nothing to do unless it fails in game.
- Text only: Drachma (Super 1328), Ultima (998 + 1040), Luard (936 + 1283), Gyze #1 / #2 (placeholders), Neon Gyze rows.

Pieces and what Super does (decompile FIX56, F:\DD2 Super Mod Data\engine_dll\decompiled\all_functions.c):
- **L1 number 972** (Luard Ritual X) = max(0, 4 - grade 1 cards in your drop); cost word (972 << 16) | 1 on hidden row #2
  (cost_req_amount resolves the count, dzbt11_e2.c number 148 precedent). P2 1972 offers row #2. STAGED (gc1.c + vgsim dyn_count
  done in vgsim; engine / spec / add-on after the pack's install).
- **T1 trigger statuses** (Ultima "your trigger effects choose all of your units", Neon Gyze "power increase becomes bind a
  Zeroth Dragon"): Super = per-player turn flag (their action 998 -> DAT_226794204[player] = turn), and a detour of the exe's
  status-list append **0x1401121b0** (push rbx; sub rsp,0x2e0 ...; their hk_additional_application, ours: not hooked) that,
  for a status with cause +0x18 == 3 (trigger) and kind +0x1C 1 (power) / 2 (critical), appends a copy to every other unit of
  that player (their FUN_22608c910: walks the player's positions, memcpy 0x2b8, card ptr at +8, append). Stand trigger: their
  action-update hook stands every unit (hk_action_update). Ours: own action number + the same append detour; Neon Gyze = drop
  the power status (+0x1C == 1, cause 3) and fire an own event for the bind row.
- **R1 forced ride** (Drachma 1328): not read yet.
- **G1-G5** (Neon Gyze ridden -> G zone face down; bound Zeroth can't move; Gyze Ultimate Stride gate = VG grade 3 + five
  different Zeroth in bind; flip in place 26400 -> 26401 via the author's vgr_flip; Gyze CONT: no ride / call but Zeroth,
  no return to G zone, immune but self + guardians (Super FIX63 p12g_gyze_trigger_guard), RGs cannot be attacked): see the
  plan; Gyze #2 (1 damage per Zeroth on RC at turn start) is data (five steps, retail 26).
- Swap: FLIP_PAIRS {26400 front, 26401 back}; Neon Gyze code G-BT14/001 copies 4 main deck; Gyze G-BT14B/001 copies 0 deck_limit
  0; saved decks / CPU recipes / shop decks with 26401 checked and reported to the user before shipping.
Order: Luard (staged) -> T1 + Ultima -> R1 Drachma -> swap + G1-G5 (+ T1 Neon Gyze) -> Stark.

### LANDED 2026-12-07 11:15-11:30 (after the pack's 'install done')
Engine (engine_g_test gc1.c / vgdd2_engine.c / bt12_e1.c; patches in the session scratchpad mine/*.patch) + add-on piece entry:
action 1974 -> status 625 (no lock / no soul), number 972 (Ritual X), action 1975 (T1: trigger power / critical copied to all units
by a detour of the status-list append 0x1401121b0). vgsim: all three done + tests (test_g_text_only_super_20261207.py).
Specs (stage_round3.py): G-CHB03/035, 037 #1 / #3; G-TD15/008 #0; G-EB03/009, S05, 070 #0 (cost 990 rebuilt); G-EB02/020 #1 and
G-BT12/066 #0 (P2 1972); G-BT14/008, S03 #0 + #2 (Luard); G-BT14/002, SR01 #1 (Ultima, Good End Dragger shape + 1975);
G-BT13/001, G-BT14/SR02 #1 (Drachma from retail numbers: 49 on 0xE000E, opponent picks 3 / discards 2 / rides 1 with 132; INEXACT).

### Gyze build spec (after the staged round)
The author's vgr_flip.c does the face change: the FRONT id (26400 Neon Gyze) carries every row of both faces, gated by his
conditions 1555 (shows the back face) / 1556 (front); his action 975 flips a front face ON A CIRCLE to the back id in place and
fires 1005 / 1007; a back face put anywhere but a circle is turned back into its front (zone_insert). Rows on 26400:
| # | row | needs |
|---|---|---|
| 0 | AUTO event 5 (ridden upon), cond 1556: put this card from the soul into your G zone FACE DOWN | **G1** (move soul -> G zone face down; GB / 954 skip face down) |
| 1 | CONT circle 23? no: G zone FACE DOWN (circle 22): trigger power increase -> "bind up to one Zeroth from your G zone face up" | **T1b** = 1975's append detour, other mode: drop the cause-3 kind-1 status of that player + fire own event; hidden AUTO row on it = select race 37 in 0x470001 up to 1, bind (49) |
| 2 | CONT G zone: your bound Zeroth Dragons cannot move | **G2** zone_insert veto by card race 37 + owner while a 26400 is in that player's G zone |
| 3 | kind-8 Ultimate Stride from the G zone: cost discard 1 with your vanguard's name (0x4002E, as the dragons); gate VG grade 3 + five Zeroth (race 37) in your bind zone | **G3** GU_ULTIMATE gate for this card (shortcut: count, not distinct names, unless a distinct-name count is added) |
| 4 | AUTO placed on VC, cond 1556: remove your other cards on circles / soul / G zone (164), heart included | **G4** heart unlink + remove (as the exe's Unstride), so Gyze stays a 30000 vanguard |
| 5 | same AUTO step 2: 975 on this unit (-> 26401, fires 1005) | author's 975 (exists) |
| 6 | AUTO event 1005, cond 1555: call five race-37 cards from your bind zone to separate RC (Super 17520#0 select 0x90001 filter 7 = 37, number 0x50002, action 4) | data |
| 7 | CONT VC, cond 1555: 77 / 371 (no ride), 389 (no call but this card's ability), 159 on your rear-guards (cannot be attacked) | data |
| 8 | CONT VC, cond 1555: units do not return to the G zone (no Unstride for this player) + cannot be affected by anything but this card / your guardians | **G5** (+ Super FIX63 p12g_gyze_trigger_guard for the trigger part) |
| 9 | AUTO VC, cond 1555, start of your turn: 1 damage per Zeroth on your RC (five steps "N+ race-37 RGs -> 26") | data |
Data swap: 26400 -> sets/g_bt14/cards (code G-BT14/001, copies 4, grade 0 main deck); 26401 -> flip_faces (code G-BT14B/001, copies
0, deck_limit 0, its text rows for the card view); FLIP_PAIRS (make_addon_engine.py:684) -> (26400, 26401). Saved decks on I: with
26401 in the G deck: check (read only) and tell the user before shipping (keep-user-edits).
vgsim: flip model (975 / 1005 / 1555 / 1556, back -> front on leaving a circle) is not in vgsim yet: mirror with G1-G5.

Landed: engine_g_test gc1.c / vgdd2_engine.c / bt12_e1.c (1974 / 625, 972, 1975; compile-only check with the G test flags OK,
cl /c -> H:\claude\cc_check_vgdd2.obj; the standalone link is still broken by the 12-05 dzbt11_e4.c merge that calls
dzbt13_e5_perx without dzbt13_e5.c in the folder - not ours to fix here); tools/addon/addon_gpieces.py piece "g-text-only"
(Tristen profile: 1974 NULL + 1975 note in eff_hook, 1974 -> 625, number range 965-972); specs per stage_round3.py + G-EB02/S11 #1;
15 keys unparked. Sets rebuilt: g_chb03 0.1.10, g_td15 0.1.6, g_eb03 0.1.11, g_eb02 0.1.15, g_bt12 0.1.14, g_bt14 0.1.16,
g_bt13 0.1.17. The engine self tests (1974 / 972 / 1975) run on the next add-on engine build (not built here).
Fix after the first build: our sets' super_rows.json hold an OLDER Super row for Ultima 17521#1 (their 1040 in step 2, step 1 calls
from select 0), so field edits written against the FIX64 pool landed wrong; Ultima #1 now sets every step itself -> g_bt14 0.1.17.
Lesson: write "set" fields against the built row (or sets/<set>/_data/super_rows.json), not carddb_super.pkl.
Tests: test_g_text_only_super_20261207 20 / 20 OK (bt01, bt13, eb03, cb06, chb03, td15, eb02, bt12, bt14 overlays).
Other suites on the rebuilt sets: test_g_gaps_bt13 / extra4 / genginee_ultimate OK. test_g_gaps_bt14 EventRows 055 Millius x2 FAIL
with or without the 1974 guard (Game.no_move patched off): G-BT14/055 + 014 specs were changed 2026-12-06 13:59 by the card-fixer
(Touken B1 / B4: Brave filter moved) and first BUILT now in 0.1.16 / 0.1.17 - the tests or that change need the card-fixer's look.
test_g_gaps_p2_rows test_bt14_014 errors on the pool (no grade 3 Zodiac Time Beast unit unless a Gear Chronicle set is loaded).

### Gyze swap LANDED 2026-12-07 (~11:40-12:30)
- Saved decks (read only, 382 decks in 11 save slots + 3 libraries): none holds 26401; one deck "kanker" (save slot 0 deck 39, library
  entry 185) holds 26400 Neon Gyze - after the swap that is the real deck card, so the deck becomes legal.
- Data: sets/g_bt14/cards/cray_elemental/G-BT14_001_neon_gyze.json = 26400 G-BT14/001 copies 4 (9 rows: #0-#3 Neon Gyze's
  paragraphs, #4 T1b bind row, #5 remove + 975 flip, #6-#8 Gyze's rows, cond 1555 / 1556 as the author's Mira); flip_faces/
  G-BT14B_001_dragon_deity_of_destruction_gyze.json = 26401 copies 0 deck_limit 0 (text rows). Old files (untracked by git) kept in
  output/backups/gyze_swap_20261207. make_addon_engine.FLIP_PAIRS = ((26400, 26401, ...),). vintage_g_bt14 0.1.18.
- Also fixed: Ultima 002 / SR01 and Dust 003 / SR04 #0 had the PLAIN Stride row (no Ultimate gate, grade-sum cost) - now the
  Zeroth Ultimate Stride row (gate 3+ face-up G zone, discard 1 with the vanguard's name), also in g_bt14 hand_encodings.py.
- Engine (engine_g_test, compile-only checked): gunits.c gu_gyze_ready (condition 1096 marker on the Stride row: vanguard grade 3 +
  five different Zeroth names in the bind zone, by-id table gu_zeroth_name) + install_gu_gyze (0x140119440 detour answers "G unit"
  for 26400 only at stride_act_update's two sites, ret 0x1400f560c / 0x1400f5775); gc1.c: Gyze's Unstride act killed in state 0
  (card 26401), T1b in the status-list append detour (trigger cause 3 kind 1 status dropped while a 26400 is in that player's G zone,
  event 1976 once per granting card); vgdd2_engine.c 1976 -> subj_this_card; add-on piece g-text-only gets the 1976 dispatch hunk.
- vgsim: engine.FLIP_PAIRS / flip() / revert in _move / 1555 1556 / 975 / gyze_ready / _stride_kind_ok / Gyze stays / T1b + 1976 /
  1946 from the soul; markers GYZE_MARK / T1B_MARK. Tests: GyzeFlow 7 (in test_g_text_only_super_20261207, 29 / 29 OK).
- NOT built (INEXACT, in the rows' labels): G2 bound Zeroth can still move (#2 parked); G4 the heart stays under Gyze; calls not
  restricted; immunity = "cannot be chosen" only; the damage row fires at the beginning of the MAIN phase (58).
- Exe points only the game can answer (user test after the next add-on engine build): 1946 on a SOUL card (RemoveCard from soul),
  event 186 for Neon Gyze's Stride, 975 on a striding card on VC, five G units called to RC (Super needed G rear-guard hooks for
  locks / end phase / retire), the Neon Gyze bind row hearing 1976 from the face-down G zone (circle 22).
- vt125 first self test (pack session, 12:00): 2 FAILED, nothing installed. (1) my detour on 0x140119440's entry broke the author's
  monstrike.c ms_layout_ok (kind_b byte check) = MS E1 off; now a mid hook at stride_act_update 0x1400f55f8 (15 bytes) passes Neon
  Gyze's own kind at the state-0 call only, 0x140119440 untouched; Neon Gyze's flip row #5 moved 186 -> 117 (state 3 still asks the
  real kind: no 186 / 300 for Neon Gyze). (2) old gc1 P1 check "972 is not ours" -> 973. g_bt14 0.1.19. vgsim test for the whole chain
  (Stride -> remove -> flip -> five Zeroth called) added: 30 / 30 OK. Lesson: before hooking an exe function, grep the AUTHOR's
  source for its address in byte checks too (not only hook() calls).
- vt125 rebuilt 0 failed (sha1 4671F0AE...); the 1.8.50-T pack stopped at scan_old_numbers --wide on 26400's 975 / 1005 (author's
  DZ-BT13 VGR blocks). They are deliberate calls into HIS vgr_flip.c (975 flip, 1005 rebirth, conditions 1555 / 1556), as his
  D-VGR01/005 Mira: asked the pack session for a reviewed exception for card 26400 only (actions 975, events 1005, conds 1555 / 1556).
- 2026-12-07 user in game (1.8.50-T, vt125), corrected: #0 WORKS (ridden -> Neon Gyze goes to the G zone); #1 the trigger [Power]
  replacement does NOT happen (no bind prompt / power still given). Investigating (vgdd2_engine.log).
- 2026-12-07 user game, final read (vgdd2_engine.log I:\Dear Days 2 Author, 14:18): the trigger [Power] IS dropped (T1b works), but
  the whole G zone turned face up, so nothing after it worked. Causes: (1) row #5 on event 117 ("your vanguard is placed in the ride
  phase") also ran on every normal RIDE over Neon Gyze ("granted choice ... 26400 #5" at each ride); its 164 on 0x470001 does not
  remove G units - they come back to the G zone face up (INFERRED from the report); (2) row #0's 1957 used target filter 9, which an
  effect target never matches (the only target_filter 9 in the whole pool; filter 1 = 76 rows), so Neon stayed face up and its
  circle-22 bind row never heard 1976. Fixed: #5 gated by "your vanguard is Neon Gyze" (kind 5 on 0x20001, filter 1 = 26400); #0 ->
  target filter 1. g_bt14 0.1.20. vgsim now fails like the game: effect target filter 9 / 14 match nothing, 164 on a G unit in the
  G zone only turns it face up, and a VC-circle "rode upon" (5 / 330) row on the ridden card hears the event. 32 / 32 OK + the
  usual suites unchanged. Pack session asked for a g_bt14-only update on I: (engine vt125 unchanged).

## Gear Chronicle reports (user 2026-12-07, 1.8.50-T) - staged in scratchpad stage_gear.py, apply after "install done"
- G-TD09/001 Metapulsar, Huang-long: the AUTO paragraph had NO row and no English text (card view "NO DATA"; the JP text had it
  as #2, the EN reminder sat in #2). Fix: #2 = super:14591#1 (+174 remember for the call option), the EN reminder joins #1. A scan of
  every G spec for JP {AUTO}/{ACT}/{CONT} missing in the EN text found only this card.
- G-BT12/009 + S07 Chronodragon Gearnext: #1 had its grant cleared and #3 (the granted AUTO) was a text row -> #1 grants #3 (88), #3 =
  super:16811#3 with heart Gear Dragon = kind 5 on 0x360006 race 12, zone 0x7D (RC + hand) race 129 (ZTB), reveal 8, deck bottom 41,
  1094 type 0x24 == 3 -> stand 17 + drive -2.
- G-BT14/014 Chronojet Dragon Z: the I: log shows the 623 offer seen ("player 0 has a 623 ... card 26414, row #2") and a Stride of
  22829 paying 1 card; no log tells whether the choice layout was written (P2 logs only misses). Asked the user: was there a "select
  the cost" prompt, a grade 3 Zodiac Time Beast in the drop, Chronojet Z on the VC.
- G-BT14/005 Chronovisor Heritage #1: never built (text only, parked: needs the extra-turn piece + "skip ride phase" + "Stride this
  card at the beginning of the main phase" + the cost "turn four other face-up ZTB face down"). Super FIX63 did it in their DLL.
- Chronojet Dragon Z (user: "no prompt"): the engine saw the 623 but never wrote the choice layout, so the hidden row's ability
  OBJECT failed one of gc1_p2_offer's checks (index vs card +0x9C, card_ability_at(.., 0) NULL, vtable, steps, cost count; the fight
  start instantiates rows 0-8 per card, so the exact check is unknown). Fix in engine_g_test gc1.c (compile-checked): on any of those,
  read the row from the fight's ability table (FightAbilityMgr 0x1400abd40, rows +0x75838 / count +0x7582C, id +0 / index +4) and
  return row - 0x48 (object offsets line up), logging "P2 alt Stride cost: card N row #k: <why> -> taken from the fight's ability
  table" (12 lines) so the next game shows which check failed. Self test "P2 table row: card 26414 row #2 found by id + index"; vgsim
  marker P2_TABLE_MARK (no offer on engines without it). Needs an engine rebuild (vt126). Also fixed test_g_gaps_p2_rows
  test_bt14_014: it searched race 34 (the Super's ZTB); now the race the row asks (127 in test mods, 129 on I:) - 10 / 10 OK.

## Session local_4e459603 (2026-12-07 14:50-17:00): Gear fixes, Heritage, user bugs The Purge / High Flame / Neon Gyze
Handed to the pack session for vt126 + 1.8.51-T. Checked by the tools; not seen in game.
- **Gear**: stage_gear.py fixed (Huang-long = super_rows key 14591#2, #1 is the Stride row; ZTB race 127) + Huang-long "choices" for
  its option select (hand / call). g_td09 0.1.6, g_bt12 0.1.17 (the gate session had built 0.1.5 / 0.1.16 from restored specs).
- **G-BT13/003 The Purge #2** (user: wrong drive at GB3): drive -3 + 918 stat 23; the engine's 918-in-a-CONT took stats 1-3 only
  (status_of_effect + gc1_per_zone_perx) -> drive 0. Engine now takes 23; vgsim gated (PZ_DRIVE_MARK). g_bt13 unchanged for it.
- **G-BT13/073 High Flame #1** (user: free Stride did nothing) + siblings **G-BT09/037 Dudley Jetter #0**, **G-CHB01/040 Tatiana #0**:
  action 312 -> player status 168 kept the Super's name filter; the exe asks 168 with card NULL (0x140112a30(.., 0xA8, NULL, 1) at
  0x1402df2ea cost count -> 0x63 / 0x140322d75 use-up / 0x1401465f3 UI) so a filtered status never matches. Filter cleared = retail
  D-SS10/001 #0's effect; INEXACT: any G unit's next Stride is free. g_bt13 0.1.18, g_bt09 0.1.27, g_chb01 0.1.15. Left:
  **G-EB03/019 Gaoield #1** (CONT, filter = its own name: clearing would free every G unit) -> exact engine piece (pass the G unit
  to the 168 checks) is a follow-up. vgsim free_stride ignores filtered statuses.
- **G-BT14/005 Chronovisor Heritage #1** (user "Yes, build Heritage") + hidden #2: action 1977 = extraturn.c push + the queued node's
  flags byte 1 (+0x29 -> game +0x33F1 SkipRidePhase, read at 0x1400d8ecc: phase 4 after the draw; INFERRED: nothing else writes it
  in between) + note (player, card, turn = TURN_NO + queued before + 1); condition 1097 = that card on that turn. Row #1: circle 23,
  1955; s0 >= 4 face-up race 127 not named Heritage (filter 3) + 'you may' 0x10020 (retail DZ-SS03/002 shape); s1 (option 0) choose
  4 -> 1957; s2 (option 0 + 4 chosen) -> 1977 on 0x230000. Hidden #2: circle 23, event 58 (event_core_walk walks the G zone), 1097,
  1968 on 0x230000 (INFERRED: 0x23 resolves to this card in the G zone, as 1946 rows use it). Unparked. g_bt14 0.1.21.
  INEXACT: cost paid as an effect; other face-up Heritage copies cannot be chosen. vgsim: interp 1977 / 1097, engine
  skip_ride_turns, G zone hears 58 (shortcut: 58 / 941 / 311 only).
- **Neon Gyze T1b** (user, 0.1.20 on vt125: stand trigger, no power, nothing bound, no "replaces" log line): trigger statuses have no
  granting card (+0 NULL), the 1976 key started NULL -> never fired, power still dropped. gc1.c now keys a NULL giver on the card in
  that player's trigger zone (ePosition 13), no card -> fire every time. vgsim T1B_KEY_MARK (without it: no bind, like vt125).
- Tests: test_g_text_only_super_20261207 45 + 1 OK (PurgeDrive918, HighFlameFreeStride, HeritageFlow, GearChronicleUserBugs,
  GyzeFlow.test_vt125_drops_the_power_but_binds_nothing); red first (7 failures on the old rows). Other reds unchanged with my vgsim
  changes off: zeroth REMOVE_GZONE x2 (the "164 only turns G units face up" change = the Zeroth "remove your G zone" likely does
  nothing in game either: needs a look), bt14 Millius x2, bt12 Pulsar (ZODIAC_RACE 34 stale), eb02 Chaverite / Cymric, cb07 Tirua,
  fc02 Ciao, interp Coverage.
- Gate session (local_4211bf78) also flagged, NOT ours: G-FC04/036 #1, G-CB07/002 #1 + S01, G-CB07/013 #0 (cost-only), PR/0250
  Harmonics Messiah (ability missing), G-TD06/002.
- **Review checks (17:00)**: (a) Neon Gyze bind row #4 was on circle 22 = open only for the NON-turn player during a G guard
  (gunits.c gunit_first_face_down) -> never on its owner's turn. Row #4 now has no circle (stage_neon_circle.py), g_bt14 **0.1.22**;
  vgsim _zone_ok circle 22 now needs "not your turn + gguard_available" (G guardian suites still OK). (b) The Purge: the CONT status
  builder 0x1400b0df0 calls per_x_amount for every status kind (after status_of_effect) -> drive per card OK. (c) High Flame: our
  costs_payable_hook always ends in the game's own check (0x1402defd0 -> 0x63 with status 168), INFERRED to work, not seen in game.
  Pack session told GO (vt126 + 1.8.51-T) with g_bt14 0.1.22.
- Follow-ups: Zeroth Dragons' "remove your G zone" (REMOVE_GZONE 164 on G-zone G units only turns them face up per the 0.1.20
  finding -> likely does nothing in game; vgsim zeroth tests red); Gaoield G-EB03/019 #1 exact free Stride (pass the G unit to the
  four status-168 checks).

## Zeroth Dragons' "remove your G zone" - engine piece (side session of local_4e459603, 2026-12-07 17:00-17:40)
Checked by the tools; not seen in game. NOT in vt126 (its build copied gc1.c at 17:23:51, the piece landed 17:26): any engine build from engine_g_test after that carries it (gc1.c sha1 c2c866a2abde).
- Why 164 does not remove G units (RE, VGDD2.exe): FightActRemoval (vtable 0x1406f88e8, state fn 0x1400f1110) state 2
  (0x1400f0e70) makes a FightActAppendCard (vtable 0x1406dfff8) of its targets to **ePosition 15 = ePosition_OutOfGame**, flags 0x17.
  AppendCard state 2 (0x14032c570) puts each card with move_apply_flags 0x14032c120, which asks **card_valid_in_zone 0x1401181e0**
  (card, 15, 0): a kind-4 card is valid only on a circle (0x1401362e0 classes 1-3; 0x140126390 = "is a circle"), so the card goes
  to its HOME (+0x24) instead - 0x12 G zone for every G-deck card (G deck builder 0x140137760 passes r13d = 0x12 to card init
  0x140119600) - and flags bit 4 (0x1401196e0) turn it face up. That is the user's 12-07 Neon Gyze game exactly.
  Also: FightActAbilityUpdateContAbility's state fn (0x140328260, state -> 0x140327f20) sweeps every homed card with
  card_valid_in_zone(card, 0 = where it is, 1) or +0x5C bit 10 (locked, set only by FightActPutLock's flag 0x140119750) and sends
  the invalid ones home - so the fix has to answer "valid" at 15 for that pos-0 ask too.
  ePosition names (table 0x14076b7a8): 1 VC, 2-6 RC, 7 GC, 8 deck, 9 hand, 10 soul, 11 drop, 12 damage, 13 trigger, 14 bind,
  15 OutOfGame, 16 RideDeck, 17 OrderZone, 18 GenerationZone, 19 CrestZone, 21 TokenZone.
- Fix: gc1.c `install_gc1_out_of_game` (in install_gc1's DD2_GFIX block; gc1.c itself is DD2_G_TEST only): 16-byte entry detour of
  0x1401181e0; a card whose home is 0x12 is valid at 15 (pos 0 -> +0x20); everything else asks the game. No collision: the
  author's scenario.c only CALLS 0x1401181e0; dzbt11_e4.c byte-checks 0x14032c90b / 0x14032ca5a (not touched).
  Self test `self_test_gc1_out_of_game` (installed check under DD2_GFIX + 4 hook cases). Compile-only check with the G test flags:
  clean (no gc1.c warnings).
- Effect: every removal of a G unit (164, cost 33) now removes it - the Zeroth Dragons' hidden row (13 prints, rows unchanged: no
  set rebuild) and Neon Gyze #5's 164 on 0x470001 (Gyze's "remove your G zone" now really removes it).
- Add-on: ships with the gc1.c copy (Tristen profile, DD2_GFIX); addon_gpieces.PIECES documentation entry (no anchor hunk: no
  number to dispatch). Testers' profile: no DD2_GFIX -> not installed (event 1955 fires only under DD2_GFIX too, so the Zeroth row cannot fire there).
- vgsim: game_features.ZEROTH_OUT_MARK (the self-test line "164: a G unit removed from the game goes out (ePosition 15), not
  back to the G zone face up"); interp 164 keeps the face-up model without it. Tests: test_g_gaps_zeroth_20261129 6 / 6 OK (+ new
  test_remove_gzone_row_without_the_engine_piece); with the marker patched off the two old tests are red (2 failures);
  test_g_text_only_super_20261207 + test_genginee_ultimate_20261126 46 / 46 OK.
  shortcut (vgsim): without the marker only G units IN THE G ZONE are kept (the exe sends a removed G unit home from VC / RC / GC
  too); upgrade if a row removes a G unit on a circle.
- Blast radius (pool scan, tools vgsim carddb + spec grep): in the G sets only the 13 Zeroth prints + Neon Gyze carry action 164,
  none has cost 33. Retail: the 164 rows (Griphogila D-BT09/016, D-BT13/016, T01; D-PR this-card rows; D-BT13/001 markers) remove
  chosen drop-side cards / themselves / markers, and the 24 cost-33 rows on DZ-BT06 grade 4 G units remove Primordial Heartblaze
  8818 (a main-deck card, home not the G zone) - none removes a G-deck card, so the author's game is unchanged in practice.
  DLL-mode check: VGSIM_ENGINE_DLL = vt126 + the marker line appended -> zeroth suite 6 / 6 OK; plain vt126 -> exactly the 2 old
  tests red. The marker string is in the compiled obj.

## Filtered free Stride (side session of local_4e459603, 2026-12-07 ~17:20-18:00): status 168 asked with the G unit
- gc1.c `install_gc1_free_stride` (in install_gc1_cost_pieces): mid hooks on the four `xor r8d,r8d; mov edx,0xA8; mov rcx,rax;
  call 0x140112a30` sites - 0x1402df2e7 cost count (ability r12), 0x140322d72 use-up (G unit r14), 0x1401465f0 cost UI (ability
  [rdi+0xE68]), 0x14012b370 pay request (ability [r13+0x268]); G unit = 0x1400abb50(ability, 0); all four or none. Filter type 0
  answers true whatever the card (0x1400b1fea), so unfiltered rows are unchanged. Self test = vgsim FS_CARD_MARK; compiles.
- vgsim `_do_stride`: a filtered 168 matches the G unit (record_filter_pairs) only with FS_CARD_MARK; the use-up deletes every
  168 (0x140112c50). Tests: tests/test_g_free_stride_filter_20261207.py (red 6 -> 3 row tests left until the rebuild).
- Rows: staged in notes/handoffs/g_text_only_20261207/stage_free_stride_filters.py (Super pairs back: 2 Overlord / 163 Dudley /
  167 Musketeer), to run AFTER 1.8.51-T is packed; ship with the engine that has the piece (never the rows alone).
- Gaoield G-EB03/019 #1 is still dead for another reason: CONT circle 6 = hand (circle_check 0x140312ca0 case 6 = position 9),
  no retail circle covers the G zone (position 18). Needs a face-down G-zone circle; the card-id filter then works with this piece.
- Round 2 (pack gate 4, 1.8.51-T held): rows built (g_bt13 0.1.19 / g_bt09 0.1.28 / g_chb01 0.1.16). Gaoield FIXED: circle 24 =
  face down in the G zone (vgdd2_engine.c circle_hook, DD2_G_TEST; addon_gpieces hunk; self test GZ_DOWN_MARK "circle 24: a
  face-down G zone card's CONT works (G-EB03/019 Gaoield)") - the exe's cont_collect 0x140326f10 walks the fighter's whole card
  array (+0x448) and asks vf15 -> circle_check, so only the circle was missing. Row #1 circle 6 -> 24, g_eb03 0.1.12.
  text_row_gate status-filter-dead stands down when the SHIPPED source's gc1.c has FS_CARD_MARK (vt126: 4 findings, correct;
  engine_g_test: none). vgsim: G-zone holders for circle-24 CONTs (shortcut: circle-23 CONTs still not walked) and _do_stride
  reads a CONT 168 too (Tirua G-TD14/003 #1 now strides free in vgsim, as in game). test_g_free_stride_filter_20261207 19 OK.

### Night 2026-12-07: gc-grant owner review (gate 4 stopped 1.8.51-T at 17:50; clause by the Bellog session local_2a4c4fdd)
A GC row giving a row (88) to ANOTHER unit: the grant dies once the guardian leaves the GC (replay 165938 Kundalini; vgsim
grant_alive), guardians leave at the retire stage, retail never does it. Script: handoffs/g_text_only_20261207/stage_gc_grant.py.
- LIVE, baselined (text_row_gate_baseline.json): **G-FC04/029 #1 Ellise** (the given "attack does not hit -> move to RC", event 304,
  fires in the damage step while Ellise is on the GC).
- Text row + park (whole effect = the dead grant): **G-BT06/014 #2** Headstrong-battle, **G-BT10/036 #2** Tamanoi (CONT),
  **G-FC04/047 #1** Spangled, **G-FC03/047 #1** Kundalini (its +5000 is the reward for the dead drawback; was free in game).
- Grant emptied (action 0), rest kept, INEXACT + park key: **G-BT03/077 #0** Emissary Crow, **G-BT06/018 #2 + S10 #2** Hoop Master
  (the called unit stays instead of going to the soul at end of turn), **G-BT10/014 #1** Blockade Ganga, **G-FC03/034 #1** Hougen Wing.
- Rebuilt: g_bt03 0.1.10, g_bt06 0.1.14, g_bt10 0.1.18, g_fc03 0.1.23, g_fc04 0.1.9. In game nothing changes except Kundalini's free
  +5000 is gone. Real fix later = an engine piece keeping a GC guardian's grant alive after it leaves (then restore the Super rows).
- Gate 4 (18:50, gates_1_8_51 on the 1.8.51-T add-on folder, 61 test mods overlaid): gc-grant ours 1 (Ellise, baselined), 0 NEW.
  Still NEW: status-filter-dead x4 (G-BT13/073, G-BT09/037, G-CHB01/040, G-EB03/019) = the Free Stride session's restored filters
  (g_bt13 0.1.19, g_bt09 0.1.28, g_chb01 0.1.16, g_eb03 0.1.12, built 18:38-18:43; need its FS_CARD_MARK piece in vt127 + a clause
  / baseline update). Told it and the pack session.

## User bugs 2026-12-08 (after 1.8.51-T / vt127): Neon Gyze bind + Dragfall Luard Ritual X both dead
- **Neon Gyze #1 (1976)**: log "FAULT in Neon Gyze trigger power (1976) ... VCRUNTIME140.dll ... r8 b98: skipped". vt127's trigger-zone
  key made 1976 reach fire_event_src for the first time, called with src NULL -> the exe memcpys 0xB98 bytes from NULL. GUARDED kept the
  game alive but skip stayed 0 (power kept, nothing bound). Fix: engine_g_test gc1.c passes `rec` (Neon Gyze) as the source. Engine
  **vt129** (Tristen; vt127 + this line + Loretta LB4 ids), self test 0 failed, sha1 BD38B235... Self test cannot see it (stub fire).
  Testers' vt128 has the same NULL line (no Neon Gyze there yet): next testers build picks it up.
- **G-BT14/008 + S03 Dragfall Luard #0**: keyword 22 (Ritual) header with active kind 0 = gate 0x140319200 never opens -> no 623 ever
  (log: Stride with Luard on VC, no "has a 623" line). Same trap as Dragabyss 007 (hand_encodings). Fix: active_kind 1 / value 0 in both
  card JSONs; g_bt14 **0.1.23**; test_luard_rows now checks the gate (red on 0.1.22, 45/45 OK on 0.1.23). Sweep of all super_rows keyword
  22/23 headers: no other used row with kind 0. Installed via fix_card once the game is closed.
- INSTALLED on I: 2026-12-08 (game closed): fix_card G-BT14/008 + S03 (vgsim #0 now "applied", was "not read"); dinput8.dll vt127 ->
  vt129 (sha1 BD38B235...; vt127 backup output/backups/engine_vt127_20261208). Next pack: make_addon_engine Tristen = vt129 already.
- 2026-12-08 round 2 (user: "the zeroth dragons are not going to bindzone"): vt129 log showed 1976 firing + "bound by an ability of card
  26400" x5, cards back in the G zone face up = card_valid_in_zone false for a G-home card at ePosition 14 (same as 164 / 15). gc1.c
  gc1_valid_hook now also allows 14 (shortcut: a G unit bound from a circle also stays bound). Self test + vgsim GZONE_BIND_MARK
  (interp 49 sends G-zone G units home without it: red on vt129, green on vt130). Engine **vt130** (sha1 5BBEF206...) INSTALLED on I:.
- 2026-12-08 round 3 (user: "make sure this skill works", whole Gyze text): new vgsim test GyzeFlow.test_full_ultimate_stride_turns
  (real Stride offer + discard, removal, flip, five calls, main phase, end of turn, opponent's turn, next turn). Found + fixed:
  (a) vgsim _do_stride set phase main_start BEFORE the Stride resolved, so 117 (game+0x33e0 == 3) never fired on a Stride in vgsim
      (the old test placed Gyze by hand); now the phase stays stride_step until it resolves. Stride suites: only the 2 old Millius reds.
  (b) row #8 event 58 -> 9 (beginning of your ride phase = the first per-turn event the exe has): 58 hit the opponent in the main
      phase of the SAME turn Gyze strode. g_bt14 0.1.24, fix_card G-BT14/001 INSTALLED on I:.
  Gate 1096 (gunits.c) is by card id (FC_ID masked) -> unaffected by the pack's race remap. Still INEXACT: calls of non-Zeroth
  rear-guards not refused (needs 701 + a "not race 128" pair: no name part, no negated race filter; vgsim ignores 701 pairs),
  heart stays (G4), immunity = cannot be chosen only, #2 bound Zeroth can move (g_parked F6 worker's row), 186/300 not fired.
- 2026-12-08 round 4 (user "Yes, build it": only Zeroth Dragons can be called): gc1.c filter **930** = NOT race V (record pair: the game's
  type 7 negated; dispatch line in recpair_hook, engine_g_test vgdd2_engine.c + addon_gpieces "trigger filters" hunk, Tristen only;
  self test under DD2_GFIX). Gyze row #7: step 0 effect 0 = 292 CannotNormalRide (was 77 + race pair 7/128 = "cannot ride Zeroth
  Dragons", backwards, and 128 was never remapped on I: where Zeroth = 130); step 1 = cond 1555 + author's 701 (status 596) with pair
  930/128. make_tester_addon: race remap now also covers effect replace pairs and type 930 (_replace_pairs); --parity: no card outside
  G-BT14 changed (55 differ = 47 unbuilt night-worker specs + G-BT14 001/008/S03 ours + 004/012/S07/024/S12/065/071 night rows).
  vgsim: engine.rc_call_banned models 930 (RACE_NOT_MARK); GyzeFlow.test_gyze_call_and_ride_bans red on vt130, green on vt131.
  Engine **vt131** (sha1 657CCEE1...) + g_bt14 0.1.25 + fix_card G-BT14/001 INSTALLED on I: (installed spec: 701 pair 930/130, ride 292,
  damage event 9). Testers' vt128 has neither 930 nor the bind / 1976 fixes.
- 2026-12-08 round 5 (user: "it offered every other G zone unit but him"): the author's DZ-BT06/005#0 (what his installer builds I:
  from) has the Heartblaze cost layout [0x10012 marker, discard 18/0 (0x3001B), remove Heartblaze 0x3300F1 18/1]; our 14 Ultimate
  Stride rows (Neon Gyze #3 + every Zeroth Dragon print #0: G-BT13/001 002, G-BT14/002 003 SR01-SR06, G-CB07/001, G-EB02/001,
  G-EB03/001) set only costs[0] -> parts 1-2 left = unpayable, never offered on I:. The loader archive's copy (test builds, vgsim)
  has 1 cost, so nothing saw it. Fix: "clear" costs[1] + costs[2] on all 14; rebuilt g_bt14 0.1.26, g_bt13 0.1.20, g_cb07 0.1.14,
  g_eb02 0.1.16, g_eb03 0.1.13; fix_card of all 14 on I: (output/g_text_only_20261207/fix_hb14.ps1). Guard:
  test_g_text_only_super_20261207.AuthorBaseLeftovers reads the AUTHOR's base rows on I: (found exactly these 14 before the fix).
  Situation test for the user: tools/scenario/scenarios/gyze_ultimate_stride.txt -> I:\Dear Days 2 Author\vgdd2_scenario.ini
  (scenario.py writes next to I:\Dear Days 2 Modded: copy it; VGSIM_POOL=author for G cards; card names with commas need codes;
  a G unit the scenario has to ADD goes into the main deck (home not the G zone) -> use the user's own Gyze deck).
- 2026-12-08 scenario crash (user: "crashed my game"): scenario.c sc_deck_fix put the 2 named CPU cards in for main slots 49 / 48
  of CPU recipe 140 (EASY); slot 49 was Dragon Egg (grade 0, the starter) and a CPU recipe has no Vintage first-vanguard slot
  (+0x1AC) to skip -> no first vanguard -> stand-up read the empty VC: 0x140135ed0 (card on circle 1) returned NULL, fault at
  0x1400e08d8 (mov rdx,[rax+0xD0]), then the hang report. Fix for now: the Gyze scenario names no CPU cards. Engine follow-up:
  sc_deck_fix must never replace a grade 0 card when the deck has no first-vanguard slot.
- 2026-12-08 (user "Yes, fix it"): scenario.c (the author's copy ships; ours started it 2026-11-15) sc_deck_fix pass 2 now skips
  grade 0 cards (sealed.c sl_grade = master +0x3D): a named card never replaces a starter. Hunk in make_addon_engine (marker
  "sl_grade(*s & 0x7FFFFFFFu) == 0", skipped if the author picks it up). Engine vt132 (Tristen).
- 2026-12-08 user: scenario Stride step lists 6 G units, still no Neon Gyze (no "Ultimate Stride ... not offered" line: the list
  filter gu_stride_row_shown calls the gate silently). vt133 = vt132 + log lines: "Gyze gate: ..." (vanguard id/grade, bind ids,
  Zeroth kinds) and "Stride list: G zone N card(s): ids; kept M: ids". INSTALLED on I: (sha1 745050CD...). Waiting for the user's run.
- 2026-12-08 vt133 log: "Gyze gate: vanguard 0 grade 0 (need 3) -> withheld"; "Stride list: G zone 12 card(s) ... 26400; kept 7" (Neon
  dropped by the gate, G guardians 23011 x3 / 25829 by no Stride row). Cause: vanguard_of (0x140135ed0) returns the VC's 0xB98 card
  RECORD (id +0, live card at +0xD0), and gu_gyze_ready passed it to card_grade as a live card -> 0. Fix: LIVE(record). vt134.
  vgsim models gyze_ready itself, so it could not see a C type mix-up; the self test stubs the gate (gu_gyze_ready_fn).
  User asked about "3 face up": that is the NORMAL Ultimate Stride rule (Zeroth Dragons, GU_ULTIMATE); Neon Gyze's needs none.
- 2026-12-08 vt134 log: gate "offered" + our list kept 26400, screen still without Neon Gyze. The exe's think list filter
  (0x1401289b3 / 0x1401289eb) drops every card whose kind-8 row fails can-activate = FightTableAbility vf 0x98 (0x1400ac6d0): vf 0x10,
  ACT vf 0x78, keyword gate vf 0xA0, then vf 0xE8 = STEP-0 CONDITIONS, then costs payable 0x1400ac100. So the exe DOES read kind-8
  conditions (the old "never reads kind-8 conditions" note was wrong for this path): condition 1096 had no handler -> false. Fix:
  gc1_condition answers 1096 = gu_gyze_ready (addon_gpieces CONDS + engine_g_test cond_hook), self test GYZE_COND_MARK; vgsim
  condition 1096 / _ult_withheld need that marker (red on vt134 like the game, green on vt135). + "Gyze cost check" log in tw_payable.
  Engine vt135 (sha1 C7F35E03...) built, self test 0 failed; INSTALLED on I: 2026-12-08 (game closed). The Zeroth rows' kind 7 condition is the
  exe's own (face-up G zone >= 3), so their native check works.
- 2026-12-08 vt135 run: still no Neon Gyze; only ONE "Gyze gate" line (our list filter), no "Gyze cost check" -> the exe never asked
  Neon's row: it is not among the exe filter's candidates. Candidates = card query (0x1401288b0: 0x14011ae80(q, query zone 16 = G
  zone, -1), q+0x603 = face DOWN only (0x1401184e0), run 0x140128dc0 -> matcher 0x14011ce50), then the can-activate filter. Scenario
  puts G zone cards face down (flags 1), so another matcher test drops it (unknown). vt136 = vt135 + logs: per G zone card "(up)", and
  "Stride list filter (exe): card N face up/down, Stride row found/none" for every card the exe filter sees. INSTALLED on I:.
- 2026-12-08 vt136 log: Neon Gyze in the G zone FACE DOWN, kept by our filter, but the exe's list filter saw only the 7 G units: the
  card query (matcher 0x14011ce50) never returns the normal unit (test not identified; ~60 reject branches, most behind query flags).
  vt137: gunits.c mid hook at 0x1401288f4 (right after the query, result r13: count +0x338, cards +0x340) adds Neon Gyze when face
  down in the turn player's G zone with the gate met; the exe's can-activate filter still checks it (1096 + discard cost). Self test
  GYZE_LIST_MARK (gu_list_add_card); vgsim _ult_withheld needs it (red on vt136, green on vt137). INSTALLED on I: (sha1 BCA85D82...).
- 2026-12-08 USER CONFIRMED IN GAME ("yey it works", vt137, scenario gyze_ultimate_stride): log = gate offered -> added to the Stride
  select list -> cost payable -> Stride act passes -> row #5 -> action 975 flip to 26401 -> rows #6 / #8 asked. Gyze chain fixed over
  vt129 (1976 src), vt130 (bind zone), vt131 (930 call ban + 292 ride ban), Heartblaze cost leftovers (14 rows), vt134 (LIVE vanguard),
  vt135 (condition 1096), vt137 (query add). Still INEXACT: heart not removed, immunity = cannot be chosen, #2 bound Zeroth can move
  (night worker F6). Testers' engine vt128 has none of this. Zeroth Dragon Ultimate Strides (3 face-up G zone) not seen in game yet.
