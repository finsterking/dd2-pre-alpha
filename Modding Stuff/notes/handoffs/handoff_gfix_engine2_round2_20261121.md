# Handoff: gfix-engine-2, ROUND 2 (2026-11-21 ~15:20)

Role: the ONLY session that edits engine C files (output/engines/engine_g_test, mainline mods/shared/native/donor_bt10_111),
tools/addon/make_addon_engine.py + addon_gpieces.py, and vgsim engine code (tools/vgsim/interp.py, engine.py). Exception: the G guard
session (local_96fb4ad6) edits engine_g_test/gunits.c (G guard part). Coordinator = "C2 sets compatibility" local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1.
Team notes + board: side-session-notes/local_fc3a5f4e-.../gfix_board.md, gfix_round2_groups_20261121.md (groups + STATUS section).
Older handoff (round 1 + rules): notes/handoffs/handoff_gfix_engine_final_20261121.md.

User's words this round: "make sure none of the cards come back as text only". Ships together with the author's 12.2.x adoption, as ONE install.

## Rules (binding)
Never launch the game; never touch E:\...\VGDD2 or H: game folders. Python via tools/capped.py (light lane --mb 1500), no python3 in Bash.
Lanes: heavy.lock (builds, suite, fights, installs; one at a time, <= 6 GB) and light.lock (single probes / one-test runs, read only), both in
the team notes folder; write "<session> <job> <time>", delete only your own, > 30 min old may be taken over. Builds in a VISIBLE terminal tab.
Install nothing, commit nothing. Report "checked by the tools". 2 failed build cycles on one problem -> stop and post. Author's numbers win
(check reservations: dzbt12_e1..e5 reserve zone lows 0xE8-0xEC; 0xF1 = author's "vanguard has a clan icon"; author 12.2.3 / v10.6.175 adds
actions 700-723, events 750/751, conditions 1360-1392, statuses 595/596/600/605, place 70 -> our next statuses: 594, then 610+, skip 595-609).
Don't save interp.py / engine.py while a "gfix-checker suite" lock line is up. Mirror every exe behaviour in vgsim the same turn; new codes need
@ti.covers in a test + an EVENTS / CONDITIONS / ZONE table entry. Every fix that also applies to the testers' pack goes into the testers' engine
in the same round (build only). Don't put #if inside a GUARDED(...) argument (build failure seen today: use a wrapper macro).

## Built today in engine_g_test (all under DD2_G_TEST, the gfix fires/hooks under DD2_GFIX; self test 0 failed at 15:17)
| code | meaning | card |
|---|---|---|
| condition 1085 | this ability's Unlock results (store type 0x1E) <cmp> count (INFERRED writer: per_x 249 reads 0x1E) | Flageolet BT08/006 |
| condition 1086 | this ability's Discard results, both players | MiMi FC02/009 (wired count 3 cmp 4: the cost discard counts too) |
| condition 1087 | 2+ cards this ability put into the drop, one grade | Slow Divider CB04/016 #2 (sets-b-2 used a native shape instead) |
| condition 1088 | cards put into YOUR damage zone this turn (PutDamageZone mid hook 0x14033332c) | Boxtreamer BT08/081 |
| condition 1089 / number 957 | YOUR rear-guard attacks this turn (event 176 counted in gc1_event) | Thavas BT09/002 |
| condition 1090 | this ability's Call results (store type 3) | Maread FC03/007 crit (unrolled) |
| condition 1091 | turn slot NOT marked by THIS card this turn (approxfix 1069 negated; gc1_af_fn stub for the self test) | Brenda FC02/041 (slot 21) |
| condition 1092 | the TURN player's attacks this turn (176 + 25) | Honoly BT09/104 #0 rough |
| number 956 | this ability's PutDrop results | Goauche BT08/009 |
| zone lows 0x1A0 / 0x1A1 / 0x1A2 / 0x1A3 | your chosen grade -1 / opp same grade as chosen / your same grade as last put-into-drop / opp grade vs the last 914 count (tleap.c g_tl_last_*) | Split Pegasus, Slow Divider #1, Raistutor, Warp Drive |
| zone low 0x1A4 | opp LOCKED cards in this unit's column (0x12 + q+0x633) | Gemingar BT08/068 |
| event 962 | your card chosen by your OPPONENT's effect (359 re-fired; dispatched as 958) | Marjukka BT08/041 |
| Dogetts cost trim | costsetup_hook -> gc1_dogetts_cost_setup via GC1_DOGETTS_COST macro: while id 22044 is on any RC, a 0xB x4 cost keeps grade 2+ only (rough: still deck bottom) | Dogetts BT05/044 |
Code: gc1.c end ("gfix ROUND 2" block + Dogetts block), tleap.c (g_tl_last_n/src/turn), vgdd2_engine.c dispatch lines (cond 1071-1092, number
951-957, zonehigh 0x1A0-0x1A3 + 0x1A4, disp_hook 962, costsetup macro). vgsim: interp.py (condition kinds, dyn_count 956/957, G_REF_LOWS
0x1A0-0x1A2, 0x1A3 / 0x1A4 branches, action 247 appends (0x1E,u), 359 loop fires 962, cost_cands Dogetts, CONDITIONS / ZONE / EVENTS rows),
engine.py (dmg_turn / rga_turn counters). Tests: tools/vgsim/tests/test_gfix_round2_20261121.py (13 OK) + test_gfix_engine_20261121 (13 OK).

