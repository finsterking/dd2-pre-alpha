# G-era keywords broken down to basic steps (2026-11-17)

User 2026-11-17: break every keyword down to its basics, and do ALL keywords of every clan before their sets come up.
Source: every G-era card in F:\DD2 Super Mod Data\sets\2_G_era (56 sets); counts + raw lists:
`output/c1_recheck_20261117/g_keywords_raw.json`, `g_keywords_needs.txt` (the Super-only numbers each keyword's cards use),
`g_keyword_examples.txt`. Rebuild with the scratch scripts copied into that folder (gkeys.py, gkeys2.py).

Status: **ready** = works now (retail piece or a C1 piece) | **map** = our piece exists, the Super's own number must be
mapped in import_super.py | **build** = needs a new engine piece (DD2_G_TEST first, mirrored in vgsim the same turn).
"(test)" = only in the DD2_G_TEST engine (output/engines/engine_g_test), never installed without the user's ok.
Name-only keywords (a name on one ability, no rule of its own) need nothing; only "a unit with the X ability" filters read them.

## Core G rules (every clan)

### Stride (633 cards, G-BT01) - ready
1. Pay the Stride cost: discard cards from hand whose grades add up to 3 or more.
2. Put the G unit from the G zone face up on VC, on your vanguard (that vanguard becomes the heart).
3. End of turn: the G unit goes back to the G zone face up.
- kind 8 row, cost 0x3001b on paragraph #0 (DZ-BT06/005#0); engine gunits.c (installed). Never the Super's 748 / 848 / 950 / 951.

### Generation Break N, {GB:N} (1470 cards, G-BT01) - ready
1. Count your face-up G cards (G unit on VC + face-up cards in the G zone).
2. The ability works only while that count is N or more.
- header keyword 15 / 16 / 31 (GB1 / GB2 / GB3); the importer maps the Super's cond 699.

### Heart card (190 cards, G-BT04) - ready
- "If you have a heart card with X" = the card under your G unit has X in its name.
- condition kind 5, zone 0x360006 + name filter (the importer maps the Super's cond 733).

### G guardian (185 cards, G-BT07) - ready (mapped 2026-11-17; first real cards = G-BT07, c2-sets-b)
1. Only in the opponent's guard step, both vanguards grade 3+, and 3 or less face-up G guardians in your G zone.
2. Discard a Heal trigger from hand.
3. Call the G guardian from the G zone face down to GC (it guards; later it goes to the G zone face up).
- engine gunits.c calls G guardians (circle 22 row, gu_gguard_open; it checks steps 1's conditions itself). import_super.py
  G_GUARD: their event 446 -> 311, action 832 -> 299 (call to GC), cond 732 cleared; + hidden G_GUARD_RETURN (BT01/073#0 on
  circle 9, action 207 = back to the G zone face up), the shape vgsim gguard_test proved. Not run on a real G-BT07 card yet.

### Limit Break 4, {LB:4} (73 cards) - ready
- Works only with 4+ damage. LB4 enablers ("your vanguard's LB4 works with 3 or less damage"): add the id to bt17.c's list
  + vgsim (G-BT05/084 Euphemia = 22084). Super action 818 rows = text-only rows (C1 rule).

### Legion (48 cards, G-BT01) - ready
1. ACT on VC, cost: shuffle 4 named cards from the drop into the deck.
2. Search the deck for the named mate, put it next to the vanguard; both are one vanguard (powers add).
- hand_encodings `_auto_legion` + legion.c (event 483 "when this unit performs Legion"). Super 460 / 821 / 392 never imported.
- Earth Elemental, Dogetts (G-BT05/044) changes the Legion COST of all units: build (no piece yet).

### Forerunner (62) - ready: when a same-clan unit rides this unit, you may call it to RC. Event 330 (BT09/028#0).
### Sentinel (9) - ready: max 4 per deck. Retail Sentinel row (BT01/011#0).
### Lord (8) - ready: if you have a unit of another clan, this unit cannot attack. lord.c.
### Resist (31 cards, G-BT02) - ready (checked 2026-11-19)
- This unit cannot be chosen by your opponent's card effects. CONT, action 14 on this unit (target 0x210000) = the exe's
  status 8 CannotChoice on each target (retail D-BT01/020#0 is the same row; the Super row 4886#1 imports as is).
- vgsim fixed 2026-11-19 (c2-engine): action 14 now flags each target unit ("unchoosable", VC / GC too) and select_cands
  drops it from the OPPONENT's selects only (was: all the owner's rear-guards). Test tests/test_c2_keywords_20261119.py (+ Darkness / Unite cond 1000).

## Clan keywords

### Time Leap (Gear Chronicle, 23 + Leap 4, G-TD06) - ready (test)
1. Bind the unit.  2. Search the deck for a card with grade +1, call it, shuffle.
3. End of turn: the called unit to the deck bottom.  4. Call the bound card back.
- tools/mod_pipeline/time_leap.py (action 914 + filter 905, test). The Super's 904 is NOT ours (ours = Yatagarasu).
- time_leap(..., pick="0x210000" / "0x2e0000") for "time leap THIS unit" / "that unit" (2026-11-17): a select of that card
  first, so the grade +1 search (zone low 0x89 = grade of the card this ability chose) has a card. Exe select check: OK.

### Thunderstrike N (Narukami, 21, G-BT05) - ready
- Works only while your opponent's bind zone has N or more cards. Condition kind 7, zone 0x9000e, count N, compare 1 (>=).

### Wave-Nth time (Aqua Force, 48, G-CB02) - ready
- Works only in the Nth (or later / only that) battle of your turn. Condition 53 (your AttackNum this turn) (C1).

### Harmony (Bermuda Triangle, 60, G-CB01) - ready
1. When your other unit is placed in this unit's column, both are "in harmony" until end of turn.
- retail pieces (keyword 47 marker rows + filter 8) (C1).

### Delete / vanish delete (Link Joker, 37, G-BT03) - ready
- Delete: the vanguard turns face down, power 0, no abilities, until your opponent's turn ends. Vanish delete: your opponent
  binds a drop-zone card face down. C1 (BT16 delete + winaction 901); Super cond 717 / action 816 mapped.

### Lock / Unlock (Link Joker, 64) - ready
- Lock: a rear-guard turns face down sideways, it is no unit; it unlocks at its owner's next end phase.
- Actions 242 lock, 247 unlock; events 231 / 233 unlocked, 590 opponent's rear-guard locked by your card; 906 stays locked.
- "when ANOTHER rear-guard is locked" (any side) = event 918 (gc1.c, test: fired to both players beside 590) + 0x103.

### Brave (Royal Paladin, 51, G-BT06) - ready: works only while your hand has 3 or less cards (hand-count condition).
### Oracle (Oracle Think Tank, 29, G-BT05) - ready: works only while your hand has 5 or more cards.
### Ritual N (Shadow Paladin, 40, G-BT09) - ready: works only while your drop zone has N or more grade 1 cards (kind 5 count).
### Magus check (Oracle Think Tank, G-BT05) - ready: look at the deck top; if it matches, get the effect (hand_encodings _magus).

### Darkness (Dark Irregulars, 41, G-BT07) - ready (mapped 2026-11-17)
- Works only if any card was put into your soul this turn. import_super: their cond 804 -> condition 1000 (installed
  engine: this turn's history records) subject 70 PutSoul, count 1, >=.

### Unite (Gold Paladin, 34, G-BT07) - ready, INEXACT (GC calls not counted; vgsim test 2026-11-19)
- Works only if you called two or more cards to RC or GC this turn. import_super: their cond 803 -> condition 1000
  subject 50 EntryRearguard, count 2, >=. shortcut: calls to GC are not counted (only matters in your opponent's turn).

### Blaze (Kagero, 25, G-BT07) - ready (mapped 2026-11-17)
1. At the start of each of your attacks: if you have more rear-guards than your opponent, your vanguard becomes "blazing"
   until end of turn.  2. Other abilities check "if your vanguard is blazing".
- Native pieces: event 46 (your unit attacks), condition 43 (your rear-guards > the opponent's), the "blazing" marker row
  granted to the vanguard (action 18), checked with filter 8 (as Harmony). Their action 903 is only a signal: dropped.

### Hollow (Granblue, 23, G-BT06) - ready (native in the exe, 2026-11-17)
1. When this unit is placed on RC, you may make it "hollowed".  2. End of turn: retire it.
3. Other abilities check / count hollowed units.
- The exe has it: status 208 Hollow (action 379), keyword 30, condition 321 "is hollowed", 322, events 410 / 411. The
  Super rows use them as is (most Hollow cards import clean); only cond 806 (090) / action 905 (083) need mapping.

### Charge (Spike Brothers, 21, G-BT09) - mapped 2026-11-17 (no engine code), NOT yet run on a real card
RUN ON REAL CARDS 2026-11-17 in G-TCB01 (Feb 2016: Charge and Engorge start THERE, not G-BT09 / G-BT10): charging marker
granted by Charge (event 102), end-of-battle deck bottom works; "when put into your deck from RC" = event 445 + filter 907 0x100.
1. During the turn this unit is placed on RC by an effect, you may make it "charging".
2. At the end of its battle, put it on the bottom of your deck.  3. Abilities check "charging" units.

### Engorge (Tachikaze, 21, G-BT10) - mapped 2026-11-17 (no engine code), NOT yet run on a real card
BUILT + RUN 2026-11-17 in G-TCB01: their Engorge row = 905 (the "you may" prompt, dropped) + retire any number + 916 state 1.
Ours: + gc1.c action 919 (adds this resolution's retires to the unit's per-turn count, fires event 915 "this unit becomes
engorged" = their sub-event 31), condition 1078 = that count (their 809). Importer bug fixed the same day: super_hand.json was
written BEFORE the STATES / G guardian passes, so marker rows and G-guardian returns were never saved; and the marker index
counted the spec's old hidden rows.
1. When this unit attacks, you may retire one or more of your other rear-guards.  2. If you do, it is "engorged" until end of turn.

How both are built (import_super.py STATES, every set copy): the Super's action 916 (state 1 engorged / 2 charging, always
until end of turn) -> action 88 = grant a hidden marker row to the unit until end of turn; their cond 806 "has state N" ->
condition 7 + filter 8 (a row with keyword 200 + N). Engorged marker = an empty row, keyword 201. Charging marker = keyword 202
AND the rule itself: D-LBT03/001#1 without its draw = "at the end of the battle this unit attacked (299) / boosted (21) / was
attacked (417), put this unit on the bottom of your deck". The game drops granted rows at end of turn and when the card moves.
Their 808 "this ability's <action> results >= 1" -> native 59 (retired) / 45 (called) / 28 (put into deck); other values flagged.
Why not the Super's way: their DLL (output/super_dll_re/out/g_states.c, FUN_2b5f11ae0) keeps a state as a fake kind-0 status
entry tagged (op 916, FourCC 'ENGR') or in a (card, turn, state) side table, and needs DLL code for the end-of-battle move;
ours is native rows only, works in both installs, and makes ANY unit charging work ("units without the charge ability can be
charging too", G-BT09/008).
Left: placeholders __STATEn__ in _flagged rows (rows flagged for other reasons) are filled when their hand entry is written.

### Dark Device (Megacolony, 20, G-EB02) - BUILT 2026-11-17 (test build only)
- Works only while your opponent has no standing unit in this unit's column. Super cond 813 on zone 0x210000 (this unit).
- Ours: condition kind 6 (no matching card) on zone 0x100E4. Zone low 0xE4 (gc1.c, DD2_G_TEST) = the game's own 0x12
  (the opponent's, in this unit's column) run on a copy of the selector, then q+0x5FE {STAND}. On VC the column is the
  opponent's vanguard + back centre. Self test 0 failed; vgsim zone_cards 0xE4 + test DarkDevice; importer maps 813 in all
  22 copies. Their other 813 shapes (G-TCB02/018 Ardillo zone 1 count 3, D-PS01/007 Barakat zone 14 count 5) are not Dark
  Device: flagged. Not yet run on a real G-EB02 card (no G-EB02 set folder yet).
- Side fix: vgsim's 0x12 now uses the exe's column test (your left column = the opponent's right), as 0x61F already did.

### Afterimage (Nubatama, 13, G-BT12) - BUILT 2026-11-17 (test build only)
- When a card is put into your opponent's hand from their bind zone, if your hand has 6 or less, you may return this unit
  to your hand. Super: event 499 sub-event 20 (filter 9 0x780002FA) + cond kind 7 on your hand count 6 <= + action 28.
- Ours: event 914 (gc1.c, DD2_G_TEST; the event number, not Time Leap's ACTION 914). From hist_append_hook: the resolution
  store records the exe's two put-into-hand acts write after the card is in hand, kind 0 FightActAppendHand (actions 10/11)
  and kind 0x11 FightActReturnHand (action 28 / cost kind 0x13; store_write 0x1400f3dc8). A card now in hand (9) with
  previous position bind (14) fires 914 to its owner's opponent; dispatcher default (match), like 918 / 919. The rest of the
  row (condition, action 28) is native. Importer EV2FA 20 -> 914 in all 22 copies: 16 of the 17 Super rows map
  (G-TCB01, G-BT12, PR/0542); G-BT10/077 stays flagged (name part 741 Hyakki missing, sub-event value 0x2FC).
  Self test 0 failed (5 checks); vgsim fires 914 on a bind -> hand move (test GC1Events). Not run on a real set yet.

### Success N (Great Nature, G-TCB02) - BUILT 2026-11-19 (test engine gc1.c: event 946 + filter 26 = N, action 949 -> event 947;
importer map in every builder-B copy + sets/g_bt01: their 0x780002FB grade N -> 946, grade 0 -> 947, action 929 -> 88 marker
kw 203 + 949, cond 812 -> condition 7 + filter 8 = 203). Shortcut (c2-engine): CONT power changes do not fire 946.
1. When your rear-guard's power becomes N or greater (20000 / 25000), this unit becomes "successful" until end of turn.
2. Other abilities: "when this unit becomes successful", "if this unit is successful".
- Super: event 499 + 0x780002FB, trigger grade = N (power crossing) -> their action 929; sub 0 = becomes successful; cond 812.
- Plan (as Charge / Engorge STATES): marker row keyword 203 granted with action 88 EOT, condition 7 + filter 8 = 203; needs
  two engine events (power crosses N on your rear-guard; this unit becomes successful).

### Rescue N (Angel Feather, G-BT07) - READY 2026-11-19: action 26 IS exe-backed (c2-engine: retail DZ-BT04/002 #1 deals damage
with a damage check outside the battle; vgsim queue_effect_damage). Rows keep header keyword 56 (importer: GB -> G-zone count).
Still building (c2-engine): damage zone -> drop events + "by a Rescue row" condition. Original note:
- "Choose a card from your damage zone, heal it, choose one of your vanguards, and deal N damage (damage check)". Super: action 31
  heal + action 26 amount N. The exe's 26 only adds to the damage step's pending damage (exe_actions.json): outside the damage
  step it likely does nothing. Asked c2-engine for a real "deal N damage now" action. Super marks Rescue rows with keyword 56
  (the importer's GB map overwrites it on GB rows). Related: "put into the drop from the damage zone (by a rescue ability)" events.

### Name-only keywords (no rule of their own) - ready
Bloom (Neo Nectar 43), Burst (Dimension Police 35), Magia (Pale Moon 34), Rescue N (Angel Feather 23), Shadowstitch (Murakumo
23), Rush (Nova Grappler 18), Dominate (Nubatama 17). Their abilities use plain pieces, but the Super numbers they lean on:
Bloom = event 499 sub-event (41 cards: "when your other <same name> is placed on RC"), Shadowstitch = cond 376 (22: "if the
attack did not hit"), Dominate = action 921 (4: control the opponent's unit; retail dominate exists, D-SS09 Mukuro).

## Super sub-events (event 499 + 0x780002fa, the trigger's grade = which one) still without our event
| sub | text | first card | plan |
|---|---|---|---|
| 4 | when this card is put into your soul | G-BT05/090 | event 216 is order zone only: find the exe put-soul fire site |
| 5 | when your other rear-guard is put into your soul | G-BT05/088 | event 97 needs "by a vanguard's ability": inexact |
| 7 | at the end of the battle that your other rear-guard attacked | G-BT05/101 | close-step events (92 family) |
| 14 | your unit placed on VC / RC, or a card put into your trigger zone | G-BT05/004 | two rows (placed events + trigger check) |
| 17 | when another rear-guard is locked | G-BT05/035 | 590 is only the opponent's |
| 18 | at the beginning of your opponent's main phase | G-BT05/033 | find the main-phase start event |
| 6 | an opponent's rear-guard put into the deck | (C1) | 911 (gbt01.c) |
| 13 | your other unit placed on RC from soul | (C1) | 443 |
Bloom and Afterimage add more sub-events: list them from their rows when they are mapped.

## Done 2026-11-17
Later the same day (C2 sets, G-BT05 / G-FC02): G test engine (gc1.c, DD2_G_TEST, mainline + engine_g_test in sync, plain
build = pins) gained action 918 (stat x amount2 per card the effect's own condition selector +0x10 finds = the Super's 912,
AUTO / ACT only: a CONT 912 is flagged, per-zone CONT power needed before G-BT08), condition 1077 (the attack in the current
battle did not hit = the Super's 376 compare 5, ~46 G rows), filter 912 (value 1 {REST} / 0 {STAND} = the Super's filter 9
0x28000001 / 0). vgsim gained action 101 (retail D-BT03/024: no GC calls of select 0's grades). Importer maps (all 22
copies): their 912 -> 918, 376 -> 1077, 941 -> 906 (bt17.c, installed), 805 -> kind 7, filter 9 0x28 -> 912, 0x20+part ->
filter 2. Super filter 9 0x29xxxxxx = references to earlier steps' choices (0x29000000 bound by this ability, 0x29000001
chosen in step 1, 0x298000NN NOT chosen in step NN): by hand per card for now.
G-BT05 sub-events 4 / 5 / 7 / 14 / 17 / 18 (events 918 / 919 in gc1.c + exe events + 0x103), Time Leap pick, G guardian
map, Darkness / Unite / Blaze maps, Hollow found native. All in the DD2_G_TEST engine (output/engines/engine_g_test, self
test 0 failed) and vgsim; the shipped engine is byte-identical to 10.6.194.

## Order to build (by first set)
G-BT05 now: Time Leap "this unit", sub-events 4 / 5 / 7 / 14 / 17 / 18, Dogetts.  G-BT06: Hollow, Bloom sub-event.
Left: none. Dark Device (zone low 0xE4) and Afterimage (event 914) built 2026-11-17. Charge / Engorge to be run on G-TCB01 / G-BT09 cards. Touken Ranbu (Hissatsu, Shinken Hissatsu, Homare, Nitou Kaigan) left out unless the user asks.
