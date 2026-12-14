# VGDD2 engine extension (dinput8.dll)

Adds ability mechanics the card tables cannot express. The game loads `dinput8.dll` from its own
folder before System32; this one forwards every DirectInput call to the real System32 DLL and, when
it loads, installs 108 hooks in engine functions. It only runs on the Steam ver.1.7.2 build (exe timestamp
`0x6A052B59`), checks each hook site byte for byte first, and skips (and logs) anything that does not
match. Every custom code path runs under `__try`: a fault is logged and the game's own code carries
on. Log: `vgdd2_engine.log` next to the DLL in the game folder (v5 also logs each change of a [Mental Pollution] condition 1020/1021 result per card; v6 logs event 325 for fan cards and changes of circle 20/21 results).

v7: card-text badges are new icon codes 50+ (their sprites are appended to the shared card-text sheet by `atlas.py`; the renderer at 0x1402bac58 is pointed at them), so the game's GB1-3/GB/LB icons (codes 44-49) draw normally again (v13 redrew code 44, which turned every GB1 icon into the D-Legion badge). The mid-hook stub now keeps the game's CPU flags (v6 changed them on entry and before the copied instructions).

v9 (9.1 fixes the placed events: v9 fired them before the mate was marked, so they never ran; 9.2 replaces the hard-coded abilities' "you have a card that ..." helper 0x1402e0a00 so their own VC queries see the mate too, e.g. Daibattles DZ-BT03/107): D-Legion follows the user's rules "leader and mate are both vanguards, and two different units": the mate's placement fires the game's "vanguard placed" events (Glory Maker's call from drop), ability queries for "your vanguard(s)" include the mate ("all of your vanguards get {POWER}5000" gives both +5000; filter 100 value 2 too), "when your vanguard attacks" events fire once more for the mate ("this unit attacks" and "when your vanguard is attacked" stay once), and the leader keeps only its own name (so Daiyusha can choose both units as different names). Grades are not added: "the same number as your opponent's vanguard's grade" (Androld, Magnolia Patriarch, Sybilt) counts the leader's grade.

v10.6.144 (ours): Options > FIGHT "Vintage Rules" OLD / NEW (`vintrules.c` + `optrows.c` row 26, g_options +0x16; user 2026-11-12: "old rules would be how vintage is now, new rules would be updated vintage to new rules"). NEW makes a Vintage fight take the Standard branch of the three g+0x6A4 readers that still play pre-2018 rules: guard candidates 0x14012B41A (any grade instead of grade <= vanguard), trigger effects 0x140132681 (no same-clan unit needed), janken 0x14014851D (the winner chooses first / second). Fixed per fight after fight_setup: online / live watch = the host's lobby key `dd2fan_vrules` ("1" = NEW, missing = OLD), replay = the mark 'N' in RpHeader.options[0x3F], otherwise the player's own row. Research: Modding Stuff/notes/rules/rules_history_20261112.md.

v10.6.81: controller L1 / R1 switch CPU versions (previous / next; F7 and the button go to the next). The game reads pads with XInputGetState (XINPUT9_1_0.dll import); at the first CPU FIGHT frame (imports bound by then; the engine loads earlier) its import slot is pointed at cv_xinput_hook. While the menu is idle with the cursor on a fighter with versions (renewed every frame, 200 ms), a new press of L1 / R1 makes the request and both buttons are taken out of the state the game sees, so they never do two things at once; elsewhere the pad state passes untouched. The button reads "VERSION: X  (L1 / R1, F7)" and is wider (reference 1110-1644). Pads the game reads through DirectInput (not XInput) are not covered.
v10.6.82: L1 / R1 on every pad, and the cursor stays on its plate after a switch (user, 2026-11-06: "im pressing l1 and r1 nothing is happening and when i press f7 it brings me to the top of the page"; the pad was a PS4 DualShock 4 over Bluetooth, which the game reads through Steam Input, ISteamController008 digital actions in 0x1403c3810, never through XInputGetState). The XInput import hook is gone: cv_menu_frame reads the game's own latched pad state, the pad object lc::input::LcInputPadWin = [0x140bff1f0] + 0x10 (vtable 0x14083dd50), 5 entries 0x2f8 apart at +0xee0 (+0 held, +8 pressed; latched once a frame by 0x1403cb8d0), where Xbox and Steam pads both end as the game's bits: L 0x8000, R 0x4000 (default pad assignment 0x1403a2b50 indexes 0xe / 0xf, Steam table 0x14083d5b0). Read only, edge-detected once per press, only on a fighter with versions (the game does nothing with L / R on this list). The rebuild (0x1401efb70) puts the list cursor on the first plate; the first idle frame after a switch puts it back with the list's own setter 0x14006ff60(grid, index, 1 = scroll into view) after 0x140070d40 (keeps the old position, as the game's own moves do). Grid fields: +8 count, +0x28 orientation, +0x5c / +0x60 cursor x / y, +0x70 / +0x74 last x / y, index = (+0x74 + 1) * x + y. Install checks the bytes of both list functions and the latch (pointer load 0x1403bca10, +0x1064 / -0x184 / +0x2f8 in 0x1403cb8d0); a mismatch turns only L1 / R1 off.
v10.6.83: donor DZ-BT11.2.4 merged (their v10.6.62-64: `miqdard.c`, `deckname.c`, `legiondrive.c`, described above; the action 188 note sits after our action 520 / 8 / 9 block). The "Printings of hard-coded cards" section below was lost in an earlier merge and is back.
v10.6.84: CPU versions, the two 10.6.82 fixes corrected after a live read of the game (2026-11-06, user: "still goes to top of the screen and l1 r1 do not work"). (1) L1 / R1 are pad bits 0x10000 / 0x20000 (default pad assignment buttons 8 / 9, XInput's LB / RB numbers; the user's PS4 pad through Steam gives the same), not 0x8000 / 0x4000 (face buttons). (2) The rebuild leaves the menu's FOCUS on the STANDARD / VINTAGE tab (list +0x100 = m+0x238, the list's focused item; the fighter grid is item 0), so the restore now uses the list's own select 0x140073cd0(list, 0, index): focus on the grid, cursor on the plate, scroll into view, plate focus look. F7 / L1 / R1 act only while the grid has focus.
v10.6.85: CPU versions flip IN PLACE (user: "why cant it just flip without going to the top ... seamless"). The CPU FIGHT draw (vf31 0x1401eaf60 -> 0x1401ecea0) copies every plate's 0xa0-byte entry out of menu+0x24f30 each frame, so the builder hook keeps every group member's entry (cv_entry) and a switch writes the next member's entry over the shown one: no rebuild, no regulation flip, cursor and focus untouched. The 10.6.79-84 rebuild path stays as a fallback for a member with no saved entry.
v10.6.86: zone low 0xFD (in dzbt11_e5.c, ours) = the author's 0xFA total-grade select with a FIXED X = the select's own grade (+0x20, compared by its grade_compare). Reason (user report 2026-11-06: BT15/007 Venus Luquier "soul charges but does not let the player call from soul"): the game's 0x77 never reads +0x20. Its X is the grade of the last history kind 0x11 card (qualifier case 0x1400b709a: none -> q+0x5FC, nothing can be chosen), so the card's "sum 6 or less" chose nothing. Venus Luquier is now zone 0x800FD, grade 6, number 0x50022, place 0 (vintage_bt15 0.1.10). Self test: 0 failed against the game-folder exe.
v10.6.87: BT15 placeholders made real (user 2026-11-06: "Yes, start them"). Action 561 `winaction.c` = you win the game (Omega Glendios #0: AUTO VC LB5, event 58, kind 7 on zone 0x10065 = your opponent's locked cards >= 5). Action 562 `facedown.c` = the next RC placement of the targets fires no placement events (Cold Death Dragon #0: remember the opponent's top card with action 174 on 0x19000E, the opponent picks the RC through D-SS09/001's chooser-1 select, 562 + action 4, then action 242 locks 0x1F0000 = the units this ability called). Zone lows 0x64 / 0x65 / 0x66 = your / your opponent's / any player's locked cards (qualifier 0x1400b7d49 / d59 / d71); The Яe-birth now counts its own (0x10064). Self test: 0 failed.
v10.6.88: action 563 `redirect.c` = "the unit being attacked changes to that unit, and all of your guardians guard that unit" (BT15/032 Rubidium: Perfect Guard's 'placed on GC' frame, [Retire this unit], VC named Omega Glendios, choose your Я rear-guard). The battle's attacked records (+0xBC8) are what the hit check 0x1400d1eb0 -> 0x140168ef0 (power(attacker) >= power(defender)), the hit events and the 'battle opponent' qualifiers read; a guardian's shield sits on the guarded unit as an additional of kind 4 (eAdditionalKind_Guard; power = base + kinds 1 Power, 3 Boost, 4 Guard, 141). Self test: 0 failed.

v10.6.80: the VERSION button moves to the top bar, left of REPLAYS (reference 1230-1644 x 20-72): under REPLAYS it covered the game's STANDARD / VINTAGE label (user screenshot 2026-11-06).

v10.6.79: CPU opponent versions (`cpuversion.c`, Updated_Fighters). A fighter on the CPU FIGHT list can have several versions: another row of the same character in the achievement table's section 1 (appended at the end: the Fighter accessory reads rows 0..N-1 by character) or a linked character. `modloader/cache/runtime/cpu_versions.tsv` (written by build_presets.py when the mod is on) lists them (`v group regulation character first-recipe label`, plus `ai N`). The list builder 0x1401f0230 is detoured: after it, one entry per group is kept (the chosen version, at the place of the group's first row; entries are 0xa0 bytes at menu+0x24f30, count +0x24f24, +0xc character, +0x10.. the four recipe rows). F7 or the VERSION button under REPLAYS (replay.c draws it while the cursor is on a fighter with two or more versions) switches: the regulation (+0x4a48) is flipped, button +0x238 = 1, state 1 asked for (+0x11c / +0x124), so the menu's own STANDARD / VINTAGE case (0x1401f1620 case 1) flips it back, rebuilds and relays the plates (0x1401efb70). The cursor plate comes from 0x140073930(menu+0x138, 0) + 0x140194a40, as case 0 does. AI files 5000+: the AI loader 0x1401726d0 asks 0x1403a6fa0 whether lua/fight_ai/fight_ai_NNNN.bla exists and loads 0099 otherwise; that check gets a 12-byte detour (mov rax / jmp rax: its 13th byte starts a rel32 call) that also says yes for the listed numbers, which the mod loader serves from the preset. Without the file nothing changes. Self test: 9 checks (fake menu, fake cursor). Not seen in game yet.

v10.6.22: room tables. Players were bounced off a table right after sitting down (often with the package's 120 fps,
now and then at 60). (1) The game's logic runs updateTargetFps ticks a second (app+0x16c; the package sets 120) and
the online code counts ticks: the RoomNegotiator owner broadcasts every record every 60 ticks (0x1402047d0), the
table handshake RoomTblNegotiator (0x140205580) resends every 60, gives up after 3 x 60 (state 4) or 180 ticks
(state 7 -> 9), other 90 / 180 / 300-tick timeouts, the hub's resends; at 120 all ran out in half the real time.
While this game is online (the network client *(0x140bfd240), made by the room task and by MatchMakeTask for
Free / Ranked, exists; or the fight is online-connected 0x14016fe90) `rp_online_ticks` (replay.c, game loop hook,
every frame) holds app+0x16c at 60 and puts the configured value back afterwards (the loop divides by it every
frame; the elapsed time is consumed each frame, so a switch causes no burst); the draw rate is untouched; offline
replays keep 120. (2) Taking a seat: room_neg_set_my_seat 0x140203f00 writes my seat (+0x6c) at once and sends code
5 to the owner; a member applies every record of the owner's broadcast with 0x140204c90, its own too (slot +4 ==
+0x38). A broadcast sent before my request reached the owner still had my old seat and took me off the table; the
table handshake then failed and the room stood me up for good (seat 0 at 0x140225108 and others). Now (spectate.c
"room seats"), after I change my seat my own record is applied only once it shows that seat, or after 3 s (the
owner's word wins, e.g. when it moved me because the seat was taken). Log lines start "room:" / "replay: online".

v10.6.23: a `vgdd2_fanchars.txt` line can also be `N` + the 11 values of a built-in `g_fan_chars` entry (scales 240 / 4d0 / 6f0, offsets 360 x y / 580 x y / af10 A x y / af10 B x y), for fan fighters with Dear Days 1 art past the built-in 47-54: 55 Yu-yu Kondo (DD1) and 56 Tohya Ebata (DD1), DD1 art with DD2 #19 / #21 voices (`fanchars.py` "voice_dd2"). A line with another count of numbers, or a scale outside 0-4, is skipped; the log says how many fighters came from the file.

v10.6.21: custom fan fighters (`modding/fankit.py`, kit in `modding/chars/kit/`). `vgdd2_fanchars.txt` next to `VGDD2.exe` (written by `fanchars.py build`, deleted by `remove`; the package installer writes it too) lists them, one `N L` line each: fan character N (47-57) whose art was painted on DD2 character L's canvas (the kit uses L = 46, Shiki). For those the cut-in scale / offset hooks point the table index at L's own slot instead of writing a value into slot 0; voice keys follow `fanchars.py` (bank 16, id (N-47)*256 + line, menu +200); a listed number replaces a built-in `g_fan_chars` entry, the deck Fighter list count becomes the highest number + 1. The fight voice base getter writes slots 55-57 right after its mid hook point (mov [r11-0x1c], rax / mov [r11-0x14], eax), so for 55-57 the key goes into rax. No new hooks; without the file nothing changes. Self test: "fan list" checks (a test list with 57 and 49 laid out like 46).

v9.8: all 8 fan characters from Dear Days 1: 47 Chrono, 48 Aichi, 49 Kai, 50 Ren, 51 Sophie, 52 Samuel, 53 Shinobu, 54 Haruka (table generated from `modding/chars/*.json`; voice keys bank 16, id (N-47)*256 + line, menu +200). v9.7.1: the deck accessory Fighter list (count 47 hard-coded at 0x1401c84d9 -> highest fan number + 1; unlock check 0x1401c8ef0 says yes for fan characters).

v9.7: fan characters (fighters / navigators ported from Dear Days 1; data from `modding/fanchars.py`, specs in `modding/chars/`). Character numbers 47-57 (the exe reserved 58 slots in its voice tables). For each one in `g_fan_chars`: the story / navigator portrait loads from `ui/adv/chf/NN/` (story NPCs use `ui/adv/ch/47-62`), cut-in scales and position offsets come from the table instead of the exe's 47-slot stack tables (0 for new numbers), fight line L plays key `fight_key + L` and menu line L key `com_key + L` (keys = bank << 24 | id rows of snddata_win). 9 new hooks (2 function starts, 7 mid hooks) + one .data write; inert for numbers that are not in the table. 47 = Chrono Shindou (pilot).

v9.6: a second extra shop pack, the vintage fan set BT10 (index 57, 200 VP, shop tab 9 with the BT01-BT09 vintage boosters; rate file, pack art and featured cards from `modtool.py build-packs`, packs.json "BT10"). Like DZ-BT09's, its virtual shop_buy row exists only when build-packs has written its supply row. No hook changed.

v10.6.27: a fourth extra shop pack, the vintage fan set BT11 "Seal Dragons Unleashed" (index 59, 200 VP, shop tab 9 like BT10; packs.json "BT11"). The filter-only CUSTOM tile moves to supply row 60 (sold packs must come before filter-only rows). No hook changed.

v10.6.43: vintage BT12 / TD12 / EB07 / EB08 (fan contribution by Finster): extra shop packs 61 BT12 (200 VP, vintage tab 9), 62 EB07 and 63 EB08 (200 VP, tab 10 = the EB01-EB05 extra boosters); D-PR-2025 moves to 64 and CUSTOM to 65, filter tiles only (sold packs must come before filter-only rows: shop_buy section 7 holds 3 featured rows per supply row, and modtool appends them in order). EXTRA_SHOP_MAX (8) is now full. `declare.c` (the contributor's code, numbering kept): "declare a card name, and reveal the top card of your deck" (EB07/004 Stellar Magus, EB07/014 Crescent Magus) as conditions 1050-1053 and action 520, plus a note on action 8; a pending deck sort is dropped at every fight setup (decl_fight_reset). D-PR-2025 (64) and CUSTOM (65) are the first tiles past 63 in the game: the first real use of `packfilter.c`.

v10.6.44: `bt12_e1.c` (the last approximate BT12 cards): event 590 "your opponent's rear-guard is locked due to an effect from one of your cards" (fired from the game's lock act, which fires no event of its own), event 591 "your other unit is placed on VC in the same column as this unit", filter 130 "not the attacking unit or its booster", action 530 "repeat this ability from step N if this step called a card" (a detour of activate_next_step). Numbers of the module: events 590-599, filters 130-133, actions 530-539, conditions 1150-1159.

v10.6.28: "your opponent looks at up to N cards from the top of his or her deck" (BT11/060 Seal Dragon, Corduroy and BT11/068 Seal Dragon, Terrycloth): a look (effect action 9) whose target is 0x19000E (top of the opponent's deck, zone low 0xE; no real card uses it) is done by the opponent (`opplook.c`, called from the effect dispatcher detour). The rest of that text is plain game data: select from the looked cards with chooser 257 (the opponent may choose), call (action 4), shuffle (action 12) on target 14 (the opponent). No new hook.

v10.6.138: "reduce the next {CB} cost you pay when you would play X" (game action 402 / status 226, replace filter 1 = X's card id) works for every order (`ordercut.c`). The game cut the CB only when the played card was a SET order (cost_req_amount 0x1402dda80 and cost_reduction_use 0x140322cda call sub_140118df0(card, 3) = order with sub-kind 3), which is all its one real user needed (SaLVaGe 7-IV DZ-BT07/078 -> Armor Supply Vehicle, Preciosa). Knight of Sustenance, Aiden DZ-BT12/013 names Soul Rinsing Spring of Dragons D-SS11/076, a normal order, so its cut never applied (user report 2026-11-16). Both calls now go to card_unit_kind_is(card, 2) = any order; the status still has to name the played card. Two in-place call patches, no hook. The set-order-only status 118 gates are unchanged.

v10.6.143: "choose a card on your circles" can take a locked card (`lockpick.c`, user 2026-11-17: Magic That Removes Rust From Bronze Statues DZ-BT11/EX29 "must be able to be used for unlocking"). The game's card query has one locked-card flag (+0x633): 0 refuses locked cards, 1 (zone lows 0x64-0x66) takes only locked cards, so no select could offer units and locked cards together. Zone low 0xED sets it to 2 (from zonehigh_hook), and the "must be locked" test in query_flag_checks 0x14011e287 now runs only for 1 (`cmp ..., 1 ; jne`, a 2-byte in-place patch; the game writes only 0 and 1). EX29 = select 0x100ED, the game's unlock (action 247) then stand (action 17) on the chosen card.

v10.6.144: a locked card put anywhere but a rear-guard circle is no longer locked (`lockleave.c`, user 2026-11-17: Liberator, Monarch Sanctuary Alfred BT15/003's ACT put the locked cards on top of the deck, the lock rings stayed on the empty circles and no looked-at Liberator could be called). The lock is card +0x5C bit 0x400; the game clears it only in FightActUnlock (state 2) and FightActAppendReturn, so any other move (here action 39 = FightActReturnDeck -> AppendCard) carried it into the deck, where the card has no name (card_base_names) and fails name filters; the view's lock ring (effect slot 0x12, view +0x808) stayed where the card had been. zone_insert 0x1401323c0 is now watched: a card with the bit going to any ePosition except 2..6 loses it and its ring (view_find 0x140349f50 + 0x140342750 = card_effect_stop(view, 0x12)), before the game inserts it. Through aibridge.c's existing zone_insert detour (ai_insert_hook calls lockleave_on_insert) when the AI bridge is installed, else its own detour. No card data change; works for every "put locked cards into X" text.

v10.6.146: Judgment Blades Equip, Ars Vairina DZ-BT11/001 (user 2026-11-17): imprisoned, its originalDress went into the opponent's Prison with it. FightActImprison (state 3, 0x1400ea230) appends the unit to {opponent, 24}; FightActAppendCard state 2 puts each originalDress with the DESTINATION owner's fighter ([rbp+0x77], set at 0x14032c85e), and status 514's hook A only redirected destinations of the unit's own player. Hook A now also redirects a destination of the other player: r14 -> {owner, drop} and [rbp+0x77] -> the owner's fighter for the loop; hook B puts both back before the unit's own move (`dzbt11_e4.c`; install byte check `g_x4_fighter_ok`).

v10.6.145: Krysrain Cadenza DZ-BT11/016 (user 2026-11-17, tester replay 20261117-000842_Story.vgr): (1) a choice row with all FOUR labels showed a fifth, empty option: the game reads labels until a 0 for up to 15 (`cmp ebp, 0xF` in vf37 0x1400b0a5d and vf34 0x1400b07ec) and ran into the next 28-byte row (its card id = a label with no text); both bounds are now 4 (`grantchoice.c`; no real row has four labels). (2) The replay was "damaged" at the ACT: "perform all" asked for all 4 options, but a fighter command holds THREE option picks (command +0x64/+0x70, a 12-byte array from 0x140149530; the deserializer 0x140149ff0 writes past it unchecked, online too). Number 160 now gives at most 2, and the new condition **1126** (select `cond_kind` on the choice) skips the prompt when five or more units of different names were chosen (all four options run anyway). Replays recorded before this with 4 picks play on: rp_gv_ok accepts D = 4 and rp_feed hands over the first three (`replay.c`).

v10.6.8: tester fix after DZ-BT10.1.0 (`dzbt10_fixes.c`): cost zone 0x5E (RC + drop) is a normal "choose N" cost. DZ-BT10/010 Liael=Draconis's [EB4 & bind a normal unit from RC or drop] took the leftmost rear-guard without asking, because the game lists 0x5E with its "all cards in these zones" zones (an effect-target code). One byte of that cost-only table (0x1400b4d5a) changes; no new hook.

v10.5: fight recording and replays (`replay.c`, section below). Every CPU / Ranked / Free / Room / D Skill fight is saved to `Saved Games\VGDD2\Replays\*.vgr`; the CPU FIGHT screen has a REPLAYS button (F8) that plays one back. Also: the DLL's own D-Legion records are cleared at every fight start (they could survive from an earlier fight).

v10.6.53: event 471 "a Bomb marker was removed from one of your opponent's circles" (`markers.c`) for the errata of the fan card D-IB01/002 Runaway Explosion ({AUTO}{Order Zone}{1/TURN}: when a Bomb marker is removed from one of your opponent's circles, [SB1], you may draw a card). Actions 443 (Chain Detonation) and 444 (the Bomb's own "remove this marker" AUTOs) fire it once per removal (four Bombs at once = one event) to the player who put the Bomb (the opponent of the side it is on, Bomb +0xE), with an empty event card, right after the game's removal act is made; the AUTO waits in the pending list until the removing ability has finished.

v10.6.54: the soul lock (status 515, Solitary Hero, Isami Ao DZ-BT09/EX25 and its printings) no longer flickers. The card's own CONT targets "this card" in the soul, and cont_apply 0x140327460 finds targets through query_zone_match, so the lock hid the card from its own CONT: the status dropped, the next CONT pass found the card again and rebuilt it, and so on. A Soul Blast cost built while it was off could take the card (live 2026-11-04: the opponent paid Galactolus's Prison SB1 with it under World Savior, Bravern). cont_apply is now detoured (17-byte prologue) and runs in the counting scope; a CONT pass moves no card. Debug-only `/DVG_DIAG_SOUL` logs every check of an Isami Ao in the soul with its callers.

v10.6.56: one ride, one trigger (CR 11.9.3). Marche Fleur, Lianorn Vivace (D-BT13/014 #0, FFR14, SEC05) has two triggers joined by OR: the game's event 277 "placed by riding from a unit in the {i:35} state" and event 4 "placed by riding from" with the filters "a different card name" + "Lianorn". The ride act fires them as two events (FightActRide update 0x14033be60: state 7 -> vanguard_placed_events fires 277 at 0x140315c4a when card_state_35 of the ridden unit is true; state 8 fires 4 at 0x14033b1aa with the ridden unit as the list), so a ridden unit that is both triggered the ability twice: Vivace ridden from Bandmaster of Blooming Dreams, Lianorn Traumend (DZ-BT11/013, always in the {i:35} state on VC) drew 2. No real card was both before. The trigger loop 0x1400b04f0 (FightTableAbility vf 0xE0, ORs one ability's triggers for one event; args ability, event, self, event-card copy, list) is detoured (18-byte prologue): a 277 match notes the ability and the placed card (live card of the event record); the next event 4 for that ability clears the note and does not match if it is the same placed card. Note cleared at fight setup. Only Vivace uses 277.

v10.6.60: filter type 140 "retired together with the triggering card" (`retirebatch.c`) for "choose one of those retired cards". The game fires event 415 (your rear-guard is retired from RC) once PER unit: FightActRetreat (vf38 0x14033a030) moves its cards to the drop first (states 6/7), then state 8 (0x1403389e0) calls fire_event(owner, 415, record) for each record (0x140338d0b). So an AUTO on 415 triggers once per unit and select zone 0x2e0000 ("those retired cards") holds only that one. Cardinal Noid, Excessivm (DZ-BT10/027, FR17, SR18; user report 2026-11-06, recording 20261106-151645_CPU.vgr) triggered three times when Orfist Masques called three Shadow Army tokens over a token, Polarxis Dragon and Opart: the user resolved the token's copy, paid EB2 + bind, and had nothing to choose (a token stops existing); the other copies could not pay any more. Now the fire_event hook notes every 415 (live card, version, owner, batch) before the game's trigger checks; a batch ends when an ability starts resolving (mid hook at 0x14014c350 when its store is game+0x6B0+0xD80; `/DVG_DIAG_STORE` builds call it from diagstore's hook there). Criterion 140 = the card is in the batch of the resolving ability's triggering card (trigger records game+0x6B0+0xD80+0x1818), the newest batch while 415 is being fired or when no triggering card was noted; same owner, not moved since (version). Excessivm selects from your drop (0x60000) with filter 140 = 1 and has a step condition kind 5 zone 0x60001 filter 140 = 1, so it shows a menu with every retired card and asks nothing when only tokens were retired.

v10.6.83 (user 2026-11-10: "import all the playmats and sleeves from DD1 that DOESN'T EXIST in DD2" + "settings for ost such as Deck Editor OST, Lobby OST"): (1) `optrows.c` table-driven, three more Options rows on the GENERAL tab (items 23-25, orders 13-15): Menu Music / Deck Editor Music / Shop Music, bits 1 / 2 / 4 of g_options +0x15. (2) `fightmusic.c`: menus play through bgm_play_if_new 0x140076c60 (it skips when the channel already plays that key; DeckMenu calls it every frame), now detoured too; keys mapped by value (MENU 0x25 -> DD1 0x81, TITLE 0x27 -> 0x80, DECKEDIT 0x0F -> 0x86, SHOP 0x26 -> 0x84 via bgm_play), seamless because the game compares with the key really loaded; a DD1 key that fails is marked and not asked for again. All DD1 rows 51 %. (3) `dd1supply.c`: Dear Days 1 playmat ids 22-29 in fights (mid hooks 0x14012533d / 0x1401253f7 map them to resource indices 44+, 0x140153ba2 hands out bg_playmatNN_0.lcprefab entries; the callbacks always resume, emulating the replaced code), and the deck list's sleeve picker keeps 32-bit rows (9 widened movzx sites: 0x14028e1f3, 0x14037c6d4/701/71a, 0x14037d02c, 0x14037cb11, 0x14028e216, 0x14035c5de/602), which also fixes Dear Days 2's own sleeves 256-277 there. Data: `dd1supply.py` (65 sleeves 278-342 + playmat 22 cloned from 12 with DD1's mat texture; rows via modtool.pack_updates from packs/dd1supply.json).

v10.6.78 (user 2026-11-10: DD1 / DD2 Foiling and Fight Music settings, HQ DD1 card pictures in the package): (1) `optrows.c`: Options > FIGHT gets items 21 Foiling and 22 Fight Music (type 0, DD2 / DD1). The screen's resource wrappers option_tbb_count 0x140239690 / option_tbb_row 0x1402397d0 add two static option.tbb rows (FIGHT tab, order 7 / 8), option_text 0x140239710 gives their labels and help lines (mbb sections 1 / 3) in jp / en / zhtw / zhch, option_item_draw 0x140234160 shows DD2 / DD1 through 0x1402343a0; fpsoption.c's index / set detours hand items 21 / 22 to or_get / or_set. Values in g_options padding +0x13 (Foiling) / +0x14 (Fight Music), saved with SV_000 (body+0x68623 / +0x68624), 1 = DD1; the screen's changed? 0x140235330, snapshot 0x140235860, restore 0x140235600 and Reset to Default 0x1402387c0 learn them. (2) `fightmusic.c`: bgm_play 0x140076bc0 detoured; called from fight_bgm_change (ret 0x140124431), its Chara Link restore (0x1401244ee) or the WINNER / LOSER jingles (0x14018c2ac / 0x14018c321) with Fight Music DD1, the key becomes Dear Days 1's (0x1000080 | DD1 id; files sound/bgm/BGM_DD1_*.wav from `dd1music.py`, rows added in memory to the list at 0x14d31bca8 / count 0x14d31bcb8, volume 56 %); the fight RNG draw and the music object's keys stay the game's; a missing file plays the Dear Days 2 track. (3) `dd1foil.c`: Foiling DD1 draws Dear Days 1's foil (one rainbow ramp, nation emblem masks, angle 2.8, blend_pow 0.4 / 0.2, no additive term / degamma / sparkle) with Dear Days 2's shaders: `dd1foil.py` appends the 13 DD1 textures to shader/kira_tex.tpc; the glitter init 0x140279790 detour makes 12 targets and two manager copies; kira_group 0x140276de0 returns 0x41 + nation slot; 3D setup 0x140278b10 / 2D begin 0x14027a890 draw those codes from the copies; per frame 0x1402792a0 renders them; mid hooks 0x14027ad63 (angle), 0x14027a933 (2D blend_pow), 0x140280f1e / 0x140280ee4 (3D blend_pow / degamma). (4) `facehq.c`: 1024px card faces report 512x512 (mid hooks at the texture load wrappers 0x1404865d6 / 0x14048660c / 0x140486744; skipped where modtool patch-exe's cave already does it), for the package's Dear Days 1 faces (`dd1faces.py`).

v10.6.79: hide the result screen to look at the board (`resulthide.c`, user 2026-11-10: "an option to hide the result screen so we can still observe the board before exiting"). fight::FightResultMgr (vtable 0x1407ffd78, made at 0x1402d4e52) draws ALL of the WIN / LOSE + Received Vanguard Point screen in its vf31 0x14018b000 (sheet, bonus window +0x3F98, logo AnimControl +0x45B8, layout +0x148); its update vf28 0x14018bb60 (replay.c rp_result_hook) waits in state 4 for button 0x1000 / layout button 0x69. On the VP list (state 4, +0x11C == 0) the overlay button HIDE RESULTS (V) bottom right, or the game's button 0x8000 (V, via the game's own check 0x14028d190) hide the screen: vf31 detoured (skipped), the update skipped (the screen waits), and (user: "Yes, add it" to looking at the cards) the field cursor comes back: user_ctrl_reset 0x14015b810, FightUserCtrl +0x5958 = 1, cursor_set(slot 0, VC), cursor on, the 3D cursor's flags[2] bit 4 (0x1404ea790) and the field marker (+0x2B20, 0x14034d540) undone as Fight state 4 set them; replay.c's view-only browse guards apply (`rv_view_only` = kind 8 or `rp_rh_browsing`). Hidden: SHOW RESULTS or V undo it all (reset, cursor / controller off, zoom closed vf39) and show the results; that frame's update skipped too so the press never also leaves. Without the browse guards: view only, decide / cancel / C also show. One new hook (0x14018b000, 16 B); rp_result_hook asks `rp_rh_frame`; overlay through replay.c (`rp_rh_visible` / `rp_rh_draw` / `rp_rh_click`, hit RP_HIT_RESULT).

v10.6.81: vintage BT13 "Catastrophic Outbreak" + TD13 "Successor of the Sacred Regalia" merged from GitHub (PRs 1 + 2, fan contribution by Finster / Tristen; their engine numbers 10.6.57-10.6.59 were on the 10.6.56 base and are all in this version). `unlocktarget.c`: abilities on event 242 (a locked card is unlocked) get "that unit": the trigger-marker path (0x101) notes the unlocked live unit per matching card (same turn only); event 242 with marker 0x101 also needs the opponent's end phase (PHASE 6, the other player's turn) as BT13/007, 081 print; condition 1062 = a unit noted for this card can still be reached (offered only then); an effect on target 0x2e0000 with action 174 (remember) gets EVERY reachable noted unit (a select on the remembered cards, zone 0x3F, lets the player choose), action 15 (retire) / 242 (lock) the oldest one. Merge fix: eff_hook routes action 174 too (the PR routed only 15 / 242, so the remember step found nothing); the notes are cleared at every fight setup (`unlock_fight_reset`). `oppbind.c`: event 900 "during your turn, your opponent's card is put into his or her bind zone" (BT13/050 Kokujyo), fired from the DZ-BT11 E1 bind listener (dzbt11_e1.c, every card the bind act bound, costs included) to the turn player when the bound card is the other player's; dispatched as: the event card is the opponent's + the trigger filters on it; one trigger per bound card; 901-909 reserved. Shop: g_extra_shop {65, "BT13", 200, 9} (row 64 is DZ-LBT02; D-PR-2025 66, CUSTOM 67), EXTRA_SHOP_MAX 9 -> 16.

v10.6.95: vintage BT14 "Brilliant Strike", EB06 "Dazzling Divas" and EB09 "Divine Dragon Progression" (GitHub PR 4, fan contribution by Tristen; 194 cards; reviewed and merged 2026-11-13). Shop: g_extra_shop {66, "BT14", 200, 9}, {67, "EB06", 200, 10}, {68, "EB09", 200, 10} (D-PR-2025 69, CUSTOM 70), EXTRA_SHOP_MAX 16 -> 19. `eb09.c`: EB09/001 + S01 Dragonic Nouvelle Vague "during your turn, all of your opponent's trigger effects are nullified": a VTABLE PATCH on FightActPhaseTriggerCheck (vtable 0x1406f2918, slot +0x128 at 0x1406f2a40 = the state setter 0x1400c8570 shared by 112 classes; only this class's slot is replaced, after a byte check of the setter and of its call site 0x1400cbf99) -> `ptc_set_state`: from that one call (return address 0x1400cbf9f), a trigger-effect state 8-13 (types 1-6) becomes 0xe (no effect) while the checked card (act +0x1a0) belongs to the player who is not the turn player and the turn player's vanguard is card 17521 / 17561 (ids in the file). The card is still revealed and goes where the check puts it. Same act and state 7 as DZ-LBT02 E4's mid hook 0x1400cbee2 (no overlap). Fallback: the game's action 226 (trigger effect run as an ability) returns nothing under the same test. Condition 1060 = this unit's critical. `oncebattle.c`: per-battle slots (action 904, condition 1063). `otherev.c`: events 905 / 907 = the game's 307 / 192 fired again from `markers.c`'s event core hook (one added line) for "another of your units' attack hits" / "your card from the soul"; 906 / 910 (after 395 / 283) are dispatched but NOT fired here (no row; `OE_FIRE_906_910`), and trigger marker 0x103 (v10.6.94) is the cheaper route for new "another unit" texts. `namesel.c`: zone low 0xF6 (the first chosen card's name) and, added in the review, 0xF7 (any chosen card's name): BT14/019 Master Wisteria uses ONE call select of up to two on 0xF7, because its two call selects in one step lost the first circle (the think rewrites the ability's one circle list after every select, Rocclark). `approxfix.c`: per-turn slots (action 909, conditions 1068-1070), with the PR 6 change (a slot notes every card that marked it: BT13/048 Gadriel's end-of-turn return, always-on event-35 row in the soul / drop gated by 1069); the file also holds filters 901 / 902, zone lows 0xE0 / 0xE1 and trigger marker 0x111 for later vintage sets, which are NOT wired into the hooks here and whose mid hook (0x14011d3e5) is NOT installed. The version labels inside these files (10.6.64-10.6.142) are the contributor's own numbering. Notes that must not outlive a fight are cleared in `engine_fight_reset` (oncebattle, otherev, namesel, approxfix).

v10.6.96: the three missing collabs of old boxes (user 2026-11-13, "make them exact"): Mushiking: King of the Beetles (D-BT11/EX01-20, ids 18001-18020, `cards/d_bt11_ex/`), The Quintessential Quintuplets (D-BT12/EX01-31 + D-PR/573, ids 18041-18071 + 18080, `cards/d_bt12_ex/`), Love and Berry (DZ-BT05/EX01-36 + EX35b + D-PR/1033, ids 18101-18141, `cards/dz_bt05_ex/`). Three modules, every line they add elsewhere is marked `COLLAB MK` / `COLLAB QQ` / `COLLAB LB`. `collab_mk.c`: the Attack cards ("use that card's Attack" = event 650 fired at the card rested for the crest's cost; the attacking unit's printed Skill / Finishing Attack / Super Finishing Attack from a table by card id or name), the crest get event 651, change / add the attacked unit (592 / 593), "cannot play set orders, set orders only by this crest" (594), and the shared ride lock table {crest, race} for all three crests (18020 Mushi 78, 18071 Quintuplet 82, 18136 Fashionable Witch 83); no new hook. `collab_qq.c`: memory = your order zone while you have crest 18071 (cards of another race go to the drop: FightActPutOrderZone update 0x1400f0080 detoured), "attack did not hit" (666 / 667, damage step hit events 0x1400d1350 detoured), "at the beginning of your turn" (665, FightStandPhase update 0x1400de9c0 detoured), "you win the game" (605). `collab_lb.c`: Fashion Magic Cards "written on" a card (filters 185 / 186, table `g_lb_written`), the crest put in the ride phase (680), vanguard came from the ride deck (1240), the card this effect put into the drop (620 / 187); no new hook. Races 78-84 are renamed slots (text_fixes.json). Native finds: a rear-guard performs drive checks = action 93 (D-BT03/007#0); "different card names" count = condition kind 72; put into the order zone = action 84 (units too); get a crest = action 200 on 0x280001. Crest cards = card type 23, an entry in fight_token_card.tbb.

v10.6.98: Mushiking Attack cards resolve once per use (user 2026-11-13: "Mushiking set orders are activating twice should only be once"; not reproduced on the dev PC: no log of it). `collab_mk.c`: action 591 uses an Attack card once per rest (a card already used this turn is skipped: a paid list naming it twice, a second 591, a stale list) and condition 1213 lets each use resolve once. The nine Attack cards D-BT11/EX11-EX19 carry 1213 as the step-0 condition of their AUTO. The log names every use and every suppressed repeat (`COLLAB MK: action 591 ...`, `Attack card N resolves its use`).

v10.6.99: story fights get replays (user 2026-11-13: "do story fights get a replay?"). `replay.c` records fight kinds 3, 4 and 5 (story fights, built by 0x140395e20: 4 = chapter 0 scenarios 0x1f / 0x2e, 5 = chapter 0 scenario 0x31, 3 = the rest) as `<date>-<time>_Story.vgr`, listed as STORY under REPLAYS; kind 6 (the lesson fights before story flag 0x7cf, fixed deck 0x12, tutorial rules not mapped) and 7 (tutorial) are not recorded. Kinds 3 / 5 need nothing else (D Skill and the Difficulty handicap already work as in CPU fights; kind 5 only skips a BGM switch). In kind 4 the story picks the checked cards for BOTH players: 0x14014a2c0 asks request 30 before a trigger check whenever the card has no flag bit 6 (card +0x5C), and the answer is a normal command naming a deck card, which the recording holds; a replay runs as kind 8 and never asked, so NEW hook 0x14014a2c0 (`rp_rig_ask_hook`) answers as kind 4 while a replay of a kind-4 recording runs (same failure as the EASY replays, v10.6.94). Not checked in game: a story-only opponent character loading from the CPU FIGHT replay launcher.

v10.6.100: the main menu gets an 8th row, REPLAY (user 2026-11-13: "add another option in the main menu for opening replays" -> "Real 8th row"). `mainrow.c`: menu::MainMenuTop (vtable 0x140834EE8) sets its row list up with 8 rows instead of 7 (the two immediates of vf13 0x140381E90 at 0x140381FAA / 0x140381FB1) when the main menu sheet ui/menu/mainmenu/mainmenu has the REPLAY label (sprites 80 grey / 81 white / 82 copy: `menulabels.py` cuts R E P L A Y out of the game's own labels into icons/menu_replay*.png, `modtool.py build-icons` and the package installer append them, atlas.add_menu_labels); without the label the menu keeps 7 rows. Row 7 is drawn after the game's rows by a detour of the rows draw 0x1403828B0 (OPTION's slide-in, part 200 + pitch x 7, the red bar anim slot 7/8 and subtitle "Watch the fights you recorded." under the cursor), its mouse button is turned on when state 2 turns the others on. Choosing it: a detour of the launch 0x1403836B0 makes menu::CpuFight directly as the main menu's child (as FightSelect's state 4 does: node "CpuFight", 0x25720 bytes, ctor 0x1401F44D0(obj, 0)), opens replay.c's list when CPU FIGHT idles, opens it again after each replay (or with the reason a replay could not start), and when the player closes it sends CPU FIGHT back as its own cancel does (SE 0x1000032, state 19): the main menu builds itself again. vgdd2_ui.ini `mainrow_dx` / `mainrow_dy` move row 7. The replay header's 8-byte engine field holds "10.6.10" from this version on (written only).

v10.6.119: "perform one of the following" of an ability a unit gets by being attached (`grantchoice.c`, no new numbers). Tester replay 20261114-165807_CPU.vgr: Armed Arms, "StrongLeft" (DZ-BT12/051) attached to Grand Arms, Silhouette paid its CB1 and the choice came back empty (rk15 `0f 00 00 00 .. 0f 00`; a real choice answer is `0f 00 00 01 .. <option u32>`), so it did nothing. The choice buttons come from fight_ability_select.tbb: FightTableAbility vf37 (table_choice_options 0x1400b0820) looks the row up with choice_row_lookup 0x140153ec0(mgr, card id of ability_card(ability, 0) = ability+0x10, ability+0x20, step); no row = no options. Mid hook 0x1400b08a3 (the four argument moves + the call, resumed at 0x1400b08b3) makes the same lookup and, when it finds nothing, asks again with the ability ROW's own card id and number (ability+0x48 / +0x4C, the copied row): a card's own ability finds its row the first time, so nothing changes for other cards. FightTableAbility's vtable slot 37 (0x140802758) is wrapped to log each choice it builds (`granted choice: options for card ... used by ..., request ... flag ...: before -> after`). If StrongLeft still comes back empty, that line tells whether the options were built (then the human select UI is the place to look) or vf37 left early. The cost twin vf34 (0x1400b05c0) takes the card from the record it is given (+0xD0, the unit using the ability) and is not changed.

v10.6.120: a D-Legion vanguard has both names (`legionname.c`, no new numbers). User 2026-11-15: Threatening Brawler, Kohmei (DZ-BT12/023) "choose up to one card with the same card name as your vanguard" only took the leader while D-Legioned (CR 6.4.3.2: the Legion Leader and the Legion Mate are both vanguards, so the vanguard has both names). The game's zone lows 0x2E (same name as your vanguard: query_add_same_name 0x1400bf8f0(q, vanguard_of(fighter), 1, 2), each name joined with OR) and 0x46 (a different name: (3, 0), joined with AND) in zone_low_qualifiers 0x1400b5f50 only read the leader. Mid hooks 0x1400b64ea / 0x1400b66d4 (the argument moves before those two calls) first add the attached mate's names (dl_mate_of) with the same mode / join through query_add_same_name_live 0x1400bf740, so 0x2E reads "mate OR leader" and 0x46 "not mate AND not leader". No D-Legion = nothing added. Hooked inside zone_low_qualifiers, so selects, conditions, effect targets and costs (cost_req_extra 0x1402ded80 calls it directly) all get it; every row on 0x2E / 0x46 follows the rule (23 rows, e.g. D-BT04/083, D-BT07/004, DZ-BT11/035). The per-row zone low 0xE0 of approxfix.c stays unwired.

v10.6.121: fighter outfits (`skins.c`, no new card numbers; fan contribution by Tristen, GitHub PR #8, his v10.6.120 = the fan project's v10.6.151-160). A fighter can have up to three more outfits: path_hash 0x1403b03b0 is hooked, and a file of a fighter whose chosen outfit is not the default is read from `skins/<outfit>/<path>` (same stem hash, the outfit's full hash). F7 / R1 (next) and L1 (back) switch the highlighted fighter on Fighter's Note > NAVIGATOR CHANGE (menu::FightersNoteMenu vtable 0x140835e98 slots 28 / 31 wrapped) and the deck's CHANGE ACCESSORIES > Fighter (menu::AccessoryCustom 0x140833290 slots 13 / 28 / 31). The fan layout hooks lay a fighter out as its outfit's character (`fan_char_drawn`), fight_say 0x14016c400 + a soul-charge hook 0x140300a30 play the outfit's Legion / Soul Charge / 2nd and 3rd drive check lines (files 136-140), and an outfit-only character is left off the deck Fighter list (acc_unlock_hook kind 7). Rows: `vgdd2_skins.tsv` next to VGDD2.exe (written by the tester add-on's installer from its fighter pack); choices: `vgdd2_skins.txt` there. **Without vgdd2_skins.tsv nothing changes** (the hooks are installed but every one returns the game's own result).

v10.6.122: vintage BT15 "Infinite Rebirth" (GitHub PR #7, fan contribution by Tristen; his v10.6.114, renumbered because main's 10.6.114-121 were taken; the labels v10.6.76-145 inside the new files are the fan project's own numbers). Shop row 70 BT15 (vintage tab 9; D-PR-2025 / CUSTOM tiles move to 71 / 72), EXTRA_SHOP_MAX 21. New: `nounlock.c` action 900 (Omega Glendios: the opponent's locked cards stay locked in their next end phase; FightActUnlock update 0x1400eae30 detoured), `winaction.c` action 901 (you win the game: the same two writes as COLLAB QQ's 605), `facedown.c` action 902 (Cold Death Dragon: put on RC, not called = no RC-placed events, from `markers.c`'s rcplaced hook), `redirect.c` action 903 (Rubidium: the attacked unit becomes the chosen Я rear-guard, the guardians' shields follow), `diffnames.c` condition 1064 (different card names; the same count as the game's own condition kind 72), `lord.c` (Lord, kind 5 on zone 0x10095, answered with full clan sets while a status 209 "is also a <<clan>>" / 174 is on one of the player's units), zone low 0xE3 (`dzbt11_e5.c`: total grade with a fixed X, Venus Luquier), event 906 fired (`otherev.c`, Upright Lion). Review fixes (2026-11-15): `markers.c`'s look-zone remap keyed on previous position 21, which is ePosition_TokenZone (ePosition table 0x14076b7a8: Look = 20, TokenZone = 21), so every token called to RC would have fired the "placed on RC from your deck" events 210 / 234 / 256 / 276 / 180 / 196 (and lost 273); it now uses ePosition_Look 20 and is inert in practice (FightActLook only flags the cards, they stay in the deck, so a unit called from among looked-at cards already has previous position 8 and the game fires 210 itself); markers.c back to CRLF (the PR had rewritten every line); `OE_FIRE_906_910` split into `OE_FIRE_906` 1 / `OE_FIRE_910` 0; dzbt11_e5.c self-test labels say 0xE3 (0xFD is collab_mk.c's).

v10.6.123: Omega Glendios' win comes after a finishing attack (`winaction.c`, no new numbers). User 2026-11-15: "can we add an animation when glendios activates its AUTO win to show that same animation that plays when you attack with vanguard when the opponent is at 5 damage and no guards?". What the game shows for a lethal unguarded vanguard hit: the ordinary hit (FightBtlDamageStep state 5 0x1400d1ba0 queues anim_queue 0x14034b060 kind 0 = FightAnimActAttackNoGuard with the attacker's eAttackType, card master +0x58; the kind only depends on hit / guardians, never on damage) plus the fighter's FINISHING CUT-IN: the hit acts call 0x1400fcd00, whose line lookup 0x140113780 / 0x1401135a0 (table game +0x5B0) matches an attack line only on "finishing" rows, only when the attacking card is the deck's cover copy and the defender's damage (fighter +0x65C) == fighter_damage_limit - 1 (test 0x140113709); nothing else (no other camera, slow motion or anim kind; then the damage check, the rule check 0x1400d7e9c and the result). Action 901 now hands the effect dispatcher a wait act of its own (a fight::FightActBehavior made like the dispatcher's FightActDraw: task_parent 0x1400c23d0 under the ability's node, 0x1A0 bytes from the game allocator, behavior_ctor 0x1400c6a00, a copy of FightActBehavior's vtable 0x1406ea3f8 + RTTI locator with slot 38 = `wa_act_update`, task_add / task_start); FightActAbilityActivate state 7 (0x14031c238) keeps its handle and holds the ability while it lives. The act waits until anim_busy(anim_mgr, 1) is 0 (at most 3 s of logic steps), queues the request state 5 builds (kind 0, attack type of the card running the ability, the opponent's vanguard as the attacked card), waits until anim_busy is 0 again (at most 10 s of steps, rate from app +0x16C), then writes the win as before (the two writes of v10.6.122) and ends itself (vf36 task_kill). While it runs the cut-in's limit call at 0x140113710 goes (near stub) to `wa_cutin_limit`: the opponent's limit reads damage + 1, so the finishing cut-in shows exactly when the same attack for game would show it (Glendios is the deck's cover card). Fallback = the immediate win: a layout check failed at start-up (every call target / instruction used is byte-checked), a turbo frame (replay seek / speed MAX / self-play at speed), no anim manager, no vanguard, the act cannot be made, or a fault; a fighter who has lost meanwhile (concede, replay restart) = nothing written. Online / replays / spectating: every side resolves the same ability and runs the same act, no decision is asked while it waits, the same writes at the same point of the flow. Per-fight state cleared in `engine_fight_reset` (`win_fight_reset`). Notes: `modding/cards/bt15/_data/glendios_win_animation.md`.

v10.6.125: recoloured particle effects for chosen cards (`effcolor.c`, no new numbers). User 2026-11-15: Omega Glendios' skill burst and ACT / usable border "to use the same black red color Link Joker uses". The fight plays particle effects by ROW of `table/common/effekseer/effekseer.tbb` (table 0x9a, 472 rows of 128 bytes = flag + path; rows 415-471 are "0"): effect_row_path 0x14007b4d0(row) -> path, read by EffectCtrl play 0x1400554b0 (a `.lcprefab` row is instantiated by path through 0x1404ed4d0, on demand; its Effekseer component names `/effect/efkefc/<dir>/<name>.efkefc`, loaded as `<name>.lcefk`). Skill burst: FightAnimActSkillActivate vf37 0x140107ce0 picks row 199 (act +0x128 = ability row kind 0 / 3 ACT, blue; + SE) / 200 (1 CONT, red) / 201 (2 AUTO, green) and plays it through card_effect_play 0x140341510(view, out, row) at 0x140107dad / 0x140107ddc (rows 202-204 = the area versions). Usable border: the user control calls card_border_set 0x14034b340(anim mgr, card, on) at 0x14015e7a0 / 0x14015ebca / 0x14015ed92 / 0x14015eee5 -> view_find -> 0x140341e50(view, on) = row 186 (frame_0001 blue; 187 red, 188 / 189 small). Those six calls go (near stubs) to `ec_skill_play` / `ec_border_set`: when the card (FightAnimCard +0x638 -> card, +0x18 id) is in `g_ec_cards` its palette is in force for the game's call and the detour of 0x14007b4d0 answers that palette's prefab for the rows it covers (else the table's path). A palette prefab not in the archive (archive_exists 0x1403af5d0, asked once per path) = the game's row. Visual only. The files: `modding/effcolor.py` (copies of the game's RED variants skill 0002 / 0012, frame 0002 / 0012 with every colour the red / blue variants disagree on remapped, prefab copies with the same-length name: `eff_fight_skill_9001` / `9011`, `eff_fight_frame_9001` / `9011`). Palette 0 Link Joker crimson (hue 350, sampled from the Black attack family) for card 17600. Not covered: the fighter's finishing cut-in (UI layout "CUTIN" of fight sheet 0, shared by every fighter), and real black (the effects blend additively; black needs other blend modes per node).

v10.6.127: Omega Glendios' skill CUT-IN squares and finishing cut-in streaks in Link Joker crimson (`effcolor.c`, no new numbers). The user's "skill burst" was the vanguard skill cut-in (zoomed unit picture, squares flying out). Both cut-ins are fight::FightAbilityLinkUI (FightUI +0x290, getter 0x1401acec0(fight_ui_get 0x1400cab80())): its start 0x140193930(ui, req) copies req +0 kind -> +0x188 and req +8 card id -> +0x190 (0x140193965); its vf40 0x140194590 -> 0x140193de0 plays the background effect by kind with effect_ctrl_play 0x140055630 at 0x140193f47: kind 0 = row 408 `eff_fight_premium_cutin_0011.2db` (electric streaks, textures eff_cmn_elec_032 / 042; the finishing cut-in from attack_cutin_check 0x1400fcd00, also Glendios' win animation of v10.6.123), kind 1 = row 410 `eff_fight_skill_cutin_0012.2db` (green squares, AUTO), kind 2 = row 409 `eff_fight_skill_cutin_0011.2db` (blue squares, ACT; both started by the skill act's 0x140108290 from act +0x128 = 2 / 3, CONT none). Those rows are plain `.lcefk` paths (EffectObj 0x140055db0 asks effect_row_path 0x14007b4d0 too). The call at 0x140193f47 goes (near stub) to `ec_link_play`: the ui's +0x190 card picks the palette for the game's call. Rows: 409 / 410 -> `eff_fight_skill_cutin_9011.2db.lcefk` (effcolor.py: the blue file with the 4 spots the blue / green files disagree on remapped), 408 -> `eff_fight_premium_cutin_9011.2db.lcefk` (effcolor.py PARSED_JOBS: the 14 additive model nodes' tint #a0c7fc -> #e62041 at offsets from `modding/efkparse.py`, a port of Effekseer 1.70's loader that parses all 403 game effects to the last byte; its textures eff_cmn_elec_032 / 042 replaced by hue-shifted copies eff_cmn_elec_932 / 942, BC7 re-encoded with every mip; without these files archive_exists answers 0 and the game's streaks show). Not touched: FightSkillActivateUI's own background rows 390 / 391 (`skill_cutin_0001` / `0002`, by owner, table 0x140ab8914) and FightPremiumRideUI's 387 / 388.

v10.6.133: fan fighters past 57 (Tristen, GitHub PR 10, sent as v10.6.128; renumbered on merge 2026-11-16 because 10.6.128-10.6.132 were already used on the dev PC). For the page-set fighters of `fanpages.py` (Vanguard EX fighters 63-99 / 110-151, Misaki Tokura 57, Reverse Kai 61, outfits through `skins.c`). Fighter numbers 47-99 and 110-199 (`FAN_LAST` 199, `FAN_NUMBER_OK`; 100-109 are story characters), `FAN_MAX` 160; fighters past 57 get no slot in the exe's 58-entry menu voice table (0x140bcd2d0); `chara_paths_hook`: a fighter number this game does not have is drawn as character 1 (a save from a bigger install crashed Fighter's Note). `navlimit.c`: the navigator screen's ids / flags arrays (58 entries at +0x8374 / +0x845c of the 0x8498-byte object, constructor 0x1401e1ff0) move to the grown object's tail (ids[256] +0x8498, flags[256] +0x8898, object 0x8998, 25 byte-checked sites), guards 0x1401e1410 / 0x1401e59e7 never full. `voicegroups.c`: the always-loaded sound group list 0x1400775c0 (16 retail groups) is replaced by the same calls plus groups 116-127, which `fanchars.py` adds when 115 / 105 / 113 / ... are full (absent groups cost nothing). `navpic.c` draws navigator pictures up to `FAN_LAST`. Self test 3193 ok, 0 failed. The stable channel's pinned engine (v10.6.127) has none of this: `make_package.py --stable` leaves the page sets, their outfits, CPUs and navigator pictures out.

v10.6.147: collab nations (`collabnat.c`, Tristen, GitHub PR 12, sent as v10.6.141; renumbered on merge 2026-11-17 because 10.6.141-10.6.146 were already used on the dev PC; the fan project's v10.6.165-182). The game draws a nation's flag / emblem through four helpers (0x14027d6c0 / 0x14027e570 / 0x14027d720 / 0x14027e5e0) that index a 16-entry stack table with no bounds check: they are replaced whole, nations 0-15 give exactly the retail tables (byte-checked against .rdata at install), nations 7-10 and 16-21 draw icon sheet sprites 199-238 (`icons.json` "collab_nations", `atlas.add_nation_icons`) only while the loaded sheet has them. The new-deck nation page (menu::NationSelect) lists an extra nation only when it has its text rows (`text_fixes.json`, common.mbb sections 4 / 5) AND 4 showcase card ids in `g_cn_ext` (none yet, so the page stays the retail six); the text table getters 0x140280150 / 0x1402800b0 are replaced whole for that (same code for every other table). Win statistics (0x140041300) skip nations 7-10 and 16+ (they bumped other nations' counters). Not tested in game with this repo's package.

v10.6.148: fan fighter voices (Tristen, GitHub PR 13, sent as v10.6.142; renumbered on merge 2026-11-17). `skins.c`: fight line 141 = "First check!" on the 1st drive check of an attacker that drives 2+ (a `v` row in `vgdd2_skins.tsv` names it, as for 136-140; a single drive keeps "Drive check!"). The fight voice base getter 0x14016c050 reads slot 1 (character 1's base) for characters 58+ (cmovb at 0x14016c12a), so the card voice rows (`fight_cardlink.tbb` section 2 unit ride lines, `fanchars` `ace_lines`) and the premium ride / ability link cut-in voices of every fan fighter 58+ played nothing: slot 1 of the call's own table now gets the fighter's key (self test "fight voice base 72"). Needs `fanchars.py build` for the ride lines.

v10.6.82: the CPU FIGHT screen's REPLAYS button is drawn by the game itself (`cpubutton.c`, section "CPU FIGHT REPLAYS button" below): the game's header plate, keyboard F8 key and font, inside menu::CpuFight's draw, left of the screen's Standard / Vintage plate; place from `vgdd2_ui.ini` (game folder, read again on save) when it exists. replay.c's overlay button stays only as the fallback.

v10.6.76: a bind done by an ability a card GIVES counts as the receiving unit's effect (`grantbind.c`, no new numbers, no new hook). Exorcist Mage, Dan Dan (BT12/029) gives "Dungaree" units an AUTO that binds the top card when they are placed on VC / RC; it is encoded as Dan Dan's own AUTO (events 119 / 120 filtered on the placed unit), so the bind act's whole-fight "bound by" records (type 0x14, hist+0x2640, written at 0x1400e39e8 -> 0x1400c7bb0 -> history_append with a copy of the resolving ability's card at record +8) named Dan Dan. Sealed Demon Dragon, Dungaree (BT08/008, S08) reads them through zone 0x89 "cards bound with this card's effect" (target_collect case 0x89 0x1400b476d: source live card = this card, not moved since, card now in the bind zone), so its CONT -2000 stayed on and its ACT cost could not pick that card (user 2026-11-10). dzbt11_e1.c's bind act detour now notes the store count before the game's code; each type 0x14 record added with a granter (table g_gb_granters: 14229) as source gets the resolving ability's triggering card (trigger records game+0x6B0+0xD80+0x1818, record 0, same player) as source: its snapshot if current, a fresh record if the card is on VC/RC with a newer version, the old snapshot if it left the field. Byte checks at 0x1400e39da / 0x1400c7b69 / 0x1400b47b4 / 0x1400b47cc (off + logged on a mismatch).

v10.6.77: the EXTREME format (`exfmt.c`, user 2026-11-10: "premium (mix vintage and standard cards) but with no nation and clan restriction", then "Remove ride deck from extreme format"). An Extreme deck is a Vintage deck record (50 cards, first vanguard slot, no ride deck) that may hold any Vintage card and any Standard card of any nation; the game's deck check never looks at a card's regulation or nation, so it is a legal Vintage deck to the game. Added rule: at most 1 over trigger (deck check + editor problem 13 through sealed.c's problem-list detour). DeckMenu popup "{Vin} Create New (Extreme)" (after Vintage Create New) -> the game's Vintage editor, whose owned-card list (0x14035C760) is run for Vintage and for Standard with every nation and merged; the save marks it (+0x1FC 0xE77EE701, codes {0xE77E, 0xE701}) and gives a Standard first vanguard's nation; deck list tab EXTREME at the end of the Vintage group (18 tabs, tiles 41 px). Where a deck may be used goes by its cards (a Vintage record with a Standard card): DECK BUILD, CPU fights, story and EXTREME rooms yes; Free Fight, Rank Fight, D Skill fights and other rooms "Cannot Use" (deckmenu_ctor 0x1402059C0 and selected_deck_usable 0x14028C3F0 entry mid hooks tell the caller); a Standard record with Vintage cards / several nations is refused online. Fights with an Extreme deck run Standard rules: replay.c's fight_setup detour sets FightSetup +0x524 = 1 (RE of all 28 g+0x6A4 readers in exfmt.c's header); each deck is set up by its own record (no ride deck, first vanguard from the slot); per Vintage card: Forerunner event 330 (mid 0x14033B0AD), the Vintage "any clan" path of the clan filters (mid 0x1400B2091, 0x14011C5C1), Vintage trigger icons (mid 0x1401C07DC, 0x1401C08AA); the Extreme deck's tokens are created (mid 0x140136F8D, rows by its cards' nations via sealed.c); the CPU's Lua GetRuleKind answers its own deck's regulation (mid 0x140174D84). Trigger power stays printed (Vintage +5000). Rooms: Fight Regulation 6th item EXTREME = VINTAGE + replay flag on + host lobby key `dd2fan_extreme` = "1" (mid 0x14003F0D3 in net_server_update; create window reset mid 0x140218AC6); Room Info shows EXTREME. 11 mid hooks. Not covered: the room list before joining shows VINTAGE; older engines see a plain VINTAGE room; the options trigger table has no stand row.

v10.6.65: the v10.6.62 Miqdard detour (`miqdard.c`: retire test 0x140115110 skipped statuses 162 / 58 while Dragritter, Miqdard DZ-SS11/001 #1 resolved) is removed. By the official ruling the game's own interaction is correct: putting a unit from the field into the drop is a retire (CR 7.18.2), so a unit Destined One of Protection, Alden (DZ-BT04/010) made "cannot be retired by your opponent's card effects" stays on its RC (user 2026-11-07). No other change.

v10.6.66: Vintage One Clan decks and rooms (`clanfmt.c`; user 2026-11-07: from BT16 on a Vintage deck may only use one clan). Deck list, empty cell: the popup gets "{Vin} Create New (One Clan)" after the game's Vintage Create New, then asks for a nation and a clan (only clans with a Vintage card in the card data; the nation rows are deck_menu section 0x11, the editor's own clan table) and opens the game's Vintage editor locked to that clan: its card list (the owned-card list 0x14035C760, detoured) keeps only that clan's cards. The deck is marked at record +0x1FC (u32 0xC1A0 << 16 | (clan ^ 0xA5) << 8 | clan; a field the game zeroes and never uses, inside the 0x250 bytes every copy moves) and the mark is written again after each editor save (0x1403693E0 detoured: the save builds a fresh record). v10.6.71: the deck list rebuilds every record from its recipe after a save / copy / move (decklist_sort 0x14036D980 -> recipe_to_record 0x1402855F0), which never writes +0x1FC, so the lock was lost at the first save; the save now also writes the problem codes [28..29] = {0xC1A0, (clan ^ 0xA5) << 8 | clan} (record +0x248), which survive, and cf_deck_clan reads either. Decks made before v10.6.71 have no lock left (none kept it in the library history). To the game a One Clan deck is a plain Vintage deck everywhere (lists, CPU fights, rooms, replays). The deck list has a 16th tab ONE CLAN (tiles 48 high instead of 52 to make room). Room Fight: Fight Regulation has a 4th choice VINTAGE (ONE CLAN) = VINTAGE with the room's unused "Replay Watch Permission" flag off (RoomCreateWin +0x876A -> lobby room_watchingreplay "false"), so no game code sees a new regulation number; in such a room's deck picker (DeckMenu noted at 0x140223A47) a deck whose cards are not all of one clan fails the deck check (0x140284DD0 / row refresh 0x14036D3F0 detoured) and shows Cannot Use (marked or not: the rule is about the cards). Room Info shows row 5 as "One Clan Decks" ON / OFF (text_fixes.json relabel; `je` at 0x140226D5E NOPped, value 0x140227199). The create window shows VINTAGE (ONE CLAN) through privhands.c's value hook. 13 hooks (4 detours, 8 mid hooks, 1 patch); all deck hooks or none, all room hooks or none. Not covered: Ranked / Free Fight matchmaking, Local Fight rooms without a Steam lobby (no restriction there), English names only. Rebuilt 2026-11-07 ~16:25 (still v10.6.66, DLL 9b759328; first build 85e46670 = backup/dinput8.dll.v10.6.66-first) with the clans a card may be in (cf_card_mask, used by the editor list and the room check): its own clan, "also belongs to" from its JP text ({CONT} ：このカードは《X》にも属する: BT09 Blaster Blade / Dark Spirit are Gold Paladin too), and the Clan Fight exceptions (user): a card named "Blaster Dark" (JP name) may be in a Royal Paladin deck, a Reverse unit (Cyrillic Ya in quotes in its JP name, e.g. BT12/003) may be in a Link Joker deck. A deck is one clan when some clan is allowed for every card.

v10.6.63: cards "regarded as" another card with no zone count toward that card's copy limit when building a deck (`deckname.c`, no new numbers): the card name getter 0x140276940 is replaced and answers its four deck-count callers with the regarded card's name. See "Regarded as" cards share the copy limit below.
v10.6.64: "the drive becomes N" (action 188, Dimensional Robo, Daicrawler D-PR/1441) is a set value and the D-Legion drive step is guarded (`legiondrive.c`, no new numbers): card_drive 0x140116af0 reads a card a 188 effect set this turn as N + the drive statuses appended after it; in the drive step a D-Legion leader on VC is the attacker and may drive check where battle_attacker 0x14014df00 / 0x140117fc0 said no, and an attached mate counts with its leader's drive. Every correction and every D-Legion drive count is written to vgdd2_engine.log ("v10.6.64 ..."). Players reported no drive check after Daiyusha's restand in live fights; replays always gave drive 1, so the cause was never seen and this fix is not proven.

v10.4.5 / v10.6.4: Bomb circle badge. The field view (0x14034eac0) draws a badge + count on circles with Dragontree markers (count 0x140126d00, badge model at 0x14034ef27, count text formatted at 0x14034f09c); for a circle with a Bomb and no Dragontree marker the count says 1, the Dragontree model is skipped and the count text becomes card-text icon 51 (the user's explosion icon, icons/icons.json + build-icons) + the count. The Bomb card keeps its own art.

v10.4.6 / v10.6.5: the Bomb badge is the icon itself, no count (one Bomb per circle). v10.4.5 put the icon tag into the count text, but the 3D count font has digits only ("00031"). Now the count text is skipped (mid hook 0x14034f0a1 resumes at 0x14034f100) and sprite 245 of the card-text sheet 0xd (badge code 51, normal size) is drawn the way 0x1402c6920 draws 3D text: [ctx+0x3808] = 1, push (count text matrix at rsp+0x50 with its translation moved to the badge model point [rbp], x diag(0.01)), sprite_draw(flags 1, centred on the sprite pivot, scale 1.6), pop ([ctx+0x1804]--), restore. Without the sprite (build-icons not run) nothing is drawn.

v10.4.4 / v10.6.3: action 444 = remove this Bomb (the resolving ability's card, handed to the game's removal, action 164). The Bomb's own AUTOs used action 164 on "this card" (0x230000), which finds nothing for a card on a marker position: the Bomb stayed (user test on v10.4.3). The Bomb card's face is now the user's explosion icon, so the marker card lying on the circle shows it.

v10.4.3 / v10.6.2: a Bomb belongs to the side it is on. A card keeps its owner at +0xC and the player whose zones hold it at +0xE; card_owner 0x140117590 returns +0xC, and the game finds a card's lists, view and zone through it (removal, the "skill activated" view refresh). A Bomb on the opponent's circle was looked for in its owner's lists: removing it crashed (2026-10-26 22:59, 0x14033f310 with a NULL card object, while the Bomb's own AUTO activated). card_owner is replaced (unchanged for every other card; a Bomb answers +0xE), Bomb abilities skip the activation animation (the game's own no-animation path, state 6), and 0x14033f310 answers "token zone" for a missing object instead of crashing.

v10.4.2 / v10.6.1: card query list guard (in `markers.c`). The game's query_zone_cards 0x14011c870 appends matching cards to the caller's result list without checking its capacity (most lists hold 184). Query zone 0x29 (all of a player's cards, asked by many screens and abilities) wrote past the list once a player had more cards than that, token-zone tokens included: the D-IB01 Bombs (30 in token row 0 = every deck) pushed Stoicheia decks (110 tokens) over it and the game crashed (2026-10-26, two dumps, write at 0x14011ca83). Mid hooks at both append sites (0x14011c996, 0x14011ca78) now skip the card when the list is full; the Bombs moved to the Brandt Gate token row (row 3, 16 each). Keep token rows small: a deck gets row 0 (54 token-zone cards) + its nation's row.

v10.4: Bomb markers for the user's fan set D-IB01 (`markers.c`, `cards/d_ib01/`). The Bomb (D-IB01/T01, id 11010) is a marker like Dragontree: the fight creates 30 per player in the token zone (spec "token", table/fight/fight_token_card.tbb) and action 221 puts one on a circle. New: select place 30 = "one of your opponent's RC with no Bomb marker" (the place query is pointed at the other side and tagged; the per-circle check 0x140120060 then also needs "no Bomb there"); events 478 "a unit was put on a circle with your Bomb marker" (RC placed events 0x140315350) and 479 "at the end of your opponent's turn a unit is on a circle with your Bomb marker" (after event 70), fired to the Bomb's owner with the unit as the event card AND to the Bomb card itself (event core 0x140313200 -> per-card dispatcher 0x140314d10; marker lists are not among the zones the game visits), whose own AUTOs remove it (action 164); condition 1008 (Bombs on your opponent's circles vs `count`), dynamic number 134 (5000 x them), action 443 (remove up to `amount` of them). Not tested in game yet.

v10.6.20: the fighters see who watches them (section "Live spectating", WATCH messages): "Spectating (X)" under
the opponent's avatar, a click lists the names. While watching live, R / Ctrl+R do nothing (a restart replays the
fight from the start); the bar's letter keys ignore Ctrl / Alt combinations (the game itself reads the keyboard
through DirectInput, where R is a stick direction that does nothing visible in a fight). Faster seeks (measured:
~1 ms a logic step, 26-44 steps per 30 ms turbo frame, ~150 steps = 2.5 s of animation per decision): turbo frames
150 ms (100 ms while watching live, so the room still gets ~8 drawn frames a second); every fight::FightAnimAct*
(shared update vf28 0x1400f6bb0, detour 15 bytes) is updated up to 8 times a step during a seek, until it or its
node (+0xe8) is marked dead (+0xca / +0xcb), except RideVanguard / StrideVanguard / PersonaRide (they call the
BGM picker 0x140123f90, which can draw the rules RNG stream A); the trigger check's own timers (TriggerUI state
6: +0x188 -> 30 and its skip flag +0x19d; state 7: +0x180 -> 1 after update 20; state 9: update counter -> 39) and
the phase banner (PhaseChangeUI 0x1400cced0, +0x170 -> 0 unless +0x16c) are cut. Logic acts count no frames of
their own; they wait on anim_busy 0x14034aa60 (blocking acts, unsettled cards), the phase banner and the trigger
UI (research: session ee2a8069 scratchpad spectate2/seek_speed.md). The seek log line counts the extra act updates.

v10.6.17: browsing really works: the field cursor has its own "on" byte (+0x5908 +0x10) that the game sets only
when it opens a request for the human, so v10.6.16's spectator had a live controller (the "Detail" prompt) but a dead
cursor; it is now switched on with the controller and kept on while the fight runs. Faster seeks (rewind, VIEW,
catching up): inside the running replay fight a frame runs up to 1000 logic steps, stopped after 30 ms by a new hook
after each step of the game loop (0x1403c87c1), at least 16 as before; the bar shows "... NN%". A trigger check
(drive / damage check) waits ~20 DRAWN frames (FightTriggerUI state 10: presented frames > submitted + 10; states
11/12: until its CommonCharaRes resource is unloaded, freed after another 10 presented frames), which no number of
steps shortens: during a seek those two waits are skipped (state 10's target set to INT_MIN, states 11/12 sent to
idle state 2; the trigger's effect is decided by FightActPhaseTriggerCheck, not the UI), and voice_wait_busy
0x14016c350 (waits while a voice line plays; 14 callers) is replaced by an exact copy that says "not busy" during a
seek. A spectator's zone lists (drop, soul, damage...) could not be closed in v10.6.16: they open view-only
(FightCardSelectUI +0x5cf4 == 2) and close through ui_decide with its "view" flag, which the decide guard blocked;
that call is now let through (see the guard table). The first v10.6.17 build tested the wrong object for "the fight
is running" (see "Browsing the field"): the cursor went off after the start and the turbo never ran.

v10.6.16: spectators can look around (sections "Browsing the field" and "Live spectating"): in a replay or a live
watch the fight's own cursor works (arrow keys / mouse): the camera follows it, the card detail panel shows the card
under it, the bottom player's hand rises when the cursor is on it, zone lists (drop, soul, damage...) open. Guards
keep it view-only. Pause now stops at the next decision with the fight still running, so a paused position can be
browsed. VIEW (button / V) switches a live watch to the other fighter's side at the same decision; LIVE FIGHTS
lists each fight once, with its table. Rooms can hold 2-6 players (3 tables): the creation window's Capacity
popup offers 2..6. More is impossible (every network structure of a room has 6 member slots).

v10.6.14: live spectating for Room Fight (`spectate.c`, section "Live spectating"). Room members who are not seated get LIVE FIGHTS on the room screen and watch a table's fight as it happens, with the replay controls; fighters stream their recording over the room hub (message kind 0). Everyone in the room needs the engine. Pause during a live watch stops at the next decision instead of freezing the game (the room's network must keep running).

v10.6.13: review fixes for the replay controls: nothing is handed out while paused (a seek that ends mid-frame stopped one decision late), a seek ends at the end of an unfinished recording, a restart checks the fight afresh, greyed-out buttons are not clickable, and a replay whose decks hold a card id this game does not have (card_data_has_id 0x140049140) is refused instead of played.

v10.6.94: replays of fights against EASY decks (the game's rigged trigger checks now also run in a replay: hook 0x140136050, `replay.c`) and trigger markers 0x103 / 0x104 "another card" (BT13/009 Danielle); see the last section.

v10.6.12: replay controls (`replay.c`, section "Fight recording and replays"): pause, 1x / 2x / 4x, next decision, next turn, previous turn and restart in the replay bar (keys P, N, [ / ], R, F). Rewinding restarts the replay fight without leaving it (result screen skipped, the CPU FIGHT builder called again) and fast-forwards at 16x with cut-ins, effects and voice off. Replays recorded with other card data now play with a warning instead of being refused.

v10.6.11 (D-Legion, official Q&A on a dominated D-Legion): the legion power is a rule, not an ability: while the leader is the attacking unit (0x14014df00, the game's own "during the battle this unit attacks" test) the mate's marked status 141 adds the mate's live power; Daikaiser's old CONT row (#4, number 133) now adds 0. So the Oboro crest's "lose all CONT and AUTO abilities" no longer drops it. Domination follows the partner (CR 7.39.1.4): the card flag setter 0x1401198c0 is replaced and a D-Legion partner gets the same dominated flag (0x1000), so Mukuro + the crest give both units +5000 and take both units' abilities (13000+5000 + 13000+5000 = 36000). A dominated mate still goes to its owner's soul.

v10.6.9 (D-Legion): the mate's abilities stay its own. The attach no longer gives the leader the mate's abilities (its status 142 records are dropped from FightActAppendAdditional 0x14032b9c0 before they are added); the mate's own AUTO abilities may trigger although it is attached (trigger gate 0x14011a3f0); the mate is an attacking unit too, so the attack declaration's "this unit attacks" and the close step's attacker events are fired again for it (by call site), except when the leader is dominated (card flag 0x1000): then the leader attacks alone and nobody gets the mate's abilities. Leader and mate stand and rest together (CR 6.4.4: card_stand 0x1401197f0 / card_rest 0x140119780 replaced), and the mate takes the leader's state when it joins (6.4.1.3).

v10.3: D-Legion units lose their persona ride icon (Daikaiser's text: "those cards lose their persona ride icons while they are D-Legion"). card_has_persona_icon 0x1402775c0 is replaced; for the callers that ask about a live card (condition 327 "you have a vanguard with persona ride" = Primordial Heartblaze, persona_ride_check, the query filter) a D-Legion leader or its mate has no icon. Since the game's persona ride needs the icon on BOTH the new card and the old vanguard, riding over a legioned Daikaiser is not a persona ride either.

v9.5: riding over a D-Legion leader no longer asks "call Daiyusha?": the unattach act (FightActUnattach, state 1 at 0x1400e3144) gives the mate the soul as its destination, so the game skips its circle prompt (before, the prompt appeared and the mate went to soul anyway).

v9.3/9.4: cost place 62 = "different cards from the other cost parts of this step": the game asks every cost part at once and let one card pay two parts (Daikaiser's D-Legion cost with two cards); with 62, a repeated card makes the game rebuild the requests and ask again (FightActAbilityCostPayment 0x14031eaf0, before it copies or pays anything). A front trigger powers both leader and mate (both are front-row units); v9.3 skipped the mate, which the user said was wrong, so v9.4 leaves the front trigger alone.

v9.2 also draws above the Refresh Rate option: the option (30 or 60) is applied at every startup and overrode the draw rate `modtool.py set-fps` writes to scene_setting.json; a mid hook on its 30/60 choice (0x140083b02) keeps the configured rate when the option says 60 (installs at the default 60 are unchanged, 30 stays 30). From the "Nebula Knight's Path" session.

v10.4.1 / v10.6 (`display.c`): full screen works again with a draw rate above 60. Since v9.2 the game started borderless every time: the draw rate is also queued as the swap chain's refresh rate (0x140466220, run on the draw thread as a ResizeTarget), which vanilla never changes at startup (the swap chain is created at 60 Hz, 0x1403a377c). With 120 that ResizeTarget raced the main thread's SetFullscreenState (0x140466050), which then failed, and the screen-mode switch (0x14050a090) fell back to borderless. While the draw rate is above the option, the refresh queue is skipped, and right before SetFullscreenState (same thread, the order DXGI wants) ResizeTarget picks a refresh the primary screen has: the draw rate if it is a mode, else the next higher one, else the highest above 60 (120 on a 60/165 Hz laptop screen -> 165). A failure is retried once at the old refresh before the game's borderless fallback. The target-size command after Alt-Tab (mid hook 0x140466649) keeps that refresh. Draw rate 60 or 30: nothing changes. The log says `draw rate 120: refresh queue skipped, full screen at 165 Hz`. Confirmed by the user on 2026-10-26 (game started full screen, screen at 2560x1440 165 Hz while it ran). On their machine the separate `full screen at 165 Hz` line (written only when display.c itself calls ResizeTarget) never appeared, so one of fs_set_refresh's quiet skips is taken (probably GetDesc already reporting the target refresh). The result is still right, so don't read a missing line as a failure.

v8: extra SHOP booster packs (DZ-BT09: 300 VP, DZ-BT tab). The shop loads one rate file per pack into one flat section list (packs 0-55 at 2p+k, shop_msg after them); a mid hook on the loader call (0x14023c11d) appends the rate file of each extra pack whose supply row exists, the rate-row / section-count accessors (0x14023bc80 / 0x14023bd10) read pack 56+j from sections 119+2j, and shop_buy section 0 gets a virtual row per extra pack (0x14023c1a0 / 0x14023c170 / 0x14023c180) only while the shop has loaded its rates, so without the DLL the pack simply is not there. Rate file, pack art and featured cards are data (`modtool.py build-packs`, "shop" in packs/packs.json). Also Minerva's high-rarity printings (9110, 9222, 9304) share her ride lock.

Without the DLL these values do nothing: unknown conditions fail, unknown events never fire, unknown
actions/zones/places/filters are ignored by the game's own code.

## Values (spec fields → meaning → cards)

| Where | Value | Meaning | Used by |
|---|---|---|---|
| step condition `kind` | **1000** / 1001 | "this turn" history: `subject` = history type, `subject_value` = query flags (1 your card, 4 source is your vanguard, 8 by an ability, ...; **+0x10000000** = the affected card has the same name as your vanguard), filter pairs on the affected cards, `count`/`count_compare` | 030, 032, 035, 057, 069 |
| | **1002** / 1003 | it is phase `subject` (1 stand, 2 draw, 3 ride, 4 main, 5 battle, 6 end); `subject_value` 0 either turn, 1 your turn, 2 opponent's | 045 |
| | **1004** / 1005 | THIS card has a history record of type `subject` this turn (like kind 139) | 020, 075 |
| | **1040** / 1041 | the triggering placement was onto an RC holding a unit that matches the filter pairs. UNUSED since package v13: it never matched in game; the game's own way is trigger event 324 + trigger filters on the replaced unit (DZ-BT02/087) | — |
| any condition / `cond_kind` | **1020** / 1021 | this unit is (not) in [Mental Pollution] | 021, 043 |
| | **1022** | it is your end phase | 001 |
| synthetic history types | **200** | your rear-guard retired during a main phase | 032 |
| | **201** | put into soul from RC during a main phase | 032 |
| | **202** | put on GC from the bind zone | 020 |
| | **203** | put from soul into drop | 069 |
| | **204** | your deck was looked at / searched / revealed | 035 |
| `triggers[t].event` | **470** | this unit became [Mental Pollution] during your turn | 071 |
| | **475** | your opponent discarded from hand by your card's ability during your ride phase | 039 |
| | **476** | beginning of your drive step | 008 |
| | **477** | this card was Soul Blasted for the cost of your card's ability | 059 |
| event high half | **0x101** | AND the event card is your opponent's | 046 |
| | **0x102** | AND by this unit's ability | 008 |
| | **0x103** | (v10.6.94) AND the event card is another card than this card (live cards compared) | - |
| | **0x104** | (v10.6.94) 0x103 AND this card is face up (damage-zone abilities) | BT13/009 |
| effect `action` | **430** | the targets become [Mental Pollution] (status 494, `duration` as usual) | 001 |
| | **440** | nullify the targets' "cannot be hit" effects (statuses they granted) | 008 |
| filter type | **100** | value 1 in [Mental Pollution], 0 not, 2 in it or your vanguard (zone 1, not an attached unit; fixed in v5) (selects, conditions, targets, trigger and history filters) | 001 |
| | **105** | same card name as a card in your order zone (put it last) | 083 |
| | 17 value **\| 0x8000** | NOT that trigger type (0x8005 = other than [Over]) | 008 |
| select `place` | **20-29** | the RC the unit in chosen-card slot N is on | 012 |
| cost `place` | **60** | one or more (minimum 1) | 026 |
| | **61** | any number (no maximum, minimum 0) | 067 |
| | **62** | its cards must differ from the other cost parts of the step (a repeated card: choose again) | 008 |
| dynamic number (`target_number`, `grade`, `count`, select `number` high half, power/shield/critical `amount`) | **130** | your rear-guards with "Nebula Knight" | 012 |
| | **131** | cards named "Toys Are Made for Children" in your order zone (table `named_counts`) | 004 |
| | **132** | 10000 × cards discarded for this cost | 026 |
| header `circle` | **20** / **21** | back-left / back-right RC | 080 / 048 |
| zone high | **0xF0** | your undercover gauge | 036 |
| zone low | **0xF1** | only if your vanguard has a clan icon | 018 |
| ride check | card id **8810** | can only be ridden by its own ability | 010 |
| Heartblaze Stride cost (v10.2, no spec value) | | the 16 G units of `cards/patches/heartblaze_stride.json` (cost layout: marker 0x10012, discard as option 0, "remove a Heartblaze (8818), zone 0x3300F1" as option 1): before their costs are checked or built (ability vf30 0x1400ac100) the step becomes the plain discard while the player has no Heartblaze in hand/drop or no clan-icon vanguard, so the game does not ask "Select the cost to pay" on every stride; back to the choice when a Heartblaze can pay | 018 |
| effect `action` | **441** | D-Legion: attach the chosen card (from the deck) as this unit's mate, with the game's own attach (Silhouette, action 263) | 008 |
| | **442** | record that this unit used D-Legion (once while it stays on VC) | 008 |
| step condition `kind` | **1006** / **1007** | this unit is in D-Legion / has not used D-Legion while on VC | 008 |
| dynamic number | **133** | the D-Legion mate's current power (power `amount`) | 008 |
| select `place` | **30** | one of your opponent's RC with no Bomb marker (v10.4) | D-IB01 |
| `triggers[t].event` | **478** | a unit was put on a circle with your Bomb marker (event card = that unit); also fired to the Bomb itself | D-IB01 |
| | **479** | at the end of your opponent's turn, a unit is on a circle with your Bomb marker (event card = that unit); also to the Bomb | D-IB01 |
| | **471** | a Bomb marker was removed from one of your opponent's circles (v10.6.53; actions 443 / 444, once per removal, empty event card) | D-IB01/002 |
| step condition `kind` | **1008** | the Bomb markers on your opponent's circles compared with `count` (`count_compare`) | D-IB01 |
| dynamic number | **134** | 5000 x the Bomb markers on your opponent's circles (power `amount`) | D-IB01/001 |
| effect `action` | **443** | remove up to `amount` Bomb markers from your opponent's circles (the game's removal, action 164) | D-IB01/004 |
| | **444** | remove this Bomb (the resolving ability's card; the Bomb's own AUTOs) | D-IB01/T01 |
| effect `action` | **445** | your World becomes Stray Garden (v10.6.6): status 495 on the targets (target 0x260001 = your player card, like Dark Night's action 34; from a CONT it lasts only while the CONT applies; no field visual / notice) | DZ-BT10/013 |
| any condition / `cond_kind` | **1009** / **1010** | your World is (not) Stray Garden (status 495 on your player card, read like kinds 26/27 via 0x140112a30) | DZ-BT10/015 037 062 105 108 109 |
| | **1011** | it is your turn (turn player = owner of the ability's card, in any zone) | DZ-BT10/042 101 |
| | **1012** | this unit intercepted (live card +0x5C bit 0x100: set by FightActIntercept state 4, cleared when the card changes zone) | DZ-BT10/031 |
| `triggers[t].event` | **480** | this card was revealed from your deck and put into your hand by the ability of your card (E1, `dzbt10_e1.c`): fired after the put-into-hand act (actions 10/11) for each card the same ability revealed from the deck; the trigger filters test the ability's card | DZ-BT10/062 |
| | **481** | your vanguard (a D-Legion mate too) was chosen by the ability of your card in your order zone (E1): fired after the game's 359 to all of that player's cards (drop included); trigger filters test the choosing card; test the vanguard with a step condition on zone 0x2E0000 | DZ-BT10/021 |
| | **482** | this unit was retired from GC by an ability, matched by the game's own case 301 ("retired from RC by the ability of your vanguard": grade compare in the event high half, trigger filters on the source), so 301 + 482 joined by OR = from RC or GC (E1) | DZ-BT10/002 |
| | 483-489 | reserved (E1), never match | |
| filter 8 (keyword marker) | **42** | [DressBoost]: a card with the ability gets a hidden keyword-only CONT row with keyword 42; Bhakta's "boosted by a unit with [DressBoost]" = event 54 + trigger filter 8 = 42 (event 54's source is the booster). Data convention, no engine code (40 = [Happy Toys], 41 = D-IB01 Upgrade) | DZ-BT10/043 |
| step condition `kind` | **1025** | "this turn" history like 1000 (`subject` = record type, `subject_value` = query flags), but the filter pairs (up to 3, e.g. filter 2 name part + filter 18 grade >= N) test the SOURCE card: the snapshot of the card whose ability did it, taken at that time (query block +0x20, matcher 0x140150910). Type 7 + flags 0xD = the game's kind 169 + "that vanguard was grade 3+ / had the name" (v10.6.7, `dzbt10_e4.c`) | DZ-BT10/019 |
| | **1026** | the same test on this AUTO's trigger records, like the game's kind 289 (type 5 + flags 0xD = "this unit was placed by your vanguard's ability": for event 2 the game records any placement during an ability, hand included, with the effect source as source) + source filters; false without trigger records (CONT, `cond_kind`) | DZ-BT10/031 |
| effect `action` | **458** | the targets get the trigger effects their owner's vanguard gets: status 504 (CONT or AUTO/ACT). The status sum hook (0x1401128a0) adds to power (kind 1) / critical (kind 2) sums of a card with an active 504 the active trigger-effect statuses (source type +0x18 = 3: critical/draw/heal/stand/front/over triggers, over-trigger additional effects, effects carried over by action 403) of that kind on its vanguard (the leader of a D-Legion), live | DZ-BT10/016 (#4, the Plant token's granted CONT) |
| select `place` | **31** | an RC in the same column as the triggering unit (v10.6.7 E2, `dzbt10_e2.c`: the game's place 3 with the triggering unit as reference; none if it left) | DZ-BT10/092 |
| selector zone low | **0xF2** / **0xF3** | same column (any row / back row only) as the unit stored in action-174 slot 0 of this resolution (E2; match nothing if empty or not on RC) | DZ-BT10/024 |
| effect `action` | **450** | status 498 = the opponent's RC this unit also battles when it attacks a vanguard (E2; amount = circle position, e.g. dynamic 137): hook 0x140141060 (attack result fill: result, attacker, **booster** (NULL = no boost), attacked list) puts that RC's unit in front of [VC], as the game's status 128 does, unless the game's "cannot be attacked by" test 0x140118ca0 refuses it. v10.6.7-v10.6.58 took the booster for the target and never added the unit (fixed v10.6.59) | DZ-BT10/028 |
| dynamic number | **137** | position of the circle chosen in this ability (E2): game+0x6B0+0xD80+0xC12 (select mode 3 = request kind 0x13), else the last entry of the circle list +0xBC0 (every circle select, e.g. mode 0x15 = kind 0x1E; read only +0xC12 before v10.6.72, so Schenheit got 0) | DZ-BT10/028 |
| cost `place` | **63** | two or more, up to `amount` (E3, `dzbt10_e3.c`; amount -1 = no maximum; min at req+0xC, 'up to' flag req+0x285) | DZ-BT10/001 |
| | **64** | any number (0+) of THIS unit's plant gauges (E3; with Granfia's zone 0x4f0001 + cost type 32: gauge cards linked to the paying unit) | DZ-BT10/T01 |
| any condition / `cond_kind` | **1019** | cards paid for THIS activation's cost compared with `count` (E3; subject = cost part + 1, 0 = all parts; recorded by the cost payment hook per card and turn) | DZ-BT10/001 |
| dynamic number | **139** / **140** | cards paid for this card's last payment this turn / 5000 x that (E3) | DZ-BT10/001 T01 |
| effect `action` | **454** | status 500: this unit's original AUTO abilities' [EB] cost is reduced by `amount` (E3; the EB twin of the game's action 195 / status 0x61, applied in cost setup) | DZ-BT10/023 038 |
| cost selector zone high | **0x5E** | your RC + drop as a "choose N" COST (v10.6.8, `dzbt10_fixes.c`). The game puts 0x5E in its "all cards in these zones" family (sub_1400b4cd0 -> cost request +0x28E: the cost UI fixes the selection, so an amount-1 cost took the leftmost rear-guard); its only real use is an effect target (DZ-BT03/067), and that check is only called for costs, so the engine clears 0x5E's byte in its table (0x1400b4d5a). RC + soul is 0x14 (no change needed) | DZ-BT10/010 |
| shop (no spec value) | | extra shop packs `g_extra_shop`: 56 DZ-BT09 (300 VP, tab 4), 57 BT10 (200 VP, tab 9), 58 DZ-BT10 (v10.6.6, 300 VP, tab 4); supply row 59 = CUSTOM is a filter tile only | packs.json |
| `triggers[t].event` | **540** | this card is bound by the ability of your vanguard, from any zone (v10.6.30 DZ-BT11 E1, `dzbt11_e1.c`): fired by the bind act (FightActBind state 3 0x1400e34e0, detoured) for each bound card where the game fires 407/409 (effect source on its VC); matched with the game's grade test of event 431 (grade compare = event high half, trigger grade on the source), the trigger filters on the source, "this card" (same live card) and "the source is this player's card". v10.6.42: on a match a card bound FROM THE FIELD gets the game's own left-the-field snapshot bump (trigger_check_ability 0x140313bbe, as for 431: AUTO record + event copy instance +1), so "this card" (zone 0x23) finds it in the bind zone; before, Selivant bound from RC paid SB1 and called nothing | DZ-BT11/011 |
| | **541** | your card is bound (any source, costs included): fired for every card the bind act bound, to its owner's cards (drop included); trigger filters test the bound card (E1) | — |
| | **542** | your card is bound during your main phase: 541 on the owner's turn in the main phase only (E1) | DZ-BT11/047 |
| | 543-549 | reserved (DZ-BT11 E1), never match | |
| | **550** | this card was put as an AutoMOD gauge (E2, `dzbt11_e2.c`): fired from the history record type 0x59 that FightActPutGauge's finish 0x1400ecf60 writes for each AutoMOD gauge, to the card's owner; event card = the gauge card, source = the card whose ability put it (trigger filters test the source); subject "this card", like the game's 392 for Regress | — |
| | **551** | the same AND by an original {ACT} of your vanguard (source = the owner's card on VC, the ability an ACT and one of its card's original abilities, 0x140118e30); trigger filters on the source, e.g. 2 = 151 + 18 = 3 | DZ-BT11/029 088 |
| | **552** | this card was placed on {RC} or {GC} from an order zone (previous position 17 / 24 / 25, the game's test 0x140127720), fired after the RC placed events (markers.c) and the GC placed events (hook 0x140315fd0); subject "this card" (E2) | DZ-BT11/028 |
| | 553-559 | reserved (DZ-BT11 E2), never match | |
| | **560** | your damage check revealed a card, any card (E3, `dzbt11_e3.c`): fired right after the game's 322 (whose case takes trigger units other than heal only) with the checked card as the event card; matched by 322's own subject handler 0x1402d7aa0, so trigger filters test that card (17 \| 0x8000 = NOT a trigger type) | DZ-BT11/EX03, DZ-BT09/EX08 |
| | 561-569 | reserved (E3), never match | |
| | **580** | this unit is retired from a FRONT ROW {RC} by the ability of your vanguard (E5, `dzbt11_e5.c`): the game's 301 re-fired by the event core hook when the retired unit's record shows position 3/4, matched by the game's case 301 (grade compare in the event high half, trigger filters on the source) AND that position | DZ-BT11/043 |
| | **581** | your other unit is returned to hand from an {RC} in the same column as this unit (E5): the game's 124 re-fired when its record shows an RC, matched by case 124 AND the game's column test 0x140126260 | DZ-BT11/066 |
| | **582** | this unit was put on {GC} from an {RC} = any move to GC (intercept, an ability's move; not a call from hand) (E5): the game's 6 re-fired when the placement record is on GC with an RC as previous position, matched by case 6 | DZ-BT09/EX10-EX14 |
| | 583-589 | reserved (E5), never match | |
| step condition `kind` | **1050** | declare a card name (v10.6.43, `declare.c`): forget the last declaration and sort this player's deck list by card id, so the select that follows does not show the deck order (top card). Always true | EB07/004, EB07/014 |
| effect `action` | **520** | the selected deck card is the declared card; the deck list goes back in its real order (`declare.c`) | EB07/004, EB07/014 |
| step condition `kind` | **1051** | the deck is back in its real order (also when nothing was chosen); always true. The step then reveals the top card (action 8, which `declare.c` notes) | EB07/004, EB07/014 |
| step condition `kind` | **1052** / 1053 | the card revealed by the last action 8 has (not) the declared card's name (names as the card-name table has them) | EB07/004, EB07/014 |
| trigger `event` | **590** | your opponent's rear-guard is locked due to an effect from one of your cards (v10.6.44, `bt12_e1.c`): fired from FightActLock's lock tick (update 0x1400eaaf0, detoured) per locked record on RC, to the opponent of its owner with the resolving card's record as the source (as the retire act fires 328); dispatched as the game's 328 (source = your card, filters on the source, event card = opponent's) + the card was on RC | BT12/063, 068 |
| trigger `event` | **591** | your other unit is placed on VC in the same column as this unit (v10.6.44): after the game's 119, dispatched as 119 + this unit on RC + the game's column test (only the back-centre RC shares the VC's column); trigger filters on the placed card | BT12/021 |
| select / condition / trigger filter type | **130** | value 1: not the attacking unit and not its booster (battle_attacker + the attacker's active boost status kind 3); value 0: is one of them; outside a battle every card passes value 1 (v10.6.44) | BT12/009 |
| effect `action` | **530** | repeat: if the card chosen by select 0 of THIS step is now on RC (= called), the ability continues at step `amount` (2 or more, not after this step) - the effect context (game+0x1430: +0 ability, +8 step) is noted and the activate_next_step detour (0x14031ae80) sets the activation act's step (+0xD50) to `amount` - 1; at most 8 repeats per activation; give it a target that always exists (e.g. 0x210000) so the effect runs (v10.6.44) | BT12/002 |
| effect `action` | **900** (was 560) | (ours, v10.6.78; 900 since v10.6.89, `nounlock.c`) your opponent's locked cards are not unlocked in their next end phase (the end-phase unlock act skips them) | BT15/000 #1 |
| | **901** (was 561) | (ours, v10.6.87, `winaction.c`) you win the game: the opponent's fighter gets the game's lost flag (+0x99E0, what set_lost 0x140136720 writes) and the end reason g+0x33CE as the rules judge writes it (1 / 8 from player 0's side); the fight ends as after a surrender. Give it a target that always exists (0x210000) | BT15/000 #0 |
| | **902** (was 562) | (ours, v10.6.87, `facedown.c`) the targets' next RC placement this turn fires no placement events (markers.c rcplaced_hook skips 0x140315350 once) = put on RC, not called; put it right before the action 4 on the same list | BT15/031 |
| | **903** (was 563) | (ours, v10.6.88, `redirect.c`) the target (a chosen rear-guard) becomes the unit being attacked: the defender's attacked record in the battle (game+0x6B0+0x60, list +0xBC8; its vanguard's, else the first) is refilled from it (record_fill 0x140119920) and the Guard additionals (kind 4 = the guardians' shields, which the hit check reads through power 0x1401173e0) on the defender's other attacked units are copied to it, the originals set to kind 0. The attack arrow is not redrawn | BT15/032 |
| trigger `event` + marker | **242** + 0x101 | (v10.6.81, `unlocktarget.c`) the game's "a locked card is unlocked" for an opponent's card, only during the opponent's end phase; the unlocked unit is noted for the card ("that unit") | BT13/007, S07, 081 |
| step condition `kind` | **1062** | a unit noted at this card's event 242 can still be reached (same circle, same card, not locked again; before the unlock flips it, its version still matches) | BT13/007, S07, 081 |
| effect target | **0x2e0000** with action **174** / 15 / 242 | 174 (remember): every reachable unit noted for this card's unlock this turn (then select zone 0x3F = choose one); 15 retire / 242 lock: the oldest noted unit, its note used up | BT13/007, S07, 081 |
| trigger `event` | **900** | during your turn, your opponent's card is put into his or her bind zone (v10.6.81, `oppbind.c`): fired per bound card from the DZ-BT11 E1 bind listener to the turn player; trigger filters on the bound card. 901-904 / 908 / 909 reserved, never match (905-907 / 910: `otherev.c`, v10.6.95) | BT13/050 |
| (no spec value) / the game's action **226** | trigger check | (v10.6.95, `eb09.c`) the trigger check's effect state (8-13) becomes 0xe (no effect) while the checked card's owner is not the turn player and the turn player's vanguard is Dragonic Nouvelle Vague (card ids in the file): vtable patch FightActPhaseTriggerCheck +0x128; the game's action 226 (trigger effect run as an ability) does nothing under the same test (fallback) | EB09/001, S01 |
| step condition `kind` | **1060** | this unit's critical (live) compared with `count` (`count_compare` 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=, as 1008) (v10.6.95, `eb09.c`) | EB09/003, S03 |
| effect `action` | **904** | `amount` N (0-7): the effect's player used battle slot N in the current battle (turn + battle number); needs a target that exists (v10.6.95, `oncebattle.c`) | BT14/004, S04 |
| step condition `kind` | **1063** | `count` N: battle slot N of this player was NOT used in the current battle ("this ability cannot be used for the rest of that battle" for rows many cards hold a copy of) | BT14/004, S04 |
| trigger `event` | **905** | another of your units' attack hits a vanguard: the game's 307 fired again, dispatched as 307 + the event card is not this card (v10.6.95, `otherev.c`) | BT14/056 |
| | **906** | another of your units is placed on RC from the soul: the game's 395 fired again, as 905; NOT fired in this build (no row, `OE_FIRE_906_910` 0: use marker 0x103 + 395) | none (BT15/078) |
| | **907** | your card is put into the drop zone from your soul: the game's 192 fired again; the event card is the holder's player's + the trigger filters on it | BT14/069, BT14/072 |
| | **910** | your unit is placed on GC from your hand: the game's 283 fired again, dispatched as 907; NOT fired in this build (no row, `OE_FIRE_906_910` 0) | none (FC02/013) |
| select / condition zone low | **0xF6** | the same name as the FIRST card chosen in select 0 when it chose two or more cards, else nothing (the game's 0x1f = the LAST one) (v10.6.95, `namesel.c`) | none now (BT14/019 until the review) |
| | **0xF7** | the same name as ANY card chosen in select 0 (one same-name criterion per chosen card, joined with OR as the game's 0x1f joins its one); nothing chosen -> nothing (v10.6.95 review, `namesel.c`) | BT14/019 |
| effect `action` | **909** | `amount` N (0-7): the effect's player used turn slot N this turn; the first target's live card is noted with it (v10.6.95, `approxfix.c`); every card that marks the slot in a turn is noted (Gadriel fix) | EB09/002, S02, BT13/048 |
| effect `action` | **910** | the effect's player gets an additional turn (ours v10.6.149, `extraturn.c`): calls retail Liael=Odium's push 0x140090f50 (FightAbility_DZ_BT05_005_03 vf39, state 0) onto the FightMgr TURN_DATA queue g+0x3400; the turn change 0x1400d9fe0 pops it instead of passing the turn. Give it a target that always exists (0x210000) | G-TD01/001 |
| step condition `kind` | **1068** | `count` N: turn slot N of this player was NOT used this turn | none yet |
| | **1069** | `count` N: turn slot N was used this turn BY THIS CARD (one of the cards action 909 noted, so two copies both pass) | EB09/002, S02, BT13/048 |
| | **1070** | `count` N: battle slot N (action 904) was marked in the CURRENT battle (the opposite of 1063) | none yet |
| step condition `kind` | **1100** | "this turn" history like 1000 (`subject` = type, `subject_value` = query flags, filter pairs, `count`/`count_compare`) read from your OPPONENT's turn list; subject 93 = "your rear-guard was bound this turn" (the game's kind 349 = the same on your list) (E1) | DZ-BT11/026 076 |
| any condition / `cond_kind` | **1101** | this ability put a card into your hand from your soul (resolution store records 221, the soul twin of the game's kind 191 for the damage zone); filter pairs, if any, on that card (E1) | DZ-BT11/034 |
| step condition `kind` | **1102** / 1103 | THIS card's LATEST record of history type `subject` this turn (its owner's turn list) matches the query flags `subject_value`; the record is found by the live card only, so it still holds after the card moved (the game's per-card kinds such as 311 also compare the instance, which changes when a unit is retired into the drop). Type 50 flags 0xD = kind 311 "placed on RC by your vanguard's ability this turn" read in the drop. 1103 = not (true with no record). Step conditions (subject block) (v10.6.34, E1); 1104-1109 reserved, false | DZ-BT11/021 |
| | **1110** | number 148 compared with `count` (`count_compare`, 0 = >=) (E2); 1111-1119 reserved, false | DZ-BT11/EX02 |
| | **1120** / **1121** | you cannot / can heal by your vanguard's abilities (status 512 on your player card) (E3) | DZ-BT11/EX03 |
| step condition `kind` | **1122** / **1123** | this unit's (selector zone 0x210000) critical was / was not increased by abilities other than trigger effects this turn: an active critical status now (amount > 0, source type +0x18 != 3) or a history 240 record of it this turn (E3) | DZ-BT11/035 |
| any condition / `cond_kind` | **1124** | option `count` (0-based) is among the options picked in this ability's choice (action 502's record for this resolution; else any entry of the game's list) (E3) | DZ-BT11/016 |
| | **1125** | the current battle's number counted from the start of THIS battle phase, compared like the game's kind 11 (`count`, `count_compare`; count 1 compare 5 = "the first battle of this battle phase"); false outside the battle phase. Kind 11 = number this turn (hist+0xD78, also counts main-phase attack requests); the request end hook notes the battles before the battle phase (v10.6.33, E3; cleared at every fight setup since v10.6.39); 1127-1129 reserved, false | DZ-BT11/EX06 |
| select `cond_kind` | **1126** | a Krysrain Cadenza option choice is needed: NOT (the cards chosen by select 0 of this step are five or more, still there, with all different card names); put on the choice select so "perform all" is not asked (v10.6.145, E3; no subject block) | DZ-BT11/016 |
| | **1130** | this card is an originalDress (flag 0x4000 + a link) (E4, `dzbt11_e4.c`); 1131-1139 reserved, false | none since 2026-11-01 (DZ-BT11/003 #2 v1 used it: an AUTO on the originalDress card itself never prompted in game; #2 is now a Kalmodak-style grant to the outerDress) |
| synthetic history types | **220** | a card was put into a deck (top, bottom or shuffled in) from another zone, for both players with the effect source (FightActReturnDeck state 6 0x1400f1990, detoured; looked-at cards put back are not counted): condition 1000 subject 220 subject_value 9 = "any player's card was put into deck by your card's ability this turn" (E1) | DZ-BT11/024 |
| | **221** | resolution store record: the cards this ability put into hand from the soul (read by 1101) (E1) | DZ-BT11/034 |
| | **240** | this card's critical was increased by an ability other than a trigger effect (status-append hook, kind 2, amount > 0, source != trigger) (E3) | DZ-BT11/035 |
| filter type | **114** | value 1: one of the first guardians put during the current battle (every card of the battle's first GC placement; battle history hist+0xD28), 0: not; record pairs (trigger / history filters) and query pairs (E2) | DZ-BT11/105 |
| | **122** | value 1 has "Boost" (status 13; else not 0xEA/0xAC and printed skill Boost), 0 has not (query pairs) (E4); 123-125 reserved | DZ-BT11/013 |
| | **140** | value 1: retired from RC (event 415) in the same batch as the resolving ability's triggering card (a batch = every 415 between two ability resolution starts; newest batch while 415 fires), same owner, not moved since; 0: not (query pairs only) (v10.6.60, `retirebatch.c`); 141-143 reserved | DZ-BT10/027 |
| effect `action` | **490** | status 510 on the targets (target 0x260001, duration 4): AUTO abilities of the units your opponent calls with your Prison's ability (their system card 99999's ACT, action 4) do not activate from that call (E2) | DZ-BT11/007 |
| | **491** | status 511 (CONT {Order Zone} on 0x260001, amount = race, 0 = 77): you cannot put set orders without that race / race2 into your order zone, the granting card excepted (hooks 0x140132c70 order play check, 0x140114ea0 order-zone gate) (E2) | DZ-BT11/EX35 |
| | **492** | activate the targets' original "when this card is put into your order zone" AUTOs without moving them: the game's event 163 is fired for each target in its owner's order zone (E2); 493-499 reserved | DZ-BT11/EX02 |
| | **500** | the targets attack your opponent's VANGUARD: the game's 291 (attack request, no boost) with the request's target query changed from all units (zone 1) to VC (zone 2) (E3); ONE attack: the game keeps a request while an attacker can still attack, so since v10.6.33 the detour of the request end check 0x14014fb00 drops an action 500 request after its attack even if the unit stood again | DZ-BT11/EX01 |
| | **501** | status 513 on the targets (0x1b0000, duration 1): every attack of a vanguard of the granter's player with "Superbia" (name part 230) also battles them, any target (DZ-BT10 E2's attack result fill hook), skipping units 0x140118ca0 says cannot be attacked (it returns 1 for those; inverted before v10.6.59) (E3) | DZ-BT09/EX33 |
| | **502** | remember the options picked in this ability's choice for this resolution; put it after the choice in the same step (target 0x210000) (E3) | DZ-BT11/016 |
| | **503** | status 512 on the targets (0x260001, duration 3 = this fight): heals (action 31) by abilities of that player's vanguard are skipped (E3); 504-509 reserved | DZ-BT11/EX03 |
| | **510** | status 514 bit set: 1 = originalDress go to the drop when this unit moves anywhere but the drop (VC/GC included, another RC excluded; v10.6.146: also into the opponent's zones, e.g. imprisoned = {opponent, 24}, with the loop's fighter swapped to the owner's), 2 = when it is put into the deck or bind zone (AppendCard 0x14032c8fd / 0x14032ca4a, ReturnDeck 0x1400f3222); 4 (v10.6.31) = this unit may count as one "Trickstar" + one <Prayer Dragon> for XoverDress: a card chosen for two selects is listed once before FightActAbilityXOverDress links it (FightMainPhase state 11 mid hook 0x1400dc8a3; legal only with bit 4 active, on RC, exactly twice, "Trickstar" + <Prayer Dragon> row) (E4) | DZ-BT11/001 (1), 003 (#3: 2, #1: 4) |
| | **511** | status 515 "cannot leave the soul by a card's ability": a soul card with it matches no card query (query_zone_match 0x14011bee0) except while counting (conditions, numbers 99-129, per_x_amount 0x1402f6780) or while CONT abilities are applied (cont_apply 0x140327460, v10.6.54) (E4) | DZ-BT09/EX25 |
| | **512** | until end of turn the targets' AUTO abilities do not activate, wherever they go (DLL table + AUTO trigger gate; no status, no act) (E4); 513-519 reserved | DZ-BT11/001 |
| (no spec value) | order cards as originalDress (v10.6.69) | an order card (e.g. Bavsargra's Arms) put as an originalDress stays with its outerDress (main type originalDress, CR 2.9.3.4 / 2.9.4.1): AppendCard's "an Arms card moved anywhere but the VC loses its links" is redone at 0x14032cadd (hook E: an Arms originalDress on that RC keeps its link; every other unlinked Arms card also loses card flag 0x4000, which used to stick and made a later arming of that card fail: armed, "when armed" fired, then dropped) and rule check 13.11.3 (state 7 0x1400d7290, hook F at 0x1400d73e1) keeps an order card that is an originalDress (E4) | DZ-BT11/001 #2 with Bavsargra's Arms |
| dynamic number | **147** | your energy (cards in query zone 0xF, what an [EB] cost pays with), e.g. select number (147 << 16) \| mode (E2) | DZ-BT11/EX02 |
| | **148** | cards still in this resolution's chosen list 0 (zone 0x1B, same instance), e.g. a later step's cost (148 << 16) \| 0x24 (E2) | DZ-BT11/EX02 |
| dynamic number (choice select `number` high half) | **160** | options to pick: 2 if select 0 of this step chose exactly four cards with all different names, 4 (all) if five or more, else 1 (E3) | DZ-BT11/016 |
| dynamic number (power / critical `amount`) | **161** / **149** | this card's power (v10.6.41: WITH its boost while the booster is still the same card on RC, official Q&A; a returned / moved booster's boost is left out; before v10.6.41 every boost was left out) / critical minus the full power / critical of the card chosen by select 0 of this step, now on RC = "increase or decrease to match this unit" (E3) | DZ-BT11/016 |
| selector zone low | **0xF9** | in the same column as the RC this card was on before its last move (live +0x22): query column reference q+0x65C, q+0x61F (E5); not from an RC / moved since -> nothing | DZ-BT09/EX10-EX14 |
| | **0xFA** | with number mode 0x22 (count 2) + place 4: up to two cards whose TOTAL grade equals (grade_compare 5) X = the grades of the cards paid for this activation's cost now in the bind zone, each to an RC in the same column (detours 0x140311a50 / 0x140166180 / 0x140169210) (E5); 0xFB / 0xFC reserved | DZ-BT11/005 |
| | **0xFD** | (ours, v10.6.86) the same total-grade select with a FIXED X = the select's grade (+0x20), its grade_compare (2 = <= X, 5 = equal), number mode 0x22; X <= 0 matches nothing. Use it instead of the game's 0x77, whose X is the grade of the last history kind 0x11 card | BT15/007 |
| select `number` mode 0x11 (no spec value) | | "up to one X and up to one Y" (one card per filter pair): a card that matches several pairs may fill any ONE of them; a choice is allowed when the chosen cards plus the candidate can each be given a different pair (the game alone refused any candidate sharing a pair with a chosen card). Only when the game said no, request +0x291 is set and every card matches a pair; re-asks the game with +0x291 cleared (v10.6.32, DZ-BT11 E4, in E5's choosable hook 0x140166180) | D-BT06/001 Jheva + DZ-BT11/003 |
| ride check | card id **9051** | can only be ridden while an ability of card 9054 resolves (E4) | DZ-BT09/EX01 |
| shop (no spec value) | | extra shop packs `g_extra_shop`: 56 DZ-BT09 (300 VP, tab 4), 57 BT10 (200 VP, tab 9), 58 DZ-BT10 (v10.6.6, 300 VP, tab 4), 59 BT11 (v10.6.27, 200 VP, tab 9), 60 DZ-BT11 (v10.6.29, 300 VP, tab 4), 61 BT12, 62 EB07, 63 EB08 (v10.6.43, 200 VP, tabs 9 / 10 / 10); supply rows 64 = D-PR-2025 and 65 = CUSTOM are filter tiles only | packs.json |
| Booster Pack tiles (no spec value) | **64-255** | v10.6.25 `packfilter.c`: deck builder filter tiles past the game's 64 (supply rows / pack_list sections 64-255) | packs.json |
| D-Legion rules (no spec value) | | the mate's attach statuses (141 power, 142 abilities) are marked with end event 0x7FFF: power adds 0 (a CONT row adds 133 during the leader's attacks), granted abilities stay, the end phase does not unattach it, it goes to soul when the leader leaves VC, and the field draws leader + mate centred on the VC | 008 |
| card text `{i:50}` + | **50-63** | mod badges (D-Legion = 50): sprite 243 + 2k / 244 + 2k of the shared card-text sheet; without the DLL they draw a wrong icon | 008 |
| D-Legion rules (v4) | | the mate's view is refreshed after its attach (the deck-to-VC move plays the ride visual, which hid it as a covered old vanguard). v4-v8 also gave the leader the mate's name; removed in v9 | 008 |
| D-Legion rules (v9) | | the mate is a vanguard: placed -> the game's vanguard-placed events (0x140315b80: 1, 82, 119, ...); ability selectors/conditions/targets on your VC include it (zone 2 entries tagged by the zone hook, per-card check 0x14011bee0); filter 100 value 2 includes it; events 25 50 150 178 340 452 ("your vanguard attacks", fired by 0x1400cdad0) are fired again for it. Battle code and CPU queries are untouched, so only the leader can be attacked | 008 |
| synthetic history types | **270** | this card was placed on {VC} during a battle phase (v10.6.67 DZ-LBT02 E1, `lbt02_e1.c`): the game's type 39 EntryVanguard record (ride act FightActRide incl. "ride as {STAND}", stride act FightActStride; one affected card = the new vanguard, its owner's turn list) appended while [game+0x33e0] == 5 is copied as 270 into the same list by the history append hook (as 200-204). Condition 1102 / 1103 `subject` 270 `subject_value` 0 = "this unit was (not) placed this battle phase" | DZ-LBT02/002 |
| synthetic history types | **271** | your unit was stood during a battle phase (E1): the game's type 13 SelfUnitStand record (FightActStand, one per stood unit, its owner's list) written while the phase is 5, copied as 271. Condition 1001 `subject` 271 `subject_value` 0 `count` 0 = "your unit did not [Stand] this battle phase" (1000 = it did). Placed / ridden "as {STAND}" is not a stand (no stand act, no record; CR 7.2.1) | DZ-LBT02/015 |
| synthetic history types | 272-274 | reserved (DZ-LBT02 E1), never written; E1's other numbers (events 600-609, conditions 1160-1169, actions 540-549, statuses 520-525, dynamic 170-174, filters 150-154, select places 50-51, cost places 70-71) unused | |
| `triggers[t].event` | **610** | this unit is put on {GC} from hand or deck = the {GC} twin of the game's 180 (v10.6.67 DZ-LBT02 E2, `lbt02_e2.c`): fired after the game's 6 (gc_placed_events 0x140315fd0) when the guardian's record shows GC with previous position 8 (deck) or 9 (hand) (the game's 283 = from hand only); subject "this card", trigger filters on it | DZ-LBT02/058 |
| `triggers[t].event` | **611** | your unit intercepts from another {RC} in the same column as this unit (E2): fired after the game's 26 (FightActIntercept state 4, the only intercept event) for the interceptor (record on GC, the RC it left at +0x12); matches when this unit is on an RC, the interceptor is another unit of the same player and the RC it left shares this unit's column (the game's column test 0x140126260; a back-row intercept granted by an ability counts); trigger filters on the interceptor. An ability's "move to GC" is not an intercept | DZ-LBT02/079 |
| `triggers[t].event` | **612** | your card is put into soul from hand by the ability of your vanguard (E2): fired after the game's 264 (FightActPutSoul events 0x140335670) for a card now in the soul that came from the hand; matches when the card is this player's and the effect source (game+0x1440, set before the cost is paid, the record the game's 356 reads) is this player's unit on VC (0x14011a380, or an active D-Legion mate), so COSTS of the vanguard's ability count (Aurora Star, Coral's ACT); trigger filters test the card put into soul | — |
| `triggers[t].event` | **613** | 612 during that card owner's main phase (fired and matched only then) (E2) | DZ-LBT02/008 |
| `triggers[t].event` | **614** | your unit is placed on {RC} from soul by the ability of your vanguard (E2): fired after the game's 190 (RC placed events 0x140315350, fire_event_source with the effect source when it passes 0x14011a380 and the record's previous position is 10; the game matches 190 only for "this card") for a record on an RC; matches when the placed card is this player's, from the soul, and the source (list record 0) is this player's unit on VC (or an active D-Legion mate); trigger filters test the SOURCE = the vanguard (e.g. 2 = 102 + 18 = 3); costs of the vanguard's ability count. v10.6.70: on a 612-614 match the AUTO's record gets the game's left-field snapshot bump (as 540), so "call this card" finds a card that went RC -> soul / drop earlier (Rocclark stayed in the soul after paying CB1) | DZ-LBT02/011 |
| `triggers[t].event` | 615-619 | reserved (DZ-LBT02 E2), never match | |
| cost `place` | **72** | each with a different card name: sets the cost request's +0x289 after the game built it = the game's own rule of its cost types 23/41/46 (cost_card_choosable_in 0x140166180 refuses a card sharing a name with one already chosen for that part); payability does not count names, so give the ability a kind 72 condition with the same filters (DZ-LBT02 E3, `lbt02_e3.c`); 73-77 reserved, ignored | DZ-LBT02/004 |
| effect `action` | **560** | until end of turn, the next [CB] cost you pay for the ability of a card passing the filter pair `replace`/`replace_value` (0 = any card) is reduced by `amount` (target 0x260001; DLL record per player; applied to the first [CB] entry of a table ability in cost setup; used up when execute_cost_part 0x140322650 pays that entry (return address 0x1403226ea), where the game uses up its own 0x4D) (DZ-LBT02 E3) | DZ-LBT02/033 |
| effect `action` | **561** | until end of turn, the next number of cards discarded from hand for the cost of the TARGET unit's ability is reduced by `amount` (first cost type 3/42 entry with zone hand; DLL record per card + instance card+0x60; used up when paid like 560); Sagitta's "cannot attack unless you discard" is not an ability cost (CR 11.7.1 / 11.8.1; paid outside the cost code) and is not reduced (DZ-LBT02 E3); 562-569 reserved (the game's dispatcher) | DZ-LBT02/062 |
| effect `action` | **570** | status 538 on the targets (generic status case like the game's 237; use your player card 0x260001, e.g. a CONT with duration 0x80000 "during your turn"): the {POWER} increase of the trigger effects of your trigger units of race `amount2` (race or race2, master data as record filter 7; 0 = every trigger unit = the game's 237) gets +`amount`. Mid hook 0x140127161 in the trigger power function sub_1401270d0 (= master +0x44 + status 0x22 in the drive step + status 120), after its gates, adds the active 538 entries of the trigger card owner's player card whose race the card has: critical, draw, heal, stand, front and over power alike (v10.6.67 DZ-LBT02 E4, `lbt02_e4.c`); 571-579 reserved, statuses 539-543 reserved | DZ-LBT02/006 |
| `triggers[t].event` | **630** | an additional trigger effect of the trigger units revealed for your drive check: a {Drop} (circle 9) AUTO row with this event is never triggered by an event (630-639 never match); the drive check's trigger check (FightActPhaseTriggerCheck state 7, mid hook 0x1400cbee2) resolves, in each round of trigger effects (1, or status 53's value), the first such row in the checking player's drop whose `table_ability_can_trigger` + step-0 conditions pass, as fight::FightActAbilityActivate (like an over trigger's additional effect, store cleared before and after), BEFORE the trigger's own effects; damage checks, trigger type 0 or trigger effects not allowed (0x1401333b0) -> nothing (E4) | DZ-LBT02/024 |
| dynamic number | **185** | the ORIGINAL {SHIELD} of the card discarded for this cost: the game's 170 (master Shield through 0x140116480, last card) read from the ability store with the game's 113 query (record type 2 + flags 0x20, owner of the ability's card); as the `amount` of a plain power effect (action 1), like 139/140 (E4); 186-189 reserved (0) | DZ-LBT02/053 |
| select / condition / trigger filter type | **170** | value 1: the card has a clan icon (its PRINTED clan, card master +0x2C via card_clan_of 0x140276a80, is not 0; the game's clan filter 16 also counts a clanless card as every clan of its nation), value 0: it has none; query pairs and record pairs; matches nothing if the getter's code differs; 171-174 reserved (DZ-LBT02 E5, `lbt02_e5.c`) | DZ-LBT02/017 |
| any condition / `cond_kind` | **1200** | this ability put your card from your damage zone into your order zone: a resolution-store record of FightActPutOrderZone (store kind 0xA, written for every card action 84 puts; the game's kind 93 reads its "from hand" kind 0xF) whose card record shows previous position 12 (damage) and an order zone (17/24/25); filter pairs, if any, on that card; the order-zone twin of the game's 191 / 309 (DZ-LBT02 E5); 1201-1209 reserved, false | DZ-LBT02/039 |
| `triggers[t].event` | **650** | "this Attack is used" (COLLAB MK, `collab_mk.c`): fired by action 591 to the Attack card's owner with a fresh record of that card; subject "this card" (the game's own handler, as its 183 "this card is operated"); 652-664 reserved, never match | D-BT11/EX11-EX19 |
| `triggers[t].event` | **651** | "you get this crest": fired from the history hook when FightActGetCrest (action 200) writes its resolution-store record 0x35, i.e. after the crest was put into the crest zone and the CONT abilities were updated; to the crest's owner, event card = the crest; subject "this card"; any crest may use it | D-BT11/EX20 |
| any condition / `cond_kind` | **1210** | the attacking unit's printed Mushi Skill compared with `count` (`count_compare` 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=, 0 = >=). Attacker = battle_attacker 0x14014df00; stats = the table in `collab_mk.c` (EX01-EX09 by card id, else by card name); a unit without printed stats is false | D-BT11/EX11-EX19 |
| | **1211** | the attacking unit's Finishing Attack is `count` (79 Hitting, 80 Pinching, 81 Throwing = the Attack cards' race ids) | D-BT11/EX11-EX19 |
| | **1212** | the attacking unit's Super Finishing Attack is the one Attack card `count` (18011-18019) names | D-BT11/EX11-EX19 |
| | **1213** | this card's Attack use is waiting to resolve (v10.6.98, user 2026-11-13: the Attack cards resolved twice): action 591 notes the card (turn, battle) right before it fires 650 and skips a card already used this turn; the first effect dispatched while that card's own ability resolves takes the note (`cmk_effect_seen`, first line of `eff_hook`), so a second pending copy of the AUTO stops at its step 0. True only in the turn and battle of the use; cleared at fight setup. The step-0 condition of every Attack card's AUTO; 1214-1224 reserved, false | D-BT11/EX11-EX19 |
| effect `action` | **591** | "use that card's Attack": event 650 for each card paid for cost part `amount` (0-based) of this resolution (the game's per-part lists hist+0x2570, cleared when an ability starts) that is the effect player's Attack card in the order zone; target 1 (you); nothing queued. 590 is NOT implemented ("a rear-guard performs drive checks" = the game's action 93, D-BT03/007 #0) | D-BT11/EX20 |
| | **592** | "change the unit being attacked to the targets": the current battle's attacked list (game+0x6B0+0x60 +0xBC8, bytes +0xBF0) is emptied and refilled with the targets through the game's append 0x14014dc80 (the attack step's own call); only units of the attacker's opponent on VC / RC that cannot_be_attacked_by 0x140118ca0 lets through; none -> unchanged | D-BT11/EX16 |
| | **593** | "the attacking unit also battles the targets (for that battle)": the same append without emptying; a unit already being attacked is not added twice | D-BT11/EX16 |
| | **594** | status 550 on the targets (generic status case; a crest CONT on your player card 0x260001): you cannot play set orders (order play check 0x140132c70), and set orders are put into your order zone only by the granting card's ability (order-zone gate 0x140114ea0, the effect source record must be the granter); 595-604 reserved (the game's dispatcher), statuses 551-554 reserved | D-BT11/EX20 |
| select / cost / condition / trigger filter type | **175** | value 1: an Attack card (race or race2 79 / 80 / 81 by the game's record filter 7), value 0: not one; query pairs and record pairs; 176-179 reserved | D-BT11/EX20 |
| select zone low | **0xFD** | on a select with number mode 0x17 ("up to N cards with different grades", request +0x28F): also at most one card per filter pair of the select (request +0x291, the flag of mode 0x11, set after the game's select_kind_setup); "up to one X, one Y and one Z, each with different grades" in one choice | D-BT11/EX20 |
| ride check | crest ids **18020 / 18071 / 18136** | "You cannot ride cards other than <race>": table `cmk_ride_lock` {crest id, race} = {18020, 78 Mushi} {18071, 82 Quintuplet} {18136, 83 Fashionable Witch}: while the riding card's owner has that crest in the crest zone (query zone 0x11), the card-level ride check 0x1401151e0 refuses every card without that race / race2 | D-BT11/EX20, D-BT12/EX31, DZ-BT05/EX36 |
| `triggers[t].event` | **665** | (COLLAB QQ, `collab_qq.c`) at the beginning of your turn (CR 9.2.2): fired to the turn player when the stand phase (FightStandPhase update 0x1400de9c0, detoured) is about to collect the cards to stand; if a trigger matched, the phase runs its check timing (state 7) first and then stands; no match = phase untouched | D-BT12/EX07 |
| | **666** | this unit's attack did not hit (CR 10.7.1.7): fired after the damage step's hit events (0x1400d1350, detoured) when no attacked unit's hit flag is set, event card = the attacker (the battle's own record of it if it left); subject_this_card | D-BT12/EX03, EX04 |
| | **667** | the attack of your unit did not hit: fired with 666, the game's "your unit" handler 0x1402d7aa0, trigger filters on the attacker; 668-679 reserved, never match | D-BT12/EX15 |
| event high half | **0x10F** | AND the event card is your unit on (VC) AND the resolving ability's card is yours (COLLAB QQ) | D-BT12/EX10 (event 60) |
| any condition / `cond_kind` | **1225** | this card's record is on a front row (RC) (position 3 / 4): "placed on a front row (RC)" for events that have no front-row twin (223) (COLLAB QQ); 1226-1239 reserved, false | D-BT12/EX06 |
| effect `action` | **605** | you win the game (CR 1.2.5): the opponent's lost flag (fighter +0x99E0) and end reason game +0x33CE (WinDamage 1 / LoseDamage 8 from slot 0's side) are set while the effect resolves; the fight ends as after a rule loss; target 1 (COLLAB QQ) | D-BT12/EX07 |
| | **606** | note the unit chosen by select 0 of this step and its power now, for number 205; put it before the retire with target 0x210000 (COLLAB QQ); 607-619 reserved (game dispatcher) | D-BT12/EX01 |
| dynamic number (power `amount`) | **197** | 5000 x (the race-82 cards in your memory / 2); memory = your order zone while you have crest 18071 (COLLAB QQ) | D-BT12/EX07 |
| | **198** | 2000 x the cards in your drop (COLLAB QQ) | D-BT12/EX09 |
| | **205** | the power action 606 noted if that unit has since left its circle into a drop / token zone (= was retired), else 10000 (COLLAB QQ) | D-BT12/EX01 |
| dynamic number (`target_number`) | **206** | your vanguard's grade (COLLAB QQ) | D-BT12/EX31 |
| (no spec value) | crest 18071 | while a player has D-BT12/EX31 in the crest zone, a card that is not race 82 and would be put into that player's order zone is put into the drop: FightActPutOrderZone update 0x1400f0080 detoured, the act becomes the game's FightActPutDrop (same 0x1A0 object and constructors) before its first state (COLLAB QQ) | D-BT12/EX31 |
| `triggers[t].event` | **680** | this crest is put into your crest zone during your ride phase (COLLAB LB, `collab_lb.c`): fired from the history append hook for each card of a resolution-store kind-0x35 record (FightActGetCrest state 4) whose live card is now in zone 19, to its player; matches in that player's ride phase + "this card". 681-694 reserved, never match | DZ-BT05/EX36 |
| any condition / `cond_kind` | **1240** | your vanguard was placed from ePosition `count` (0 = 16, the ride deck): live +0x22 == that position, or (16 only) a RideFromRideDeck record (turn history type 96) of this turn holds that very card (COLLAB LB). 1241-1254 reserved, false | DZ-BT05/EX09, EX10 |
| effect `action` | **620** | amount 1: note the first target (live card) as "the card put into drop by this effect" for its player and turn; amount 0: forget the effect player's note. Queues nothing (COLLAB LB). 621-634 reserved (the game's dispatcher) | DZ-BT05/EX36 |
| select / condition / trigger filter type | **185** | value 1: same card name as a Fashion Magic Card written on a card THIS resolution revealed (store kind-28 records of the card's player, table `g_lb_written`); 0: not (COLLAB LB) | DZ-BT05/EX35, EX35b |
| | **186** | value N: the order zone (position 17) of the card's player has N or more different Fashion Magic Cards written on THIS card (COLLAB LB) | DZ-BT05/EX36 |
| | **187** | value 1: the card action 620 noted for its player this turn; 0: not (COLLAB LB). 188-189 reserved (the game's pair builder) | DZ-BT05/EX36 |
| name part text (card_text column 12) | **A\|B\|C** | a name part that lists several names separated by `\|` = the card name contains ANY of them, wherever the game tests a name part (filter 2 and the other name-part filters, conditions, costs, trigger / history record filters); "name lacks" (filter 15) = lacks all of them. Detour of the game's wstr_contains 0x1402c8ba0 (only called by card_has_name and name_list_match); each piece is tested by the game's own code, parts without `\|` are unchanged; empty pieces never match; the whole part must stay within 63 characters (query_add_name copies 0x40). No card name contains `\|` (checked 2026-11-13). First use: part 284 "Frieren\|Stark\|Sein\|Übel\|Land\|Heiter" (v10.6.101, nameany.c) | DZ-BT11/EX01, EXS01 |
| effect `action` | **640** | put THIS card (the resolving ability's card: same instance as its record, on a circle) face up into the gauge zone as the gauge of the first target (a unit of the same player on VC / RC, e.g. 0x2E0000 "that unit"), gauge name = `amount` (5 = Arma): the game's FightActPutGauge through action 314's handler 0x1402fdd40 (link = the target, cards = [this card]), then act +0x1D0 = amount and flags 0x280 (face up, as the game's plant gauge put on a unit); the game's gauge rules apply (follows the unit, to the drop when it leaves the circles / is locked, rule check 0x1400d5df0); noted for event 700 (v10.6.114 DZ-BT12 E1, `dzbt12_e1.c`) | DZ-BT12/026 |
| | **641** | put the targets face down as THIS card's gauge with gauge name `amount` (0 = none, CR 4.15.4.2): the game's action 314 (same handler, link = this card), act kind set to `amount` (E1); 642-649 reserved (the game's dispatcher) | DZ-BT12/086 |
| `triggers[t].event` | **700** | this card is put in the gauge zone by the [Arma Arms] ability: fired after the game's 445 (put-gauge finish, card from an RC, 0x1400ed2a2) for a card action 640 put this turn that is now in the gauge zone (record position 35, card flag 0x200); to its owner, event card = that record (markers.c firecore_hook); dispatched as subject_this_card + the event card is in the gauge zone (E1); 701-709 reserved, never match | DZ-BT12/026 |
| select / condition / effect-target filter type | **190** | value 1: linked as a gauge with THIS card (query +0x650 = the ability's card): the two cards are linked (card +0x3C / +0x48) and one of them has the gauge flag (+0x5C 0x200) = "the unit with this card as gauge" / "this card's gauge"; value 0: not; query pairs only (E1); 191-193 reserved (the game's pair builder) | DZ-BT12/026 |
| select / condition zone low | **0xE8** | this card's gauge (any gauge name): the query's zones become the game's query zone 0x12 (gauge-zone cards linked to the query's reference card = the ability's card; query_zone_match case 18), whatever the zone high says (spec 0xF000E8) (E1) | DZ-BT12/086 |
| gauge name (card +0x58, no spec field) | **0 / 5** | FightActPutGauge kinds are the game's 1 plant, 2 undercover, 3 AutoMOD, 4 regress; 0 = no name (641 amount 0), 5 = Arma (640 amount 5); no game code reads 0 or 5 as a name (every reader tests 1-4 or takes any kind) (E1) | DZ-BT12/026 086 |
| (the game's) effect `action` | 343 + keyword 24 | [Mate Unit] (D-PR/888 Ezerwur's row: action 77 cannot be ridden + action 343 amount = name part: can only be called to RC / GC with such a vanguard, status 189; no engine code) | DZ-BT12/047 (part 285) |
| effect `action` | **650** | (v10.6.114 DZ-BT12 E2, `dzbt12_e2.c`) "when you would call to an {RC} with a unit by this ability, you may put the unit on that {RC} into soul instead of drop": put it in the call step BEFORE the call (target 0x210000 so it runs); it notes {player, the ability's card, the resolving ability (effect context game+0x1430 +0), its handle (ability +8, checked to resolve back through 0x1402f3330), turn}. The retire act's replacement entry 1 (table 0x140bcd4c8, Alden's status-194 slot; data-patched to z12_rep_check / z12_rep_apply, which keep Alden's own check / apply) claims the units that player's retire act takes off an RC while that ability resolves (= the units its call replaces) and hands them to the game's Face-Off act (apply 0x140338640, FightActUnique_D_LBT01_118, its player set back to the caller): a yes/no prompt per unit with this ability shown (mid hooks 0x1400c5100 even-grade filter off, 0x1400c4bed ask without a status 73, 0x1400c4c8d asked ability = the noted handle); yes = FightActPutSoul, no = retired to the drop as usual. 652-659 reserved (the game's dispatcher) | DZ-BT12/005 |
| | **651** | "when you would ride by this effect, the riding unit is placed with all of the {i:11} / {i:12} increases of the trigger effects this unit got this turn": put it in the ride step BEFORE the ride action (target 0x210000); it notes {player, the ability's card, the resolving ability, turn}. FightActRide state 4 (0x14033b810 = the game's action 403 / status 227 copy onto the new vanguard): mid hook 0x14033b84a passes the 227 test for the ride act by an ability (flags 0x80) of that player over that unit (act +0x278) while that ability resolves, and uses the note up; mid hook 0x14033ba37 adds 1 to the 227 count and, without a real 227, keeps only the source-type-3 copies (power / critical; no Strategy grants). The ride itself is the game's (history 39 / 49 unchanged); later rides or VC placements that turn carry nothing | DZ-BT12/014 |
| synthetic history types | **314** | this card was placed on {VC} from the drop (DZ-BT12 E2): the game's type 39 EntryVanguard record (ride act / stride act, one affected card, the owner's turn list) copied as 314 into the same list when its card is on VC with previous position 11 (record +0x12 = live +0x22 through record_fill, the field the game tests for its own type 42 EntryVanguardFromDeck). Read with condition 1004 `subject` 314 (THIS card, the game's per-card test, instance compared). 315-317 reserved, never written; the rest of E2's range (events 710-719, conditions 1310-1319, statuses 570-574, dynamic 219-222, filters 194-197, select place 66, cost place 91, zone low 0xE9, event high half 0x113) is unused and keeps the game's default | DZ-BT12/015 |
| select / condition / effect-target filter type | **198** | value = zone bits of the card's OWNER (card_owner): 1 soul, 2 bind zone, 4 drop, 8 order zone, 0x10 damage zone, 0x20 hand; the card's name differs from every OTHER card's in those zones, compared by the game's cards_share_name 0x140115390(card, other, 1, 0, 0) = what zone low 0x4F "a different card name from the cards in your soul" does (soul only); a card without names (face down) blocks nothing; value 0 = every card; query pairs + record pairs (live card); matches nothing if a layout check failed (DZ-BT12 E3, `dzbt12_e3.c`) | DZ-BT12/025 |
| select / condition / effect-target filter type | **199** | value 1: the card's owner (card_owner) is the query's player (q+0 = the ability's owner; the opponent after zone low 0xE etc.), value 0: the other player; query pairs only (record pairs: game default, no match). Made for zone 0x1e0000 (cards revealed by this resolution: it holds BOTH players' reveals) = "your revealed card" / "your opponent's revealed card"; the opponent's top card is revealed by the game's action 8 on target 0x19000E (E3) | DZ-BT12/002 |
| select / condition / effect-target filter type | **200** | value 1: the card's name differs from every card put into a soul from an order zone THIS TURN (turn history type 24 eFightTurnDataKind_SelfCardPutSoulFromOrderZone, both players' lists hist+0x10+0x28*p; FightActPutSoul writes it where the Strategies' event 216 fires; each record's name snapshot +0x330/+0x338 tested with card_has_name mode 1), value 0: it shares a name with one of them; query + record pairs; 201 reserved (E3) | DZ-BT12/009 |
| step condition `kind` / `cond_kind` | **1320** | the highest grade among YOUR cards revealed by this resolution (store kind-28 records hist+0x2540, grade snapshot +0x2C) compared by `count_compare` (eCompare, 0 = or greater) with the highest grade among your OPPONENT's cards revealed by this resolution; false if either revealed none; no subject block; 1321-1329 reserved (false) (E3) | DZ-BT12/002 |
| effect `action` | **670** | until end of turn, the next number of cards removed for the cost of the TARGET unit's ability is reduced by `amount` (first cost type 0x21 entry of the step; DLL record per card + instance card+0x60; applied in the cost setup hook after the game, used up when execute_cost_part 0x140322650 pays that entry, kept if declined; alternative-cost options as 560/561; a remove cut to 0 is paid by declaring it) (DZ-BT12 E4, `dzbt12_e4.c`) | DZ-BT12/017 |
| | **671** | until end of turn, the next [CB] cost of the TARGET unit's ORIGINAL [ACT] ability is reduced by `amount` (first type-1 entry of a step of an ability of kind 3 (vf5 = ability+0x50) that ability_is_original 0x140118e30 accepts; its [AUTO]s and granted [ACT]s neither get nor use it; record per card + instance, used up when paid) (DZ-BT12 E4) | DZ-BT12/063 |
| | **672** | until end of turn, the effect's player cannot bind cards with the same card name as the resolving ability's card (EFFECT_SRC live card, cards_share_name 0x140115390) from a drop: cost setup removes such candidates from requests with a bind pay kind (9 / 10 / 23 = payers 0x14031f9a0 / 0x14031fb50 / 0x140321460, which build a FightActBind), and the detour of FightActBind update 0x1400e44e0 drops such cards from non-cost bind acts before the game's state 0 (they stay in the drop); target 1. 673-679 reserved (the game's dispatcher) (DZ-BT12 E4) | DZ-BT12/016 |
| any condition / `cond_kind` | **1330** | the cards paid for THIS activation's cost, each counted with the game's cost weight 0x140317280 (pay kind 7 retire: status 0x25, or status 0x69 = action 211 whose filter matches the ability's card on VC; kinds 3/4/5: statuses 0x53/0x7F/0x83), a part capped at its entry's maximum (plain amount 1-98) but never below the cards paid; `subject` = part + 1 (0 / no subject block = all parts) compared with `count` (`count_compare` 1 >=, 2 <=, 3 >, 4 <, 5 =, 6 !=, 0 = >=); recorded on the cost payment's state 1 -> 2; the weighted twin of 1019 (DZ-BT12 E4). 1331-1339 reserved, false | DZ-BT12/011 |
| dynamic number | **227** | the same weighted count for costs[0] of the last payment of the ability's card this turn (select number 0xE30001: "the number of your units retired for this cost", Fuamnach = two) (DZ-BT12 E4). 228-230 reserved (the game's resolve_number) | DZ-BT12/011 |
| select / condition / effect-target filter type | **206** | your unit (VC/RC) whose latest placement onto the field this turn came from your drop (owner's turn list, history 39 / 49 / 50 found by the live card, moves inside the field skipped, previous position 11) with a card of yours as source (history_record_match flag 1) that has the same card name as this card (the query's reference card q+0x650 = the ability's own card) OR, value V > 0, name part V; neither = any card of yours; query pairs only (record pair: the game's default, false); matches nothing if the layout differs; 207-209 reserved (DZ-BT12 E5, `dzbt12_e5.c`) | DZ-BT12/064 |
| any condition / `cond_kind` | **1340** | it is your opponent's turn (turn player game+0x33D8 is not the owner of the ability's card; false outside a fight; no subject block) (DZ-BT12 E5); 1341-1349 reserved, false | DZ-BT12/077 |
| step condition `kind` (AUTO, step 0, conditions[0] only) | **1350** | look-back marker (v10.6.142, `lookback.c`): the OTHER conditions of step 0 are a CONT grant's "this card gets" check, tested when the AUTO TRIGGERS (tloop_hook after the game's trigger loop matched: condition_list_eval 0x1400aff90 with the trigger's card record, no wait records; false = it does not trigger) and NOT again when it resolves (FightTableAbility vtable slot 29 0x140802718 answers true for step 0 of such a row: vf19 can-activate, activate_next_step, Fan.CanUse). For innate AUTOs that stand in for a granted one (Driveout crash rule) whose trigger can come before the condition changes: "when discarded from hand" + ride from the ride deck (discard first, then ride). 1350 alone is true; the conditions behind it must not read the triggering card / wait records (zone 0x2e). 1351-1359 reserved | DZ-BT12/012 #1 (+ FFR12, SR25); the Heartblaze hidden AUTO (cards/patches/heartblaze_stride.json added row on 16 real G units + DZ-BT12/001, 011 and their 6 printings #3), so it only triggers after a Heartblaze stride |
| select / condition zone low | **0xED** | the zone's cards with locked cards included, not required (v10.6.143, `lockpick.c`): the query's locked-card flag q+0x633 = 2. The game's zone lows 0x64 / 0x65 / 0x66 write 1 = ONLY locked cards (query_flag_checks 0x14011e287 requires card +0x5C bit 0x400 when the flag is set); flag 0 = no locked cards (query_zone_match 0x14011bfd9). That test is patched to "only when the flag is 1" (2 bytes), so 2 lets both through. Spec zone 0x100ED = "a card on your circles" (a unit or a locked card); pair it with the game's unlock (action 247 on 0x1b0000: FightActUnlock drops cards that are not locked, turns the rest face up and stands them) for "turn it face up". Without the patch (unexpected bytes) 0xED does nothing (units only) | DZ-BT11/EX29 |
| effect `action` | **680** | the [Power] increase of the TARGET cards' CONT abilities gets +`amount` until end of turn (note per card + instance card+0x60 + turn, stacks); DZ-BT11 E4's per_x_amount detour adds it to every positive power amount (status kind 1) a FightTableAbility of kind 1 of that card builds (status_build -> status +0x20, rebuilt every CONT update); duration not read (use 1); 681-689 reserved (the game's dispatcher) (DZ-BT12 E5) | DZ-BT12/064 |
| effect `action` (the game's) | 308 | "loses this ability": status 0xA6 tied to the resolving ability's handle (status +0x48); FightAbilityBase vf2 0x1400abf00 refuses that ability on a card holding it; on 0x210000 = the unit loses its granted ability (no engine code) | DZ-BT12/035, DZ-BT01/010 |
| printing row (`prprint.c`) | **18321 / 18325** | DZ-BT12/Re01 <- D-PR/903 Blazing Warcry (13162, set 36), DZ-BT12/Re05 <- D-PR/1239 Knight of Starry Skies, Zero (13196, set 36): printings of hard-coded cards (v10.6.114 lead) | DZ-BT12/Re01, Re05 |
| shop | **row 69** | g_extra_shop {69, "DZ-BT12", 300, 4}: DZ-BT12 sold for 300 VP on the DZ-BT tab (D-PR-2025 tile 70, CUSTOM 71) (v10.6.114 lead) | DZ-BT12 pack |

Kinds 1000-1005 and 1040/1041 read the condition's subject block or trigger records, so they are step
conditions only (modtool refuses them as `cond_kind`). `modtool.py build-card` prints "needs the engine
extension (...)" for every ability that uses one of these values.

## Printings of hard-coded cards (v10.6.35, `prprint.c`)
Cards with no ability rows get their abilities from `hardcoded_ability_create` 0x1402f4560: switch(set - 6) to a
per-set factory that `new`s the ability class by card id. A printing has its own id, which no factory knows, so
a printing of such a card (e.g. the 2025 promo D-PR/1199 of Energy Generator DZ-SD01/005) had no ability. The
detour maps the printing id to the source card (`g_pp_map`: printing id, source id, source set number = master
+0x18 hi16) and calls the source set's factory, read off the switch's case code at install. Add a row for every
new printing whose base has printed abilities but no rows (its build-card dry run says "ability 0 row(s)").
2026-11-01: D-PR/1084, 1086, 1199, 1200, 1210, 1211, 1246, 1253, 1279, 1280, 1496. 2026-11-07 (DZ-LBT02 E5): DZ-LBT02/013 <- DZ-BT02/017 Loving Pink, Francette (6416, set 47).
Over triggers: the game resolves the additional effect BEFORE the 100 million power only for the ids 12200,
12401, 1024, 1145, 12400 (FightActAbilityOverTrigger state 0, loop 0x14032a510 -> act+0x1b0); a mid hook after
the loop (0x14032a53f) adds `g_pp_over_first` (D-PR/1416 Lururatye 13690, regarded as Valnout 12200).

## "Regarded as" cards share the copy limit (v10.6.63, `deckname.c`)
The game counts deck copies by card NAME (the current-language name, card info +0xA0, from the getter
0x140276940), never by id: the deck check 0x140287090 (each distinct card: copies with its name in main + ride + G,
counted by 0x140286ca0, must be <= master +0x64; message deck_menu 0/4 "Cards with same name exceeding the limit."),
the restricted-list count 0x140285a20, and the deck editor's name groups 0x14035da50 (0x84 bytes = name[64] + count;
adding needs count < limit). Printings with the same name (D-BT03/054 and SP40) were counted together already;
an alt-art with its own name and "This card is also regarded as "X"" (D-PR/1108 will+Dress Season2, Urara Haneyama
= Aspiring Maiden, Alana) was not, so 4 + 4 fit in a deck. CR 2.1.2 / 8.1.5.2: with no zone, the card has both
names when building a deck and counts toward X's limit.
The getter is replaced (same answer everywhere); called from those four sites (return addresses 0x14035db84,
0x140286cfa, 0x140287156, 0x140285a55) it answers with the regarded card's name. The aliases are found once, at
the first deck count, from the Japanese text (card info +0x60 + 8 * n, language 0, same in every game language):
a paragraph `{CONT}：このカードは「X」として扱う` or `としても扱う` (U+E001 line breaks ignored); X = the Japanese name
(card info +0x40) of the regarded card, lowest id with that name. Zone abilities (【VC】, 【RC/山札/ドロップ】
Trickstar & Suendi), "ファイト中、" (Crossing Illumirays), "ライドされる際、" (D-TD01-03 G3s) and "「X」を含む"
(Blastina) do not match: they do not apply when building a deck. Found on 2026-11-06 (31 cards): the 2025 promo
alt-arts D-PR/1061, 1065, 1108-1113, 1116, 1117, 1371-1384, 1416, 1420 (+ 1114/1115, 1118/1119 with a line break
in the text), D-PR/1239 Zero (= Gallatin), DZ-BT11/EX05 Frieren (= Teithfallt) and the game's own DZ-SS11/026
Vyrgilla (= Soul Saver Dragon). The log lists every pair at the first deck count ("card A counts as card B").
New fan cards need nothing: Japanese text in this wording is enough.

## Build and test
```
build.bat          builds dinput8.dll (Visual Studio C++ tools; VS 18 / 2022 / 2019 BuildTools)
build.bat test     also builds build\selftest.exe and runs EngineSelfTest on ..\backup\VGDD2.exe.orig
```
The self test maps a non-running copy of the exe, installs every hook there, checks the mid-hook stub
on a scratch function, and runs each mechanic's logic against stub game functions and fake cards,
records and game state (487 checks since v10.6.8; details in `build\selftest.log`). It cannot run the game
itself: in-game behaviour is tested by playing.

## Deck library and nation tabs (v10, `deckfilter.c`)
Every deck list (DECK BUILD and the fight deck pickers) gets a column of tabs on the left: ALL,
Standard (all + the 6 nations), Vintage (all + the 6 vintage nations). Click a tab, click the shown
tab again or the arrows in the header for its next page, or press Q / E (previous / next page, then
tab). A tab shows up to 99 decks per page, so there is always room for "+". The tabs only show (and
Q / E only switch them) while the list itself is on screen: in the deck editor the list waits in its
state 2 on the editor's task (the game's own check 0x1400c03c0 on DeckMenu+0x128), and the tabs stay
hidden (v10.1; v10.0 drew them over the editor).

**Tab icons.** Standard nations: the game's nation emblems (icon.tpc pages `nation01-06_4444`).
Vintage nations: their own flags since v10.6.68 (United Sanctuary, Dragon Empire, Star Gate, Dark Zone,
Magallanica, Zoo = pages `vflag01-06_mod_8888`, 32-bit RGBA, a 3:2 flag in a light frame, fitted to the
icon's width). `modtool.py build-icons` adds those pages to the standalone `ui/common/icon/icon.tpc` from
`icons/flag_*.png` (icons.json `vintage_flags`; the game's preloaded bundle copy stays unmodded, the game
never draws them); a missing or unreadable page keeps the flagship clan emblem drawn before (Clan00/Clan01).
Log line `deck filter: emblems loaded, N vintage flag(s)`. Preview: `DeckFilterPreviewIcons(path)` before
`DeckFilterPreview` draws the icons from an icon.tpc file instead of the archive.

There is no 100-deck limit any more: every deck lives in the **deck library**,
`%USERPROFILE%\Saved Games\VGDD2\DeckLibrary\library.bin` (written with every game save; the
previous version goes to `history\`, newest 40 kept). Outside a deck list the game's own 100 slots
(and so the save file) hold the first 99 library decks plus the selected decks; slot 100 stays free
for decks the game adds by itself (shop trial decks, rewards), which are then added to the library.
Without the mod the game shows those 99. A deck leaves the library only when it is deleted in a deck
list; anything the mod cannot recognise is added, never dropped. If `library.bin` is damaged it is
left untouched and the session runs without it (log line); if another dinput8 mod loads this one
(DeckBank), the library is not kept on disk and decks beyond the 99 go to `deckfilter_extra_*.bin`.
Log lines start with `deck library:` / `deck filter:`.

**Order (v10.6.19).** The order on screen is the tab's order: when a view is folded back its decks,
in slot order, take the library places its decks had (a deck more than those places goes after the
view's last place). After the deck editor saves a new, edited or copied deck, the game sorts that
deck to the top (menu::DeckList `0x14036D690(list, slot)` -> qsort `0x14036D980`, comparator
`0x14036D190`: used, then "is that slot", then old slot; called from DeckMenu state 2 and state 6).
That function (27 bytes) is fully replaced: it runs the same sort and row count, then folds the view
in with that deck at the very front of the library (top of ALL and of its tab, as without the mod),
and the view's ids follow the slots. Before, the editor's save time in +0x1F0 (it is the last save
time, not a creation time) made an edited deck look new, and new decks went after the tab's last
deck: new and edited decks ended up at the bottom. A deck with a new save time in the same slot
(both unmatched otherwise) now counts as the same deck.

Live-tested 2026-10-26: tabs, Q/E, header page arrows, copy + delete in a filtered view, picking a
deck through a filter in D Skill Fight, 267 decks in 3 pages. The deck list's background colour
follows the selected deck's nation and may change after a tab switch (cosmetic).

## Fight recording and replays (v10.5, `replay.c`)

Fights are lockstep (that is how online play works): both flat player records (decks, RNG seeds) plus
every fighter decision in order rebuild the whole fight. The DLL writes them for fight kinds 0 CPU,
1 Ranked, 2 Free / Room / Local and 9 D Skill (not story or tutorial) to
`%USERPROFILE%\Saved Games\VGDD2\Replays\<yyyymmdd-hhmmss>_<mode>.vgr`, flushed after every decision, so
a crash keeps everything up to it. The CPU FIGHT screen gets a REPLAYS button (or F8) while it idles:
the panel lists the newest 400 files (date, mode, names, result, turns); WATCH (Enter, or click the
chosen row again) plays one as fight kind 8, the game's own unused Replay kind (no rewards, saves,
stats, unlocks or Fighter Log entry). Both fighters are Net thinkers fed from the file, so the viewer
only watches; STOP (top right) ends it as a draw. Replays need the same exe and the same card data
(the exe's lobby tag, `dd2fan.NN`); other files are listed with the reason they can't play.

| hook | site | what it does |
|---|---|---|
| fight_setup | 0x14016e8b0 (detour) | record: header after setup (kind g+0x6a0, regulation +0x6a4, start damage +0x33d0, time +0x33d4, online, save option byte 9 handicap, D Skill in effect per slot, flat records g+0x2d54, FightRand fighter+0xa18..+0xa3b, card hash); play: option byte 9 forced during the call, RNG + cards compared afterwards (mismatch = stop) |
| flow start | 0x14016f0e0 (detour) | event FLOW: both fighters' RNG streams after the stage / BGM picks (record / restore) |
| think_deliver | 0x14014a8c0 (detour) | event DECISION: slot, request kind, the command in the game's "GV" form (0x140149b80), the deciding fighter's RNG, a check hash (its cards' id + zone, turn player, phase, turn) |
| net poll | 0x14014a880 (replaced) | outside a replay the game's code (std::function at think+0x2c0); in a replay the next DECISION for that slot in recorded order (request kind must match, else "out of sync"), rebuilt with 0x140149ff0, RNG restored |
| set_lost | 0x140136720 (replaced) | fighter+0x99e0 = 1 as before; a loss outside a decision and outside the rules (judge 0x1400d7f26, janken 0x1400e017a) = event LOSS |
| fight result | mid 0x1402d4c9c | event END (esi = 1 slot 0 lost / 2 slot 1 lost / 0 draw, end reason g+0x33ce, turn), file closed |
| CPU FIGHT update | 0x1401eb7d0 (detour) | REPLAYS button / panel; the menu is paused while the panel is open (and until keys are released); WATCH = valid CPU index, fade-out 0x140288890(1), state 8 |
| CPU launch | mid 0x1401ecbb6 | before fight::Fight copies the FightParam (rbp+0x400): records from the file as type 2 Net (0x140358490), kind 8, no hub, no timer |

File (little-endian, `RpHeader` 1864 bytes, then events `{u16 type, u16 size, payload}`): FLOW (64 B), DECISION
(46 B + trimmed GV), LOSS (slot, reason, site), END (outcome, reason, lost flags, turns). The overlay is
drawn by deckfilter.c's renderer (`df_ext_visible / df_ext_ui / df_ext_message`); without the deck filter
there is no button, but recording still works. Dev preview: export `ReplayPreview(bg.bmp, out.bmp, which
0 button / 1 panel / 2 playback bar / 3 empty panel, mouse x, mouse y, game)`.

Also cleared at every fight start: the DLL's D-Legion records and a pending Bomb marker event (markers.c), so a fight and its replay start alike.

### Controls (v10.6.12)

The bar (top right while a replay plays): restart, previous turn, pause / play, next decision (while
paused), next turn, speed 1x / 2x / 4x, VIEW (live since v10.6.16, recorded replays since v10.6.108), STOP. Keys: P pause,
N next decision, `[` or `,` previous turn, `]` or `.` next turn, R restart, F speed, V view.

| hook | site | what it does |
|---|---|---|
| game loop | mid 0x1403c86b2 (18 bytes) | rdi = app; app+0x158 = logic steps due this frame (already clamped to +0x168). Paused (v10.6.16): 1 (the fight runs on, `rp_feed` holds the next decision and `rp_tick` a recorded loss, so the field can be browsed; before: 0). Else min(steps, 2) x speed, 16 while seeking; v10.6.17: a seek inside the running replay fight (rp_mode RP_PLAYING: flow start to fight-end hook) sets 1000 and arms the step hook. Also runs the bar's commands (game thread, every frame, also while paused). |
| game loop step | mid 0x1403c87c1 (18 bytes: `inc [rdi+0x15c]; mov eax,[rdi+0x15c]; cmp eax,[rdi+0x158]`, the `jl` after it keeps the flags) | v10.6.17, after every logic step: in a turbo frame, `+0x158 = +0x15c + 1` (the loop's `cmp` rereads it, so the loop ends) once 30 ms have passed since the loop hook (never before 16 steps), or at once when the seek is over or the fight left state 3, so a seek never runs past its target. Logs "seek done in N s ... (frames, steps, steps a frame)". Not installed = seeks stay at 16x. |
| result screen | 0x14018bb60 (detour) | FightResultMgr update (state +0x110, next +0x114, flag +0x11c): a restarted replay fight's result screen goes straight to state 7 (deletes itself). |

- Seeking forward (next turn; previous turn after its restart) runs at 16x with FightMgr +0x259 cut-ins,
  +0x25a effects and +0x25b voice off, until the target decision is asked for (or the target turn's
  first decision is), then pauses there or plays on, as it was before.
- Rewinding = the same replay from the start, then a seek: both fighters lose (Net polls are not answered
  meanwhile), the result screen is skipped, and when menu::CpuFight in state 11 sees the old fight task
  (+0x49b8, task_alive 0x1400c03c0) gone, the DLL calls the CPU builder 0x1401ec410 again (the launch hook
  swaps the records in). No menu reload, VS screen or save in between.
- The first decision of every turn (TURN_NO g+0x33dc) is noted while playing; "previous turn" goes to this
  turn's start, or the one before when it is at most one decision in.
- Other card data (the exe's lobby tag differs): plays, with "may differ" on its row and a note when it
  starts; the per-decision check reports the first difference.

Recording is verified in game (2026-10-27: two CPU fights decode correctly, 72 and 20 decisions). Playback,
pause, back and restart verified in game 2026-10-28.

### VIEW in recorded replays (v10.6.108)

User 2026-11-14: "can we add switch view in replays?". A live watch switches to the other fighter's own stream
(spectate.c); a recorded replay has only one, so VIEW / V rebuilds the same fight from the same file with the two
seats swapped (`rp_mirror_swap`, done in `rp_rearm_state` after the restart) and seeks back to the decision it was
at (paused stays paused). The other player is then at the bottom: their hand, their side's lists and card details,
which a replay otherwise never shows (the top hand is built facing away). Pressing it again swaps back.

- Seat vs side. A seat is the order of the FightSetup's records (g+0x620 + seat * 0x38; seat 0 is drawn at the
  bottom): header records, RNG seeds, card hashes, D Skill in effect, a DECISION's / LOSS's slot (think+0x280),
  END's outcome (1 seat 0 lost / 2 seat 1 lost) and lost flags, FLOW's two RNG halves. A record's +0 is its side,
  which stays with the player: GV owner bytes (`rp_gv_ok`: g+0x690 + side * 8), card owners and the turn player
  (g+0x33d8, compared with owners by condition 1011) are sides, so commands and check hashes keep their bytes.
  Evidence: an online guest records itself on seat 0 with side 1 (2026-11-14 `20261114-001258_Free.vgr`: flat[0]
  +0 = 1, its own rides are GV owner 1 = what `vgr_dump --swap` decodes), and such streams play (live VIEW).
  In case the turn player were a seat after all, a mirrored replay also accepts the check hash with it flipped.
- Difficulty 0/1 handicap: fight_setup's last step puts the top 2 deck cards of SEAT 1 (0x14016ef8d) face down in
  the damage zone and skips start damage. Mirrored, the setup runs with option byte 9 = 2 and start damage 0, then
  `rp_mirror_handicap` makes the same calls for seat 0 (deck top 0x140134690, zone_remove 0x1401365f0(f, card, 1),
  zone_insert 0x1401323c0(f, card, 0xc, 0, 1), card_set_face_down 0x1401196d0); the card hashes compared next show
  whether it came out as recorded. The four call targets and the loop's bytes are checked at install
  (`rp_handicap_site_ok`); if they differ, VIEW says so for handicapped recordings instead. The trigger handicap
  hook now reads the record by seat (the CPU's is on seat 0 when mirrored).
- Order: a mirrored replay plays the recorded order of a game that had the seats the other way round. Where the
  game asks the two seats one after the other in seat order, the recorded next decision would belong to the seat
  not being asked and the fight would wait forever. So, mirrored only: when the other seat has not polled for 4
  polls (`RP_AHEAD_POLLS`; a Net thinker polls every update while its request is open) and this seat's next
  recorded decision comes after nothing but the other seat's decisions (never past a LOSS / END) and is for this
  very request kind, it is handed out ahead (`rp_ahead`, `rp_ooo[]`); the cursor skips it when it gets there.
  Logged as "mirrored view: seat N's decision (event E) handed out before seat M's".
- Not checked in game yet (2026-11-14). No handicapped recording existed on the dev PC (all 564 have handicap 0).

### Browsing the field (v10.6.16)

fight::FightUserCtrl (FightMgr +0x1b0, getter 0x1400c0300, 0xf150 bytes) exists in every fight, but its update
0x14015c320 returns at once while +0x5958 == 0. Only FightActPhaseFirstHand switches it on (0x1400df147), and
only for a User thinker (vf36 IsUser at 0x1400df0b9); a replay has two Net thinkers. Without it the field
cursor (+0x5908: slot, zone, index) never moves, so the camera (FightAnimCamera 0x140357d30 picks a preset per
cursor slot/zone, 0x140111d50) stays on the overview, the card detail panel (FightUI +0x218, filled from browse
state 1 via 0x140162b60 -> 0x14019ac30, which checks card_visible_to 0x1401271e0 for viewer slot 0) stays empty,
and the bottom hand (raised only while the cursor is on slot 0 zone 9, FightAnimCursor 0x14034ba00) stays down.

At the replay fight's flow start (`rp_flow_hook`, kind 8 only) the DLL does what FirstHand does for a User:
+0x5958 = 1, cursor_set 0x14015a1d0(+0x5908, slot 0, zone 9, index 0). The game clears it at the fight's end
(0x1402d4d24); a rewind builds a new fight, switched on again. Requests reach the controller only from
FighterThinkUser, so it stays in select_act_update (0x1401609b0) state 1 = browse.

v10.6.17: the cursor's own "on" byte (+0x5908 +0x10, getter 0x140083710, setter 0x1400839a0) gates
everything: cursor_update 0x14015a2a0 moves nothing while it is 0 (0x14015a2a6) and browse skips all but the key
guide (0x14015f8fc), FightUI vf40 0x1401b0fc0 shows the hovered card's info only with it. The game sets it only in
user_ctrl_open_request (0x14015bc45: 1, or "request kind != 0" in tutorials) and clears it at the fight's end
(Fight state 4, 0x1402d4a1e) and in tutorials at reset (0x14015bad3). So v10.6.16 had a live controller (its key
guide showed "Detail") with a dead cursor. Now: set with +0x5958 and, in the state guard before the game's code,
kept on each frame while the replay plays (rp_mode RP_PLAYING, from the flow start to the fight-end hook; not on
the result screen). Right after the start FightActPhaseFirstHand (0x1400e1030, jmp at 0x1400e12cc) sets it to "is
either thinker a User" = 0, so it must be re-set every frame. Note: g_game (0x140bfd3f0) is fight::FightMgr
(vtable 0x1407ffc30); the fight's states (0x1402d4770: 0 stage, 2 BGM, 3 flow, 4 result; +0x118 state, +0x11c
next) live in the fight::Fight task (vtable 0x1407ff998), a different object. v10.6.17's first build tested
g_game+0x11c == 3 (always 0): the cursor showed at the start, then went off for good, and the turbo seek never
ran.

Guards (kind 8 only; normal fights unchanged):

| hook | site | in a kind-8 fight |
|---|---|---|
| state guard | 0x1401609b0 (detour, 16 bytes) | after it: next state +0x114 and "after state 9" +0x5964 only 0 / 1 browse / 2 zone list / 5 option menu (v10.6.58, only with the hook below) / 9 return (else 1 / -1); a rewrite returns 0 so the change applies next frame (no spinning within a frame): no card menu (3), choice (4), tutorial, check window, commit (10), reset (11) |
| card click | mid 0x140162400 (15 bytes, cost_ui_card_click) | returns 0 via the game's `ret` at 0x1401660a0 (it would write slot 0's selection data at fighter+0xa50) |
| commit | mid 0x14015c4a0 (14 bytes) | back to browse (state 1) instead; the zone list jumps here on its result 4 |
| decide | mid 0x140162150 (18 bytes) | returns 0 via the same `ret` (decide button / key, also from the zone-list popup; it can run selection code on slot 0's data). v10.6.17: EXCEPT when its 7th argument (byte, [rsp+0x38] at entry; tested at 0x140162267) is set and the request (r9) is not kind 0xa: that is how a view-only list (FightCardSelectUI +0x5cf4 == 2, set by 0x14019fe80 at 0x1401a0040 = every zone list a spectator opens) closes on Decide or Back (card_select_ui_input 0x1401a7908): the game then only plays the decide sound and returns 1. v10.6.16 blocked it: the drop / soul / damage lists could not be closed. |
| option menu allowed | 0x140166060 (replaced) | v10.6.16-57: no (the zone-list popup has its own menu whose Concede calls fighter_set_lost directly, 0x1401a7513). v10.6.58: yes while the replay plays (`rp_mode` RP_PLAYING), no seek, restart or held-off toggles, and g+0x33e0 != 0, with the hook below; elsewhere exactly the game's code (`!0x140158d00(g+0x528) && g+0x33e0 != 0`) |
| option menu open | mid 0x14016a86b (17 bytes, option_menu_open 0x14016a7b0 right before vf38 opens the menu; both the browse menu and the zone-list popup's menu) | v10.6.58: FightMgr +0x258 (Final Turn) and +0x25e (Concede) = 0, so the menu can't return 1 or 2: its input 0x1401b7310 buzzes on item 0 at 0 (0x1401b7450) and ignores item 6 at 0 (0x1401b7489). Items 1-5 (cut-ins +0x259, VFX +0x25a, voice +0x25b, vibration +0x25c, confirmation window +0x25d) toggle as in a normal fight. Labels: fight_common_msg.mbb section 3 lines 1-7 |
| rear-guard list | mid 0x14015e4f5 (15 bytes, user_ctrl_zone_button rear-guard case) | v10.6.58: skips the bottom fighter's IsUser test (vf36 at 0x14015e52f, the only IsUser test in the field UI), resume 0x14015e53d: a unit's own list (its originalDress, cards in its circle) opens view-only like the drop. The key guide (0x140151c90) never asked, so before v10.6.58 spectators saw the list button on a dressed unit but pressing it did nothing (user report 2026-11-06) |

Not shown: the opponent's hand (slot 1's hand is built facing away, 0x140355ca0, and card_visible_to refuses
it); VIEW shows the other fighter's side instead (live watches since v10.6.16, recorded replays since v10.6.108). Audit 2026-11-06 (v10.6.58) of what a spectator can open,
by user_ctrl_zone_button's cursor zones: VC (1: soul and the VC stack), drop (11), bind (14), 15, 19, 16 and 18
(own side always, the other side when a card is face up), order zone (17: a card's own lists 0x18 / 0x19) as
before; rear-guards (2-6: originalDress) since v10.6.58; GC, deck, hand and soul as cursor zones have no list in
the game either. Still closed on purpose: the card menu (3: Call / Move / Play / overDress / ACT, actions only),
choices, check windows, commit, reset, Final Turn and Concede.

## Live spectating (v10.6.14, `spectate.c`)

A fight's recording rebuilds it (lockstep), so each fighter's DLL streams its recording, byte for byte as
replay.c writes it (a copy is kept in `rp_mem`), to the room members who are not seated, and a waiting
member watches it as a local kind-8 fight played by replay.c.

- **Transport**: the room hub (`menu::RoomFight` +0x2f0, class Msger) with message kind 0, which the game
  never uses. Detour of the hub pump 0x1402b6140 (called once per frame by RoomFight's update tail while
  the room state < 28, also during the fighters' own fights): pop every kind-0 message (hub_pop 0x1402b5cd0
  with game_alloc, freed through its vtbl[6]), then send what is due (hub_send 0x1402b60b0(hub, 0, data,
  size, slot), only to live handshaked peers 0x1402b6000 / 0x1402b7870). Limits from the hub: at most 990
  bytes per message, the receiver reads one message per sender per frame and keeps 32 per kind, so each
  message is a 16-byte header + at most 944 bytes, one chunk per spectator per frame.
- **Protocol** (`{u32 "VGSP", u8 type, u8 sender slot, u16 length, u32 session, u32 offset}`): BEACON
  (fighter -> every seat-0 member, every 90 frames, during the fight and 2 minutes after: seat, opponent
  slot, done, turn, decisions, bytes), WANT (member -> fighter: the stream from byte `offset`; also the
  subscription), DATA (bytes at `offset`). Members subscribe to every stream they hear, keep a buffer each,
  ask again from the first missing byte on a gap (after 60 frames) or a stall (180 frames), and save a
  finished stream as `Saved Games\VGDD2\Replays\<date>_Watched.vgr`.
- **Watching**: detour of the RoomFight state-8 handler 0x140223f90 (state 8 = a waiting member on the room
  screen). LIVE FIGHTS panel (top right) while the room idles in state 8 with my seat (+0x2ac) 0. WATCH:
  fade-out, the handler is skipped from then on; once faded, a FightSetup (ctor 0x140212cf0) is filled by
  replay.c (both records Net, kind 8, no hub), display options 0x1403589a0, and fight::Fight is created
  under the room's node (fight_task_create 0x1401c24f0). Its handle goes into RoomFight +0xb80, where the
  room keeps its own fights: the room draws nothing meanwhile and room errors are deferred (+0xed4).
  RoomFight stays in state 8, so its tail keeps the member list, the owner's table broadcasts and the hub
  pump running. The watch catches up at 16x to the newest decision, then plays as the fighters decide (bar
  "LIVE"). A rewind builds the fight again in place. When the fight task is gone: state 8 again (it fades
  back in), or 28 after a deferred room error; a room error during the watch stops it.
- **Pause while live** stops at the next decision (`rp_feed` holds it) instead of freezing the game loop:
  a frozen loop would stop the room's pump, and the fighters' games declare a peer dead after ~22 s of
  unanswered messages (the room owner's game then kicks it; ~60 s with v10.6.15). Since v10.6.16 every pause
  works this way.
- **VIEW (v10.6.16)**: each fighter records itself as slot 0 (the bottom), so the two streams of one fight are
  the two sides. `sp_pair` pairs them (each names the other as opponent; header RNG seeds `rng[0]/[1]` and decks
  `flat+0x10` cross-match); LIVE FIGHTS lists one row per fight ("Table N: A vs B", the lower seat's side).
  VIEW / V: `sp_switch_view` ends the watch fight like a rewind (`rp_restart`), `sp_apply_switch` loads the
  other stream into `rp` before the fight is rebuilt, then it seeks to the same decision (both streams hold
  the same decisions in the same order, slots the other way round), or back to the live edge if it was there.
  A swap mid-fight is not possible (bottom = record index everywhere: fighter+0x440, handles, UI, camera).
- **Rooms of 2-6 (v10.6.16; up to 16 since v10.6.106, see "Rooms of up to 16 players")**: all of a room's network structures have 6 member slots (game server +0x1c0 /
  +0x280 / +0x3f8, client +0x30f / +0x999 / +0xa40, SocketBase peers, Msger per-peer queues, RoomNegotiator,
  the owner's table broadcast with 6 records) and the room screen has 3 table rows (y 135 / 395 / 655); the
  capacity flows unclamped to the Steam lobby, the server and the joiners; tables = capacity / 2
  (0x14021f16c). Only the creation window's Capacity popup (menu::RoomCreateWin row 1, 0x14021a215) offered
  3 items "2" "3" "4". Mid hook there (15 bytes): the item list grows to 5 numbers + Cancel (0x1401f28e0), the
  window's MBBString vector +0x87d0 to 5 (0x1401f81f0 / 0x1401f8120), items made like the game's own, r14 =
  cursor = capacity - 2, resume at 0x14021a4ce (Cancel, open). Stored as index + 2. Capacity 7+ would write
  past the 6-slot arrays (host server tables, a 0x6c4-byte stack message, joiners' client tables).
- **Who watches (v10.6.20)**: message type 4 WATCH {u8 version, u8 on, u16 pad, u16 name[14] (UTF-16, like a
  flat record's +0x264)}. A watching member sends it to both fighters of the watched fight (the stream's `from`
  and its beacon's `opp`; header session = that fighter's own stream if heard, else 0) on the first pump of a
  watch and then every 1 s (wall clock: a watcher's frames are slow while it catches up), and {on 0} from
  `sp_end_watch`. Only from the room the watch began in (`sp_watch_rf`). A fighter counts it while it fights
  (`rp_mem_session` set, not done) when the session is its own stream or 0, keeps up to 6 by slot, drops one not
  heard for 6 s or disconnected (`sp_disc`), and clears the list when its fight ends. Names: the member's own
  room name if a source is known, else the name in its last recording's record 0, else "Player N"; drawn ASCII
  ("?" for others), like LIVE FIGHTS. Overlay (replay.c's `rp_sp_*` hooks, `sp_overlay_*`): the room's LIVE FIGHTS
  panel or, in the fighter's own room fight (kind != 8, pump seen in the last 0.5 s, at least one watcher), the
  label; hit id `RP_HIT_WATCHERS` -> `rp_sp_click(-1)` toggles the list. Clicks on it are kept from the game.
- Everyone in the room needs this engine (unmodded members just drop kind-0 messages; their queue holds 32).

Live spectating verified in game 2026-10-28 (user: "Spectating works!"). Browsing, VIEW and rooms of 5-6 are
not verified in game yet.

### Private Hands (v10.6.61, `privhands.c`)

Room setting (user 2026-11-06): when the room owner turns **Private Hands** ON, members watching a fight live
can't see the cards in hand. The fighters see their own hands as always; replays and saved `_Watched.vgr` files
show everything. Privacy is cosmetic: the stream still carries both decks, the RNG seeds and every decision.

- **The setting** is the game's own hidden room flag "Spectating Permission" (Create Room row 6, byte +0x8769,
  default ON), which already travels end to end and is acted on nowhere: RoomFight +0x169 -> RoomTask +0x409 ->
  net client +0x1a1 -> server +0x3b1 -> Steam lobby key `room_watchinggame` "true"/"false", written by the host's
  lobby_set_data 0x14003fa30 every frame. Kept with the game's meaning (1 / "true" = hands public, what every older
  host writes), relabelled "Private Hands" (`text_fixes.json`: fight_room.mbb section 1 key 6, Room Info section 4
  key 4, 4 languages) and shown the other way round (ON = byte 0).

| change | site | what |
|---|---|---|
| create window rows | .data dword 0x140abaa84: 3 -> 4 | the second ScrollList of RoomCreateWin (table 0x140abaa70 {cols, rows, origin part, cell part} x 2) gets row 6 (y 814-874); its toggle (0x140218ea1), draw and hand-on were already there |
| create window value | mid 0x1402197ae (16 B, where every value case joins: r10 = text, r14d = row, r15 = window) | row 6: r10 = text(0xa7, 8, !byte +0x8769) via 0x140280070 |
| Room Info row | 0x140226d55 `je` (6 B) -> NOPs | row 4 shown (row 5, Replay Watch Permission, stays hidden by the next `je`) |
| Room Info value | mid 0x14022717d (18 B, row 4's case) | r8 = !byte +0x8631, edx 8, ecx 0xa7, resume at the call 0x14022718f |
| hand rotation | mid 0x140355c3a (14 B, zone_rotation's slot-0 hand branch; stolen bytes rip-relative / rel8, so the callback ALWAYS resumes at 0x140355c66 after doing their work: pitch 20 from 0x1407c29c8) | roll 180 while hidden: the card turns over in place (DirectXMath RollPitchYaw, roll first), sleeve to the camera, same layout / cursor raise / mouse picking |
| card transform | 0x140355ca0 (detour, 15 B) | slot 0 zone 9 while hidden: matrix rows 0 and 1 negated (= roll 180) when a card's view is made (vf16 0x140342266), else a new hand card shows its face for a frame |
| card visible to | 0x1401271e0 (detour, 15 B; 5 callers, all UI: hover detail, zoomed detail, the option menu's triggers-left panel) | a slot-0 hand card asked by viewer 0 is answered as for viewer 1 (hidden unless revealed); the triggers-left panel counts the hand as unknown too |
| hand card numbers | 0x14033efe0 (detour, 15 B, FightAnimCard vf32) | power / shield / badges over the cursor's hand card skipped for slot 0 hand views (view +0x638 card, +0x144 slot, +0x146 zone) |

- **In force** (`ph_hide_now`): `ph_private` && `sp_watch == 2` (a live watch) && fight kind 8. `ph_private` =
  the room's lobby says `room_watchinggame` "false" (lobby id = net client *(0x140bfd240) +0x138, flat Steam API
  `SteamAPI_SteamMatchmaking_v009` / `GetLobbyData`), read on the room pump every 30 frames and when a watch
  starts. The watch then starts with the cursor on the VC, the bar says "Private Hands: hand cards are hidden"
  and LIVE FIGHTS rows say "hands hidden".
- Nothing else shows hand faces in a watch: choice windows (mulligan, search, look at the top, choose from hand)
  open only for a User thinker; looked-at cards sit in zone 0x22, never drawn; draws rise into the hand as sleeves.
  Not hidden (not hand): the bottom fighter's own ride deck / G zone lists (zone button cases 16 / 18 always open
  for the viewer's side; mid hooks at 0x14015e399 / 0x14015e493 could close them).
- Mixed versions: the row appears only for hosts with v10.6.61; spectators enforce it themselves, so a spectator
  on an older engine still sees hands.

Research 2026-11-06: session scratchpad `private_hands/room_setting.md` and `private_hands/hand_hide.md`. Not
verified in game yet.

## Online stability (v10.6.15, `netguard.c`)

Matches used to end on a short connection hiccup. Four game rules did it (Room, Free and Ranked share the
transport: Steam lobby + ISteamNetworkingSockets P2P links to the host's in-process SteamGameServer + the
game's own reliable layer, SocketBase, under the room hub):

| Rule in the game | Before | v10.6.15 |
|---|---|---|
| hub_pump 0x1402b6140 asks `SteamUser()->BLoggedOn()` every frame (wrapper 0x1402b6940 -> 0x14003d420); false once -> every peer dropped, hub failed (+0x488 = 2); on the host = the whole room | 1 frame | the wrapper is replaced: called from hub_pump (return address 0x1402b6349) it says "logged on" until Steam has been off for **60 s**; the other 30 callers (menus, the "unstable" popup machine) get the real answer |
| ISteamNetworkingSockets `TimeoutConnected` (config 25): no packet for this long -> ProblemDetectedLocally, client callback 0x14003bd40 closes the link | Steam default 10 s (the game sets no config) | **60 s**, set globally (flat `SteamAPI_ISteamNetworkingUtils_SetGlobalConfigValueInt32` from steam_api64.dll, looked up at run time) and on each link when its status says connecting / connected |
| SocketBase gives a peer up after N unanswered resends, 90 pump frames apart (receive/update 0x1402b79f0; add-peer 0x1402b73e0 writes N to entry +0x30) | 15 (~22.5 s) | **40 (~60 s)**: imm32 at 0x1402b749a. The "communication unstable" popup still comes at 10 resends (~15 s) |
| SteamNetworkClient LobbyChatUpdate 0x14003c770 (room mode) drops a member on Left / Disconnected / Kicked / Banned (`test [rdx+0x18], 0x1E`) | 0x1E | **0x1A**: "Disconnected" (0x04 = that member's Steam login dropped) no longer drops them; their game link decides (byte 0x14003c79e) |

Log (`vgdd2_engine.log`, lines `net: ...`): link status changes of both sides (hooks 0x14003bd40 room /
0x14003f6b0 host: state, end reason, Steam's debug text), Steam logon lost / back, lobby departures, the
room link going up / FAILED (hub +0x488, error kind +0x48c), a peer not answering (every 5 resends, from the
unacked vector [0x140c8f250, 0x140c8f258) `{+0 last send frame, +4 resends, +8 peer entry}`) and a peer given
up (entry +0xc = 3). The watch runs after every hub pump (one line in spectate.c's pump detour).

Limits: each player's game applies its own rules, so everyone needs v10.6.15+; a player whose game crashes or
loses the network for good is noticed after ~60 s instead of 10-22 s; a link that really closed is not
rebuilt (no reconnect). The host's own connection is still the room's single point of failure.
Not verified in game yet (needs two online players and a forced hiccup, e.g. Wi-Fi off for 15-30 s).

## Room list keeps itself up to date (v10.6.49, `roomlist.c`)
Report (2026-11-03): "sometimes a public room doesn't show up and you need its ID to search for it". The Room list
(menu::RoomList, update vf28 0x140228510; state +0x118: 1 search, 2 browse, 3 ID input, 4 join, 5 leave) searches
Steam once when it opens, on the Refresh button (0x162) and on the ID search (0x163) — always the SAME search
(RoomTask state 3, 0x140064bb9: gamemode == 4, app_version == lobby tag, dbg_matching == "RELEASE",
aging_matching == "false", worldwide since lobbypatch.py). The rows are filtered locally (0x140228e20): with an ID
typed, the room whose short_roomid matches (public or private); without one, every room whose room_open is exactly
"true". It never refreshes by itself. A host's lobby is searchable only once its room screen is up (LobbyCreated
0x140063b10 sets it unjoinable, the room screen 0x1402234eb -> 0x140060fe0 -> RoomTask vf62 0x140064760 makes it
joinable; Steam leaves unjoinable and full lobbies out of searches) and Steam needs a few seconds to list it, so a
list opened early stays empty and the ID search "works" only because it is a newer search. Live check 2026-11-03
(`modding/lobbyprobe.py`, read-only, same filters): every room's metadata complete (19 keys, room_open "true").
- While the list is idle (state 2 for 30+ frames, no ID typed), the engine runs the same Steam search itself every
  6 s (flat API from steam_api64.dll, polled with ISteamUtils IsAPICallCompleted / GetAPICallResult, LobbyMatchList_t
  510). Other rooms than the list shows (one appeared or went away) -> list refreshed like the Refresh button
  (+0x11c = 1, +0x124 = 1, ID left empty). Member counts only -> at most every 20 s. Two refreshes in a row whose
  game result still differed -> checks every 30 s (no refresh loop).
- The engine's search runs only in state 2 after the game's own result (Steam keeps one search at a time, the
  newest wins); leaving state 2 drops it; no answer within 25 s -> dropped.
- room_list_read_lobby_data 0x140063de0 post hook: a result without a room_open key is shown (RoomTask list node
  +0xa0 = 1); only "false" = private hides a room. Every list the game gets is logged:
  `room list: Steam found N room(s), M shown: 9942PS 2/4, ABC123 1/2 private, ...`.
- Joiner side only: hosts need nothing. Rooms from other packages (other lobby tag, e.g. dd2fan.38 vs dd2fan.42)
  never meet, not even by ID.

## Room join sounds (v10.6.75, `roomsound.c`)
User (2026-11-09): "Can we add a sound effect when someone joins a room and table you're in?" In a Room
(menu::RoomFight), once per room update (spectate.c's update detour 0x140221580 calls `rj_room_frame` after the
game's update), the engine plays two of the game's own sound effects through its SE player 0x140077370
(id, restart, volume, bank), so the in-game sound effect volume applies:

| When | Sound | Id |
|---|---|---|
| someone new is in the room | SE_COM_HELLO (the fight-ready screen's chime, 2.1 s) | 0x100003F |
| someone sits down across from me at my table | SE_COM_START (2.3 s) | 0x100004B |

- Members = the room's network client *(0x140bfd240) (the host has one too), +0x30F + slot * 0x117, +0x4C present.
  The member across = the room negotiator's record whose seat faces mine (seats 2t+1 / 2t+2; records rf+0x298,
  count rf+0x28C, 0x18 each: +4 slot, +8 seat; as room_opponent_slot 0x14021e6b0), only while that member is present.
- No sound (changes are taken in silently): the first 2.5 s after the room screen (state +0x118 == 8) first shows
  (the list of a room I just joined fills in), while a fight of this room runs (+0xB80: my fight or a live watch),
  while the room closes (state >= 28). A member counts as new only after 2 s away (list blips); the same member gets
  the same sound at most every 5 s. Sitting down myself where someone sits already, or someone at another table: no
  sound. Two arrivals in one frame: one sound; a table sound wins over a room sound in the same frame.
- Each sound is logged: `room: Kai sat down at my table (slot 2): sound 0x100004B`.
- Sound ids are table/common/sound/snddata_win.tbb section 2 (76-byte rows: +0 id, +4 path under sound/se/); 0x1000031
  .. 0x1000068 are the common/ menu sounds (0x1000032 SE_COM_CANCEL, 0x1000035 SE_COM_DECIDE, 0x1000039 SE_COM_ERROR).
  SE_COM_MATCHING 0x1000042 has a loop (smpl chunk, the matchmaking search sound, stopped by 0x140077520): not used.
  To change a sound: RJ_SE_ROOM / RJ_SE_TABLE in roomsound.c.

## Room settings after the room is made (v10.6.97, `roomset.c`)
User (2026-11-13): "Can we make it so we can change room settings once the room has been created? It's pretty
annoying needing to create a new room if you wanna change a single setting."

**For players.** The host's room has a 4th item **Room Settings** in its side menu, under Disband (v10.6.103; v10.6.97
had an overlay button at the top right). It opens the same window as Create Room, filled with the room's settings. OK changes the room for everyone in it; Cancel
changes nothing. Members see a line saying what changed ("The host changed the room settings: Fight Regulation:
VINTAGE, Time Limit: 300 s"); the host sees the same. What can change: Welcome Message, Fight Regulation (STANDARD,
VINTAGE, VINTAGE (ONE CLAN), STANDARD (SNEAK PREVIEW), EXTREME), Time Limit, Damage at the Start, Show in Room List
(ON = public; the English labels said "Privacy Settings in the List" / "Private Room" and read backwards until
the 2026-11-14 text fix), Private Hands. What stays: **Capacity** (the room's tables and member slots are set up once) and a switch
into or out of **D SKILL STANDARD** (its Skill Select panel is built when the room starts); the line says so. The button
refuses (with the reason) while the host sits at a table, while a table has both seats taken (a fight is starting or
running there), during a Sneak Preview vote / deck build, and while someone in the room has an older engine (named).

**Where the settings live.** One 0x1B-byte block, same layout everywhere: +4 Welcome Message index, +8 Capacity, +0xC
regulation (0 / 1 / 2), +0x10 Time Limit (s), +0x14 Damage at the Start, +0x18 open (Room list), +0x19 watching game
(Private Hands, inverted), +0x1A watching replay (off = One Clan / Sneak Preview). Copies: RoomCreateWin +0x8750
(+0x87B0 cancelled); RoomFight +0x150 (host); **RoomTask +0x3F0** (what room_settings 0x140060950 returns: the room
screen, Room Info, the deck picker and every fight start read each player's own copy); network client +0x188; host
SteamNetworkServer +0x398 (= the lobby keys room_comment / room_regulation / room_fighttime / room_startdamage /
room_open / room_watchinggame / room_watchingreplay, written by lobby_set_data 0x14003FA30 every frame). EXTREME is
g_ex_pick (clanfmt.c) -> lobby key dd2fan_extreme (exfmt.c).

**How.**
- The side menu (v10.6.103): room_tables_setup 0x14021F0D0 builds it as menu panel 1, a 1-column ScrollList with rows /
  visible rows 3 (0x14021F3E2) and a view 3 rows high (0x14021F403); mid hook 0x14021F447 (r12 = rf+0x1E8) makes it 4
  in the host's room (rf+0x1B1), not in D SKILL STANDARD rooms (their Skill Select panel is built in the same pass). The
  draw 0x14021BE70 skipped item 3 (`cmp r14, 3` immediate at 0x14021C005 -> 0x40); its text (mid hook 0x14021C00C) =
  "Room Settings" (texts from fight_room section 9 via the table 0x140ABAB10 {0, 1, 3, 4}). State 8's decide on panel 1
  (mid hook 0x140224156, eax = item - 2): item 2 = Disband / Exit (state 9) as before, item 3 = the request. The change
  notice is an overlay line under the menu (centre x 1561, y 452, wrapped to 500 px).
- Request -> game thread (spectate.c's state-8 frame calls `rs_room` first): checks, fade_out_start 0x140288890(7), wait
  fade_out_done 0x140288870, then RoomFight state 19 (the Room Info state). Its handler 0x140224300 is detoured: while
  editing, `rs_edit_frame` makes a menu::RoomCreateWin under the room as state 1 does (node 0x1404ED860 named
  "RoomCreateWin", 0x8848 bytes, ctor 0x1402200C0(mem, 0), task_add / task_start); the window fades itself in (its
  state 2). Mid hook at the end of its defaults (vf12 0x140218AB0, site 0x140218BA1, rbx = window) writes the room's
  block (with capacity) and g_ex_pick. Every frame it lives: its block, cancel flag and g_ex_pick are copied. Gone
  (it fades out and kills itself) -> RoomFight state 8 (which fades in) and the change is applied.
- Apply (host): capacity kept, D SKILL switches kept, refused if a table has both seats taken or a member has no HELLO;
  else RoomTask / client / server / RoomFight blocks (never +0 or the capacity), g_ex_pick, and a `VGRS` SET over the
  room hub (kind 0, spectate.c routes the magic to `rs_on_msg`) to every member: {seq, block values, extreme, changed
  mask}. While the window is open `g_ex_room_hold` keeps the dd2fan_extreme key at the room's value.
- Members: a SET from the owner slot (negotiator record with the owner flag) with a newer seq goes into the RoomTask and
  client blocks at once, or after the member's own fight ends; on the room screen state 8 starts again (its first
  frame re-checks the selected deck for the table cells). Each member's engine sends HELLO to the owner every 3 s;
  the host counts a member able for 10 s after one. One Clan / Sneak Preview / EXTREME / Private Hands keep reading
  the lobby as before.
- Log lines start with `room settings:`.

**Not done.** Capacity (needs the table panel, the Steam member limit and the slot tables redone live), D SKILL
STANDARD switches (Skill Select panel), the window's own texts (it still looks like Create Room).

## Rooms of up to 16 players (v10.6.106, `bigrooms.c`)
User (2026-11-14): "currently the room limit is 6 ... I still want to do it if it's possible." A room now holds up to
16 members at up to 8 tables (Capacity 2, 3, 4, 5, 6, 8, 12 or 16). Every structure of a room that had 6 member slots
has 16; all of it goes in or none (the log says `rooms: up to 16 players, 8 tables` or why not; without it rooms stay
at 2-6 and `rm_slots()` says 6).

- **Byte patches (171)**: `modding/re/bigrooms_sites.py` lists every instruction (address, field, the game's value,
  the new one); it decodes them from the exe, checks the old value and writes `bigrooms_sites.h` (old + new bytes,
  layout `#define`s). The engine checks every site before it changes any. Rerun it after changing the layout.
  **Find sites with a linear sweep, not the .pdata function list**: small leaf functions have no .pdata entry and
  hide between known ones (v10.6.111: the auth set's handle setter 0x140040250 = the 16-room crash; v10.6.112: the
  host's "every link is up" check 0x14003e6d0 = stuck on "connecting", plus the kick 0x14003e750).
- **SteamNetworkClient** (0xc50 -> `CL_SIZE`): member records (+0x30f), SteamIDs (+0x999) and per-sender receive
  queues (+0xa38) moved to a tail (`CL_MEM` / `CL_IDS` / `CL_Q`); ctor / deleting dtor wrapped (16 tail queues); the
  departed-slot list reserves 16. Its P2P auth set (+0xa20) holds 16 players (`AU_SIZE`, the game's int at +0x80);
  init / clear / get / add replaced, and (v10.6.111) its connection-handle setter 0x140040250 (`mov [rcx+0x30], edx`:
  +0x30 is player 7's pointer in the grown set; v10.6.106 crashed on the first room of 7+ when the host checked slot
  6 through 0x140040420 -> CSteamID::IsValid 0x14003b640).
- **SteamNetworkServer** (0xa88 -> `SV_SIZE`): connections, pending connections and member infos moved; the two
  connection tables sit at `0x55 << 5` / `0x65 << 5` because the game addresses them as `(slot + k) << 5` with an
  8-bit k.
- **Member list** (server -> every member, ~3.5 times a second): the game's was 0x6c4 bytes on the server's stack (6
  slots). Now the engine's own on both ends, sized by the room: `{u32 4, u16 'RM', u8 n, u8 0, present[n], n x 0x117
  records, n x u64 SteamIDs}` (server mid hook 0x14003f129, client 0x14003b980; the client's size check lets every
  size through to the engine, which refuses anything else, e.g. the game's own 0x6c4 list).
  **Why it matters:** a member drops every hub message whose sender's SteamID is not in its copy (net_client_receive
  0x1f7 looks it up in `CL_IDS`), and the game sends the list unreliably. v10.6.141 (after the first 6-player test:
  3rd table slow to join, tables flipping, waiting members' messages to fighters unanswered for up to a minute): n =
  highest connected slot + 1 (the client clears the slots past n), and a list that changed goes out reliably (at
  most every 500 ms); unchanged copies (unreliable, as the game's) every 2 s instead of ~3.6 a second, because the host
  also relays every fight's messages (the user felt fights slow down with more than 4 people). Logs: `rooms: host: connected slots ...`,
  `rooms: slot N is here / left`, `rooms: no member list from the host for 3 s`.
- **Room transport**: SocketBase's peer table (6 x 0x34 from +0x0c, addressed with 8-bit displacements) grows in
  place to 16, SocketSteam's fields behind it move by `SK_D` (object 0x160 -> `SK_SIZE`; the game's copier of them
  0x14039d480 is shared with another class, so its 12 SocketSteam callers call `rm_sock_copy` through a stub near
  the exe). The hub's (class Msger, always inside another object) per-peer queues 7-16 live in a side table keyed by
  the hub (`rm_hub_*`): created after its 6 (0x1402b541f), freed in its dtor (0x1402b568f), used by hub_pop
  (0x1402b5cec), hub_pump (0x1402b629e) and the drain 0x1402b5af0; disconnect-all 0x1402b5d80 replaced.
- **RoomNegotiator**: entry / invite vectors reserved for 16; the owner's table broadcast (kind 6 type 3, 6 fixed
  records on the stack) built by `rm_neg_send` (0x140204a54, every entry, at least the game's 0x68 bytes because the
  game's receive copies that much first) and read by `rm_neg_recv` (0x1402043b5, any record count).
- **Room screen**: the table status list / cell panel hold 8. The table list is a real ScrollList (3 rows visible)
  that scrolls itself but whose drawing ignored the scroll: `rm_room_frame` (from spectate.c's RoomFight update hook)
  moves layout part 0x1ff (fightmenu sheet: the first table's y, also used for the selected table's buttons) up by
  the rows scrolled (`top` = list +0x64 / part 0x206 h, rounded), the draw skips tables out of view (0x14021ce9d,
  always-resume hook that runs the 4 instructions it took itself) and keeps stencil numbers 0x75..0x77 (0x14021d0e6).
  The part's own y comes back when the room closes, when it has 3 tables or fewer and before room_tables_setup reads
  it. TABLE digits 0x62 + t exist for 1-9. Scrolling is the arrow keys (user-tested). v10.6.113: after sitting down
  at table t the room plays cell t of its side menu's 2-cell panel rf+0x4d58 (0x140224237; table 7 crashed), so the
  cell-play helper 0x14004bd80 is replaced by a bounds-checked copy.
- **Capacity popup** (spectate.c): 2 3 4 5 6 8 12 16 (a WindowSelect popup grows with its items: 6 rows were seen
  in game; kept to 8 + Cancel). The game stores index + 2; `rc_popup_tail` (from clanfmt.c's popup result hook
  0x14021a5fc) stores the number. Without that hook the list is 2..9.
- **Other modules**: spectate.c (watchers, subscribers, streams 2 x 16, names), roomsound.c, roomset.c (HELLOs, busy
  table 1..8), sealed.c (`SLV_SLOTS`), netguard.c (16 peer entries), ranked.c read members through `rm_slots()`,
  `rm_member(cl, slot)`, `rm_member_id(cl, slot)`. LIVE FIGHTS lists up to 8 fights (`RP_LIVE_ROWS`).
- Everyone in a room needs this engine. Bandwidth: the host relays everything; a 16-player room's member list is
  ~4.6 KB to each of 15 members ~3.5 times a second (~240 KB/s up for the host), a room of 8 about a quarter of it.

## Hide the result screen (v10.6.79, `resulthide.c`)
User (2026-11-10): "can we make an option to hide the result screen so we can still observe the board before
exiting?", then "Yes, add it" to zooming into cards while hidden. On the Received Vanguard Point list after a fight
(also in replays and watched fights), a button **HIDE RESULTS (V)** sits bottom right. It, or the key **V** (game
button 0x8000, a pad face button), hides the whole WIN / LOSE screen and gives the field cursor back: move it over the
board like in a replay, decide opens a zone's list (drop, soul, damage, originalDress, ...), Detail (cancel / C) zooms a
card. View only (replay.c's browse guards): no card menu, choices, commits, option menu (Final Turn / Concede).
**SHOW RESULTS (V)** or V close any list / zoom, switch the cursor off and bring the results back; the screen never
leaves while hidden, and the press that brings it back does not leave either. Sounds: hide SE_COM_CANCEL 0x1000032,
show SE_COM_WINDOW_OPEN 0x1000051.

- fight::FightResultMgr (vtable 0x1407ffd78, 0x4640 B, made by fight_update at 0x1402d4e52): update vf28 0x14018bb60
  (+0x110 state, +0x114 next, +0x11C change flag; 4 = VP list: button 0x1000 (0x14028d190) or layout button 0x69
  (0x1402bf780 on +0x148) -> SE 0x1000035, state 5 ... 7 task_kill); draw vf31 0x14018b000 = everything of the
  screen (full-screen sheet via sheet_sprite_draw, bonus window +0x3F98 (0x140189020), WIN / LOSE logo AnimControl
  +0x45B8, layout +0x148 (0x1402bf350)).
- Hidden: the vf31 detour returns at once; replay.c's update detour asks `rh_frame` first, which returns 1 (skip the
  game's update): nothing of the screen runs, so no press reaches it.
- Game buttons (input_default_assign 0x1403a2b50; keyboard logical keys -> DIK = index + 1): 0x1000 Z / Enter /
  numpad Enter, 0x2000 X / Backspace, 0x4000 C, 0x8000 V; pad buttons 12-15 -> 0x2000 / 0x1000 / 0x8000 / 0x4000
  (0x14028e560 swaps 0x1000 / 0x2000 and 0x4000 / 0x8000 by pad type). In state 4 nothing else reads 0x4000 / 0x8000
  (the fight's user control, which opens card details with 0x4000, is off from Fight state 4).
- Cursor: Fight state 4 switched off fight::FightUserCtrl (user_ctrl_set_active 0, 0x1402d4d24), the cursor's on
  byte (+0x5908 +0x10, 0x1402d4a1e), the 3D cursor (FightAnimCtrl g+0x180 via 0x14016f500 -> anim_ctrl_cursor
  0x14034a010, task flags +0xD0[2] |= 4 via 0x1404ea790) and the field marker (anim_ctrl_field 0x14034a0f0, +0x2B20 = 0
  via 0x14034d540), and closed the card zoom (FightCardDetailUI vf39 0x14019a530). Hiding: user_ctrl_reset 0x14015b810
  (closes every select window, zeroes the old request copy +0x148 (0x57B8 B), state_request 0 -> 9 -> 1 browse),
  +0x5958 = 1, cursor_set 0x14015a1d0(slot 0, zone 1 = VC), cursor on (kept on by replay.c's state guard), 3D cursor +
  field marker on. Showing: user_ctrl_reset, cursor on byte 0, +0x5958 0, zoom vf39, 3D cursor + field marker off.
  Byte checks of the fight-end code (0x1402d4d1f, 0x1402d4da9, 0x1402d4db1) and the helpers; else view only.
- Any other state, a new result screen or a replay rewind (rp_skip_result) = shown (cursor off first). The button
  and the guards count only while the update ran within 300 ms; a fight torn down while hidden: dropped without
  touching the next fight's controller.
- Log lines: `result screen: hidden, the cursor browses the board` (or `hidden (board view)` without browsing) /
  `result screen: shown again`.

## CPU FIGHT REPLAYS button (v10.6.82, `cpubutton.c`)
User (2026-11-10): "instead of overlays? can we not bake them into the UI?" ... "i was more so talking about buttons
like Replay in CPU Fight Screen" -> "Native + screenshots". The button that opens replay.c's REPLAYS panel (click or
F8) is a header button like the deck list's "[C] Preview Deck", drawn with the game's own sprite and text calls
inside menu::CpuFight's draw (vf31 0x1401EAF60, vtable slot 0x1407BBBA8 wrapped: the game's draw, then the button):
screen fades and popups cover it like the rest. Lined up from screenshots of the running game: plate x 1432 y 57,
205 x 60 (the screen's format plate Standard / Vintage is x 1645-1902 y 57-117), F8 key 36 at +20 +12, "Replays" at
height 35 from +67 (+1 down); red plate under the mouse; fades in over 150 ms when the screen settles.

- Art: ui/common/keyassign/key_button (ui sheet 5) 2 / 3 / 4 = left end 30 x 60, 1-pixel middle, right end (red 5 / 6
  / 7). Keys: the device key sheets 0x140C8F110 are xbox / ps4 / ps5 / switch / keyboard (entries 0-4, paths at
  0x140ACA270); ui_sheet_by_id 6 only ever gives a pad's, the keyboard's is 0x14027FE40() (entry 4, 224 sprites, F8 =
  64). Its key parts have byte +0x14 = 1: drawn CENTRED on the part x, y (0x1403B8490 turns it into quad flags
  0x1400); `cb_box` boxes such parts around their point. Text: a TextObj like the deck names (font 1 for height 35).
- Shown while replay.c shows the button (CPU FIGHT idle: state 0, not changing, no fight) and the game's draw ran
  (+0x108, no sub-screen task +0x49E8, *(0x140D10E20)+0x120). Each frame it draws, it gives replay.c the box
  (`rp_native_rect`, `rp_native_tick`): clicks and F8 stay in rp_on_message; replay.c draws its old overlay button only
  when nothing was drawn here in the last 250 ms (hook not installed, art missing, a fault).
- `vgdd2_ui.ini` (next to VGDD2.exe, optional): `replays_x / _y / _w / _h`, `replays_key_dx / _key_dy / _key`,
  `replays_text_dx / _text_dy / _text_h`, `replays_fade_ms`, `replays_hover` (`key = value`, `#` / `;` comments),
  checked twice a second and read again when it changes; no file = the built-in values above.
- Log lines: `cpu button: CpuFight draw wrapped ...`, `cpu button: vgdd2_ui.ini read: ...`, `cpu button: first frame
  drawn by the game (... keys keyboard F8, fonts ..., label width N)`.

## [Mental Pollution] unit badge (v10.6.18, `mpbadge.c`)
The field shows a small state icon on a unit: the game's own come from the fight sheet `ui/fight/fight`
(Hollow = sprite 439, a ghost; Malwyrm = 440). A unit in [Mental Pollution] (status 494) now shows the
user's badge, sprite 665, in Hollow's slot. The badge pass (0x140343fe0) asks `card_is_hollow`
(0x1401185f0) from 0x140344cfd; the engine answers yes for a polluted unit there only (return address
0x140344d02; the 4 rules callers keep the game's answer) and, at the draw (0x140344e3d,
`mov r9d, 0x1b7`), passes sprite 665 with Hollow's position and size. Display only.

The sprite is not in the game: `python -E modtool.py build-icons` appends it from `icons/icons.json`
`"unit_badges"` (`icons/mental_pollution.png`, cropped and scaled to Hollow's 78 px height, one new page
`FightBaseMod_8888`; atlas.add_unit_badges), and the friend package does the same. The sprite routine
does not bound sprite numbers, so without sprite 665 the engine skips the badge and logs it once. A unit
both hollowed and polluted shows Hollow (no deck can do both). Log: `MP badge: ... drawn` (first 3).
Not seen in game yet.

## Lightning on paralyzed units (v10.6.97, `paralyze.c`) - REMOVED in v10.6.179
User 2026-11-16: "remove the paralyze sparks it never worked": `paralyze.c` and `make_paralyze_sparks.py` are deleted, the
fight sheet is rebuilt without the sprites (`build_fight_badges.py`); 668-674 are the author's Love and Berry badges now.
History of what it was: user 2026-11-08: Vanguard ZERO's paralysis look on units that cannot stand during their next stand phase (Mega Colony,
Star-vader ...), beside Link Joker's own lock look; "use the exact effect from zero". Action 146 gives status 0x45 (the
stand phase query 0x14012c310 drops those units). A mid hook at 0x14034392c, just before the unit badge pass is called
from the unit draw 0x1403437f0, draws fight sheet sprites 668-675 (8 loop frames, ~70 ms each, ZERO's lightning strips)
flat on the card with the game's badge matrix 0x140342d90 (last argument 0 = turned 270 degrees about x) and
field_badge_draw 0x140342540, plus sprite 676 (ZERO's paralyze-start flash) once for 350 ms when a unit is first seen
paralyzed (notes cleared at fight setup). Sprites from `Modding Stuff/tools/mod_pipeline/make_paralyze_sparks.py`, glow
blend part byte +0x31 = 1. Shown while: status 0x45 active (the game's check), unit rested, on circle 1-6, and the
owner's next stand phase not yet past (creation turn +0x28 of the status record; phases 1 stand ... 6 end). Display
only: CPU, online, replays and spectating all draw it from the fight state. Size: PZ_SCALE 0.75 (a guess, tune from a
screenshot). No sprite 676 in the sheet: nothing drawn, logged once. Log: `paralyze sparks: card N ...` (first 3).
Not seen in game yet.

**SweetLink badge (v10.6.104):** the same slot draws sprite 667 (`icons/sweet_link.png`, a bell-and-heart
charm, icons.json `"unit_badges"`) on a unit in the SweetLink state. The DZ-LBT02 cards have no status
for it (each ability checks "your soul has another card with the same card name", kind 5 zone 0x80055),
so `sl_in_state` checks it: the unit has the name of one of the keyword cards in `slb_keyword` (base ids
17004 Vraty, 17009 Ricorie, 17028 Sucre, 17038 Parlket, 17052 Uiteena, 17072 Squeela, 17084 Benalmia,
17085 Pecerne; printings match by name, Hamstera 091 has no keyword) and its owner's soul (fighter zone
list position 10, +0x470 + 0x28 x position) holds another card with the same `card_name_of` name.
Hollow > [Mental Pollution] > SweetLink. Log: `MP badge: SweetLink badge drawn (sprite 667)` (first 3).
A new card with the keyword: add its base id to `slb_keyword`.

## Stray Garden World badge (v10.6.24, `worldbadge.c`)
Beside each player's side the field shows their World: the World badge pass (0x140350730) draws, for a
player whose World is Dark Night (status 0x12) or Abyssal Dark Night (0x13), an emblem (an animation of the
AnimControl at field+0x2be8, slots 2/3 or 4/5 = fight sheet GTMA nodes 465 / 475, made of sprites 401-410:
rings, glow, smoke) and on it a label from the language sheet `ui/fight/fight_language` (sprite 0x37 黒夜 /
0x38 深淵黒夜, drawn by field_badge_draw 0x140342540). A player whose World is Stray Garden (status 495,
action 445, v10.6.6) now gets the user's Stray Garden circle there instead, fight sheet sprite 666. Three mid
hooks: at each side's "Abyssal?" check (0x1403507e7 side 0, 0x140350a41 side 1; the callback makes the
game's call itself and always resumes: Abyssal -> the game's path, Stray Garden -> the drawing path with anim
slot 0x7FFF (every AnimControl call there bound-checks it: no emblem, no darkening), the sprite in r15 / esi
and the FIGHT sheet in r13), and at the start of side 1 (0x140350a0a) to put side 0's r13 back (the function
restores it in its epilogue anyway). Dark Night / Abyssal win if a player has both. Display only.

The sprite comes from `icons/icons.json` `"world_badges"` (`icons/stray_garden.png`), appended after the unit
badges by `build-icons` (atlas.world_badge / add_unit_badges): its longer side `size` px (128) and its centre on
`centre` (32, 32) of the label space (labels start at 0, 0; 黒夜 63x40, 深淵黒夜 63x64). Moving or resizing it is
a data change only (edit size / centre, rerun build-icons). Without sprite 666 the badge is skipped (logged
once). The World-change notice (CONT update state 5, 0x140327060) still knows only Dark Night / Abyssal. Log:
`World badge: side N World is Stray Garden, badge drawn` (first 3). Not seen in game yet.

**v10.6.37 (the badge did not show):** the drawing path takes the label's draw parameters (x, y, scale x/y,
rotation, opacity: rbp-0x60, 0x20 bytes) from the current frame of anim slot 0 / 1 (0x1402bd3e0(ctl, side,
&params, 0) at 0x140350877 / 0x140350ad5). Those slots are the World appear / disappear animations (GTMA 0xe9 /
0xea) that the World state machine 0x140353450 plays only for Dark Night / Abyssal, so the Dark Night label fades
with them, and Stray Garden got the idle slot's frame. Two more mid hooks at the parameter setup
(0x14035084a / 0x140350aa5, 28 bytes each, before that call) do the setup with the game's defaults (x 0, y 0,
scale 1, rotation 0, opacity 1) and skip the call when r14 = 0x7FFF (the Stray Garden path); Dark Night runs the
game's bytes. The badge pops in and out with no fade. Log once per side: `World badge: side N Stray Garden drawn at
scale 1, opacity 1 (anim slot N frame, not used: ... opacity X)` = what the slot would have given.

## Booster Pack filter past 64 packs (v10.6.25, `packfilter.c`)
The deck builder's Booster Pack filter has one tile per supply_list booster row (pack number = row = pack_list
section). The card filter object (menu::CustomFilterObj, 0x180 bytes) keeps one u64 per filter category side by
side at +8 + 8*cat (category 8 = Booster Pack at +0x48) and indexes them as one bit array, so pack 64 would be
category 9's bit 0: the game held 64 packs (0-63), and the mod already uses 60 (56 game + DZ-BT09, BT10, DZ-BT10,
CUSTOM). Packs 64-255 now live in an engine table per filter object: the filter's test (0x1401cea70), set
(0x1401cebe0) and reset (0x1401cead0) are replaced (the game's code for every other category and for packs 0-63:
the self test runs the game's own test/set side by side with these over 4000 random changes), and the card check's
wrapper (0x1401cea20, the only caller of the check 0x1401ce2f0) handles the Booster Pack category itself when a
filter has packs 64+ (card in any selected pack 0-255 -> the game's check runs with +0x48 cleared for that call;
else filtered out). Filters without packs 64+ run the game's check untouched. The game never copies the masks raw
(the filter menu copies tile by tile through test/set), and a filter in its constructor state (+0x90 = 0) starts
with no packs 64+. Up to 32 filter objects can hold packs 64+ at once (the least recently used gives way, logged).
`modtool build-packs` takes up to 256 tiles and refuses tiles 64+ while the game folder has an older engine.
Selling a pack 64+ in the shop also needs a `g_extra_shop` row (EXTRA_SHOP_MAX 8) and room in the save's per-pack
records (body+0x68114 + 8 * pack). Card detail screens list packs from a fixed 56-entry table (no line for 56+,
as before). Log: `pack filter: on ...`, `pack filter: filter ... has packs 64+, card N ...` (first 3).
Not seen in game yet.

## Start-up logos skipped (v10.6.26, `introskip.c`)
The logos at start-up (Bushiroad Games, FuRyu, ..., the warning and the autosave notice) are one task, LogoMgr
(update = vtable slot 28, 0x140359ef0): state 0 loads `ui/logo/Logo.gtx` + `table/logo/logo.mbb`, state 1 waits for
the loads and fades in, state 2 shows 5 pages (60-120 frames each), then an instant fade-out, state 3 waits for the
fade and ends the task. When it ends, the game picks the next scene itself (first-time settings when none are saved,
otherwise the title). The patch (24 bytes at 0x14035a179, all surrounding bytes checked first) makes state 1 do
state 2's ending: instant fade-out (0x1402888b0(0, 1)) and state 3. Save data etc. load in the Boot scene before
the logos, so nothing else waits on them. Log: `v10.6.26 start-up logos: skipped`. No setting: always on.

## Refresh Rate 30 / 60 / 90 / 120 (v10.6.45, `fpsoption.c`)
Options > Refresh Rate (item 15, `table/option/option.tbb` type 8) stores the frame rate itself in the settings byte
g_options+0xF (0x140cfb760; save slot 0 body+0x6861F = `savedata.REFRESH_RATE`): 30 or 60 in the plain game. The
screen's choice count is hard-coded (`mov dl, 2` at 0x1402382c8, patched to 4); index↔value go through 0x140238590
(index of item), 0x140239230 (set item) and 0x140238780 (value printed with "%d"), hooked for item 15 only, choices
{30, 60, 90, 120}. settings_apply runs at every change: the draw-rate mid hook (0x140083b02) draws at 90 / 120 and
asks for the same logic rate (`g_logic_want`), which `rp_online_ticks` (replay.c, once a frame) writes to app+0x16c,
so 90 = 1.5x and 120 = 2x as fast. Online it is held at 60 (v10.6.22; online fights at up to 90 since v10.6.48,
below) and goes to the chosen rate afterwards.
30 / 60 keep scene_setting.json's logic rate (60 unless `modtool set-fps` changed it). Without the engine the game
reads 90 / 120 as 60. The package puts its default (90) into the save on the first install (`install.exe fps N` sets
it without the game); uninstall sets it back to 60. Log: `v10.6.45 Refresh Rate option: 30 / 60 / 90 / 120 (ok)`,
`refresh option: the game's logic runs at N ticks`.
v10.6.55: the screen keeps a second copy of the choice count (0x1402384c0, case 15 `mov dl, 2` at 0x14023851f) for
the row's left / right arrows (0x140236610); it is patched to 4 too (before, the right arrow vanished from 60 up
although left / right still reached 120).

## Online fights at 90 (v10.6.48, `onlinefps.c`)
v10.6.22 held the logic at 60 whenever the game was online, because the network code counts logic ticks: hub_pump /
socket_peer_update (keepalive + resend every 90, give up after 40 resends), RoomFight / RoomNegotiator (owner broadcast
every 60, table handshake 60 / 180), fight::NetworkFight (300 / 900-tick waits for the opponent's records),
fight::FightActSync (a sync point in the fight: gives up after 2400 ticks and ends the match). Now an online fight
(FightMgr present and online-connected, 0x14016fe90) runs at the chosen rate, at most 90; rooms, lobby and matchmaking
stay at 60 (`of_online_rate`, applied by `rp_online_ticks`). While it does (`of_active`), the tasks that run that code
update on 60 of every 90 logic steps (one decision per step from a step counter in replay.c's step hook 0x1403c87c1):
vf28 detours of menu::FreeFight 0x14020b7f0, menu::RankFight 0x140213d50, menu::LocalFight 0x1401fb550,
menu::DSkillFight 0x140207090, MatchMakeTask 0x14005e200, RoomTask 0x140064aa0, fight::NetworkFight 0x140359050, and
RoomFight through spectate.c's update detour 0x140221580. FightActSync's limit (imm32 at 0x1400f635e) is set to 40 s
of the current rate (3600 at 90). The fight itself is lockstep on decisions (no frame counts) and its turn timer is
wall-clock (FightTimerUI, QueryPerformanceCounter), so two players at different rates stay in step: the faster one
waits for the other's next decision. Without every hook online stays at 60. Log: `v10.6.48 online fights at up to 90
ticks, network tasks at 60 a second (ok)`, `replay: online: the game's logic runs at 90 ticks (it is set to N): online
fight, ...` at a fight's start and `... at 60 ticks` after it.
v10.6.57: watching a Room Fight live (spectate.c `sp_watch == 2`, a kind-8 fight fed by the stream, no hub of
its own) counts as an online fight too, so a spectator on 90 / 120 watches at 90 like the fighters; RoomFight keeps
its 60 updates a second. While the watch runs several steps a frame (catch-up 16x, 2x / 4x: `rp_loop_k > 1`) the
throttle stands aside and spectate.c's rule (room update on a frame's first step only) applies alone.

## Navigator pictures of fan characters (v10.6.46, `navpic.c`)
A Room table seat shows its player's navigator (main menu character, g_save +0x40038) as sprite 0xB9 + navigator - 1
of `ui/menu/fightmenu/fightmenu.gtx` (232 sprites: 0xB9-0xE6 = characters 1-46, 0xE7 unrelated; the sprite routine
0x1403b7630 has no bound). A fan character (47-57) as navigator drew a wrong sprite (47) or crashed (48+; tester
2026-11-03, navigator 51, room_tables_draw 0x14021d412 -> 0x1403b80c3). The same sprite number is built at five
places (`add r9d, 0xb9` at 0x14021d3b1, 0x1401ed656, 0x1402014fc, 0x140201782; `lea r9d, [rsi+0xb8]` at
0x14022b1d7); a mid hook after each rewrites r9 for numbers past 46: Yu-yu (DD1) 55 / Tohya (DD1) 56 -> 19 / 21
(only while they are Dear Days 1 art lines in vgdd2_fanchars.txt), any other -> -1 (no picture); a sprite the sheet
lacks -> -1. Characters 1-46 untouched. Log: `navigator pictures: 5 of 5 sites ...`, once per character
`navigator pictures: character N ...`.
v10.6.47: the fan fighters' own pictures are fightmenu sprites 232 + N - 47 (`navpics.py` makes them from each
fighter's VS picture, framed like DD2's own; `modtool build-icons` / the package installer append them from
icons.json "navigator_pictures", `atlas.add_nav_pictures`). The engine draws that sprite when the sheet has it as a
real picture (one part on a page, 136 px high), else the v10.6.46 fallback. Log once per character: `character N
shown with its own picture (sprite S)`.

## Rank seasons, sealed Rank Points and match history (v10.6.49, `ranked.c`)
How the plain game does Ranked (RE 2026-11-03): Rank Points (RP, 0..99999) are one u32 in the LOCAL save (+0x40028;
every change goes through the setter 0x1402ccf60, save init excepted); rank = first row of table fight_match (0x99)
section 2 whose top >= RP (100 / 500 / 1000 / 1500 / 2000 / 3000 / 99999 = ranks 1-7); the "best rank" (stats record 1)
is the RP floor. After a ranked fight the result (FightResultMgr state 0, setter call 0x14018be0c) and every online menu
upload RP to ONE Steam leaderboard (name pointer 0x140aa62c0 -> "ranked-match", ForceUpdate, upload wrapper
0x14005fa90) and pull the save's RP down to the board score. A killed game costs 25 RP at the next online menu
(flags 4002/4004). Matchmaking keeps only the same lobby tag together.

- **Season** = `RK_SEASON` (the package's latest booster, "DZ-BT11"). The board name pointer is pointed at
  "ranked-match-<season>": the Ranking screen, the menu syncs and the result upload all use the season board. The first
  start in a new season resets the rank file's RP: ranks 1-2 keep their points, 3-4 go to 501, 5-6 to 1001, 7 to 1501
  (`rk_reset_to`, never up), keeps a summary of the old season, and on the game thread sets the best rank to the new
  rank and clears stats flags 50 / 4005 (so the next Ranked menu creates the entry on the new board). The first start
  with this engine is **0 RP** whatever the save had (v10.6.51, user: "for this 1st rank reset everyone should start at
  0"; v10.6.49-50 took the save's RP capped by the old "ranked-match" board). Rank file and history header carry
  `start_rule` (RK_START_RULE 1, spare bytes): a v10.6.49-50 rank file (0) of the current season starts again at 0, and
  a v10.6.49-50 published history is never adopted on another PC.
- **Publishing waits for the first start** (v10.6.50): the first start's RP is set on the game thread (`rk_game_sync`);
  until then the worker re-queues the publish every 5 s (v10.6.49 shared a fresh 0 RP header first).
- **Sealed rank**: `Saved Games\VGDD2\Ranked\<SteamID>.dat` = header (RP, best, wins/losses, past seasons, the pending
  fight) + this season's fights + HMAC-SHA256 (key `ranked_key.h`, bound to the SteamID). The setter detour applies the
  game's CHANGE to the sealed value by caller: fight result 0x14018be11 (+ history row), killed-game penalty 0x140208bf5 /
  0x14020d3a5 / 0x140216005 / 0x14022eab8 (+ a "left the fight" row for the pending fight), floor fix 0x1402303ce; board
  reconcile and anything else keep the sealed value. The upload detour always sends the sealed value. Every online menu
  frame (onlinefps.c `of_menu_pre`) and the two ranked screens write the sealed value back into the save. An edited
  rank file fails the seal: back to 0. **`ranked_key.h` is private**: make_package copies only `*.c`, so the shipped source
  builds with a dummy key (its files show as "seal broken" to everyone).
- **History**: each ranked fight = a 128-byte RkMatch (match id, time, opponent SteamID + name, result, eFightEndReason
  from my side (16 = left the fight), turns, length, RP before/after, deck nations / covers, shared replay handle, local
  replay file stamp). Match id = FNV-1a over the pairs (seed flat +0x0c, SteamID, RP flat +0x2ac, FightRand
  fighter+0xa18) each hashed smaller first: the same on both sides. Fight data from replay.c's setup / end detours
  (`rp_ext_setup` / `rp_ext_end`); SteamIDs from the network client 0x140bfd240 (+0x999 + slot*8, my slot +0x1f4).
  The worker thread (after Steam is up) writes `vgdd2fan_<season>_history.bin` to Steam Cloud (FileWrite, FileShare)
  and attaches it to my entry on the season board (AttachLeaderboardUGC), 10 s after the game's next upload; the last 10
  ranked replays are shared as `vgdd2fan_<season>_<matchid>.vgr` (older ones deleted). Steam Cloud quota: 100 MB
  (diagcloud.c test 2026-11-03, `/DVG_DIAG_CLOUD` debug build).
- **HISTORY panel**: Ranking screen (menu::FightRanking update 0x14020fb40 detoured; browse state 4) -> HISTORY (F9 / Y /
  click) shows the selected row's player (SteamID from the row list +0x85a8, cursor 0x140194a40(+0x7e00)); the rank info
  screen (menu::RankFightInfo 0x1402182b0, state 1) -> MY HISTORY (own rank file, last season line). The menu update is
  skipped while the panel is open (the game reads DirectInput). The worker downloads the entry (DownloadLeaderboardEntries
  ForUsers -> hUGC -> UGCDownload), checks owner + seal, then each opponent's history: a row is CONFIRMED when the
  opponent's history has the same match id against this player with the opposite result, NOT CONFIRMED when it has not,
  NO OPPONENT HISTORY when the opponent published none. Warnings: seal broken, unconfirmed results, RP changed outside
  fights (rows not chained), >= 5 wins (or losses) against one player making half of them, >= 3 wins in 3 turns or less,
  >= 3 opponents surrendering by turn 4. GET REPLAY downloads a shared replay to `Replays\shared_<matchid>_Ranked.vgr`
  (CPU FIGHT > REPLAYS). Keyboard + mouse only.
- **v10.6.52** (first in-game test, 2026-11-04: every row said NO OPPONENT HISTORY, Japanese names showed '?'):
  - **Opponent SteamID**: Ranked leaves the SteamNetworkClient slots (+0x999) at 0. netguard.c now notes the remote
    identity of every link in the connection status hooks (SteamNetConnectionStatusChangedCallback_t +0x08 identity type,
    16 = SteamID, +0x10 SteamID64, +0xb8 state) and `ng_connected_peer(me)` returns the one other account with a
    connected link; the fight setup uses it (log: `SteamIDs a/b (game link)`) with my own SteamID from the rank file.
    Rows of v10.6.49-51 have no opponent: "OPPONENT NOT RECORDED". Match ids of 2.0 and 2.1 players differ (2.0 hashed
    0/0), so only fights where both sides run v10.6.52+ confirm.
  - **Names in any language**: names stay UTF-8 (`rk_name`: full-width ASCII folds, control characters go, broken UTF-8
    = '?', cut between letters; `rk_wide_to_utf8` no longer loses names over 40 bytes). deckfilter.c `df_text` /
    `df_text_w` draw a non-ASCII string through Uniscribe (ScriptStringAnalyse SSA_FALLBACK | SSA_LINK on the atlas
    font, coverage texture per string, 48 cached, released with the GPU objects): Japanese, Chinese, Korean, Thai
    (stacked marks), Cyrillic checked in previews. Room spectator names (spectate.c) benefit too.
  - **MY HISTORY on the RANK FIGHT menu** (menu::RankFight 0x140213d50, idle in state 3 = its menu list, +0x124 not
    changing): that update runs the network (`lea rcx,[rdi+0x1a0]; call hub_pump` at 0x140213db0, checked), so it is
    never skipped: onlinefps.c's RankFight hook asks ranked.c (`of_rank_hold`) and, while the panel is open there (or a
    key is still down after closing), calls only hub_pump(menu + 0x1a0).
- Preview: `RankedPreview(bg, out.bmp, which 10-15, mx, my, exe)` (through ReplayPreview's WARP renderer; 15 = the
  RANK FIGHT button; the sample rows carry Japanese / Thai / Korean / Chinese / Cyrillic names).
- Log lines start `ranked:`. First Ranked fights played 2026-11-04 on v10.6.51 (opponent not captured, see v10.6.52).

### The history in the game's FIGHTER LOG screen (v10.6.102, `logscreen.c`)
User 2026-11-14 (FIGHTER LOG screenshot): "Can we make the rank history (and maybe replays) look something like this
screen". MY HISTORY / HISTORY (F9, the buttons) no longer open the overlay panel: the history loads (a small "Loading
the history..." box after 250 ms, Esc cancels), the screen fades out and the game's own Fighter Log screen
(`menu::ReplayRoom`) opens as a child of the screen the button was on, its rows filled from the history, newest first
(Rank Point adjustments are not fights and stay out). Back fades in to that screen with its music.

- **Rows** (fill 0x140202b80 detoured for ours; ours = ctor mode `LS_MAGIC` at +0x134): opponent name (13 letters),
  WIN / LOSE, both Fighters' pictures (RkMatch `my_fighter` / `opp_fighter`, recorded from v10.6.102 on; older rows
  show none), both nations' colours, the date. Another player's history shows their name on the left (mid hook
  0x140201a18) and next to the title. Title: "RANK HISTORY" when the fight menu sheet has it (sprite 243), else the
  game's "RANKING" (mid hook 0x1401ffb76).
- **Drawn on top** in the screen's draw (vf31, the game's font; only while the list is still): per row the RP change
  between the labels and, in the top band (user, after the first look: "turns and time can definitely fit in the
  row"), left of WIN / LOSE the date and CONFIRMED / NOT CONFIRMED / NO OPPONENT HISTORY, right of them turns + length
  and how it ended (from the history owner's side); left of the list the season, RP, best, W / L, last season (own)
  and the warnings; right of the list the chosen fight (opponent, RP before -> after, nations, confirmation, what
  Select does) and the status line. Places: `vgdd2_ui.ini` `rankhist_*` (rp_dx/dy/h, info_lx/rx/y/h/y2/h2,
  left_x/y/w, right_x/y/w, head_x/y/h, text_h), read again when it changes.
- **Select** (Z / Enter / click) plays the fight's replay (user: "You can't seem to access replays from the rank
  history"): no deck popup (vf28 cancels state 0 -> 1); the file = my own recording, else a shared one downloaded
  before (`shared_<match id>_Ranked.vgr`), else the shared replay is downloaded first (ranked.c `rk_dl_seq` /
  `rk_dl_ok`) and then played. Playing: the Fighter Log closes as its Back does (state 11), a CPU FIGHT is made
  under the host (replays play only through its builder), replay.c plays the file (`rp_watch_file_req`, path-based
  `rp_launch_file`), CPU FIGHT goes back after it (SE 0x1000032, state 19) and the Fighter Log opens again (cursor on
  the first row). A replay replay.c refuses comes back as the status line. The game only lets Select through when
  +0x86B8 is set, which its cursor move (0x140202D70) sets to "this entry's deck can be copied" (0x1402006A0:
  deck_is_valid) and which greys the key guide's Select (0x1402BFFD0(+0x4610, 0x65, on)); our rows have no deck, so
  the first build buzzed on every press. Ours sets it (before and after the game's update) to "this row has a replay"
  and tells the key guide.
- **Host screens** (Ranking / rank info / RANK FIGHT): update held while anything runs (`ls_host_frame` from
  ranked.c's frame hooks; RANK FIGHT keeps its network pump), draw (vf31 slots) skipped while the Fighter Log or its
  CPU FIGHT covers them; a host that stops calling for 3 s ends it; a Fighter Log that never starts is ended after 6 s.
- **After a replay** (user 2026-11-14: "exiting from another player's history crashed the game"): a fight unloads
  the menu art and CPU FIGHT loads it again afterwards (its states 10-12: MenuResMgr vf12 0x14035c640, then its own
  rebuild 0x1401ef790); the host and RANK FIGHT stayed alive under it with pointers into the old art (freeze log:
  RankFight draw 0x1402134b3 -> text control 0x140261db0; FightRanking update 0x14020ff4f -> anim control
  0x1403bf1d3). WORLD FIGHT (update 0x14022e730, state 2 = RANK FIGHT / FREE FIGHT child, then 9 / 11) rebuilds itself
  when RANK FIGHT ends, as after RANK FIGHT's own fights. So once a replay has run: the host and RANK FIGHT are never
  drawn again, RANK FIGHT runs only its network pump (`ls_rankfight_frame` from rk_hub_frame), and leaving the history
  ends RANK FIGHT (task_kill from its own update) instead of fading back in: the player is back on WORLD FIGHT.
- **v10.6.110, the art is not freed at all** (user: "it still crashes ... after watching other people's history
  replay and exiting": ending RANK FIGHT moved the crash up to WORLD FIGHT's draw 0x14022dfc3). CPU FIGHT itself frees
  the menu art when its fight starts (state 10: MenuResMgr vf20 0x1401ce2e0 -> 0x14028ed80) and loads it after (state
  11: vf12 0x14035c640); RANK FIGHT's online fights never free it. Both functions are replaced (14-byte jump at the
  entry, the same work in C) and skip themselves when called from CPU FIGHT's state 10 / 11 (return addresses
  0x1401ebf14 / 0x1401ebf5b) during the rank history's trip (`ls_keep_art`): the screens under it stay valid, leaving
  the history after a replay fades back to the host like without one. The RANK FIGHT ending above is only the fallback
  if the art got freed anyway; without the replacement Select does not start the trip.
- **Every Fighter Log** (the game's own too): fan fighters 49-57 get their pictures. The game drew a picture only for
  fighter - 1 <= 0x14025da90() = 47, before navpic.c's mapping; both calls (0x14020139a / 0x140201625) are now
  `mov eax, 56` (user's screenshot: MAX 52 and SWPruchan 49 had empty halves).
- If the game code differs or a hook fails, the overlay panel stays (as before).

### The replay list in the game's FIGHTER LOG screen (v10.6.105, `logscreen.c`)
User 2026-11-14: "Can we also make the replay screen something along the same lines (so that it's now a separate
screen instead of an overlay on top of CPU FIGHT)". Whatever opens replay.c's list (F8 / the REPLAYS button on CPU
FIGHT: `rp_open`; the main menu's REPLAY row: mainrow.c) now gets the game's own Fighter Log screen (ctor mode
`LR_MAGIC`) as a child of that CPU FIGHT instead of the overlay panel. `rp_panel` stays the "list is open" flag (CPU
FIGHT held while set; mainrow.c reads it); replay.c's frame hook calls `lr_cpu_frame` every CPU FIGHT frame.

- **Rows**: replay.c's list (rp_scan: newest first, up to 400), names / Fighters / nations from the recording's flat
  records (slot 0 = the recorder, on the left: left name hook reads the row from the entry's +0x00), WIN / LOSE from the
  recorder's side (unfinished = DRAW). Top band: date and mode (CPU FIGHT / RANKED / FREE / ROOM / STORY / D SKILL) left,
  turns + decisions and how it ended (or why it can't play / plays with a warning) right. Left of the list: the count
  per mode; right: the chosen recording (players, date, result, nations, note, file name, what Select does) and
  replay.c's status line. Title: the game's REPLAY (fight menu sheet sprite 12).
- **Select** (only on playable rows, +0x86B8): the Fighter Log closes as its Back does, then replay.c plays the file on
  CPU FIGHT (`rp_watch_file_req`, the same frame); after the replay (CPU FIGHT back on state 0) the list opens again. A
  file replay.c refuses: the list again with its reason.
- **Back**: CPU FIGHT fades in (opened from the main menu's row: it stays black and mainrow.c sends CPU FIGHT back to
  the main menu as before). CPU FIGHT survives fights (it rebuilds after them), so no stale screens here.
- **Row notes and order** (v10.6.109; user: the reasons "don't quite fit in the row"): the row says only "Outdated
  results may differ" (yellow, other card data) or "Unplayable" (red); the reason is in the right column, whose file name
  is cut to fit. The list is sorted by when each fight was recorded (`rp_found_key`: the header's start when known,
  else the name's yyyymmdd-hhmmss, else the file's last write): downloaded shared_*_Ranked.vgr sorted above everything.
- **Fast and without CPU FIGHT showing** (v10.6.107; user: "accessing the replay from the menu goes to the cpu fight
  screen and freezes for a bit"): replay.c keeps a summary per recording (`RpSum`: header, decisions, end; by file name +
  size + last write, read again when either changes) and a background thread fills it at start (`rp_prefetch_start`,
  newest 400): opening the list is a folder listing (log `replay list: N recording(s) in X ms (M read from disk)`).
  `lr_cpu_hidden`: the main menu row's CPU FIGHT is never drawn (it only carries the list); any CPU FIGHT also not
  while a replay is being started or after it until the list is back (black instead), nor replay.c's overlay REPLAYS.
- CPU FIGHT's draw (vtable slot 0x1407BBBA8, wrapped over cpubutton.c's) is skipped while the list covers it; the
  overlay panel / REPLAYS button and replay.c's keys stay off while it runs. Without the hooks the overlay list stays.

## Sneak Preview Sealed (v10.6.71 offline, v10.6.72 rooms, `sealed.c`)
Bushiroad's "Sneak Preview Tournament Recommended Rules" (booster sealed, D-series). User 2026-11-08: offline first
(v10.6.71), then "the pack pulls and deck creation only ... when the room is created and everyone in the room agreed
to start" (v10.6.72): the decks are made only in a Sneak Preview room and deleted when the player leaves it; the DECK
BUILD item and CPU FIGHT with these decks are switched off (`g_sl_offline_create`, `g_sl_cpu_fights`; the code below
stays and is still self-tested). Booster draft comes later. Research notes: session b72d8b49 scratchpad `sealed_re/`
(one file per area; rooms: `room.md`, temporary decks: `deck_purge.md`).
- **Rooms** (v10.6.72): Create Room -> Fight Regulation **STANDARD (SNEAK PREVIEW)** (= Standard with the unused Replay
  Watch Permission off; Room Info shows it). In the room (state 8) the overlay (deckfilter.c's chain, under LIVE
  FIGHTS) gives the owner **START SNEAK PREVIEW** -> booster picker (group, booster) -> every member gets a Ready / Not
  now prompt (60 s). Messages 'VGSL' ride the room hub as kind 0 next to spectate.c's 'VGSP' (spectate.c hands other
  magics to `sp_ext_msg`, calls `sp_ext_frame` per pump and `sp_ext_room` before the state-8 handler): START, READY /
  DECLINE, GO, CANCEL. One Not now, a member leaving or the timeout cancels; a member busy (not on the room screen,
  seated, watching, still building) or without that booster answers Not now by itself. On GO everyone (host
  included) opens their own 5 packs and builds:
  - the room's own deck list opens by itself (state-8 handler: rf+0x5B00 = 3 deck panel, next state 15 = the game's
    fade, then 17 = room_open_deck_picker 0x1402238F0, DeckMenu mode 4; clanfmt.c's mid hook 0x140223A47 names it);
  - in it (deckfilter.c's DeckMenu update hook): the pack opening, then Standard Create New (nation select, the editor
    lists the pool); back on the list with the deck saved it is selected (deck_select 0x1402D0110 - the editor's save
    selects only decks with problems) and the list closes as its own decide does (0x14028B7E0(1, -1), state 0x16).
    Backed out of the nation select / editor: once more, then the list stays and "+" Create New takes the pool;
  - back on the room screen: the selected Standard deck (+0xEA64, what state 23 loads at a table) is the pool's ->
    "ready"; else **BUILD MY DECK** opens the list again. The room keeps pumping its network the whole time (its
    update tail runs in every state).
  - **Sitting down** in a Sneak Preview room: the room's selected-deck check 0x14028C3F0 (state 8 frame 0 for the
    table cells, again on decide; deck check return 0x14028C6EE) takes only a deck of this room session's pool, and
    nothing while a vote or a build runs; the room picker shows other decks as Cannot Use. A hint line says why when
    the tables are closed. Table fights (kind 2) in such a room use the Sneak Preview rules; both clients decide from
    both records.
  - **Leaving** (RoomFight deleting destructor 0x14022DEB0, detoured): the session ends and every Sneak Preview deck
    goes (deckfilter.c `df_purge`: library, the game's slots, the save at the next save; a deck list open -> when it
    switches or closes), then pool files no deck uses (`sl_pool_sweep`). Decks left by a crash / the game closed in a
    room go at the next start (request at DllMain, carried out at the library's first load; never in the self test).
    A removed selected deck falls back to the one selected on entering the room (`df_keep_selection`).
- **Making a deck offline** (v10.6.71, now off): DECK BUILD, empty cell: "{Std} Create New (Sneak Preview)" ->
  booster group -> booster (Standard boosters of supply_list table 0x90 section 0xE whose pack_list section holds
  Standard cards; not ORIGINAL_xx, not D-SS / DZ-SS; paid DLC boosters only when owned, as the shop) -> the game's
  Standard Create New (nation select, then the editor). The editor's init opens 5 packs of 7 with the shop's own odds
  (rate file `table/shop/pack/rate/<CODE>/rate_<CODE_>.tbb` read from the archive with deckfilter.c's reader; 6 cards
  from section 0, 1 from section 1 groups 0-4, no card twice in a pack; private xorshift, seed in the pool file) into
  `Saved Games\VGDD2\SneakPreview\pool_NNNNN.bin` (SlPool, FNV-checked). The cards never enter the collection.
- **The editor** lists only the pool (counted per id) + the 6 free cards of the deck's nation x16 (D-SD01/004 Sunrise
  Egg and its nation clones, nationless Olbaria over trigger D-SD01/010, the starter critical / draw / front / heal):
  clanfmt.c's owned-card list detour 0x14035C760 fills the entries {id, count}. Its save marks the record:
  `+0x1FC = 0x5EA10000 | pool id` and **codes[28..29] = {0x5EA1, pool id}** (record +0x248): the deck list rebuilds
  every record from its recipe after a save / copy / move (decklist_sort 0x14036D980 -> 0x1402855F0), which keeps the
  30 problem codes but never +0x1FC (One Clan now keeps its lock there too, tag 0xC1A0). Editing the deck later lists the
  same pool; a copy shares it.
- **The editor session** (Sneak Preview editor init until menu::DeckCustom's destructor body 0x1401F24C0, detoured):
  card_copy_limit 0x1402773E0 is replaced (60 instead of 4 in the session and while a Sneak Preview record is filled;
  a card's own 1 / 16 stays): the editor's add checks and its stats (0x140284CE0 skips a card with more copies than the
  limit) take 5+ copies. The owned count 0x140049980 is replaced (pool counts in the session; the editor re-reads it
  when a card is removed). The problem list 0x140362750(editor, first code) is detoured: 0/1 main < / > 26, the game's
  2-6 (ride count, sentinels, 6 = more copies than the pool), 8 triggers > 9, 9 heal > 2, 13 over > 1, the game's 14-24
  (ride grades), never 25-28 (restricted lists). Its codes are saved with the deck and the deck list / selected-deck
  load refuse codes[0] != 0x1D whatever the deck check says. The card count text (mid hook 0x14036A5B8) says 26.
  v10.6.72 (user: "show the proper deck limits when saving"): the problem list 0x14036A3D0 stores each code's text at
  0x14036A5D8 (mid hook; rbp+0x77 text, r12 -> code): for a Sneak Preview editor codes 0-3, 5, 6, 8, 9, 13, 14-17
  become sentences with the Sneak Preview limit and the current count ("Trigger units: 11. A Sneak Preview deck allows
  at most 9."; editor deck info S +0xC578: +8 main, +0x10 ride, +0x1C triggers, +0x2C heal, +0x30 over, +0x54
  sentinels). Non-English game texts and other codes stay the game's (whose English 16 / 17 name grades 3 / 4).
- **Deck rules** (sl_deck_ok): ride deck exactly one card of each grade 0-3, main deck 26, at most 9 triggers, 2 heal,
  1 over, 4 sentinels, no copy limit by name. The deck check 0x140284DD0 reads a deck info filled from a record by
  0x140285290 (detoured: Sneak Preview records are noted with a copy), so the check of a noted info applies these rules.
  Usable in DECK BUILD (mode 0) and a Sneak Preview room's picker (mode 4, this session's pool only); other pickers
  show "Cannot Use". Deck list tab SNEAK PREVIEW (deckfilter.c, after the Standard nations; tiles 48 -> 44 px).
- **CPU FIGHT**: mid hook 0x1401ECA84 in cpu_fight_launch: when the player's deck copy (rbp+0xA80) is marked, the CPU
  opens its own 5 packs of the same booster, sl_build_deck makes 4 + 26 (free grade 0 + best grade 1/2/3 of its pool by
  rarity group then power; pool triggers within the limits, free triggers up to 9: an over, 2 heals, criticals, 2
  fronts; grades 1/2/3 = 7/6/4 non-trigger cards; vanilla grade 0s if short) and record 1 is rebuilt through
  player_record_to_flat / _from_flat (deck name "Sealed <booster>", nation = its pool's commonest, AI script 99).
- **CPU AI**: the AI looks cards up by id in its var script's DeckCardTbl; a card missing there makes it cancel the
  decision (it would never ride or call). With AI 99 the game loads fight_ai_var_0099.bla; the Lua chunk loader
  0x1402B4D60(self, buffer, size, path) is detoured and, for this fight only, gets a generated Lua source instead:
  var_0099's 15 rows unchanged, then a row per other deck card (grade-based prio / guardPrio / ComPrio: Ride, NCall
  G1 9 / G2 11 / G3 13, ride-cost discard order, Heal). Text Lua: the game's loader has mode NULL (text and bytecode).
- **The fight** (sl_fight_setup_begin, called from replay.c's fight_setup detour before the game's fight_setup): kind 8,
  kind 2 in a Sneak Preview room (or kind 0 while CPU fights are on) with a record of the Sneak Preview shape (Standard, +0xA8 26, +0xAC 0, +0xB0 4; a plain Standard deck is always
  50) = Sneak Preview fight. The mark never reaches fight records (to_flat skips +0x1FC), so replays work by shape too.
  - fight_setup's own deck check (return 0x14016E8F6) passes such records within the limits;
  - fighter_damage_limit 0x140135750 detour: limit - 2 (6 -> 4; "lose at 7" -> 5); the damage check's inlined copy in
    0x140132640 (trigger effects skipped on the losing damage check) is pointed at it (mid hook 0x1401328CA);
  - card_has_nation 0x1401272F0 detour: every card has every nation (filter 13 everywhere). Standard never blocks
    abilities / triggers of another nation (only Vintage clan gates, g+0x6A4 == 2);
  - tokens (fight_token_card.tbb rows by deck nation, fight_token_rows 0x140137900, run twice per fighter: count, create):
    v10.6.115 (user 2026-11-14: "Players cannot call momokke token in sealed draft mode") the deck gets its own list,
    each token once: row 0, every token a card of the deck names by id in its ability rows (any dword = the token's id;
    the fight res 0x1400861F0 +0x308 = the 88 ability table sections, tbbctl_count 0x1402BBA10 / tbbctl_row
    0x1402BB870, rows 0x1BE8, card id first) at its largest count (Momokke D-BT05/T01: 10), then the rows of its cards'
    nations, most cards first: tokens no card names (Plant: hard-coded makers) before named ones, entry by entry while
    deck + tokens <= 184 (every fighter zone list and "all cards" query list holds 184: 0x140131E60 reserves 0xB8, zone_insert
    never checks). fight_token_rows is detoured (choose the list, flag on) and fight_table_row 0x140154250 answers the
    list as rows of nation 0 to its row read (return 0x1401379E3). Before: whole rows within 113 tokens via a mid hook on
    the deck nation getter 0x1401BA480; fan cards made row 0 56 and Stoicheia 59, so Stoicheia's row never fit and
    Dragon Empire's (Momokke) often did not. Extreme / mixed decks (exfmt.c ex_rec_mixed) use the same list.
  - The game's easy-difficulty handicaps stay (Difficulty 0/1: CPU starts with 2 damage; 0: no CPU triggers), so
    replays stay exact.
- **Pack opening** (user: "Yes, add it"): the booster pick opens the pool at once (pending for the new deck's editor)
  and shows it with the shop's own shop::ShopPackOpen (3D pack + OPEN for the first pack, then 7 cards to flip per
  pack, "k/N", SKIP; it never touches VP / collection / save): a ShopRes is made as a child task of the DeckMenu
  (node 0x1404ED860 + name 0x140036940 + the game's CRC (start = name length, table 0x140832AA0), 0x14024B9C0,
  task_add 0x1404EEE80 / task_start 0x1404EF0F0), loaded on the next frame (shopres_load 0x14023BDB0, polled with
  0x14028E900 / 0x1402BBC00), then DeckMenu child kind 0x5EA + state 10; the child launcher 0x140373720 is detoured for
  that kind: fade out (7) on the state's first frame, hide the list UI, ShopPackOpen ctor 0x140240570(mem 0xB210,
  supply index, art variant 1 when the supply row's u16 +0x24 is set else 0, 0x28), our packs at +0x391C, handle at
  DeckMenu +0x128, state 2 (the list waits, fades in). Then ShopRes is killed (0x1404EA620(node)) and the game's
  Standard Create New starts (kind 6, state 10). No ShopRes / timeout / a ShopRes already there: straight to Standard
  Create New with the same pool. Steps run from deckfilter.c's DeckMenu update hook (sl_on_menu_update).
- Boosters are offered only when their rate file exists (first in-game test listed the fan filter tiles D-PR-2025 and
  CUSTOM, which have Standard cards but no pack odds).
- First in-game test (2026-11-08 15:49, build without the opening): two DZ-BT11 pools, a CPU fight with the CPU's card
  table swapped in, the CPU paid costs and acted, fight ended and was recorded.
- v10.6.72 room mode: self-tested only, never run in game (needs 2 players).
- Not yet: booster draft, refusing adds past the pool or past 26 at
  add time (0x140366B30, now only flagged by the problem list), the DeckCheckMgr one-time migration re-check
  (deckcheck_error 0x140051CA0 would mark Sneak Preview decks Cannot Use; research `sealed_re/deck_editor.md`).
- Log lines start `sealed:`.

## Fan CPU AI bridge (v10.6.84, `aibridge.c`)
The game plays every CPU deck through Lua 5.3.2 scripts (`lua/fight_ai/fight_ai_NNNN.bla` + `_var_`, NNNN = the
deck recipe's field 14; memory notes vgdd2-cpu-ai / vgdd2-ai-revamp) whose state it REBUILDS for every decision.
The bridge gives those states a global table `Fan` (registered right after the game's own bindings and enums,
detour of fightlua_reg_enums 0x140188110, rcx = FightLua, L at +0x28):
- `Fan.Version()`, `Fan.Log(...)` (vgdd2_ai.log next to the DLL, rotated at 16 MB to vgdd2_ai.old.log),
  `Fan.Get(key)` / `Fan.Set(key, value)` (strings per fight and fighter slot, 512 keys / 1 MB per slot, cleared at
  fight setup: memory that survives the rebuilds), `Fan.Card(id)` (stats + decoded ability rows from
  `vgdd2_ai_cards.txt`, written by `modding/aicards.py`, the package installer and `cpus.py build`),
  `Fan.Self()` (slot, AI number, fight, decision counter), `Fan.Notes()` (what this AI player has seen).
- The deciding fighter: g 0x140C53048 = Fighter + 0xA40 (side i16 at +8) while fight_lua_call_update 0x1401730A0
  runs; the AI number = FightLua +0x8C (lua_getallocf ud = the FightLua).
- Safe script load: the game's chunk loader 0x1402B4D60 closes the state on a compile error and the FightLua goes
  on using it (a crash). The bridge's loader logs `LOAD ERROR` and loads an empty chunk instead; sealed.c detours the
  same function, so the bridge sets its `sl_lua_load_orig` to the safe loader (or hooks the site itself).
- Error log: chunk pcalls (0x1402B4CB0, status in eax) and decisions (lua_resume 0x14029A560, status 2+) write the
  Lua message to vgdd2_ai.log (300 a fight); the game drops them.
- Lua errors unwind with longjmp (luaD_throw 0x14029A4A0), so Lua API calls stay outside GUARDED. All standard
  libraries are open in the AI's state (luaL_openlibs), io and load included.

## Install
`python -E modtool.py engine-install` / `engine-uninstall` (game closed); `status` shows the state.
The friend package installs and removes it itself. A `dinput8.dll` that is not ours (no
`EngineSelfTest` export) is never overwritten or deleted.

## Per-fight notes (v10.6.39)
Card modules that keep their own notes keyed by turn number or card object clear them at every fight setup:
`engine_fight_reset()` (end of `vgdd2_engine.c`) is called from `rp_reset_engine_state()` (replay.c fight setup
hook 0x14016e8b0, every fight kind). A later fight has the same turn numbers and often the same card objects, so a
note must not outlive its fight. Cleared: E3 condition 1125's battles-before-the-battle-phase note, action 500
attackers, choice picks (dzbt11_e3.c); E4 action 512 AUTO block table; E2 Prison / first-guardian notes; E5 and
DZ-BT10 E3 paid-cost notes and the [EB]-at-0 note; v10.6.81 the unlocked-unit notes (unlocktarget.c); v10.6.95 the per-battle slots (oncebattle.c), the per-turn slots and their noted cards (approxfix.c) and the log counters of otherev.c / namesel.c. Layout checks stay. **A new module with such notes: add its
reset to `engine_fight_reset`.** Found 2026-11-02: a tester's Stark DZ-BT11/EX06 did not restand on turn 7: the
previous fight's turn-7 main-phase attack note made 1125 count his first battle as the second (the replay in a fresh
game asked for the restand where the tester got none).

## Freeze recorder (v10.6.40, `freezewatch.c`)
Testers reported freezes (no crash) in CPU fights with all kinds of cards, unmodded ones too, that a retry did not
repeat. A static audit of the engine (stale per-fight state, loops / waits, replaced game functions) found no path
that stalls a plain fight by itself, so v10.6.40 records the next one. A watchdog thread writes
**`vgdd2_freeze.log`** next to the DLL (appended across game starts, moved to `vgdd2_freeze.old.log` past 8 MB):
- **HANG** - the game loop (replay.c `rp_loop_cb` -> `fw_frame`, once a frame) finished no frame for 8 s (not while
  the window is minimized): 8 samples of the main thread 250 ms apart, then one of every other thread (with its
  name). A sample = suspend, copy registers + top 64 KB of stack, resume, then unwind the COPY with
  RtlVirtualUnwind (nothing that takes a lock runs while the thread is suspended) and scan it for return addresses
  into the exe / DLL (mid-hook stubs have no unwind data). "frames again after N s" = it was a long load.
- **STALL** - frames run but the fight (fight::Fight task in state 3, not kind 8) does not move: the CPU
  (`fight::FighterThinkAI`) has had a decision open 30 s, or nobody has one open and nothing was asked or decided
  for 45 s. One report per stall (re-armed by the next decision).
- **Ctrl+F11** with the game window in front: a report now (beep when written). For "it looks frozen" cases.
STALL / Ctrl+F11 reports start with a snapshot made ON the main thread between two frames: FightMgr kind / turn /
phase, the Fight task state and frames in it, both thinkers (class, slot, busy, request kind, open, ages), the last
24 think events, every live FightAnim act (class, BLOCKING if it is what anim_busy 0x14034aa60 waits for, ints at
+0x110..) and unsettled card objects, the replay module's modes, the engine's fault count. Hooks: think_request
0x14014a430 (17 B) and fight_update 0x1402d4770 (16 B); think_deliver is replay.c's detour (`fw_deliver`).
Addresses: VGDD2.exe as `14xxxxxxx` (feed to `re/vgre.py func`), the DLL as `eng+offset` (look it up in
`build/dinput8.map` of the same build: build.bat now writes it), others as `module+offset`.

Also in v10.6.40 (from the audit):
- **Faults are located.** `GUARDED` now uses a filter (`guard_filter` -> `fw_fault`) that logs each fault with its
  address (exe / eng), the value at [rsp], fight number, turn and phase, in both logs; 20 a fight (was 20 a game,
  silently after). A fault inside the game's own code called from a guarded block leaves that operation half done:
  the main suspect for a later stall, so a FAULT line just before a freeze report matters.
- The engine log of the previous run is kept as `vgdd2_engine.prev.log` (it used to be overwritten at every start).
- Cost place 62 (Daikaiser's D-Legion "different cards" cost): the "choose again" is limited to 3 per payment, then
  paid as chosen. Payability does not count distinct cards, so with too few different cards every answer repeated
  one and a CPU answering the same way asked forever.
- `rp_lock` remembers its owner; the Present hook releases it if a fault in the replay list draw skipped the unlock.
- Fight setup clears leftover replay seek / live flags when no replay plays (a live watch whose room vanished during
  the fade left 16x steps and taken keys in every later fight), and E4's count depth.
- History room: a history list holds +0x10 records (256 for the turn lists) and history_append 0x140150670 silently
  drops a record once it is full, the game's own ones too. The engine's own records (200-204, 220/221, 240) are held
  back 32 short of full (`hist_no_room`, flag `g_hist_synth` while the engine writes), and a full list is logged
  once a turn ("history: list +0x.. is full").
- The replay recorder serializes a decision into a 4 KB buffer (the game's serializer has no bound; the 0x20C record
  overflowed past 128 entries) and stops recording a fight whose decision does not fit.
- v10.6.46: elapsed times use `fw_ago` (0 when the main thread stamped a frame / decision after the watchdog read
  the clock). Before, the unsigned difference wrapped ("no game-loop frame for 18446744073709552.0 s"): every HANG
  report up to v10.6.45 was false, and taking it stalled the game about 2 s.
- The freeze snapshot also shows the number of voices playing (what voice_wait_busy waits for: a voice that never
  ends, e.g. a broken fan-fighter line, would hold the fight until a click).

## Adding a mechanic
Engine addresses and the structures they read are documented next to each hook in `vgdd2_engine.c`
and in the memory notes (`vgdd2-engine-*`). Free numbers (v10.6.7): condition kinds 1013-1018, 1023-1024, 1027-1039,
1042+; events 472-474 (471 = Bomb removed, v10.6.53; 914 = gc1.c Afterimage, G test build only), 483+ (483-489 reserved by E1, never match); actions 431-439, 446-449, 451-453, 455-457, 459+; statuses 496-497, 499, 501-503, 505+; filter types 101-104, 106+; places 32+; cost
places 65+; dynamic numbers 135-136, 138, 141+; zone lows 0xF4-0xF5 (0xF6 / 0xF7 = namesel.c, 0xF8 reserved by E4; 0xE4 = gc1.c Dark Device, G test build only); history types 205+. Bump `ENGINE_VERSION`, rebuild, run
`build.bat test`, extend `ENGINE_RULES` in modtool.py if it is a new kind of field, and ship a new
package (the DLL hash is part of the fingerprint).

## Fight Lua states on Windows memory (v10.6.85, luaheap.c)

The game builds every fight Lua state (the CPU players' AI scripts; `Lua::lua_mgr<GameLuaAllocater>`, constructor
0x14028f2e0, state made in 0x140173950) on a fixed pool of 0x700000 bytes with a 0x28-byte header per block; its
free (0x1403a77b0) walks an address-sorted list of free blocks. The fan AI's planners make about a hundred thousand
small tables per decision: the pool fills, Lua answers each refused allocation with a full emergency collection, and
each collection crawls through that list. Seen 2026-11-11 as "not enough memory" in vgdd2_ai.log followed by a hang
in 0x1403a77b0 (vgdd2_freeze.log: frames 1403a77e5 <- 14017354c <- 14028f692).

luaheap.c replaces the state's allocation callback sub_14028f680(ud, ptr, osize, nsize) (the whole 37-byte function):
blocks come from a private Windows heap with a 16-byte header {magic, size}; a block that is not ours still goes to
the game's pool functions (0x14028efe0 realloc, 0x14028f050 free, allocator at ud + 0x48). The state's destructor
calls lua_close (0x1402a8df0), which frees every block through the callback. Cap 768 MB (then Lua's own "not enough
memory"); a log line per 32 MB of growth. `engine/luarun.c` can model the old pool: `LUARUN_LIMIT=0x700000` and
`LUARUN_STATS=1` (peak, allocations, refusals).

## Fan.CanUse: the game's own "can this ability be used now" for the fan AI (v10.6.86, aibridge.c)

`Fan.CanUse(side, zone, index, ability [, costs = true])` -> true / false, nothing when it cannot be told. side 0 = the
deciding player, 1 = its opponent (only its units on the field, zones 1-6); zone / index = the card; ability = its
0-based number. It calls the ability object's own check, so every condition kind and every hard-coded ability is
covered: vf19 `ability_can_activate` 0x1400ac6d0 (may trigger from where the card is, 1/Turn for an ACT, the
conditions of the first step, costs payable), the way FighterThinkAI calls it (card_ref of the live card, two null
arguments, flag 0 then 1); with costs = false only vf2 (+0x10) and vf29 (+0xE8, step conditions). SEH-guarded: a
fault gives "cannot tell" and a FAULT line in vgdd2_engine.log. The answer is about NOW: a condition on something
that happens later in the turn says no.

## Self-play: the CPU against itself (v10.6.88, selfplay.c)

A development tool for the fan CPU AI (packs/cpus/ai): a CPU fight with an AI player in both seats, many fights in a
row, as fast as the game can step, one result line per fight. Nothing happens without `vgdd2_selfplay.ini` next to
VGDD2.exe (`python -E selfplay.py ini ...` writes it):

    fights = 20      fights in a batch
    ai = 0           AI script number for YOUR deck's seat (0 = the same script as the CPU deck's)
    cpu_ai = 0       AI script number for the CPU deck's seat (0 = that deck's own)
    speed = fast     fast, or 1 / 2 / 4 / 8 / 16
    record = 1       every fight is recorded (Replays folder, `..._Auto.vgr`; REPLAYS plays it back)
    stall = 180      seconds without a decision before a fight is given up as a draw
    mirror = 0       v10.6.89: 1 = your seat plays a copy of the CPU deck too (only the AI scripts differ)
    decks = 114 34   v10.6.91, a tour: these CPU decks (recipe ids), `fights` each, both seats on that deck;
                     `decks = all` = every deck of the list on a script of its own that is not handicapped.
                     With a tour F9 starts at once (no opponent / difficulty / deck is picked by hand).

F9 on the CPU FIGHT screen arms it (a line at the top says so; F9 again: off). Start a CPU fight the usual way:
that fight and the next ones run by themselves. F9 stops the batch (the running fight ends as a draw, not counted),
F changes the speed (fast -> 1x -> 4x). The last fight shows its result screen. Results: `vgdd2_selfplay.csv` next
to VGDD2.exe (`python -E selfplay.py report`).

How (all on replay.c's hooks; one hook of its own):
- A FightSetup record's type (+0x204: User 0, AI 1, Net 2) decides the thinker (fighter_think_create 0x140170e80);
  an AI thinker takes a free FightLua slot of its own (4 slots, sub_1401731a0, "FightLua%d") and its script number
  from record +0x20c. So the launch hook (CPU builder 0x1401ec410, FightParam at rbp+0x400) only sets record 0 to
  AI + a script number and the kind to 8 (no rewards, saves, stats or history, the field view-only).
- Difficulty: option byte 9 is 2 during fight_setup (at 0 / 1 seat 1 would start with 2 damage), and
  fight_difficulty 0x14016f5b0 (hooked) answers 2 while a self-play fight is set up or runs: the trigger handicap
  0x140136050 gives an AI player no triggers at Difficulty 0, or when its script number ends in 3 (such numbers are
  refused in the ini; **never give a fan AI script a number that ends in 3**).
- Speed `fast` = replay.c's seek stepping (up to RP_TURBO_MAX logic steps a frame inside RP_TURBO_MS, cut-ins /
  effects / voice off) from the flow start to the fight's end; loading and ending run 16 steps a frame.
- Fight state 4: the result line; unless it was the last fight the result screen is skipped (rp_skip_result) and
  menu::CpuFight in state 11 calls the builder again when the fight task is gone (as a replay restart does).
- A fight with no decision for `stall` seconds or past turn 120 ends as a draw ("stalled" / "turn limit"); three
  stalls end the batch.
- mirror (v10.6.89): record 1 goes to its flat form (player_record_to_flat 0x140358a10), its deck record (flat
  +0x10, 0x250 bytes) replaces the one in record 0's flat form, and record 0 is read back from that
  (player_record_from_flat 0x140358490). Needed because the game's own scripts only play decks they have a card
  table for: script 0099 on another deck answered every decision with a script error and lost 0 - 30 (2026-11-12).
- tour (v10.6.91): menu::CpuFight's list is at +0x24f30 (count +0x24f24), 0xa0 bytes an entry; +0x10 + 0x24 * slot is
  that deck's recipe header (18 x u16 as in deck_recipe_*.tbb: [0] recipe id, [14] AI script, [15] high byte =
  character), which the builder reads for the chosen entry +0x4ca0 and slot +0x254bc (recipe -> deck 0x1402875d0).
  The tour sets those two before every build; F9 starts it like a replay (fade out, menu state 8 -> 9). The result
  file has a `recipe` column since then (a file with other columns is kept as vgdd2_selfplay.before_<batch>.csv).
  Stalls end a batch only when three come in a row. `python -E selfplay.py ini --tour` writes the deck list.
- v10.6.89: vgdd2_ai.log is opened shared (`_fsopen`, `_SH_DENYNO`), so it can be read while the game runs.
- For the scripts: `Fan.Self().auto` (a self-play fight) and `Fan.Random(n)` (1..n from the DLL's own generator; the
  fan AI draws its rock-paper-scissors hand with it there, since two fixed hands tie five times = a lost fight).

Result file columns: date, time, batch, fight, of, game_fight (the "fN" of vgdd2_ai.log), ai0, ai1, deck0, deck1
(card id of each ride deck's grade 3, or the first deck card), first (seat that took the first turn), winner (0 / 1,
-1 draw), reason (eFightEndReason), turns, damage0/1, hand0/1, deck_left0/1, decisions0/1, seconds, ai_errors
(script errors the engine logged), note ("" = played to its end), replay (file name), seed0/1.


## Faster fast-forward and cheaper steps (v10.6.90, fastfwd.c)

Measured 2026-11-12 on a running self-play batch (read-only sampling of the process: thread stacks, the DLL's step /
decision counters, the fight's live objects): ~1400 logic steps a second (0.72 ms each), ~160 steps per decision,
drawing 7 % of the time, real AI thinking ~25 %; the rest were steps in which the fight waited. Where the steps
went, and what is done about it (waits only in a turbo frame = `rp_turbo`: a replay seek, a live catch-up,
self-play at `speed = fast`, and the new MAX speed of a recorded replay):

| share of steps | what | fix |
|---|---|---|
| 13 % | the object manager's start hold: while a freshly started object is not loaded (manager +0x89e2, set by start processing 0x1405104e0, cleared by node_update 0x14050d0d0) NO object is updated (0x140510041). An energy token's first FightAnimCard (model, face texture, sleeve) loads over the next two drawn frames; a turbo frame draws once per 150 ms of steps: 231-716 empty steps per energy charge | `hold = 16`: after 16 held steps in a row the frame's steps end and the game draws. Nothing is written to the game |
| 9 % | FightAnimActSkillActivate (vf37 0x140107ce0) state 2 waits for its particle effect (card effect slot 1) to end: ~67 steps per paid cost | `effects = 1`: in the anim act warp, once the act is in state 2 with no change pending: stop the slot (0x140347250, the game's own exit call) and clear its running byte +0x258 |
| 7 % | FightAnimActRetreat (vf37 0x140106510) state 2 waits for the effect in slot 10: ~95 steps per retire | the same, slot 10 |
| 6 % | "Stand up, Vanguard!": FightStandUpUI (FightUI +0x350, state at +0x170) state 1 waits until its two voice handles (+0x19c / +0x1a0) are not playing; with voices off the voice player returns handle 0, so it listens to sound channel 0 in real time: 945-2100 steps per fight | `standup = 1`: from frame 3 on, while no animation is busy, both handles = -1 ("not playing"; a handle above 49 reads so, 0x1403bd950) |
| ~8 % | card slides (FightAnimCard +0x614 elapsed / +0x618 length, floats, +1 per card update; 7 / 9 / 10 / 20 updates by motion kind, table 0x140ab4620) under FightAnimActAppend / DirectionChange / Remove / CallRearguard | `motions = 1`: card_motion_finish 0x1403427a0 (card, -1), the call the game makes itself in AppendBind; only kinds 0..30 with a step function (kind 2 has none: the game would call NULL) |
| ~40 % | one-step delays of the task system: a started act first updates one step later (start queue), a finished one is noticed one step later (sweep at the top of node_update); an empty check timing = 4-5 child acts x 2 steps | none: the acts' own update (vf28 0x1400c7120) already loops while the state changes; re-running it is unsafe (StandupVanguard would skip turning the vanguards face up) |

| 6 % (v10.6.92) | the fight's end: once a fighter has lost, every act is killed and the Fight task waits for the FightSequence to be gone; killed objects are deleted only after some PRESENTED frames, a turbo frame presents once per 150 ms: 950-1150 empty steps = 1.2-1.4 s per fight | `ending = 1`: from the lost flag (fighter +0x99e0) on, a turbo frame ends after 2 steps, so the game draws at its normal pace |

v10.6.92 also makes the steps themselves cheaper in a turbo frame: the particle manager (Effekseer::ManagerImplemented,
vtable 0x1409ed600; its Update = vf85 0x140660000, called once per logic step by EffectInterface vf3 at 0x14049bf49,
was 13 % of the game thread) is updated only every `particles`-th step (8), with the summed time: its Update builds
{DeltaFrame = dt, UpdateInterval = 0}, one pass over every live instance whatever dt is, so effects live as long as
before in steps. Done by pointing vtable slot 85 at a wrapper (checked: the slot, the function's 42 bytes, the call
site); outside turbo frames every call goes through.

Measured after v10.6.90 / 91 (2026-11-12, a tour batch): 13.6 s a fight (was ~23 s), 65 ms and 75 steps per decision
(were 117 ms / 163 steps), 0.6 s between fights. What is left then: ~70 % of the steps are the task system's
one-step delays, ~30 % of the time is AI thinking.

Every skip is checked byte for byte at start-up (`install_ff_acts`, `install_ff_steps`) and is off alone when
its code is not as expected. Each fight that ran turbo frames writes one line to vgdd2_engine.log:
`fast forward: N turbo steps in S s (N/S a second); ended A effect waits, B card slides, C stand-up waits; D steps
held by loading, E frames ended early for it`.

**Locks (always on, every screen).** The game's lock class (name[0x40], handles at +0x40 / +0x48; lock 0x1403a7ca0 =
WaitForSingleObject, try 0x1403a7d00, unlock 0x1403a7d70 = ReleaseMutex, constructor 0x1403a7bc0) is a kernel mutex:
two system calls per lock / unlock pair. The scene update asks a locked table once per node (0x1403aaf10), so
ZwWaitForSingleObject + ZwReleaseMutant were 20 % of the game thread. The three functions are replaced by a lock in
user memory per lock object (table keyed by the object's address, one state word, waiters sleep with WaitOnAddress):
recursive and thread-owned like a mutex; an unlock by a thread that does not hold it does nothing (ReleaseMutex
fails there too); a lock whose holder's thread has ended is taken over by a waiter after 250 ms (the kernel hands
such a mutex on as "abandoned", which the game takes as success; matters at exit); a lock object built at a known
address starts free. The kernel handles are left alone. Without WaitOnAddress (before Windows 8), or with any byte
of the class not as expected, nothing is replaced.

**Replay speed button** (replay.c): 1x, 2x, 4x, 8x, then MAX for a recording (not for a live watch): MAX plays in
turbo frames with cut-ins / effects / voice off, like a seek that never ends; pause, the turn buttons and STOP work
as before.

`vgdd2_fast.ini` next to VGDD2.exe (optional; read at start-up) switches the parts off one by one, to find the
culprit if a fast fight ever stalls or looks wrong:

    locks = 1      0 = the game's kernel locks
    hold = 16      0 = turbo frames sit out loading holds; else held steps before the frame ends (at least 2)
    effects = 1    0 = skill / retire acts wait for their effect
    standup = 1    0 = the Stand Up call waits for sound channel 0
    motions = 1    0 = card slides run their length
    ending = 1     v10.6.92: 0 = turbo frames run their length after a fighter has lost
    particles = 8  v10.6.92: the particle manager is updated every Nth turbo step (1 = every step, as the game does)
    frame_ms = 150 v10.6.92: how long a turbo frame steps before the game draws (30-1000; a batch nobody watches can
                   take 300: fewer draws)

Not changed (measured, left): the particle interface's own per-step work (0x14049bad0: object lists, per-object
timers; only the manager's Update inside it is thinned out, see above), janken and Stand Up layouts (~1 %), fades and loading
between self-play fights (~6 % of a batch's time, outside turbo on purpose), AI thinking.

## Fight log next to every recording (v10.6.93, fightlog.c) and what self-play got with it

For the fan AI's learner (modding/learn.py). A recording holds decisions only; `<recording>.vgx` (text, same folder)
adds `D n slot kind turn phase turn-player damage0 damage1 hand0 hand1` for decision n and `A n owner card-id
ability-index turn` when an ability's effects begin (fight::FightActAbilityActivate, update 0x14031bd30 detoured: a
change into state 7 from an earlier state; +0x1b0 the ability, +0x1b8 a card record, owner +4, card +0xd0; the index
is found with card_ability_at 0x1401156B0, -1 for an ability the card was given). Written for every recorded fight
(CPU, Free, Ranked, self-play), read by nobody in the game.

selfplay.c, same version: `mirror = 2` (both seats on YOUR deck: the CPU's record gets a copy of yours and runs
`cpu_ai`, or `ai`), `trial = 1` (Fan.Self().trial: the scripts may try their learned numbers differently, see
brain.lua), `after = <command line>` + `every = N` (that program is started hidden after every N fights and at the
end of the batch, not again while the last one still runs: the learner).


## EASY-deck replays and "another card" trigger markers (v10.6.94)

- **Replays of fights against a handicapped CPU** (`replay.c`, hook on the trigger handicap 0x140136050). The game
  rigs an AI player's trigger checks at Difficulty 0 (option byte 9) or when its AI script number ends in 3 (the EASY
  decks): when the card about to be checked is a trigger, 0x14014a2c0 asks that thinker request 30 and the answer
  (command 0x21 + a card, built in 0x1401425d0) swaps the trigger away. The test reads the fighter's thinker type
  (+0x10C == 1 AI, or type 4 in a kind-8 fight; +0x110 = the script number). A replay's fighters are both Net (type
  2), so request 30 was never made: the CPU checked the trigger, and the recorded request-30 answer stayed next in
  the file, so no later decision was ever handed out (the replay stopped at the CPU's first swapped check; reported
  as a crash). In a kind-8 fight the hook answers from the recording: that slot's recorded type is 1 and (recorded
  option 9 is 0 or the recorded script number ends in 3). Then request 30 goes to the Net thinker like any other
  request and gets its recorded answer. Outside a replay fight the game's own code runs.
- **Trigger markers** (`vgdd2_engine.c` disp_hook, event high half): **0x103** = AND the event card is another card
  than this card (the two live cards are compared); **0x104** = 0x103 AND this card is face up (card +0x5C bit 1).
  For BT13/009 Emergency Celestial, Danielle (`{AUTO}{Damage Zone}` on 391, the game's "a card is put into your
  damage zone, this one too"): its step conditions kind 5 on zone 0x2e0006 and kind 287 on 0x230001 never let it
  trigger in game (tester replay 2026-11-11). A condition on zone 0x2e reads the event card through the ability
  store in mode 2 (record version == live version: 0x1400b35aa -> 0x1400b2610 -> 0x140150d30), the marker does not.
- Reading a recording's card zones without the game: every DECISION carries rp_check = FNV-1a over the deciding
  fighter's cards in array order (id, zone) + count + turn player, phase, turn. The array is the 50 main-deck cards
  (zone 8 deck, the first vanguard zone 1), then id 0 and id 99999 (zone 22); count 52 for a Vintage deck. Hidden
  moves (draws, damage and drive checks) can be solved one decision at a time from the hash.