Native / rough recipes posted (board 13:40 / 14:35 / 15:17): Drill Monk = native low 0x1D (exact); Lost City = 0xEE; Flageolet no-unlock =
bt17.c 906; Maread = select mode 34 grade 4 count 951; Owl = cost type 27 later-step (rough); Obtirandus = action 119 status 59 (rough);
Rauni = action 236 amount 22711; Aila / Distarv = action 132; Raindear = 132 on this unit + drive -1 (rough); Liddy = mode-4 two options;
Sunshine Clear = event 288 + costs; Rapt / Fenrir / Honoly rough recipes; MiMi nullify = bt17.c 907 before action 26; action 174 REPLACES
(exe clears list[amount] first). Conditions 733 / 802 on FC02/012, BT08/037, 082 are Super-only numbers (builders re-encode).

## OPEN (the coordinator re-opened these for EXACT pieces, 15:00; "not worth it" is no park reason; a park needs a technical exe blocker after a real attempt)
1. Raindear CB03/004 #1 + S04, Liddy CB03/008 #2 + S08: "move this RG to your VC" (Liddy: the coordinator lists it with Raindear; my mode-4
   recipe is equivalent in outcome - say so if no move piece is needed for Liddy). Look for the exe's move act (action 75 "move to the chosen
   open RC" = FightActMove?) and whether it accepts the VC circle; the old vanguard's destination per the rules of that era.
2. Progress Second CB04/040 #0: "cannot be put into your deck by your Chronoscommand cards" (CONT on this unit): check in FightActReturnDeck
   (result type 0x24 writer) for the effect source's name part (Chronoscommand), skip the card. Last text-only row of sets-b-2.
3. Obtirandus TCB02/002 #1: player-wide "cannot call to RC (superior too)" until end of the opponent's next turn (exact; status 59 covers
   normal calls only). Find the RC call permission check used by effect calls.
4. Fenrir BT08/001 #1: replace the RGs' Revelation (keyword 69) effect while Fenrir's GB2 CONT is on (rough recipe posted: extra AUTO).
5. Honoly BT09/104 #0: 5th+ battle RG attack on VC needs CB1 at attack time (rough posted: 1092 + status 46 forbids).
6. Dogetts: exact destination (deck TOP in any order) - the cost type is read by the pay act; now rough.
7. Kaiser Crimson BT02/012 + S10 #1: legion.c could give the mate live ACT abilities (coordinator's idea), then "loses its cost".
8. Artiom BT09/020 #2 (+ Balih granted): a deck card onto VC as a heart: try the FightActStride state-4 path as a piece.
Keep parked only: G-BT03/018#1 Keios (reminder), notes/sets/g_parked_abilities.json (add a row only with a board post).

## Add-on (NOT done)
donor-bt12-2-1 (local_16d3f5af) is rebasing make_addon_engine.py onto the author's 12.2.3 / v10.6.175 (Tristen vt57, testers vt58, out dirs
output/addon/engine_vt57 / vt58). Agreed: I don't touch make_addon_engine.py until it posts "landed" on the board. Then: add round-2 hunks to
addon_gpieces.py (Tristen profile): CONDS tristen += 1085-1092; number dispatch 951-957; zonehigh 0x1A0-0x1A3 + 0x1A4; disp_hook 962;
costsetup GC1_DOGETTS_COST; tleap.c is copied whole (g_tl_last_*); also port the donor's notes: G_FILES dzbt11_e4.c needs his musicrc
keep_extra lines, replay.c needs bl_frame_watchdog / bl_on_message / nb_on_message calls, drop our Cray clanfmt hunk, shop rows (THEIR_LAST_SOLD
EB10 71, THEIR_SHOP_MAX 22). Rebuild Tristen's add-on, check every gpieces anchor applies, self test 0 failed. Testers' sets (CB01 / BT04) need
no round-2 piece. The gfix hooks are behind DD2_GFIX in add-on builds: turning them on for the release is the coordinator's / user's call.

## Teammates
sets-a = local_eecc1075 (BT01-09, CB03), sets-b-2 = local_dc632292 (CB04, FC01-03, TCB01-02, LD01, SD01), checker-2 = local_1ac4f3b7,
promo = local_7dddf59c (915 + 1077 confirmed in Tristen's add-on), G guard = local_96fb4ad6, donor = local_16d3f5af.

## UPDATE 15:30: the donor's rebase LANDED (board 15:05)
make_addon_engine.py + addon_gpieces.py are ours again. vt57 (Tristen) / vt58 (testers) built on the author's v10.6.175, self test 0 failed.
Script: output/addon/build_engine_1_8_17.ps1 tristen|tester. Package: "Install - DZ-BT12.2.3 + Tester Pack 1.8.17".
NEXT: add the round-2 hunks (list in "Add-on" above) as Tristen **vt59** (Tristen's pack 1.8.17-T waits for vt59 + the checker's round-2 CLEAN).
KEEP the donor's new script parts: author_calls_in_ours(); testers' gc1.c pinned to engine_vt55/src/gc1.c; our 128 shop-list patch REMOVED
(theirs = 256); Cray clanfmt hunk REMOVED (theirs). Statuses: avoid 595-609. Check every gpieces anchor applies against the rebased source
before building; build in a visible terminal under heavy.lock; don't overwrite engine_vt57 / vt58 (new out dir engine_vt59).

## UPDATE 15:40: questions waiting for gfix-engine-3 (answer on the board + to the asker)
- donor (local_16d3f5af): NO C ports needed (author_calls_in_ours() inserts dzbt11_e4 musicrc keep_extra, replay.c bl_frame_watchdog /
  bl_on_message / nb_on_message, nounlock bang_e3 at build time). Author source authors_repo/VGDD2-Fan-Mod at c4eb91be. vt57 e665f19b0ee1,
  vt58 46f0ac6b5925. With vt59 also add Tristen SHOP_ROWS entry (97, "VINTAGE-PR04", 300, 11).
- sets-b-2 (local_dc632292) BLOCKING TCB02 0.1.11: does the exe's player-level status 59 CannotNormalCall (action 119, case 0x1402f6049)
  also stop normal calls from hand to GC (guarding)? If yes, Obtirandus (119 on 0x26000E duration 4, applied in its owner's turn) blocks the
  opponent's guards for the rest of that turn -> needs to start at their next turn (DZ-BT03/127 shape: 18 grant on 0x26000E + hidden row gated
  "during that player's turn"?). Also vgsim's 119 is only a per-card RC-call flag (engine.can_call): mirror the player-level status.
  Brenda's slot is now 7 (16+ = Buddyfight name slots); CB04/016 #2 now uses 1087.
- checker-2 (local_1ac4f3b7): (1) vgsim "NOT IMPLEMENTED: action 119" -> add the mirror (same as above). (2) Maread FC03/007: select mode 34
  grade 4 compare 2 on 0x60001 - the shapes check says the exe does not read the select's grade field there (vgsim mode 34 notes say 0x77
  reads the history card and 0xFA / fixed_total_low() are ours: check select_kind_setup case 33 / cost_card_choosable_in 0x140166180 for a plain
  zone; if the grade field is ignored, use dzbt11_e5.c's fixed-total low (fixed_total_low()) with grade 4). (3) 733 / 802 answered (Super-only).
- promo (local_7dddf59c): exe-check a SELECT on query zone 0x2E0000 (the event card) for PR/0327 Flower Pistol (event 64, then action 915 on
  this unit, which reads select 0's FIRST chosen card). If 0x2E is not answered by the exe's select, name the form that gives 915 the placed unit.

## UPDATE 15:50: sets-a (local_eecc1075) round 2c BUILT; 5 text-only left
- Kaiser Crimson, Artiom (re-opened, yours).
- Raindear CB03/004 #1: its trigger is the Super's 499 sub 46 + filter 0x780002FA ("at the end of the battle your drive check revealed a
  Raindear"): find a native event or build one (end of battle + this battle's drive check revealed a card with name part Raindear), plus the
  move-to-VC piece.
- Sunshine Clear CB03/026 #0: needs a NEW name part "Vert" (502+) declared in name_part_mod_jp.h + the English table (memory: name parts must
  be declared / match the Japanese names) and the exact native cost entry number for "reveal a named hand card and return it to the deck"
  (vgsim cost_cands: types 10 / 20 = to the deck top, 11 = bottom, on a zone; check which one the exe uses for hand + shuffle, and its zone).
- Rapt: sets-a writes the rough recipe.
Sets-a also dropped the Super-only 802 from BT08/037 / 082 (BT08 0.1.15).
