/* VGDD2 engine extension (fan mod), loaded as dinput8.dll from the game folder.
 *
 * The game imports DINPUT8.dll!DirectInput8Create only; this DLL forwards it (and the other
 * exports) to the real System32 dinput8.dll and, at load, installs 108 hooks in engine functions to add
 * ability mechanics the card tables cannot express. Every hook site is checked byte for byte
 * against the Steam ver.1.7.2 build first; on any mismatch that hook is skipped and logged.
 * Remove dinput8.dll from the game folder to disable everything.
 *
 * Mechanics (addresses for image base 0x140000000; each section below documents its hook):
 *  v1  condition 1000/1001 "this turn" history query (subject = history type, subject_value = flags,
 *      +0x10000000 = same name as your vanguard), circles 20/21 (back-left / back-right RC),
 *      dynamic number 130 (your "Nebula Knight" rear-guards).
 *  v2  trigger events 470 (became [Mental Pollution] on your turn), 475 (opponent discarded by your
 *      card in your ride phase), 476 (beginning of your drive step), 477 (this card Soul Blasted for
 *      your card's cost); trigger high-half markers 0x101 (event card is the opponent's) and 0x102 (by
 *      this unit's ability); actions 430 ([Mental Pollution], status 494) and 440 (nullify "cannot be
 *      hit"); filter 100 ([Mental Pollution]), 105 (same name as a card in your order zone), filter 17
 *      value | 0x8000 (NOT that trigger type); conditions 1002/1003 (phase), 1004/1005 (this card's own
 *      history), 1020-1022 ([Mental Pollution], your end phase), 1040/1041 (placed on an RC with a unit
 *      matching the filters); synthetic history types 200-204; select places 20-29 (the chosen unit's
 *      RC); cost place 60/61 (one or more / any number); dynamic numbers 131 (named cards in a zone),
 *      132 (10000 x discarded for this cost); zone high 0xF0 (undercover gauge), zone low 0xF1 (your
 *      vanguard has a clan icon); ride lock for DZ-BT09/010 (only by its own ability).
 *  v3-v9 D-Legion (section below; v9: the mate is a vanguard and a different unit), v7 card-text badges,
 *  v8 extra shop packs, v9.2 draw rate above the Refresh Rate option (set-fps), v9.7 fan characters
 *  (fighters / navigators from Dear Days 1, character numbers 47-57; data by modding/fanchars.py; v9.8 = all 8:
 *  Chrono, Aichi, Kai, Ren, Sophie, Samuel, Shinobu, Haruka), v10 deck list nation filter (deckfilter.c:
 *  tabs beside DECK BUILD's deck list; 4 hooks + the swap chain's Present), v10.4 Bomb markers for the fan set
 *  D-IB01 (markers.c: place 30, events 478/479, condition 1008, number 134, action 443; 3 hooks), v10.5 fight
 *  recording and replay playback (replay.c: every CPU / online fight saved to Saved Games\VGDD2\Replays, REPLAYS
 *  on the CPU FIGHT screen plays one back as fight kind 8; 8 hooks), v10.4.1 / v10.6 full screen with a
 *  draw rate above 60 (display.c: the refresh goes with the switch to full screen; 3 hooks), v10.6.6 for the
 *  fan set DZ-BT10: action 445 (your World becomes Stray Garden, status 495 on your player card, like Dark
 *  Night), conditions 1009/1010 (your World is / is not Stray Garden), 1011 (it is your turn), 1012 (this unit
 *  intercepted); no new hook (status table + condition hooks), v10.6.12 replay controls (replay.c: pause, speed,
 *  next decision / turn, rewind by restarting the replay fight and seeking; 2 hooks: game loop, result screen),
 *  v10.6.14 live spectating for Room Fight (spectate.c: fighters stream their recording over the room hub, kind 0;
 *  waiting members get LIVE FIGHTS and watch as a kind-8 fight under the room; 2 hooks: hub pump, room state 8),
 *  v10.6.16 spectators browse the field (replay.c: the fight's user controller switched on in kind-8 fights,
 *  guards keep it view-only; 5 hooks), VIEW = the other fighter's side (spectate.c), rooms of 2-6 players /
 *  3 tables (spectate.c: the creation window's Capacity popup; 1 hook),
 *  v10.6.17 the spectator's cursor switched on too (its own "on" byte; v10.6.16 showed only the Detail prompt),
 *  faster seeks: in the running replay fight a frame runs as many logic steps as fit in 30 ms (replay.c: step
 *  hook in the game loop; 1 hook), progress % on the bar; seeks skip the trigger check's drawn-frame waits and
 *  voice waits (voice_wait_busy replaced; 1 hook); a spectator's zone lists close again.
 *  v10.6.18 [Mental Pollution] unit badge: the field's Hollow badge slot shows fight sheet sprite 665 for a
 *  polluted unit (mpbadge.c: card_is_hollow at the badge pass only + the badge's sprite; 1 hook, 1 mid hook).
 *  v10.6.20 fighters see who watches ("Spectating (X)" under the opponent's avatar; spectate.c WATCH messages),
 *  R / Ctrl+R off while watching live; faster seeks: 150 ms turbo frames, anim acts updated up to 8x a step
 *  (replay.c detour 0x1400f6bb0; 1 hook), trigger / phase banner timers cut.
 *  v10.6.21 custom fighters: vgdd2_fanchars.txt next to VGDD2.exe (written by modding/fanchars.py) lists fan
 *  characters 47-57 whose art was painted on a DD2 fighter's canvas (modding/fankit.py); they use that
 *  fighter's cut-in scale / offset slots, voice keys by fanchars.py's formula (no new hooks).
 *  v10.6.22 online rooms: while online (room / matchmaking network client, or an online fight) the logic runs at
 *  60 ticks even when set to 120 (replay.c game-loop hook; the online code counts ticks), and a seat taken in a
 *  room is not undone by an older owner broadcast (spectate.c: seat change 0x140203f00 + record apply
 *  0x140204c90; 2 hooks): players were bounced off tables right after sitting down.
 *  v10.6.23 vgdd2_fanchars.txt lines can carry a fan fighter's own 11 layout values instead of "laid out like L"
 *  (fan fighters with Dear Days 1 art beyond the built-in 47-54: Yu-yu / Tohya in their DD1 outfits).
 *  v10.6.24 Stray Garden World badge: the field's World badge (Dark Night / Abyssal Dark Night emblem + label beside
 *  a player's side) shows the user's Stray Garden circle, fight sheet sprite 666, for a player whose World is
 *  Stray Garden (worldbadge.c: 3 mid hooks in the World badge pass 0x140350730).
 *  v10.6.25 Booster Pack filter past 64 packs: the deck builder's card filter kept the selected packs in one
 *  u64, so supply rows 64+ were impossible; packs 64-255 now live in a side table (packfilter.c: the filter's
 *  test / set / reset replaced, its card check wrapped).
 *  v10.6.26 start-up logos skipped: LogoMgr (Bushiroad Games, FuRyu, warning, autosave notice) loads, then fades
 *  out and ends at once; the game then opens first-time settings or the title as usual (introskip.c, 24-byte patch).
 *  v10.6.27 a fourth extra shop pack, the vintage fan set BT11 "Seal Dragons Unleashed" (g_extra_shop row 59, 200 VP,
 *  vintage tab 9 like BT10); the filter-only CUSTOM tile moves to supply row 60. No hook changed.
 *  v10.6.28 "your opponent looks at the top of his or her deck": a look (action 9) at target 0x19000E (top of the
 *  opponent's deck, used by no real card) is done by the opponent (opplook.c, from eff_hook; BT11/060, BT11/068).
 *  v10.6.29 a fifth extra shop pack, the standard fan set DZ-BT11 "Symphony of Might & Bloom" (g_extra_shop row 60,
 *  300 VP, DZ-BT tab 4 like DZ-BT10); the filter-only CUSTOM tile moves to supply row 61. No hook changed.
 *  v10.6.30 DZ-BT11 / collab cards made exact (5 workers, dzbt11_e1..e5.c): E1 bind / deck / hand history
 *  (events 540-542, conditions 1100/1101, history 220/221; detours bind act 0x1400e34e0 + deck return 0x1400f1990),
 *  E2 order zone / gauges / guardians / Prison / Grimoire (events 550-552, filter 114, actions 490-492, condition
 *  1110, numbers 147/148; detours 0x140315fd0, 0x140132c70, 0x140114ea0), E3 damage check / heal lock / VC-only attack
 *  / Superbia battles / critical history / "perform two" (event 560, conditions 1120-1124, actions 500-503, numbers
 *  149/160/161, history 240), E4 originalDress to drop / soul lock / AUTO block / has Boost / EX01 ride (actions
 *  510-512, condition 1130, filter 122; mid hooks 0x14032c8fd/0x14032ca4a/0x1400f3222, detour 0x1402f6780), E5
 *  previous position / column left / total grade (events 580-582, zone lows 0xF9/0xFA; detours 0x140311a50,
 *  0x140166180, 0x140169210). See README Values.
 *  v10.6.31 DZ-BT11/003 Trickstar & Suendi #1: status 514 bit 4 (action 510 amount 4) lets a unit on RC count as
 *  one "Trickstar" + one <Prayer Dragon> for XoverDress; FightMainPhase state 11 mid hook 0x1400dc8a3 lists every
 *  material once before FightActAbilityXOverDress links them (dzbt11_e4.c).
 *  v10.6.32 "up to one X and up to one Y" selects (number mode 0x11, e.g. Nirvana Jheva D-BT06/001): a card that
 *  matches several filters may fill any ONE of them (assignment search in E5's choosable hook 0x140166180), so
 *  Trickstar & Suendi can be the "Trickstar" next to another <Prayer Dragon> (dzbt11_e4.c).
 *  v10.6.33 Frieren EX01 Fern attacked twice: the game keeps an attack request while any of its attackers can
 *  attack, and Fern stands again at the end of that battle; detour of the request end check 0x14014fb00 drops an
 *  action 500 request after its attack. Condition 1125 = first battle of THIS battle phase (main-phase request
 *  battles not counted; the game's kind 11 counts them), for EX06 Stark (dzbt11_e3.c).
 *  v10.6.34 DZ-BT11/021 Lugeila: conditions 1102/1103 = this card's LATEST record of a history type matches the
 *  query flags, found by the live card only (the game's per-card test also compares the instance, which changes when
 *  the unit is retired into the drop), so "placed on RC by your vanguard's ability this turn" holds in the drop (dzbt11_e1.c).
 *  v10.6.35 printings of hard-coded cards (2025 promos: Energy Generator, Trick & Treat!, ...): a detour of
 *  hardcoded_ability_create 0x1402f4560 maps the printing id to the source card's id and set factory (prprint.c).
 *  v10.6.36 D-Legion: the attack declaration's other "this unit attacks ..." events reach the mate too (149 while not
 *  boosted for Daikaiser as Bravern's mate, 118, 12, 93, 65, 165, 370, state ones); fire_event_source 0x140312ed0 and
 *  fire_event_list 0x140313940 are hooked for them (call sites by return address).
 *  v10.6.37 Stray Garden World badge visible: its label parameters (scale, opacity) no longer come from anim slot 0/1
 *  (the Dark Night appear / disappear animation, never played for Stray Garden); 2 mid hooks (worldbadge.c).
 *  v10.6.38 an [EB] cost part cut to 0 by status 500 (Kuresh DZ-BT10/038) still counts as paid: the payment adds the
 *  Energy Blast record (type 0x31) to the ability store, so condition 308 ("you did not pay [EB]", Calliopeia
 *  DZ-BT07/013 #2) no longer binds a third Tiding (dzbt10_e3.c). Debug-only diagstore.c (/DVG_DIAG_STORE).
 *  v10.6.39 per-fight notes of the card modules are cleared at every fight setup (engine_fight_reset, called from
 *  rp_reset_engine_state): condition 1125's "battles before the battle phase" note (Stark DZ-BT11/EX06) was keyed by
 *  turn number only, so a main-phase attack on turn N of an earlier fight made Stark's first battle on turn N of the
 *  next fight "not the first" (no restand). Same for the other turn-keyed notes in dzbt10_e3/dzbt11_e2..e5.
 *  v10.6.40 freeze recorder (freezewatch.c): a watchdog thread writes vgdd2_freeze.log (kept across starts) when the
 *  main thread finishes no frame for 8 s (stack samples of every thread), when the CPU has a decision open 30 s or
 *  nothing is decided for 45 s in a running fight (main-thread snapshot: fight / thinkers / FightAnim acts), or on
 *  Ctrl+F11; think_request 0x14014a430 + fight_update 0x1402d4770 hooked. The old engine log is kept as
 *  vgdd2_engine.prev.log.
 *  Ours v10.6.126: G units in vintage are back as a real part (gunits.c, schedule B1): any vintage G unit (type 22) needs no ride
 *    deck, G DECK tab in the vintage editor, Stride in vintage fights, G guardians (circle 22, G key / button). Never run in game.
 *  Ours v10.6.58: fan characters up to 60 (mod dd2_rp_fighters: 59 Tristen, 60 Hao): FAN_LAST 60, FAN_MAX 14, the navigator
 *    lists (58 entries) grown to 64 by navlimit.c, plates 59 / 60 = sprites 0xF4 / 0xF5.
 *  Ours v10.6.57: the CPU list plate remap (fan_plate_sprite_cb) removed: navpic.c's hook does it, both shifted every plate.
 *  Ours v10.6.56: donor DZ-BT11.1.2 (their 10.6.43-48 above): BT12 E1, declare.c edits, Refresh Rate 90 / 120, online at 90,
 *    navigator pictures past character 46. Shop tiles stay ours (61 DZ-BT12, 62 BT12, 64 EB07, 65 EB08, 67 BT13).
 *  Ours v10.6.55: donor DZ-BT11.0.9 (their 10.6.41-42 above).
 *  Ours v10.6.74: review of 10.6.73: disp_hook tested the DZ-BT10 E1 range 480-489 before event 483, so a "when this unit
 *    Legions" trigger (TD14/001 #1) never matched; 483 is now dispatched first and the self test covers it.
 *  Ours v10.6.73: legion.c: vintage Legion (TD14 Seeker of Hope) on the D-Legion code: event 483 "this unit performed
 *    Legion" (fired to the leader when its mate is placed), condition 1013 "your vanguard is in Legion".
 *  Ours v10.6.72: g_extra_shop row 71 for vintage BT15 (mod vintage_bt15); name_part_mod_jp.h + Blue Storm, Phantom,
 *    Illusionary Revenger, Mordred Phantom.
 *  Ours v10.6.71: intercept_log.c logs "cannot intercept" (action 71, status 0x27) and every GC placement (user: Raien's
 *    chosen unit still intercepted); diagnostic only.
 *  Ours v10.6.68: condition 1062 (unlocktarget.c): an unlock ability is offered only while its unit can still be reached; a unit
 *    locked again is skipped, not given an activation (Chaos Breaker after Palladium, user 2026-11-05).
 *  Ours v10.6.54: unlocktarget.c gives no target for a unit that is locked again.
 *  Ours v10.6.53: unlocktarget.c checks the unit's zone and id, not its version.
 *  Ours v10.6.52: "that unit" for abilities on event 242 (unlocktarget.c: BT13/007 Chaos Breaker, BT13/081 Palladium).
 *  Ours v10.6.51: character 58 (mod dd2_rp_fighters): FAN_MAX 12, its list line comes from mods/dd2_rp_fighters/fanchars.txt while the
 *  mod is on in modloader/set_mods.json; no menu voice slot past 57 (the game's lookup answers no voice), plate sprite 0xF3.
 *  Ours v10.6.50: logs event 242 on rows with the 0x101 marker.
 *  Ours v10.6.49: name parts in TRIGGER filters match mod cards too (name_parts_en.c, hook on 0x140119a80).
 *  Ours v10.6.48: g_extra_shop row 67 for vintage BT13; name_part_mod_jp.h regenerated with its parts.
 *  Ours v10.6.59: g_extra_shop row 68 for vintage BT14; name_part_mod_jp.h regenerated with its parts.
 *  Ours v10.6.63: g_extra_shop rows 69 EB06 + 70 EB09 (mod vintage_eb06_eb09, Extra Booster tab).
 *  Ours v10.6.64: eb09.c: action 226 (trigger effect) skipped for the non-turn player while the turn player's vanguard is
 *  Nouvelle Vague (EB09/001); condition 1060 = this unit's critical vs count (EB09/003 Blast Bulk Dragon).
 *  Ours v10.6.65: eb09.c condition 1061 = your vanguard is REST (EB09/002 Cruel Dragon's hand AUTO).
 *  Ours v10.6.61: event 242 with marker 0x101 (Chaos Breaker, Palladium) only in the opponent's end phase (phase 6).
 *  Ours v10.6.60: fan characters up to 61 (mod dd2_rp_fighters: 61 Reverse Kai): FAN_LAST 61, FAN_MAX 15, plate sprite 0xF6.
 *  v10.6.41 number 161 (Krysrain Cadenza DZ-BT11/016 Divine Skill, "increase or decrease to match this unit") keeps
 *  this unit's boost while its booster stays on its circle (official Q&A); before it left every boost out, like the
 *  hard-coded DZ-BT01/016 (dzbt11_e3.c).
 *  v10.6.42 event 540 (Selivant DZ-BT11/011): a card bound FROM THE FIELD now gets the game's own left-the-field
 *  snapshot bump (as for 431), so its "call this card" finds it in the bind zone (dzbt11_e1.c).
 *  v10.6.43 vintage BT12 / TD12 / EB07 / EB08 (fan contribution): "declare a card name" for EB07/004 Stellar Magus and
 *  EB07/014 Crescent Magus (declare.c: conditions 1050-1053, action 520, action 8 notes the revealed card); shop rows
 *  61 BT12 (vintage tab 9), 62 EB07 + 63 EB08 (extra booster tab 10), 200 VP each; D-PR-2025 (64) and CUSTOM (65) are
 *  filter tiles only, after every sold pack.
 *  v10.6.44 BT12 E1 (bt12_e1.c, the last BT12 approximations): event 590 "your opponent's rear-guard is locked due to an
 *  effect from one of your cards" (fired from the lock act, dispatched as 328), event 591 "your other unit is placed on
 *  VC in this unit's column" (after 119 + the game's column test), filter 130 "not the attacking unit or its booster",
 *  action 530 "repeat this ability from step N if this step called a card" (activate_next_step detour).
 *  v10.6.45 Refresh Rate option 30 / 60 / 90 / 120 in the Options screen (fpsoption.c): 90 / 120 draw at that rate
 *  and run the game logic at it (1.5x / 2x as fast); online stays at 60 (v10.6.22).
 *  v10.6.48 online fights at 90 (onlinefps.c): with Refresh Rate 90 / 120 an online fight runs at 90 ticks (rooms,
 *  lobby and matchmaking stay at 60); the network tasks (Room / Free / Rank / Local / DSkill fight menus, MatchMakeTask,
 *  RoomTask, fight::NetworkFight) still update 60 times a second and FightActSync gives up after 40 s (v10.6.139: 90 s).
 *  v10.6.49 rank seasons (ranked.c): Ranked uses the board "ranked-match-<season>" (season = the package's latest
 *  booster, reset at a new season: high ranks lose more); Rank Points live in a sealed rank file (the save's value is
 *  overwritten, edits break the seal); every ranked fight goes into a match history published through Steam Cloud
 *  and shown from the Ranking screen (HISTORY, F9), each fight checked against the opponent's own history.
 *  v10.6.50 the match history is only published once the first start's Rank Points are set (never a 0 RP copy).
 *  v10.6.51 the first season starts everyone at 0 Rank Points (rank files of v10.6.49-50 start again at 0).
 *  v10.6.52 ranked: the opponent's SteamID from the game link (Ranked leaves the room slots 0, so no fight could be
 *  confirmed), MY HISTORY on the RANK FIGHT menu (only its network pump runs while the panel is open); the overlay
 *  draws text in any language (Uniscribe, one cached texture per string) instead of '?'.
 *  v10.6.53 event 471 "a Bomb marker was removed from one of your opponent's circles" (markers.c), for the errata of
 *  the fan card D-IB01/002 Runaway Explosion.
 *  v10.6.54 soul lock (status 515, Solitary Hero, Isami Ao) no longer flickers: CONT passes (cont_apply) run outside
 *  the lock, so the card's own CONT always finds it and costs (the Prison's Soul Blast 1 too) cannot take it.
 *  v10.6.55 Options > Refresh Rate shows its right arrow up to 90 (fpsoption.c: the screen's second choice count,
 *  0x1402384c0 item 15, used for the arrows, is 4 too; it hid the arrow from 60 up although 90 / 120 could be picked).
 *  v10.6.56 one ride, one trigger: an AUTO with an OR of 277 ("placed by riding from a unit in the {i:35} state") and 4
 *  ("placed by riding from" + filters) triggers once when the ridden unit is both (Marche Fleur, Lianorn Vivace ridden
 *  from Lianorn Traumend drew 2; the trigger loop 0x1400b04f0 is wrapped).
 *  v10.6.57 watching a Room Fight live runs at the fighters' rate (up to 90, onlinefps.c) instead of 60; the room
 *  still updates 60 times a second (catch-up / 2x / 4x keep spectate.c's one-update-a-frame rule).
 *  v10.6.58 spectators (replays, live watches) open a rear-guard's own list (its originalDress): the rear-guard case of
 *  user_ctrl_zone_button skips the bottom fighter's IsUser test; the in-fight option menu opens with only its display
 *  toggles (Final Turn and Concede switched off where the menu opens) (replay.c).
 *  v10.6.59 multi-target attacks from the attack result fill 0x140141060 work: its 2nd argument is the BOOSTER (NULL
 *  without a boost), not the target, so status 498 (Schenheit Rotovisor DZ-BT10/028, dzbt10_e2.c) never added the
 *  chosen RC; it now reads the target from the attacked list. Both 498 and 513 (Superbia, dzbt11_e3.c, whose
 *  0x140118ca0 test was inverted: 1 = CANNOT be attacked) skip units the game's own test refuses.
 *  v10.6.60 filter type 140 "retired together with the triggering card" (retirebatch.c): event 415 fires once per
 *  retired unit, so "choose one of those retired cards" (zone 0x2e0000) saw one card (Excessivm DZ-BT10/027 picked a
 *  vanished Shadow Army token); 415s are grouped into batches (ability resolution start 0x14014c350 = new batch).
 *  v10.6.61 room setting Private Hands (privhands.c, from spectate.c): the Create Room window's hidden row 6 (lobby key
 *  room_watchinggame) is shown, relabelled and its ON/OFF read the other way round; while a member watches a private
 *  room live, the bottom hand is drawn sleeve up, its card details and numbers are hidden.
 *  v10.6.62 (Miqdard put into drop past "cannot be retired", miqdard.c) was removed in v10.6.65: by the official ruling
 *  the game's own interaction is correct (put into drop from the field is a retire, CR 7.18.2; user 2026-11-07).
 *  v10.6.63 "This card is (also) regarded as X" with no zone counts toward X's copy limit (deckname.c, CR 8.1.5.2): the
 *  card name getter 0x140276940 is replaced; its 4 deck-count callers (editor name groups, deck check, name count,
 *  restricted list) get the regarded card's name; aliases found once in the Japanese card text (2025 alt-arts, Vyrgilla).
 *  v10.6.64 "the drive becomes N" (action 188, Daicrawler D-PR/1441) is a set value and the D-Legion drive step is guarded
 *  (legiondrive.c): card_drive 0x140116af0 reads a card a 188 effect set this turn as N + the drive statuses appended after
 *  it (not the delta worked out at resolution); in the drive step a D-Legion leader on VC is the attacker and may drive
 *  check even where battle_attacker / 0x140117fc0 said no, an attached mate counts with its leader's drive; each D-Legion
 *  drive count and every correction is logged. Live-only report: replays always gave drive 1, so this is not proven.
 *  v10.6.67 DZ-LBT02 "Season of Wonders" exact pass (lbt02_e1..e5.c, one-line dispatches marked DZ-LBT02 EN): history
 *  270/271 (placed on VC / stood during a battle phase), events 610-614 (GC from hand/deck, intercept from this column,
 *  soul from hand by your VG, RC from soul by your VG), cost place 72 (different names), actions 560/561 (next [CB] /
 *  discard reduced), action 570 / status 538 (race-limited trigger power, mid hook 0x140127161), event 630 (additional
 *  trigger effect resolved in the drive check, mid hook 0x1400cbee2), number 185 (original Shield of the discarded card),
 *  filter 170 (printed clan icon), condition 1200 (damage zone -> order zone), prprint row 17013 <- DZ-BT02/017;
 *  a ninth extra shop pack DZ-LBT02 (g_extra_shop row 64, 300 VP, DZ-LBT01's tab 5; EXTRA_SHOP_MAX 9).
 *  v10.6.68 the deck list's Vintage tabs show the vintage nations' own flags (deckfilter.c): pages vflag01-06_mod_8888
 *  that modtool build-icons adds to the standalone icon.tpc (US, DE, SG, DZ, MG, Zoo); a missing page keeps the clan
 *  emblem drawn before. Preview export DeckFilterPreviewIcons (icon.tpc from a file).
 *  v10.6.70 events 612-614 (lbt02_e2.c): an AUTO checked through an RC's left-field snapshot gets the game's own
 *  snapshot bump (dzbt11_e1.c e11_follow_move, as 540 since v10.6.42), so "call this card" finds Rocclark DZ-LBT02/011
 *  in the soul / Embeliell DZ-LBT02/008 in the drop after they left an RC (tester: Rocclark paid CB1, stayed in soul).
 *  v10.6.71 Sneak Preview Sealed, offline (sealed.c): "{Std} Create New (Sneak Preview)" opens 5 packs of a Standard
 *  booster into a pool (Saved Games\VGDD2\SneakPreview), the deck editor lists only that pool + free starter cards,
 *  decks are 4 ride + 26 main (<= 9 triggers, <= 2 heal, <= 1 over, no copy limit); in CPU FIGHT the CPU gets its own
 *  5 packs, a built deck and a generated AI card table; the fight is lost at 4 damage and every card has every
 *  nation. Deck list tab SNEAK PREVIEW (deckfilter.c). The 5 packs are shown with the shop's own ShopPackOpen,
 *  hosted by the deck list (ShopRes as its child task, child launcher 0x140373720 detoured). Also clanfmt.c: a One Clan deck's lock is also written to its
 *  problem codes [28..29] = {0xC1A0, mark}: the +0x1FC mark was lost at the first save (the deck list rebuilds records
 *  from recipes), so a re-edited locked deck listed every Vintage card.
 *  v10.6.72 Schenheit Rotovisor's chosen RC is remembered (dzbt10_e2.c): dynamic 137 also reads the ability's circle
 *  list (hist+0xD80+0xBC0), where select mode 0x15 (request kind 0x1E) leaves the choice; it read only +0xC12 (kind
 *  0x13), so status 498 held position 0 and the v10.6.59 attack hook never had a circle to add.
 *  Ours v10.6.119: headless autoplay mutes the game's own audio sessions (Windows mixer, this process only).
 *  Ours v10.6.118: autoplay effect log takes card / ability from the effect entry (the row argument is not the row).
 *  Ours v10.6.117: headless autoplay keeps the title screen update off while it runs (FightMgr was lost).
 *  Ours v10.6.116: headless autoplay logs access violations (address, data address, exe return addresses).
 *  Ours v10.6.115: autoplay writes every executed effect (card, ability, step, action, targets) to <time>_effects.tsv.
 *  Ours v10.6.114: autoplay headless=1 - fights created straight from the title screen, window hidden, no menus.
 *  Ours v10.6.113: autoplay.c - with vgdd2_autoplay.txt in the game folder, CPU-vs-CPU fights of library decks run unattended
 *                 at turbo speed from the CPU FIGHT screen (kind 8, recorded as _Auto.vgr), results in Saved Games\VGDD2\Autoplay.
 *  Ours v10.6.112: donor DZ-LBT02.1.2 merged (their 10.6.74: Crowind's bound total uses each card's grade when paid,
 *                 CR 11.13; their 10.6.75: room join sounds, roomsound.c, below).
 *  v10.6.104 (their 10.6.73, DZ-LBT02.1.1) dzbt11_e5.c: the request copy 0x140120650 is replaced so copies of a total-grade select keep "equal to X" (human selection screen; Crowind DZ-BT11/005).
 *  Ours v10.6.111: a deleted vanguard is face down (card flag 0x2 off until the end of its owner's turn, delete.c); a Legion
 *                  effect (441) with nothing chosen for the mate is logged (Thing Saver BT16/002 #1's soul Legion).
 *  Ours v10.6.110: a deleted vanguard's abilities cannot be used, ACT included (delete.c hooks ability vf 0x1400ac6d0).
 *  Ours v10.6.109: a twelfth extra shop pack EB10 (Divas Duet, mod vintage_eb10): g_extra_shop {75, 200 VP, Extra Booster tab 10}.
 *  Ours v10.6.108: a eleventh extra shop pack BT16 (Legion of Dragons & Blades, mod vintage_bt16): g_extra_shop {74, 200 VP, tab 9}.
 *  Ours v10.6.107: paralysis geometry diagnostic: with markers 676-678 in the fight sheet (make_paralyze_sparks.py diag) they replace the lightning.
 *  Ours v10.6.106: paralysis lightning lies flat on the card (world matrix in the second pass), sheet parts centred by the game.
 *  Ours v10.6.105: paralysis lightning drawn in the second field pass (FightAnimCard vf +0xF8), the first one hid it under the card.
 *  Ours v10.6.103: paralysis lightning faces the camera (badge orientation) and sits in front of the card (0.36 up, 0.18 toward).
 *  Ours v10.6.102: paralysis lightning lifted 0.20 over the card (+0.11 z toward the camera): at +0.03 the card covered it.
 *  Ours v10.6.101: paralysis lightning also on STANDING units with "cannot stand" (paralyze.c, frame turned 90 degrees).
 *  Ours v10.6.100: event 910 "your unit is placed on GC from your hand" (otherev.c, refired after 283; FC02/013 Kasumi Rogue #0).
 *  Ours v10.6.99: the shop's pack list had room for 64 packs (ShopPackSearch +0x108 = 0x40): FC02 made the 65th and the shop
 *  crashed (0x14023aab4); capacity 0x80 (one byte at 0x1402444cf).
 *  Ours v10.6.98: a tenth extra shop pack FC02 (Fighters Collection 2014, mod vintage_fc02): g_extra_shop {73, 200 VP, tab 10};
 *  EXTRA_SHOP_MAX 16 -> 20 (arrays only).
 *  Ours v10.6.97: paralyze.c, display only: electric arcs (fight sheet sprites 667-674) over units with status 0x45
 *  (action 146 "cannot stand during the next stand phase") until their owner's next stand phase has passed.
 *  Ours v10.6.96: donor DZ-LBT02.1.0 merged (their v10.6.70-72 above: Rocclark / Embeliell snapshot bump, Sneak Preview
 *  Sealed sealed.c + deck list tab + df_purge, Schenheit's remembered circle). lobbytag.c: the tag comes from
 *  modloader\cache
untime\lobby_tag.txt when the preset ships one (mods/shared/data/lobby_tag.txt = the author's
 *  "dd2fan.51", user 2026-11-08: meet the author's players), else the dd2m.XXXX hash as before.
 *  Ours v10.6.93: condition 1064 "the number of different card names among the cards the selector finds <cmp> count"
 *  (diffnames.c; the game's own build_card_query + query_collect, names as card_name_of): BT15/033 / 070 / 072 count
 *  "each different rear-guard with Я" (until 10.6.92 their rows used kind 7 = every such rear-guard). Zone low 0xF6
 *  (namesel.c) = the same name as the FIRST card chosen in select 0 when two or more were chosen (the game's 0x1f takes
 *  the last): BT14/019 Master Wisteria searches one card for EACH chosen rear-guard's name.
 *  Ours v10.6.92: events 905-907 (otherev.c), run after the game's 307 / 395 / 192: 905 "another of your units' attack
 *  hits a vanguard" (BT14/056 Dolgal Liberator), 906 "another of your units is placed on RC from the soul" (BT15/078
 *  Upright Lion), 907 "your card is put into the drop zone from your soul" (BT14/069 / 072 Myth Guards on RC).
 *  Ours v10.6.95 (BT16 vintage set, 2026-11-07, SOURCE ONLY: not built into the game, the user keeps BT16 out for now):
 *    legion.c event 908 "your vanguard performed Legion" (any of your cards) + condition 1066 "you performed Legion this
 *    turn"; delete.c action 905 / condition 1065 / event 909 (Link Joker "delete": the rows put statuses 203 / 197 / 300 on
 *    the opponent's vanguards, 905 notes them and fires 909). Events 908 / 909 leave the reserved 900-909 block.
 *  Ours v10.6.94: unlocktarget.c: action 174 (remember) on target 0x2e0000 remembers EVERY unit noted for this card's unlock
 *  that can still be reached, so Chaos Breaker (BT13/007) / Palladium (BT13/081) let the player choose one (select 0x3F).
 *  Ours v10.6.91: event 900 "during your turn, your opponent's card is put into his or her bind zone" (oppbind.c, fired
 *  from the DZ-BT11 E1 bind listener; BT13/050 Kokujyo), condition 1063 / action 904 "once per battle" per player and slot
 *  (oncebattle.c; BT14/004 Yatagarasu #1's guardian row). Events 900-909 are ours (901-909 reserved, never match).
 *  Ours v10.6.90: the vintage flag icon.tpc is read from modloader\cache\runtime\vintage_flags.tpc (deckfilter.c): 10.6.89 had
 *  the loader serve it to the game as ui/common/icon/icon.tpc and the game hung on a black title screen (2026-11-07).
 *  Ours v10.6.89: donor DZ-LBT02.0.0 merged (their v10.6.65-68 above: Miqdard detour removed, Vintage One Clan decks
 *  and rooms (clanfmt.c), DZ-LBT02 lbt02_e1..e5.c, vintage nation flags on the deck list tabs). Their DZ-LBT02 pack is
 *  OUR tile 72 (their 64 is our EB07). Our actions 560-563 (nounlock / winaction / facedown / redirect) moved to
 *  900-903: 560/561 are theirs now (DZ-LBT02 E3, next [CB] / discard reduced); ours stay at 900+ from here on.
 *  Ours v10.6.83: donor DZ-BT11.2.4 merged (their v10.6.62-64 above: Miqdard past Alden's retire protection, "regarded as"
 *  cards share the copy limit, Daicrawler "the drive becomes N" + D-Legion drive step); ours 10.6.79-82 = cpuversion.c.
 *  Ours v10.6.78: nounlock.c: action 560 "your opponent's locked cards cannot be unlocked during their next end phase"
 *    (BT15/000 Omega Glendios #1): the end-phase unlock act (0x1400eae30) skips that player's records in that end phase.
 *  Ours v10.6.77: markers.c rcplaced_hook: a unit called to RC from among looked-at cards (Look zone 21) gets the game's
 *    "placed on RC from your deck" events (210 / 234 / 256): looked cards never left the deck (Zorron, user 2026-11-06).
 *  Ours v10.6.76: lord.c: Lord (kind 5 on zone 0x10095) answered with full clan sets when an "is also a <<clan>>" (status
 *    209) or "becomes <<clan>>" (174) status is in play: Omega Glendios' Я rear-guards could not attack (user 2026-11-06).
 *  Ours v10.6.75: donor DZ-BT11.2.3 merged (their v10.6.57-61 above: spectate at the fighters' rate, spectators open a
 *  rear-guard's own list, multi-target attack fill fix (Schenheit, Superbia), retirebatch.c filter 140 / event 415 batches
 *  (Excessivm), room setting Private Hands); our 10.6.74 Legion dispatch fix kept.
 *  Ours v10.6.70: fan characters up to 62 (mod dd2_rp_fighters: 62 Harvey): FAN_LAST 62, FAN_MAX 16, plate sprite 0xF7.
 *  Ours v10.6.69: donor DZ-BT11.2.2 merged (their v10.6.55-56 above: Refresh Rate right arrow, Vivace one ride one trigger).
 *  Ours v10.6.67: eb09.c: Nouvelle Vague nullifies damage-check triggers in FightActPhaseTriggerCheck (its vtable slot +0x128),
 *  not only action 226; condition 1061 calls logged (Cruel Dragon).
 *  Ours v10.6.66: donor DZ-BT11.2.1 merged (their v10.6.52-54 above: ranked opponent / MY HISTORY / any-language text,
 *  event 471 for D-IB01/002 Runaway Explosion's errata, soul lock 515 steady).
 *  Ours v10.6.62: donor DZ-BT11.2.0 merged (their v10.6.49-51 above: ranked.c, roomlist.c, diagcloud.c); lobbytag.c writes
 *  lobbypatch.py's online patch in memory (we never patch the exe): lobby tag "dd2m.XXXX" = hash of the preset's card data,
 *  so only players with the same mods meet, and worldwide room / quick-match search.
 *  Ours v10.6.47: donor DZ-BT11.0.8 merged (their v10.6.38-40 above; our own 10.6.40-46 are other changes, e.g. declare.c).
 *  v10.6.75 room join sounds (roomsound.c): in a Room, the game's "hello" chime (SE_COM_HELLO) when someone new
 *  joins the room, its "start" sound (SE_COM_START) when someone sits down across from me at my table.
 *  v10.6.76 granted bind (grantbind.c): the card Exorcist Mage, Dan Dan's given AUTO binds for a "Dungaree" unit is
 *  "bound with this card's effect" of that Dungaree (its bound-by store records get the triggering card as source),
 *  so Sealed Demon Dragon, Dungaree's CONT -2000 and ACT cost see it.
 *  v10.6.79 hide the result screen (resulthide.c): on the Received Vanguard Point list a HIDE RESULTS button (V) hides
 *  the whole WIN / LOSE screen (its draw skipped, its update paused) and gives the field cursor back, view only with
 *  replay.c's browse guards (zone lists, card zoom); the same button / V shows the results again without leaving.
 *  v10.6.81 vintage BT13 + TD13 merged from GitHub (Shonagon-Sei/VGDD2-Fan-Mod PRs 1 + 2, contributed by Tristen; their
 *  engine numbers 10.6.57-10.6.59 were on the 10.6.56 base, all three are in this one version):
 *  unlocktarget.c gives abilities on event 242 (a locked card is unlocked) "that unit" (BT13/007, S07 Chaos Breaker
 *  Dragon; BT13/081 Palladium), condition 1062 offers them only while that unit can still be reached, event 242 with
 *  marker 0x101 only in the opponent's end phase, action 174 (remember) on target 0x2e0000 remembers every such unit so
 *  the player chooses which one to retire / lock again (merge fix: eff_hook now routes 174 too, the PR left it out);
 *  oppbind.c: event 900 "during your turn, your opponent's card is put into his or her bind zone" (BT13/050 Kokujyo),
 *  fired from the DZ-BT11 E1 bind listener, 901-909 reserved; shop row 65 BT13 (row 64 is DZ-LBT02), EXTRA_SHOP_MAX 16.
 *  Ours v10.6.135: filter 900 "a unit is on the circle behind this unit" (bt17.c; BT17/017 Phoenixraizer Drill-wing's stand).
 *  Ours v10.6.137 (approxfix.c, APPROX audit): action 909 turn slot used, conditions 1068 (turn slot free) / 1069 (used by this
 *  card), zone lows 0xE0 (same name as a unit on your VC: vanguard or Legion mate) / 0xE1 (opponent's, not in this battle).
 *  Ours v10.6.134: a name part found only inside another word or name is no match (name_part_not.h: "Stark" in "Starker Wind",
 *  "Witch" in "Witch Doctor", retail "Eva" in "Miracle Pop, Eva"); mod cards have English names in the ModLoader install.
 *  Ours v10.6.133: retail name parts also try name_part_mod_jp.h's spellings (part 114 "Raizer" vs "Phoenixraizer": Perfect Raizer).
 *  Ours v10.6.132: name part "Raizer" also matches "raizer" (name_part_mod_jp.h): Phoenixraizer Drill-wing was no "Raizer" vanguard.
 *  Ours v10.6.131: a deleted (face-down) vanguard can be looked at by the other player (delete.c, card_visible_to hook).
 *  Ours v10.6.130: donor DZ-LBT02.2.0 merged (their v10.6.76-82: grantbind.c Dan Dan, exfmt.c EXTREME format,
 *                 optrows.c / fightmusic.c / dd1foil.c / facehq.c Dear Days 1 options, resulthide.c, cpubutton.c).
 *                 Their BT13 merge (10.6.81) is our own unlocktarget.c / oppbind.c: ours kept, shop rows ours.
 * v10.6.95 (PR by Tristen: vintage BT14 / EB06 / EB09): shop rows 66 BT14 (tab 9), 67 EB06, 68 EB09 (tab 10), EXTRA_SHOP_MAX 19
 *  (D-PR-2025 / CUSTOM move to 69 / 70); eb09.c (Nouvelle Vague nullifies the opponent's trigger effects: vtable patch on
 *  FightActPhaseTriggerCheck +0x128, trigger states 8-13 -> 0xe; the game's action 226 as a fallback;
 *  condition 1060 this unit's critical; its 1061 is not wired, no row uses it); oncebattle.c (condition 1063 / action 904: once per
 *  battle slots, BT14/004 Yatagarasu); otherev.c (events 905-907: another unit's 307 / 395 / 192, fired from markers.c;
 *  BT14/056 Dolgal, BT14/069 / 072 Myth Guards; 906 / 910 are dispatched but not fired: no row uses them here);
 *  namesel.c (zone low 0xF6: the first chosen card's name; 0xF7: any chosen card's name, BT14/019 Master Wisteria);
 *  approxfix.c turn slots only (action 909, conditions 1068-1070: EB09/002 Cruel Dragon, BT13/048 Gadriel). approxfix.c's filters 901 / 902, zone lows 0xE0 / 0xE1 and marker 0x111 are in
 *  the file (its self test runs them) but NOT wired here, and its mid hook (install_approxfix) is NOT installed: rows
 *  of later sets use them.
 * v10.6.96 (collab boxes: Mushiking D-BT11/EX, The Quintessential Quintuplets D-BT12/EX + D-PR/573, Love and Berry
 *  DZ-BT05/EX + D-PR/1033; three modules, lines marked COLLAB MK / QQ / LB): collab_mk.c (events 650 "this Attack is used" /
 *  651 "you get this crest", conditions 1210-1212 Mushi Skill / Finishing Attack / Super Finishing Attack of the attacker,
 *  actions 591 use Attack, 592 / 593 change / add the attacked unit, 594 = status 550 set orders not played, filter 175
 *  Attack card, zone low 0xFD, ride lock table {crest, race} for the three crests; no new hook); collab_qq.c (events 665
 *  beginning of your turn, 666 / 667 attack did not hit, marker 0x10F, condition 1225, actions 605 you win / 606, numbers
 *  197 198 205 206, crest 18071 sends non-Quintuplet cards to the drop; NEW detours 0x1400f0080, 0x1400d1350, 0x1400de9c0);
 *  collab_lb.c (event 680, condition 1240, action 620, filters 185-187; no new hook).
 * v10.6.97 room settings after the room is made (roomset.c; user: "change room settings once the room has been
 *  created"): a ROOM SETTINGS button (host, room screen) opens the game's own create window with the room's settings
 *  (room state 19 detoured at 0x140224300, defaults end mid hook 0x140218BA1); OK writes the room's RoomTask / client /
 *  server (= lobby) copies and sends 'VGRS' SET over the room hub; members take it (at once, or after their fight).
 *  Capacity and switches into / out of D SKILL STANDARD stay; refused while a table has both seats taken.
 * v10.6.98 (user 2026-11-13: "Mushiking set orders are activating twice should only be once"): collab_mk.c: an Attack
 *  card is used once per rest (action 591 skips a card already used this turn) and each use resolves once (condition 1213 =
 *  this card's use is waiting; taken by the first effect of the card's own ability, cmk_effect_seen from eff_hook); the nine
 *  Attack cards D-BT11/EX11-EX19 carry 1213 as the step-0 condition of their AUTO.
 * v10.6.99 story fights get replays (user 2026-11-13): replay.c records fight kinds 3 / 4 / 5 (story; rp_kind_recorded,
 *  files _Story.vgr, list label STORY); kind 6 (lesson) and 7 (tutorial) stay out. NEW hook 0x14014a2c0 (ask request 30
 *  before a trigger check): a replay of a kind-4 recording (story chapter 0 scenarios 0x1f / 0x2e, the story picks the
 *  checked cards for both players) asks as kind 4 does, so the recorded answers are handed out (same failure as v10.6.94).
 * v10.6.100 the main menu's REPLAY row (user 2026-11-13: "add another option in the main menu for opening replays" ->
 *  "Real 8th row"): mainrow.c: MainMenuTop's row list set up with 8 rows when the main menu sheet has the REPLAY
 *  label (sprites 80-82, menulabels.py + build-icons); row 7 drawn after the game's rows (detour 0x1403828B0), its
 *  mouse button turned on with the rest; choosing it (launch detour 0x1403836B0) makes menu::CpuFight directly as the
 *  main menu's child and opens replay.c's list there; closing the list sends CPU FIGHT back (to the main menu).
 * v10.6.101 (user 2026-11-13, tester: "First-Class Mage, Fern could only grab Stark" -> "improve their filter"):
 *  nameany.c: the game's own name filter takes a name part that lists several names, "A|B|C" = the name contains any
 *  of them (filter 2 and every other name-part use; "lacks" = lacks all). NEW detour wstr_contains 0x1402c8ba0 (the
 *  game's "name contains", used only by card_has_name and name_list_match); parts without '|' unchanged. Lets
 *  DZ-BT11/EX01 #2's six names sit in ONE select with name part 284 (they were three selects in a row).
 * v10.6.102 (user 2026-11-14, a FIGHTER LOG screenshot: "Can we make the rank history (and maybe replays) look something
 *  like this screen"): logscreen.c: MY HISTORY / HISTORY open the game's own Fighter Log screen (menu::ReplayRoom made
 *  as a child of the Ranking / rank info / RANK FIGHT screen, ctor mode LS_MAGIC) filled from the ranked history
 *  (fill 0x140202B80 detoured), with the RP change / date / confirmation on each row, the season and warnings left of
 *  the list and the chosen fight right of it (its vf31), Select = get the replay (its vf28: no deck popup), title
 *  RANK HISTORY / RANKING (mid hook 0x1401FFB76), another player's name on the left (mid hook 0x140201A18), the host
 *  screens' draw skipped while it covers them. Every Fighter Log: fan fighters 49-57 get their pictures (the two
 *  fighter count calls 0x14020139A / 0x140201625 -> mov eax, 56). ranked.c records both Fighters per fight (RkMatch
 *  my_fighter / opp_fighter, were padding).
 * v10.6.103 (user 2026-11-14: "make room setting a proper UI button instead of an overlay? maybe under disband"):
 *  roomset.c: Room Settings is a 4th item in the room's own side menu (host rooms, not D SKILL STANDARD): mid hooks
 *  0x14021F447 (4 rows, view 4 rows high), 0x14021C00C (its text), 0x140224156 (picked -> the settings window), byte
 *  0x14021C005 (the draw no longer skips item 3); the overlay button is gone, the change notice sits under the menu;
 *  sealed.c's room buttons back at their own place.
 * v10.6.104 (user 2026-11-14, a bell-and-heart charm picture: "new icon for the Sweet Link state"): mpbadge.c draws
 *  fight sheet sprite 667 (icons.json "unit_badges", build-icons) in Hollow's badge place on a unit in the SweetLink
 *  state (DZ-LBT02 SweetLinker cards with the SweetLink keyword whose owner's soul has a card with the same name).
 *  [Mental Pollution] (665) wins over it, Hollow over both. Display only.
 * v10.6.105 (user 2026-11-14: "Can we also make the replay screen something along the same lines (so that it's now a
 *  separate screen instead of an overlay on top of CPU FIGHT)"): logscreen.c: the replay list (F8 / REPLAYS on CPU
 *  FIGHT, the main menu's REPLAY row) is the game's own Fighter Log screen (ctor mode LR_MAGIC, a child of that CPU
 *  FIGHT, rows from replay.c's list with names / Fighters / nations from each recording's flat records), Select plays
 *  the recording through CPU FIGHT (replay.c rp_watch_file_req) and the list opens again after it; CPU FIGHT's draw
 *  (vtable slot over cpubutton.c's) is skipped while it covers it. Also in it (rank history session, numbered 10.6.103
 *  when built): after a replay from the rank history, leaving it ends RANK FIGHT (WORLD FIGHT rebuilds itself).
 * v10.6.106 (user 2026-11-14: "currently the room limit is 6 ... I still want to do it if it's possible"): bigrooms.c:
 *  rooms of up to 16 players / 8 tables. Every 6-slot structure of a room (network client + server member tables,
 *  the P2P auth set, the socket's peer table, the hub's per-peer queues, the room negotiator, the owner's table
 *  broadcast, the room screen's table arrays) has 16 slots: 167 byte patches generated by re/bigrooms_sites.py
 *  (bigrooms_sites.h), the member list and table broadcast are the engine's own messages, the room screen scrolls
 *  tables 4-8 into view. Capacity popup 2 3 4 5 6 8 12 16 (spectate.c); spectate / roomsound / roomset / sealed /
 *  netguard / ranked read members through rm_member(); LIVE FIGHTS lists 8 fights (RP_LIVE_ROWS).
 * v10.6.107 (user 2026-11-14: "accessing the replay from the menu goes to the cpu fight screen and freezes for a bit
 *  before going to the new screen"): replay.c keeps what the list needs from each recording (RpSum, by name + size +
 *  last write; rp_list_files / rp_entry_from) and reads the newest 400 in a background thread at start
 *  (rp_prefetch_start from logscreen.c): opening the list = a folder listing. logscreen.c lr_cpu_hidden: the main
 *  menu row's CPU FIGHT is never drawn (it only carries the list), any CPU FIGHT not while a replay is being started
 *  or after it until the list is back; replay.c's overlay REPLAYS button not then either.
 * v10.6.109 (user 2026-11-14, replay list screenshot: the reasons "don't quite fit in the row"): logscreen.c rows say
 *  only "Outdated results may differ" (yellow) / "Unplayable" (red), the reason stays on the right; the right
 *  column's file name is cut to fit. replay.c sorts the list by when each fight was recorded (header start / the
 *  name's date / last write), so downloaded shared_*_Ranked.vgr no longer sit above everything.
 * v10.6.110 (user 2026-11-14: "it still crashes btw after watching other people's history replay and exiting": WORLD
 *  FIGHT's draw had stale menu art too): logscreen.c replaces MenuResMgr vf20 0x1401CE2E0 (release the menu art) and
 *  vf12 0x14035C640 (load it) with the same work in C, skipped when CPU FIGHT's state 10 / 11 call them during the rank
 *  history's replay trip: the art is never freed (RANK FIGHT's own fights do not free it either), so the screens under
 *  it stay valid and leaving the history fades back to the host. The RANK FIGHT ending stays as the fallback.
 * v10.6.111 (user 2026-11-14: "i made a room with 16 and it immediately crashed"): bigrooms.c also replaces
 *  0x140040250 (`mov [rcx+0x30], edx`, the P2P auth set's connection handle): +0x30 is player 7's pointer in the
 *  16-slot set, so the host's first check of slot 6 (net_client_update -> 0x140040140 -> 0x140040420) read the handle
 *  as a player and crashed in CSteamID::IsValid 0x14003b640 (WER offset 0x3b640).
 * v10.6.112 (user 2026-11-14: "Now I'm stuck at the connecting screen even if i just create a room for 4 members"):
 *  bigrooms_sites.py +4 sites: the host's "every link is up" check 0x14003e6d0 (RoomTask's connect state waits for it)
 *  and the kick 0x14003e750 still used the old connection table (two leaf functions without .pdata that the first
 *  scans skipped; found by a linear sweep), and hub_pump's two loops over the socket's peer entries (0x1402b6328 /
 *  0x1402b6462) were left at 6.
 * v10.6.113 (user 2026-11-14: "the game did crash when i tried to join table 7"): after sitting down at table t the
 *  room's state 8 (0x140224237) plays cell t of its side menu's 2-cell panel rf+0x4d58 (an original slip: table 3 of a
 *  6-room already read past it). bigrooms.c replaces the cell-play helper 0x14004bd80 (17 callers) with the same
 *  work plus a bounds check. (WER offset 0x3c7491 = an AnimControl call on the garbage cell.)
 * v10.6.141 (user 2026-11-16, first 6-player room: "if there are 2 tables playing players can't join a 3rd table
 *  sometimes ... the table doesn't respond until several tries", tables flipping between old and new states, LIVE
 *  FIGHTS rows stuck on "starting..."): bigrooms.c member list = up to the highest connected slot (not all 16: 4.6 KB
 *  unreliable), sent reliably whenever it changes (at most every 500 ms), unchanged copies every 2 s instead of ~3.6 a
 *  second (user: "the game going a LOT SLOWER when there are more than 4 people", the host relays every fight's
 *  messages), client clears the slots past it; logs
 *  `rooms: slot N is here / left`, `rooms: host: connected slots ...`, `rooms: no member list from the host for 3 s`.
 * Every custom code path runs under __try (GUARDED): a fault is logged and the game's own code runs.

 * v10.6.114 (user 2026-11-14: "Start working on adding DZ-BT12 cards ... do any engine updates needed to make cards exact"):
 *  DZ-BT12 Chasm of Lost Souls engine pass, workers E1-E5 (dzbt12_e1..e5.c, cards/dz_bt12/_data/ENGINE_BRIEF.md): E1 actions
 *  640 / 641 put as gauge (Arma gauge / this card's gauge, the game's FightActPutGauge), event 700, filter 190, zone low 0xE8;
 *  E2 action 650 (called-over unit into soul: retire replacement entry 1 + Face-Off act mid hooks), 651 (this ride carries the
 *  trigger effects: ride act state 4 mid hooks), history 314 (VC from drop); E3 filters 198-200, condition 1320 (revealed grades);
 *  E4 actions 670-672 (next remove -1, original ACT CB -1, no bind of a name from the drop; NEW detour FightActBind update
 *  0x1400e44e0), condition 1330, number 227 (Fuamnach counted as two); E5 filter 206, condition 1340 (opponent's turn),
 *  action 680 (CONT power +N). Lead: prprint rows 18321 <- D-PR/903 and 18325 <- D-PR/1239 (Re01 / Re05 printings of
 *  hard-coded cards), shop row 69 DZ-BT12 (EXTRA_SHOP_MAX 19).
 * v10.6.115 (user 2026-11-14: "Players cannot call momokke token in sealed draft mode due to the card not existing in other
 *  nations token pool"): sealed.c tokens = per deck list, each token once: row 0 + every token a deck card names in its
 *  ability rows (Momokke D-BT05/T01 x10) + its nations' rows (unnamed tokens such as Plant first) while deck + tokens <= 184
 *  (fighter zone lists / "all cards" query lists hold 184). Detours fight_token_rows 0x140137900 + fight_table_row
 *  0x140154250 (answers the list to the row read at return 0x1401379E3); the old mid hook on the deck nation getter
 *  0x1401BA480 (whole rows within 113 tokens: Stoicheia's 59-token row never fit, Dragon Empire's often not) is gone.
 *  Extreme / mixed decks use the same list.
 * v10.6.116 (user 2026-11-14, tester replay 20261114-224418_CPU.vgr: DZ-BT12/005 Alcasal "you may put the unit on that (RC)
 *  into soul instead of drop" never went off): dzbt12_e2.c action 650's question (think request kind 0xF from the Face-Off
 *  act) only reached the yes/no window for D-LBT01/118 itself (card id test 0x140141991); any other card answered 0x1E =
 *  "no" with no window. New mid hooks 0x140141987 (kind-0xF handler state 0: our question -> state 8 yes/no window) and
 *  0x140129a22 (UI 0x1a builder: the window text 'Put "<unit>" into your soul?').
 * v10.6.117 (user 2026-11-14, tester replay 20261114-232041_CPU.vgr + .vgx: DZ-BT12/026 Venesgalza #2 "when this card is put
 *  in the gauge zone by [Arma Arms]" never resolved although #1 [Arma Arms] did, decisions 114 / 187): DIAGNOSTICS only in
 *  dzbt12_e1.c: the game's 445 seen while an action 640 put is pending (record position / previous / gauge flag / note) and
 *  the event 700 check for the card itself (positions, versions, subject_this_card) go to vgdd2_engine.log.
 * v10.6.118 (the user watched that replay on v10.6.117: "action 640" ran, no 445 for the card): the game's put-gauge finish
 *  0x1400ecf60 does not refresh the record of a card that LEFT THE FIELD (0x14016b570 skips it: version + position changed
 *  and 0x14011a190 = previous on VC/RC/GC, now off), so its 445 (is_rc_position(record +0x12)) never fired for the Arma
 *  gauge and the record was not at position 35 either. Event 700 is now fired by a NEW detour of put_gauge_finish (after the
 *  game's finish of the act action 640 made, act noted with the card) with a fresh record of the card (rec_init, as DZ-BT11
 *  E2's 550); the 445 piggyback (markers.c firecore_hook line) is gone. The 700 dispatch diagnostic line stays.
 * v10.6.119 (user 2026-11-14, tester replay 20261114-165807_CPU.vgr: Armed Arms "StrongLeft" DZ-BT12/051 attached to the
 *  vanguard paid its CB1 and the choice came back empty, decision 142): grantchoice.c: the choice-row lookup of
 *  FightTableAbility vf37 (0x1400b08a3) retries with the ability row's own card id when the card it was given has no
 *  row, and vf37 is wrapped (vtable slot 0x140802758) to log every choice it builds (card, row card, unit using it,
 *  request flag, options before/after).
 * v10.6.120 (user 2026-11-15: Threatening Brawler, Kohmei DZ-BT12/023 "cannot fetch the mate when legioned and can only
 *  fetch the leader (... when legioned your vanguard is considered as having 2 names, so anything asking for the vanguard
 *  name gets 2 name options)"): legionname.c: mid hooks 0x1400b64ea / 0x1400b66d4 in zone_low_qualifiers add the attached
 *  D-Legion mate's names to the game's zone lows 0x2E (same name as your vanguard, OR) and 0x46 (different name, AND)
 *  with the game's own arguments; no D-Legion = unchanged. Every select / condition / target / cost on 0x2E / 0x46.
 * v10.6.121 (Tristen, 2026-11-14, his v10.6.120; merged as v10.6.121 2026-11-15 because main's v10.6.120 is legionname.c): skins.c, fighter outfits (the fan project's v10.6.151-160). A fighter can have more
 *  outfits: path_hash 0x1403b03b0 is hooked and a file of that fighter is read from skins/<outfit>/<path> while the
 *  outfit is on (rows: vgdd2_skins.tsv next to the exe; choices: vgdd2_skins.txt). F7 / R1 (next) and L1 (back) switch
 *  the highlighted fighter on Fighter's Note > NAVIGATOR CHANGE and the deck's CHANGE ACCESSORIES > Fighter (both
 *  menus' update / draw vtable slots wrapped; the draw shows the outfit's own character). The fan layout hooks lay a
 *  fighter out as its outfit's character (fan_char_drawn), the fight voice hook plays the outfit's Legion / Soul Charge /
 *  2nd and 3rd drive check lines, and an outfit-only character is off the deck Fighter list. No list = no change.
 * v10.6.122 (PR #7 by Tristen: vintage BT15 Infinite Rebirth; his v10.6.114, merged 2026-11-15 as v10.6.122 because main's
 *  v10.6.114-121 were taken; the labels v10.6.76-145 inside lord.c, nounlock.c, winaction.c, facedown.c, redirect.c, diffnames.c and his
 *  hunks of markers.c / dzbt11_e5.c / otherev.c are the fan project's own numbers):
 *  shop row 70 BT15 (tab 9; row 69 is DZ-BT12), EXTRA_SHOP_MAX 21 (D-PR-2025 / CUSTOM move to 71 / 72); nounlock.c action 900 (Omega Glendios #1: your opponent's locked cards are not unlocked at their
 *  end phase), winaction.c action 901 (Omega Glendios #0: you win the game), facedown.c action 902 (Cold Death Dragon:
 *  put on RC, not called = no placement events; markers.c rcplaced hook), redirect.c action 903 (Rubidium: the attacked
 *  unit becomes the chosen Я rear-guard), diffnames.c condition 1064 (different card names), lord.c (Lord honours
 *  "is also a <<clan>>": Glendios' Я rear-guards may attack), zone low 0xE3 (dzbt11_e5.c: total grade with a fixed X,
 *  Venus Luquier), otherev.c fires 906 after 395 (Upright Lion; OE_FIRE_906 / OE_FIRE_910 split in review, 910 stays off),
 *  markers.c look-zone remap (an RC placement from ePosition_Look 20 counts as from the deck; the PR keyed it on 21 =
 *  ePosition_TokenZone, which made every token call "placed from your deck": fixed in review; looked-at cards stay in the
 *  deck, so the game already fires 210 for them, BT15/054 Zorron included).
 * v10.6.123 (user 2026-11-15: "can we add an animation when glendios activates its AUTO win to show that same animation that
 *  plays when you attack with vanguard when the opponent is at 5 damage and no guards?"): winaction.c action 901 (Omega
 *  Glendios #0) first plays the hit of an unguarded vanguard attack, the card running the ability on the opponent's
 *  vanguard, then wins. The lethal hit is the ordinary hit (FightBtlDamageStep state 5 0x1400d1ba0: anim_queue kind 0
 *  FightAnimActAttackNoGuard, attack type = master +0x58) plus the fighter's finishing cut-in (0x1400fcd00 -> line lookup
 *  0x1401135a0: deck cover card attacking, defender's damage == limit - 1, test 0x140113709). The dispatcher gets a wait act
 *  of our own back (fight::FightActBehavior via behavior_ctor 0x1400c6a00 under the ability's node, a copy of its vtable
 *  with slot 38 = wa_act_update), so FightActAbilityActivate state 7 holds the ability until it ends: it waits for the anim
 *  manager to settle, queues the request state 5 builds (kind 0), waits until anim_busy is 0 (at most 10 s of steps), then
 *  writes the win as before and ends itself. While it runs the cut-in's limit call 0x140113710 (near stub ->
 *  wa_cutin_limit) passes the damage test for the opponent. Turbo frames, a failed layout check, no anim manager / vanguard
 *  or a fault = the win at once (v10.6.122). Per-fight state in engine_fight_reset.
 * v10.6.133 (Tristen, 2026-11-15, GitHub PR 10, sent as v10.6.128 and renumbered on merge 2026-11-16: 128-132 were
 *  taken on the dev PC; the fan project's v10.6.58 / v10.6.148): fan fighters past 57, for the page sets of
 *  fanpages.py (EX fighters 63-99 / 110-151, Misaki Tokura 57, Reverse Kai 61). Numbers 47-99 and 110-199 (FAN_LAST;
 *  100-109 are story characters), FAN_MAX 160, fighters past 57 get no slot in the 58-entry menu voice table, a fighter
 *  this game lacks is drawn as character 1 (a save shared with a bigger game crashed Fighter's Note). navlimit.c: the
 *  navigator lists hold 256 entries (the game's 58 crash past that); voicegroups.c: sound groups 116-127 are loaded at
 *  start like the game's always-loaded ones (fanchars.py puts fighters' voices there when 115 / 105 / ... are full);
 *  navpic.c draws pictures up to FAN_LAST.
 * v10.6.138 (user 2026-11-16: Knight of Sustenance, Aiden DZ-BT12/013 "the CB-reducing effect does not work for Soul
 *  Rinsing Spring of Dragons"): ordercut.c, the game cut a CB with status 226 (action 402) only for SET orders; both
 *  gates (0x1402dda80, 0x140322cda) now take any order.
 * v10.6.139 (user 2026-11-16, a tester's Ranked DRAW +0 RP: "if it's due to someone disconnected, the one who
 *  disconnected should get a loss and the other should get a win"): netguard.c ng_fight_verdict writes the hub's error
 *  kind (+0x48C: 1 = this PC had the trouble) while the fight is undecided and the opponent's link is down, from Steam
 *  logged off / a Local_* link end within 90 s; game resends 46 (~69 s); onlinefps.c FightActSync waits 90 s (was 40 s,
 *  under the 60 s link timeout: a drop at a sync point became a draw).
 * v10.6.140 (Ranked history rows almost never had the opponent's SteamID: opp 0 on the host's side, an anonymous game
 *  server id 0x0140... on the joiner's, match ids differed, "OPPONENT NOT RECORDED (an older version)"): ranked.c takes
 *  the opponent from the game's own player info swap (menu::RankFight +0x6F8, the entry the FIGHTER LOG files), else
 *  room slots / game link with individual SteamIDs only (rk_sid_ok); match id without SteamIDs (same on both sides);
 *  an opponent's row without an id still confirms; game server ids count as "not recorded"; logscreen.c wording.
 * v10.6.142 (user 2026-11-17: Solitary Knight, Gancelot DZ-BT12/012's "when discarded" ability resolved when riding from
 *  Royal Paladin G0 to Tranquilia... the other way round: it did NOT, and it DID from Tranquilia to Blaster Blade):
 *  lookback.c, condition 1350 as step 0's first condition of an AUTO = the other step-0 conditions (a CONT grant's
 *  "this card gets") are checked when the AUTO triggers (tloop_hook) and not again when it resolves (vf29 slot).
 * v10.6.143 (user 2026-11-17: Magic That Removes Rust From Bronze Statues DZ-BT11/EX29 "must be able to be used for
 *  unlocking"): lockpick.c, zone low 0xED = the query's locked-card flag 2 (locked cards allowed, not required) + a 2-byte
 *  patch in query_flag_checks 0x14011e287 (the "must be locked" test only for flag 1).
 * v10.6.144 (user 2026-11-17: Liberator, Monarch Sanctuary Alfred BT15/003's ACT put the locked cards on top of the deck,
 *  the lock rings stayed on the circles and no looked-at Liberator could be called): lockleave.c, zone_insert 0x1401323c0
 *  detoured: a card with the lock bit (card +0x5C 0x400) put anywhere but a rear-guard circle loses it and its lock ring
 *  (the game cleared it only in FightActUnlock / FightActAppendReturn; a locked card has no name).
 * v10.6.146 (user 2026-11-17: Judgment Blades Equip, Ars Vairina DZ-BT11/001 imprisoned -> its originalDress went to
 *  the opponent's Prison with it): dzbt11_e4.c hooks A/B, status 514 also redirects the originalDress loop when the
 *  outer goes to a zone of the OTHER player (FightActImprison appends to {opponent, 24}): the loop's fighter [rbp+0x77]
 *  is swapped to the outer's player's for the loop, so they go to that player's drop.
 * v10.6.147 (Tristen, 2026-11-16, his v10.6.141; merged as v10.6.147 2026-11-17 because main's v10.6.141-146 were taken): collabnat.c, collab nations on the new-deck page (the fan project's
 *  v10.6.165-182). The 4 flag / emblem helpers are replaced (their 16-entry tables had no bounds check), nations 7-10 /
 *  16-21 get flags + emblems from the icon sheet's sprites 199-238 when the sheet has them, the page lists an extra
 *  nation once it has text rows AND showcase cards (none yet: the retail six stay), win statistics skip 7-10 / 16+.
 * v10.6.148 (Tristen, 2026-11-16, his v10.6.142; merged as v10.6.148 2026-11-17 after PR #12's v10.6.147): fan fighters' voices. skins.c: fight line 141 = "First check!" on
 *  the 1st drive check of an attacker that drives 2+ (a "v" row names it; a single drive keeps "Drive check!"). The fight
 *  voice base getter 0x14016c050 reads slot 1 (character 1's base) for 58+ (cmovb at 0x14016c12a), so the game's card
 *  voice rows (fight_cardlink unit ride lines, fanchars ace_lines) and the premium ride / ability link cut-in voices of
 *  fighters 58+ played nothing: slot 1 of the call's own table gets the fighter's key.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdarg.h>
#include <objbase.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stddef.h>
#include <intrin.h>
#include <share.h>

#define ENGINE_VERSION "10.6.200"
/* Ours v10.6.200 (2026-11-19, user bug report "when u stride in legion u need to pick the heart and at the end of the turn it
 * returns to legion"): gunits.c Stride onto a vanguard in Legion: leader AND mate become hearts (CR 10.27.4), the G unit takes
 * the name and power of one of them (10.27.5.1; picked by rule: the higher original power, a tie = the leader, no prompt yet),
 * a heart mate is no "vanguard" (dl_active_mate), at end of turn both are a Legion vanguard again with no 483 / 908. */
/* Ours v10.6.199: tleap.c (action 914 / filter 905, G-FC01/008), condition 1076 (heart name in damage, moved from gc1.c into
 * gc1_live.c, G-FC01/009) and gbt01.c event 913 (your RG to your deck by your card, G-BT03/016) leave DD2_G_TEST for
 * G-LD01 / G-FC01 / G-BT03 (user 2026-11-19, Tester Pack 1.8.14). The rest of the G test pieces stay test-only. */
/* Ours v10.6.198: gpower.c (event 912) and gc1_live.c (filters 906 / 909, action 917) leave DD2_G_TEST: installed with
 * G-EB01 / G-TD04 / G-BT02 / G-TD05 (user 2026-11-17). The rest of the G test pieces stay test-only. Shop rows 80 G-BT02 /
 * 81 G-EB01 replace the parked Buddyfight packs' rows DZ-TB01 / DZ-TB03 (same tiles), EXTRA_SHOP_MAX 26. */
/* Ours v10.6.197: the damage step's other "this unit's attack hits a vanguard" events for the Legion mate too: 14
 * (fire_event, return 0x1400d14d1), 209 (fire_event_source, 0x1400d1516), 29 ({i:23} state, 0x1400d1694); found by
 * vgsim.mate_audit (EB02/002 Top Idol, Riviere as PR/0143's mate). */
/* Ours v10.6.196: the Legion mate's "this unit's attack hits" (24, list site 0x1400d175d) and "... hits a rear-guard" (268, 0x1400d1655)
 * fire again for the mate (The End as The X's mate: hit -> CB2 stand; user 2026-11-17). */
/* Ours v10.6.195: collabnat.c: Buddyfight (nation 19) showcase {0} = not listed: mods/dz_tb_buddyfight parked (user 2026-11-17). */
/* Ours v10.6.194: fight_tables.c: the fight reads the preset's choice table + labels (fight_ability_select_mod.tbb / .mbb in
 *                runtime/tokens/assets.lpkg, marker runtime/choice_tables.txt): mod "choose one" buttons on the ModLoader install. */
/* Ours v10.6.193: buddyfight.c logs what the editor's ride-deck-of-five check sees when it still says "too many". */
/* Ours v10.6.192: buddyfight.c: the deck EDITOR also accepts a ride deck of five with a <Flag> (deckedit_problem_code via
 *                sealed.c's detour); 10.6.186 only covered the saved-deck checker. */
/* Ours v10.6.191: buddyfight.c logs what the ride-deck-of-five check sees when the game still says "too many". */
/* Ours v10.6.190: diagnostics only: grantchoice.c logs the choice table's row count per language slot + a mod label's text
 *                at a mod card's lookup miss; buddyfight.c logs event 70 reaching the Final Phase cards' trigger loop. */
/* Ours v10.6.189: donor DZ-BT12.1.4 merged (their v10.6.141-146: bigrooms.c member list, lockpick.c zone low 0xED,
 *                lookback.c condition 1350, lockleave.c, grantchoice.c 4 labels + condition 1126, dzbt11_e4.c
 *                imprisoned originalDress, replay.c 3 picks; their 147 / 148 = our collabnat.c / skins.c PR 12 / 13). */
/* Ours v10.6.186: buddyfight.c: a ride deck of exactly five cards with a <Flag> (Flag, G1-G3, Buddy Monster) passes the deck
 *                check (deckcheck_error 0x140051ca0 error 3 "too many" skipped). */
/* Ours v10.6.185: grantchoice.c diagnostics: a choice request logs vf37's pool gate (0x1400ac060) and a mod card's choice-row
 *                lookup miss (Buddyfight choices showed no buttons: DZ-TB01/025, 084). Log only.
 *                buddyfight.c: a Buddyfighter's <Flag> badge shows its Gauge Zone crest's gauge count (no 10 cap). */
/* Ours v10.6.184: buddyfight.c: the crest gauge view hook moved to 0x140353d09 (every frame; 10.6.183's site only ran
 *                after an animation step, so no circle ever showed), count capped at 10. */
/* Ours v10.6.183: buddyfight.c: a Buddyfighter's Gauge Zone crest shows its gauge count in the crest's energy circles
 *                (display only; since 10.6.181 the gauges link to the crest and no unit badge counted them). */
/* Ours v10.6.182: collabnat.c lists collab nations 7-10 + 16-21 (Super numbering) with their flag / emblem sprites
 *                203-238; all but Buddyfight have showcase {0} = never on the page until they have cards. */
/* Ours v10.6.181: buddyfight.c action 935 "put N (0 = all) of the target card's Buddy Soul into drop" (DZ-TB03/057, 042):
 *                its kind-6 gauges are unlinked, the gauge rule drops them (as [Soulguard]). */
/* Ours v10.6.180: buddyfight.c action 933 "until end of turn, the next order you play costs N gauge(s) less"
 *                (DZ-TB01/099 Zagan): a record per player, applied in costsetup_hook to the first gauge entry of a
 *                play row (ability kind 4), used up when execute_cost_part pays it. Id set 31 "discard a card from
 *                hand to stay" (013 / 030): the Soulguard refusal in the opponent's turn + event 934 to a hidden AUTO. */
/* Ours v10.6.179: donor DZ-BT12.1.3 merged (their v10.6.129-140: saveslots.c save slots, study.c study runs,
 *                ordercut.c action 402 CB cut for every order (Aiden), netguard.c / onlinefps.c Ranked disconnect =
 *                loss for the one who dropped, ranked.c opponent SteamIDs, mpbadge.c + collab_lb.c Love and Berry
 *                H/D/F badges = fight sheet sprites 668-674). Our paralyze.c sparks removed (they took 668-676). */
/* Ours v10.6.173: donor DZ-BT12.1.1 merged (their v10.6.120 legionname.c D-Legion mate names for zone lows 0x2E / 0x46,
 *                v10.6.122 markers.c LOOK_ZONE_POS 20 (21 = ePosition_TokenZone: every token called to RC was "placed from
 *                your deck"), v10.6.123 winaction.c finishing-attack animation before the 901 win, v10.6.124 / 126
 *                scenario.c (F6 on CPU FIGHT, vgdd2_scenario.ini), v10.6.125 / 127 effcolor.c Omega Glendios crimson). */
/* Ours v10.6.178: buddyfight.c: every Buddyfight kind-2 gauge stays at the check-timing gauge rule (gauges put by orders /
 *  discarded cards / soul cards were dropped: 13 printed lines did nothing; audit 2026-11-15). */
/* Ours v10.6.177: abilitypool.c: a fight has ONE pool of 512 ability slots for both players; a Buddyfight deck filled it
 *  and its Gauge Zone (the last token) got no ability. Empty mod rows (text-only placeholders) now make no ability; a full
 *  pool is logged. */
/* Ours v10.6.176: buddyfight.c diagnostic log for the ride event 246 (ride deck / crest zone contents, trigger matches).
 */
/* Ours v10.6.175: shop packs DZ-TB01 / DZ-TB03 (mod dz_tb_buddyfight, as in the DD2 Super mod): g_extra_shop rows 80 / 81,
 *  300 VP, Buy Pack tab 6 (DZ-SS). */
/* Ours v10.6.174: buddyfight.c [Soulguard] also against the opponent's bind / deck / hand / drop / damage moves:
 *                move_allowed 0x140114c70 (the start check of those leave acts) detoured. */
/* Ours v10.6.172: buddyfight.c [Soulguard]: retire_allowed 0x140115110 (+ retreat_start 0x1403390b0 for the act) refuses a
 *                Soulguard unit's retire (not for a cost) and unlinks one of its Buddy Soul (kind-6) gauges. */
/* Ours v10.6.171: buddyfight.c filter 920 (a Buddy Monster, bf_buddy_ids.h from import_super.py; rows put it into the
 *                order zone and call it from there). */
/* Ours v10.6.170: buddyfight.c events 920 / 921 (the unit armed with this card attacks / end of that battle), raised
 *                after events 3 (attack declaration) / 11 and dispatched to the Arms linked to the attacker; action 922 Link
 *                Attack (power + the cards paid for this cost, dzbt10_e3.c now keeps them) + event 923 to those cards. */
/* Ours v10.6.169: buddyfight.c (mod dz_tb_buddyfight, nation 19): a deck whose own nation token row has a ride-deck crest
 *                (row 19: Gauge Zone) gets no Energy Generator (sealed.c token-row answer); the check-timing gauge rule
 *                sub_1400d5df0 keeps a kind-2 gauge linked to a crest-zone card (mid hook 0x1400d5ef7). */
/* Ours v10.6.168: G-BT01 Generation Stride installed (mod vintage_g_bt01, user 2026-11-14): shop row 79 "G-BT01" (vintage tab
 *                9, 200 VP) and its name parts 416-419 (Altmile, Susanoo, Dragonic Blademaster, Victor) in name_part_mod_jp.h. */
/* Ours v10.6.167: collabnat.c the table getters 0x140280150 / 0x1402800b0 are replaced: an extra nation's showcase block
 *                (nationselect_cardlist, read where the loader's file overrides are not seen: 10.6.166 log 'showcase rows 0')
 *                comes from the engine when the real table has none at its page entry. */
/* Ours v10.6.166: collabnat.c the nation page builds its entry list at the item-count instruction 0x14037777f (after the
 *                page's load check, like the Super mod's 0x140377762), not at the init's entry: 10.6.165 checked the rows
 *                before the tables were loaded, so Buddyfight never showed. Each extra nation's checks are logged. */
/* Ours v10.6.165: collabnat.c collab nations: the nation flag / emblem helpers safe for nations 16+ (Buddyfight 19 from the
 *                mod's icon sheet, only when it has the sprites), the new-deck nation page lists an extra nation whose rows exist
 *                (mods/dz_tb_buddyfight: entry 7 = Buddyfight), win statistics count nations 0-6 / 11-15 only. */
/* Ours v10.6.164: donor DZ-BT12.0.1 merged (their v10.6.116 Alcasal soul question, v10.6.117-118 Venesgalza event 700 from
 *                a put-gauge-finish detour in dzbt12_e1.c, v10.6.119 grantchoice.c StrongLeft attached choice). */
/* Ours v10.6.163: a fighter number this game does not have (a save or deck from a game with more fighters, the ZERO fighters
 *                parked 2026-11-14) draws character 1, not a missing ui/adv/chf file (that crashed Fighter's Note). */
/* Ours v10.6.161: donor DZ-BT12.0.0 merged (their v10.6.114 DZ-BT12 exact pass dzbt12_e1..e5.c, v10.6.115
 *                sealed.c token lists per sealed deck). Shop rows stay ours: DZ-BT12 is our tile 61 (their row 69). */
/* Ours v10.6.160: skins.c Kai 49 / Aichi 48 outfits (Reverse Kai 61, Link Joker Aichi 152): the fan cut-in scale / offset hooks
 *                take the outfit character's layout line while the outfit is on (sk_dressed). SK_MAX_ROWS 2048 -> 4096. New fight
 *                voice moments for fan fighters (skins.tsv "v" rows say who has the line): Legion (file 136), Soul Charge (138),
 *                2nd / 3rd drive check (139 / 140) in place of the game's drive check line. */
/* Ours v10.6.159: donor DZ-LBT02.3.2 merged (their v10.6.102-113: logscreen.c Fighter Log screens for ranked history
 *                and the replay list, roomset.c side-menu item, mpbadge.c SweetLink badge = fight sheet sprite 667,
 *                replay.c VIEW + list cache, bigrooms.c rooms of 16). Our paralyze.c sparks moved to sprites 668-676. */
/* Ours v10.6.158: geb01.c (G-EB01, vgsim test set): action 913 = the targets' power minus the original power of the first card
 *                chosen in select 0 (G-EB01/004 Omega #1), dispatched as the game's action 1; G-EB01/025 Dailion in bt17.c's
 *                LB4 enabler list. */
/* Ours v10.6.158: tleap.c Time Leap (G-TD06 / G-BT05 Gear Chronicle, vgsim test sets, NOT installed; compiled only with
 *                /DDD2_G_TEST = $env:CL for the test build): action 914 = remember the
 *                cards chosen in select 0 as time-leaped, filter 905 = a remembered time-leaped card (the end-of-turn call back). */
/* Ours v10.6.157: skins.c F7 no longer needs deckfilter's window handle (NULL until the deck list was drawn once: F7 was dead
 *                on NAVIGATOR CHANGE before that), and the deck Fighter list is entry 7 whatever its kind number (kind 6 on a
 *                screen with +0x4380 == 2: nobody was found there). The log names every outfit button press. Deck Fighter list:
 *                outfit-only characters (skins.tsv "a") are off it, the "l" characters (friends' fighters) come last. */
/* Ours v10.6.156: skins.c the outfit switch moved to menu::FightersNoteMenu (NAVIGATOR CHANGE; 153-155 hooked FightersNoteAvatar,
 *                which the game never makes): F7 / L1 / R1, faces drawn from the outfit's character. */
/* Ours v10.6.155: skins.c the navigator grid is browsed in state 2 (its switch is on state - 1): F7 / L1 / R1 now fire. */
/* Ours v10.6.154: skins.c navigator list: F7 / L1 / R1 (as the CPU version switch) pick the highlighted fighter's outfit, and
 *                its faces and big picture show it at once (draw slot 31 sees the outfit's character, e.g. 66 -> 116). */
/* Ours v10.6.153: skins.c F6 on the navigator list (Fighter's Note > Avatar, vtable slot 28 wrapped) flips the highlighted
 *                fighter's outfit, saves modloader/skins.txt and plays the decide sound. */
/* Ours v10.6.152: gbt01.c filter 903 (current power <= the first card chosen in select 0) and event 911 (your opponent's
 *                rear-guard is put on the bottom of their deck by your OTHER card): G-BT01 (vintage_g_bt01, a vgsim test set,
 *                NOT installed; inert without its cards). */
/* Ours v10.6.151: skins.c (user 2026-11-13): fighter outfits. path_hash 0x1403b03b0 hooked: a skinned fighter's file reads
 *                skins/<outfit>/<path> when modloader/skins.txt picks that outfit (rows: runtime/skins.tsv, build_skins.py). */
/* Ours v10.6.150: gunits.c (G-TD, user 2026-11-13): a 5th copy of a vintage G unit beeps instead of the ride deck popup
 *                (0x140277770 replaced, return-address rule); vintage recipes keep their G units in the deck record
 *                (0x1402879a0 wrapped: bought G-TD decks and CPU vintage decks). Also carries, for the vgsim-only test set
 *                vintage_g_bt01 (NOT installed): bt17.c LB4 enablers 20159 / 20188, name parts 416-419 + not-part Victoria. */
/* Ours v10.6.149: extraturn.c action 910 "you get an additional turn" (G-TD01/001 Mystery-flare): calls retail Liael=Odium's
 *                turn-queue push 0x140090f50, the turn change 0x1400d9fe0 pops it. */
/* Ours v10.6.148: fan characters 110-199 too (100-109 are story characters), FAN_MAX 160; navigator lists 256 rows with
 *                 never-full guards (navlimit.c); voicegroups.c loads extra always-loaded voice groups 116-127 (6 fighters each). */
/* Ours v10.6.147: donor DZ-LBT02.3.1 merged (their v10.6.97 roomset.c ROOM SETTINGS, v10.6.98 collab_mk.c condition
 *                 1213 = a Mushiking order resolves once, v10.6.99 story replays, v10.6.100 mainrow.c main menu REPLAY
 *                 row, v10.6.101 nameany.c name parts "A|B|C" for Fern). replay.c still records kind 8 autoplay fights. */
/* Ours v10.6.146: fan characters up to 99 (Vanguard EX / ZERO fighters, mod ex_fighters): FAN_LAST 99, FAN_MAX 64, navigator
 *                 lists 100 (navlimit.c, ids and flags cleared together), navpic.c log flags per character. */
/* Ours v10.6.145: donor DZ-LBT02.3.0 merged (their v10.6.95 review of our BT14 / EB06 / EB09 + v10.6.96 collab_mk.c /
 *                 collab_qq.c / collab_lb.c: Mushiking, Quintuplets, Love and Berry). Our zone low 0xFD (Venus Luquier,
 *                 dzbt11_e5.c) moved to 0xE3: 0xFD is collab_mk.c's. otherev.c keeps firing 906 / 910 (our BT15 / FC02 rows). */
/* Ours v10.6.144: vintrules.c + optrows.c row 26: Options > FIGHT Vintage Rules OLD / NEW (guard grade, trigger clan, janken). */
/* Ours v10.6.143: approxfix.c zone low 0xE2 = the same name as one of your units (G-TD03/004 Full Bloom Dragon). */
/* Ours v10.6.142: approxfix.c turn slots remember every marking card (1069 for two copies); BT13/048 Gadriel off action 65. */
/* Ours v10.6.141: donor DZ-LBT02.2.1 merged (their v10.6.83-94: optrows.c Menu / Deck Editor / Shop music rows, dd1supply.c Dear Days 1 sleeves + playmat,
 *                 aibridge.c / luaheap.c fan CPU AI bridge, selfplay.c, fastfwd.c, fightlog.c, replay.c EASY-deck replays, trigger markers 0x103 / 0x104).
 *                 Their markers 0x103 / 0x104 are theirs now: ours moved to 0x110 (BT17 column, bt17.c) / 0x111 (front-row retire, approxfix.c).
 *                 Our autoplay.c and their selfplay.c both hook replay.c (ap_* and sf_*): both kept. */
#define EXE_TIMESTAMP 0x6A052B59u

static uint8_t *g_base;
static HMODULE g_real;
static FILE *g_log;

static void elog(const char *fmt, ...)
{
    va_list ap;
    if (!g_log) return;
    va_start(ap, fmt);
    vfprintf(g_log, fmt, ap);
    va_end(ap);
    fputc('\n', g_log);
    fflush(g_log);
}

#define RVA(x) (g_base + ((x) - 0x140000000ull))

/* ---- forwarding to the real dinput8.dll --------------------------------------------------- */

static FARPROC real_proc(const char *name)
{
    if (!g_real) {
        char path[MAX_PATH];
        UINT n = GetSystemDirectoryA(path, MAX_PATH);
        if (n == 0 || n > MAX_PATH - 16) return NULL;
        strcat_s(path, MAX_PATH, "\\dinput8.dll");
        g_real = LoadLibraryA(path);
        if (!g_real) return NULL;
    }
    return GetProcAddress(g_real, name);
}

typedef HRESULT(WINAPI *DI8Create)(HINSTANCE, DWORD, REFIID, LPVOID *, LPUNKNOWN);
HRESULT WINAPI Proxy_DirectInput8Create(HINSTANCE h, DWORD v, REFIID r, LPVOID *o, LPUNKNOWN u)
{
    DI8Create f = (DI8Create)real_proc("DirectInput8Create");
    return f ? f(h, v, r, o, u) : E_FAIL;
}
typedef HRESULT(WINAPI *Fn0)(void);
HRESULT WINAPI Proxy_DllCanUnloadNow(void) { Fn0 f = (Fn0)real_proc("DllCanUnloadNow"); return f ? f() : S_FALSE; }
HRESULT WINAPI Proxy_DllRegisterServer(void) { Fn0 f = (Fn0)real_proc("DllRegisterServer"); return f ? f() : E_FAIL; }
HRESULT WINAPI Proxy_DllUnregisterServer(void) { Fn0 f = (Fn0)real_proc("DllUnregisterServer"); return f ? f() : E_FAIL; }
typedef HRESULT(WINAPI *GetCO)(REFCLSID, REFIID, LPVOID *);
HRESULT WINAPI Proxy_DllGetClassObject(REFCLSID c, REFIID i, LPVOID *o)
{
    GetCO f = (GetCO)real_proc("DllGetClassObject");
    return f ? f(c, i, o) : E_FAIL;
}
typedef void *(WINAPI *Fn0p)(void);
void *WINAPI Proxy_GetdfDIJoystick(void) { Fn0p f = (Fn0p)real_proc("GetdfDIJoystick"); return f ? f() : NULL; }

/* ---- inline hooks ------------------------------------------------------------------------- */

/* Overwrite `len` bytes at `site` (whole, position-independent instructions, len >= 14) with an
 * absolute jump to `detour`; return a trampoline that runs those bytes and jumps back. */
static void *hook(const char *name, uint8_t *site, const uint8_t *expect, size_t len, void *detour)
{
    uint8_t *tramp;
    DWORD old;
    if (memcmp(site, expect, len) != 0) {
        elog("hook %s: unexpected bytes at %p, NOT installed", name, (void *)site);
        return NULL;
    }
    tramp = (uint8_t *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!tramp) return NULL;
    memcpy(tramp, site, len);
    tramp[len] = 0xFF; tramp[len + 1] = 0x25; memset(tramp + len + 2, 0, 4);   /* jmp [rip+0] */
    *(uint64_t *)(tramp + len + 6) = (uint64_t)(site + len);
    if (!VirtualProtect(site, len, PAGE_EXECUTE_READWRITE, &old)) return NULL;
    site[0] = 0xFF; site[1] = 0x25; memset(site + 2, 0, 4);
    *(uint64_t *)(site + 6) = (uint64_t)detour;
    memset(site + 14, 0x90, len - 14);
    VirtualProtect(site, len, old, &old);
    FlushInstructionCache(GetCurrentProcess(), site, len);
    elog("hook %s installed at %p", name, (void *)site);
    return tramp;
}

/* Mid-function hooks: at `site` (instruction boundary, `len` >= 14 bytes of whole position-
 * independent instructions) jump to a stub that saves every general register and the flags,
 * calls cb(Regs *) (xmm0-5 preserved), restores the (possibly changed) registers and the flags, then
 * either runs the stolen bytes and continues at site + len, or, if cb set r->resume, jumps there
 * instead (stolen bytes skipped, rsp as at the site). cb must not change r->rsp. Since v7 nothing
 * after the popfq touches the flags (v6 compared the resume slot after it, so stolen bytes and the
 * code after them saw the stub's flags, and its first "sub rsp" changed them before the pushfq). */
typedef struct Regs {
    uint64_t rflags, r15, r14, r13, r12, r11, r10, r9, r8, rdi, rsi, rbp, rbx, rdx, rcx, rax;
    uint64_t resume;   /* 0 = continue normally */
    uint64_t rsp;      /* rsp at the site (read only) */
} Regs;
typedef void (*MidCb)(Regs *r);

static int mid_hook(const char *name, uint8_t *site, const uint8_t *expect, size_t len, MidCb cb)
{
    static const uint8_t pre[] = {
        0x48, 0x8D, 0x64, 0x24, 0xF0,                           /* lea rsp, [rsp-0x10] (resume, rsp; no flags) */
        0x50, 0x51, 0x52, 0x53, 0x55, 0x56, 0x57,               /* push rax rcx rdx rbx rbp rsi rdi */
        0x41, 0x50, 0x41, 0x51, 0x41, 0x52, 0x41, 0x53,         /* push r8-r11                   */
        0x41, 0x54, 0x41, 0x55, 0x41, 0x56, 0x41, 0x57,         /* push r12-r15                  */
        0x9C,                                                   /* pushfq                        */
        0x48, 0x8D, 0x84, 0x24, 0x90, 0, 0, 0,                  /* lea rax, [rsp+0x90]           */
        0x48, 0x89, 0x84, 0x24, 0x88, 0, 0, 0,                  /* mov [rsp+0x88], rax  (r->rsp) */
        0x48, 0xC7, 0x84, 0x24, 0x80, 0, 0, 0, 0, 0, 0, 0,      /* mov qword [rsp+0x80], 0       */
        0x48, 0x89, 0xE1,                                       /* mov rcx, rsp  (Regs *)        */
        0x48, 0x89, 0xE3,                                       /* mov rbx, rsp                  */
        0x48, 0x83, 0xEC, 0x60,                                 /* sub rsp, 0x60 (xmm0-5)        */
        0xF3, 0x0F, 0x7F, 0x44, 0x24, 0x00,                     /* movdqu [rsp], xmm0            */
        0xF3, 0x0F, 0x7F, 0x4C, 0x24, 0x10,                     /* movdqu [rsp+0x10], xmm1       */
        0xF3, 0x0F, 0x7F, 0x54, 0x24, 0x20,                     /* movdqu [rsp+0x20], xmm2       */
        0xF3, 0x0F, 0x7F, 0x5C, 0x24, 0x30,                     /* movdqu [rsp+0x30], xmm3       */
        0xF3, 0x0F, 0x7F, 0x64, 0x24, 0x40,                     /* movdqu [rsp+0x40], xmm4       */
        0xF3, 0x0F, 0x7F, 0x6C, 0x24, 0x50,                     /* movdqu [rsp+0x50], xmm5       */
        0x48, 0x83, 0xE4, 0xF0,                                 /* and rsp, -16                  */
        0x48, 0x83, 0xEC, 0x20,                                 /* sub rsp, 0x20 (shadow space)  */
        0x48, 0xB8};                                            /* mov rax, imm64 (cb)           */
    static const uint8_t post[] = {
        0xFF, 0xD0,                                             /* call rax                      */
        0x48, 0x8D, 0x63, 0xA0,                                 /* lea rsp, [rbx-0x60]           */
        0xF3, 0x0F, 0x6F, 0x44, 0x24, 0x00,                     /* movdqu xmm0, [rsp]            */
        0xF3, 0x0F, 0x6F, 0x4C, 0x24, 0x10,                     /* movdqu xmm1, [rsp+0x10]       */
        0xF3, 0x0F, 0x6F, 0x54, 0x24, 0x20,                     /* movdqu xmm2, [rsp+0x20]       */
        0xF3, 0x0F, 0x6F, 0x5C, 0x24, 0x30,                     /* movdqu xmm3, [rsp+0x30]       */
        0xF3, 0x0F, 0x6F, 0x64, 0x24, 0x40,                     /* movdqu xmm4, [rsp+0x40]       */
        0xF3, 0x0F, 0x6F, 0x6C, 0x24, 0x50,                     /* movdqu xmm5, [rsp+0x50]       */
        0x48, 0x89, 0xDC,                                       /* mov rsp, rbx                  */
        0x48, 0x83, 0xBC, 0x24, 0x80, 0, 0, 0, 0x00,            /* cmp qword [rsp+0x80], 0       */
        0x75, 0x12,                                             /* jne +18 (cb set resume)       */
        0x48, 0xB8};                                            /* mov rax, imm64 (continue)     */
    static const uint8_t tail[] = {
        0x48, 0x89, 0x84, 0x24, 0x80, 0, 0, 0,                  /* mov [rsp+0x80], rax (resume)  */
        0x9D,                                                   /* popfq (rax is popped later)   */
        0x41, 0x5F, 0x41, 0x5E, 0x41, 0x5D, 0x41, 0x5C,         /* pop r15-r12                   */
        0x41, 0x5B, 0x41, 0x5A, 0x41, 0x59, 0x41, 0x58,         /* pop r11-r8                    */
        0x5F, 0x5E, 0x5D, 0x5B, 0x5A, 0x59, 0x58,               /* pop rdi rsi rbp rbx rdx rcx rax */
        0x48, 0x8D, 0x64, 0x24, 0x10,                           /* lea rsp, [rsp+0x10] (no flags) */
        0xFF, 0x64, 0x24, 0xF0};                                /* jmp qword [rsp-0x10]          */
    uint8_t *stub, *p, *cont;
    DWORD old;
    if (len < 14 || len > 64 || memcmp(site, expect, len) != 0) {
        elog("mid hook %s: unexpected bytes at %p, NOT installed", name, (void *)site);
        return 0;
    }
    stub = (uint8_t *)VirtualAlloc(NULL, 512, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!stub) return 0;
    p = stub;
    memcpy(p, pre, sizeof pre); p += sizeof pre;
    *(uint64_t *)p = (uint64_t)cb; p += 8;
    memcpy(p, post, sizeof post); p += sizeof post;
    cont = p; p += 8;                                           /* imm64 = continue (below)      */
    memcpy(p, tail, sizeof tail); p += sizeof tail;
    *(uint64_t *)cont = (uint64_t)p;                            /* continue: stolen bytes        */
    memcpy(p, site, len); p += len;
    *p++ = 0xFF; *p++ = 0x25; memset(p, 0, 4); p += 4;          /* jmp [rip+0] -> site + len     */
    *(uint64_t *)p = (uint64_t)(site + len); p += 8;
    if (!VirtualProtect(site, len, PAGE_EXECUTE_READWRITE, &old)) return 0;
    site[0] = 0xFF; site[1] = 0x25; memset(site + 2, 0, 4);
    *(uint64_t *)(site + 6) = (uint64_t)stub;
    memset(site + 14, 0x90, len - 14);
    VirtualProtect(site, len, old, &old);
    FlushInstructionCache(GetCurrentProcess(), site, len);
    elog("mid hook %s installed at %p", name, (void *)site);
    return 1;
}

/* ---- game functions ------------------------------------------------------------------------ */

/* "this turn" history query: (history of both players, player, query, N, eCompare) -> matches */
typedef uint8_t (*HistQuery)(void *hist, uint16_t player, void *query, int n, int cmp);
/* card query (0x660 bytes): init, add zone, add name criterion, count */
typedef void *(*CQInit)(void *q);
typedef void (*CQZone)(void *q, int zone, int sub);
typedef void (*CQName)(void *q, int kind, int mode, void *name, int a, uint8_t b);
typedef int (*CQCount)(void *q);

static HistQuery hist_query;
static CQInit cq_init;
static CQZone cq_zone;
static CQName cq_name;
static CQCount cq_count;

/* Events: fire to `player`'s cards (field + 15 zones) with `card` as the event card (a valid
 * 0xB98-byte record, never NULL); FireSrc also passes a one-card list [src]. RecInit builds a
 * record from a live card (NULL = empty record). */
typedef void (*FireFn)(uint16_t player, uint16_t ev, uint8_t *card);
typedef void (*FireSrcFn)(uint16_t player, uint16_t ev, uint8_t *card, uint8_t *src);
typedef void *(*RecInitFn)(uint8_t *dst, void *live);
static FireFn fire_event;
static FireSrcFn fire_event_src;
static RecInitFn rec_init;

/* ---- game state ------------------------------------------------------------------------------ */

#define REC_SIZE 0xB98            /* card record: +4 owner, +0xC instance, +0x10 position, +0x12 previous
                                     position (1 VC, 2-6 RC, 7 GC, 8 deck, 9 hand, 10 soul, 11 drop, 14 bind),
                                     +0xD0 live card */
static uint8_t *g_test_game;      /* self test: a fake game object */
static uint8_t *game(void) { return g_test_game ? g_test_game : *(uint8_t **)RVA(0x140bfd3f0); }
#define TURN_PLAYER(g) (*(uint16_t *)((g) + 0x33D8))
#define PHASE(g)       (*(int32_t *)((g) + 0x33E0))     /* 3 ride, 4 main, 5 battle */
#define BATTLE_STEP(g) (*(int32_t *)((g) + 0x33EC))     /* 4 drive */
#define EFFECT_CTX(g)  ((g) + 0x1430)                   /* *(void **)ctx = resolving ability */
#define EFFECT_SRC(g)  (EFFECT_CTX(g) + 0x10)           /* record of the resolving ability's card */
#define OWNER(rec)     (*(uint16_t *)((rec) + 4))
#define POS(rec)       (*(uint16_t *)((rec) + 0x10))
#define PREV_POS(rec)  (*(uint16_t *)((rec) + 0x12))
#define LIVE(rec)      (*(void **)((rec) + 0xD0))
/* FightAct objects: +0x110 state, +0x114 next state, +0x11C switching, card list +0x14C count /
 * +0x158 records, +0x194 player, +0x198 flags (bit 7 by an ability, bit 8 for a cost) */
#define ACT_COUNT(a)   (*(int32_t *)((a) + 0x14C))
#define ACT_CARDS(a)   (*(uint8_t **)((a) + 0x158))
#define ACT_PLAYER(a)  (*(uint16_t *)((a) + 0x194))
#define ACT_FLAGS(a)   (*(uint32_t *)((a) + 0x198))

static void fire_empty(uint16_t player, uint16_t ev)
{
    uint8_t rec[0xBA0];
    rec_init(rec, NULL);
    fire_event(player, ev, rec);
}

/* Bomb markers (markers.c, #included after deckfilter.c): branches of the hooks below */
static int mk_place(uint16_t player, int16_t *place, uint8_t *cs, uint64_t *ret);
static uint8_t mk_condition(void *ctx, int count, uint16_t cmp);
static int mk_number(void *ctx);
static void *mk_remove(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);
static void mk_turn_end(uint16_t player);

/* v10.6.7 E2 (dzbt10_e2.c, #included after display.c): place 31, zone lows 0xF2/0xF3, number 137 (action 450 / status 498) */
static int e2_place(uint16_t player, int16_t *place, uint8_t *cs, uint64_t *ret);
static void e2_zone_low(uint8_t *sel, uint8_t *q);
static int e2_number(void *ctx, int value);

/* D-Legion pieces used by earlier hooks (defined in the D-Legion section) */
static int dl_active_mate(uint8_t *card);
static void dl_mark_vc_zones(uint8_t *q);
static void gu_heart_effect(uint8_t *targets);                        /* 10.6.200 gunits.c: action 948 */
static uint8_t dl_condition(void *ctx, uint16_t kind);
static int32_t dl_mate_power(void *ctx);
static void dl_mark_statuses(uint8_t *leader);
static void *dl_effect(int16_t action, void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff,
                       uint8_t *targets, void *addl, int *handled);

/* Run custom code without ever crashing the game: a fault is logged and the hook falls back. */
static int g_faults;                            /* faults this game (the freeze recorder shows it) */
static int g_fight_faults;                      /* v10.6.40: this fight (engine_fight_reset); 20 logged per fight */
static void fw_fault(const char *name, EXCEPTION_POINTERS *ep);   /* v10.6.40, freezewatch.c */
/* v10.6.40: the filter logs where it faulted (game or engine address, turn, phase) in vgdd2_engine.log and
   vgdd2_freeze.log before the block is skipped: a fault inside the game's own code leaves that operation half done */
static int guard_filter(const char *name, EXCEPTION_POINTERS *ep)
{
    g_faults++;
    if (g_fight_faults++ < 20) fw_fault(name, ep);
    return EXCEPTION_EXECUTE_HANDLER;
}
#define GUARDED(name, ...) __try { __VA_ARGS__; } __except (guard_filter(name, GetExceptionInformation())) { }

/* drive diagnostics (diagdrive.c): only in a build with /DVG_DIAG_DRIVE */
#ifdef VG_DIAG_DRIVE
static void dg_effect(void *row, uint8_t *eff, uint8_t *targets, void *addl);
static void dg_append(uint8_t *act);
static void dg_drive(uint8_t *o);
static void dg_fire(const char *how, uint16_t player, uint16_t ev, uint8_t *card, int is_rec);
#define DG(x) GUARDED("drive diag", x)
#else
#define DG(x) ((void)0)
#endif
/* ability-store diagnostics (diagstore.c): only in a build with /DVG_DIAG_STORE */
#ifdef VG_DIAG_STORE
static void ds_hist(uint8_t *list, uint8_t *rec, int before);
static void ds_cond(void *ctx, uint8_t r);
static void install_diag_store(void);
#define DS(x) GUARDED("store diag", x)
#else
#define DS(x) ((void)0)
#endif
/* Steam Cloud test (diagcloud.c): only in a build with /DVG_DIAG_CLOUD */
#ifdef VG_DIAG_CLOUD
static void install_diag_cloud(void);
#endif

/* ---- condition kinds 1000 / 1001 ----------------------------------------------------------- */

typedef uint8_t (*CondFn)(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel,
                          uint8_t *subj, int count, uint16_t cmp);
static CondFn cond_orig;
static long cond_calls;

static uint8_t *vanguard_record(uint16_t player);
static uint8_t extra_condition(void *ctx, void *a2, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj);
static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.40: 1050-1053 (declare.c) */
static void declare_effect(uint8_t *targets);
static void declare_note_reveal(uint8_t *targets);
static uint8_t dzbt10_condition(void *ctx, uint16_t kind);   /* v10.6.6: 1009-1012 (Stray Garden section) */
/* DZ-BT10 E1 (dzbt10_e1.c): events 480-489 */
static uint8_t dzbt10_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);
static void dzbt10_e1_history(uint8_t *list, uint8_t *rec);
static void dzbt10_e1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);
static uint8_t dzbt11_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* DZ-BT11 E1 (dzbt11_e1.c): events 540-549 */
static uint8_t dzbt11_e1_condition(void *ctx, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp);   /* DZ-BT11 E1: conditions 1100-1109 */
static void dzbt11_e1_history(uint8_t *list, uint8_t *rec);   /* DZ-BT11 E1: store record 221 (put into hand from soul) */
static void (*dzbt11_bind_listener)(uint8_t *act, uint8_t *card, uint8_t *src);   /* DZ-BT11 E1: called for every card the bind act bound (for other workers, e.g. E4) */
static void (*dzbt11_deck_listener)(uint8_t *act, uint8_t *card, uint8_t *fresh);   /* DZ-BT11 E1: called for every card put into a deck from another zone */
static uint8_t dzbt11_e4_choosable(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel, uint8_t r);   /* donor 10.6.32: mode 0x11 assignment (from E5's choosable hook) */
static uint8_t dzbt11_e5_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* DZ-BT11 E5 */
static void dzbt11_e5_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* DZ-BT11 E5 */
static void bt12_e1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* v10.6.44 BT12 E1: 591 after 119 */
static uint8_t bt12_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* BT12 E1 */
static uint8_t b12_filter(void *card, int32_t value);        /* BT12 E1: filter 130 */
static void b12_repeat_request(const uint8_t *eff);         /* BT12 E1: action 530 */
static void b12_fight_reset(void);                          /* BT12 E1 */
static void install_bt12_e1(void);                          /* BT12 E1 */
static void self_test_bt12_e1(void);                        /* BT12 E1 */
static void lbt02_e1_history(uint8_t *list, uint8_t *rec);   /* DZ-LBT02 E1 (lbt02_e1.c): history 270 / 271 */
static void lbt02_e2_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* DZ-LBT02 E2: 610-613 after 6 / 26 / 264 */
static uint8_t lbt02_e2_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* DZ-LBT02 E2 */
static void install_lbt02_e2(void);                         /* DZ-LBT02 E2 */
static void self_test_lbt02_e2(void);                       /* DZ-LBT02 E2 */
static void rb_fire_begin(uint16_t owner, uint8_t *rec);    /* v10.6.60 retirebatch.c: event 415 batches */
static void rb_fire_end(void);                              /* v10.6.60 */
static uint8_t rb_match(uint8_t *card, int32_t value);      /* v10.6.60: filter 140 */
static void rb_resolution_start(void);                      /* v10.6.60 (diagstore.c calls it too) */
static void rb_fight_reset(void);                           /* v10.6.60 */
static void install_retirebatch(void);                      /* v10.6.60 */
static void self_test_retirebatch(void);                    /* v10.6.60 */
static int gb_bind_begin(void);                             /* v10.6.76 grantbind.c: dzbt11_e1.c bind act detour calls it */
static void gb_bind_end(int before);                        /* v10.6.76 */
static void install_grantbind(void);                        /* v10.6.76 (after install_dzbt11_e1) */
static void self_test_grantbind(void);                      /* v10.6.76 */
static void install_deck_names(void);                       /* v10.6.63 deckname.c: "regarded as" cards share a copy limit */
static void self_test_deck_names(void);                     /* v10.6.63 */
static void ld_note_effect(uint8_t *eff, uint8_t *targets, void *addl);   /* v10.6.64 legiondrive.c: action 188 */
static void install_legion_drive(void);                     /* v10.6.64 */
static void self_test_legion_drive(void);                   /* v10.6.64 */
static uint8_t lbt02_e4_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* DZ-LBT02 E4: events 630-639 */
static uint8_t oppbind_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* v10.6.91 oppbind.c: events 900-909 */
static uint8_t oncebattle_condition(void *ctx, int count);              /* v10.6.91 oncebattle.c: condition 1063 */
static void oncebattle_mark(uint16_t player, const uint8_t *eff);        /* v10.6.91 oncebattle.c: action 904 */
static uint8_t approxfix_condition(void *ctx, uint16_t kind, int count);   /* v10.6.137 approxfix.c: conditions 1068 / 1069 */
static void approxfix_mark(uint16_t player, const uint8_t *eff, uint8_t *targets);   /* v10.6.137 approxfix.c: action 909 */
static void approxfix_vc_names(uint16_t player, uint8_t *q);            /* v10.6.137 approxfix.c: zone low 0xE0 */
static void approxfix_not_battle(uint16_t player, uint8_t *q);          /* v10.6.137 approxfix.c: zone low 0xE1 */
static void approxfix_unit_names(uint16_t player, uint8_t *q);          /* v10.6.143 approxfix.c: zone low 0xE2 */
static uint8_t approxfix_filter(void *card, int32_t type, int32_t value);   /* v10.6.138 approxfix.c: filters 901 / 902 */
static uint8_t approxfix_marker_front(uint8_t *self, uint8_t *extra);     /* v10.6.138 approxfix.c: trigger marker 0x111 */
static int approxfix_multibattle(uint8_t *attacker);                     /* v10.6.138 approxfix.c: Knuckle Buster's attack */
static void install_oppbind(void);                                       /* v10.6.91 oppbind.c */
static void otherev_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* v10.6.92 otherev.c: 905-907 after 307 / 395 / 192 */
static uint8_t otherev_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* v10.6.92 otherev.c: events 905-907 */
static void otherev_fight_reset(void);                                   /* v10.6.92 otherev.c */
static uint8_t diffnames_condition(void *ctx, void *a2, uint8_t *sel, int count, uint16_t cmp);   /* v10.6.93 diffnames.c: condition 1064 */
static void install_diffnames(void);                                    /* v10.6.93 diffnames.c */
static void diffnames_fight_reset(void);                                /* v10.6.93 diffnames.c */
static void namesel_zone_low(uint8_t *q);                               /* v10.6.93 namesel.c: zone low 0xF6 */
static void install_namesel(void);                                      /* v10.6.93 namesel.c */
static void namesel_fight_reset(void);                                  /* v10.6.93 namesel.c */
static uint8_t gbt01_filter(void *card, int32_t type, int32_t value);   /* v10.6.152 gbt01.c: filter 903 */
static void gbt01_history(uint8_t *list, uint8_t *rec);                /* v10.6.152 gbt01.c: event 911 */
static uint8_t gbt01_dispatch(uint8_t *self, uint8_t *extra);          /* v10.6.152 gbt01.c: event 911 */
static void gbt01_fight_reset(void);                                   /* v10.6.152 gbt01.c */
static void tleap_fight_reset(void);                                   /* v10.6.158 tleap.c (installed from v10.6.199) */
static void gpower_fight_reset(void);                                  /* v10.6.158 gpower.c */
static void gpower_status_appended(uint8_t *act);                      /* v10.6.158 gpower.c: event 912 */
static void self_test_gpower(void);                                    /* v10.6.158 gpower.c */
static uint8_t gc1_rec_filter(uint8_t *rec, int32_t value);             /* v10.6.158 gc1.c: filter 906 */
static uint8_t gc1_legion_filter(void *card);                          /* v10.6.158 gc1.c: filter 909 */
static int gc1_retire_refused(void *card, uint8_t *src);               /* gc1_live.c action 917 (its retire_allowed detour) */
static void install_gc1_live(void);                                    /* 2026-12-06 gc1_live.c: retire_allowed detour (917) */
static void self_test_gc1_live(void);                                  /* v10.6.198 gc1_live.c */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
static uint8_t gc1_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* v10.6.158 gc1.c */
static void self_test_gc1(void);                                       /* v10.6.158 gc1.c */
static uint8_t gc1_pos_filter(void *card, int32_t value);              /* v10.6.158 gc1.c: filter 907 */
static uint8_t gc1_prev_mask_filter(uint8_t *rec, int32_t value);      /* v10.6.158 gc1.c: filter 908 */
static uint8_t gc1_grade_rel_filter(void *card, int32_t value);        /* v10.6.158 gc1.c: filter 904 */
static uint8_t gc1_vc_name_filter(void *card);                         /* v10.6.158 gc1.c: filter 910 */
static uint8_t gc1_face_down_filter(void *card);                       /* v10.6.158 gc1.c: filter 911 */
static uint8_t gc1_rest_filter(void *card, int32_t value);             /* gc1.c: filter 912 {REST} / {STAND} */
static void gc1_locked(uint8_t *rec);                                  /* gc1.c event 918, called by bt12_e1.c's lock hook */
static void gc1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* gc1.c event 919 after 58 (markers.c) */
static void gc1_lb5_note(uint8_t *targets);                            /* v10.6.158 gc1.c: action 916 */
static uint8_t gc1_lb5_as_4(void *fighter);                            /* v10.6.158 gc1.c: read by bt17.c's LB hook */
static void gc1_fight_reset(void);                                     /* v10.6.158 gc1.c */
static uint64_t gc1_dark_device_zone(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q);   /* gc1.c zone low 0xE4 */
static void gc1_history(uint8_t *list, uint8_t *rec);                  /* gc1.c event 914, from hist_append_hook */
static void gc1_engorge_effect(uint8_t *targets);                      /* gc1.c action 919 (Engorge) */
static void *gc1_per_zone_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);   /* gc1.c 918 */
static void *gc1_regard_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);   /* gc1.c 915 */
#endif
static void *geb01_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);   /* v10.6.158 geb01.c: action 913 */
static void tleap_remember(void);            /* v10.6.158 tleap.c: action 914 (installed from v10.6.199) */
static uint8_t tleap_filter(void *card);     /* v10.6.158 tleap.c: filter 905 */
static uint8_t gc1_live_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* v10.6.199 gc1_live.c: 1076 */
static int lbt02_e4_number(void *ctx, int value);          /* DZ-LBT02 E4: number 185 */
static int32_t lbt02_e4_status_kind(int16_t action);       /* DZ-LBT02 E4: action 570 -> status 538 */
static void l4_fight_reset(void);                          /* DZ-LBT02 E4 */
static void install_lbt02_e4(void);                        /* DZ-LBT02 E4 */
static void self_test_lbt02_e4(void);                      /* DZ-LBT02 E4 */
static void dzbt11_e5_zone_low(uint8_t *ctx, uint8_t *sel, uint8_t *q);   /* DZ-BT11 E5 */
static void dzbt11_e5_cost_paid(uint8_t *act, int32_t state_before);   /* DZ-BT11 E5 */
static void lbt02_e3_cost_setup(uint8_t *self, void *ctx, int32_t step, int32_t index, uint8_t *entry, uint8_t *out, void *ret);   /* DZ-LBT02 E3 */
static int lbt02_e3_effect(int16_t action, uint8_t *eff, uint8_t *targets);   /* DZ-LBT02 E3: actions 560/561 */
static void lb3_fight_reset(void);   /* DZ-LBT02 E3 */
static void install_lbt02_e3(void);   /* DZ-LBT02 E3 */
static int lbt02_e5_pair(uint8_t *pair, void *query);                 /* DZ-LBT02 E5: filter 170 (clan icon) */
static uint8_t lbt02_e5_crit(uint8_t *card, int32_t *crit);           /* DZ-LBT02 E5 */
static uint8_t lbt02_e5_rec_filter(uint8_t *rec, int32_t value);      /* DZ-LBT02 E5 */
static uint8_t lbt02_e5_condition(void *ctx, uint16_t kind, uint8_t *sel);   /* DZ-LBT02 E5: condition 1200 */
static int collab_lb_pair(uint8_t *pair, void *query);   /* COLLAB LB: filters 185-187 */
static uint8_t collab_lb_crit(uint8_t *card, int32_t *crit);   /* COLLAB LB */
static uint8_t collab_lb_rec_filter(uint8_t *rec, int16_t type, int32_t value);   /* COLLAB LB */
static uint8_t collab_lb_condition(void *ctx, uint16_t kind, int count);   /* COLLAB LB: condition 1240 */
static int collab_lb_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets);   /* COLLAB LB: action 620 */
static int dzbt12_e2_effect(int16_t action, uint16_t player, uint8_t *targets);   /* DZ-BT12 E2: actions 650 / 651 (dzbt12_e2.c) */
static void dzbt12_e2_history(uint8_t *list, uint8_t *rec);   /* DZ-BT12 E2: history 314 */
static void install_dzbt12_e2(void);   /* DZ-BT12 E2 */
static void collab_lb_history(uint8_t *list, uint8_t *rec);   /* COLLAB LB: event 680 from the crest store record */
static uint8_t collab_lb_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* COLLAB LB: events 680-694 */
static void collab_lb_fight_reset(void);   /* COLLAB LB */
static int collab_qq_number(void *ctx, int value);   /* COLLAB QQ: numbers 197 198 205 206 (collab_qq.c) */
static uint8_t collab_qq_condition(void *ctx, uint16_t kind);   /* COLLAB QQ: condition 1225 */
static uint8_t collab_qq_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* COLLAB QQ: events 665-679 */
static uint8_t collab_qq_marker(uint8_t *self, uint8_t *extra);   /* COLLAB QQ: event high half 0x10F */
static int collab_qq_effect(int16_t action, uint16_t player);   /* COLLAB QQ: actions 605 / 606 */
static void collab_qq_fight_reset(void);   /* COLLAB QQ */
static void install_collab_qq(void);   /* COLLAB QQ */
static void self_test_collab_qq(void);   /* COLLAB QQ */
/* v10.6.7 E3 (dzbt10_e3.c): condition 1019, numbers 139/140, action 454 / status 500, cost places 63/64, paid record */
static uint8_t e3_condition(void *ctx, void *ability, uint8_t *subj, int count, uint16_t cmp);
static int e3_number(void *ctx, int value);
static int32_t e3_status_of_action(int16_t a);
static int e3_status_action(int16_t a);
static void e3_cost_setup(uint8_t *self, void *ctx, int32_t step, uint8_t *entry, uint8_t *out);
static int32_t e3_cost_state(uint8_t *act);
static void e3_cost_paid(uint8_t *act, int32_t state_before);
static void install_dzbt10_e3(void);
static uint8_t e4_condition(void *ctx, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp);  /* dzbt10_e4.c */
static int32_t e4_status_kind(int16_t action);                /* dzbt10_e4.c: action 458 -> status 504 */
/* DZ-BT11 E3 (dzbt11_e3.c): event 560, conditions 1120-1124, actions 500-503 / statuses 512-513, numbers 149/160/161, history 240 */
static uint8_t bt11e3_condition(void *ctx, void *a2, uint16_t kind, uint8_t *sel, int count, uint16_t cmp);   /* DZ-BT11 E3 */
static int bt11e3_number(void *ctx, int value);                                                                /* DZ-BT11 E3 */
static uint8_t bt11e3_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);         /* DZ-BT11 E3 */
static void bt11e3_damage_check(uint16_t player, uint8_t *card);                                               /* DZ-BT11 E3 */
static void *bt11e3_effect(int16_t action, void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff,
                           uint8_t *targets, void *addl, int *handled);                                        /* DZ-BT11 E3 */
static int32_t bt11e3_status_kind(int16_t a);                                                                  /* DZ-BT11 E3 */
static void bt11e3_status_append(uint8_t *act);                                                                /* DZ-BT11 E3 */
static void bt11e3_attack_list(uint8_t *attacker, uint8_t *target, uint8_t *list);                             /* DZ-BT11 E3 */
/* DZ-BT11 E4 (dzbt11_e4.c): condition 1130, actions 510-512 / statuses 514-515, filter 122, soul lock, EX01 ride rule */
static int32_t dzbt11_e4_status_kind(int16_t action);   /* DZ-BT11 E4 */
static int dzbt11_e4_effect(int16_t action, uint8_t *targets);   /* DZ-BT11 E4 */
static uint8_t dzbt11_e4_condition(void *ctx, uint16_t kind);   /* DZ-BT11 E4 */
static void self_test_eb09(void);
static void oncebattle_fight_reset(void);
static void namesel_zone_low_every(uint8_t *q);                         /* v10.6.95 namesel.c: zone low 0xF7 */
static void approxfix_fight_reset(void);
static int dzbt12_e1_effect(int16_t action, void *x, uint16_t player, void *c, uint8_t *eff, uint8_t *targets, void **ret);   /* DZ-BT12 E1 (dzbt12_e1.c): actions 640/641 put as gauge */
static uint8_t dzbt12_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* DZ-BT12 E1: events 700-709 */
static uint8_t dzbt12_e1_crit(void *query, uint8_t *card, int32_t *crit);   /* DZ-BT12 E1: filter 190 */
static int dzbt12_e1_zone_low(uint8_t *sel, uint8_t *q);   /* DZ-BT12 E1: zone low 0xE8 */
static void d12_fight_reset(void);   /* DZ-BT12 E1 */
static void install_dzbt12_e1(void);   /* DZ-BT12 E1 */
static void self_test_dzbt12_e1(void);   /* DZ-BT12 E1 */
static void declare_effect(uint8_t *targets);                 /* v10.6.43 declare.c: action 520 */
static void declare_note_reveal(uint8_t *targets);            /* v10.6.43 declare.c: the card action 8 reveals */
static uint8_t dzbt11_e4_counted_cond(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp);   /* DZ-BT11 E4 */
static int dzbt11_e4_counted_number(void *ctx, int value, void *a3, void *a4);   /* DZ-BT11 E4 */
static int dzbt11_e4_soul_locked(uint8_t *card);   /* DZ-BT11 E4 */
static int dzbt11_e4_pair(uint8_t *pair, void *query);   /* DZ-BT11 E4 */
static uint8_t dzbt11_e4_crit(uint8_t *card, int32_t *crit);   /* DZ-BT11 E4 */
static uint8_t eb09_condition(void *ctx, int count, uint16_t cmp);   /* v10.6.64 eb09.c: condition 1060 */
static uint8_t eb09_vc_rest(void *ctx);                               /* v10.6.65 eb09.c: condition 1061 */
static uint8_t unlock_condition(void *ctx);                        /* v10.6.68, unlocktarget.c: condition 1062 */
static void icept_effect(uint8_t *eff, uint8_t *targets);           /* v10.6.71, intercept_log.c */
static void icept_placed(uint8_t *list, uint8_t flag);              /* v10.6.71, intercept_log.c */
static void icept_reset(void);                                      /* v10.6.71, intercept_log.c */
static void legion_fire(uint8_t *leader, uint8_t *rec);              /* v10.6.73, legion.c: event 483 */
static uint8_t legion_vg_dispatch(uint8_t *self, uint8_t *extra);    /* v10.6.95, legion.c: event 908 */
static uint8_t legion_turn_condition(void *ctx);                     /* v10.6.95, legion.c: condition 1066 */
static void legion_fight_reset(void);                                /* v10.6.95, legion.c */
static void delete_effect(uint16_t player, uint8_t *targets);        /* v10.6.95, delete.c: action 905 */
static uint8_t delete_condition(void *ctx);                          /* v10.6.95, delete.c: condition 1065 */
static uint8_t delete_dispatch(uint8_t *self, uint8_t *extra);       /* v10.6.95, delete.c: event 909 */
static void delete_turn_end(uint16_t player);                       /* v10.6.111, delete.c: deleted vanguards face up again */
static void ap_install(void);                                       /* v10.6.113, autoplay.c (install) */
static void ap_effect(void *row, const uint8_t *eff, const uint8_t *targets, uint16_t player);   /* v10.6.115 autoplay.c */
static void self_test_autoplay(void);                               /* v10.6.113, autoplay.c */
static uint8_t legion_vc_condition(void *ctx);                      /* v10.6.73, legion.c: condition 1093 */
static int lord_condition(void *ctx, uint8_t *r);                   /* v10.6.76, lord.c: kind 5 on zone 0x10095 with "also a clan" */
static uint8_t bt17_marker_column(uint8_t *self, uint8_t *extra);     /* v10.6.127, bt17.c: trigger marker 0x110 */
static void bt17_break_effect(uint16_t player, uint8_t *targets);    /* v10.6.128, bt17.c: action 908 */
static int bt17_break_noted(uint8_t *mate);                          /* v10.6.128, bt17.c: this mate leaves at this end phase */
static uint8_t bt17_battle_phase(void *ctx);                         /* v10.6.128, bt17.c: condition 1067 */
static void bt17_stay_locked_effect(uint8_t *targets);               /* v10.6.127, bt17.c: action 906 */
static void bt17_null_check_effect(uint16_t player);                 /* v10.6.127, bt17.c: action 907 */
static int bt17_card_stays_locked(uint8_t *live, int32_t turn);      /* v10.6.127, bt17.c (nounlock.c reads it) */
static int bt17_null_check(void *card);                              /* v10.6.127, bt17.c (eb09.c reads it) */
static uint8_t bt17_behind_filter(void *card, int32_t value);         /* v10.6.135, bt17.c: filter 900 */
static void nounlock_effect(uint16_t player);                       /* v10.6.78, nounlock.c: action 900 */
static int win_effect(uint16_t player);                             /* v10.6.87, winaction.c: action 901 */
static void *win_begin(void *parent, uint16_t player, uint8_t *targets);   /* donor v10.6.123 winaction.c: 901 after the finishing attack animation */
static void win_fight_reset(void);                                  /* donor v10.6.123 winaction.c */
static void install_legionname(void);     /* donor v10.6.120 legionname.c: D-Legion mate names for zone lows 0x2E / 0x46 */
static void self_test_legionname(void);
static void legionname_fight_reset(void);
static void install_scenario(void);       /* donor v10.6.124 scenario.c: CPU fights from a written board (F6, vgdd2_scenario.ini) */
static void install_effcolor(void);       /* donor v10.6.125 effcolor.c: recoloured effects for chosen cards */
static int extra_turn_effect(uint16_t player);                      /* v10.6.149, extraturn.c: action 910 */
static void facedown_effect(uint8_t *targets);                      /* v10.6.87, facedown.c: action 902 */
static int redirect_effect(uint8_t *targets);                       /* v10.6.88, redirect.c: action 903 */
static int eb09_nullify(uint8_t *targets);                          /* v10.6.64 eb09.c: action 226 (Nouvelle Vague) */
static int dzbt11_e4_auto_blocked(uint8_t *rec);   /* DZ-BT11 E4 */
static uint8_t dzbt11_e4_ride(void *card, uint8_t r);   /* DZ-BT11 E4 */
/* DZ-BT11 E2 (dzbt11_e2.c): events 550-552, condition 1110, actions 490-492 / statuses 510/511, numbers 147/148, filter 114 */
static uint8_t b11e2_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);
static int b11e2_number(void *ctx, int value);
static uint8_t b11e2_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);
static int b11e2_effect(int16_t action, uint8_t *targets, void **out);
static int32_t b11e2_status_of_action(int16_t a);
static int b11e2_status_action(int16_t a);
static uint8_t b11e2_rec_filter(uint8_t *rec, int32_t value);
static uint8_t b11e2_card_filter(uint8_t *card, int32_t value);
static void b11e2_history(uint8_t *list, uint8_t *rec);
static uint8_t b11e2_trigger_blocked(uint8_t *rec);
static void b11e2_placed(uint8_t *rec);
static void install_dzbt11_e2(void);
static uint8_t cmk_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* COLLAB MK (collab_mk.c): conditions 1210-1224 */
static uint8_t cmk_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);   /* COLLAB MK: events 650-664 */
static void cmk_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets);   /* COLLAB MK: actions 591-593 */
static void cmk_effect_seen(void);   /* COLLAB MK v10.6.98: condition 1213 */
static uint8_t cmk_rec_filter(uint8_t *rec, int32_t value);   /* COLLAB MK: filter 175 (Attack card) */
static uint8_t cmk_crit(uint8_t *card, int32_t value);   /* COLLAB MK: filter 175 */
static uint8_t cmk_ride(void *card, uint8_t r);   /* COLLAB MK: ride lock table {crest, race} */
static void cmk_history(uint8_t *list, uint8_t *rec);   /* COLLAB MK: event 651 (crest gained) */
static int cmk_play_blocked(uint8_t *pc, uint8_t *card);   /* COLLAB MK: status 550 (dzbt11_e2.c order play check) */
static int cmk_oz_blocked(uint8_t *pc, uint8_t *card, uint8_t *src);   /* COLLAB MK: status 550 (dzbt11_e2.c order-zone gate) */
static void cmk_select_setup(uint8_t *entry, uint8_t *req);   /* COLLAB MK: zone low 0xFD (dzbt11_e5.c select kind setup) */
static void cmk_fight_reset(void);   /* COLLAB MK */
static void install_collab_mk(void);   /* COLLAB MK */
static void self_test_collab_mk(void);   /* COLLAB MK */
static void install_nameany(void);   /* v10.6.101 nameany.c: name parts "A|B|C" (wstr_contains detour) */
static void self_test_nameany(void);   /* v10.6.101 */
static int dzbt12_e3_pair(uint8_t *pair, void *query);   /* DZ-BT12 E3 */
static uint8_t dzbt12_e3_crit(void *query, uint8_t *card, int32_t *crit);   /* DZ-BT12 E3 */
static uint8_t dzbt12_e3_rec_filter(uint8_t *rec, int16_t type, int32_t value);   /* DZ-BT12 E3 */
static uint8_t dzbt12_e3_condition(void *ctx, uint16_t kind, uint16_t cmp);   /* DZ-BT12 E3 */
static void install_dzbt12_e3(void);   /* DZ-BT12 E3 */
static void self_test_dzbt12_e3(void);   /* DZ-BT12 E3 */
static void dzbt12_e4_cost_setup(uint8_t *self, void *ctx, int32_t step, int32_t index, uint8_t *entry, uint8_t *out, void *ret);   /* DZ-BT12 E4 */
static int dzbt12_e4_effect(int16_t action, uint16_t player, uint8_t *eff, uint8_t *targets);   /* DZ-BT12 E4: actions 670-672 */
static uint8_t dzbt12_e4_condition(void *ctx, void *ability, uint16_t kind, uint8_t *subj, int count, uint16_t cmp);   /* DZ-BT12 E4: condition 1330 */
static int dzbt12_e4_number(void *ctx, int value);   /* DZ-BT12 E4: number 227 */
static void dzbt12_e4_cost_paid(uint8_t *act, int32_t state_before);   /* DZ-BT12 E4 */
static void install_dzbt12_e4(void);   /* DZ-BT12 E4 */
static void self_test_dzbt12_e4(void);   /* DZ-BT12 E4 */
static int dzbt12_e5_pair(uint8_t *pair, void *query);   /* DZ-BT12 E5: filter 206 */
static uint8_t dzbt12_e5_crit(uint8_t *card, int32_t *crit);   /* DZ-BT12 E5: filter 206 */
static uint8_t dzbt12_e5_condition(void *ctx, uint16_t kind);   /* DZ-BT12 E5: condition 1340 */
static int dzbt12_e5_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets);   /* DZ-BT12 E5: action 680 */
static int32_t dzbt12_e5_perx(void *rec, void *ab, void *eff, int32_t r);   /* DZ-BT12 E5: action 680 (dzbt11_e4.c per_x hook) */
static void install_dzbt12_e5(void);   /* DZ-BT12 E5 */
static void self_test_dzbt12_e5(void);   /* DZ-BT12 E5 */
static void install_grantchoice(void);    /* v10.6.164 = their v10.6.119 grantchoice.c: attach-granted choices (StrongLeft) */
static void self_test_grantchoice(void);
static void install_lookback(void);       /* v10.6.142 lookback.c: condition 1350, step 0 checked when an AUTO triggers */
static void self_test_lookback(void);     /* v10.6.142 */
static uint8_t lb_trigger_check(uint8_t *ab, uint16_t ev, uint8_t *self, uint8_t r);   /* v10.6.142, from tloop_hook */
static void install_lockpick(void);       /* v10.6.143 lockpick.c: zone low 0xED, cards on circles incl. locked ones */
static void self_test_lockpick(void);     /* v10.6.143 */
static void lockpick_zone_low(uint8_t *q);   /* v10.6.143, from zonehigh_hook */
static void lockpick_fight_reset(void);   /* v10.6.143 */
static void install_lockleave(void);      /* v10.6.144 lockleave.c: a locked card leaving the rear-guard circles is unlocked */
static void self_test_lockleave(void);    /* v10.6.144 */
static void lockleave_fight_reset(void);  /* v10.6.144 */
static void lockleave_on_insert(uint8_t *card, int zone);   /* v10.6.144, from aibridge.c ai_insert_hook */
static void install_pr04(void);           /* ours pr04.c (2026-11-24): action 966, history 370 */
static void self_test_pr04(void);
static void pr04_fight_reset(void);
static void pr04_on_shuffle(uint8_t *fighter, int zone);   /* pr04.c, from aibridge.c ai_shuffle_hook */
static void *pr04_front_orig_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);

/* subject_value bit 0x10000000: also require the affected card to have the same card name as your
 * vanguard (filter 1 = that card id). Only flags 0x1FF go into the query. */
static uint8_t history_condition(void *ctx, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t q[0x58];
    uint32_t nf;
    uint8_t *g = game();
    uint16_t player = *(uint16_t *)((uint8_t *)ctx + 4);
    memset(q, 0, sizeof q);
    *(uint16_t *)(q + 0x00) = player;
    *(uint16_t *)(q + 0x02) = subj ? (uint16_t) * (uint32_t *)(subj + 0) : 0;   /* history type */
    *(uint32_t *)(q + 0x10) = subj ? *(uint32_t *)(subj + 4) & 0x1FF : 0;        /* flags */
    nf = sel ? *(uint32_t *)(sel + 4) : 0;                                       /* affected-card filters */
    if (nf > 3) nf = 3;
    *(uint32_t *)(q + 0x3C) = nf;
    if (nf) memcpy(q + 0x40, sel + 8, nf * 8);
    if (subj && (*(uint32_t *)(subj + 4) & 0x10000000)) {   /* + "same card name as your vanguard" */
        uint8_t *vc = vanguard_record(player);
        if (!vc || nf >= 3) return 0;
        *(uint32_t *)(q + 0x40 + nf * 8) = 1;
        *(uint32_t *)(q + 0x44 + nf * 8) = *(uint32_t *)vc & 0x7FFFFFFFu;
        *(uint32_t *)(q + 0x3C) = nf + 1;
    }
    return hist_query(g ? g + 0x6b0 : NULL, player, q, count > 0 ? count : 1, cmp ? cmp : 1);
}

static int card_has_mp(uint8_t *c);

/* Condition kinds 1020-1022 (ctx = record of the ability's card; no subject block, so they also work
 * as cond_kind on costs/selects/effects): 1020 this unit is in [Mental Pollution], 1021 it is not,
 * 1022 it is your end phase. */
/* v5 diagnostics: log a [Mental Pollution] condition result per card whenever it changes (the game asks
 * CONT conditions at every update, so only changes are worth a line). Demonic Dragon Berserker, Bakki's
 * CONT +5000 was reported missing; the exe path looks sound (CONT steps are independent, ctx is the
 * CONT card's own record), so the next test should show what the condition saw. */
/* Log "<what> <kind> on card <id>: <result>" only when that card's result changes (v5/v6 diagnostics). */
static void log_change(const char *what, uint32_t id, uint16_t kind, int extra, uint8_t r)
{
    static struct { uint32_t id; uint16_t kind; uint8_t r; const char *what; } seen[32];
    static int next;
    int i;
    for (i = 0; i < 32; i++)
        if (seen[i].id == id && seen[i].kind == kind && seen[i].what == what) {
            if (seen[i].r == r) return;
            seen[i].r = r;
            elog("%s %u on card %u (%d): %s", what, kind, id, extra, r ? "true" : "false");
            return;
        }
    seen[next].id = id; seen[next].kind = kind; seen[next].r = r; seen[next].what = what;
    next = (next + 1) % 32;
    elog("%s %u on card %u (%d): %s", what, kind, id, extra, r ? "true" : "false");
}

static void log_mp_condition(void *card, uint16_t kind, uint8_t r)
{
    uint32_t id = card ? *(uint32_t *)((uint8_t *)card + 0x18) & 0x7FFFFFFFu : 0;
    log_change("condition", id, kind, 0, r);
}

static uint8_t state_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    GUARDED("condition 1020-1022", {
        uint8_t *g = game();
        void *card = LIVE((uint8_t *)ctx);
        if (kind == 1020) r = card && card_has_mp((uint8_t *)card);
        if (kind == 1021) r = !(card && card_has_mp((uint8_t *)card));
        if (kind == 1022) r = g && TURN_PLAYER(g) == OWNER((uint8_t *)ctx) && PHASE(g) == 6;
        if (kind != 1022 && g) log_mp_condition(card, kind, r);
    })
    return r;
}

static void unlock_fight_reset(void);                              /* v10.6.81, unlocktarget.c */
static uint8_t cond_hook(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel,
                         uint8_t *subj, int count, uint16_t cmp)
{
    if (kind == 1350) return 1;                /* v10.6.142: look-back marker, the list is checked when the AUTO triggers (lookback.c) */
    if (kind == 1067)                          /* v10.6.128: your battle phase (bt17.c) */
        return bt17_battle_phase(ctx);
    if (kind == 1060)                          /* v10.6.64: this unit's critical (eb09.c, Blast Bulk Dragon) */
        return eb09_condition(ctx, count, cmp);
    if (kind == 1076) return gc1_live_condition(ctx, kind, count, cmp);   /* v10.6.199 gc1_live.c: heart name in damage */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (kind >= 1071 && kind <= 1078) return gc1_condition(ctx, kind, count, cmp);   /* v10.6.158 gc1.c: rested counts, from RC, soul -> drop */
#endif
    if (kind == 1061)                          /* v10.6.65: your vanguard is REST (eb09.c, Cruel Dragon) */
        return eb09_vc_rest(ctx);
    if (kind == 1062)                          /* v10.6.68: an unlock ability's unit can still be reached (unlocktarget.c) */
        return unlock_condition(ctx);
    if (kind == 1063)                          /* v10.6.91: slot `count` not used in this battle (oncebattle.c, Yatagarasu) */
        return oncebattle_condition(ctx, count);
    if (kind == 1068 || kind == 1069 || kind == 1070)   /* v10.6.137: turn slot free / used by this card (approxfix.c, Nyx, Cruel Dragon); 1070 (v10.6.138): battle slot marked */
        return approxfix_condition(ctx, kind, count);
    if (kind == 1064)                          /* v10.6.93: different card names among the selector's cards (diffnames.c) */
        return diffnames_condition(ctx, a2, sel, count, cmp);
    if (kind == 1093)                          /* v10.6.73 (1013 until 2026-11-23): your vanguard is in Legion (legion.c) */
        return legion_vc_condition(ctx);
    if (kind == 1065)                          /* v10.6.95: your opponent has a deleted vanguard (delete.c) */
        return delete_condition(ctx);
    if (kind == 1066)                          /* v10.6.95: you performed Legion this turn (legion.c) */
        return legion_turn_condition(ctx);
    if (kind >= 1050 && kind <= 1053)          /* v10.6.40: card name declaration (declare.c) */
        return declare_condition(ctx, kind);
    if (kind >= 1020 && kind <= 1022)
        return state_condition(ctx, kind);
    if (kind == 1006 || kind == 1007)
        return dl_condition(ctx, kind);
    if (kind == 1008)                          /* Bomb markers on your opponent's circles (markers.c) */
        return mk_condition(ctx, count, cmp);
    if (kind >= 1009 && kind <= 1012)          /* v10.6.6 Stray Garden / your turn / intercepted (no subject block) */
        return dzbt10_condition(ctx, kind);
    if (kind == 1019)                          /* v10.6.7 E3: cards paid for this activation's cost (dzbt10_e3.c) */
        return e3_condition(ctx, a2, subj, count, cmp);
    if (kind >= 1330 && kind <= 1339) return dzbt12_e4_condition(ctx, a2, kind, subj, count, cmp);   /* DZ-BT12 E4: 1330 cards paid for this cost with the game's cost weight */
    if (kind >= 1025 && kind <= 1032)          /* DZ-BT10 E4: history by a source with filters (dzbt10_e4.c) */
        return e4_condition(ctx, a4, kind, sel, subj, count, cmp);
    if (kind >= 1100 && kind <= 1109) return dzbt11_e1_condition(ctx, kind, sel, subj, count, cmp);   /* DZ-BT11 E1 */
    if (kind >= 1120 && kind <= 1129) return bt11e3_condition(ctx, a2, kind, sel, count, cmp);   /* DZ-BT11 E3 */
    if (kind >= 1130 && kind <= 1139) return dzbt11_e4_condition(ctx, kind);   /* DZ-BT11 E4: 1130 this card is an originalDress */
    if (kind >= 1110 && kind <= 1119) return b11e2_condition(ctx, kind, count, cmp);   /* DZ-BT11 E2 */
    if (kind >= 1200 && kind <= 1209) return lbt02_e5_condition(ctx, kind, sel);   /* DZ-LBT02 E5: 1200 damage zone -> order zone */
    if (kind >= 1210 && kind <= 1224) return cmk_condition(ctx, kind, count, cmp);   /* COLLAB MK: 1210-1212 the attacking unit's Mushi stats */
    if (kind >= 1240 && kind <= 1254) return collab_lb_condition(ctx, kind, count);   /* COLLAB LB: 1240 your vanguard came from the ride deck */
    if (kind >= 1225 && kind <= 1239) return collab_qq_condition(ctx, kind);   /* COLLAB QQ: 1225 this unit was placed on a front row (RC) */
    if (kind >= 1320 && kind <= 1329) return dzbt12_e3_condition(ctx, kind, cmp);   /* DZ-BT12 E3: 1320 revealed grades (yours vs your opponent's) */
    if (kind >= 1340 && kind <= 1349) return dzbt12_e5_condition(ctx, kind);   /* DZ-BT12 E5: 1340 it is your opponent's turn */
    if ((kind >= 1002 && kind <= 1005) || kind == 1040 || kind == 1041)
        return extra_condition(ctx, a2, a4, kind, sel, subj);
    if (kind == 1000 || kind == 1001) {
        uint8_t r = 0;
        GUARDED("condition 1000", r = history_condition(ctx, sel, subj, count, cmp));
        if (cond_calls++ < 50)
            elog("condition %u: type %u flags %#x filters %u -> %u", kind, subj ? *(uint32_t *)subj : 0,
                 subj ? *(uint32_t *)(subj + 4) : 0, sel ? *(uint32_t *)(sel + 4) : 0, r);
        return kind == 1001 ? !r : r;
    }
#ifdef VG_DIAG_STORE
    if (kind == 308) {
        uint8_t r308 = dzbt11_e4_counted_cond(ctx, a2, a3, a4, kind, sel, subj, count, cmp);
        DS(ds_cond(ctx, r308));
        return r308;
    }
#endif
    if (kind == 5 && sel && *(uint32_t *)sel == 0x10095) {   /* v10.6.76: Lord with "is also a <<clan>>" units (lord.c) */
        uint8_t lr = 0;
        if (lord_condition(ctx, &lr)) return lr;
    }
    if (kind == 5) {                           /* v10.6.136 diagnostic: "you have a vanguard with X" on mod cards (np_log) */
        uint8_t r5 = dzbt11_e4_counted_cond(ctx, a2, a3, a4, kind, sel, subj, count, cmp);
        GUARDED("condition 5 log", {
            uint32_t id = ctx ? *(uint32_t *)ctx & 0x7FFFFFFFu : 0;   /* record +0 = card id, as dzbt10_condition logs it */
            if (id >= 8721) log_change("condition", id, kind, sel ? (int)*(uint32_t *)sel : 0, r5);
        })
        return r5;
    }
    if (kind < 1000) return dzbt11_e4_counted_cond(ctx, a2, a3, a4, kind, sel, subj, count, cmp);   /* DZ-BT11 E4: soul-locked cards still count */
    return cond_orig(ctx, a2, a3, a4, kind, sel, subj, count, cmp);
}

/* ---- circle codes 20 / 21 ------------------------------------------------------------------- */

typedef uint8_t (*CircleFn)(void *card, int16_t code, void *a3, void *a4);
static CircleFn circle_orig;

static uint8_t gunit_first_face_down(void *card);   /* gunits.c */

static uint8_t circle_hook(void *card, int16_t code, void *a3, void *a4)
{
    if (code == 20 || code == 21) {
        int16_t pos = *(int16_t *)((uint8_t *)card + 0x10);
        uint8_t r = pos == (code == 20 ? 5 : 6) ? circle_orig(card, 5, a3, a4) : 0;  /* + back-row RC check */
        GUARDED("circle log", log_change("circle", *(uint32_t *)card, code, pos, r));   /* record +0 = card id */
        return r;
    }
    if (code == 22) {   /* v10.6.126 gunits.c: face down in the G zone, first such copy, while a G guard is asked for */
        uint8_t *live = *(uint8_t **)((uint8_t *)card + 0xD0);
        return *(int16_t *)((uint8_t *)card + 0x10) == 0x12 && live && !(*(uint32_t *)(live + 0x5C) & 2) && gunit_first_face_down(live);
    }
    return circle_orig(card, code, a3, a4);
}

/* ---- dynamic number 130 ---------------------------------------------------------------------- */

typedef int (*ResolveFn)(void *ctx, int value, void *a3, void *a4);
static ResolveFn resolve_orig;

static int count_rearguards_with_part(void *ctx, int part)
{
    static uint8_t q[0x700];
    uint8_t *g = *(uint8_t **)RVA(0x140bfd220);
    void *name;
    int n;
    if (!g || *(int32_t *)(g + 0x94001c) <= part) return 0;
    name = (*(void ***)(g + 0x940028))[part];
    cq_init(q);
    *(uint16_t *)q = *(uint16_t *)((uint8_t *)ctx + 4);
    cq_zone(q, 3, -1);                  /* rear-guard circles */
    cq_name(q, 2, 2, name, 0, 0);       /* card name contains the part */
    n = cq_count(q);
    return n;
}

/* 131+: cards with the same name as card id X in one of your zones (query zone numbers); 132 = 10000 x
 * the game's 113 (cards discarded for this cost) for "{SHIELD}10000 for each card discarded". */
typedef const wchar_t *(*CardNameFn)(uint32_t *id);
static CardNameFn card_name_of;
/* face_up: only face-up cards (the selector's zone low 2 sets query +0x602, 0x1400b5f50 case 2); query zone 0x10 =
 * G zone (selector zone high 0x47, 0x1400b8980) */
static const struct { int value, zone; uint32_t card; int face_up; } named_counts[] = {
    {131, 0x2A, 8850, 0},       /* "Toys Are Made for Children" (DZ-BT09/050) in your order zone */
    {141, 0x10, 18201, 1},      /* ModLoader dzbt12 (2026-10-28; the author's id since 10.6.161): face-up "Enma Stealth Rogue, Mujinlord" in your G zone */
};

static int count_named(void *ctx, int zone, uint32_t card, int face_up)
{
    static uint8_t q[0x700];
    uint32_t id = card;
    cq_init(q);
    *(uint16_t *)q = *(uint16_t *)((uint8_t *)ctx + 4);
    cq_zone(q, zone, -1);
    cq_name(q, 2, 1, (void *)card_name_of(&id), 0, 0);
    if (face_up) q[0x602] = 1;
    return cq_count(q);
}

static int resolve_hook(void *ctx, int value, void *a3, void *a4)
{
    size_t i;
    for (i = 0; i < sizeof named_counts / sizeof named_counts[0]; i++)
        if (value == named_counts[i].value) {
            int n = 0;
            GUARDED("number 131+", n = count_named(ctx, named_counts[i].zone, named_counts[i].card,
                                                    named_counts[i].face_up));
            return n;
        }
    if (value == 132) return 10000 * resolve_orig(ctx, 113, a3, a4);
    if (value == 133) return 0;   /* v10.6.11: the legion power is a rule (status 141); Daikaiser's old CONT row adds 0 */
    if (value == 134) return mk_number(ctx);   /* 5000 x Bomb markers on your opponent's circles */
    if (value == 139 || value == 140) return e3_number(ctx, value);   /* v10.6.7 E3: cards paid for this cost (x5000) */
    if (value == 137) return e2_number(ctx, value);   /* v10.6.7 E2: position of the circle chosen in this ability */
    if (value == 149 || value == 160 || value == 161) return bt11e3_number(ctx, value);   /* DZ-BT11 E3 */
    if (value == 147 || value == 148) return b11e2_number(ctx, value);   /* DZ-BT11 E2: your energy / cards chosen */
    if (value >= 185 && value <= 189) return lbt02_e4_number(ctx, value);   /* DZ-LBT02 E4: 185 original Shield of the card discarded for this cost */
    if (value == 227) return dzbt12_e4_number(ctx, value);   /* DZ-BT12 E4: cards paid for costs[0] with the game's cost weight (Fuamnach = 2) */
    if (value == 197 || value == 198 || value == 205 || value == 206) return collab_qq_number(ctx, value);   /* COLLAB QQ: memory pairs x5000 / drop x2000 / retired unit's power / your vanguard's grade */
    if (value == 130) {
        int n = count_rearguards_with_part(ctx, 184);
        elog("dynamic 130 (Nebula Knight rear-guards) = %d", n);
        return n;
    }
    if (value >= 99 && value <= 129) return dzbt11_e4_counted_number(ctx, value, a3, a4);   /* DZ-BT11 E4: soul-locked cards still count */
    return resolve_orig(ctx, value, a3, a4);
}

/* ---- trigger events (v2) ----------------------------------------------------------------------
 * The trigger loop (0x1400b04f0) matches a trigger's event LOW word against the fired event and
 * calls the per-event dispatcher 0x1402d5280(self, trig, ev, extra, list); trig = &trigger.card
 * (+0xC event, +0xE event high half, +0x10 grade, +0x14 filters). Events above 466 take the
 * dispatcher's default (match) and queue normally, so new events only need firing.
 *   470  this unit became [Mental Pollution] during your turn (fired by the status-append hook)
 *   475  your opponent discarded from hand by your card's ability during your ride phase
 *   476  beginning of your drive step
 *   477  this card was Soul Blasted for the cost of your card's ability (checked here: this card)
 *   high half 0x101 on any event: AND "the event card (extra) is your opponent's"
 *   high half 0x102 on any event: AND "by this unit's ability" (the resolving ability's card is this
 *                                card; e.g. 333 "your opponent's unit is retired from GC")
 *   high half 0x103 on any event: AND "the event card (extra) is another card than this card" (v10.6.94; the two live
 *                                cards are compared, so it does not depend on the event record still being current:
 *                                a step condition on zone 0x2e0006 reads the event card through the ability store
 *                                in mode 2 = record version == live version, 0x1400b35aa -> 0x1400b2610)
 *   high half 0x104 on any event: 0x103 AND "this card is face up" (card +0x5C bit 1; for abilities of cards in
 *                                the damage zone: BT13/009 Emergency Celestial, Danielle on 391, the game's
 *                                "a card is put into your damage zone, this one too") */
typedef uint8_t (*DispFn)(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);
typedef uint8_t (*SubjFn)(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list);
static DispFn disp_orig;
static SubjFn subj_this_card;

static void *current_source(void)                   /* FightCard of the resolving ability, or NULL */
{
    uint8_t *g = game();
    return g ? LIVE(EFFECT_SRC(g)) : NULL;
}

static void unlock_note(uint8_t *self, uint8_t *extra);          /* v10.6.52, unlocktarget.c */
static uint8_t disp_hook(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint16_t hi = trig ? *(uint16_t *)(trig + 0xE) : 0;
    if (ev == 483)                               /* v10.6.73: this unit performed Legion (legion.c); v10.6.74: before the E1
                                                    range below, which swallowed it (dzbt10_e1_dispatch answers 0 to 483) */
        return subj_this_card(self, trig, extra, list);
    if (ev >= 480 && ev <= 489)                  /* DZ-BT10 E1 (dzbt10_e1.c) */
        return dzbt10_e1_dispatch(self, trig, ev, extra, list);
    if (ev >= 540 && ev <= 549) return dzbt11_e1_dispatch(self, trig, ev, extra, list);   /* DZ-BT11 E1 */
    if (ev >= 580 && ev <= 589) return dzbt11_e5_dispatch(self, trig, ev, extra, list);   /* DZ-BT11 E5 */
    if (ev >= 590 && ev <= 599) return bt12_e1_dispatch(self, trig, ev, extra, list);   /* v10.6.44 BT12 E1 */
    if (ev >= 610 && ev <= 619) return lbt02_e2_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E2 */
    if (ev >= 700 && ev <= 709) return dzbt12_e1_dispatch(self, trig, ev, extra, list);   /* DZ-BT12 E1: 700 put as an Arma gauge by [Arma Arms] */
    if (ev >= 665 && ev <= 679) return collab_qq_dispatch(self, trig, ev, extra, list);   /* COLLAB QQ: 665 beginning of your turn, 666 / 667 attack did not hit */
    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */
    if (ev >= 650 && ev <= 664) return cmk_dispatch(self, trig, ev, extra, list);   /* COLLAB MK: 650 this Attack is used, 651 you get this crest */
    if (ev >= 680 && ev <= 694) return collab_lb_dispatch(self, trig, ev, extra, list);   /* COLLAB LB: 680 this crest is put during your ride phase */
    if ((ev >= 905 && ev <= 907) || ev == 910) return otherev_dispatch(self, trig, ev, extra, list);   /* v10.6.92 ours (otherev.c); 910 v10.6.100 */
    if (ev == 911) return gbt01_dispatch(self, extra);                                  /* v10.6.152 ours (gbt01.c) */
    if (ev == 912) return subj_this_card(self, trig, extra, list);                     /* v10.6.158 gpower.c: this unit's power up */
    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* v10.6.158 gbt01.c: your RG to your deck by your card (installed from v10.6.199) */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (ev == 915) return subj_this_card(self, trig, extra, list);                     /* gc1.c: this unit becomes engorged */
#endif
    if (ev == 908) return legion_vg_dispatch(self, extra);                              /* v10.6.95 ours (legion.c) */
    if (ev == 909) return delete_dispatch(self, extra);                                 /* v10.6.95 ours (delete.c) */
    if (ev >= 900 && ev <= 909) return oppbind_dispatch(self, trig, ev, extra, list);   /* v10.6.91 ours (oppbind.c) */
    if (ev >= 560 && ev <= 569) return bt11e3_dispatch(self, trig, ev, extra, list);   /* DZ-BT11 E3 */
    if (ev >= 550 && ev <= 559) return b11e2_dispatch(self, trig, ev, extra, list);   /* DZ-BT11 E2 */
    if (ev == 477)
        return subj_this_card(self, trig, extra, list);
    if (ev == 470) {                              /* became [Mental Pollution] during your turn */
        uint8_t *g = game();
        if (!g || TURN_PLAYER(g) != OWNER(self)) return 0;
        return subj_this_card(self, trig, extra, list);
    }
    if (hi >= 0x100 && hi < 0x200) {
        uint8_t r;
        *(uint16_t *)(trig + 0xE) = 0;           /* the base event sees a plain trigger */
        r = disp_orig(self, trig, ev, extra, list);
        *(uint16_t *)(trig + 0xE) = hi;
        GUARDED("trigger marker", {
            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);
            if (hi == 0x110) r = r && bt17_marker_column(self, extra);   /* v10.6.127: opponent's card from this unit's column (bt17.c) */
            if (hi == 0x111) r = r && approxfix_marker_front(self, extra);   /* v10.6.138: opponent's front-row card, your turn (approxfix.c) */
            if (ev == 242 && hi == 0x101) {  /* v10.6.61: both users (BT13/007, 081) say "During your opponent's end phase"; */
                uint8_t *g = game();         /* an unlock by an ability in the opponent's main phase matched too (user) */
                r = r && g && PHASE(g) == 6 && TURN_PLAYER(g) != OWNER(self);
            }
            if (ev == 242)                   /* v10.6.50: Chaos Breaker, Palladium: did the unlock reach them? */
                elog("event 242 for card %u, unlocked card %u (phase %d): %s", self ? *(uint32_t *)self : 0,
                     extra ? *(uint32_t *)extra : 0, game() ? PHASE(game()) : -1, r ? "matches" : "no");
            if (ev == 242 && r) unlock_note(self, extra);
            if (hi == 0x102) r = r && LIVE(self) && current_source() == LIVE(self);
            if (hi == 0x103 || hi == 0x104)      /* v10.6.94: another card */
                r = r && extra && LIVE(extra) && LIVE(self) && LIVE(extra) != LIVE(self);
            if (hi == 0x104) r = r && (*(uint32_t *)((uint8_t *)LIVE(self) + 0x5C) & 2) != 0;
            if (hi == 0x10F) r = r && collab_qq_marker(self, extra);   /* COLLAB QQ: the event card is your vanguard, by your card's ability */
        })
        return r;
    }
    if (ev == 325) {                             /* v6 diagnostics: Sparkling Bunny's "same column stood" */
        uint8_t r = disp_orig(self, trig, ev, extra, list);
        GUARDED("event 325 log", {
            uint32_t id = self ? *(uint32_t *)self : 0;          /* record +0 = card id */
            if (id >= 8721 && id < 12000)
                elog("event 325 for card %u (pos %d), stood card %u (pos %d): %s", id, self ? POS(self) : -1,
                     extra ? *(uint32_t *)extra : 0, extra ? POS(extra) : -1, r ? "matches" : "no");
        })
        return r;
    }
    return disp_orig(self, trig, ev, extra, list);
}

/* v10.6.56: one ride, one trigger (CR 11.9.3). Marche Fleur, Lianorn Vivace (D-BT13/014 #0, FFR14, SEC05) has two
 * triggers joined by OR: 277 "placed by riding from a unit in the {i:35} state" and 4 "placed by riding from" with the
 * filters "a different card name" + "Lianorn". The ride act (FightActRide update 0x14033be60) fires them as two events:
 * state 7 -> vanguard_placed_events fires 277 (0x140315c4a, card_state_35 of the ridden unit), state 8 fires 4
 * (0x14033b1aa, list = the ridden unit). A ridden unit that is both (Bandmaster of Blooming Dreams, Lianorn Traumend
 * DZ-BT11/013: "Lianorn", always in the state on VC) triggered the ability twice = draw 2. The trigger loop 0x1400b04f0
 * (FightTableAbility vf 0xE0: ORs ONE ability's triggers for ONE event, args ability, event, self, event-card copy,
 * list) is wrapped: a 277 match notes the ability and the placed card (live card of the event record); the next event
 * 4 for that ability clears the note and does not match if it is the same placed card. 277 is only fired by a ride
 * and only Vivace uses it, so nothing else changes. */
#define EV_RIDE_FROM         4
#define EV_RIDE_FROM_UNISON  277
typedef uint8_t (*TLoopFn)(uint8_t *ability, uint16_t ev, uint8_t *self, uint8_t *extra, void *list);
static TLoopFn tloop_orig;
static struct { void *ability, *card; } g_ud_ride;
static int g_ud_ride_logs;

/* r = the game's result for this ability and event; returns the result to use */
static uint8_t ud_ride_once(void *ability, uint16_t ev, uint8_t *extra, uint8_t r)
{
    void *card = extra ? LIVE(extra) : NULL;
    if (ev == EV_RIDE_FROM_UNISON) {
        if (r && ability && card) { g_ud_ride.ability = ability; g_ud_ride.card = card; }
        return r;
    }
    if (ev == EV_RIDE_FROM && ability && ability == g_ud_ride.ability) {
        int same = card && card == g_ud_ride.card;
        g_ud_ride.ability = g_ud_ride.card = NULL;
        if (r && same) {
            if (g_ud_ride_logs < 50) {
                g_ud_ride_logs++;
                elog("ride: card %u already triggered by 277 ({i:35} state), event 4 not again",
                     extra ? *(uint32_t *)extra : 0);
            }
            return 0;
        }
    }
    return r;
}

static uint8_t tloop_hook(uint8_t *ability, uint16_t ev, uint8_t *self, uint8_t *extra, void *list)
{
    uint8_t r = tloop_orig(ability, ev, self, extra, list);
    if (ev == EV_RIDE_FROM || ev == EV_RIDE_FROM_UNISON)
        GUARDED("ride trigger once", r = ud_ride_once(ability, ev, extra, r));
    if (r) GUARDED("look-back conditions", r = lb_trigger_check(ability, ev, self, r));   /* v10.6.142 lookback.c */
    return r;
}

/* 476: FightBtlDriveStep update (vtable slot 38). State 0 only moves to state 1, whose check
 * timing resolves triggers before the first drive check. +0x194 = the attacking player. */
typedef uint64_t (*ActFn)(uint8_t *act);
static ActFn drive_orig, discard_orig, sb_orig;

static uint64_t drive_hook(uint8_t *o)
{
    GUARDED("drive step", {
        int st = o[0x11C] ? *(int32_t *)(o + 0x114) : *(int32_t *)(o + 0x110);
        if (st == 0) fire_empty(ACT_PLAYER(o), 476);
    })
    DG(dg_drive(o));
    return drive_orig(o);
}

/* 475: FightActDiscard execute (runs once per discard act). Fired to the resolving ability's
 * owner once per act, if a card left the OTHER player's hand during the owner's ride phase. */
static uint64_t discard_hook(uint8_t *act)
{
    uint8_t *g = NULL;
    uint16_t me = 0;
    int ok = 0;
    uint64_t r;
    GUARDED("discard (before)", {
        g = game();
        ok = g && LIVE(EFFECT_SRC(g)) && *(void **)EFFECT_CTX(g);
        if (ok) me = OWNER(EFFECT_SRC(g));
    })
    r = discard_orig(act);
    GUARDED("discard", {
        if (ok && TURN_PLAYER(g) == me && PHASE(g) == 3) {
            int i, n = ACT_COUNT(act);
            uint8_t *c = ACT_CARDS(act);
            for (i = 0; i < n; i++, c += REC_SIZE)
                if (PREV_POS(c) == 9 && OWNER(c) != me) {
                    fire_event(me, 475, c);
                    break;
                }
        }
    })
    return r;
}

/* 477: FightActSoulBlast execute (runs once per Soul Blast act). Like the game's 385 (same list,
 * same arguments) but for any ability of a card of the same player, not only the vanguard's. */
static uint64_t sb_hook(uint8_t *act)
{
    uint64_t r = sb_orig(act);
    GUARDED("soul blast", {
        uint8_t *g = game();
        if (g && (ACT_FLAGS(act) & 0x100) && LIVE(EFFECT_SRC(g))) {
            uint8_t src[0xBA0];
            int i, n = ACT_COUNT(act);
            uint8_t *c = ACT_CARDS(act);
            uint16_t owner = OWNER(EFFECT_SRC(g));
            rec_init(src, LIVE(EFFECT_SRC(g)));
            for (i = 0; i < n; i++, c += REC_SIZE)
                if (OWNER(c) == owner) fire_event_src(OWNER(c), 477, c, src);
        }
    })
    return r;
}

/* ---- effects, statuses, filters, rides (v2) ----------------------------------------------------
 * FightCard: +0xC player, +0x18 card id (bit 31 = flag), +0x68 status list (+0xC count, +0x18
 * entries of 0x2B8 bytes: +0x00 granting FightCard, +0x08 affected, +0x1C status kind). Status kinds
 * 7 "cannot be hit" and 43 conditional "cannot be hit" are only read by 0x140117df0. */
#define FC_PLAYER(c)   (*(uint16_t *)((uint8_t *)(c) + 0xC))
#define FC_ID(c)       (*(uint32_t *)((uint8_t *)(c) + 0x18) & 0x7FFFFFFFu)
#define STATUS_SIZE    0x2B8

typedef struct CardList { void *alloc; int32_t pad; int32_t count; int32_t cap; int32_t pad2; void **data; } CardList;
typedef void (*CollectFn)(void *query, CardList *out);
typedef void *(*AllocFn)(void);
static CollectFn cq_collect;
static AllocFn game_allocator;

/* Status kinds 7/43 granted by `granter` on any of its owner's units (VC, RC, GC) are turned into
 * kind 0 (no action maps to it, nothing reads it, it still expires normally). */
static int nullify_cannot_be_hit(void *granter)
{
    static uint8_t q[0x700];
    static void *buf[0xB8];
    CardList list;
    int i, k, n = 0;
    cq_init(q);
    *(uint16_t *)q = FC_PLAYER(granter);
    cq_zone(q, 2, -1);
    cq_zone(q, 3, -1);
    cq_zone(q, 4, -1);
    memset(&list, 0, sizeof list);
    list.alloc = game_allocator();
    list.cap = 0xB8;
    list.data = buf;
    cq_collect(q, &list);
    for (i = 0; i < list.count && i < 0xB8; i++) {
        uint8_t *sl = (uint8_t *)list.data[i] + 0x68;
        uint8_t *e = *(uint8_t **)(sl + 0x18);
        int cnt = *(int32_t *)(sl + 0xC);
        for (k = 0; k < cnt; k++, e += STATUS_SIZE) {
            int32_t kind = *(int32_t *)(e + 0x1C);
            if ((kind == 7 || kind == 43) && *(void **)e == granter) {
                *(int32_t *)(e + 0x1C) = 0;
                n++;
            }
        }
    }
    return n;
}

/* [Mental Pollution]: status kind 494 in the game's own status lists (outside eAdditionalKind 0..237,
 * so every kind switch in the game takes its default; it expires like any status). A card record
 * (0xB98) carries a status snapshot: +0x4C8 count (max 0x48), +0x4D0 entries of 0x18 {u8 active,
 * i32 kind @+4}. Filter type 100: value 1 in MP, 0 not in MP, 2 in MP or on VC. */
#define K_MP 494
#define K_STRAY_GARDEN 495        /* v10.6.6: the World Stray Garden, on the player's own card (see the Stray Garden section) */
#define ACT_STRAY_GARDEN 445
static int card_has_mp(uint8_t *c)
{
    int i, n = *(int32_t *)(c + 0x74);
    uint8_t *d = *(uint8_t **)(c + 0x80);
    for (i = 0; i < n; i++, d += STATUS_SIZE)
        if (d[0x38] && *(int32_t *)(d + 0x1C) == K_MP) return 1;
    return 0;
}
static int rec_has_mp(uint8_t *r)
{
    int i, n = *(int32_t *)(r + 0x4C8);
    if (n > 0x48) n = 0x48;
    for (i = 0; i < n; i++)
        if (r[0x4D0 + i * 0x18] && *(int32_t *)(r + 0x4D0 + i * 0x18 + 4) == K_MP) return 1;
    return LIVE(r) && card_has_mp((uint8_t *)LIVE(r));
}
static int mp_match(int mp, int on_vc, int32_t v) { return v == 0 ? !mp : v == 2 ? (mp || on_vc) : mp; }

/* "One of your vanguards" for filter 100 value 2 (v5). The zone is live card +0x20 (card_zone 0x140116890,
 * 1 = VC), copied to record +0x10 (POS) by record_fill; v2-v4 read live +0x10 / record +0x0A, which are
 * something else, so the vanguard never passed (Malwyrm, Sybilt could not stand itself). An attached unit
 * (flag 0x2000: Silhouette arms) sits in the VC zone but is not a vanguard; since v9 a D-Legion mate is. */
#define CARD_ZONE(c)   (*(uint16_t *)((uint8_t *)(c) + 0x20))
#define CARD_FLAGS(c)  (*(uint32_t *)((uint8_t *)(c) + 0x5C))
#define REC_FLAGS(r)   (*(uint32_t *)((uint8_t *)(r) + 0x320))   /* card +0x5C, copied by record_fill */
static int card_on_vc(uint8_t *c) { return CARD_ZONE(c) == 1 && (!(CARD_FLAGS(c) & 0x2000) || dl_active_mate(c)); }
static int rec_on_vc(uint8_t *r)
{
    return POS(r) == 1 && (!(REC_FLAGS(r) & 0x2000) || (LIVE(r) && dl_active_mate((uint8_t *)LIVE(r))));
}

/* Effect dispatcher 0x1402f5140(exec, a, b, c, row, effect, targets, additional) -> act (NULL = nothing
 * queued, as for unknown actions). New actions:
 *   430  the targets become [Mental Pollution] (status 494; duration as in the row, 1 = until end of turn)
 *   440  the targets' effects with "cannot be hit" are nullified (Daikaiser) */
typedef void *(*EffFn)(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);
typedef void *(*StatusApplyFn)(void *x, uint16_t a, void *targets, void *records);
static EffFn eff_orig;
static uint16_t opp_look_player(const uint8_t *eff, uint16_t a);   /* donor v10.6.28, opplook.c */
static StatusApplyFn status_apply;

static void unlock_fill_targets(uint8_t *eff, uint8_t *targets);   /* v10.6.52, unlocktarget.c */
static void *eff_hook(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;
    GUARDED("COLLAB MK effect seen", cmk_effect_seen());   /* COLLAB MK v10.6.98: an Attack card's use resolves once (condition 1213) */
    GUARDED("autoplay effect log", ap_effect(row, eff, targets, a));   /* v10.6.115: autoplay fights only */
    if (action == 15 || action == 242 || action == 174) GUARDED("unlock target", unlock_fill_targets(eff, targets));   /* 174: v10.6.94 */
    if (action == 71) GUARDED("intercept log", icept_effect(eff, targets));   /* v10.6.71 diagnostic */
    if (action == 900) { nounlock_effect(a); return NULL; }   /* v10.6.78: Omega Glendios, locked cards stay locked (nounlock.c) */
    if (action == 901) return win_begin(x, a, targets);       /* v10.6.87: you win the game (winaction.c); donor v10.6.123: after a finishing attack animation */
    if (action == 910) { extra_turn_effect(a); return NULL; } /* v10.6.149: you get an additional turn (extraturn.c) */
    if (action == 913) return geb01_effect(x, a, b, c, row, eff, targets, addl);
    if (action == 1966) { void *r4 = NULL; GUARDED("pr04 front-row original power (966)", r4 = pr04_front_orig_effect(x, a, b, c, row, eff, targets, addl)); return r4; }   /* ours pr04.c: VZ/001 */
    if (action == 914) { tleap_remember(); return NULL; }   /* v10.6.158: Time Leap remembers select 0 (tleap.c; installed from v10.6.199) */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (action == 915) return gc1_regard_effect(x, a, b, c, row, eff, targets, addl);   /* v10.6.158 gc1.c: regarded as the chosen card */
    if (action == 916) { gc1_lb5_note(targets); return NULL; }   /* v10.6.158 gc1.c: LB5 as LB4 while this unit is on the field */
    if (action == 918) return gc1_per_zone_effect(x, a, b, c, row, eff, targets, addl);   /* gc1.c: stat per card in a zone (Super 912) */
    if (action == 919) { gc1_engorge_effect(targets); return NULL; }   /* gc1.c: Engorge count + event 915 */
#endif
    if (action == 1948) { gu_heart_effect(targets); return NULL; }   /* 10.6.200 gunits.c: the chosen card is the G unit's heart (Stride onto Legion) */
    if (action == 902) { facedown_effect(targets); return NULL; }   /* v10.6.87: put on RC, not called (facedown.c) */
    if (action == 903) { redirect_effect(targets); return NULL; }   /* v10.6.88: the attacked unit changes (redirect.c) */
    if (action == 904) { oncebattle_mark(a, eff); return NULL; }    /* v10.6.91: slot used in this battle (oncebattle.c) */
    if (action == 909) { approxfix_mark(a, eff, targets); return NULL; }   /* v10.6.137: turn slot used (approxfix.c) */
    if (action == 905) { delete_effect(a, targets); return NULL; }
    if (action == 906) { bt17_stay_locked_effect(targets); return NULL; }   /* v10.6.127: chosen cards stay locked (bt17.c) */
    if (action == 908) { bt17_break_effect(a, targets); return NULL; }      /* v10.6.128: the opponent's Legion mate leaves (bt17.c) */
    if (action == 907) { bt17_null_check_effect(a); return NULL; }          /* v10.6.127: the next check's trigger effect is nullified (bt17.c) */  /* v10.6.95: delete the opponent's vanguards (delete.c) */
    if (action == 226 && eb09_nullify(targets)) return NULL;   /* v10.6.64: Nouvelle Vague nullifies the trigger effect (eb09.c) */
    if (action >= 591 && action <= 593) { GUARDED("COLLAB MK action", cmk_effect(action, a, eff, targets)); return NULL; }   /* COLLAB MK: use an Attack / attacked units */
    if (action == 594) return status_apply(x, a, targets, addl);   /* COLLAB MK: action 594 -> status 550 (set orders only by the crest) */
    if (action >= 605 && action <= 619) { int hq = 0; GUARDED("collab QQ action", hq = collab_qq_effect(action, a)); if (hq) return NULL; }   /* COLLAB QQ: 605 you win the game, 606 note the chosen unit's power */
    DG(dg_effect(row, eff, targets, addl));
    if (action == 560 || action == 561) { int h3 = 0; GUARDED("DZ-LBT02 E3 action", h3 = lbt02_e3_effect(action, eff, targets)); if (h3) return NULL; }   /* DZ-LBT02 E3 */
    if (action >= 670 && action <= 679) { int h4 = 0; GUARDED("DZ-BT12 E4 action", h4 = dzbt12_e4_effect(action, a, eff, targets)); if (h4) return NULL; }   /* DZ-BT12 E4: 670 next remove, 671 next [CB] of the original [ACT], 672 no bind of this name from the drop */
    if (action >= 620 && action <= 634) { int hl = 0; GUARDED("collab LB action", hl = collab_lb_effect(action, a, eff, targets)); if (hl) return NULL; }   /* COLLAB LB: action 620 */
    if (action >= 640 && action <= 649) { int h12 = 0; void *r12 = NULL; GUARDED("DZ-BT12 E1 action", h12 = dzbt12_e1_effect(action, x, a, c, eff, targets, &r12)); if (h12) return r12; }   /* DZ-BT12 E1: actions 640/641 (put as gauge) */
    if (action == 650 || action == 651) { int hz = 0; GUARDED("DZ-BT12 E2 action", hz = dzbt12_e2_effect(action, a, targets)); if (hz) return NULL; }   /* DZ-BT12 E2 */
    if (action >= 680 && action <= 689) { int h5 = 0; GUARDED("DZ-BT12 E5 action", h5 = dzbt12_e5_effect(action, a, eff, targets)); if (h5) return NULL; }   /* DZ-BT12 E5: action 680 (CONT power +N) */
    if (action == 31 || (action >= 500 && action <= 509)) { int h3 = 0; void *a3 = NULL; GUARDED("DZ-BT11 E3 action", a3 = bt11e3_effect(action, x, a, b, c, row, eff, targets, addl, &h3)); if (h3) return a3; }   /* DZ-BT11 E3 */
    if (action == 9) {                                  /* donor v10.6.28: the opponent looks at their own deck top */
        GUARDED("opponent look", a = opp_look_player(eff, a));
    }
    if (action == 520) {                                /* v10.6.40: the declared card (declare.c) */
        GUARDED("action 520", declare_effect(targets));
        return NULL;
    }
    if (action == 8) GUARDED("declare reveal", declare_note_reveal(targets));
    if (action == 443 || action == 444) {      /* remove Bomb markers (markers.c) */
        void *act = NULL;
        GUARDED("action 443", act = mk_remove(x, a, b, c, row, eff, targets, addl));
        return act;
    }
    if (action == 441 || action == 442) {
        int handled = 0;
        void *act = NULL;
        GUARDED("D-Legion action", act = dl_effect(action, x, a, b, c, row, eff, targets, addl, &handled));
        if (handled) return act;
    }
    if (action == 430 || action == ACT_STRAY_GARDEN || action == 450 || e4_status_kind(action))   /* (450 E2, 458 E4: v10.6.7) the generic status case, as for the game's {i:35}/{i:40}
                                                          states and its Worlds (actions 34/35) */
        return status_apply(x, a, targets, addl);
    if (e3_status_action(action))                      /* v10.6.7 E3: action 454 -> status 500 ([EB] reduction) */
        return status_apply(x, a, targets, addl);
    if (dzbt11_e4_status_kind(action) > 0) return status_apply(x, a, targets, addl);   /* DZ-BT11 E4: actions 510/511 -> statuses 514/515 */
    if (dzbt11_e4_effect(action, targets)) return NULL;   /* DZ-BT11 E4: action 512 (AUTO abilities do not activate this turn) */
    { void *b11r = NULL; if (b11e2_effect(action, targets, &b11r)) return b11r; }   /* DZ-BT11 E2: actions 4 (Prison call) / 492 */
    if (b11e2_status_action(action)) return status_apply(x, a, targets, addl);   /* DZ-BT11 E2: actions 490/491 */
    if (lbt02_e4_status_kind(action) > 0) return status_apply(x, a, targets, addl);   /* DZ-LBT02 E4: action 570 -> status 538 */
    if (action == 440) {
        GUARDED("action 440", {
            int i, n = targets ? *(int32_t *)(targets + 0xC) : 0;
            void **d = targets ? *(void ***)(targets + 0x18) : NULL;
            for (i = 0; i < n; i++)
                if (d[i]) elog("action 440: nullified %d cannot-be-hit effect(s) of card %u",
                               nullify_cannot_be_hit(d[i]), FC_ID(d[i]));
        })
        return NULL;
    }
    if (action == 530) {                                /* v10.6.44: repeat from step `amount` (bt12_e1.c) */
        GUARDED("action 530", b12_repeat_request(eff));
        return NULL;
    }
    if (action == 188)                                  /* v10.6.64: "the drive becomes N" as a set value (legiondrive.c) */
        GUARDED("drive becomes N (note)", ld_note_effect(eff, targets, addl));
    return eff_orig(x, a, b, c, row, eff, targets, addl);
}

/* Action -> status kind (0x1402f6460, replaced): the game's table has no bound and only covers actions
 * up to 0x1A6; new actions map to -1 ("no status", like draw or retire). */
static int32_t status_of_effect(uint8_t *eff)
{
    int16_t a;
    if (!eff) return 0;
    a = *(int16_t *)(eff + 0x68);
    if (a == 430) return K_MP;
    if (a == ACT_STRAY_GARDEN) return K_STRAY_GARDEN;   /* v10.6.6; a CONT builds its statuses only through here */
    if (e3_status_of_action(a) >= 0) return e3_status_of_action(a);   /* v10.6.7 E3: 454 -> 500 */
    if (e4_status_kind(a)) return e4_status_kind(a);    /* DZ-BT10 E4: 458 -> 504 */
    if (a == 450) return 498;                          /* v10.6.7 E2: the chosen RC (dzbt10_e2.c) */
    if (bt11e3_status_kind(a)) return bt11e3_status_kind(a);   /* DZ-BT11 E3: 503 -> 512, 501 -> 513 */
    if (dzbt11_e4_status_kind(a) > 0) return dzbt11_e4_status_kind(a);   /* DZ-BT11 E4: 510 -> 514, 511 -> 515 */
    if (b11e2_status_of_action(a) >= 0) return b11e2_status_of_action(a);   /* DZ-BT11 E2: 490 -> 510, 491 -> 511 */
    if (lbt02_e4_status_kind(a) > 0) return lbt02_e4_status_kind(a);   /* DZ-LBT02 E4: 570 -> 538 */
    if (a == 594) return 550;   /* COLLAB MK: 594 -> 550 */
    return (a < 0 || a > 0x1A6) ? -1 : ((int32_t *)RVA(0x140802920))[a];
}

/* 470 "this unit became [Mental Pollution] during your turn": fired from the status-append executor
 * 0x14032ae00(act) after the game appended the records (act +0x1A0 card, records +0x1B4 count /
 * +0x1C0 data), like the game's own per-kind events. */
typedef uint16_t (*OwnerFn)(void *card);
static OwnerFn card_owner;
static ActFn append_exec_orig;

static uint64_t append_exec_hook(uint8_t *act)
{
    void *card = NULL;
    int mp = 0;
    uint64_t r;
    GUARDED("status append (before)", {
        int i, n = *(int32_t *)(act + 0x1B4);
        uint8_t *recs = *(uint8_t **)(act + 0x1C0);
        for (i = 0; i < n; i++)
            if (*(int32_t *)(recs + i * STATUS_SIZE + 0x1C) == K_MP) mp = 1;
        card = *(void **)(act + 0x1A0);
    })
    GUARDED("DZ-BT11 E3 critical history", bt11e3_status_append(act));   /* DZ-BT11 E3 */
    r = append_exec_orig(act);
    GUARDED("G-EB01 event 912", gpower_status_appended(act));   /* v10.6.158 gpower.c */
    DG(dg_append(act));
    GUARDED("D-Legion statuses", if (card) dl_mark_statuses((uint8_t *)card));
    GUARDED("status append", {
        if (mp && card) {
            uint8_t rec[0xBA0];
            rec_init(rec, card);
            fire_event(card_owner(card), 470, rec);
        }
    })
    return r;
}

/* Filter type 100 everywhere: card-record pairs (trigger and history filters, 0x1400b1e20), query pairs
 * (selects, conditions, effect targets: builder 0x1400b9060 -> criterion 100 -> evaluator 0x14011cb70). */
typedef uint8_t (*RecPairFn)(uint8_t *rec, int16_t type, int32_t value);
typedef void (*PairBuildFn)(uint8_t *pair, void *query);
typedef void (*AddCritFn)(void *query, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag);
typedef uint8_t (*CritEvalFn)(void *query, uint8_t *card, int32_t *crit);
static RecPairFn recpair_orig;
static PairBuildFn pairbuild_orig;
static AddCritFn add_criterion;
static CritEvalFn criteval_orig;

static uint8_t recpair_hook(uint8_t *rec, int16_t type, int32_t value)
{
    if (type == 100) {
        uint8_t r = 0;
        GUARDED("filter 100 (record)", r = (uint8_t)mp_match(rec_has_mp(rec), rec_on_vc(rec), value));
        return r;
    }
    if (type == 114) return b11e2_rec_filter(rec, value);   /* DZ-BT11 E2 */
    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */
    if (type == 900) return bt17_behind_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.135 ours (bt17.c): a unit behind it */
    if (type == 901 || type == 902) return approxfix_filter(rec ? LIVE(rec) : NULL, type, value);   /* v10.6.138 ours (approxfix.c) */
    if (type == 903) return gbt01_filter(rec ? LIVE(rec) : NULL, type, value);   /* v10.6.152 ours (gbt01.c) */
    if (type == 906) return gc1_rec_filter(rec, value);   /* v10.6.158 gc1.c: previous position row (trigger filter) */
    if (type == 909) return gc1_legion_filter(rec ? LIVE(rec) : NULL);   /* v10.6.158 gc1.c: has a Legion ACT */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (type == 907) return gc1_pos_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.158 gc1.c: position mask */
    if (type == 908) return gc1_prev_mask_filter(rec, value);   /* v10.6.158 gc1.c: previous position mask (trigger filter) */
    if (type == 910) return gc1_vc_name_filter(rec ? LIVE(rec) : NULL);   /* v10.6.158 gc1.c: same name as a unit on your VC */
    if (type == 911) return gc1_face_down_filter(rec ? LIVE(rec) : NULL);   /* v10.6.158 gc1.c: face down */
    if (type == 912) return gc1_rest_filter(rec ? LIVE(rec) : NULL, value);   /* gc1.c: {REST} (1) / {STAND} (0) */
#endif
    if (type == 905) return tleap_filter(rec ? LIVE(rec) : NULL);   /* v10.6.158 ours (tleap.c) */
    if (type == 170) return lbt02_e5_rec_filter(rec, value);   /* DZ-LBT02 E5: filter 170 (clan icon) */
    if (type == 175) return cmk_rec_filter(rec, value);   /* COLLAB MK: filter 175 (Attack card) */
    if (type >= 185 && type <= 187) return collab_lb_rec_filter(rec, type, value);   /* COLLAB LB: filters 185-187 */
    if (type == 198 || type == 200) return dzbt12_e3_rec_filter(rec, type, value);   /* DZ-BT12 E3: filters 198 / 200 on records */
    return recpair_orig(rec, type, value);
}
static void add_order_zone_names(uint8_t *pair, void *query);

static void pairbuild_hook(uint8_t *pair, void *query)
{
    if (dzbt11_e4_pair(pair, query)) return;   /* DZ-BT11 E4: filter 122 (has Boost) */
    if (lbt02_e5_pair(pair, query)) return;   /* DZ-LBT02 E5: filter 170 (clan icon) */
    if (*(int16_t *)pair == 175) { add_criterion(query, 175, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* COLLAB MK: filter 175 */
    if (*(int16_t *)pair == 190) { add_criterion(query, 190, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* DZ-BT12 E1: filter 190 */
    if (collab_lb_pair(pair, query)) return;   /* COLLAB LB: filters 185-187 */
    if (dzbt12_e3_pair(pair, query)) return;   /* DZ-BT12 E3: filters 198-200 */
    if (dzbt12_e5_pair(pair, query)) return;   /* DZ-BT12 E5: filter 206 (placed from drop by a named card) */
    if (*(int16_t *)pair == 114) { add_criterion(query, 114, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* DZ-BT11 E2 */
    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */
    if (*(int16_t *)pair == 900) { add_criterion(query, 900, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.135 ours (bt17.c) */
    if (*(int16_t *)pair == 901 || *(int16_t *)pair == 902) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.138 ours (approxfix.c) */
    if (*(int16_t *)pair == 903) { add_criterion(query, 903, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.152 ours (gbt01.c) */
    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.158 ours (tleap.c) */
    if (*(int16_t *)pair == 909) { add_criterion(query, 909, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.198 gc1_live.c: has a Legion ACT */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (*(int16_t *)pair == 907) { add_criterion(query, 907, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.158 gc1.c */
    if (*(int16_t *)pair == 904) { add_criterion(query, 904, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.158 gc1.c */
    if (*(int16_t *)pair == 910 || *(int16_t *)pair == 911 || *(int16_t *)pair == 912) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.158 gc1.c */
#endif
    if (*(int16_t *)pair == 140) { add_criterion(query, 140, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.60 retire batch */
    if (*(int16_t *)pair == 100) {
        add_criterion(query, 100, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
        return;
    }
    if (*(int16_t *)pair == 105) {
        GUARDED("filter 105", add_order_zone_names(pair, query));
        return;
    }
    pairbuild_orig(pair, query);
}
static uint8_t criteval_hook(void *query, uint8_t *card, int32_t *crit)
{
    if (crit && crit[0] == 122) return dzbt11_e4_crit(card, crit);   /* DZ-BT11 E4: filter 122 (has Boost) */
    if (crit && crit[0] == 190) return dzbt12_e1_crit(query, card, crit);   /* DZ-BT12 E1: filter 190 (gauge-linked with this card) */
    if (crit && crit[0] == 114) return b11e2_card_filter(card, crit[2]);   /* DZ-BT11 E2 */
    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */
    if (crit && crit[0] == 900) return bt17_behind_filter(card, crit[2]);   /* v10.6.135 ours (bt17.c) */
    if (crit && (crit[0] == 901 || crit[0] == 902)) return approxfix_filter(card, crit[0], crit[2]);   /* v10.6.138 ours (approxfix.c) */
    if (crit && crit[0] == 903) return gbt01_filter(card, crit[0], crit[2]);   /* v10.6.152 ours (gbt01.c) */
    if (crit && crit[0] == 905) return tleap_filter(card);   /* v10.6.158 ours (tleap.c) */
    if (crit && crit[0] == 909) return gc1_legion_filter(card);   /* v10.6.158 gc1.c */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (crit && crit[0] == 907) return gc1_pos_filter(card, crit[2]);   /* v10.6.158 gc1.c */
    if (crit && crit[0] == 904) return gc1_grade_rel_filter(card, crit[2]);   /* v10.6.158 gc1.c */
    if (crit && crit[0] == 910) return gc1_vc_name_filter(card);   /* v10.6.158 gc1.c */
    if (crit && crit[0] == 911) return gc1_face_down_filter(card);   /* v10.6.158 gc1.c */
    if (crit && crit[0] == 912) return gc1_rest_filter(card, crit[2]);   /* gc1.c: {REST} / {STAND} */
#endif
    if (crit && crit[0] == 170) return lbt02_e5_crit(card, crit);   /* DZ-LBT02 E5: filter 170 (clan icon) */
    if (crit && crit[0] == 175) return cmk_crit(card, crit[2]);   /* COLLAB MK: filter 175 (Attack card) */
    if (crit && crit[0] >= 185 && crit[0] <= 187) return collab_lb_crit(card, crit);   /* COLLAB LB: filters 185-187 */
    if (crit && crit[0] >= 198 && crit[0] <= 200) return dzbt12_e3_crit(query, card, crit);   /* DZ-BT12 E3: filters 198-200 */
    if (crit && crit[0] == 206) return dzbt12_e5_crit(card, crit);   /* DZ-BT12 E5: filter 206 */
    if (crit && crit[0] == 140) {   /* v10.6.60: retired together with the triggering card (retirebatch.c) */
        uint8_t r = 0;
        GUARDED("filter 140", r = rb_match(card, crit[2]));
        return r;
    }
    if (crit && crit[0] == 100) {
        uint8_t r = 0;
        GUARDED("filter 100 (query)", r = card && mp_match(card_has_mp(card), card_on_vc(card), crit[2]));
        return r;
    }
    return criteval_orig(query, card, crit);
}

/* Trigger-type filter (filter 17 -> 0x140277ab0(card data, value)): value | 0x8000 = NOT that type,
 * e.g. 0x8005 = "other than [Over]". */
typedef uint8_t (*TrigTypeFn)(void *data, int32_t value);
static TrigTypeFn trigtype_orig;
static int status_replaced;

static uint8_t trigtype_hook(void *data, int32_t value)
{
    if (value & 0x8000) return !trigtype_orig(data, value & 0x7FFF);
    return trigtype_orig(data, value);
}

/* Card-level ride check 0x1401151e0(card, vanguard info, by an effect): every ride (ride phase, ride
 * deck, persona ride, by any effect) passes here. Cards listed below can only be ridden while their
 * own ability resolves ("This card cannot be ridden other than by this card's ability"). */
typedef uint8_t (*RideFn)(void *card, void *vg, uint8_t by_effect);
static RideFn ride_orig;
/* DZ-BT09/010 Ultimate Regalia of Almighty, Minerva and her high-rarity printings (v8: FFR10, SR22, SEC04;
 * ids fixed by cards/dz_bt09/_data/make_printings.py) */
static const uint32_t own_ride_only[] = {8810, 9110, 9222, 9304};

static uint8_t ride_hook(void *card, void *vg, uint8_t by_effect)
{
    uint8_t r = ride_orig(card, vg, by_effect);
    GUARDED("ride check", {
        size_t i;
        if (r && card)
            for (i = 0; i < sizeof own_ride_only / sizeof own_ride_only[0]; i++)
                if (FC_ID(card) == own_ride_only[i] && current_source() != card) r = 0;
    })
    GUARDED("ride check (DZ-BT11 E4)", r = dzbt11_e4_ride(card, r));   /* DZ-BT11 E4: EX01 rides only by 9054's ability */
    GUARDED("ride lock (COLLAB MK)", r = cmk_ride(card, r));   /* COLLAB MK: collab crests, only cards of their race can be ridden */
    return r;
}

/* ---- "this turn" history additions (v2) ---------------------------------------------------------
 * Every history record goes through 0x140150670(list, rec): turn lists hist+0x10+0x28*p, ability store
 * hist+0x2540, store B hist+0xD28 (hist = game+0x6B0). Records (0xBD8): +0 u16 type, +8 source card copy
 * (+0xC owner, +0xD8 live), +0xBAC affected count, +0xBB8 affected copies (0xB98 each). The hook adds
 * synthetic records (types 200+) to the game's own turn lists, so condition 1000 can query them and the
 * game clears them at turn change:
 *   200 your rear-guard retired during a main phase    201 put into soul from RC during a main phase
 *   202 put on GC from the bind zone                    203 put from soul into drop
 *   204 your deck was looked at / searched / revealed */
typedef void *(*HistAppendFn)(uint8_t *list, uint8_t *rec);
typedef void (*HistWriteFn)(void *unused, uint16_t player, uint16_t type, uint8_t *card, uint32_t flags);
static HistAppendFn hist_append_orig;
static HistWriteFn hist_write;
#define HREC_TYPE(r)      (*(uint16_t *)(r))
#define HREC_SRC_OWNER(r) (*(uint16_t *)((r) + 0xC))
#define HREC_SRC_LIVE(r)  (*(void **)((r) + 0xD8))
#define HREC_COUNT(r)     (*(int32_t *)((r) + 0xBAC))
#define HREC_CARDS(r)     (*(uint8_t **)((r) + 0xBB8))

/* v10.6.40: room in a history list. A list holds +0x10 records (256 for the turn lists, ctor 0x14014b810) and
   history_append 0x140150670 silently drops a record when it is full (0x14015070a), the game's own ones too, and
   "this turn" conditions then miss it. The engine adds records of its own (200-204, 220/221, 240) to the same
   lists; while it does (g_hist_synth > 0) it stops HIST_HEADROOM short of full so the game keeps room. A full list
   is logged once a turn either way. */
#define HIST_HEADROOM 32
static int g_hist_synth;                        /* > 0 while the engine writes its own records (main thread) */
static int g_hist_full_turn = -1, g_hist_skip_turn = -1;
static int hist_no_room(uint8_t *list, uint8_t *rec)
{
    int n = *(int32_t *)(list + 0xC), cap = *(int32_t *)(list + 0x10), turn;
    uint8_t *g = game();
    if (cap <= 0 || cap > 0x10000) return 0;
    turn = g ? *(int32_t *)(g + 0x33DC) : -1;    /* TURN_NO, defined further down */
    if (n >= cap) {
        if (g_hist_full_turn != turn) {
            g_hist_full_turn = turn;
            elog("history: list +%#llx is full (%d records, turn %d): the game drops record type %u and later ones",
                 g ? (unsigned long long)(list - (g + 0x6B0)) : 0ull, cap, turn, rec ? HREC_TYPE(rec) : 0);
        }
        return 0;                               /* the game's own full path */
    }
    if (g_hist_synth > 0 && n >= cap - HIST_HEADROOM) {
        if (g_hist_skip_turn != turn) {
            g_hist_skip_turn = turn;
            elog("history: list +%#llx has %d of %d records (turn %d): the engine's own records are held back",
                 g ? (unsigned long long)(list - (g + 0x6B0)) : 0ull, n, cap, turn);
        }
        return 1;
    }
    return 0;
}

static void reappend(uint8_t *list, uint8_t *rec, uint16_t type)
{
    uint16_t old = HREC_TYPE(rec);
    if (hist_no_room(list, rec)) return;        /* v10.6.40 (it calls the trampoline: not checked by the hook) */
    HREC_TYPE(rec) = type;
    hist_append_orig(list, rec);
    HREC_TYPE(rec) = old;
}

static int any_deck_card(uint8_t *rec, uint16_t owner)
{
    int i, n = HREC_COUNT(rec);
    uint8_t *c = HREC_CARDS(rec);
    for (i = 0; i < n; i++, c += REC_SIZE)
        if (OWNER(c) == owner && (POS(c) == 8 || (PREV_POS(c) == 8 && POS(c) > 14))) return 1;
    return 0;
}

static void synth_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *h;
    uint16_t t;
    int ph;
    if (!g || !rec || !list) return;
    h = g + 0x6B0;
    t = HREC_TYPE(rec);
    if (t >= 200) return;                                   /* ours: no recursion */
    ph = PHASE(g);
    if (list == h + 0x10 || list == h + 0x38) {             /* turn lists */
        if (t == 6 && ph == 4) reappend(list, rec, 200);
        else if (t == 30 && ph == 4) reappend(list, rec, 201);
        else if (t == 34) reappend(list, rec, 203);         /* Soul Blast */
    } else if (list == h + 0x2540) {                        /* ability store */
        uint16_t so = HREC_SRC_OWNER(rec);
        int has_src = HREC_SRC_LIVE(rec) != NULL;
        if (t == 11) {                                      /* searched your deck */
            if (has_src && so <= 1) reappend(h + 0x10 + 0x28 * so, rec, 204);
        } else if (t == 34 || t == 28) {                    /* looked at / revealed */
            if (has_src && so <= 1 && any_deck_card(rec, so)) reappend(h + 0x10 + 0x28 * so, rec, 204);
        } else if (t == 4) {                                /* put into drop: from soul? */
            int i, n = HREC_COUNT(rec);
            uint8_t *c = HREC_CARDS(rec);
            for (i = 0; i < n; i++, c += REC_SIZE)
                if (PREV_POS(c) == 10) hist_write(NULL, OWNER(c), 203, c, 3);
        }
    } else if (list == h + 0xD28 && t == 1) {               /* store B: put on GC */
        uint8_t *c = rec + 8;
        if (POS(c) == 7 && PREV_POS(c) == 14 && LIVE(c)) hist_write(NULL, OWNER(c), 202, c, 3);
    }
}

static void *hist_append_hook(uint8_t *list, uint8_t *rec)
{
#ifdef VG_DIAG_STORE
    int ds_before = list ? *(int32_t *)(list + 0xC) : 0;
#endif
    void *r;
    int skip = 0;
    if (list) GUARDED("history room", skip = hist_no_room(list, rec));   /* v10.6.40 */
    if (skip) return NULL;                      /* an engine record into a nearly full list (callers ignore r) */
    r = hist_append_orig(list, rec);
    DS(ds_hist(list, rec, ds_before));
    g_hist_synth++;                             /* what these add is the engine's own (GUARDED: always back down) */
    GUARDED("history", synth_history(list, rec));
    GUARDED("DZ-BT10 E1 history events", dzbt10_e1_history(list, rec));
    GUARDED("DZ-BT11 E1 history", dzbt11_e1_history(list, rec));   /* DZ-BT11 E1 */
    GUARDED("DZ-BT11 E2 AutoMOD gauge events", b11e2_history(list, rec));   /* DZ-BT11 E2 */
    GUARDED("DZ-LBT02 E1 history", lbt02_e1_history(list, rec));   /* DZ-LBT02 E1 */
    GUARDED("DZ-BT12 E2 history", dzbt12_e2_history(list, rec));   /* DZ-BT12 E2 */
    GUARDED("COLLAB MK history", cmk_history(list, rec));   /* COLLAB MK: event 651 after FightActGetCrest's store record */
    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */
    GUARDED("G-BT01 event 911", gbt01_history(list, rec));   /* v10.6.152 ours (gbt01.c) */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    GUARDED("gc1 event 914", gc1_history(list, rec));   /* gc1.c: Afterimage, the opponent's card bind -> hand */
#endif
    g_hist_synth--;
    return r;
}

/* Vanguard snapshot of a player (0xB98 card record, +0 card id); the path qualifier 0x2E uses. */
typedef void *(*FighterFn)(void *slot);
typedef uint8_t *(*VcFn)(void *fighter);
static FighterFn fighter_of;
static VcFn vanguard_of;
static uint8_t *vanguard_record(uint16_t player)
{
    uint8_t *g = game();
    void *f;
    if (!g || player > 1) return NULL;
    f = fighter_of(g + (player + 0x1C) * 0x38);
    return f ? vanguard_of(f) : NULL;
}

/* ---- v10.6.6 (DZ-BT10): Stray Garden, "it is your turn", "this unit intercepted" -------------------
 * Worlds. A player's World is a status on that player's own card: fighter +0x9A18 -> FightCard (built at
 * fight setup by 0x140137520 as an element of the fighter's card array +0x448 (0xE8 each), zone 0x16 = query
 * zone 0x25 = effect target zone 0x26, i.e. target 0x260001), status list at +0x68. Brandt Gate's World orders put it there with CONT effects (D-BT01/043 #2:
 * action 34 -> status 0x12 eAdditionalKind_DarkNight, action 35 -> 0x13 AbyssalDarkNight; actions 34/35 go to
 * the generic status case 0x1402f9c30 in the effect dispatcher). Condition kinds 26/27 read it with
 * 0x1401363a0(fighter, 1|2) = 0x140112a30(player card + 0x68, 0x12|0x13, NULL, 1) (an active entry of that
 * kind whose own record filter passes); both also work as cond_kind. A CONT's statuses are built by
 * FightTableAbility slot 39 (0x1400b0df0: status kind from 0x1402f6460 = status_of_effect above, duration
 * from effect +0x7C, ability at +0x48) inside cont_apply 0x140327460, not by the effect dispatcher, and the
 * CONT update 0x140328260 (state 2) removes every status whose +0x48 is a CONT that stopped applying from
 * every card of both fighters (0x140112d30): nothing on the way depends on the status kind, so a new kind
 * comes and goes exactly like Dark Night. Only the field visual (0x140353450 / 0x140350730) and the "World
 * changed" notice (CONT update state 5, 0x140327060) know 0x12/0x13; Stray Garden has neither.
 *   action 445        your World becomes Stray Garden: status 495 (outside eAdditionalKind 0..237, like
 *                     [Mental Pollution] 494) on the targets; use target 0x260001 like actions 34/35
 *   condition 1009    your World is Stray Garden (status 495 on your player card, read like kinds 26/27)
 *   condition 1010    your World is not Stray Garden
 *   condition 1011    it is your turn (turn player game+0x33D8 == owner of the ability's card, record +4,
 *                     wherever that card is: drop, bind zone, ...)
 *   condition 1012    this unit intercepted: live card +0x5C bit 0x100 (getter 0x1401180b0; read by the
 *                     game's own "intercepting units' AUTOs cannot activate", status 0xC4, in FightTableAbility
 *                     slot 2 0x1400b0270). Set only by FightActIntercept (0x140332790 state 4, after firing
 *                     event 26 for each intercepting card: 0x1401196a0(card, 1)); cleared with the card's
 *                     other per-zone state when it next moves (0x1401178c0 from 0x140168ad0), i.e. when it
 *                     leaves the GC at the end of that battle. A guardian called from hand never has it.
 * None of 1009-1012 reads the subject block, so they also work as cond_kind on costs/selects/effects
 * (entry wrapper 0x1402df430 passes the same ctx = record of the ability's card). Kind 26 itself is the
 * model: it reads [ctx+4] and the player card the same way. */
#define PLAYER_CARD(f)    (*(uint8_t **)((uint8_t *)(f) + 0x9A18))
#define INTERCEPTED_FLAG  0x100
typedef uint8_t (*StatusHasFn)(void *list, int32_t kind, void *card, uint8_t filtered);
static StatusHasFn status_has;         /* 0x140112a30 */
static int g_world_layout_ok;          /* install(): the game's own Dark Night / intercept code has the layout above */

static int world_is_stray_garden(uint16_t player)
{
    uint8_t *g = game(), *f, *pc;
    if (!g || player > 1 || !g_world_layout_ok) return 0;
    f = (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38);
    pc = f ? PLAYER_CARD(f) : NULL;
    return pc && status_has(pc + 0x68, K_STRAY_GARDEN, NULL, 1);
}

static uint8_t dzbt10_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    GUARDED("condition 1009-1012", {
        uint8_t *g = game();
        uint16_t me = OWNER((uint8_t *)ctx);
        uint8_t *card = (uint8_t *)LIVE((uint8_t *)ctx);
        if (kind == 1009 || kind == 1010) r = (uint8_t)(world_is_stray_garden(me) == (kind == 1009));
        else if (kind == 1011) r = (uint8_t)(g && TURN_PLAYER(g) == me);
        else if (kind == 1012) r = (uint8_t)(g_world_layout_ok && card && (CARD_FLAGS(card) & INTERCEPTED_FLAG) != 0);
        if (kind != 1011 && g) log_change("condition", *(uint32_t *)ctx & 0x7FFFFFFFu, kind, me, r);
    })
    return r;
}

/* Condition kinds 1002-1005 and 1040/1041 (called from cond_hook):
 *   1002/1003  it is phase `subject` (1 stand .. 6 end); subject_value 0 either turn, 1 your turn,
 *              2 your opponent's turn / negation
 *   1004/1005  THIS card has a record of history type `subject` (flags = subject_value) this turn, like
 *              kind 139 (selector zone 0 = this unit) / negation
 *   1040/1041  the triggering placement (record type 9 in the trigger records) matches the filters as
 *              source or affected card: "placed on the RC with a unit ..." / negation */
typedef uint8_t (*PerCardFn)(void *ctx, void *a2, uint8_t *sel, uint8_t *q, void *a5, void *a6);
typedef uint8_t (*RecMatchFn)(uint8_t *rec, uint8_t *q);
static PerCardFn per_card_history;
static RecMatchFn rec_match;

static uint8_t extra_condition(void *ctx, void *a2, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj)
{
    uint8_t r = 0;
    GUARDED("condition 1002-1041", {
        uint8_t *g = game();
        uint16_t me = *(uint16_t *)((uint8_t *)ctx + 4);
        uint32_t s0 = subj ? *(uint32_t *)subj : 0, s1 = subj ? *(uint32_t *)(subj + 4) : 0;
        if (kind == 1002 || kind == 1003) {
            int ok = g && PHASE(g) == (int32_t)s0 &&
                     (s1 == 0 || (s1 == 1 && TURN_PLAYER(g) == me) || (s1 == 2 && TURN_PLAYER(g) != me));
            r = (uint8_t)(kind == 1002 ? ok : !ok);
        } else if (kind == 1004 || kind == 1005) {
            uint8_t q[0x58];
            memset(q, 0, sizeof q);
            *(uint16_t *)q = me;
            *(uint16_t *)(q + 2) = (uint16_t)s0;
            *(uint32_t *)(q + 0x10) = s1 & 0x1FF;
            r = per_card_history(ctx, a2, sel, q, NULL, NULL);
            if (kind == 1005) r = !r;
        } else if (kind == 1040 || kind == 1041) {
            uint8_t qs[0x58], qa[0x58];
            uint32_t nf = sel ? *(uint32_t *)(sel + 4) : 0;
            if (nf > 3) nf = 3;
            memset(qs, 0, sizeof qs); memset(qa, 0, sizeof qa);
            *(uint16_t *)qs = *(uint16_t *)qa = me;
            *(uint16_t *)(qs + 2) = *(uint16_t *)(qa + 2) = 9;
            *(uint32_t *)(qs + 0x20) = nf; if (nf) memcpy(qs + 0x24, sel + 8, nf * 8);
            *(uint32_t *)(qa + 0x3C) = nf; if (nf) memcpy(qa + 0x40, sel + 8, nf * 8);
            if (a4) {
                int i, n = *(int32_t *)((uint8_t *)a4 + 0xC);
                uint8_t **recs = *(uint8_t ***)((uint8_t *)a4 + 0x18);
                for (i = 0; i < n && !r; i++) {
                    uint8_t *rec = recs[i];
                    if (!rec || HREC_TYPE(rec) != 9) continue;
                    if ((HREC_SRC_LIVE(rec) && rec_match(rec, qs)) || (HREC_COUNT(rec) > 0 && rec_match(rec, qa)))
                        r = 1;
                }
            }
            if (kind == 1041) r = !r;
        }
    })
    return r;
}

/* ---- placement, counts, names, costs, zones (v2) -----------------------------------------------
 * Select place 20-29 (resolver 0x1400b8690(player, &place, circle set)): "the RC the unit stored in
 * chosen-card slot N (place - 20) is on" = place 8 ("this unit's circle") with the circle set's card
 * (+8) set to that unit. Slots: hist+0x2588 (array of lists), count hist+0x2590; list +0xC count,
 * +0x18 card records. Falls back to place 1 (open RC) when the slot is empty. */
typedef uint64_t (*PlaceFn)(uint16_t player, int16_t *place, uint8_t *cs);
static PlaceFn place_orig;

static uint64_t place_hook(uint16_t player, int16_t *place, uint8_t *cs)
{
    uint64_t mk_r;
    if (place && *place == 30 && mk_place(player, place, cs, &mk_r))   /* Bomb markers (markers.c) */
        return mk_r;
    if (place && *place >= 31 && *place <= 35 && e2_place(player, place, cs, &mk_r))   /* v10.6.7 E2 */
        return mk_r;
    if (place && *place >= 20 && *place <= 29) {
        int16_t p = 1;
        int slot = *place - 20;
        GUARDED("place 20-29", {
            uint8_t *g = game();
            if (g && cs) {
                uint8_t *h = g + 0x6B0;
                if (slot < *(int32_t *)(h + 0x2590)) {
                    uint8_t *list = (*(uint8_t ***)(h + 0x2588))[slot];
                    if (list && *(int32_t *)(list + 0xC) > 0 && LIVE(*(uint8_t **)(list + 0x18))) {
                        *(void **)(cs + 8) = LIVE(*(uint8_t **)(list + 0x18));
                        p = 8;
                    }
                }
            }
        })
        return place_orig(player, &p, cs);
    }
    return place_orig(player, place, cs);
}

/* Cost counts (FightTableAbility cost setup 0x1400b0aa0(self, player, ctx, step, index, out)): a cost
 * entry's place field (0 in every real cost) asks for
 *   60  "one or more, up to N": minimum 1 (out+0xC)
 *   61  "any number": no maximum (out+8 = -1, out+0x29C = 1), minimum 0 */
typedef uint64_t (*CostSetupFn)(uint8_t *self, uint16_t player, void *ctx, int32_t step, int32_t index, uint8_t *out);
static CostSetupFn costsetup_orig;

static uint64_t costsetup_hook(uint8_t *self, uint16_t player, void *ctx, int32_t step, int32_t index, uint8_t *out)
{
    uint64_t r = costsetup_orig(self, player, ctx, step, index, out);
    GUARDED("cost count", {
        if (self && out && step >= 0 && index >= 0 && step < *(int32_t *)(self + 0x124) &&
            index < *(int32_t *)(self + 0x128 + step * 0x568 + 0xF4)) {
            uint8_t *e = self + 0x220 + step * 0x568 + index * 0x74;
            int32_t place = *(int32_t *)(e + 0x68);
            if (place == 60 && *(int32_t *)(out + 8) != 0) *(int32_t *)(out + 0xC) = 1;
            if (place == 61 && *(int32_t *)(out + 8) != 0) {
                *(int32_t *)(out + 8) = -1;
                *(int32_t *)(out + 0xC) = 0;
                out[0x29C] = 1;
            }
            e3_cost_setup(self, ctx, step, e, out);   /* v10.6.7 E3: places 63/64, status 500 ([EB] reduction) */
            lbt02_e3_cost_setup(self, ctx, step, index, e, out, _ReturnAddress());   /* DZ-LBT02 E3: cost place 72, actions 560/561 reductions */
            dzbt12_e4_cost_setup(self, ctx, step, index, e, out, _ReturnAddress());   /* DZ-BT12 E4: actions 670/671 reductions, action 672 bind candidates */
        }
    })
    return r;
}

/* Filter type 105 (query pair builder): "with the same card name as a card in your order zone" = every
 * name of each order-zone card as exact name criteria joined with OR (0x1400bf8f0, as qualifier 0x2E
 * does for the vanguard). Put it as the last filter pair. */
typedef void (*SameNameFn)(void *query, uint8_t *record, int32_t mode, int32_t join);
static SameNameFn add_same_name;

static void add_order_zone_names(uint8_t *pair, void *query)
{
    static uint8_t q[0x700];
    static void *buf[0xB8];
    static const wchar_t nothing[] = {0xFFFF, 0};
    uint32_t seen[16];
    int i, k, n = 0;
    CardList list;
    cq_init(q);
    *(uint16_t *)q = *(uint16_t *)query;
    cq_zone(q, 0x2A, -1);
    memset(&list, 0, sizeof list);
    list.alloc = game_allocator();
    list.cap = 0xB8;
    list.data = buf;
    cq_collect(q, &list);
    for (i = 0; i < list.count && i < 0xB8 && n < 10; i++) {
        uint8_t rec[0xBA0];
        uint32_t id;
        if (!list.data[i]) continue;
        rec_init(rec, list.data[i]);
        id = *(uint32_t *)rec & 0x7FFFFFFFu;
        for (k = 0; k < n && seen[k] != id; k++) {}
        if (k < n) continue;
        seen[n++] = id;
        add_same_name(query, rec, 1, 2);
    }
    if (!n) cq_name(query, 2, 1, (void *)nothing, *(int16_t *)(pair + 2), 0);   /* empty: match nothing */
}

/* Zones (zone-high resolver 0x1400b8980(player, ctx, a3, selector, query)):
 *   high 0xF0  your undercover gauge (query zone 0x14: gauge cards of kind 2)
 *   low  0xF1  only if your vanguard has a clan icon (master row +0x2C, 0x140276a80); else no zones */
typedef uint64_t (*ZoneHighFn)(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q);
typedef int32_t (*ClanFn)(uint8_t *card_id);
static ZoneHighFn zonehigh_orig;
static ClanFn clan_of;

static uint64_t zonehigh_hook(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q)
{
    { int z12 = 0; GUARDED("DZ-BT12 E1 zone low 0xE8", z12 = dzbt12_e1_zone_low(sel, q)); if (z12) return 0; }   /* DZ-BT12 E1: zone low 0xE8 = this card's gauge */
    if (sel && *(int16_t *)sel == 0xF1) {
        int ok = 0;
        GUARDED("zone 0xF1", {
            uint8_t *vc = vanguard_record(player);
            ok = vc && clan_of(vc) != 0;
        })
        if (!ok) return 0;
    }
    if (sel && *(int16_t *)(sel + 2) == 0xF0) {
        cq_zone(q, 0x14, -1);
        return 0;
    }
    {
        uint64_t r;
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
        if (sel && *(uint16_t *)sel == 0xE4) r = gc1_dark_device_zone(player, ctx, a3, sel, q);   /* gc1.c: Dark Device */
        else
#endif
        r = zonehigh_orig(player, ctx, a3, sel, q);
        GUARDED("D-Legion vanguard zones", dl_mark_vc_zones(q));
        if (sel && *(uint16_t *)sel >= 0xF2 && *(uint16_t *)sel <= 0xF5)   /* v10.6.7 E2: zone lows 0xF2/0xF3 */
            GUARDED("zone low 0xF2-0xF5", e2_zone_low(sel, q));
        if (sel && *(uint16_t *)sel >= 0xF9 && *(uint16_t *)sel <= 0xFC) GUARDED("zone low 0xF9-0xFC", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));   /* DZ-BT11 E5 (+ our 0xFD, v10.6.86) */
        if (sel && q && *(uint16_t *)sel == 0xF6) GUARDED("zone low 0xF6", namesel_zone_low(q));   /* v10.6.93 namesel.c */
        if (sel && q && *(uint16_t *)sel == 0xE0) GUARDED("zone low 0xE0", approxfix_vc_names(player, q));   /* v10.6.137 */
        if (sel && q && *(uint16_t *)sel == 0xE1) GUARDED("zone low 0xE1", approxfix_not_battle(player, q));   /* v10.6.137 */
        if (sel && q && *(uint16_t *)sel == 0xE2) GUARDED("zone low 0xE2", approxfix_unit_names(player, q));   /* v10.6.143 */
        if (sel && q && *(uint16_t *)sel == 0xF7) GUARDED("zone low 0xF7", namesel_zone_low_every(q));   /* v10.6.95: any chosen card's name, Master Wisteria (namesel.c) */
        if (sel && *(uint16_t *)sel == 0xE3) GUARDED("zone low 0xE3", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));   /* v10.6.145: ours, was 0xFD (Venus Luquier; 0xFD is collab_mk.c's) */
        if (sel && q && *(uint16_t *)sel == 0xED) GUARDED("zone low 0xED", lockpick_zone_low(q));   /* v10.6.143: locked cards allowed (lockpick.c, DZ-BT11/EX29) */
        return r;
    }
}

/* ---- D-Legion (v3) ----------------------------------------------------------------------------
 * Built on the game's own attach (Silhouette, action 263: FightActAttach links the unit and the
 * vanguard both ways (card +0x3C count / +0x48 pointers), moves it to the vanguard circle with card
 * flag +0x5C bit 0x2000, then appends to the vanguard status 141 (power of the attached unit) and one
 * status 142 per ability of the unit (granted abilities); the end phase unattaches every attached unit
 * to RC as REST (FightActUnattach). D-Legion differences, all keyed on a marker the game itself keeps:
 * the mate's 141/142 statuses get end event 0x7FFF (never fired) instead of 5.
 *   action 441  attach the chosen card as this unit's D-Legion mate (from the deck: the attach act's
 *               rear-guard filter lets that one card through)
 *   action 442  record that this unit used D-Legion (once while it stays on VC; cond 1007)
 *   cond 1006   this unit is in D-Legion        cond 1007  this unit has not used D-Legion on VC
 *   number 133  the mate's current power (added by a CONT row "during the battle this unit attacks")
 * The mate's 141 status adds nothing (power only while attacking), the end phase skips it, it goes to
 * soul when unattached (leader left VC; v9.5: without the game's "call it to RC?" prompt), and the field
 * draws leader + mate centred on the VC.
 * v9 (the user's rules: leader and mate are both vanguards, and two different units):
 *  - its placement fires the game's "vanguard placed" events (vanguard_placed_events 0x140315b80, as ride
 *    and stride do), e.g. 82 "your grade 3 or greater vanguard is placed" (Glory Maker from drop), once its
 *    141 status is marked (v9.1; v9 tried at attach state 2, before the mark, so it never fired);
 *  - ability queries for "your vanguard(s)" include it (selectors, conditions, effect targets: zone 2
 *    entries built by zone_high_resolve are tagged, and the per-card zone check lets the mate through),
 *    so "all of your vanguards get +5000" (Dailander, Kaisergrader) gives it +5000 too; filter 100 value 2
 *    ("one of your vanguards") as well. Battle code and the CPU build their own queries: unchanged, so
 *    only the leader can be attacked;
 *    The hard-coded abilities' "you have a ..." helper tags its queries too (v9.2, Daibattles). A front
 *    trigger gives both of them its power (they are both front-row units; v9.3 skipped the mate, the user
 *    said that was wrong, v9.4 is back to the game's own behaviour);
 *  - "when your vanguard attacks" events (25 50 150 178 340 452, fired only by the attack declaration
 *    0x1400cdad0) are fired a second time with the mate, so those abilities trigger twice; "this unit
 *    attacks" and "your vanguard is attacked" stay once;
 *  - the leader keeps only its own name (v4-v8 gave it the mate's too, which made "units with different
 *    card names" treat them as one: Daiyusha could not choose both). Name checks on "a vanguard with X"
 *    find the mate itself now. */
#define FC_FLAGS(c)    (*(uint32_t *)((uint8_t *)(c) + 0x5C))
#define FC_VERSION(c)  (*(uint32_t *)((uint8_t *)(c) + 0x60))
#define FC_LINKS_N(c)  (*(int32_t *)((uint8_t *)(c) + 0x3C))
#define FC_LINKS(c)    (*(uint8_t ***)((uint8_t *)(c) + 0x48))
#define FC_STATUS_N(c) (*(int32_t *)((uint8_t *)(c) + 0x74))
#define FC_STATUS(c)   (*(uint8_t **)((uint8_t *)(c) + 0x80))
#define ATTACHED_FLAG  0x2000
#define DL_END         0x7FFF
#define TURN_NO(g)     (*(int32_t *)((g) + 0x33DC))

typedef struct { void *leader; uint32_t leader_ver; void *mate; uint32_t mate_ver; int32_t turn; } DlRecord;
static DlRecord g_dl_used[2], g_dl_mate[2];
static void *g_dl_act, *g_dl_pending, *g_cur_attach;
static int endphase_hooked, g_dl_show, g_dl_place_due, any_match_replaced;
static int32_t g_dl_pending_turn;
typedef int32_t (*PowerFn)(void *card);
static PowerFn card_power;

static int32_t turn_no(void) { uint8_t *g = game(); return g ? TURN_NO(g) : 0; }
static int dl_fresh(const DlRecord *r) { return r->turn <= turn_no(); }   /* a later fight starts at turn 1 again */

/* The D-Legion mate of `leader` (its 141 status marked with DL_END), or NULL. */
static uint8_t *dl_marked_mate(uint8_t *leader)
{
    int i, n;
    uint8_t *e;
    if (!leader) return NULL;
    n = FC_STATUS_N(leader);
    e = FC_STATUS(leader);
    for (i = 0; e && i < n; i++, e += STATUS_SIZE)
        if (*(int32_t *)(e + 0x1C) == 141 && *(int32_t *)(e + 0x14) == DL_END) return *(uint8_t **)e;
    return NULL;
}

static int dl_is_mate(uint8_t *card)
{
    int i;
    if (!card) return 0;
    if (FC_FLAGS(card) & ATTACHED_FLAG)
        for (i = 0; i < FC_LINKS_N(card) && FC_LINKS(card); i++)
            if (dl_marked_mate(FC_LINKS(card)[i]) == card) return 1;
    for (i = 0; i < 2; i++)     /* leader already gone: the record of the last D-Legion */
        if (g_dl_mate[i].mate == card && g_dl_mate[i].mate_ver == FC_VERSION(card) && dl_fresh(&g_dl_mate[i]))
            return 1;
    return 0;
}

/* A D-Legion mate attached to its leader right now (v9: counts as a vanguard). */
static int dl_active_mate(uint8_t *card)
{
    int i;
    if (!card || !(FC_FLAGS(card) & ATTACHED_FLAG) || !FC_LINKS(card)) return 0;
    if (FC_FLAGS(card) & 0x8000) return 0;   /* 2026-11-19: a heart under a G unit (Stride onto Legion, gunits.c) is no vanguard */
    for (i = 0; i < FC_LINKS_N(card) && i < 8; i++)
        if (FC_LINKS(card)[i] && dl_marked_mate(FC_LINKS(card)[i]) == card) return 1;
    return 0;
}

/* The attached mate of a D-Legion leader, or NULL. */
static uint8_t *dl_mate_of(uint8_t *leader)
{
    uint8_t *mate = dl_marked_mate(leader);
    return mate && mate != leader && (FC_FLAGS(mate) & ATTACHED_FLAG) ? mate : NULL;
}

/* Ability queries (v9). A card query keeps up to 5 zone entries {i32 zone, i32 sub} at +8 (count +4);
 * zone 2 (VC) never uses sub (query_zone_physical 0x14011ef60, query_zone_match 0x14011bee0), so the
 * entries zone_high_resolve adds for a selector get sub = DL_ZONE_MARK, and the zone check lets a
 * D-Legion mate through those (as zone 1 "units", which already accepts attached units). */
#define DL_ZONE_MARK 0x444C
static void dl_mark_vc_zones(uint8_t *q)
{
    int i, n;
    if (!q) return;
    n = *(int32_t *)(q + 4);
    for (i = 0; i < n && i < 5; i++)
        if (*(int32_t *)(q + 8 + i * 8) == 2 && *(int32_t *)(q + 0xC + i * 8) == -1)
            *(int32_t *)(q + 0xC + i * 8) = DL_ZONE_MARK;
}

/* any_match 0x1402e0a00(query) = query_count(query) > 0: "you have a card that ..." for the hard-coded
 * abilities (55 FightAbility_* functions, 0x140086000-0x1400a8000, plus 0x1400ae0f0 / 0x1400beb30, all
 * ability code). They build their queries themselves (query_add_zone, no selector), so v9's tag never
 * reached them: Daibattles DZ-BT03/107 #2 "a grade 3 or greater vanguard with 'Daiyusha'" stopped
 * passing once the leader lost the mate's name. v9.2 replaces it (19 bytes, rel32 call: no trampoline)
 * and tags the query's VC zones first. Their effects keep their own queries (the leader only). */
static uint8_t any_match_hook(uint8_t *q)
{
    GUARDED("D-Legion hard-coded vanguard zones", dl_mark_vc_zones(q));
    return cq_count(q) > 0;
}

/* Persona ride icon (v10.3). Daikaiser's D-Legion: "those cards lose their persona ride icons while they are
 * D-Legion". card_has_persona_icon 0x1402775c0(&card id) = master row +0x3F of that id (0x140049140 exists?,
 * 0x140049fd0 -> info, info+0x10 = master row) is replaced (80 bytes; its prologue has a rip-relative load,
 * so no trampoline). Four callers pass a LIVE card's id field (card + 0x18, via 0x140116540): condition kind
 * 327 "you have a vanguard with persona ride" (0x1402eb7c0, Primordial Heartblaze), persona_ride_check for the
 * new card and the old vanguard (0x140169d1c / 0x140169d34) and the query filter at 0x14011def1. For those, a
 * D-Legion leader or its attached mate has no icon; every other caller (deck builder, UI, text) gets the
 * printed icon as before. A consequence of the game's own rule: persona_ride_check needs BOTH cards' icons, so
 * riding over a legioned Daikaiser is not a persona ride either. */
typedef uint8_t (*CardKnownFn)(void *data, uint32_t id);
typedef uint8_t *(*CardInfoFn)(void *data, uint32_t id);
static CardKnownFn card_known;
static CardInfoFn card_info;
static int persona_replaced;
static const uintptr_t persona_live_callers[] = {0x1402eb7c5, 0x140169d21, 0x140169d39, 0x14011def6};

static int dl_unit(uint8_t *card) { return dl_active_mate(card) || dl_mate_of(card) != NULL; }

static uint8_t persona_icon_of(uint32_t *idp, int live_card)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint32_t id = *idp & 0x7FFFFFFFu;
    uint8_t r;
    if (!card_known(data, id)) return 0;
    r = (*(uint8_t **)(card_info(data, id) + 0x10))[0x3F] != 0;
    if (r && live_card) GUARDED("D-Legion persona icon", { if (dl_unit((uint8_t *)idp - 0x18)) r = 0; })
    return r;
}

static uint8_t persona_icon_hook(uint32_t *idp)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress() - (uintptr_t)g_base + 0x140000000ull;
    size_t i;
    int live = 0;
    for (i = 0; i < sizeof persona_live_callers / sizeof persona_live_callers[0]; i++)
        if (ret == persona_live_callers[i]) live = 1;
    return persona_icon_of(idp, live);
}

typedef uint8_t (*ZoneMatchFn)(void *q, uint8_t *card, int32_t zone, int32_t sub);
static ZoneMatchFn zonematch_orig;
static uint8_t zonematch_hook(void *q, uint8_t *card, int32_t zone, int32_t sub)
{
    if (dzbt11_e4_soul_locked(card)) return 0;   /* DZ-BT11 E4: status 515, cannot leave the soul by a card's ability */
    if (zone == 2 && sub == DL_ZONE_MARK) {
        int mate = 0;
        GUARDED("D-Legion vanguard zone", mate = dl_active_mate(card));
        return zonematch_orig(q, card, mate ? 1 : 2, -1);
    }
    return zonematch_orig(q, card, zone, sub);
}

/* "When your vanguard attacks" (v9): fire_event 0x140313080(player, event, record) is hooked; after one of
 * these events for a D-Legion leader it is fired again for the mate, with the attack declaration's own
 * extra checks (50: grade 3 or greater, 452: ability keyword 0x14). */
typedef uint64_t (*FireRetFn)(uint16_t player, uint16_t ev, uint8_t *card);
typedef int32_t (*CardGradeFn)(void *card);
typedef int32_t (*GradeValueFn)(int16_t grade);
typedef uint8_t (*HasKeywordFn)(void *card, uint16_t keyword);
static FireRetFn fire_orig;
static CardGradeFn card_grade;
static GradeValueFn grade_value;
static HasKeywordFn has_keyword;
static int dl_attack_event(uint16_t ev)
{
    return ev == 25 || ev == 50 || ev == 150 || ev == 178 || ev == 340 || ev == 452;
}
#define FC_DOMINATED   0x1000   /* card+0x5C bit 12: dominated (card_owner 0x140117590 returns the other player) */
static void dl_fire_for_mate(uint16_t player, uint16_t ev, uint8_t *card)
{
    uint8_t rec[0xBA0];
    uint8_t *leader = (uint8_t *)LIVE(card);
    uint8_t *mate = dl_mate_of(leader);
    if (!mate || (FC_FLAGS(leader) & FC_DOMINATED)) return;   /* v10.6.9: a dominated legion: the leader only */
    if (ev == 50 && card_grade(mate) < grade_value(3)) return;
    if (ev == 452 && !has_keyword(mate, 0x14)) return;
    rec_init(rec, mate);
    fire_orig(player, ev, rec);
    elog("D-Legion: event %u fired again for the mate %u", ev, FC_ID(mate));
}
/* v10.6.9: the mate is an attacking unit too (CR 10.4.1.3 / 10.4.1.5.3), with its own abilities. Events that name
 * the attacking unit are fired again with the mate, chosen by call site (return address): the attack
 * declaration's "this unit attacks" (3) and the close step's events on the attacker record (rbx = the
 * attacking card in 0x1400cffd0: 10 11 37 49 66 67 94 123 129 130 142 158 167 305 318 357 366; 11 = "at the
 * end of the battle this unit attacked"). Not 15/302/374/420 (attach-specific or always false) nor 221. */
static const uintptr_t dl_attacker_fires[] = {
    0x1400cdc6d,                                                                    /* 3: this unit attacks */
    0x1400d01da, 0x1400d0232, 0x1400d027a, 0x1400d029e, 0x1400d02c8, 0x1400d02d9, 0x1400d02ea, 0x1400d030b,
    0x1400d031c, 0x1400d034b, 0x1400d03e3, 0x1400d0488, 0x1400d0499, 0x1400d04af, 0x1400d04f2, 0x1400d052d,
    0x1400d0590,
    0x1400d1655};                                                                   /* v10.6.196: 268 this unit's attack hits a rear-guard */
static int dl_attacker_fire(uintptr_t ret)
{
    size_t i;
    for (i = 0; i < sizeof dl_attacker_fires / sizeof dl_attacker_fires[0]; i++)
        if (ret == dl_attacker_fires[i]) return 1;
    return 0;
}

/* v10.6.36: the attack declaration's other "this unit ..." events (dispatcher case subject_this_card) go to the
 * mate too. v10.6.9 copied only 3, so Daikaiser as Bravern's mate never got 149 "when this unit attacks while
 * not boosted" (fired by fire_event_list 0x140313940 with the boosters, not by fire_event). The call sites in
 * attack_declared_events 0x1400cdad0, by return address, with the attacker check the game made before each one
 * (made again on the mate):
 *   fire_event         224 ({i:29} state attacks), 93 (attacks a grade 3+ unit), 8 ({i:23} state attacks a
 *                      vanguard), 185 ({i:29} state attacks a vanguard), 388 ({i:40} state attacks a vanguard),
 *                      12 (attacks a vanguard); 93 onwards once per attacked unit
 *   fire_event_source  165 (attacks a grade 3+ unit) and 65 (a grade 3+ vanguard), src = the attacked unit
 *   fire_event_list    118 (attacks while boosted, list = boosters), 149 (while not boosted), 278 ({i:35} state
 *                      while not boosted), 370 (attacks a vanguard while not boosted)
 * Not 358 286 381 455 (only for a unit on RC). "Your unit attacks" events (other subjects) stay once. */
typedef uint8_t (*CardPredFn)(void *card);
enum { DLG_NONE, DLG_23, DLG_29, DLG_35, DLG_40, DLG_N };
static CardPredFn dl_gate[DLG_N];   /* 0x140118fb0, 0x140119550, 0x1401193f0, card_is_malwyrm 0x1401189f0 */
typedef struct { uintptr_t ret; uint16_t ev; uint8_t gate; } DlSite;
static const DlSite dl_atk_sites[] = {
    {0x1400ce0bd, 224, DLG_29}, {0x1400ce1d2, 93, DLG_NONE}, {0x1400ce278, 8, DLG_23}, {0x1400ce2a3, 185, DLG_29},
    {0x1400ce2ce, 388, DLG_40}, {0x1400ce2ed, 12, DLG_NONE},                                  /* fire_event */
    {0x1400ce1f4, 165, DLG_NONE}, {0x1400ce326, 65, DLG_NONE},                                /* fire_event_source */
    {0x1400ce048, 118, DLG_NONE}, {0x1400ce069, 149, DLG_NONE}, {0x1400ce08f, 278, DLG_35},
    {0x1400ce401, 370, DLG_NONE},                                                            /* fire_event_list */
    {0x1400d175d, 24, DLG_NONE},
    {0x1400d14d1, 14, DLG_NONE}, {0x1400d1516, 209, DLG_NONE}, {0x1400d1694, 29, DLG_23}};   /* 10.6.197: damage step hits */   /* v10.6.196: damage step 0x1400d1758 fire_event_list: this unit's attack hits */
#define DL_ATK_DECL(ret) (((ret) >= 0x1400cdad0 && (ret) < 0x1400ce85c) || ((ret) >= 0x1400d1350 && (ret) < 0x1400d19dd))   /* attack_declared_events; 10.6.197: + the damage step 0x1400d1350 */

/* The mate that event `ev` from call site `ret` (exe address) must be fired again for, or NULL. */
static uint8_t *dl_site_mate(uintptr_t ret, uint16_t ev, uint8_t *leader)
{
    size_t i;
    uint8_t *mate;
    for (i = 0; i < sizeof dl_atk_sites / sizeof dl_atk_sites[0]; i++)
        if (ret == dl_atk_sites[i].ret && ev == dl_atk_sites[i].ev) break;
    if (i == sizeof dl_atk_sites / sizeof dl_atk_sites[0] || !leader) return NULL;
    mate = dl_mate_of(leader);
    if (!mate || (FC_FLAGS(leader) & FC_DOMINATED)) return NULL;   /* as dl_fire_for_mate */
    if (dl_atk_sites[i].gate && (!dl_gate[dl_atk_sites[i].gate] || !dl_gate[dl_atk_sites[i].gate](mate))) return NULL;
    return mate;
}

typedef uint64_t (*FireSrcRetFn)(uint16_t player, uint16_t ev, uint8_t *card, uint8_t *src);
typedef uint64_t (*FireListFn)(uint16_t player, uint16_t ev, uint8_t *card, void *list);
static FireSrcRetFn fire_src_orig;
static FireListFn fire_list_orig;

static void dl_site_fire(uintptr_t ret, uint16_t player, uint16_t ev, uint8_t *card)
{
    uint8_t rec[0xBA0];
    uint8_t *mate = dl_site_mate(ret, ev, (uint8_t *)LIVE(card));
    if (!mate) return;
    rec_init(rec, mate);
    fire_orig(player, ev, rec);
    elog("D-Legion: event %u fired again for the mate %u", ev, FC_ID(mate));
}

/* fire_event_source 0x140312ed0(player, ev, card record, source record) */
static uint64_t fire_src_hook(uint16_t player, uint16_t ev, uint8_t *card, uint8_t *src)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress() - (uintptr_t)g_base + 0x140000000ull;
    uint64_t r = fire_src_orig(player, ev, card, src);
    DG(dg_fire("source", player, ev, card, 1));
    if (card && DL_ATK_DECL(ret))
        GUARDED("D-Legion attack event (source)", {
            uint8_t rec[0xBA0];
            uint8_t *mate = dl_site_mate(ret, ev, (uint8_t *)LIVE(card));
            if (mate) {
                rec_init(rec, mate);
                fire_src_orig(player, ev, rec, src);
                elog("D-Legion: event %u fired again for the mate %u", ev, FC_ID(mate));
            }
        });
    return r;
}

/* fire_event_list 0x140313940(player, ev, LIVE card, card list): 118 / 149 / 278 / 370 */
static uint64_t fire_list_hook(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress() - (uintptr_t)g_base + 0x140000000ull;
    uint64_t r = fire_list_orig(player, ev, card, list);
    DG(dg_fire("list", player, ev, card, 0));
    if (card)
        GUARDED("D-Legion attack event (list)", {
            uint8_t *mate = dl_site_mate(ret, ev, card);
            if (mate) {
                fire_list_orig(player, ev, mate, list);
                elog("D-Legion: event %u fired again for the mate %u", ev, FC_ID(mate));
            }
        });
    return r;
}

static uint64_t fire_hook(uint16_t player, uint16_t ev, uint8_t *card)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress() - (uintptr_t)g_base + 0x140000000ull;
    uint64_t r;
    int rb = ev == 415 && card;   /* v10.6.60 retirebatch.c: note the retired unit before the trigger checks */
    if (rb) GUARDED("retire batch", rb_fire_begin(player, card));
    r = fire_orig(player, ev, card);
    if (rb) rb_fire_end();
    DG(dg_fire("event", player, ev, card, 1));
    if (card && (dl_attack_event(ev) || dl_attacker_fire(ret))) {
        GUARDED("D-Legion attack event", dl_fire_for_mate(player, ev, card));
    } else if (card && DL_ATK_DECL(ret)) {
        GUARDED("D-Legion attack event (v10.6.36)", dl_site_fire(ret, player, ev, card));
    }
    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */
    if (ev == 70) GUARDED("delete: end of turn", delete_turn_end(player));        /* v10.6.111, delete.c */
    if (ev == 322 && card) GUARDED("DZ-BT11 E3 damage check", bt11e3_damage_check(player, card));   /* DZ-BT11 E3 */
    return r;
}

/* Cost parts with different cards (v9.3, cost place 62). FightActAbilityCostPayment (update 0x14031eaf0) builds
 * every cost part's request first (state 0: ability vf31/vf30 -> cost_setup per part), then state 1 asks the
 * player's think object (0x1400c8840(act)) for all parts at once (request kind 0x11) and, once it is done
 * (think +0x274 == 0), copies the result (think +0x128: +0x10 kind 0x12, +0x20 one card list per part, +0x28
 * count; lists +0xC count / +0x18 cards) into its own lists and pays them later. Nothing stops two parts from
 * naming the same card: Daikaiser's D-Legion cost (2 non-heal/over cards + 2 non-trigger cards from drop) could
 * be paid with two cards. When a step has a cost entry with place 62 and the finished result repeats a card,
 * the requests are rebuilt as state 0 does (vf30 with options {0, 0, 1}) and state 1 starts again, so the player
 * chooses again, before anything is copied or paid. The game's own re-selection (state 7) works the same way. */
#define COST_DISTINCT_PLACE 62
typedef void *(*ThinkOfFn)(void *act);
typedef uint8_t (*BuildRequestsFn)(void *ability, void *requests, int32_t step, void *opts);
static ThinkOfFn think_of;
static ActFn costpay_orig;
static uint8_t *g_table_ability_vtbl;   /* FightTableAbility vtable (0x140802630) */

static int step_needs_distinct(uint8_t *ab, int32_t step)
{
    int i, n;
    if (!ab || *(uint8_t **)ab != g_table_ability_vtbl || step < 0 || step >= *(int32_t *)(ab + 0x124)) return 0;
    n = *(int32_t *)(ab + 0x128 + step * 0x568 + 0xF4);
    for (i = 0; i < n && i < 8; i++)
        if (*(int32_t *)(ab + 0x220 + step * 0x568 + i * 0x74 + 0x68) == COST_DISTINCT_PLACE) return 1;
    return 0;
}

static int result_repeats_card(uint8_t *res)
{
    int i, j, a, b, n = *(int32_t *)(res + 0x28);
    uint8_t **lists = *(uint8_t ***)(res + 0x20);
    if (!lists || n < 2) return 0;
    if (n > 8) n = 8;
    for (i = 0; i < n; i++)
        for (j = i + 1; j < n; j++) {
            uint8_t *li = lists[i], *lj = lists[j];
            if (!li || !lj) continue;
            for (a = 0; a < *(int32_t *)(li + 0xC) && a < 64; a++)
                for (b = 0; b < *(int32_t *)(lj + 0xC) && b < 64; b++)
                    if ((*(void ***)(li + 0x18))[a] && (*(void ***)(li + 0x18))[a] == (*(void ***)(lj + 0x18))[b])
                        return 1;
        }
    return 0;
}

/* v10.6.40: at most COST_DISTINCT_TRIES re-chooses per payment, then the choice is paid as made (the game's own
   behaviour). Payability does not count distinct cards, so with too few different cards in the drop every answer
   repeats one, and the CPU answers the same each time: the payment asked again forever (a freeze). */
#define COST_DISTINCT_TRIES 3
static uint8_t *g_cd_act;                       /* the payment act the tries belong to */
static int g_cd_tries;

static void cost_distinct_check(uint8_t *act)
{
    uint8_t *ab, *think, *res;
    int32_t step;
    uint64_t opts[3] = {0, 0, 1};
    if (act == g_cd_act && !act[0x11C] && *(int32_t *)(act + 0x110) > 1) g_cd_act = NULL;   /* that payment moved on */
    if (act[0x11C] || *(int32_t *)(act + 0x110) != 1) return;           /* polling in state 1 */
    ab = *(uint8_t **)(act + 0x210);
    step = *(int32_t *)(act + 0xDB0);
    if (!step_needs_distinct(ab, step)) return;
    think = (uint8_t *)think_of(act);
    if (!think || think[0x274]) return;                                 /* the player is still choosing */
    res = think + 0x128;
    if (*(int32_t *)(res + 0x10) != 0x12 || !result_repeats_card(res)) return;
    if (act != g_cd_act) { g_cd_act = act; g_cd_tries = 0; }
    if (g_cd_tries >= COST_DISTINCT_TRIES) {
        if (g_cd_tries++ == COST_DISTINCT_TRIES)
            elog("cost: the same card chosen again %d times (step %d): paid as chosen (not enough different cards)", COST_DISTINCT_TRIES, step);
        return;
    }
    act[0xDB6] = 1;
    if ((*(BuildRequestsFn **)ab)[30](ab, act + 0x218, step, opts)) {
        g_cd_tries++;
        *(int32_t *)(act + 0x114) = 1;                                  /* state 1 again */
        act[0x11C] = 1;
        elog("cost: the same card was chosen for two cost parts (step %d): choose again (%d/%d)", step, g_cd_tries, COST_DISTINCT_TRIES);
    }
}

static uint64_t costpay_hook(uint8_t *act)
{
    int32_t st = -1;   /* v10.6.7 E3: the state this update runs, for the "cards paid for this cost" record */
    uint64_t r;
    GUARDED("cost parts", cost_distinct_check(act));
    GUARDED("cost paid (before)", st = e3_cost_state(act));
    r = costpay_orig(act);
    GUARDED("cost paid", e3_cost_paid(act, st));
    GUARDED("DZ-BT11 E5 cost paid", dzbt11_e5_cost_paid(act, st));   /* DZ-BT11 E5 */
    GUARDED("DZ-BT12 E4 cost paid", dzbt12_e4_cost_paid(act, st));   /* DZ-BT12 E4: cost weights of the paid cards (condition 1330, number 227) */
    return r;
}

/* Primordial Heartblaze's Stride cost (v10.2). The patch cards/patches/heartblaze_stride.json gives 16 G units
 * the game's alternative-cost layout in their Stride step: [marker 0x10012, option 0 = the discard (condition
 * kind 18, count 0), option 1 = remove a Heartblaze (8818) from hand/drop (kind 18, count 1, zone 0x3300F1)].
 * The game asks "Select the cost to pay" for every such cost, the unpayable option only greyed, so EVERY
 * stride of those units asked, even for players without a Heartblaze. Before the costs are checked or built
 * (ability vf30 0x1400ac100(ability, cost context: +4 player, step, options)), the step is switched to the
 * plain layout [the discard, no condition] (count 1; the marker parked in slot 1, unread) while the player has
 * no Heartblaze in hand or drop or no clan-icon vanguard, and back to the choice layout when they have one.
 * Cost entries are 0x74 bytes (+0xC own slot number). Both players' games decide it from the same state when
 * the payment builds its requests (cost payment state 0 calls vf30), so online play stays in step. */
#define HB_CARD 8818
#define CE_SIZE 0x74
#define CE(ab, step, i) ((ab) + 0x220 + (size_t)(step) * 0x568 + (size_t)(i) * CE_SIZE)
#define CE_COUNT(ab, step) (*(int32_t *)((ab) + 0x128 + (size_t)(step) * 0x568 + 0xF4))
typedef uint8_t (*CostsPayableFn)(uint8_t *ab, uint8_t *cctx, int32_t step, void *opts);
static CostsPayableFn costs_payable_orig;

static int hb_alt_entry(const uint8_t *e)
{
    return *(const uint32_t *)(e + 0x6C) == 0x10021 && *(const uint32_t *)(e + 0x40) == 0x3300F1 &&
           *(const int32_t *)(e + 0x48) == 1 && *(const int32_t *)(e + 0x4C) == HB_CARD &&
           *(const int32_t *)(e + 0x38) == 18 && *(const int32_t *)(e + 0x3C) == 1;
}

/* 1 = choice layout, 2 = plain layout (set by hb_set), 0 = not a Heartblaze Stride cost */
static int hb_layout(uint8_t *ab, int32_t step)
{
    uint8_t *e0, *e1;
    if (!ab || *(uint8_t **)ab != g_table_ability_vtbl || step < 0 || step >= *(int32_t *)(ab + 0x124)) return 0;
    e0 = CE(ab, step, 0);
    e1 = CE(ab, step, 1);
    if (!hb_alt_entry(CE(ab, step, 2))) return 0;
    if (CE_COUNT(ab, step) == 3 && *(uint32_t *)(e0 + 0x6C) == 0x10012 &&
        *(int32_t *)(e1 + 0x38) == 18 && *(int32_t *)(e1 + 0x3C) == 0) return 1;
    if (CE_COUNT(ab, step) == 1 && *(uint32_t *)(e1 + 0x6C) == 0x10012 && *(int32_t *)(e0 + 0x38) == 0) return 2;
    return 0;
}

static void hb_set(uint8_t *ab, int32_t step, int plain)
{
    uint8_t tmp[CE_SIZE], *e0 = CE(ab, step, 0), *e1 = CE(ab, step, 1);
    memcpy(tmp, e0, CE_SIZE);
    memcpy(e0, e1, CE_SIZE);
    memcpy(e1, tmp, CE_SIZE);
    *(int32_t *)(e0 + 0x0C) = 0;
    *(int32_t *)(e1 + 0x0C) = 1;
    if (plain) {                                    /* slot 0: the discard, as an unconditional cost */
        *(int32_t *)(e0 + 0x38) = 0;
        *(int32_t *)(e0 + 0x3C) = 0;
        CE_COUNT(ab, step) = 1;
    } else {                                        /* slot 1: the discard as option 0 again */
        *(int32_t *)(e1 + 0x38) = 18;
        *(int32_t *)(e1 + 0x3C) = 0;
        CE_COUNT(ab, step) = 3;
    }
}

/* the patch's option 1 can be paid: a Heartblaze in hand (query zone 5) or drop (7), clan-icon vanguard */
static int hb_payable(uint16_t player)
{
    static uint8_t q[0x700];
    uint32_t id = HB_CARD;
    uint8_t *vc = vanguard_record(player);
    if (!vc || clan_of(vc) == 0) return 0;
    cq_init(q);
    *(uint16_t *)q = player;
    cq_zone(q, 5, -1);
    cq_zone(q, 7, -1);
    cq_name(q, 2, 1, (void *)card_name_of(&id), 0, 0);
    return cq_count(q) > 0;
}
static int (*hb_payable_fn)(uint16_t player) = hb_payable;
static int hb_switches;

static uint8_t costs_payable_hook(uint8_t *ab, uint8_t *cctx, int32_t step, void *opts)
{
    GUARDED("Heartblaze stride cost", {
        int lay = hb_layout(ab, step);
        if (lay && cctx) {
            int plain = !hb_payable_fn(*(uint16_t *)(cctx + 4));
            if (plain != (lay == 2)) {
                hb_set(ab, step, plain);
                if (hb_switches++ < 50)
                    elog("Heartblaze stride cost: card %u %s", *(uint32_t *)CE(ab, step, 0),
                         plain ? "plain discard (no Heartblaze to remove)" : "choice (a Heartblaze can be removed)");
            }
        }
    })
    return costs_payable_orig(ab, cctx, step, opts);
}

/* vanguard_placed_events 0x140315b80(unused, card, record, ride): the events of a card placed on VC (1, 42,
 * 82, 119, 230, 321, ...); ride passes 1 (and the old vanguard's record), stride 0. */
typedef void (*VgPlacedFn)(uint16_t player, void *card, uint8_t *rec, uint8_t ride);
static VgPlacedFn vanguard_placed_events;

static uint8_t dl_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    GUARDED("condition 1006/1007", {
        uint8_t *leader = (uint8_t *)LIVE((uint8_t *)ctx);
        if (kind == 1006) {
            uint8_t *mate = dl_marked_mate(leader);
            r = mate && (FC_FLAGS(mate) & ATTACHED_FLAG);
        } else {
            uint16_t p = OWNER((uint8_t *)ctx) & 1;
            r = !(leader && g_dl_used[p].leader == leader && g_dl_used[p].leader_ver == FC_VERSION(leader) &&
                  dl_fresh(&g_dl_used[p]));
        }
    })
    return r;
}

static int32_t dl_mate_power(void *ctx)
{
    int32_t n = 0;
    GUARDED("number 133", {
        uint8_t *mate = dl_marked_mate((uint8_t *)LIVE((uint8_t *)ctx));
        if (mate && (FC_FLAGS(mate) & ATTACHED_FLAG)) n = card_power(mate);
    })
    return n;
}

/* Called from the effect dispatcher hook for actions 441/442. */
static void *dl_effect(int16_t action, void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff,
                       uint8_t *targets, void *addl, int *handled)
{
    int n = targets ? *(int32_t *)(targets + 0xC) : 0;
    uint8_t **d = targets ? *(uint8_t ***)(targets + 0x18) : NULL;
    *handled = 1;
    if (action == 442) {
        GUARDED("action 442", {
            uint8_t *leader = n > 0 && d[0] ? d[0] : (uint8_t *)current_source();
            if (leader) {
                DlRecord *u = &g_dl_used[card_owner(leader) & 1];
                u->leader = leader; u->leader_ver = FC_VERSION(leader); u->turn = turn_no();
                elog("D-Legion used by card %u", FC_ID(leader));
            }
        })
        return NULL;
    }
    if (n <= 0 || !d[0]) {                                  /* nothing found: no mate */
        elog("D-Legion: 441 with no target (nothing chosen for the mate)");   /* v10.6.111: Thing Saver's soul Legion */
        return NULL;
    }
    g_dl_pending = d[0];
    g_dl_pending_turn = turn_no();
    *(int16_t *)(eff + 0x68) = 263;                         /* the game's attach, same arguments */
    g_dl_act = eff_orig(x, a, b, c, row, eff, targets, addl);
    g_dl_show = g_dl_act != NULL;                           /* show the mate once its move is over */
    g_dl_place_due = g_dl_act != NULL;                      /* vanguard placed events once it is marked */
    *(int16_t *)(eff + 0x68) = 441;
    elog("D-Legion: attaching card %u (act %p)", FC_ID(d[0]), g_dl_act);
    return g_dl_act;
}

/* The mate is in D-Legion now: run the game's "vanguard placed" events for it (v9.1). Called once, when its
 * 141 status is marked. Attach state 2 only queues the status appends (FightActAppendAdditional acts), so
 * v9 (which fired at state 2 and needed the mark) never fired them: Glory Maker did not trigger. */
static void dl_mate_placed(uint8_t *leader, uint8_t *mate)
{
    uint8_t rec[0xBA0];
    if (!g_dl_place_due || !mate || CARD_ZONE(mate) != 1) return;
    g_dl_place_due = 0;
    if (FC_FLAGS(leader) & 1) FC_FLAGS(mate) |= 1; else FC_FLAGS(mate) &= ~1u;   /* v10.6.9: leader's state */
    rec_init(rec, leader);
    vanguard_placed_events(card_owner(mate), mate, rec, 0);
    elog("D-Legion: mate %u placed on VC (vanguard placed events)", FC_ID(mate));
    legion_fire(leader, rec);                   /* v10.6.73: "when this unit performed Legion" (event 483, legion.c) */
}

/* v10.6.9 (user: "the skill is still Daiyusha's; Mukuro dominating Daikaiser could use Daiyusha's on-attack
 * skill because it was copied"). The attach (Silhouette code) gives the vanguard one status 142 per ability of
 * the attached card (attach state 2, 0x1400e2440: status_build kind 0x8E = (granter, ability index)) and
 * FightActAppendAdditional (update 0x14032b9c0) appends them; adding one registers the granted ability on the
 * vanguard (status add/remove handler 0x140113220). For a D-Legion mate those records are dropped from the act
 * before it runs, so the leader never gets the mate's abilities. The mate keeps its own: the AUTO trigger
 * check refuses cards with the attached flag (gate 0x14011a3f0, only called by the trigger check 0x140313a80),
 * so an active D-Legion mate is checked with that flag cleared. With fire_hook's re-fires the mate's "when this
 * unit attacks" / "at the end of the battle this unit attacked" trigger as its own abilities. */
static ActFn append_act_orig;
static int stand_replaced, rest_replaced;
static int dl_drop_mate_grants(uint8_t *act)
{
    int i, n, kept = 0, dropped = 0;
    uint8_t *recs;
    if (!g_dl_pending || g_dl_pending_turn != turn_no()) return 0;
    n = *(int32_t *)(act + 0x1B4);
    recs = *(uint8_t **)(act + 0x1C0);
    if (!recs || n <= 0 || n > 64) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs + (size_t)i * STATUS_SIZE;
        if (*(int32_t *)(r + 0x1C) == 142 && *(void **)r == g_dl_pending) { dropped++; continue; }
        if (kept != i) memmove(recs + (size_t)kept * STATUS_SIZE, r, STATUS_SIZE);
        kept++;
    }
    if (dropped) {
        *(int32_t *)(act + 0x1B4) = kept;
        elog("D-Legion: %d granted abilities of the mate %u not given to the leader", dropped, FC_ID(g_dl_pending));
    }
    return dropped;
}
static uint64_t append_act_hook(uint8_t *act)
{
    /* before the act's first state runs (it appends in state 0) */
    int32_t st = act ? (act[0x11C] ? *(int32_t *)(act + 0x114) : *(int32_t *)(act + 0x110)) : -1;
    if (st == 0) GUARDED("D-Legion grants", dl_drop_mate_grants(act));
    return append_act_orig(act);
}

typedef uint8_t (*RecGateFn)(uint8_t *rec);
static RecGateFn trig_gate_orig;
static uint8_t trig_gate_hook(uint8_t *rec)
{
    uint8_t r = trig_gate_orig(rec);
    if (!r && rec && (REC_FLAGS(rec) & ATTACHED_FLAG) && LIVE(rec)) {
        int mate = 0;
        GUARDED("D-Legion mate abilities", mate = dl_active_mate((uint8_t *)LIVE(rec)));
        if (mate) {
            uint8_t copy[0xBA0];
            memcpy(copy, rec, REC_SIZE);
            REC_FLAGS(copy) &= ~(uint32_t)ATTACHED_FLAG;
            r = trig_gate_orig(copy);
        }
    }
    if (r && rec && dzbt11_e4_auto_blocked(rec)) r = 0;   /* DZ-BT11 E4: action 512 */
    if (r) GUARDED("DZ-BT11 E2 Prison call", if (b11e2_trigger_blocked(rec)) r = 0);   /* DZ-BT11 E2 */
    return r;
}

/* Stand / rest together (CR 6.4.4: "when either of the units in the legion state stands or rests, both units
 * change to the same placement state"). card_stand 0x1401197f0 / card_rest 0x140119780 (card+0x5C bit 0) are
 * replaced (5 bytes + int3 padding up to the next function, 16 bytes each). So an attack rests both, the stand
 * phase stands both, and Daiyusha's "{STAND} this unit" stands Daikaiser too. The partner's field view is not
 * animated (state only). */
static uint8_t *dl_partner(uint8_t *card)
{
    int i;
    if (!card) return NULL;
    if (FC_FLAGS(card) & ATTACHED_FLAG) {
        if (!FC_LINKS(card)) return NULL;
        for (i = 0; i < FC_LINKS_N(card) && i < 8; i++)
            if (FC_LINKS(card)[i] && dl_marked_mate(FC_LINKS(card)[i]) == card) return FC_LINKS(card)[i];
        return NULL;
    }
    return dl_mate_of(card);
}
static void card_stand_hook(uint8_t *card)
{
    FC_FLAGS(card) |= 1;
    GUARDED("D-Legion stand", { uint8_t *p = dl_partner(card); if (p) FC_FLAGS(p) |= 1; })
}
static void card_rest_hook(uint8_t *card)
{
    FC_FLAGS(card) &= ~1u;
    GUARDED("D-Legion rest", { uint8_t *p = dl_partner(card); if (p) FC_FLAGS(p) &= ~1u; })
}

/* Domination (v10.6.11). Card flag 0x1000 (dominated; card_owner then returns the other player) is set and cleared
 * only through the card flag setter 0x1401198c0(card, flags, on): the dominate act 0x1400e66b0 sets it, 0x1400e1c36,
 * 0x1400eadb6 and 0x14014fdc0 clear it. CR 7.39.1.4: if either legion unit becomes dominated, the other does too,
 * so the setter is replaced (22 bytes + padding, 32-byte slot) and a D-Legion partner gets the same 0x1000 change.
 * Mukuro (D-SS09/017, "dominate all of your opponent's vanguards") with the Oboro crest (D-SS09/T01, "units
 * dominated by you lose all CONT and AUTO abilities and get +5000") then gives both +5000 and takes both units'
 * abilities: 13000+5000 + 13000+5000 = 36000, as in the official answer. */
static int flagset_replaced;
static void card_flag_hook(uint8_t *card, uint32_t flags, uint8_t on)
{
    if (on) FC_FLAGS(card) |= flags; else FC_FLAGS(card) &= ~flags;
    if (flags & FC_DOMINATED)
        GUARDED("D-Legion dominate", {
            uint8_t *p = dl_partner(card);
            if (p) { if (on) FC_FLAGS(p) |= FC_DOMINATED; else FC_FLAGS(p) &= ~(uint32_t)FC_DOMINATED; }
        })
}

/* After a status append for the pending mate: mark its 141/142 statuses on the leader as D-Legion. */
static void dl_mark_statuses(uint8_t *leader)
{
    int i, n;
    uint8_t *e;
    if (!g_dl_pending || !leader || g_dl_pending_turn != turn_no()) return;
    n = FC_STATUS_N(leader);
    e = FC_STATUS(leader);
    for (i = 0; e && i < n; i++, e += STATUS_SIZE) {
        int32_t kind = *(int32_t *)(e + 0x1C);
        if ((kind == 141 || kind == 142) && *(void **)e == g_dl_pending) {
            *(int32_t *)(e + 0x14) = DL_END;
            if (kind == 141) {
                DlRecord *m = &g_dl_mate[card_owner(leader) & 1];
                m->leader = leader; m->leader_ver = FC_VERSION(leader);
                m->mate = g_dl_pending; m->mate_ver = FC_VERSION(g_dl_pending); m->turn = turn_no();
                GUARDED("D-Legion mate placed", dl_mate_placed(leader, (uint8_t *)g_dl_pending));
            }
        }
    }
}

/* Showing the mate (v4). Attach state 1 moves the card with a FightActMove whose flags drop 0x800
 * ("insert at the front"), so the mate is appended as VC[1]. From the deck the append animation
 * (follow-up chooser 0x140104620: destination VC, previous zone not an RC) plays the normal ride
 * visual FightAnimActRideVanguard, whose state 2 marks the view of VC[1] "covered by the new vanguard"
 * (view +0x485 = 1, 0x140341f80): in a ride that is the old vanguard, here it is the mate, which then
 * stays hidden. Once the move is over (attach state >= 2) the game's own zone view refresh
 * 0x14034af80(anim manager 0x1400c51e0(), owner, zone 1) clears it, as the game does at stride end
 * (0x14010ec85). Visual only: it touches FightAnimCard fields and scene-node masks, no game logic. */
typedef void *(*AnimMgrFn)(void);
typedef void (*ZoneViewsFn)(void *mgr, uint16_t owner, uint16_t zone);
static AnimMgrFn anim_mgr;
static ZoneViewsFn zone_views_refresh;

/* FightActAttach update 0x1400e2a80: remember which attach act is running. */
static ActFn attach_update_orig;
static uint64_t attach_update_hook(uint8_t *act)
{
    void *prev = g_cur_attach;
    uint64_t r;
    if (g_dl_show && act && act == g_dl_act) {
        int32_t st = act[0x11C] ? *(int32_t *)(act + 0x114) : *(int32_t *)(act + 0x110);
        if (st >= 2) {
            g_dl_show = 0;
            GUARDED("D-Legion show mate", {
                uint8_t *mate = (uint8_t *)g_dl_pending;
                void *mgr = anim_mgr();
                if (mgr && mate && (FC_FLAGS(mate) & ATTACHED_FLAG)) {
                    zone_views_refresh(mgr, card_owner(mate), 1);
                    elog("D-Legion: mate %u shown", FC_ID(mate));
                }
            })
        }
    }
    g_cur_attach = act;
    r = attach_update_orig(act);
    g_cur_attach = prev;
    return r;
}

/* Is-rear-guard 0x14011a2a0(record): the attach act drops cards that are not rear-guards; let the
 * D-Legion mate (from the deck) through while its own attach act runs. Hot path: two compares. */
typedef uint8_t (*RecTestFn)(uint8_t *rec);
static RecTestFn is_rearguard_orig;
static uint8_t is_rearguard_hook(uint8_t *rec)
{
    if (g_dl_act && g_cur_attach == g_dl_act && rec && g_dl_pending && LIVE(rec) == g_dl_pending) return 1;
    return is_rearguard_orig(rec);
}

/* Status value 0x140112140(entry): status 141 adds the source's power. For a D-Legion mate (v10.6.11) the legion
 * power is a RULE, not an ability (CR 10.4.1.12.1 / 11.11.1.8; official Q&A: a dominated D-Legion attacks with
 * leader + mate power, and the Oboro crest's +5000 reaches both): while the leader is the attacking unit
 * (0x14014df00(game+0x6B0+0x60, 1) = the live attacker, the game's own "during the battle this unit attacks" test)
 * the marked 141 adds the mate's live power, otherwise nothing. v3-v10.6.10 did this with a CONT row on Daikaiser
 * (#4, number 133), which the Oboro crest's "lose all CONT and AUTO abilities" removed. */
typedef void *(*AttackerFn)(void *battle, uint8_t check);
static AttackerFn battle_attacker;
typedef int32_t (*StatusValueFn)(uint8_t *entry);
static StatusValueFn status_value_orig;
static int32_t status_value_hook(uint8_t *entry)
{
    if (entry && *(int32_t *)(entry + 0x1C) == 141 && *(int32_t *)(entry + 0x14) == DL_END) {
        int32_t v = 0;
        GUARDED("D-Legion power", {
            uint8_t *mate = *(uint8_t **)entry, *leader = dl_partner(mate), *g = game();
            if (g && leader && (FC_FLAGS(mate) & ATTACHED_FLAG) && battle_attacker(g + 0x6B0 + 0x60, 1) == leader)
                v = card_power(mate);
        })
        return v;
    }
    return status_value_orig(entry);
}

/* End phase 0x1400da49c (rax = record of an attached unit about to be collected for unattaching). */
static void endphase_unattach_cb(Regs *r)
{
    GUARDED("end phase unattach", {
        uint8_t *card = r->rax ? *(uint8_t **)(r->rax + 0xD0) : NULL;
        if (dl_is_mate(card) && !bt17_break_noted(card)) r->resume = (uint64_t)RVA(0x1400da4b7);   /* v10.6.128: a mate noted by action 908 is collected */
    })
}

/* FightActUnattach state 0x1400e2d90: a D-Legion mate goes to soul (the leader left VC). */
static ActFn unattach_orig;
static uint64_t unattach_hook(uint8_t *act)
{
    GUARDED("unattach", {
        if (*(int32_t *)(act + 0x120) == 0) {
            uint8_t *mate = *(uint8_t **)(act + 0x278), *ldr = *(uint8_t **)(act + 0x1A0);
            if (dl_is_mate(mate) && (FC_FLAGS(mate) & 0x8000)) {
                /* 2026-11-21 (user bug, 1.8.16-T: "the mate went in to soul and at the end of the turn i became gr 2"): Stride
                 * onto Legion made the mate a HEART of the G unit (gunits.c gu_lg_hearts, flag 0x8000); the Stride's unattach of
                 * the old vanguard's attached cards must leave it: no unlink, no move (state 0 skips both when +0x278 is NULL and
                 * ends the act). CR 10.27.4: the pair returns as a Legion at end of turn. */
                *(uint8_t **)(act + 0x278) = NULL;
                elog("D-Legion mate %u kept: a heart of the G unit (Legion heart mate kept); leader %u heart %d", FC_ID(mate),
                     ldr ? FC_ID(ldr) : 0, ldr ? (FC_FLAGS(ldr) & 0x8000) != 0 : 0);
            } else if (dl_is_mate(mate)) {
                int i;
                *(uint16_t *)(act + 0xD40) = FC_PLAYER(mate);   /* the owner, even while dominated */
                *(uint16_t *)(act + 0xD42) = bt17_break_noted(mate) ? 11 : 10;   /* soul; v10.6.128: drop for action 908 */
                for (i = 0; i < 2; i++) if (g_dl_mate[i].mate == mate) memset(&g_dl_mate[i], 0, sizeof g_dl_mate[i]);
                elog("D-Legion mate %u leaves with its leader: to soul; leader %u heart %d", FC_ID(mate), ldr ? FC_ID(ldr) : 0,
                     ldr ? (FC_FLAGS(ldr) & 0x8000) != 0 : 0);
            }
        }
    })
    return unattach_orig(act);
}

/* FightActUnattach update 0x1400e2ff0, state 1 (per card i, v9.5): the destination of card i is the dword
 * [act+0x180][i] (low word owner, high word zone/circle); if its circle is 0, state 2 asks the player where to call
 * it (think request, result into act+0xD40), else state 3 moves it at once. The end-phase unattach calls attached
 * units to RC that way, so riding over a D-Legion leader asked "call Daiyusha?" before unattach_hook sent it to
 * soul anyway. Mid hook at 0x1400e3144 (reached only from state 1, rbx = act, rsi = i): a D-Legion mate gets
 * {owner, 10 = soul} as its destination, so no question is asked. */
static int unattach_dest_hooked;
static void unattach_dest_cb(Regs *r)
{
    GUARDED("D-Legion unattach destination", {
        uint8_t *act = (uint8_t *)r->rbx;
        int32_t i = (int32_t)r->rsi;
        uint32_t *dest = act ? *(uint32_t **)(act + 0x180) : NULL;
        if (dest && i >= 0 && i < ACT_COUNT(act)) {
            uint8_t *card = (uint8_t *)LIVE(ACT_CARDS(act) + (size_t)i * REC_SIZE);
            if (card && dl_is_mate(card)) {
                dest[i] = (uint32_t)FC_PLAYER(card) | ((bt17_break_noted(card) ? 11u : 10u) << 16);   /* v10.6.128: drop for action 908 */
                if (FC_FLAGS(card) & 0x8000)   /* a heart mate: soul only so no call prompt; unattach_hook keeps it (no move) */
                    elog("D-Legion mate %u is a heart: no call prompt, kept by the unattach (Legion heart mate kept)", FC_ID(card));
                else
                    elog("D-Legion mate %u leaves with its leader: to soul, no call prompt", FC_ID(card));
            }
        }
    })
}

/* Field layout 0x140355570(fighter, side, position, index, out[9], flag): an attached unit at index 1 is
 * drawn 0.67 left of the vanguard; for a D-Legion pair shift both right by half that, so the pair is
 * centred on the VC (side 1 is mirrored). Fighter: VC card list count +0x4A4, cards +0x4B0. */
typedef uint64_t (*LayoutFn)(uint8_t *fighter, uint16_t side, int16_t pos, int32_t index, float *out, uint8_t *flag);
static LayoutFn layout_orig;
static int is_dlegion_pair(uint8_t *fighter)
{
    uint8_t **c;
    if (*(int32_t *)(fighter + 0x4A4) != 2 || !(c = *(uint8_t ***)(fighter + 0x4B0)) || !c[0] || !c[1]) return 0;
    if ((FC_FLAGS(c[0]) & ATTACHED_FLAG) || !(FC_FLAGS(c[1]) & ATTACHED_FLAG)) return 0;
    return dl_marked_mate(c[0]) == c[1];
}
static uint64_t layout_hook(uint8_t *fighter, uint16_t side, int16_t pos, int32_t index, float *out, uint8_t *flag)
{
    uint64_t r = layout_orig(fighter, side, pos, index, out, flag);
    if (pos == 1 && out && fighter && (index == 0 || index == 1) && side <= 1)
        GUARDED("D-Legion layout", { if (is_dlegion_pair(fighter)) out[0] += side == 1 ? -0.335f : 0.335f; })
    return r;
}

/* Both names (v4-v8, removed in v9): the leader also got the mate's names through card_extra_names
 * 0x140115a40. With the mate counting as a vanguard of its own, "a vanguard with X in its card name"
 * finds the mate itself, and the shared name made "units with different card names" (Daiyusha) treat
 * leader and mate as one card. */

/* ---- setup ---------------------------------------------------------------------------------- */

/* ---- card-text badges (v7) -------------------------------------------------------------------
 * The card-text renderer 0x1402baad0 draws icon code N (r14d at 0x1402bac58) as sprite N + 0x1F of
 * the shared sheet (rdi = 0x14027ffb0(0xd)), or N + 0x70 when [0x140c90290] == 1 (the small set).
 * Codes 0-49 are the game's own (44-49 = GB1-3, GB, LB4, LB5, drawn in text the game builds), so mod
 * badges are codes 50+ whose sprites atlas.py appends after the game's 243: code 50 + k = sprite
 * 243 + 2k (normal) / 244 + 2k (small). The hook rewrites the code so that base + code is that
 * sprite (212+ / 132+, outside the language-sheet list at 0x1407fcc90, max 43). The sheet object
 * (built by 0x1403b8340) has +0x18 = its GTSH chunk, whose +0xC is the sprite count: a sheet without
 * the badge sprites keeps the code as it is. */
#define BADGE_FIRST_CODE 50
#define BADGE_GAME_SPRITES 243
static int icon_hooked;

static uint32_t badge_code(uint32_t code, int half, const uint8_t *sheet)
{
    const uint8_t *gtsh;
    uint32_t sprite;
    if (code < BADGE_FIRST_CODE || code >= BADGE_FIRST_CODE + 64 || !sheet) return code;
    gtsh = *(const uint8_t *const *)(sheet + 0x18);
    if (!gtsh || memcmp(gtsh, "GTSH", 4) != 0) return code;
    sprite = BADGE_GAME_SPRITES + 2 * (code - BADGE_FIRST_CODE) + (half ? 1 : 0);
    if (sprite >= *(const uint32_t *)(gtsh + 0xC)) return code;
    return sprite - (half ? 0x70 : 0x1F);
}

static void icon_sprite_cb(Regs *r)
{
    GUARDED("card-text badge", {
        r->r14 = badge_code((uint32_t)r->r14, *(int32_t *)RVA(0x140c90290) == 1, (const uint8_t *)r->rdi);
    })
}

/* ---- extra shop booster packs (v8) ---------------------------------------------------------------
 * The shop (ShopRes singleton [0x140c62950], rebuilt on every shop visit by 0x14023bdb0) loads one rate file
 * per sold pack (table/shop/pack/rate/<code>/rate_<code>.tbb, 2 sections each) plus shop_msg.mbb (7 sections)
 * through the table loader 0x1402bbc50(this+0x1a8, char paths[57][128], 57), which flattens all sections:
 * 0-111 = rates (pack p at 2p+k), 112-118 = messages. The path list is built only for supply rows < 56.
 *  - mid hook 0x14023c11d (the loader call's arguments): pass a copy of the 57 paths plus one rate file per
 *    extra pack below whose supply row exists (built by modtool build-packs) -> its sections land at 119+.
 *  - 0x14023bc80 (rate row, sections <= 0x6f) and 0x14023bd10 (section count, <= 0x76) are replaced: pack 56+j's
 *    sections 112+2j / 113+2j are read from 119+2j / 120+2j; the two message-count callers (return addresses
 *    0x140243601 / 0x140243646, sections 0x76 / 0x75) keep the original rule.
 *  - shop_buy section 0 (one row per sold pack: u32 index, u32 price, u16 series tab) gets a VIRTUAL row per
 *    extra pack, only while the current ShopRes has loaded that pack's rates (count/row accessors 0x14023c1a0,
 *    0x14023c170, 0x14023c180 replaced). Without this DLL the game never sees the pack, so it cannot crash on it.
 * The featured cards (shop_buy section 7, row 3*index + k) and the pack art
 * (ui/supply/card_pack_language/list_pack_language/<code>_ListPack.tpc) are plain data from build-packs. */
static const struct { uint16_t index; const char *code; uint32_t price; uint16_t tab; } g_extra_shop[] = {
    {56, "DZ-BT09", 300, 4},    /* fan set: 300 VP, tab 4 = DZ-BT boosters (as DZ-BT08) */
    {57, "BT10", 200, 9},       /* v9.6 vintage fan set: 200 VP, tab 9 = vintage BT boosters (as BT01-BT09) */
    {58, "DZ-BT10", 300, 4},    /* v10.6.6 fan set: 300 VP, DZ-BT tab */
    {59, "BT11", 200, 9},       /* as donor DZ-BT11.0.0 (mod vintage_bt11): vintage tab 9 like BT10 */
    {60, "DZ-BT11", 300, 4},    /* as donor DZ-BT11.0.0 (mod dzbt11): DZ-BT tab */
    {61, "DZ-BT12", 300, 4},    /* ours, mod dzbt12: only listed while its tile is in supply_list (supply_has) */
    {62, "BT12", 200, 9},       /* ours, mod vintage_bt12; 63 = CUSTOM, a filter tile only */
    {64, "EB07", 200, 10},      /* ours, mod vintage_eb07_eb08_td12: Extra Booster tab, as EB05 */
    {65, "EB08", 200, 10},
    {67, "BT13", 200, 9},       /* ours, mod vintage_bt13: vintage tab 9; 66 = D-PR-2025, a filter tile only */
    {68, "BT14", 200, 9},       /* ours, mod vintage_bt14: vintage tab 9 */
    {69, "EB06", 200, 10},      /* ours, mod vintage_eb06_eb09: Extra Booster tab, as EB07 */
    {70, "EB09", 200, 10},
    {71, "BT15", 200, 9},       /* ours, mod vintage_bt15: vintage tab 9 */
    {72, "DZ-LBT02", 300, 5},   /* donor v10.6.67 Lyrical booster (mod dzlbt02): 300 VP, tab 5 = DZ-LBT01's;
                                   their row 64 = our EB07, so ours is 72 (v10.6.89) */
    {73, "FC02", 200, 10},      /* ours, mod vintage_fc02 (Fighters Collection 2014): Extra Booster tab, 200 VP (v10.6.98) */
    {74, "BT16", 200, 9},       /* ours, mod vintage_bt16: vintage tab 9 (v10.6.108) */
    {75, "EB10", 200, 10},
    {76, "EB11", 200, 10},      /* ours, mod vintage_eb11 (Requiem at Dusk): Extra Booster tab, 200 VP (v10.6.127) */
    {77, "EB12", 200, 10},      /* ours, mod vintage_eb12 (Waltz of the Goddess) */
    {78, "BT17", 200, 9},       /* ours, mod vintage_bt17 (Blazing Perdition): vintage tab 9 */
    {79, "G-BT01", 200, 9},     /* ours, mod vintage_g_bt01 (Generation Stride): vintage tab 9 (v10.6.168) */      /* ours, mod vintage_eb10 (Divas Duet): Extra Booster tab, 200 VP (v10.6.109) */
    /* 80 / 81 were DZ-TB01 / DZ-TB03 (Buddyfight, parked 2026-11-17, rows removed in v10.6.198): tiles reused */
    {80, "G-BT02", 200, 9},     /* ours, mod vintage_g_bt02 (Soaring Ascent of Gale & Blossom): vintage tab 9 (v10.6.198) */
    {81, "G-EB01", 200, 10},    /* ours, mod vintage_g_eb01 (Cosmic Roar): Extra Booster tab (v10.6.198) */
};
#define EXTRA_SHOP_MAX 26   /* v10.6.198: 24 -> 26 (arrays only) */
#define SHOP_FIRST_EXTRA_SECTION 119   /* 56 packs x 2 rate sections + 7 shop_msg sections */
typedef void *(*CtlRowFn)(void *ctl, int sec, int row);
typedef int (*CtlCountFn)(void *ctl, int sec);
typedef void *(*TableRowFn)(int table, int sec, int row);
typedef int (*TableCountFn)(int table, int sec);
static CtlRowFn ctl_row;
static CtlCountFn ctl_count;
static TableRowFn table_row;
static TableCountFn table_count;
static char g_shop_paths[57 + EXTRA_SHOP_MAX][128];
static int g_shop_extra, g_shop_extra_index[EXTRA_SHOP_MAX];
static uint8_t g_shop_vrow[EXTRA_SHOP_MAX][28];
static uint8_t *g_shop_res_loaded;
static int shop_hooked;

static int supply_has(uint16_t index, const char *code)
{
    int i, n = table_count(0x90, 0xE);   /* supply_list booster rows */
    for (i = 0; i < n; i++) {
        const uint8_t *row = (const uint8_t *)table_row(0x90, 0xE, i);
        if (row && *(const uint16_t *)(row + 0x20) == index && strncmp((const char *)row, code, 32) == 0)
            return 1;
    }
    return 0;
}

static void shop_paths_cb(Regs *r)
{
    uint8_t *res = (uint8_t *)r->rbx;
    int n = 0;
    memcpy(g_shop_paths, res + 0x2738, sizeof g_shop_paths[0] * 57);
    GUARDED("extra shop packs", {
        size_t i;
        for (i = 0; i < sizeof g_extra_shop / sizeof g_extra_shop[0] && n < EXTRA_SHOP_MAX; i++) {
            char under[32];
            size_t k;
            if (!supply_has(g_extra_shop[i].index, g_extra_shop[i].code)) continue;
            strncpy_s(under, sizeof under, g_extra_shop[i].code, _TRUNCATE);
            for (k = 0; under[k]; k++) if (under[k] == '-') under[k] = '_';
            sprintf_s(g_shop_paths[57 + n], sizeof g_shop_paths[0], "table/shop/pack/rate/%s/rate_%s.tbb",
                      g_extra_shop[i].code, under);
            memset(g_shop_vrow[n], 0, sizeof g_shop_vrow[n]);
            *(uint32_t *)(g_shop_vrow[n] + 0) = g_extra_shop[i].index;
            *(uint32_t *)(g_shop_vrow[n] + 4) = g_extra_shop[i].price;
            *(uint16_t *)(g_shop_vrow[n] + 8) = g_extra_shop[i].tab;
            g_shop_extra_index[n] = g_extra_shop[i].index;
            n++;
        }
    })
    g_shop_extra = n;
    g_shop_res_loaded = res;
    if (n) elog("shop: %d extra pack(s) added to the rate list", n);
    r->rdx = (uint64_t)g_shop_paths;
    r->r8 = 57 + n;
    r->rcx = (uint64_t)(res + 0x1A8);
    r->resume = (uint64_t)RVA(0x14023c131);   /* the loader call itself */
}

/* flat section for a rate section of pack sec/2 (-1 = none) */
static int shop_remap(int sec)
{
    int j;
    if (sec >= 0 && sec <= 0x6F) return sec;
    for (j = 0; j < g_shop_extra; j++)
        if (g_shop_extra_index[j] == sec / 2) return SHOP_FIRST_EXTRA_SECTION + 2 * j + (sec & 1);
    return -1;
}

static void *shop_rate_row(uint8_t *res, int sec, int row)
{
    int s = shop_remap(sec);
    return s < 0 ? NULL : ctl_row(res + 0x1A8, s, row);
}

static int shop_count_for(uint8_t *res, int sec, int message_caller)
{
    int s = message_caller ? -1 : shop_remap(sec);
    if (s >= 0) return ctl_count(res + 0x1A8, s);
    return (sec >= 0 && sec <= 0x76) ? ctl_count(res + 0x1A8, sec) : 0;
}

__declspec(noinline) static int shop_section_count(uint8_t *res, int sec)
{
    uint8_t *ret = (uint8_t *)_ReturnAddress();
    return shop_count_for(res, sec, ret == RVA(0x140243601) || ret == RVA(0x140243646));
}

/* the extra packs are sold only while the current shop object has loaded their rates */
static int shop_extra_active(void)
{
    uint8_t *res = *(uint8_t **)RVA(0x140c62950);
    int j;
    if (!g_shop_extra || !res || res != g_shop_res_loaded) return 0;
    for (j = 0; j < g_shop_extra; j++)
        if (ctl_count(res + 0x1A8, SHOP_FIRST_EXTRA_SECTION + 2 * j) <= 0 ||
            ctl_count(res + 0x1A8, SHOP_FIRST_EXTRA_SECTION + 2 * j + 1) <= 0) return 0;
    return 1;
}

static int shopbuy_count(int sec)
{
    int n;
    if ((unsigned)sec > 7) return 0;
    n = table_count(0xA9, sec);
    GUARDED("shop_buy count", { if (sec == 0 && shop_extra_active()) n += g_shop_extra; })
    return n;
}

static void *shopbuy_row(int sec, int row)
{
    void *v = NULL;
    if ((unsigned)sec > 7) return NULL;
    GUARDED("shop_buy row", {
        if (sec == 0 && shop_extra_active()) {
            int real = table_count(0xA9, 0);
            if (row >= real && row < real + g_shop_extra) v = g_shop_vrow[row - real];
        }
    })
    return v ? v : table_row(0xA9, sec, row);
}

static void *shopbuy_row0(int row)
{
    return shopbuy_row(0, row);
}

/* ---- draw rate above the Refresh Rate option (v9.2, from the "Nebula Knight's Path" session) ----------
 * The options' Refresh Rate (settings byte +0xF: 30 -> 30, anything else -> 60) is applied at every startup
 * (system init 0x1402d27f0 -> settings apply 0x140083a00 -> framework_set_draw_fps 0x140509fe0) and overrides
 * the drawTargetFps the framework read from scene_setting.json (modtool set-fps). Mid hook on the option's
 * 30/60 choice (0x140083b02): remember the configured draw rate (drawer +0xC8, read on the first call, before
 * anything changed it); when the option says 60 and the configured rate is higher, draw at the configured rate.
 * Default installs (scene_setting 60) are unchanged. Resumes at 0x140083b16 with eax = fps (the original
 * sign-extends a byte there, so rates above 127 would not survive it). */
static float g_cfg_draw_fps;
static int fps_hooked;

static float drawer_fps(void)
{
    uint8_t *fw = *(uint8_t **)RVA(0x14d32b010), *a, **b;
    if (!fw || !(a = *(uint8_t **)(fw + 0x10)) || !(b = *(uint8_t ***)(a + 0x80)) || !*b) return 0.0f;
    return *(float *)(*b + 0xC8);
}

/* v10.6.45 (fpsoption.c): the option can also be 90 or 120. Then the game draws at that rate and runs its logic at it
 * too (g_logic_want, applied by replay.c's rp_online_ticks on the next frame, held at 60 while online). 30 and 60 keep
 * scene_setting's logic rate (g_logic_cfg, read from the app before the first change). */
static float g_logic_want;   /* logic rate the last settings_apply asked for: > 0 that rate, < 0 scene_setting's, 0 none */
static float g_logic_cfg;    /* scene_setting's updateTargetFps (app+0x16c before anything changed it) */

static int draw_fps_choice(uint8_t option, float configured)
{
    if (option == 30) return 30;
    if (option > 60 && option <= 240) return option;   /* v10.6.45: 90 / 120 */
    return configured > 60.0f ? (int)configured : 60;
}

static void display_draw_rate(int fps);   /* display.c: refresh for full screen */

static void draw_fps_cb(Regs *r)
{
    uint8_t option = *(uint8_t *)(r->r14 + 0xF);
    int fps = option == 30 ? 30 : 60;
    GUARDED("draw rate", {
        if (g_cfg_draw_fps == 0.0f) g_cfg_draw_fps = drawer_fps();
        fps = draw_fps_choice(option, g_cfg_draw_fps);
        display_draw_rate(fps);
        g_logic_want = option > 60 && option <= 240 ? (float)option : -1.0f;   /* v10.6.45 */
    })
    r->rax = (uint32_t)fps;
    r->resume = (uint64_t)RVA(0x140083b16);
}

/* ---- fan characters (v9.7): fighters / navigators ported from Dear Days 1 ----------------------
 * A character is a number N (DD2 1-46). The exe keeps some per-character numbers in tables built on
 * the stack (47 slots, ids >= 47 get 0) or in 58-slot tables (47-57 empty: slots the developers
 * reserved), so a new character needs (v9.7.1 adds the deck Fighter list, see below):
 *  - its story / navigator portrait redirected: story NPCs use ui/adv/ch/47-62, so CommonCharaRes
 *    (path builder 0x14006c560, kind 0) loads ui/adv/chf/NN/ for fan characters (modding/fanchars.py
 *    writes the files there); kinds 1-3 (fight HUD face, cut-in face, cut-in body) keep their paths.
 *  - cut-in scales (0x14006b240 / 0x14006b4d0 / 0x14006b6f0, float per character) and position
 *    offsets (0x14006b360 / 0x14006b580 x,y per character; 0x14006af10 two x,y sets, 58 slots): a mid
 *    hook right before each table read writes the character's value into slot 0 (character 0 does not
 *    exist) and points the index there.
 *  - voices: fight line L plays key table[N] + L (0x14016c4b0; base getter 0x14016c050; both build a
 *    58-slot table whose 47-57 are 0), menu line L plays 0x140bcd2d0[N] + L (writable .data, 58 slots,
 *    47-57 = character 1's lines); keys are bank << 24 | id rows of snddata_win (fanchars.py appends the
 *    rows to the always-loaded group 115). The bank functions (0x1402c84f0 and inlined copies) give 0
 *    for N >= 47, so the key carries the bank byte itself.
 * Inert without the data: nothing in the unmodded game uses characters 47-57. */
typedef struct FanChar {
    int id;
    uint32_t fight_key, com_key;            /* key of fight line 1 / menu line 1 */
    float s240, s4d0, s6f0;                 /* cut-in scales */
    float o360[2], o580[2], oafa[2], oafb[2];  /* position offsets */
    int layout;                             /* v10.6.21: > 0 = laid out like that DD2 character (its slots) */
} FanChar;
static const FanChar g_fan_chars[] = {
    /* generated from modding/chars/*.json by fanchars.py specs: scales are DD1's own values, offsets
       borrowed from the DD2 characters with the closest art layout (tune per character if needed) */
    /* 47 Chrono Shindou (DD1 32) */
    {47, 0x10000000u, 0x100000c8u, 0.90f, 0.80f, 0.80f, {-100.0f, -50.0f}, {-310.0f, 10.0f},
     {-232.0f, -84.0f}, {10.0f, 26.0f}},
    /* 48 Aichi Sendou (DD1 26) */
    {48, 0x10000100u, 0x100001c8u, 0.90f, 0.90f, 0.80f, {-300.0f, -80.0f}, {-240.0f, 50.0f},
     {-229.0f, -87.0f}, {8.0f, 14.0f}},
    /* 49 Toshiki Kai (DD1 27) */
    {49, 0x10000200u, 0x100002c8u, 0.90f, 0.90f, 0.80f, {-100.0f, -50.0f}, {-270.0f, 0.0f},
     {-238.0f, -36.0f}, {14.0f, 28.0f}},
    /* 50 Ren Suzugamori (DD1 28) */
    {50, 0x10000300u, 0x100003c8u, 0.90f, 0.90f, 0.80f, {-330.0f, -80.0f}, {-270.0f, 0.0f},
     {-213.0f, -50.0f}, {13.0f, 30.0f}},
    /* 51 Sophie Belle (DD1 35) */
    {51, 0x10000400u, 0x100004c8u, 0.90f, 0.90f, 0.80f, {-200.0f, -50.0f}, {-200.0f, 0.0f},
     {-225.0f, -73.0f}, {12.0f, 22.0f}},
    /* 52 Samuel Fredson (DD1 36) */
    {52, 0x10000500u, 0x100005c8u, 0.90f, 0.90f, 0.80f, {-160.0f, -40.0f}, {-340.0f, 0.0f},
     {-215.0f, -61.0f}, {14.0f, 14.0f}},
    /* 53 Shinobu Kajita (DD1 10) */
    {53, 0x10000600u, 0x100006c8u, 0.90f, 0.90f, 0.85f, {-240.0f, -90.0f}, {-250.0f, 0.0f},
     {-234.0f, -45.0f}, {-1.0f, 17.0f}},
    /* 54 Haruka Sokawa (DD1 11) */
    {54, 0x10000700u, 0x100007c8u, 0.90f, 0.90f, 0.85f, {-280.0f, -90.0f}, {-220.0f, 0.0f},
     {-238.0f, -36.0f}, {14.0f, 28.0f}},
};
#define FAN_COUNT (sizeof g_fan_chars / sizeof g_fan_chars[0])

/* v10.6.21: custom fighters (modding/fankit.py: art painted on a DD2 fighter's canvas) come from
 * vgdd2_fanchars.txt next to VGDD2.exe, written by fanchars.py: one "N L" line each = character N (47-57)
 * laid out like DD2 character L (1-46: the hooks point the table index at L's own slot), voice keys as
 * fanchars.py makes them (bank 16, id (N-47)*256, menu +200). A listed number replaces a built-in entry.
 * v10.6.23: or "N" + the 11 values of a built-in entry (scales 240 / 4d0 / 6f0, offsets 360 / 580 / af10 A / B)
 * for fan fighters with Dear Days 1 art past the built-in ones.
 * g_fans = the list + the built-in entries it does not replace. */
#define FAN_LIST_FILE "vgdd2_fanchars.txt"
#define FAN_LAST 199                        /* v10.6.148: highest fan character (100-109 and 200+ are story characters in common.mbb) */
#define FAN_MAX 160
#define FAN_NUMBER_OK(n) ((n) >= 47 && (n) <= FAN_LAST && !((n) >= 100 && (n) <= 109))
static FanChar g_fans[FAN_MAX];
static size_t g_fan_n, g_fan_listed;        /* all / from the list file (they come first) */

static void fan_merge(const char *list)
{
    size_t i, j;
    const char *p = list;
    g_fan_n = 0;
    while (p && *p) {
        char line[192];
        int n = 0, k, ok = 0;
        float v[11];
        const char *eol = strchr(p, '\n');
        size_t len = eol ? (size_t)(eol - p) : strlen(p);
        if (len >= sizeof line) len = sizeof line - 1;
        memcpy(line, p, len);
        line[len] = 0;
        /* "N L" (laid out like DD2 character L) or, v10.6.23, "N s240 s4d0 s6f0 o360x o360y o580x o580y oafAx
           oafAy oafBx oafBy" (the fighter's own values, like the built-in entries: DD1 art) */
        k = sscanf_s(line, "%d %f %f %f %f %f %f %f %f %f %f %f", &n, &v[0], &v[1], &v[2], &v[3], &v[4], &v[5], &v[6],
                     &v[7], &v[8], &v[9], &v[10]);
        if (FAN_NUMBER_OK(n)) {
            if (k == 2) ok = v[0] >= 1.0f && v[0] <= 46.0f && v[0] == (float)(int)v[0];
            else if (k == 12) {
                ok = 1;
                for (i = 0; i < 11; i++)
                    if (i < 3 ? !(v[i] > 0.0f && v[i] <= 4.0f) : !(v[i] >= -4000.0f && v[i] <= 4000.0f)) ok = 0;
            }
        }
        if (ok) {
            for (j = 0; j < g_fan_n && g_fans[j].id != n; j++) {}
            if (j == g_fan_n && g_fan_n == FAN_MAX) elog("fan characters: %d dropped, more than %d", n, FAN_MAX);
            if (j == g_fan_n && g_fan_n < FAN_MAX) {
                FanChar *c = &g_fans[g_fan_n++];
                memset(c, 0, sizeof *c);
                c->id = n;
                c->fight_key = 0x10000000u + (uint32_t)(n - 47) * 0x100u;
                c->com_key = c->fight_key + 200u;
                if (k == 2) c->layout = (int)v[0];
                else {
                    c->s240 = v[0]; c->s4d0 = v[1]; c->s6f0 = v[2];
                    c->o360[0] = v[3]; c->o360[1] = v[4]; c->o580[0] = v[5]; c->o580[1] = v[6];
                    c->oafa[0] = v[7]; c->oafa[1] = v[8]; c->oafb[0] = v[9]; c->oafb[1] = v[10];
                }
            }
        }
        p = eol ? eol + 1 : NULL;
    }
    g_fan_listed = g_fan_n;
    for (i = 0; i < FAN_COUNT; i++) {
        for (j = 0; j < g_fan_n && g_fans[j].id != g_fan_chars[i].id; j++) {}
        if (j == g_fan_n && g_fan_n < FAN_MAX) g_fans[g_fan_n++] = g_fan_chars[i];
    }
}

static const FanChar *fan_char(int64_t id)
{
    size_t i;
    for (i = 0; i < g_fan_n; i++)
        if (g_fans[i].id == (int)id) return &g_fans[i];
    return NULL;
}

/* CommonCharaRes path builder: (id, kind, char out[3][0x80]) -> 1 if the kind is known. */
typedef uint8_t (*CharaPathsFn)(int id, int kind, char *out);
static CharaPathsFn chara_paths_orig;
static uint8_t chara_paths_hook(int id, int kind, char *out)
{
    if (id > 46 && !fan_char(id)) id = 1;   /* v10.6.163: a fighter this game lacks: character 1 stands in */
    if (kind == 0 && fan_char(id)) {
        uint8_t done = 0;
        GUARDED("fan portrait paths", {
            sprintf_s(out, 0x80, "ui/adv/chf/%02d/ch_%03d.gtx", id, id);
            sprintf_s(out + 0x80, 0x80, "ui/adv/chf/%02d/ch_%02d.tpc", id, id);
            sprintf_s(out + 0x100, 0x80, "ui/adv/chf/%02d/ch_%02d_pk.cmp", id, id);
            done = 1;
        })
        if (done) return 1;
    }
    return chara_paths_orig(id, kind, out);
}

/* v10.6.45-56 moved the CPU list plate sprite here (fan_plate_sprite_cb at 0x1401ed4b0). v10.6.57: navpic.c's hook at
 * 0x1401ed656, right after the sprite is computed, now picks every fan picture (nav_own_sprite), so that hook is gone:
 * both together moved each plate one fighter on (user screenshots 2026-11-03: Chrono showed Misaki, Misaki showed Matt). */

/* Table mid hooks: the index register holds the character; fan characters get slot 0. v10.6.160: a fighter in another outfit
   is laid out like that outfit's character (Kai 49 in Reverse = 61's "61 1" line, not 49's own DD1 values). */
static int sk_dressed(int character);        /* skins.c: the outfit's character, or the character itself */
static const FanChar *fan_char_drawn(int64_t id)
{
    const FanChar *c = fan_char(sk_dressed((int)id));
    return c ? c : fan_char(id);
}
static void fan_float_slot(Regs *r, uint64_t *reg, size_t field)
{
    const FanChar *c = fan_char_drawn((int32_t)*reg);
    if (!c) return;
    GUARDED("fan table value", {
        if (c->layout) *reg = (uint64_t)c->layout;
        else {
            *(float *)r->rsp = *(const float *)((const uint8_t *)c + field);
            *reg = 0;
        }
    })
}
static void fan_pair_slot(uint64_t *reg, size_t field, uint8_t *table)
{
    const FanChar *c = fan_char_drawn((int32_t)*reg);
    if (!c) return;
    GUARDED("fan table pair", {
        if (c->layout) *reg = (uint64_t)c->layout;
        else {
            memcpy(table, (const uint8_t *)c + field, 8);
            *reg = 0;
        }
    })
}
static void fan_s240_cb(Regs *r) { fan_float_slot(r, &r->rdx, offsetof(FanChar, s240)); }
static void fan_s4d0_cb(Regs *r) { fan_float_slot(r, &r->rcx, offsetof(FanChar, s4d0)); }
static void fan_s6f0_cb(Regs *r) { fan_float_slot(r, &r->rcx, offsetof(FanChar, s6f0)); }
static void fan_o360_cb(Regs *r) { fan_pair_slot(&r->rdx, offsetof(FanChar, o360), (uint8_t *)r->rsp); }
static void fan_o580_cb(Regs *r) { fan_pair_slot(&r->rdx, offsetof(FanChar, o580), (uint8_t *)r->rsp); }
static void fan_oaf_cb(Regs *r)
{
    const FanChar *c = fan_char_drawn((int32_t)r->r8);
    if (!c) return;
    GUARDED("fan portrait offsets", {
        if (c->layout) r->r8 = (uint64_t)c->layout;
        else {
            memcpy((uint8_t *)r->rsp, c->oafa, 8);          /* set A: [rsp + id*8]          */
            memcpy((uint8_t *)r->rbp + 0xd0, c->oafb, 8);   /* set B: [rbp + id*8 + 0xd0]   */
            r->r8 = 0;
        }
    })
}

/* Fight voice base getter 0x14016c050: the 58-slot table is at rsp; fill the fan character's slot. */
static void fan_fight_base_cb(Regs *r)
{
    const FanChar *c = fan_char((int32_t)r->rcx);
    if (!c) return;
    /* v10.6.188: for 58+ the getter reads slot 1 (cmovb at 0x14016c12a: index 1 when ecx >= 58) = character 1's base, so the
       game's card voice rows (0x140114510: ace ride lines) and the premium ride / ability link cut-in voices worked out a
       line from Yuki's base and played nothing (user 2026-11-16: Kenji, Christopher Lo). Slot 1 of this call's own stack
       table gets the fan fighter's key instead. */
    if (c->id >= 58) {
        GUARDED("fan fight voice base 58+", ((uint32_t *)r->rsp)[1] = c->fight_key);
        return;
    }
    /* v10.6.21: slots 55-57 are written by the instructions right after this point (mov [r11-0x1c], rax =
       slots 55-56; mov [r11-0x14], eax = slot 57), so for those characters the key goes into rax */
    GUARDED("fan fight voice base", {
        if (c->id <= 54) ((uint32_t *)r->rsp)[c->id] = c->fight_key;
        else if (c->id == 56) r->rax = (uint64_t)c->fight_key << 32;
        else r->rax = c->fight_key;
    })
}

/* Fight voice 0x14016c4b0: (character, line, alternative player) -> sound handle. */
typedef int32_t (*FightVoiceFn)(int chara, int line, uint8_t alt);
typedef int32_t (*PlayFn)(uint32_t key, int bank);
static FightVoiceFn fight_voice_orig;
static PlayFn play_voice, play_voice_alt;
static int sk_voice_line(int chara, int index);   /* skins.c v10.6.160: voice moments, 2nd / 3rd drive check line */
static volatile int sk_saying;
static int32_t fight_voice_hook(int chara, int line, uint8_t alt)
{
    const FanChar *c = fan_char(chara);
    if (!c && sk_saying) return -1;              /* our lines are fan fighters' only (a game character's index 135+ is someone else's) */
    if (c && line >= 0) GUARDED("fan voice moment", line = sk_voice_line(chara, line));
    if (c && line >= 0) {
        int32_t h = -1;
        GUARDED("fan fight voice", { h = alt ? play_voice_alt(c->fight_key + (uint32_t)line, 0) :
                                              play_voice(c->fight_key + (uint32_t)line, 0); })
        return h;
    }
    return fight_voice_orig(chara, line, alt);
}

/* Deck accessories (menu::AccessoryCustom): the Fighter list (kind 7) offers characters 0..count-1 where
 * count is hard-coded 47 (0x1401c8460 case 7: mov r8d, 0x2f -> raised to the highest fan number + 1), and
 * shows those the unlock check 0x1401c8ef0 (this, kind, index) passes: achievement row index-1, then for
 * characters >= 37 the DLC check 0x14025df40, which says "not owned" for anything past 46. Fan
 * characters are free: the hook answers yes for them. */
typedef uint8_t (*AccUnlockFn)(void *self, int kind, int index);
static AccUnlockFn acc_unlock_orig;
static int sk_hidden(int character);         /* skins.c v10.6.157: a character that is only another fighter's outfit */
static uint8_t acc_unlock_hook(void *self, int kind, int index)
{
    if (kind == 7 && sk_hidden(index)) return 0;
    if (kind == 7 && fan_char(index)) return 1;
    return acc_unlock_orig(self, kind, index);
}

/* Like hook(), for a function whose first `pi_len` bytes are position independent and are followed by
 * `lea rdi, [rip + d]` loading __ImageBase (expect covers both): the trampoline loads the base with an
 * absolute mov instead. */
static void *hook_base_lea(const char *name, uint8_t *site, const uint8_t *expect, size_t pi_len, void *detour)
{
    size_t len = pi_len + 7;
    uint8_t *tramp;
    DWORD old;
    if (memcmp(site, expect, len) != 0 || site[pi_len] != 0x48 || site[pi_len + 1] != 0x8d || site[pi_len + 2] != 0x3d ||
        site + len + *(int32_t *)(site + pi_len + 3) != g_base) {
        elog("hook %s: unexpected bytes at %p, NOT installed", name, (void *)site);
        return NULL;
    }
    tramp = (uint8_t *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!tramp) return NULL;
    memcpy(tramp, site, pi_len);
    tramp[pi_len] = 0x48; tramp[pi_len + 1] = 0xBF;                          /* mov rdi, imm64 */
    *(uint64_t *)(tramp + pi_len + 2) = (uint64_t)g_base;
    tramp[pi_len + 10] = 0xFF; tramp[pi_len + 11] = 0x25; memset(tramp + pi_len + 12, 0, 4);
    *(uint64_t *)(tramp + pi_len + 16) = (uint64_t)(site + len);
    if (!VirtualProtect(site, len, PAGE_EXECUTE_READWRITE, &old)) return NULL;
    site[0] = 0xFF; site[1] = 0x25; memset(site + 2, 0, 4);
    *(uint64_t *)(site + 6) = (uint64_t)detour;
    memset(site + 14, 0x90, len - 14);
    VirtualProtect(site, len, old, &old);
    FlushInstructionCache(GetCurrentProcess(), site, len);
    elog("hook %s installed at %p", name, (void *)site);
    return tramp;
}

static int fan_hooked;

/* The 58-slot menu voice table (slots 47-57 hold character 1's base 0x10001f0) and the deck Fighter list
 * count (0x1401c84d9: mov r8d, 47 -> the highest fan number + 1). Again-callable (self test). */
static int fan_apply_tables(void)
{
    uint32_t *com_table = (uint32_t *)RVA(0x140bcd2d0);
    uint8_t *count = RVA(0x1401c84d9);
    size_t i;
    int ok = 1, top = 47;
    for (i = 0; i < g_fan_n; i++) {
        DWORD old;
        int id = g_fans[i].id;
        if (id >= 58) { if (id + 1 > top) top = id + 1; continue; }   /* v10.6.51 (58), v10.6.58 (59-60): past the 58-slot table; lookups 0x1402c8530 / 0x1402c8570 answer "no voice" */
        if (id < 47 || id > 57 || (com_table[id] != 0x10001f0u && com_table[id] != g_fans[i].com_key)) { ok = 0; continue; }
        if (VirtualProtect(&com_table[id], 4, PAGE_READWRITE, &old)) {
            com_table[id] = g_fans[i].com_key;
            VirtualProtect(&com_table[id], 4, old, &old);
        }
        if (id + 1 > top) top = id + 1;
    }
    if (count[0] == 0x41 && count[1] == 0xb8 && *(uint32_t *)(count + 2) >= 47 && *(uint32_t *)(count + 2) <= FAN_LAST + 1) {
        DWORD old;
        if (VirtualProtect(count + 2, 4, PAGE_EXECUTE_READWRITE, &old)) {
            *(uint32_t *)(count + 2) = (uint32_t)top;
            VirtualProtect(count + 2, 4, old, &old);
            FlushInstructionCache(GetCurrentProcess(), count + 2, 4);
            elog("fan deck fighter list: %d characters", top);
        } else ok = 0;
    } else {
        elog("fan deck fighter list: unexpected bytes at 0x1401c84d9, NOT changed");
        ok = 0;
    }
    return ok;
}

static void install_fan_chars(void)
{
    static const uint8_t unlock_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x57, 0x48, 0x83, 0xec, 0x20,
                                           0x45, 0x32, 0xdb, 0x48, 0x8d, 0x3d, 0xfc, 0x70, 0xe3, 0xff};
    static const uint8_t paths_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10,
                                          0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t s240_bytes[] = {0xc7, 0x40, 0xe8, 0x66, 0x66, 0x66, 0x3f, 0xc7, 0x40, 0xec,
                                         0x66, 0x66, 0x66, 0x3f, 0xc7, 0x40, 0xf0, 0x66, 0x66, 0x66, 0x3f};
    static const uint8_t s6f0_bytes[] = {0xc7, 0x40, 0xe8, 0xcd, 0xcc, 0x4c, 0x3f, 0xc7, 0x40, 0xec,
                                         0xcd, 0xcc, 0x4c, 0x3f, 0xc7, 0x40, 0xf0, 0xcd, 0xcc, 0x4c, 0x3f};
    static const uint8_t o360_bytes[] = {0xc7, 0x45, 0x70, 0x00, 0x00, 0x96, 0xc3, 0xc7, 0x45, 0x74,
                                         0x00, 0x00, 0x0c, 0xc3};
    static const uint8_t o580_bytes[] = {0xc7, 0x45, 0x70, 0x00, 0x80, 0x9d, 0xc3, 0xc7, 0x45, 0x74,
                                         0x00, 0x00, 0x8c, 0x42};
    static const uint8_t oaf_bytes[] = {0x0f, 0x29, 0x85, 0x50, 0x02, 0x00, 0x00, 0x0f, 0x29, 0x85,
                                        0x70, 0x02, 0x00, 0x00};
    static const uint8_t base_bytes[] = {0x49, 0x89, 0x43, 0xe4, 0x41, 0x89, 0x43, 0xec, 0xb8, 0x01,
                                         0x00, 0x00, 0x00, 0x0f, 0x42, 0xc1};
    static const uint8_t voice_bytes[] = {0x4c, 0x8b, 0xdc, 0x49, 0x89, 0x5b, 0x08, 0x49, 0x89, 0x6b,
                                          0x10, 0x49, 0x89, 0x73, 0x18};
    char path[MAX_PATH], list[2048];
    char *slash;
    FILE *f = NULL;
    size_t n = 0;
    int ok;
    if (GetModuleFileNameA(NULL, path, MAX_PATH) && (slash = strrchr(path, '\\')) != NULL) {
        strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), FAN_LIST_FILE);
        if (fopen_s(&f, path, "rb") == 0 && f) {
            n = fread(list, 1, sizeof list - 1, f);
            fclose(f);
        }
    }
    list[n] = 0;
    /* v10.6.51: mod dd2_rp_fighters' fighters, only while the launcher has it on (with it off, a listed number would show in the deck
       Fighter list with no art); v10.6.146: mod ex_fighters' the same way */
    if (GetModuleFileNameA(NULL, path, MAX_PATH) && (slash = strrchr(path, '\\')) != NULL) {
        static const char *const fan_mods[] = {"dd2_rp_fighters", "ex_fighters"};
        char mods[4096], key[64], file[96];
        size_t got = 0, m;
        const char *on;
        strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), "modloader\\set_mods.json");
        if (fopen_s(&f, path, "rb") == 0 && f) {
            got = fread(mods, 1, sizeof mods - 1, f);
            fclose(f);
        }
        mods[got] = 0;
        for (m = 0; m < sizeof fan_mods / sizeof fan_mods[0]; m++) {
            sprintf_s(key, sizeof key, "\"%s\"", fan_mods[m]);
            on = strstr(mods, key);
            if (!on || (on = strchr(on + strlen(key), ':')) == NULL || strstr(on, "true") == NULL || strstr(on, "true") - on >= 8) continue;
            sprintf_s(file, sizeof file, "mods\\%s\\fanchars.txt", fan_mods[m]);
            strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), file);
            if (n < sizeof list - 2 && fopen_s(&f, path, "rb") == 0 && f) {
                list[n++] = '\n';
                n += fread(list + n, 1, sizeof list - 1 - n, f);
                fclose(f);
            }
        }
    }
    list[n] = 0;
    fan_merge(list);
    play_voice = (PlayFn)RVA(0x1400777a0);
    play_voice_alt = (PlayFn)RVA(0x1400777f0);
    ok = fan_apply_tables();
    chara_paths_orig = (CharaPathsFn)hook("fan portrait paths", RVA(0x14006c560), paths_bytes, sizeof paths_bytes, (void *)chara_paths_hook);
    fight_voice_orig = (FightVoiceFn)hook("fan fight voice", RVA(0x14016c4b0), voice_bytes, sizeof voice_bytes, (void *)fight_voice_hook);
    ok &= chara_paths_orig != NULL && fight_voice_orig != NULL;
    ok &= mid_hook("fan cut-in scale 240", RVA(0x14006b28a), s240_bytes, sizeof s240_bytes, fan_s240_cb);
    ok &= mid_hook("fan cut-in scale 4d0", RVA(0x14006b542), s240_bytes, sizeof s240_bytes, fan_s4d0_cb);
    ok &= mid_hook("fan cut-in scale 6f0", RVA(0x14006b76a), s6f0_bytes, sizeof s6f0_bytes, fan_s6f0_cb);
    ok &= mid_hook("fan cut-in offset 360", RVA(0x14006b47c), o360_bytes, sizeof o360_bytes, fan_o360_cb);
    ok &= mid_hook("fan cut-in offset 580", RVA(0x14006b6a4), o580_bytes, sizeof o580_bytes, fan_o580_cb);
    ok &= mid_hook("fan portrait offsets", RVA(0x14006b1c9), oaf_bytes, sizeof oaf_bytes, fan_oaf_cb);
    ok &= mid_hook("fan fight voice base", RVA(0x14016c11d), base_bytes, sizeof base_bytes, fan_fight_base_cb);
    acc_unlock_orig = (AccUnlockFn)hook_base_lea("fan deck fighter unlock", RVA(0x1401c8ef0), unlock_bytes, 13, (void *)acc_unlock_hook);
    ok &= acc_unlock_orig != NULL;
    fan_hooked = ok;
    elog("fan characters: %u registered (%u from %s), hooks %s", (unsigned)g_fan_n, (unsigned)g_fan_listed, FAN_LIST_FILE,
         ok ? "all installed" : "INCOMPLETE");
}

static void install_deck_filter(void);   /* v10, deckfilter.c */
static void install_name_parts_en(void); /* ModLoader 2026-10-28, name_parts_en.c */
static void install_fight_tables(void);  /* ModLoader 2026-10-29, fight_tables.c */
static void install_markers(void);       /* v10.4, markers.c */
static void install_cpu_versions(void);  /* v10.6.79, cpuversion.c: CPU opponent versions (F7 / VERSION button) */
static void self_test_cpu_versions(void);
static void install_skins(void);         /* ours v10.6.151, skins.c: fighter outfits (path hash redirect) */
static void self_test_skins(void);
static void install_bigrooms(void);      /* v10.6.106, bigrooms.c: rooms of up to 16 players (before the room modules) */
static void install_replay(void);        /* v10.5, replay.c (after the deck filter: shares its overlay) */
static void install_spectate(void);      /* v10.6.14, spectate.c (after the replay hooks: plays through them) */
static void rj_room_frame(uint8_t *rf);  /* v10.6.75, roomsound.c: spectate.c's room update hook calls it */
static void install_room_sounds(void);   /* v10.6.75, roomsound.c (after install_spectate) */
static void install_result_hide(void);   /* v10.6.79, resulthide.c (after install_replay: its result hook + overlay) */
static void install_cpu_button(void);    /* v10.6.82, cpubutton.c (after install_replay: the CPU FIGHT REPLAYS button) */
static void install_main_row(void);      /* v10.6.100, mainrow.c (after install_cpu_button: the main menu's REPLAY row) */
static void install_attack_demo(void);   /* v10.6.10, attackdemo.c (after the replay: chains the overlay) */

static void install_display(void);       /* v10.4.1, display.c */
static void install_perf(void);          /* v10.6.162, perf.c */
static void install_egalt(void);         /* ours 2026-11-25 egalt.c: Energy Generator / Tokens tabs on CHANGE ACCESSORIES */
static void self_test_egalt(void);
static void install_csleeve(void);       /* ours 2026-11-25 csleeve.c: custom sleeve pictures (Main Sleeves, my side only) */
static void self_test_csleeve(void);
static void install_dzbt10_e1(void);     /* DZ-BT10 E1, dzbt10_e1.c */
static void install_dzbt10_e4(void);     /* DZ-BT10 E4, dzbt10_e4.c */
static void install_dzbt10_e2(void);     /* v10.6.7 E2, dzbt10_e2.c */
static void install_dzbt10_fixes(void);  /* v10.6.8, dzbt10_fixes.c */
static void install_ordercut(void);      /* v10.6.138, ordercut.c */
static void install_dzbt11_e1(void);     /* DZ-BT11 E1, dzbt11_e1.c */
static void install_dzbt11_e5(void);     /* DZ-BT11 E5, dzbt11_e5.c */
static void install_dzbt11_e3(void);     /* DZ-BT11 E3 */
static void install_dzbt11_e4(void);     /* DZ-BT11 E4, dzbt11_e4.c */
static void install_lbt02_e1(void);      /* DZ-LBT02 E1, lbt02_e1.c */
static void install_lbt02_e5(void);      /* DZ-LBT02 E5, lbt02_e5.c */
static void install_collab_lb(void);     /* COLLAB LB, collab_lb.c */
static void install_netguard(void);      /* v10.6.15, netguard.c: online links survive short hiccups */
static void install_mp_badge(void);      /* v10.6.18, mpbadge.c: [Mental Pollution] unit badge (sprite 665) */
static void install_world_badge(void);   /* v10.6.24, worldbadge.c: Stray Garden World badge (sprite 666) */
static void install_nav_pictures(void);  /* v10.6.46, navpic.c: fan-character navigators no longer crash Room tables */
static void install_nav_limit(void);     /* v10.6.58, navlimit.c: navigator lists past 58 characters */
static void install_voice_groups(void);  /* v10.6.148, voicegroups.c */
static void selftest_voice_groups(void);
static void install_eb09(void);         /* v10.6.64, eb09.c */
static void install_legion(void);       /* v10.6.73, legion.c */
static void install_delete(void);       /* v10.6.95, delete.c */
static void install_lord(void);         /* v10.6.76, lord.c */
static void self_test_lord(void);       /* v10.6.76, lord.c */
static void install_nounlock(void);     /* v10.6.78, nounlock.c */
static void install_bt17(void);         /* v10.6.127, bt17.c */
static void install_approxfix(void);    /* v10.6.137, approxfix.c */
static void self_test_approxfix(void);
static void self_test_approxfix_mate(uint8_t *leader, uint8_t *mate, uint8_t *other);
static void self_test_bt17(void);
static void bt17_fight_reset(void);
static void self_test_nounlock(void);   /* v10.6.78, nounlock.c */
static void nounlock_fight_reset(void); /* v10.6.78, nounlock.c */
static void install_winaction(void);    /* v10.6.87, winaction.c */
static void self_test_winaction(void);  /* v10.6.87, winaction.c */
static void install_extraturn(void);    /* v10.6.149, extraturn.c */
static void self_test_extraturn(void);  /* v10.6.149, extraturn.c */
static void self_test_facedown(void);   /* v10.6.87, facedown.c */
static void facedown_fight_reset(void); /* v10.6.87, facedown.c */
static void self_test_redirect(void);   /* v10.6.88, redirect.c */
static void self_test_oppbind(void);    /* v10.6.91, oppbind.c */
static void self_test_oncebattle(void); /* v10.6.91, oncebattle.c */
static void self_test_otherev(void);   /* v10.6.92, otherev.c */
static void self_test_diffnames(void); /* v10.6.93, diffnames.c */
static void self_test_namesel(void);   /* v10.6.93, namesel.c */
static void self_test_gbt01(void);     /* v10.6.152, gbt01.c */
static void self_test_geb01(void);     /* v10.6.158, geb01.c */
static void self_test_tleap(void);     /* v10.6.158, tleap.c */
static void self_test_unlocktarget(void);   /* v10.6.94, unlocktarget.c */
static void install_lobby_tag(void);     /* v10.6.62, lobbytag.c: lobby tag of the mounted mods + worldwide search, in memory */
static void install_room_list(void);     /* v10.6.49, roomlist.c: the Room list refreshes itself when Steam lists other rooms */
static void install_pack_filter(void);   /* v10.6.25, packfilter.c: Booster Pack filter takes packs 0-255 */
static void install_intro_skip(void);    /* v10.6.26, introskip.c: start-up logos skipped */
static void install_fps_option(void);    /* v10.6.45, fpsoption.c: Refresh Rate 30 / 60 / 90 / 120 */
static void install_face_hq(void);       /* v10.6.78, facehq.c: Dear Days 1's 1024px card faces at the normal card size */
static int or_is_item(int item);         /* v10.6.78 / 83, optrows.c: Options items 21-25 Foiling, Fight / Menu / Deck Editor / Shop Music */
static uint8_t or_get(int item);
static void or_set(int item, int index);
static void install_option_rows(void);   /* v10.6.78, optrows.c (after install_fps_option) */
static void install_fight_music(void);   /* v10.6.78, fightmusic.c: Fight Music DD1 swaps the fight tracks */
static void install_dd1_foil(void);      /* v10.6.78, dd1foil.c: Foiling DD1 */
static void install_dd1_supply(void);    /* v10.6.83, dd1supply.c: Dear Days 1 playmat ids 22+ in fights, sleeve picker rows 256+ */
static void install_online_fps(void);    /* v10.6.48, onlinefps.c: online fights at 90, network tasks at 60 a second */
static int of_active;                    /* v10.6.48: an online fight runs above 60 (set by replay.c rp_online_ticks) */
static int of_net_step(void);            /* v10.6.48: 1 = network tasks update on this logic step (spectate.c too) */
static float of_online_rate(float cfg);  /* v10.6.48: logic rate while online */
static void of_sync_limit(float rate);   /* v10.6.48: FightActSync's limit at any rate (v10.6.139: 90 s) */
static void install_printing_abilities(void);   /* v10.6.35, prprint.c: printings reuse hard-coded abilities */
static void install_ranked(void);         /* v10.6.49, ranked.c */
static void install_log_screen(void);     /* v10.6.102, logscreen.c: the history in the game's Fighter Log screen */
static void install_save_slots(void);     /* v10.6.129, saveslots.c: save slots, new saves without fan / DLC cards */
static void install_clan_format(void);   /* v10.6.66, clanfmt.c: Vintage One Clan decks and rooms */
static int cf_deck_clan(const uint8_t *rec);   /* v10.6.66 clanfmt.c (deckfilter.c ONE CLAN tab) */
static void cf_menu_closed(uint8_t *dm);       /* v10.6.66 clanfmt.c (deckfilter.c DeckMenu close) */
static void cf_room_create_value(Regs *r);     /* v10.6.66 clanfmt.c (privhands.c create window value) */
static void install_gunits(void);              /* v10.6.126, gunits.c: G units in vintage */
static void self_test_gunits(void);
static void install_sealed(void);              /* v10.6.71, sealed.c: Sneak Preview Sealed (offline) */
static uint32_t sl_deck_pool(const uint8_t *rec);         /* v10.6.71 sealed.c (deckfilter.c SNEAK PREVIEW tab) */
static void sl_fight_setup_begin(const uint8_t *setup);  /* v10.6.71 sealed.c (replay.c fight_setup detour) */
static void sl_on_menu_update(uint8_t *dm);              /* v10.6.71 sealed.c (deckfilter.c DeckMenu update: pack opening) */
static void install_extreme(void);                       /* v10.6.77, exfmt.c: EXTREME format (Standard + Vintage cards) */
static void install_roomset(void);                       /* v10.6.97, roomset.c: room settings after the room is made */
static int ex_deck_extreme(const uint8_t *rec);          /* v10.6.77 exfmt.c (deckfilter.c EXTREME tab) */
static int ex_rec_mixed(const uint8_t *rec);             /* v10.6.77 exfmt.c (sealed.c token rows) */
static void ex_fight_setup_begin(uint8_t *setup);        /* v10.6.77 exfmt.c (replay.c fight_setup detour) */
static void install_vintage_rules(void);                 /* ours v10.6.144, vintrules.c: Options > FIGHT Vintage Rules */
static void vr_fight_setup_end(uint8_t *g, int playing); /* v10.6.144 vintrules.c (replay.c fight_setup detour) */
static uint8_t vr_replay_mark(void);                     /* v10.6.144 vintrules.c (replay.c recording header) */
static void vr_write_key(void);                          /* v10.6.144 vintrules.c (exfmt.c host lobby key) */
static int ex_is_editor(const uint8_t *ed);              /* v10.6.77 exfmt.c (sealed.c problem list) */
static uint16_t ex_codes(uint8_t *ed, int16_t c);        /* v10.6.77 exfmt.c (sealed.c problem list) */
static void install_ai_bridge(void);     /* v10.6.84, aibridge.c: the fan CPU AI's Lua bridge (Fan table, safe load) */
static void install_lua_heap(void);      /* v10.6.85, luaheap.c: fight Lua states on Windows memory (no 7 MB pool) */
static void install_selfplay(void);      /* v10.6.88, selfplay.c: CPU against CPU batches */
static void install_fightlog(void);      /* v10.6.93, fightlog.c: a .vgx text file next to every recording */
static void install_study(void);         /* v10.6.130, study.c: the Study folder's replays played back, a .vgs board file each */
static void install_fastfwd(void);       /* v10.6.90, fastfwd.c: user-memory locks, more waits cut in turbo frames */
static void install_freeze_watch(void);  /* v10.6.40, freezewatch.c: freeze recorder */
static void fw_frame(uint8_t *app);      /* v10.6.40: replay.c's game loop hook, once a frame */
static void fw_deliver(uint8_t *think);  /* v10.6.40: replay.c's think_deliver detour */
static void fw_fight_reset(void);        /* v10.6.40: engine_fight_reset */
static int fw_no_thread;                 /* v10.6.40: self test = no watchdog thread */
static void rp_lock_release_mine(void);  /* v10.6.40: replay.c; the Present hook (deckfilter.c) calls it */
static void install_collabnat(void);       /* v10.6.165, collabnat.c */
static void install_abilitypool(void);     /* v10.6.177, abilitypool.c */
static void self_test_abilitypool(void);
static void self_test_collabnat(void);     /* v10.6.165, collabnat.c */
static void install(void)
{
    static const uint8_t cond_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                         0x48, 0x89, 0x7c, 0x24, 0x18};
    static const uint8_t circle_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x0f, 0xbf, 0xc2,
                                           0x48, 0x8b, 0xd9, 0x83, 0xf8, 0x13};
    static const uint8_t resolve_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x55, 0x56, 0x57, 0x41, 0x56,
                                            0x41, 0x57, 0x48, 0x8d, 0xac, 0x24, 0xb0, 0xf9, 0xff, 0xff};
    IMAGE_DOS_HEADER *dos = (IMAGE_DOS_HEADER *)g_base;
    IMAGE_NT_HEADERS64 *nt = (IMAGE_NT_HEADERS64 *)(g_base + dos->e_lfanew);
    if (nt->FileHeader.TimeDateStamp != EXE_TIMESTAMP) {
        elog("VGDD2.exe timestamp %#x is not the supported build %#x: engine disabled",
             nt->FileHeader.TimeDateStamp, EXE_TIMESTAMP);
        return;
    }
    hist_query = (HistQuery)RVA(0x14014f5b0);
    cq_init = (CQInit)RVA(0x14011ae60);
    cq_zone = (CQZone)RVA(0x14011ae80);
    cq_name = (CQName)RVA(0x14011bde0);
    cq_count = (CQCount)RVA(0x14011b000);
    fire_event = (FireFn)RVA(0x140313080);
    fire_event_src = (FireSrcFn)RVA(0x140312ed0);
    rec_init = (RecInitFn)RVA(0x140119920);
    subj_this_card = (SubjFn)RVA(0x1402d7920);
    {
        static const uint8_t disp_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                             0x48, 0x89, 0x7c, 0x24, 0x18, 0x4c, 0x89, 0x74, 0x24, 0x20};
        static const uint8_t drive_bytes[] = {0x40, 0x56, 0x57, 0x48, 0x81, 0xec, 0xd8, 0x0b, 0x00, 0x00,
                                              0x33, 0xf6, 0x48, 0x8b, 0xf9};
        static const uint8_t discard_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x55, 0x56, 0x57, 0x41, 0x54,
                                                0x41, 0x55, 0x41, 0x56, 0x41, 0x57};
        static const uint8_t sb_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x55, 0x56, 0x57, 0x41, 0x54,
                                           0x41, 0x55, 0x41, 0x56, 0x41, 0x57};
        static const uint8_t tloop_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x6c, 0x24, 0x18,
                                              0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56};
        disp_orig = (DispFn)hook("trigger dispatcher", RVA(0x1402d5280), disp_bytes, sizeof disp_bytes, (void *)disp_hook);
        tloop_orig = (TLoopFn)hook("trigger loop (v10.6.56 one ride, one trigger)", RVA(0x1400b04f0), tloop_bytes,
                                   sizeof tloop_bytes, (void *)tloop_hook);
        drive_orig = (ActFn)hook("drive step", RVA(0x1400d2f10), drive_bytes, sizeof drive_bytes, (void *)drive_hook);
        discard_orig = (ActFn)hook("discard", RVA(0x140330f60), discard_bytes, sizeof discard_bytes, (void *)discard_hook);
        sb_orig = (ActFn)hook("soul blast", RVA(0x14033cbc0), sb_bytes, sizeof sb_bytes, (void *)sb_hook);
    }
    cq_collect = (CollectFn)RVA(0x14011b590);
    game_allocator = (AllocFn)RVA(0x1403a41f0);
    {
        static const uint8_t eff_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                            0x48, 0x89, 0x7c, 0x24, 0x18};
        static const uint8_t status_bytes[] = {0x48, 0x85, 0xc9, 0x75, 0x03, 0x33, 0xc0, 0xc3, 0x48, 0x0f,
                                               0xbf, 0x41, 0x68, 0x48, 0x8d, 0x0d, 0xac, 0xc4, 0x50, 0x00,
                                               0x8b, 0x04, 0x81, 0xc3};
        static const uint8_t trigtype_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                                 0x57, 0x48, 0x83, 0xec, 0x20};
        static const uint8_t ride_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                             0x57, 0x48, 0x83, 0xec, 0x30};
        eff_orig = (EffFn)hook("effect dispatcher", RVA(0x1402f5140), eff_bytes, sizeof eff_bytes, (void *)eff_hook);
        /* full replacement: the trampoline (a rip-relative lea) is never used */
        status_replaced = hook("action status table", RVA(0x1402f6460), status_bytes, sizeof status_bytes,
                               (void *)status_of_effect) != NULL;
        trigtype_orig = (TrigTypeFn)hook("trigger type filter", RVA(0x140277ab0), trigtype_bytes, sizeof trigtype_bytes, (void *)trigtype_hook);
        ride_orig = (RideFn)hook("ride check", RVA(0x1401151e0), ride_bytes, sizeof ride_bytes, (void *)ride_hook);
    }
    hist_write = (HistWriteFn)RVA(0x1400c54c0);
    per_card_history = (PerCardFn)RVA(0x1402f1190);
    rec_match = (RecMatchFn)RVA(0x140150910);
    fighter_of = (FighterFn)RVA(0x1400549b0);
    vanguard_of = (VcFn)RVA(0x140135ed0);
    {   /* v10.6.6: Stray Garden / intercepted read the layout the game's own code uses (no hook) */
        static const uint8_t dark_night_bytes[] = {0x48, 0x8b, 0x89, 0x18, 0x9a, 0x00, 0x00, 0x41, 0xb1, 0x01, 0x48, 0x83,
                                                   0xc1, 0x68, 0x45, 0x33, 0xc0, 0xba, 0x12, 0x00, 0x00, 0x00};
        static const uint8_t icpt_get_bytes[] = {0x8b, 0x41, 0x5c, 0xc1, 0xe8, 0x08, 0x24, 0x01, 0xc3};
        static const uint8_t icpt_set_bytes[] = {0x44, 0x8b, 0x41, 0x5c, 0x41, 0x8b, 0xc0, 0x0f, 0xba, 0xf0, 0x08, 0x41,
                                                 0x0f, 0xba, 0xe8, 0x08};
        static const uint8_t icpt_call_bytes[] = {0x48, 0x8b, 0x8f, 0xd0, 0x00, 0x00, 0x00, 0xb2, 0x01, 0xe8, 0xed, 0x6a,
                                                  0xde, 0xff};
        status_has = (StatusHasFn)RVA(0x140112a30);
        g_world_layout_ok = memcmp(RVA(0x1401363da), dark_night_bytes, sizeof dark_night_bytes) == 0 &&
                            memcmp(RVA(0x1401180b0), icpt_get_bytes, sizeof icpt_get_bytes) == 0 &&
                            memcmp(RVA(0x1401196a0), icpt_set_bytes, sizeof icpt_set_bytes) == 0 &&
                            memcmp(RVA(0x140332ba5), icpt_call_bytes, sizeof icpt_call_bytes) == 0;
        if (!g_world_layout_ok) elog("conditions 1009/1010/1012: unexpected bytes in the game's World / intercept code, disabled");
    }
    add_same_name = (SameNameFn)RVA(0x1400bf8f0);
    card_name_of = (CardNameFn)RVA(0x140277030);
    clan_of = (ClanFn)RVA(0x140276a80);
    {
        static const uint8_t hist_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x55, 0x56, 0x57, 0x41, 0x54,
                                             0x41, 0x55, 0x41, 0x56, 0x41, 0x57};
        static const uint8_t place_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x0f, 0xbf, 0x02,
                                              0x49, 0x8b, 0xd8, 0x83, 0xf8, 0x0f};
        static const uint8_t cost_bytes[] = {0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7c, 0x24, 0x20,
                                             0x41, 0x56, 0x48, 0x83, 0xec, 0x30};
        static const uint8_t zone_bytes[] = {0x48, 0x83, 0xec, 0x28, 0x41, 0x0f, 0xbf, 0x41, 0x02, 0x4c,
                                             0x8b, 0xc2, 0x41, 0x8b, 0x51, 0x20};
        hist_append_orig = (HistAppendFn)hook("history append", RVA(0x140150670), hist_bytes, sizeof hist_bytes, (void *)hist_append_hook);
        place_orig = (PlaceFn)hook("select places", RVA(0x1400b8690), place_bytes, sizeof place_bytes, (void *)place_hook);
        costsetup_orig = (CostSetupFn)hook("cost setup", RVA(0x1400b0aa0), cost_bytes, sizeof cost_bytes, (void *)costsetup_hook);
        zonehigh_orig = (ZoneHighFn)hook("zones", RVA(0x1400b8980), zone_bytes, sizeof zone_bytes, (void *)zonehigh_hook);
    }
    card_power = (PowerFn)RVA(0x1401173e0);
    {
        static const uint8_t attach_bytes[] = {0x40, 0x53, 0x57, 0x48, 0x83, 0xec, 0x28, 0x33, 0xff, 0x48,
                                               0x8b, 0xd9, 0x40, 0x38, 0xb9, 0x1c, 0x01, 0x00, 0x00};
        static const uint8_t rg_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x83, 0xb9, 0x24, 0x03,
                                           0x00, 0x00, 0x01, 0x48, 0x8b, 0xd9};
        static const uint8_t value_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x20,
                                              0x48, 0x8b, 0x39, 0x8b, 0x59, 0x20};
        static const uint8_t endphase_bytes[] = {0x48, 0x8b, 0x90, 0xd0, 0x00, 0x00, 0x00, 0x8b, 0x45, 0xdb,
                                                 0xff, 0xc0, 0x89, 0x45, 0xdb};
        static const uint8_t unattach_bytes[] = {0x40, 0x57, 0x48, 0x83, 0xec, 0x50, 0x83, 0xb9, 0x20, 0x01,
                                                 0x00, 0x00, 0x00, 0x48, 0x8b, 0xf9};
        static const uint8_t layout_bytes[] = {0x48, 0x8b, 0xc4, 0x55, 0x48, 0x8d, 0x68, 0xb1, 0x48, 0x81,
                                               0xec, 0xb0, 0x00, 0x00, 0x00};
        attach_update_orig = (ActFn)hook("attach act", RVA(0x1400e2a80), attach_bytes, sizeof attach_bytes, (void *)attach_update_hook);
        is_rearguard_orig = (RecTestFn)hook("is rear-guard", RVA(0x14011a2a0), rg_bytes, sizeof rg_bytes, (void *)is_rearguard_hook);
        status_value_orig = (StatusValueFn)hook("status value", RVA(0x140112140), value_bytes, sizeof value_bytes, (void *)status_value_hook);
        endphase_hooked = mid_hook("end phase unattach", RVA(0x1400da49c), endphase_bytes, sizeof endphase_bytes, endphase_unattach_cb);
        unattach_orig = (ActFn)hook("unattach act", RVA(0x1400e2d90), unattach_bytes, sizeof unattach_bytes, (void *)unattach_hook);
        {
            static const uint8_t udest_bytes[] = {0x48, 0x69, 0xd6, 0x98, 0x0b, 0x00, 0x00, 0x48, 0x8d, 0x8b, 0xa8, 0x01,
                                                  0x00, 0x00};
            unattach_dest_hooked = mid_hook("unattach destination", RVA(0x1400e3144), udest_bytes, sizeof udest_bytes,
                                            unattach_dest_cb);
        }
        layout_orig = (LayoutFn)hook("field layout", RVA(0x140355570), layout_bytes, sizeof layout_bytes, (void *)layout_hook);
    }
    anim_mgr = (AnimMgrFn)RVA(0x1400c51e0);
    zone_views_refresh = (ZoneViewsFn)RVA(0x14034af80);
    vanguard_placed_events = (VgPlacedFn)RVA(0x140315b80);
    card_grade = (CardGradeFn)RVA(0x140116e30);
    grade_value = (GradeValueFn)RVA(0x140276670);
    has_keyword = (HasKeywordFn)RVA(0x1401177e0);
    {   /* D-Legion v9: the mate counts as a vanguard */
        static const uint8_t zmatch_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x6c, 0x24, 0x18,
                                               0x56, 0x57, 0x41, 0x54};
        static const uint8_t fire_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                             0x48, 0x89, 0x7c, 0x24, 0x18};
        zonematch_orig = (ZoneMatchFn)hook("query zone check", RVA(0x14011bee0), zmatch_bytes, sizeof zmatch_bytes, (void *)zonematch_hook);
        fire_orig = (FireRetFn)hook("fire event", RVA(0x140313080), fire_bytes, sizeof fire_bytes, (void *)fire_hook);
    }
    {   /* v10.6.36: the attack declaration's other "this unit attacks ..." events for the mate */
        static const uint8_t src_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                            0x48, 0x89, 0x7c, 0x24, 0x18};
        static const uint8_t list_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10,
                                             0x48, 0x89, 0x74, 0x24, 0x18};
        dl_gate[DLG_23] = (CardPredFn)RVA(0x140118fb0);
        dl_gate[DLG_29] = (CardPredFn)RVA(0x140119550);
        dl_gate[DLG_35] = (CardPredFn)RVA(0x1401193f0);
        dl_gate[DLG_40] = (CardPredFn)RVA(0x1401189f0);
        fire_src_orig = (FireSrcRetFn)hook("fire event with source", RVA(0x140312ed0), src_bytes, sizeof src_bytes,
                                           (void *)fire_src_hook);
        fire_list_orig = (FireListFn)hook("fire event with list", RVA(0x140313940), list_bytes, sizeof list_bytes,
                                          (void *)fire_list_hook);
    }
    {   /* v10.6.9: the mate's abilities stay its own; the pair stands / rests together */
        static const uint8_t append_bytes2[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x56, 0x48, 0x81, 0xec, 0xa0, 0x0e, 0x00,
                                                0x00, 0x33, 0xf6};
        static const uint8_t gate_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9, 0x48, 0x8b, 0x89,
                                             0xd0, 0x00, 0x00, 0x00};
        static const uint8_t stand_bytes[] = {0x83, 0x49, 0x5c, 0x01, 0xc3, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc,
                                              0xcc, 0xcc};
        static const uint8_t rest_bytes[] = {0x83, 0x61, 0x5c, 0xfe, 0xc3, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc, 0xcc,
                                             0xcc, 0xcc};
        append_act_orig = (ActFn)hook("append status act", RVA(0x14032b9c0), append_bytes2, sizeof append_bytes2,
                                      (void *)append_act_hook);
        trig_gate_orig = (RecGateFn)hook("trigger card gate", RVA(0x14011a3f0), gate_bytes, sizeof gate_bytes,
                                         (void *)trig_gate_hook);
        /* full replacements (5-byte functions, the rest of the 16-byte slot is int3 padding) */
        stand_replaced = hook("card stand", RVA(0x1401197f0), stand_bytes, sizeof stand_bytes, (void *)card_stand_hook) != NULL;
        rest_replaced = hook("card rest", RVA(0x140119780), rest_bytes, sizeof rest_bytes, (void *)card_rest_hook) != NULL;
    }
    {   /* v10.6.11: legion power as a rule, a legion is dominated together */
        static const uint8_t flagset_bytes[] = {0x8b, 0x41, 0x5c, 0x45, 0x84, 0xc0, 0x74, 0x06, 0x0b, 0xc2, 0x89, 0x41,
                                                0x5c, 0xc3};
        battle_attacker = (AttackerFn)RVA(0x14014df00);
        /* full replacement: the stolen bytes hold a short jump, the trampoline is never used */
        flagset_replaced = hook("card flag set", RVA(0x1401198c0), flagset_bytes, sizeof flagset_bytes,
                                (void *)card_flag_hook) != NULL;
    }
    think_of = (ThinkOfFn)RVA(0x1400c8840);
    g_table_ability_vtbl = RVA(0x140802630);
    {   /* v9.3: cost parts with different cards */
        static const uint8_t costpay_bytes[] = {0x40, 0x53, 0x57, 0x48, 0x83, 0xec, 0x48, 0x33, 0xff, 0x48, 0x8b, 0xd9,
                                                0x40, 0x38, 0xb9, 0x1c, 0x01, 0x00, 0x00};
        costpay_orig = (ActFn)hook("cost payment", RVA(0x14031eaf0), costpay_bytes, sizeof costpay_bytes, (void *)costpay_hook);
    }
    {   /* v10.2: Heartblaze's Stride cost asks only when a Heartblaze can pay it */
        static const uint8_t payable_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x44, 0x89, 0x44, 0x24, 0x18,
                                                0x48, 0x89, 0x54, 0x24, 0x10};
        costs_payable_orig = (CostsPayableFn)hook("ability costs payable", RVA(0x1400ac100), payable_bytes,
                                                  sizeof payable_bytes, (void *)costs_payable_hook);
    }
    {   /* v9.2: full replacement (the stolen bytes hold a rel32 call, so the trampoline is never used) */
        static const uint8_t anymatch_bytes[] = {0x48, 0x83, 0xec, 0x28, 0xe8, 0xf7, 0xa5, 0xe3, 0xff, 0x85,
                                                 0xc0, 0x0f, 0x9f, 0xc0};
        static const uint8_t persona_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x19,
                                                0x48, 0x8b};
        card_known = (CardKnownFn)RVA(0x140049140);
        card_info = (CardInfoFn)RVA(0x140049fd0);
        persona_replaced = hook("persona ride icon", RVA(0x1402775c0), persona_bytes, sizeof persona_bytes,
                                (void *)persona_icon_hook) != NULL;
        any_match_replaced = hook("hard-coded any match", RVA(0x1402e0a00), anymatch_bytes, sizeof anymatch_bytes,
                                  (void *)any_match_hook) != NULL;
    }
    status_apply = (StatusApplyFn)RVA(0x1402f9c30);
    card_owner = (OwnerFn)RVA(0x140117590);
    add_criterion = (AddCritFn)RVA(0x14011bd30);
    {
        static const uint8_t append_bytes[] = {0x40, 0x53, 0x55, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56,
                                               0x41, 0x57, 0x48, 0x81, 0xec, 0xe0, 0x0b, 0x00, 0x00};
        static const uint8_t recpair_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x18,
                                                0x48, 0x89, 0x7c, 0x24, 0x20};
        static const uint8_t pairbuild_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x57, 0x48, 0x83, 0xec, 0x30,
                                                  0x48, 0x8b, 0xfa, 0x48, 0x8b, 0xd9};
        static const uint8_t criteval_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10,
                                                 0x48, 0x89, 0x74, 0x24, 0x18};
        append_exec_orig = (ActFn)hook("status append", RVA(0x14032ae00), append_bytes, sizeof append_bytes, (void *)append_exec_hook);
        recpair_orig = (RecPairFn)hook("record filter pairs", RVA(0x1400b1e20), recpair_bytes, sizeof recpair_bytes, (void *)recpair_hook);
        pairbuild_orig = (PairBuildFn)hook("query filter pairs", RVA(0x1400b9060), pairbuild_bytes, sizeof pairbuild_bytes, (void *)pairbuild_hook);
        criteval_orig = (CritEvalFn)hook("query criteria", RVA(0x14011cb70), criteval_bytes, sizeof criteval_bytes, (void *)criteval_hook);
    }
    {
        static const uint8_t icon_bytes[] = {0x41, 0x8B, 0xCE, 0xB8, 0x1F, 0x00, 0x00, 0x00, 0x41, 0xBE,
                                             0x70, 0x00, 0x00, 0x00};
        icon_hooked = mid_hook("card-text badges", RVA(0x1402bac58), icon_bytes, sizeof icon_bytes, icon_sprite_cb);
    }
    ctl_row = (CtlRowFn)RVA(0x1402bb870);
    ctl_count = (CtlCountFn)RVA(0x1402bba10);
    table_row = (TableRowFn)RVA(0x140280150);
    table_count = (TableCountFn)RVA(0x1402800b0);
    {   /* extra shop packs: all five or none (a half-installed set could read past the rate list) */
        static const uint8_t paths_bytes[] = {0x48, 0x8D, 0x93, 0x38, 0x27, 0x00, 0x00, 0x41, 0xB8, 0x39, 0x00,
                                              0x00, 0x00, 0x48, 0x8D, 0x8B, 0xA8, 0x01, 0x00, 0x00};
        static const uint8_t rate_bytes[] = {0x83, 0xFA, 0x6F, 0x77, 0x0C, 0x48, 0x81, 0xC1, 0xA8, 0x01, 0x00, 0x00,
                                             0xE9, 0xDF, 0xFB, 0x07, 0x00};
        static const uint8_t count_bytes[] = {0x83, 0xFA, 0x76, 0x77, 0x0C, 0x48, 0x81, 0xC1, 0xA8, 0x01, 0x00, 0x00,
                                              0xE9, 0xEF, 0xFC, 0x07, 0x00};
        static const uint8_t row0_bytes[] = {0x44, 0x8B, 0xC1, 0x33, 0xD2, 0xB9, 0xA9, 0x00, 0x00, 0x00, 0xE9, 0xD1,
                                             0x3F, 0x04, 0x00};
        static const uint8_t row_bytes[] = {0x83, 0xF9, 0x07, 0x77, 0x0F, 0x44, 0x8B, 0xC2, 0x8B, 0xD1, 0xB9, 0xA9,
                                            0x00, 0x00, 0x00};
        static const uint8_t bcount_bytes[] = {0x83, 0xF9, 0x07, 0x77, 0x0C, 0x8B, 0xD1, 0xB9, 0xA9, 0x00, 0x00, 0x00,
                                               0xE9, 0xFF, 0x3E, 0x04, 0x00};
        if (memcmp(RVA(0x14023c11d), paths_bytes, sizeof paths_bytes) == 0 &&
            memcmp(RVA(0x14023bc80), rate_bytes, sizeof rate_bytes) == 0 &&
            memcmp(RVA(0x14023bd10), count_bytes, sizeof count_bytes) == 0 &&
            memcmp(RVA(0x14023c170), row0_bytes, sizeof row0_bytes) == 0 &&
            memcmp(RVA(0x14023c180), row_bytes, sizeof row_bytes) == 0 &&
            memcmp(RVA(0x14023c1a0), bcount_bytes, sizeof bcount_bytes) == 0) {
            shop_hooked = mid_hook("shop rate list", RVA(0x14023c11d), paths_bytes, sizeof paths_bytes, shop_paths_cb) &&
                hook("shop rate row", RVA(0x14023bc80), rate_bytes, sizeof rate_bytes, (void *)shop_rate_row) &&
                hook("shop section count", RVA(0x14023bd10), count_bytes, sizeof count_bytes, (void *)shop_section_count) &&
                hook("shop_buy row 0", RVA(0x14023c170), row0_bytes, sizeof row0_bytes, (void *)shopbuy_row0) &&
                hook("shop_buy row", RVA(0x14023c180), row_bytes, sizeof row_bytes, (void *)shopbuy_row) &&
                hook("shop_buy count", RVA(0x14023c1a0), bcount_bytes, sizeof bcount_bytes, (void *)shopbuy_count);
        } else {
            elog("extra shop packs: unexpected bytes at a shop site, NOT installed");
        }
    }
    {   /* v10.6.99 (user 2026-11-08: "entered shop and it crashed" right after FC02 made 16 extra packs): the shop's pack list
         * (shop::ShopPackSearch, ctor 0x140244410) is a fixed array of 0x40 records of 0x90 bytes (capacity stored at
         * +0x108, two lists: all sold packs and the filtered ones). shop_pack_list_build 0x14023a890 appends one record
         * per sold pack and wrote past the end at the 65th (crash at 0x14023aab4). One byte: capacity 0x40 -> 0x80.
         * The per-pack save counters (body+0x68114+8*index) are zero up to index 128 in the save: room for it. */
        static const uint8_t cap_bytes[] = {0xC7, 0x87, 0x08, 0x01, 0x00, 0x00, 0x40, 0x00, 0x00, 0x00};
        uint8_t *site = RVA(0x1402444c9);
        DWORD old;
        if (memcmp(site, cap_bytes, sizeof cap_bytes) == 0 && VirtualProtect(site + 6, 1, PAGE_EXECUTE_READWRITE, &old)) {
            site[6] = 0x80;
            VirtualProtect(site + 6, 1, old, &old);
            FlushInstructionCache(GetCurrentProcess(), site, sizeof cap_bytes);
            elog("shop: pack list capacity 64 -> 128 (0x1402444cf)");
        } else if (memcmp(site, cap_bytes, 6) == 0 && site[6] == 0x80) {
            elog("shop: pack list capacity already 128");
        } else {
            elog("shop: pack list capacity site has unexpected bytes, NOT changed");
        }
    }
    {
        static const uint8_t fps_bytes[] = {0x41, 0x0F, 0xB6, 0x46, 0x0F, 0xBA, 0x3C, 0x00, 0x00, 0x00, 0x8B, 0xC8,
                                            0x3C, 0x1E};
        fps_hooked = mid_hook("draw rate option", RVA(0x140083b02), fps_bytes, sizeof fps_bytes, draw_fps_cb);
    }
    install_display();
#if !defined(DD2_DISABLE_FIGHTERS)
    install_fan_chars();
#else
    elog("ModLoader: fighters disabled; fighter hooks skipped");
#endif
    install_name_parts_en();  /* ModLoader: retail name parts match mod cards' English names (name_parts_en.c) */
    install_fight_tables();   /* ModLoader: fight token table from the preset package (fight_tables.c) */
    install_deck_filter();
    install_bigrooms();      /* v10.6.106: rooms of up to 16 players (bigrooms.c); the room modules ask rm_slots() */
    install_eb09();          /* v10.6.64: EB09 condition 1060 + action 226 (eb09.c) */
    install_legion();        /* v10.6.73: vintage Legion (legion.c) */
    install_delete();        /* v10.6.95: Link Joker delete (delete.c) */
    ap_install();            /* v10.6.113: autoplay (autoplay.c), off without vgdd2_autoplay.txt; v10.6.114 headless */
    install_lord();          /* v10.6.76: Lord with "is also a <<clan>>" units (lord.c) */
    install_nounlock();      /* v10.6.78: locked cards that cannot be unlocked (nounlock.c) */
    install_bt17();          /* v10.6.127: Limit Break 4 enablers (bt17.c) */
    install_approxfix();     /* v10.6.137: in-battle query hook (approxfix.c) */
    install_winaction();     /* v10.6.87: action 901 you win the game (winaction.c) */
    install_extraturn();     /* v10.6.149: action 910 additional turn (extraturn.c) */
    install_lobby_tag();     /* v10.6.62: before replay.c / roomlist.c read the exe's lobby tag (lobbytag.c) */
    install_skins();         /* ours v10.6.151: fighter outfits (skins.c) */
    install_legionname();    /* donor v10.6.120: "same / different name as your vanguard" also names the D-Legion mate */
    install_effcolor();      /* donor v10.6.125 / 127: Omega Glendios effects (effcolor.c) */
    install_cpu_versions();  /* v10.6.79: CPU opponent versions (cpuversion.c), before replay.c draws its button */
    install_replay();
    install_spectate();
    install_room_sounds();   /* v10.6.75: room join sounds (roomsound.c), on spectate.c's room update hook */
    install_result_hide();   /* v10.6.79: HIDE RESULTS on the result screen (resulthide.c), on replay.c's hooks */
    install_cpu_button();    /* v10.6.82: REPLAYS drawn by the CPU FIGHT screen itself (cpubutton.c) */
    install_main_row();      /* v10.6.100: the main menu's REPLAY row (mainrow.c) */
    install_netguard();      /* v10.6.15: Steam logon grace, longer timeouts, lobby blips, net log */
    install_mp_badge();      /* v10.6.18: [Mental Pollution] badge on units, in Hollow's place */
    install_world_badge();   /* v10.6.24: Stray Garden World badge where Dark Night's goes */
    install_nav_pictures();  /* v10.6.46: navigator pictures past character 46 (navpic.c) */
#if !defined(DD2_DISABLE_FIGHTERS)
    install_nav_limit();     /* v10.6.58: navigator lists past 58 characters (navlimit.c) */
    install_voice_groups();  /* v10.6.148: extra always-loaded voice groups (voicegroups.c) */
#endif
    install_room_list();     /* v10.6.49, roomlist.c: Room list background checks + rooms without room_open shown */
    install_pack_filter();   /* v10.6.25: deck builder Booster Pack filter past 64 packs */
    install_attack_demo();   /* v10.6.10: only with vgdd2_attack_demo.txt in the game folder */
    cond_orig = (CondFn)hook("conditions", RVA(0x1402e3410), cond_bytes, sizeof cond_bytes, (void *)cond_hook);
    circle_orig = (CircleFn)hook("circles", RVA(0x140312ca0), circle_bytes, sizeof circle_bytes, (void *)circle_hook);
    resolve_orig = (ResolveFn)hook("numbers", RVA(0x1403175e0), resolve_bytes, sizeof resolve_bytes, (void *)resolve_hook);
    install_markers();
    install_dzbt10_e1();
    install_dzbt10_e3();   /* v10.6.7 E3: layout checks only (no hook of its own) */
    install_dzbt10_e4();
    install_dzbt10_e2();   /* v10.6.7 E2 (dzbt10_e2.c) */
    install_dzbt10_fixes();   /* v10.6.8: cost zone 0x5E choosable (dzbt10_fixes.c) */
    install_ordercut();       /* v10.6.138: action 402 CB cut also for normal orders (ordercut.c) */
    install_dzbt11_e1();      /* DZ-BT11 E1: bind act 0x1400e34e0 + deck move 0x1400f1990 detours (dzbt11_e1.c) */
    install_grantbind();      /* v10.6.76: byte checks only, runs from the bind act detour above (grantbind.c) */
    install_oppbind();        /* v10.6.91: event 900 through the DZ-BT11 E1 bind listener (oppbind.c) */
    install_diffnames();      /* v10.6.93 diffnames.c */
    install_namesel();        /* v10.6.93 namesel.c */
    install_collabnat();      /* v10.6.165 collabnat.c */
    install_dzbt11_e5();      /* DZ-BT11 E5: events 580-582, zone lows 0xF9/0xFA (dzbt11_e5.c) */
    install_bt12_e1();        /* v10.6.44 BT12 E1: lock act + activate_next_step detours (bt12_e1.c) */
    install_lbt02_e1();       /* DZ-LBT02 E1: layout checks only, no hook of its own (history 270 / 271 in the history append hook) */
    install_lbt02_e2();       /* DZ-LBT02 E2: events 610-613, layout checks only, no hook (lbt02_e2.c) */
    install_lbt02_e5();       /* DZ-LBT02 E5: layout checks only, no hook (lbt02_e5.c) */
    install_collab_lb();      /* COLLAB LB: layout checks only, no hook (collab_lb.c) */
    install_collab_qq();      /* COLLAB QQ: detours 0x1400f0080 (put into order zone), 0x1400d1350 (damage step hit events), 0x1400de9c0 (stand phase) (collab_qq.c) */
    install_retirebatch();    /* v10.6.60: resolution start mid hook 0x14014c350 (retirebatch.c) */
    install_deck_names();     /* v10.6.63: card name getter 0x140276940 replaced (deckname.c) */
    install_legion_drive();   /* v10.6.64: card drive / battle attacker / may drive check detours (legiondrive.c) */
    install_lbt02_e3();       /* DZ-LBT02 E3: layout checks only, no hook of its own (lbt02_e3.c) */
    install_dzbt11_e3();      /* DZ-BT11 E3: layout checks only, no hook of its own (after E2's fill hook and the status append hook) */
    install_dzbt11_e4();   /* DZ-BT11 E4: XoverDress / soul / ride / boost (dzbt11_e4.c) */
    install_dzbt11_e2();      /* DZ-BT11 E2: GC placed events 0x140315fd0, order play check 0x140132c70, order zone gate 0x140114ea0 (dzbt11_e2.c) */
    install_lbt02_e4();       /* DZ-LBT02 E4: mid hooks trigger power 0x140127161 + trigger check state 7 0x1400cbee2 (lbt02_e4.c) */
    install_collab_mk();      /* COLLAB MK: layout checks only, no hook of its own (collab_mk.c) */
    install_nameany();        /* v10.6.101: detour 0x1402c8ba0 wstr_contains, name parts "A|B|C" (nameany.c) */
    install_dzbt12_e1();      /* DZ-BT12 E1: layout checks only, no hook of its own (dzbt12_e1.c) */
    install_dzbt12_e2();      /* DZ-BT12 E2: retire replacement entry 0x140bcd4e0 (data), mid hooks 0x1400c5100 / 0x1400c4bed / 0x1400c4c8d (Face-Off act), 0x14033b84a / 0x14033ba37 (ride act state 4) (dzbt12_e2.c) */
    install_dzbt12_e3();      /* DZ-BT12 E3: layout checks only, no hook of its own (dzbt12_e3.c) */
    install_dzbt12_e4();      /* DZ-BT12 E4: NEW detour FightActBind update 0x1400e44e0 (action 672) + layout checks (dzbt12_e4.c) */
    install_grantchoice();    /* v10.6.164 (their v10.6.119): choice row lookup fallback + vf37 log (grantchoice.c) */
    install_dzbt12_e5();      /* DZ-BT12 E5: layout checks only, no hook of its own (dzbt12_e5.c; after install_dzbt11_e4) */
    install_lookback();       /* v10.6.142: condition 1350 = step 0 checked when the AUTO triggers (lookback.c) */
    install_lockpick();       /* v10.6.143: zone low 0xED, locked cards allowed (lockpick.c) */
    install_intro_skip();     /* v10.6.26: start-up logos skipped (introskip.c) */
    install_fps_option();     /* v10.6.45: Refresh Rate 30 / 60 / 90 / 120 (fpsoption.c) */
    install_face_hq();        /* v10.6.78: 1024px card faces at card size (facehq.c; skipped where the exe patch does it) */
    install_option_rows();    /* v10.6.78: Options > FIGHT Foiling / Fight Music rows (optrows.c), needs fpsoption.c's detours */
    install_fight_music();    /* v10.6.78: Fight Music DD1 (fightmusic.c) */
    install_dd1_foil();       /* v10.6.78: Foiling DD1 (dd1foil.c) */
    install_dd1_supply();     /* v10.6.83: Dear Days 1 sleeves / playmat (dd1supply.c) */
    install_online_fps();     /* v10.6.48: online fights at 90 (onlinefps.c), after replay.c + spectate.c */
    install_ranked();         /* v10.6.49: rank seasons + match history (ranked.c), after replay.c, onlinefps.c */
    install_log_screen();     /* v10.6.102: that history in the game's Fighter Log screen (logscreen.c), after ranked.c */
    install_save_slots();     /* v10.6.129: save slots (saveslots.c), after mainrow.c / ranked.c (overlay chain) */
    install_printing_abilities();   /* v10.6.35: printings of hard-coded cards (prprint.c) */
    install_clan_format();    /* v10.6.66: One Clan decks / rooms (clanfmt.c), after install_spectate (privhands.c) */
    install_sealed();         /* v10.6.71: Sneak Preview Sealed (sealed.c), needs clanfmt.c's popup / editor / check hooks */
    install_egalt();          /* ours 2026-11-25: Energy Generator / Tokens tabs (egalt.c), after sealed.c's token readers */
    install_csleeve();        /* ours 2026-11-25: custom sleeves (csleeve.c), after egalt.c (its near page + switches) and skins.c */
    install_abilitypool();    /* ours v10.6.177: empty mod rows make no ability (512-slot pool), full-pool log */
    install_gunits();         /* v10.6.126: G units in vintage (gunits.c): G deck tab, Stride, G guardians */
    install_gc1_live();       /* 2026-12-06: action 917's retire_allowed detour (gc1_live.c) */
    install_extreme();        /* v10.6.77: EXTREME format (exfmt.c), on clanfmt.c's hooks too */
    install_vintage_rules();  /* ours v10.6.144: Vintage Rules OLD / NEW (vintrules.c), needs optrows.c's row */
    install_roomset();        /* v10.6.97: ROOM SETTINGS for the host (roomset.c), after spectate.c / clanfmt.c / sealed.c / exfmt.c */
    install_ai_bridge();      /* v10.6.84: the fan CPU AI's Lua bridge (aibridge.c), after sealed.c (shares its loader detour) */
    install_pr04();           /* ours 2026-11-24 pr04.c (history 370 rides on install_ai_bridge's shuffle detour) */
    install_lockleave();      /* v10.6.144: a locked card leaving the circles is unlocked (lockleave.c); after install_ai_bridge (shares its zone_insert detour) */
    install_lua_heap();       /* v10.6.85: fight Lua states on Windows memory instead of the 7 MB pool (luaheap.c) */
    install_selfplay();       /* v10.6.88: CPU against CPU batches (selfplay.c), on replay.c's hooks */
    install_scenario();      /* donor v10.6.124: CPU fights from a written board (scenario.c), on replay.c's hooks */
    install_fightlog();       /* v10.6.93: state per decision + resolved abilities next to every recording (fightlog.c) */
    install_study();          /* v10.6.130: study runs (study.c), on replay.c */
    install_fastfwd();        /* v10.6.90: user-memory locks + turbo waits (fastfwd.c), on replay.c's hooks */
    install_perf();           /* v10.6.162: timer / power throttling / GPU poll wait (perf.c) */
#ifdef VG_DIAG_STORE
    install_diag_store();     /* ability-store diagnostics, debug build only (diagstore.c) */
#endif
#ifdef VG_DIAG_CLOUD
    install_diag_cloud();     /* Steam Cloud share test, debug build only (diagcloud.c) */
#endif
    install_freeze_watch();   /* v10.6.40: freeze recorder (freezewatch.c), last: it starts its thread */
}

/* ---- self test -------------------------------------------------------------------------------- */

static int g_fail;
#define CHECK(cond, what) do { if (cond) elog("  ok   %s", what); else { elog("  FAIL %s", what); g_fail++; } } while (0)

#include "deckfilter.c"   /* v10: deck list nation filter (its hooks, overlay and self test) */
#include "markers.c"      /* v10.4: Bomb markers for the fan set D-IB01 (hooks and self test) */
#include "name_parts_en.c" /* ModLoader 2026-10-28: English name parts for mod cards */
#include "fight_tables.c"  /* ModLoader 2026-10-29: fight token table from the preset package */
static void engine_fight_reset(void);   /* v10.6.39: defined after the card modules; replay.c calls it at fight setup */
#include "skins.c"        /* ours v10.6.151: fighter outfits (path hash redirect) */
#include "cpuversion.c"   /* v10.6.79: CPU opponent versions (before replay.c, which calls it) */
/* v10.6.113 autoplay.c (after spectate.c): replay.c calls these */
static int ap_fighting(void);
static int ap_swap(uint8_t *m, uint8_t *s);
static void ap_menu_frame(uint8_t *m);
static void ap_decided(void);
static void ap_fight_end(uint8_t *g, int lost);
static void ap_tick(uint8_t *g);
#include "replay.c"       /* v10.5: fight recording and replay playback */
#include "bigrooms.c"     /* v10.6.106: rooms of up to 16 players (before netguard.c / spectate.c: rm_slots, rm_member) */
#include "netguard.c"     /* v10.6.15: online rooms / fights survive short connection hiccups (before spectate.c) */
#include "mpbadge.c"      /* v10.6.18: [Mental Pollution] unit badge (fight sheet sprite 665), v10.6.104 SweetLink (667), v10.6.137 Love and Berry H/D/F (668-674) */
#include "worldbadge.c"   /* v10.6.24: Stray Garden World badge (fight sheet sprite 666) */
#include "packfilter.c"   /* v10.6.25: Booster Pack filter takes packs 0-255 (was 64) */
#include "spectate.c"     /* v10.6.14: live spectating for Room Fight */
#include "autoplay.c"     /* v10.6.113: CPU-vs-CPU test fights with library decks, unattended (vgdd2_autoplay.txt) */
#include "roomsound.c"    /* v10.6.75: sounds when someone joins the room / sits down at my table */
#include "resulthide.c"   /* v10.6.79: hide the result screen to look at the board (HIDE RESULTS / V) */
#include "cpubutton.c"    /* v10.6.82: the CPU FIGHT REPLAYS button drawn with the game's own art */
#include "mainrow.c"      /* v10.6.100: the main menu's 8th row REPLAY (CPU FIGHT with the replay list open) */
#include "attackdemo.c"   /* v10.6.10: attack animation demo (reference video), off without its file */
#include "display.c"      /* v10.4.1: full screen with a draw rate above 60 */
#include "dzbt10_e1.c"    /* DZ-BT10 E1: events 480-482 (Cead Mile Failte, Indomitable Axe Dragon, Sploosh Cutter Dragon) */
#include "dzbt10_e3.c"    /* v10.6.7 E3: DZ-BT10 costs (places 63/64, status 500, condition 1019, numbers 139/140) */
#include "dzbt10_e4.c"    /* DZ-BT10 E4: conditions 1025/1026, action 458 / status 504 (status sum hook) */
#include "dzbt10_e2.c"    /* v10.6.7 E2: place 31, zone lows 0xF2/0xF3, action 450 / status 498 / number 137 */
#include "unlocktarget.c" /* v10.6.52: after dzbt10_e2.c for e2_on_rc */
#include "intercept_log.c" /* v10.6.71: "cannot intercept" diagnostic */
#include "dzbt10_fixes.c" /* v10.6.8: tester fixes (cost zone 0x5E = RC + drop can be chosen from) */
#include "ordercut.c"     /* v10.6.138: "reduce the next CB when you would play X" (action 402) for every order */
#include "dzbt11_e1.c"    /* DZ-BT11 E1: events 540-542, conditions 1100/1101, history 220/221 (bind / deck / hand) */
#include "dzbt11_e5.c"    /* DZ-BT11 E5: events 580-582 (previous position), zone lows 0xF9/0xFA (column left, total grade) */
#include "dzbt11_e3.c"    /* DZ-BT11 E3: damage check event 560, heal lock, VC-only attack, Superbia battles, critical history, "perform two" */
#include "dzbt11_e4.c"    /* DZ-BT11 E4: originalDress to the drop (514), soul lock (515), AUTO block (512), filter 122, EX01 ride */
#include "dzbt11_e2.c"    /* DZ-BT11 E2: events 550-552, condition 1110, actions 490-492 / statuses 510/511, numbers 147/148, filter 114 */
#include "introskip.c"    /* v10.6.26: start-up logos skipped (LogoMgr state 1 -> fade out, end) */
#include "prprint.c"      /* donor v10.6.35: printings (2025 promos) reuse the hard-coded abilities of their source card */
#include "declare.c"      /* v10.6.40: declare a card name (EB07 Magus): conditions 1050-1053, action 520 */
#include "opplook.c"      /* donor v10.6.28: "your opponent looks at the top of his or her deck" (BT11/060, 068) */

#include "fpsoption.c"    /* their v10.6.45: Refresh Rate option 30 / 60 / 90 / 120 (logic follows 90 / 120) */
#include "facehq.c"       /* v10.6.78: Dear Days 1's 1024px card faces show at the normal card size */
#include "optrows.c"      /* v10.6.78: Options > FIGHT: Foiling / Fight Music (DD2 / DD1) */
#include "fightmusic.c"   /* v10.6.78: Fight Music DD1: Dear Days 1's fight tracks (sound/bgm/BGM_DD1_*.wav) */
#include "dd1foil.c"      /* v10.6.78: Foiling DD1: Dear Days 1's foil look */
#include "dd1supply.c"    /* v10.6.83: Dear Days 1's sleeves (278+) and playmat (22): fight mat ids, sleeve picker */
#include "onlinefps.c"    /* their v10.6.48: online fights at 90 ticks, network tasks at 60 a second */
#include "diagdrive.c"    /* drive diagnostics, only with /DVG_DIAG_DRIVE (Daicrawler D-PR/1441 investigation) */
#include "diagstore.c"    /* ability-store diagnostics, only with /DVG_DIAG_STORE (Calliopeia extra bind investigation) */
#include "diagcloud.c"    /* Steam Cloud share test, only with /DVG_DIAG_CLOUD (ranked match history plan) */
#include "freezewatch.c"  /* v10.6.40: freeze recorder (vgdd2_freeze.log, Ctrl+F11) */
#include "bt12_e1.c"      /* v10.6.44: events 590 (is locked) / 591 (placed on VC in this column), filter 130, action 530 */
#include "lbt02_e1.c"     /* DZ-LBT02 E1: history 270 (placed on VC in a battle phase) / 271 (your unit stood in a battle phase) */
#include "lbt02_e2.c"     /* DZ-LBT02 E2: events 610 (GC from hand/deck), 611 (intercept in this column), 612/613 (soul from hand by your VG) */
#include "lbt02_e4.c"     /* DZ-LBT02 E4: action 570 / status 538 (race trigger power), event 630 (additional trigger effect), number 185 */
#include "lbt02_e5.c"     /* DZ-LBT02 E5: filter 170 (clan icon), condition 1200 (damage zone -> order zone) */
#include "collab_lb.c"    /* COLLAB LB: Love and Berry DZ-BT05/EX: filters 185-187, action 620, event 680, condition 1240 */
#include "collab_qq.c"    /* COLLAB QQ: The Quintessential Quintuplets (memory, win the game, did not hit, beginning of turn) */
#include "retirebatch.c"  /* v10.6.60: filter 140 "retired together with the triggering card" (DZ-BT10/027 Excessivm) */
#include "grantbind.c"    /* v10.6.76: Dan Dan's given bind counts as the Dungaree's effect (bound-by records) */
#include "deckname.c"     /* v10.6.63: "regarded as" cards count toward that card's copy limit in decks */
#include "legiondrive.c"  /* v10.6.64: "the drive becomes N" as a set value, D-Legion drive step (Daicrawler D-PR/1441) */
#include "lbt02_e3.c"     /* DZ-LBT02 E3: cost place 72 (different card names), actions 560/561 (next [CB] / discard reduced) */
#include "navpic.c"       /* v10.6.46: fan-character navigator pictures (Room tables crash, 5 sites) */
#include "navlimit.c"     /* v10.6.58: navigator lists past 58 characters (fan characters 59-60) */
#include "voicegroups.c"  /* v10.6.148: extra always-loaded voice groups 116-127 for fan fighters */
#include "eb09.c"         /* v10.6.64: EB09 Nouvelle Vague trigger nullify, critical condition 1060 */
#include "legion.c"       /* v10.6.73: vintage Legion event 483 + condition 1093 (TD14); v10.6.95 event 908 + condition 1066 */
#include "delete.c"       /* v10.6.95: Link Joker delete, action 905 / condition 1065 / event 909 (BT16) */
#include "lord.c"         /* v10.6.76: Lord with "is also a <<clan>>" units (Omega Glendios) */
#include "nounlock.c"     /* v10.6.78: action 900 (was 560) + the end-phase unlock act (Omega Glendios #1) */
#include "winaction.c"    /* v10.6.87: action 901 you win the game (Omega Glendios #0) */
#include "extraturn.c"    /* v10.6.149: action 910 additional turn (G-TD01/001 Mystery-flare) */
#include "facedown.c"     /* v10.6.87: action 902 (was 562) put on RC, not called (Cold Death Dragon) */
#include "redirect.c"     /* v10.6.88: action 903 (was 563) the unit being attacked changes (Rubidium) */
#include "oppbind.c"      /* v10.6.91: event 900 your opponent's card is bound during your turn (Kokujyo) */
#include "oncebattle.c"   /* v10.6.91: condition 1063 / action 904 once per battle (Yatagarasu) */
#include "otherev.c"      /* v10.6.92: events 905-907 after the game's 307 / 395 / 192 (Dolgal, Upright Lion, Myth Guards) */
#include "diffnames.c"    /* v10.6.93: condition 1064 = different card names (BT15/033 / 070 / 072) */
#include "namesel.c"      /* v10.6.93: zone low 0xF6 = the first chosen card's name (BT14/019 Wisteria) */
#include "gbt01.c"        /* v10.6.152: G-BT01 filter 903 (power <= chosen) + event 911 (opponent RG to deck bottom) */
#include "geb01.c"        /* v10.6.158: G-EB01 action 913 (power - the chosen card's original power) */
#include "collabnat.c"     /* v10.6.165: collab nations (flags 16+, nation page, win statistics) */
#include "tleap.c"        /* v10.6.158: Time Leap action 914 + filter 905 (installed from v10.6.199) */
#include "gc1_live.c"      /* v10.6.198: G filters 906 / 909, action 917 (split out of gc1.c, installed) */
#include "gpower.c"       /* v10.6.158: G-EB01 event 912 (power increased by your card); installed from v10.6.198 */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
#include "gc1.c"          /* v10.6.158: G C1 conditions 1071-1073 (rested counts), test build only */
#endif
#include "lobbytag.c"     /* v10.6.62: lobby tag "dd2m.XXXX" of the mounted mods + worldwide search (lobbypatch.py bytes, in memory) */
#include "collab_mk.c"     /* COLLAB MK: Mushiking D-BT11/EX (events 650/651, conditions 1210-1212, actions 591-594, filter 175, ride lock) */
#include "nameany.c"       /* v10.6.101: a name part "A|B|C" = the name contains any of them (Fern DZ-BT11/EX01) */
#include "dzbt12_e1.c"     /* DZ-BT12 E1: actions 640/641 (put as gauge), event 700 (Arma gauge), filter 190, zone low 0xE8 */
#include "dzbt12_e2.c"     /* DZ-BT12 E2: actions 650 (replaced unit into soul) / 651 (this ride carries the trigger effects), history 314 (VC from drop) */
#include "dzbt12_e3.c"     /* DZ-BT12 E3: filters 198 (name differs from your zones) / 199 (owner) / 200 (name differs from soul-from-order-zone cards), condition 1320 */
#include "dzbt12_e4.c"     /* DZ-BT12 E4: actions 670-672 (next remove / original [ACT] [CB] -1, no bind of a name from the drop), condition 1330, number 227 */
#include "grantchoice.c"   /* v10.6.164 (their v10.6.119): attach-granted "perform one of the following" (StrongLeft) */
#include "dzbt12_e5.c"     /* DZ-BT12 E5: filter 206 (placed from drop by a named card), condition 1340 (opponent's turn), action 680 (CONT power +N) */
#include "lookback.c"      /* v10.6.142: condition 1350, a granted-ability check made when the AUTO triggers (Gancelot DZ-BT12/012) */
#include "lockpick.c"      /* v10.6.143: zone low 0xED, a card on your circles incl. locked ones (Bronze Statues DZ-BT11/EX29) */
#include "lockleave.c"     /* v10.6.144: a locked card put anywhere but a rear-guard circle is unlocked (Alfred BT15/003) */
#include "roomlist.c"     /* v10.6.49: Room list keeps itself up to date (public rooms that did not show) */
#include "ranked.c"       /* v10.6.49: rank seasons, sealed Rank Points, public match history (Ranking screen) */
#include "logscreen.c"    /* v10.6.102: that history shown in the game's own FIGHTER LOG screen (menu::ReplayRoom) */
#include "saveslots.c"    /* v10.6.129 / 132 / 134 / 135 / 136: save slots: new saves with no fan / DLC cards, SAVE SLOTS row on the title menu; no DLC popups */
#include "clanfmt.c"     /* v10.6.66: Vintage One Clan decks (locked to a clan) and One Clan rooms */
#include "sealed.c"      /* v10.6.71: Sneak Preview Sealed (offline): pool, editor, deck rules, CPU deck, fight rules */
#include "egalt.c"       /* ours 2026-11-25: Energy Generator / Tokens tabs on CHANGE ACCESSORIES (lists moved to +0x8fd0) */
#include "csleeve.c"     /* ours 2026-11-25: custom sleeve pictures (custom_sleeves\*.png) */
#include "abilitypool.c" /* ours v10.6.177: the fight's 512 ability slots: empty mod rows make no ability */
#include "gunits.c"      /* v10.6.126: G units in vintage (deck builder, Stride, G guardians on circle 22) */
#include "bt17.c"        /* v10.6.127: BT17 marker 0x110, actions 906 / 907, Limit Break 4 enablers */
#include "approxfix.c"   /* v10.6.137: action 909, conditions 1068 / 1069, zone lows 0xE0 / 0xE1 (APPROX audit) */
#include "exfmt.c"       /* v10.6.77: EXTREME format: Standard + Vintage cards, no nation / clan restriction */
#include "vintrules.c"   /* ours v10.6.144: Options > FIGHT Vintage Rules OLD / NEW (guard grade, trigger clan, janken) */
#include "roomset.c"     /* v10.6.97: the room's host changes its settings after making it (ROOM SETTINGS) */
#include "pr04.c"        /* ours 2026-11-24: VINTAGE-PR04 action 966 (front-row original power), history 370 (deck shuffled by your card) */
#include "aibridge.c"    /* v10.6.84: the fan CPU AI's eyes, memory and card knowledge (Fan table in the AI's Lua) */
#include "luaheap.c"     /* v10.6.85: fight Lua states allocate from a Windows heap (the fan AI's planners need it) */
#include "selfplay.c"    /* v10.6.88: CPU against CPU batches (F9 on CPU FIGHT with vgdd2_selfplay.ini), result file */
#include "legionname.c"  /* donor v10.6.120: a D-Legion vanguard has both names for zone lows 0x2E / 0x46 */
#include "scenario.c"    /* donor v10.6.124: dev tool, a CPU fight starts from a board written in a file (F6) */
#include "effcolor.c"    /* donor v10.6.125: recoloured particle effects (Omega Glendios: Link Joker crimson) */
#include "fightlog.c"    /* v10.6.93: what a recording does not say (.vgx: state per decision, resolved abilities) */
#include "study.c"       /* v10.6.130: fights between people played back (Ctrl+F9 on CPU FIGHT), the board at every decision (.vgs) */
#include "fastfwd.c"     /* v10.6.90: user-memory locks, turbo frames skip more waits (vgdd2_fast.ini) */
#include "perf.c"        /* v10.6.162: 1 ms timer, no power throttling, exact GPU poll wait */

/* v10.6.39: per-fight data of the card modules (notes keyed by turn number / card pointer), cleared at every fight
   setup (rp_reset_engine_state). A later fight starts at turn 1 again and reuses card objects, so such notes must not
   outlive their fight. Layout checks and other once-per-game flags are not touched. */
static void engine_fight_reset(void)
{
    e3_fight_reset();      /* dzbt10_e3.c */
    e5_fight_reset();      /* dzbt11_e5.c */
    b3_fight_reset();      /* dzbt11_e3.c */
    x4_fight_reset();      /* dzbt11_e4.c */
    icept_reset();         /* v10.6.71 intercept_log.c */
    nounlock_fight_reset(); /* v10.6.78 nounlock.c */
    bt17_fight_reset();     /* v10.6.127 bt17.c */
    legion_fight_reset();   /* v10.6.95 legion.c */
    delete_fight_reset();   /* v10.6.95 delete.c */
    facedown_fight_reset(); /* v10.6.87 facedown.c */
    oppbind_fight_reset();  /* v10.6.91 oppbind.c */
    oncebattle_fight_reset(); /* v10.6.91 oncebattle.c */
    otherev_fight_reset();    /* v10.6.92 otherev.c */
    diffnames_fight_reset();  /* v10.6.93 diffnames.c */
    win_fight_reset();        /* donor v10.6.123 */
    legionname_fight_reset(); /* donor v10.6.120 */
    namesel_fight_reset();    /* v10.6.93 namesel.c */
    gbt01_fight_reset();      /* v10.6.152 gbt01.c */
    tleap_fight_reset();      /* v10.6.158 tleap.c */
    gpower_fight_reset();     /* v10.6.158 gpower.c */
    approxfix_fight_reset();  /* v10.6.137 approxfix.c */
    b11e2_fight_reset();   /* dzbt11_e2.c */
    lockpick_fight_reset();     /* v10.6.143 */
    lockleave_fight_reset();    /* v10.6.144 */
    pr04_fight_reset();         /* ours 2026-11-24 */
    decl_fight_reset();    /* declare.c (v10.6.43) */
    b12_fight_reset();     /* bt12_e1.c (v10.6.44) */
    unlock_fight_reset();  /* unlocktarget.c (v10.6.81): unlocked-unit notes hold live card pointers */
    l4_fight_reset();      /* lbt02_e4.c (DZ-LBT02 E4) */
    rb_fight_reset();      /* retirebatch.c (v10.6.60) */
    ld_fight_reset();      /* legiondrive.c (v10.6.64) */
    lb3_fight_reset();     /* lbt02_e3.c (DZ-LBT02 E3) */
    z12_fight_reset();     /* dzbt12_e2.c (DZ-BT12 E2) */
    zb4_fight_reset();     /* dzbt12_e4.c (DZ-BT12 E4) */
    cmk_fight_reset();     /* COLLAB MK (collab_mk.c) */
    collab_lb_fight_reset();   /* COLLAB LB: action 620 notes */
    collab_qq_fight_reset();   /* COLLAB QQ */
    d12_fight_reset();     /* DZ-BT12 E1: Arma gauge notes (live card pointers) */
    dzbt12_e5_fight_reset();   /* DZ-BT12 E5: action 680 notes (live card pointers) */
    fw_fight_reset();      /* freezewatch.c: thinkers and think events of the old fight */
    ai_fight_reset();      /* aibridge.c (v10.6.84): the AI's memory and notebook */
    g_fight_faults = 0;    /* v10.6.40: FAULT lines are capped per fight, not per game */
    g_cd_act = NULL; g_cd_tries = 0;   /* v10.6.40: cost place 62 re-choose count */
    g_hist_synth = 0; g_hist_full_turn = g_hist_skip_turn = -1;   /* v10.6.40: history room notes */
    g_ud_ride.ability = g_ud_ride.card = NULL;                     /* v10.6.56: ride 277 note */
}

/* v10.6.56: one ride, one trigger (Vivace ridden from Lianorn Traumend) */
static void self_test_ride_once(void)
{
    uint8_t ab1[8], ab2[8], c1[8], c2[8], e1[0xE0], e2[0xE0];
    elog("self test: one ride, one trigger (v10.6.56)");
    CHECK(tloop_orig != NULL && RVA(0x1400b04f0)[0] == 0xFF, "trigger loop hooked");
    memset(e1, 0, sizeof e1); memset(e2, 0, sizeof e2);
    *(void **)(e1 + 0xD0) = c1; *(void **)(e2 + 0xD0) = c2;
    *(uint32_t *)e1 = 5513;
    g_ud_ride.ability = g_ud_ride.card = NULL;
    /* Traumend -> Vivace: 277 matches, then 4 matches too -> only once */
    CHECK(ud_ride_once(ab1, 277, e1, 1) == 1 && ud_ride_once(ab1, 4, e1, 1) == 0 && !g_ud_ride.ability,
          "277 then 4 for the same ability and placed card: the second does not match");
    /* a plain Lianorn (not in the state): only 4 */
    CHECK(ud_ride_once(ab1, 4, e1, 1) == 1, "4 alone matches");
    /* Vivace -> Vivace in the state: 277 matches, 4 does not (same name); the note is gone afterwards */
    CHECK(ud_ride_once(ab1, 277, e1, 1) == 1 && ud_ride_once(ab1, 4, e1, 0) == 0 && !g_ud_ride.ability &&
          ud_ride_once(ab1, 4, e1, 1) == 1, "277 then a 4 that did not match: the note is cleared, a later 4 matches");
    /* another ability (other card / other printing) or another placed card is not touched */
    CHECK(ud_ride_once(ab1, 277, e1, 1) == 1 && ud_ride_once(ab2, 4, e1, 1) == 1 && g_ud_ride.ability == ab1 &&
          ud_ride_once(ab1, 4, e2, 1) == 1 && !g_ud_ride.ability, "4 for another ability or another placed card still matches");
    /* 277 that did not match notes nothing; other events untouched */
    CHECK(ud_ride_once(ab1, 277, e1, 0) == 0 && !g_ud_ride.ability && ud_ride_once(ab1, 4, e1, 1) == 1 &&
          ud_ride_once(ab1, 5, e1, 1) == 1, "a 277 that did not match notes nothing");
    g_ud_ride.ability = ab1; g_ud_ride.card = c1;
    rp_reset_engine_state();
    CHECK(!g_ud_ride.ability && !g_ud_ride.card, "fight setup clears the ride note");
}

static void self_test_fight_reset(void)
{
    int bp_ok = g_b3_bpno_ok;
    elog("self test: per-fight notes (v10.6.39)");
    g_b3_bp.set = 1; g_b3_bp.turn = 7; g_b3_bp.before = 1;
    g_b3_own_req[0].card = (void *)&g_fail; g_b3_own_req[0].turn = 7; g_b3_own_next = 1;
    g_b3_picks[0].card = (void *)&g_fail; g_b3_picks[0].turn = 7;
    g_x4_no_auto[0].card = (void *)&g_fail; g_x4_no_auto[0].turn = 7; g_x4_no_auto_turn = 7;
    g_b11e2_prison.turn = 7; g_b11e2_prison.n = 1; g_b11e2_first_turn = 7; g_b11e2_first_n = 1;
    g_e5_paid[0].serial = 3; g_e5_paid[0].turn = 7; g_e5_total[0].req = (uint8_t *)&g_fail;
    g_e3_paid[0].serial = 3; g_e3_paid[0].turn = 7; g_e3_eb_zero.turn = 7; g_e3_eb_zero.card = (void *)&g_fail;
    rp_reset_engine_state();                    /* what every fight setup runs (replay.c fight setup hook) */
    CHECK(!g_b3_bp.set && !g_b3_own_req[0].card && !g_b3_own_next && !g_b3_picks[0].card,
          "fight setup clears E3's notes (condition 1125 battles before the battle phase, action 500 attackers, picks)");
    CHECK(!g_x4_no_auto[0].card && g_x4_no_auto_turn == -1, "fight setup clears E4's AUTO block table");
    CHECK(!g_b11e2_prison.turn && !g_b11e2_prison.n && !g_b11e2_first_turn && !g_b11e2_first_n, "fight setup clears E2's Prison / first guardian notes");
    CHECK(!g_e5_paid[0].serial && !g_e5_total[0].req && !g_e3_paid[0].serial && !g_e3_eb_zero.card,
          "fight setup clears the paid-cost notes (DZ-BT11 E5, DZ-BT10 E3 incl. the [EB]-at-0 note)");
    CHECK(g_b3_bpno_ok == bp_ok, "fight setup keeps the layout checks");
}

static int g_mid_mode;
static void mid_test_cb(Regs *r)
{
    if (g_mid_mode == 1) r->rcx += 10;                                  /* change an argument   */
    if (g_mid_mode == 2) { r->rax = 99; r->resume = r->r8; }            /* return early via ret */
}

/* The mid-hook stub, on a scratch function: int f(int x) { return 2 * x + 1; } */
static void self_test_mid_hook(void)
{
    static const uint8_t fn[] = {0x8D, 0x04, 0x09,                     /* lea eax, [rcx+rcx]  */
                                 0x83, 0xC0, 0x01,                     /* add eax, 1          */
                                 0x90, 0x90, 0x90, 0x90, 0x90, 0x90, 0x90, 0x90,
                                 0xC3};                                /* ret                 */
    typedef int (*F)(int x, int unused, uint64_t ret_addr);
    uint8_t *code = (uint8_t *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    F f = (F)code;
    if (!code) { CHECK(0, "mid hook: scratch memory"); return; }
    memcpy(code, fn, sizeof fn);
    CHECK(f(5, 0, 0) == 11, "mid hook: scratch function before hooking");
    CHECK(mid_hook("selftest", code, fn, 14, mid_test_cb), "mid hook: installed");
    g_mid_mode = 0;
    CHECK(f(5, 0, 0) == 11, "mid hook: stolen bytes run, result unchanged");
    g_mid_mode = 1;
    CHECK(f(5, 0, 0) == 31, "mid hook: callback changes a register");
    g_mid_mode = 2;
    CHECK(f(5, 0, (uint64_t)(code + 14)) == 99, "mid hook: callback redirects (early return)");
    g_mid_mode = 0;
    {   /* flags set before the site reach the stolen bytes: int g(int x) { return x == 5 ? 2 : 1; } */
        static const uint8_t fn2[] = {0x83, 0xF9, 0x05,                 /* cmp ecx, 5          */
                                      0xB8, 0x01, 0x00, 0x00, 0x00,     /* mov eax, 1  <- site */
                                      0xBA, 0x02, 0x00, 0x00, 0x00,     /* mov edx, 2          */
                                      0x0F, 0x44, 0xC2,                 /* cmove eax, edx      */
                                      0x90, 0xC3};                      /* nop; ret            */
        uint8_t *code2 = code + 32;
        F g = (F)code2;
        memcpy(code2, fn2, sizeof fn2);
        CHECK(mid_hook("selftest flags", code2 + 3, fn2 + 3, 14, mid_test_cb), "mid hook: installed after a cmp");
        CHECK(g(5, 0, 0) == 2 && g(4, 0, 0) == 1, "mid hook: the game's flags reach the stolen bytes");
    }
}

/* Extra shop packs: section remap, virtual shop_buy row, the rate path list (stub tables). */
static void *t_ctl_row(void *ctl, int sec, int row) { static uint32_t r[3]; (void)ctl; r[0] = sec; r[1] = row; return r; }
static int t_ctl_count(void *ctl, int sec) { (void)ctl; return 10 + sec; }
static int t_supply_rows = 3;   /* fake supply_list: rows 0-1 real packs, 2 = DZ-BT09 (56), 3 = BT10 (57), 4 = DZ-BT10 (58), 5 = CUSTOM (59, filter only) */
static void *t_table_row(int t, int sec, int row)
{
    static uint8_t r[44];
    (void)sec;
    memset(r, 0, sizeof r);
    if (t == 0x90) {
        strcpy_s((char *)r, 32, row == 2 ? "DZ-BT09" : row == 3 ? "BT10" : row == 4 ? "DZ-BT10" : row == 5 ? "CUSTOM" : "DZ-BT08");
        *(uint16_t *)(r + 0x20) = (uint16_t)(row == 2 ? 56 : row == 3 ? 57 : row == 4 ? 58 : row == 5 ? 59 : row);
    }
    else *(uint32_t *)r = 1000 + row;
    return r;
}
static int t_table_count(int t, int sec) { return t == 0xA9 && sec == 0 ? 56 : t == 0x90 ? t_supply_rows : 3; }

static void self_test_shop(void)
{
    static uint8_t res[0x4400];
    CtlRowFn cr0 = ctl_row; CtlCountFn cc0 = ctl_count; TableRowFn tr0 = table_row; TableCountFn tc0 = table_count;
    uint8_t **single = (uint8_t **)RVA(0x140c62950), *saved = *single;
    uint32_t *rr;
    Regs regs;
    ctl_row = t_ctl_row; ctl_count = t_ctl_count; table_row = t_table_row; table_count = t_table_count;
    memset(res, 0, sizeof res);
    strcpy_s((char *)res + 0x2738 + 56 * 128, 128, "table/shop/msg/shop_msg.mbb");
    memset(&regs, 0, sizeof regs); regs.rbx = (uint64_t)res;
    shop_paths_cb(&regs);
    CHECK(regs.r8 == 58 && regs.rdx == (uint64_t)g_shop_paths && regs.rcx == (uint64_t)(res + 0x1A8) &&
          regs.resume == (uint64_t)RVA(0x14023c131), "shop: loader gets 57 + 1 files and the call runs");
    CHECK(strcmp(g_shop_paths[57], "table/shop/pack/rate/DZ-BT09/rate_DZ_BT09.tbb") == 0 &&
          strcmp(g_shop_paths[56], "table/shop/msg/shop_msg.mbb") == 0, "shop: DZ-BT09 rate file after shop_msg");
    CHECK(shop_remap(0x6F) == 0x6F && shop_remap(112) == 119 && shop_remap(113) == 120 && shop_remap(114) == -1 &&
          shop_remap(0x75) == -1, "shop: pack 56 rate sections -> 119/120");
    rr = (uint32_t *)shop_rate_row(res, 113, 4);
    CHECK(rr && rr[0] == 120 && rr[1] == 4 && shop_rate_row(res, 114, 0) == NULL, "shop: rate rows of pack 56 read section 120");
    CHECK(shop_count_for(res, 112, 0) == 129 && shop_count_for(res, 0x75, 1) == 127 && shop_count_for(res, 0x77, 0) == 0 &&
          shop_count_for(res, 5, 0) == 15, "shop: section counts (pack 56, message caller, out of range, normal pack)");
    *single = NULL;
    CHECK(shopbuy_count(0) == 56, "shop_buy: no virtual row outside the shop");
    *single = res;
    CHECK(shopbuy_count(0) == 57 && shopbuy_count(7) == 3 && shopbuy_count(8) == 0, "shop_buy: virtual DZ-BT09 row in the shop");
    CHECK(*(uint32_t *)shopbuy_row(0, 56) == 56 && *(uint32_t *)((uint8_t *)shopbuy_row0(56) + 4) == 300 &&
          *(uint16_t *)((uint8_t *)shopbuy_row0(56) + 8) == 4 && *(uint32_t *)shopbuy_row(0, 55) == 1055,
          "shop_buy: row 56 = index 56, 300 VP, DZ-BT tab; real rows unchanged");
    g_shop_res_loaded = NULL;
    CHECK(shopbuy_count(0) == 56, "shop_buy: another shop object -> no virtual row");
    /* v9.6: a second extra pack (BT10, supply row 57) once build-packs has written its row */
    t_supply_rows = 4;
    memset(&regs, 0, sizeof regs); regs.rbx = (uint64_t)res;
    shop_paths_cb(&regs);
    CHECK(regs.r8 == 59 && strcmp(g_shop_paths[57], "table/shop/pack/rate/DZ-BT09/rate_DZ_BT09.tbb") == 0 &&
          strcmp(g_shop_paths[58], "table/shop/pack/rate/BT10/rate_BT10.tbb") == 0, "shop: BT10 rate file after DZ-BT09's");
    CHECK(shop_remap(112) == 119 && shop_remap(113) == 120 && shop_remap(114) == 121 && shop_remap(115) == 122 &&
          shop_remap(116) == -1, "shop: pack 57 rate sections -> 121/122");
    rr = (uint32_t *)shop_rate_row(res, 115, 2);
    CHECK(rr && rr[0] == 122 && rr[1] == 2, "shop: rate rows of pack 57 read section 122");
    CHECK(shopbuy_count(0) == 58 && *(uint32_t *)shopbuy_row(0, 57) == 57 &&
          *(uint32_t *)((uint8_t *)shopbuy_row0(57) + 4) == 200 && *(uint16_t *)((uint8_t *)shopbuy_row0(57) + 8) == 9 &&
          *(uint32_t *)shopbuy_row(0, 56) == 56, "shop_buy: rows 56 DZ-BT09 + 57 BT10 (200 VP, vintage tab 9)");
    /* v10.6.6: DZ-BT10 (supply row 58); the filter-only CUSTOM tile (row 59) has no rate file */
    t_supply_rows = 6;
    memset(&regs, 0, sizeof regs); regs.rbx = (uint64_t)res;
    shop_paths_cb(&regs);
    CHECK(regs.r8 == 60 && strcmp(g_shop_paths[58], "table/shop/pack/rate/BT10/rate_BT10.tbb") == 0 &&
          strcmp(g_shop_paths[59], "table/shop/pack/rate/DZ-BT10/rate_DZ_BT10.tbb") == 0,
          "shop: DZ-BT10 rate file third, CUSTOM (filter only) not loaded");
    CHECK(shop_remap(116) == 123 && shop_remap(117) == 124 && shop_remap(118) == -1 && shop_remap(119) == -1,
          "shop: pack 58 rate sections -> 123/124, pack 59 (CUSTOM) has none");
    rr = (uint32_t *)shop_rate_row(res, 117, 1);
    CHECK(rr && rr[0] == 124 && rr[1] == 1 && shop_rate_row(res, 118, 0) == NULL, "shop: rate rows of pack 58 read section 124");
    CHECK(shopbuy_count(0) == 59 && *(uint32_t *)shopbuy_row(0, 58) == 58 &&
          *(uint32_t *)((uint8_t *)shopbuy_row0(58) + 4) == 300 && *(uint16_t *)((uint8_t *)shopbuy_row0(58) + 8) == 4 &&
          *(uint32_t *)shopbuy_row(0, 57) == 57, "shop_buy: virtual row 58 = DZ-BT10 (index 58, 300 VP, DZ-BT tab)");
    t_supply_rows = 3;
    *single = saved; g_shop_extra = 0; g_shop_res_loaded = NULL;
    ctl_row = cr0; ctl_count = cc0; table_row = tr0; table_count = tc0;
    CHECK(shop_hooked && RVA(0x14023c11d)[0] == 0xFF && RVA(0x14023bc80)[0] == 0xFF && RVA(0x14023bd10)[0] == 0xFF &&
          RVA(0x14023c170)[0] == 0xFF && RVA(0x14023c180)[0] == 0xFF && RVA(0x14023c1a0)[0] == 0xFF,
          "shop hooks installed (6 sites)");
}

/* Card-text badges: codes 50+ go to the appended sprites, everything else is left alone. */
static void self_test_badges(void)
{
    uint8_t gtsh[16] = {'G', 'T', 'S', 'H'}, sheet[0x40] = {0};
    Regs regs;
    *(uint8_t **)(sheet + 0x18) = gtsh;
    *(uint32_t *)(gtsh + 0xC) = 245;                                    /* one badge (code 50) */
    CHECK(badge_code(50, 0, sheet) + 0x1F == 243 && badge_code(50, 1, sheet) + 0x70 == 244,
          "badges: code 50 -> sprite 243 (normal) / 244 (small)");
    CHECK(badge_code(44, 0, sheet) == 44 && badge_code(49, 1, sheet) == 49 && badge_code(0, 0, sheet) == 0,
          "badges: the game's codes 0-49 (GB1 = 44) unchanged");
    CHECK(badge_code(51, 0, sheet) == 51, "badges: a code without sprites unchanged");
    *(uint32_t *)(gtsh + 0xC) = 243;
    CHECK(badge_code(50, 0, sheet) == 50, "badges: unmodded sheet -> code unchanged");
    gtsh[0] = 'X'; *(uint32_t *)(gtsh + 0xC) = 245;
    CHECK(badge_code(50, 0, sheet) == 50 && badge_code(50, 0, NULL) == 50, "badges: no GTSH -> code unchanged");
    gtsh[0] = 'G';
    memset(&regs, 0, sizeof regs); regs.r14 = 50; regs.rdi = (uint64_t)sheet;
    icon_sprite_cb(&regs);
    CHECK(regs.r14 + (*(int32_t *)RVA(0x140c90290) == 1 ? 0x70 : 0x1F) == 243 +
          (*(int32_t *)RVA(0x140c90290) == 1), "badges: callback rewrites r14");
    regs.r14 = 44;
    icon_sprite_cb(&regs);
    CHECK(regs.r14 == 44, "badges: callback leaves GB1 alone");
    CHECK(icon_hooked && RVA(0x1402bac58)[0] == 0xFF, "badges: renderer hooked at 0x1402bac58");
}

/* Track C logic with stub game functions and a fake game object (no game state touched). */
static int t_fires, t_last_player, t_last_ev, t_orig_calls;
static uint8_t *t_last_card;
static void t_fire(uint16_t p, uint16_t ev, uint8_t *card) { t_fires++; t_last_player = p; t_last_ev = ev; t_last_card = card; }
static void t_fire_src(uint16_t p, uint16_t ev, uint8_t *card, uint8_t *src) { (void)src; t_fire(p, ev, card); }
static void *t_rec_init(uint8_t *dst, void *live) { (void)live; memset(dst, 0, 0x40); return dst; }
static uint64_t t_act_orig(uint8_t *act) { (void)act; t_orig_calls++; return 7; }
static uint8_t t_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{ (void)self; (void)ev; (void)extra; (void)list; return *(uint16_t *)(trig + 0xE) == 0; }   /* 1 iff high half cleared */
static uint8_t t_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{ (void)trig; (void)list; return extra == self; }

static void self_test_events(void)
{
    FireFn f0 = fire_event; FireSrcFn f1 = fire_event_src; RecInitFn r0 = rec_init;
    DispFn d0 = disp_orig; SubjFn s0 = subj_this_card; ActFn a0 = drive_orig, a1 = discard_orig, a2 = sb_orig;
    static uint8_t g[0x4000], act[0x200], cards[2 * REC_SIZE], self[REC_SIZE], other[REC_SIZE], trig[0x40], live[8];
    fire_event = t_fire; fire_event_src = t_fire_src; rec_init = t_rec_init; disp_orig = t_disp_orig;
    subj_this_card = t_subj; drive_orig = discard_orig = sb_orig = t_act_orig;
    g_test_game = g;
    /* dispatcher: 477 = this card; high half 0x101 = event card is the opponent's, high half restored */
    OWNER(self) = 0; OWNER(other) = 1;
    CHECK(disp_hook(self, trig, 477, self, NULL) == 1 && disp_hook(self, trig, 477, other, NULL) == 0, "event 477: only this card");
    CHECK(disp_hook(self, trig, 483, self, NULL) == 1 && disp_hook(self, trig, 483, other, NULL) == 0,
          "event 483 (Legion): only this card, not swallowed by the E1 480-489 range (v10.6.74)");
    *(uint16_t *)(trig + 0xE) = 0x101;
    CHECK(disp_hook(self, trig, 435, other, NULL) == 1, "0x101: opponent's card passes");
    CHECK(disp_hook(self, trig, 435, self, NULL) == 0, "0x101: own card fails");
    CHECK(*(uint16_t *)(trig + 0xE) == 0x101, "0x101: high half restored");
    {   /* v10.6.94 markers 0x103 (another card) and 0x104 (another card, this card face up) */
        static uint8_t lc_self[0x80], lc_other[0x80];
        LIVE(self) = lc_self; LIVE(other) = lc_other;
        *(uint32_t *)(lc_self + 0x5C) = 2;
        *(uint16_t *)(trig + 0xE) = 0x103;
        CHECK(disp_hook(self, trig, 391, other, NULL) == 1, "0x103: another card passes");
        CHECK(disp_hook(self, trig, 391, self, NULL) == 0, "0x103: this card itself fails");
        CHECK(disp_hook(self, trig, 391, NULL, NULL) == 0, "0x103: no event card fails");
        *(uint16_t *)(trig + 0xE) = 0x104;
        CHECK(disp_hook(self, trig, 391, other, NULL) == 1 && disp_hook(self, trig, 391, self, NULL) == 0,
              "0x104: another card passes while this card is face up, itself fails");
        *(uint32_t *)(lc_self + 0x5C) = 0;
        CHECK(disp_hook(self, trig, 391, other, NULL) == 0, "0x104: a face-down card does not trigger");
        *(uint16_t *)(trig + 0xE) = 0x103;
        CHECK(disp_hook(self, trig, 391, other, NULL) == 1 && *(uint16_t *)(trig + 0xE) == 0x103, "0x103: face down still passes, high half restored");
        LIVE(self) = NULL; LIVE(other) = NULL;
    }
    *(uint16_t *)(trig + 0xE) = 0;
    /* drive step: fires 476 for the attacker in state 0 only */
    t_fires = t_orig_calls = 0;
    memset(act, 0, sizeof act); ACT_PLAYER(act) = 1;
    CHECK(drive_hook(act) == 7 && t_fires == 1 && t_last_ev == 476 && t_last_player == 1 && t_orig_calls == 1, "476 at state 0");
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 1; t_fires = 0;
    CHECK(drive_hook(act) == 7 && t_fires == 0, "476 not when switching to state 1");
    /* discard: opponent's hand card, my ride phase, an ability resolving */
    memset(act, 0, sizeof act); memset(cards, 0, sizeof cards);
    ACT_COUNT(act) = 2; ACT_CARDS(act) = cards;
    OWNER(cards) = 1; PREV_POS(cards) = 9; OWNER(cards + REC_SIZE) = 1; PREV_POS(cards + REC_SIZE) = 9;
    *(void **)EFFECT_CTX(g) = live; LIVE(EFFECT_SRC(g)) = live; OWNER(EFFECT_SRC(g)) = 0;
    TURN_PLAYER(g) = 0; PHASE(g) = 3; t_fires = 0;
    CHECK(discard_hook(act) == 7 && t_fires == 1 && t_last_ev == 475 && t_last_player == 0 && t_last_card == cards, "475 once for an opponent's discard");
    PHASE(g) = 4; t_fires = 0; discard_hook(act);
    CHECK(t_fires == 0, "475 not in the main phase");
    PHASE(g) = 3; OWNER(cards) = OWNER(cards + REC_SIZE) = 0; t_fires = 0; discard_hook(act);
    CHECK(t_fires == 0, "475 not for my own discard");
    TURN_PLAYER(g) = 1; OWNER(cards) = OWNER(cards + REC_SIZE) = 1; t_fires = 0; discard_hook(act);
    CHECK(t_fires == 0, "475 not on the opponent's turn");
    /* soul blast: for a cost, one fire per own card */
    OWNER(cards) = 0; OWNER(cards + REC_SIZE) = 1; ACT_FLAGS(act) = 0x100; t_fires = 0;
    CHECK(sb_hook(act) == 7 && t_fires == 1 && t_last_ev == 477 && t_last_card == cards, "477 per own card SB'd for a cost");
    ACT_FLAGS(act) = 0x80; t_fires = 0; sb_hook(act);
    CHECK(t_fires == 0, "477 not when not for a cost");
    /* a fault inside a hook is contained */
    ACT_FLAGS(act) = 0x100; ACT_CARDS(act) = (uint8_t *)16; t_fires = 0;
    CHECK(sb_hook(act) == 7 && t_fires == 0, "fault in a hook is caught, game code still runs");
    g_test_game = NULL;
    fire_event = f0; fire_event_src = f1; rec_init = r0; disp_orig = d0; subj_this_card = s0;
    drive_orig = a0; discard_orig = a1; sb_orig = a2;
    CHECK(disp_orig && drive_orig && discard_orig && sb_orig, "v2 event hooks installed");
}

/* Tracks E and B (Daikaiser, Minerva, [Mental Pollution]) with stubs and fake cards. */
static uint8_t *t_cards[4];
static int t_crit_kind, t_crit_value;
static void *t_cq_init(void *q) { return q; }
static void t_cq_zone(void *q, int z, int s) { (void)q; (void)z; (void)s; }
static void t_collect(void *q, CardList *out) { int i; (void)q; for (i = 0; i < 2; i++) out->data[out->count++] = t_cards[i]; }
static void *t_alloc(void) { return NULL; }
static uint8_t t_trigtype(void *data, int32_t v) { return *(int32_t *)data == v; }
static uint8_t t_ride(void *card, void *vg, uint8_t by) { (void)card; (void)vg; (void)by; return 1; }
static void *t_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1; }
static void *t_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }
static void t_add_crit(void *q, int32_t kind, int32_t sub, int32_t v, int32_t join, uint8_t flag)
{ (void)q; (void)sub; (void)join; (void)flag; t_crit_kind = kind; t_crit_value = v; }
static uint16_t t_owner(void *card) { (void)card; return 1; }
static uint8_t t_recpair(uint8_t *r, int16_t t, int32_t v) { (void)r; (void)t; (void)v; return 1; }

static void self_test_states(void)
{
    static uint8_t g[0x4000], c0[0x100], c1[0x100], granter[0x100], other[0x100], st0[3 * STATUS_SIZE], st1[STATUS_SIZE];
    static uint8_t rec[REC_SIZE], act[0x200], recs[STATUS_SIZE], targets[0x20], eff[0x90], trig[0x40], pair[8];
    static void *tlist[1];
    int32_t data = 5, crit[4] = {100, 0, 1, 0};
    CQInit i0 = cq_init; CQZone z0 = cq_zone; CollectFn k0 = cq_collect; AllocFn al0 = game_allocator;
    TrigTypeFn tt0 = trigtype_orig; RideFn rd0 = ride_orig; EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    AddCritFn ac0 = add_criterion; OwnerFn ow0 = card_owner; ActFn ap0 = append_exec_orig; RecPairFn rp0 = recpair_orig;
    FireFn f0 = fire_event; RecInitFn r0 = rec_init; SubjFn s0 = subj_this_card; DispFn d0 = disp_orig;
    cq_init = t_cq_init; cq_zone = t_cq_zone; cq_collect = t_collect; game_allocator = t_alloc;
    trigtype_orig = t_trigtype; ride_orig = t_ride; eff_orig = t_eff_orig; status_apply = t_status_apply;
    add_criterion = t_add_crit; card_owner = t_owner; append_exec_orig = t_act_orig; recpair_orig = t_recpair;
    fire_event = t_fire; rec_init = t_rec_init; subj_this_card = t_subj; disp_orig = t_disp_orig;
    g_test_game = g;

    /* action -> status: the game's table on the mapped image, plus the new actions */
    *(int16_t *)(eff + 0x68) = 13;  CHECK(status_of_effect(eff) == 7, "status of action 13 = 7 (cannot be hit)");
    *(int16_t *)(eff + 0x68) = 430; CHECK(status_of_effect(eff) == K_MP, "status of action 430 = Mental Pollution");
    *(int16_t *)(eff + 0x68) = 440; CHECK(status_of_effect(eff) == -1, "status of action 440 = none");
    CHECK(status_of_effect(NULL) == 0, "status of no effect = 0");
    /* trigger type NOT */
    CHECK(trigtype_hook(&data, 5) == 1 && trigtype_hook(&data, 0x8005) == 0 && trigtype_hook(&data, 0x8001) == 1,
          "filter 17 value 0x8005 = other than [Over]");
    /* Minerva: rides only while her own ability resolves */
    *(uint32_t *)(c0 + 0x18) = 0x80000000u | 8810;
    LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(ride_hook(c0, NULL, 0) == 0, "Minerva: no ride by the rules");
    LIVE(EFFECT_SRC(g)) = c1;
    CHECK(ride_hook(c0, NULL, 1) == 0, "Minerva: no ride by another card's ability");
    LIVE(EFFECT_SRC(g)) = c0;
    CHECK(ride_hook(c0, NULL, 1) == 1, "Minerva: rides by her own ability");
    *(uint32_t *)(c0 + 0x18) = 9222; LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(ride_hook(c0, NULL, 0) == 0, "Minerva SR22 printing: no ride by the rules either");
    *(uint32_t *)(c1 + 0x18) = 8811; LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(ride_hook(c1, NULL, 0) == 1, "other cards ride normally");
    /* Daikaiser: action 440 nullifies the guardian's cannot-be-hit statuses only */
    t_cards[0] = c0; t_cards[1] = c1;
    *(int32_t *)(c0 + 0x74) = 3; *(uint8_t **)(c0 + 0x80) = st0;
    *(void **)(st0) = granter;                     *(int32_t *)(st0 + 0x1C) = 7;
    *(void **)(st0 + STATUS_SIZE) = granter;       *(int32_t *)(st0 + STATUS_SIZE + 0x1C) = 1;
    *(void **)(st0 + 2 * STATUS_SIZE) = other;     *(int32_t *)(st0 + 2 * STATUS_SIZE + 0x1C) = 7;
    *(int32_t *)(c1 + 0x74) = 1; *(uint8_t **)(c1 + 0x80) = st1;
    *(void **)(st1) = granter;                     *(int32_t *)(st1 + 0x1C) = 43;
    tlist[0] = granter; *(int32_t *)(targets + 0xC) = 1; *(void ***)(targets + 0x18) = tlist;
    *(int16_t *)(eff + 0x68) = 440;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL, "action 440 queues nothing");
    CHECK(*(int32_t *)(st0 + 0x1C) == 0 && *(int32_t *)(st1 + 0x1C) == 0, "440: the guardian's kinds 7/43 nullified");
    CHECK(*(int32_t *)(st0 + STATUS_SIZE + 0x1C) == 1 && *(int32_t *)(st0 + 2 * STATUS_SIZE + 0x1C) == 7,
          "440: other statuses and other guardians untouched");
    *(int16_t *)(eff + 0x68) = 430;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == (void *)2, "action 430 goes to the status case");
    *(int16_t *)(eff + 0x68) = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == (void *)1, "other actions go to the game");
    /* Mental Pollution: filter 100 on records, queries; conditions 1020-1022; event 470 */
    memset(st1, 0, sizeof st1);
    *(int32_t *)(st1 + 0x1C) = K_MP; st1[0x38] = 1;
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x4C8) = 1; rec[0x4D0] = 1; *(int32_t *)(rec + 0x4D4) = K_MP;
    CHECK(recpair_hook(rec, 100, 1) == 1 && recpair_hook(rec, 100, 0) == 0, "filter 100 on a record in MP");
    rec[0x4D0] = 0;
    CHECK(recpair_hook(rec, 100, 1) == 0, "filter 100: inactive status is not MP");
    *(int16_t *)(rec + 0xA) = 1;                 /* the field v2-v4 wrongly read: no longer a vanguard */
    CHECK(recpair_hook(rec, 100, 2) == 0, "filter 100 value 2: record +0x0A is not the zone");
    POS(rec) = 1;
    CHECK(recpair_hook(rec, 100, 2) == 1, "filter 100 value 2: vanguard (record zone 1) passes");
    REC_FLAGS(rec) = 0x2000;
    CHECK(recpair_hook(rec, 100, 2) == 0, "filter 100 value 2: an attached unit on VC is not a vanguard");
    REC_FLAGS(rec) = 0; POS(rec) = 0;
    CHECK(recpair_hook(rec, 16, 2) == 1, "other filter types go to the game");
    *(int16_t *)pair = 100; *(int32_t *)(pair + 4) = 1; t_crit_kind = 0;
    pairbuild_hook(pair, NULL);
    CHECK(t_crit_kind == 100 && t_crit_value == 1, "filter 100 builds criterion 100");
    CHECK(criteval_hook(NULL, c1, crit) == 1, "criterion 100: unit in MP");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, c1, crit) == 0, "criterion 100 value 0: unit in MP fails");
    {   /* value 2 on live cards: in MP, or the vanguard (zone +0x20 == 1, not attached) */
        static uint8_t vgc[0x100];
        crit[2] = 2;
        memset(vgc, 0, sizeof vgc);
        *(int16_t *)(vgc + 0x10) = 1;           /* the field v2-v4 wrongly read */
        CHECK(criteval_hook(NULL, vgc, crit) == 0, "criterion 100 value 2: live +0x10 is not the zone");
        CARD_ZONE(vgc) = 1;
        CHECK(criteval_hook(NULL, vgc, crit) == 1, "criterion 100 value 2: the vanguard passes (Sybilt stands itself)");
        CARD_FLAGS(vgc) = 0x2000;
        CHECK(criteval_hook(NULL, vgc, crit) == 0, "criterion 100 value 2: an attached unit on VC fails");
        CARD_ZONE(vgc) = 3; CARD_FLAGS(vgc) = 0;
        CHECK(criteval_hook(NULL, vgc, crit) == 0 && criteval_hook(NULL, c1, crit) == 1,
              "criterion 100 value 2: rear-guard only in MP");
        crit[2] = 0;
    }
    *(void **)(rec + 0xD0) = c1; OWNER(rec) = 1; TURN_PLAYER(g) = 1; PHASE(g) = 6;
    CHECK(state_condition(rec, 1020) == 1 && state_condition(rec, 1021) == 0, "condition 1020/1021");
    CHECK(state_condition(rec, 1022) == 1, "condition 1022: your end phase");
    PHASE(g) = 5;
    CHECK(state_condition(rec, 1022) == 0, "condition 1022: not in the battle phase");
    *(int32_t *)(recs + 0x1C) = K_MP; *(int32_t *)(act + 0x1B4) = 1; *(uint8_t **)(act + 0x1C0) = recs;
    *(void **)(act + 0x1A0) = c1; t_fires = 0;
    CHECK(append_exec_hook(act) == 7 && t_fires == 1 && t_last_ev == 470 && t_last_player == 1, "470 after MP is appended");
    *(int32_t *)(recs + 0x1C) = 1; t_fires = 0; append_exec_hook(act);
    CHECK(t_fires == 0, "470 not for other statuses");
    OWNER(rec) = 1; TURN_PLAYER(g) = 1;
    CHECK(disp_hook(rec, trig, 470, rec, NULL) == 1, "470 on your turn");
    TURN_PLAYER(g) = 0;
    CHECK(disp_hook(rec, trig, 470, rec, NULL) == 0, "470 not on the opponent's turn");
    /* marker 0x102: by this unit's ability */
    *(uint16_t *)(trig + 0xE) = 0x102; LIVE(EFFECT_SRC(g)) = c1;
    CHECK(disp_hook(rec, trig, 333, NULL, NULL) == 1, "0x102: by this unit's ability");
    LIVE(EFFECT_SRC(g)) = c0;
    CHECK(disp_hook(rec, trig, 333, NULL, NULL) == 0, "0x102: by another card's ability");
    *(uint16_t *)(trig + 0xE) = 0;

    g_test_game = NULL;
    cq_init = i0; cq_zone = z0; cq_collect = k0; game_allocator = al0; trigtype_orig = tt0; ride_orig = rd0;
    eff_orig = e0; status_apply = sa0; add_criterion = ac0; card_owner = ow0; append_exec_orig = ap0;
    recpair_orig = rp0; fire_event = f0; rec_init = r0; subj_this_card = s0; disp_orig = d0;
    CHECK(eff_orig && status_replaced && trigtype_orig && ride_orig && append_exec_orig && recpair_orig &&
          pairbuild_orig && criteval_orig, "v2 effect/status/filter/ride hooks installed");
}

/* v10.6.6 (DZ-BT10): action 445 / status 495 (Stray Garden), conditions 1009-1012, with fake fighters, player
 * cards and status lists; the game's status check 0x140112a30 is stubbed by a walk over the same list layout. */
static uint8_t *t_sg_fighter_of[2];
static void *t_sg_list, *t_sg_card;
static int32_t t_sg_kind;
static int t_sg_filtered, t_sg_calls;
static void *t_sg_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_sg_fighter_of[i] : NULL;
}
static uint8_t t_sg_status_has(void *list, int32_t kind, void *card, uint8_t filtered)
{
    int i, n = *(int32_t *)((uint8_t *)list + 0xC);
    uint8_t *e = *(uint8_t **)((uint8_t *)list + 0x18);
    t_sg_calls++; t_sg_list = list; t_sg_kind = kind; t_sg_card = card; t_sg_filtered = filtered;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) return 1;
    return 0;
}

static void self_test_dzbt10(void)
{
    static uint8_t g[0x4000], f0[0x9A40], f1[0x9A40], pc0[0x100], pc1[0x100], unit[0x100], st0[2 * STATUS_SIZE],
        st1[STATUS_SIZE], rec[REC_SIZE], eff[0x90], entry[0x40];
    FighterFn fo0 = fighter_of; StatusHasFn sh0 = status_has; EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    int ok0 = g_world_layout_ok;
    CHECK(g_world_layout_ok && status_has == (StatusHasFn)RVA(0x140112a30),
          "v10.6.6: the exe's Dark Night check (player card +0x9A18, list +0x68) and intercept flag code match");
    fighter_of = t_sg_fighter; status_has = t_sg_status_has; eff_orig = t_eff_orig; status_apply = t_status_apply;
    g_test_game = g;
    t_sg_fighter_of[0] = f0; t_sg_fighter_of[1] = f1;
    PLAYER_CARD(f0) = pc0; PLAYER_CARD(f1) = pc1;
    *(int32_t *)(pc0 + 0x74) = 2; *(uint8_t **)(pc0 + 0x80) = st0;   /* status list +0x68: +0xC count, +0x18 entries */
    *(int32_t *)(pc1 + 0x74) = 1; *(uint8_t **)(pc1 + 0x80) = st1;
    *(int32_t *)(st0 + 0x1C) = 0x12; st0[0x38] = 1;                    /* Dark Night is not Stray Garden */
    *(int32_t *)(st0 + STATUS_SIZE + 0x1C) = K_STRAY_GARDEN; st0[STATUS_SIZE + 0x38] = 0;
    *(int32_t *)(st1 + 0x1C) = K_STRAY_GARDEN; st1[0x38] = 0;
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 10513; OWNER(rec) = 0; LIVE(rec) = unit;

    /* action 445 -> status 495, through the generic status case like 34/35 */
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 445;
    CHECK(status_of_effect(eff) == K_STRAY_GARDEN, "status of action 445 = 495 (Stray Garden)");
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2, "action 445 goes to the generic status case");
    *(int16_t *)(eff + 0x68) = 34;
    CHECK(status_of_effect(eff) == 0x12 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1,
          "action 34 (Dark Night) still the game's: status 0x12, its own dispatcher case");
    *(int16_t *)(eff + 0x68) = 446;
    CHECK(status_of_effect(eff) == -1, "status of action 446 = none");

    /* 1009 / 1010 */
    t_sg_calls = 0;
    CHECK(dzbt10_condition(rec, 1009) == 0 && dzbt10_condition(rec, 1010) == 1,
          "1009/1010: an inactive Stray Garden entry (and Dark Night) is not Stray Garden");
    CHECK(t_sg_calls == 2 && t_sg_list == pc0 + 0x68 && t_sg_kind == K_STRAY_GARDEN && t_sg_card == NULL && t_sg_filtered == 1,
          "1009: asks 0x140112a30(your player card + 0x68, 495, NULL, 1) like kind 26");
    st0[STATUS_SIZE + 0x38] = 1;
    CHECK(dzbt10_condition(rec, 1009) == 1 && dzbt10_condition(rec, 1010) == 0, "1009/1010: your World is Stray Garden");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1009, NULL, NULL, 0, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1010, NULL, NULL, 0, 0) == 0,
          "1009/1010 through the condition hook (no subject block: entry-level cond_kind works)");
    OWNER(rec) = 1;
    CHECK(dzbt10_condition(rec, 1009) == 0 && dzbt10_condition(rec, 1010) == 1 && t_sg_list == pc1 + 0x68,
          "1009: the opponent's World is their own player card's (inactive there)");
    st1[0x38] = 1;
    CHECK(dzbt10_condition(rec, 1009) == 1, "1009: player 1's Stray Garden");
    OWNER(rec) = 2;
    CHECK(dzbt10_condition(rec, 1009) == 0 && dzbt10_condition(rec, 1010) == 1, "1009: no fighter -> not Stray Garden");
    OWNER(rec) = 0; PLAYER_CARD(f0) = NULL;
    CHECK(dzbt10_condition(rec, 1009) == 0, "1009: no player card -> not Stray Garden");
    PLAYER_CARD(f0) = pc0;
    g_world_layout_ok = 0;
    CHECK(dzbt10_condition(rec, 1009) == 0 && dzbt10_condition(rec, 1012) == 0, "1009/1012 off when the layout check failed");
    g_world_layout_ok = ok0;

    /* 1011: the turn player is the owner of the ability's card (a record with no live card: drop / bind) */
    TURN_PLAYER(g) = 0; OWNER(rec) = 0;
    CHECK(dzbt10_condition(rec, 1011) == 1, "1011: your turn");
    TURN_PLAYER(g) = 1;
    CHECK(dzbt10_condition(rec, 1011) == 0, "1011: not on your opponent's turn");
    OWNER(rec) = 1; LIVE(rec) = NULL;
    CHECK(dzbt10_condition(rec, 1011) == 1 && cond_hook(rec, NULL, NULL, NULL, 1011, NULL, NULL, 0, 0) == 1,
          "1011: player 1's turn, record only (card in the bind zone)");
    OWNER(rec) = 0; LIVE(rec) = unit;

    /* 1012: live card +0x5C bit 0x100 */
    CARD_FLAGS(unit) = 0;
    CHECK(dzbt10_condition(rec, 1012) == 0, "1012: a guardian called from hand did not intercept");
    CARD_FLAGS(unit) = 0x100 | 0x10;
    CHECK(dzbt10_condition(rec, 1012) == 1 && cond_hook(rec, NULL, NULL, NULL, 1012, entry, NULL, 0, 0) == 1,
          "1012: intercepted (flag 0x100), also as cond_kind");
    CARD_FLAGS(unit) = 0x2000 | 0x80 | 0x200;
    CHECK(dzbt10_condition(rec, 1012) == 0, "1012: other card flags are not interception");
    LIVE(rec) = NULL;
    CHECK(dzbt10_condition(rec, 1012) == 0, "1012: no live card -> no");
    LIVE(rec) = unit;
    g_test_game = NULL;
    CHECK(dzbt10_condition(rec, 1011) == 0, "1011: outside a fight -> no");

    fighter_of = fo0; status_has = sh0; eff_orig = e0; status_apply = sa0;
    CHECK(((CondFn)RVA(0x1402e3410))(rec, NULL, NULL, NULL, 1013, entry, NULL, 0, 0) == 0,
          "condition 1013 (unused) takes the game's default branch: false");
}

/* Tracks A, D, F (history, conditions, places, costs, numbers, names, zones) with stubs. */
static int t_app_calls, t_app_type, t_w_calls, t_w_type, t_w_player, t_zone_last, t_zh_orig_calls, t_place_seen;
static uint8_t *t_app_list, *t_vc_rec;
static void *t_cs_card;
static void *t_hist_append(uint8_t *list, uint8_t *rec) { t_app_calls++; t_app_list = list; t_app_type = HREC_TYPE(rec); return NULL; }
static void t_hist_write(void *u, uint16_t p, uint16_t t, uint8_t *c, uint32_t f) { (void)u; (void)c; (void)f; t_w_calls++; t_w_type = t; t_w_player = p; }
static uint8_t t_per_card(void *ctx, void *a2, uint8_t *sel, uint8_t *q, void *a5, void *a6)
{ (void)ctx; (void)a2; (void)sel; (void)a5; (void)a6; return *(uint16_t *)(q + 2) == 31; }
static uint8_t t_rec_match(uint8_t *rec, uint8_t *q) { (void)q; return rec[0x100] == 1; }
static void *t_fighter(void *slot) { return slot; }
static uint8_t *t_vanguard(void *f) { (void)f; return t_vc_rec; }
static uint8_t t_hist_query(void *h, uint16_t p, void *q, int n, int c)
{ (void)h; (void)p; (void)n; (void)c; return *(uint32_t *)((uint8_t *)q + 0x3C) == 1 && *(uint32_t *)((uint8_t *)q + 0x40) == 1 &&
  *(uint32_t *)((uint8_t *)q + 0x44) == 8812 && *(uint32_t *)((uint8_t *)q + 0x10) == 0; }
static uint64_t t_place_orig(uint16_t pl, int16_t *place, uint8_t *cs) { (void)pl; t_place_seen = *place; t_cs_card = *(void **)(cs + 8); return 5; }
static uint64_t t_cost_orig(uint8_t *s, uint16_t p, void *c, int32_t st, int32_t i, uint8_t *out)
{ (void)s; (void)p; (void)c; (void)st; (void)i; *(int32_t *)(out + 8) = 3; *(int32_t *)(out + 0xC) = 0; return 9; }
static void t_cq_zone_rec(void *q, int z, int s) { (void)q; (void)s; t_zone_last = z; }
static int t_cq_count(void *q) { (void)q; return 4; }
static void t_cq_name(void *q, int k, int m, void *name, int a, uint8_t b) { (void)q; (void)k; (void)m; (void)name; (void)a; (void)b; }
static const wchar_t *t_card_name(uint32_t *id) { (void)id; return L"Toys"; }
static int t_resolve_orig(void *ctx, int v, void *a3, void *a4) { (void)ctx; (void)a3; (void)a4; return v == 113 ? 2 : v; }
static uint64_t t_zh_orig(uint16_t pl, void *ctx, void *a3, uint8_t *sel, uint8_t *q) { (void)pl; (void)ctx; (void)a3; (void)sel; (void)q; t_zh_orig_calls++; return 0; }
static int32_t t_clan(uint8_t *id) { return *(uint32_t *)id == 1 ? 7 : 0; }

static void self_test_history(void)
{
    static uint8_t g[0x4000], rec[0xC00], cards[2 * REC_SIZE], ctx[0x100], sel[0x30], subj[8], vc[0x40];
    static uint8_t self[0x400], out[0x300], cs[0x20], slotlist[0x20], slotrec[REC_SIZE], live[8];
    static uint8_t *slots[1];
    uint8_t *h = g + 0x6B0;
    HistAppendFn ha0 = hist_append_orig; HistWriteFn hw0 = hist_write; PerCardFn pc0 = per_card_history;
    RecMatchFn rm0 = rec_match; FighterFn fo0 = fighter_of; VcFn vo0 = vanguard_of; HistQuery hq0 = hist_query;
    PlaceFn pl0 = place_orig; CostSetupFn cs0 = costsetup_orig; CQInit ci0 = cq_init; CQZone cz0 = cq_zone;
    CQCount cc0 = cq_count; CQName cn0 = cq_name; CardNameFn nm0 = card_name_of; ResolveFn rs0 = resolve_orig;
    ZoneHighFn zh0 = zonehigh_orig; ClanFn cl0 = clan_of;
    hist_append_orig = t_hist_append; hist_write = t_hist_write; per_card_history = t_per_card; rec_match = t_rec_match;
    fighter_of = t_fighter; vanguard_of = t_vanguard; hist_query = t_hist_query; place_orig = t_place_orig;
    costsetup_orig = t_cost_orig; cq_init = t_cq_init; cq_zone = t_cq_zone_rec; cq_count = t_cq_count; cq_name = t_cq_name;
    card_name_of = t_card_name; resolve_orig = t_resolve_orig; zonehigh_orig = t_zh_orig; clan_of = t_clan;
    g_test_game = g;

    /* synthetic history records */
    PHASE(g) = 4; HREC_TYPE(rec) = 6; t_app_calls = 0;
    synth_history(h + 0x10, rec);
    CHECK(t_app_calls == 1 && t_app_type == 200 && HREC_TYPE(rec) == 6, "history: retire in main phase -> 200, type restored");
    PHASE(g) = 5; t_app_calls = 0; synth_history(h + 0x10, rec);
    CHECK(t_app_calls == 0, "history: retire in battle phase -> nothing");
    HREC_TYPE(rec) = 34; t_app_calls = 0; synth_history(h + 0x38, rec);
    CHECK(t_app_calls == 1 && t_app_type == 203, "history: Soul Blast -> 203");
    HREC_TYPE(rec) = 11; HREC_SRC_OWNER(rec) = 1; HREC_SRC_LIVE(rec) = live; t_app_calls = 0;
    synth_history(h + 0x2540, rec);
    CHECK(t_app_calls == 1 && t_app_type == 204 && t_app_list == h + 0x38, "history: deck search -> 204 on the searcher's list");
    HREC_TYPE(rec) = 34; HREC_COUNT(rec) = 1; HREC_CARDS(rec) = cards; OWNER(cards) = 1; POS(cards) = 8; t_app_calls = 0;
    synth_history(h + 0x2540, rec);
    CHECK(t_app_calls == 1 && t_app_type == 204, "history: look at your deck -> 204");
    OWNER(cards) = 0; t_app_calls = 0; synth_history(h + 0x2540, rec);
    CHECK(t_app_calls == 0, "history: look at the opponent's deck -> nothing");
    HREC_TYPE(rec) = 4; OWNER(cards) = 1; PREV_POS(cards) = 10; t_w_calls = 0;
    synth_history(h + 0x2540, rec);
    CHECK(t_w_calls == 1 && t_w_type == 203 && t_w_player == 1, "history: soul -> drop -> 203");
    HREC_TYPE(rec) = 1; POS(rec + 8) = 7; PREV_POS(rec + 8) = 14; LIVE(rec + 8) = live; OWNER(rec + 8) = 0; t_w_calls = 0;
    synth_history(h + 0xD28, rec);
    CHECK(t_w_calls == 1 && t_w_type == 202 && t_w_player == 0, "history: bind zone -> GC -> 202");
    HREC_TYPE(rec) = 203; t_app_calls = t_w_calls = 0; synth_history(h + 0x10, rec);
    CHECK(t_app_calls == 0 && t_w_calls == 0, "history: our own records are left alone");

    /* conditions 1002-1005, 1040, vanguard name */
    OWNER(ctx) = 0; TURN_PLAYER(g) = 1; PHASE(g) = 4;
    *(uint32_t *)subj = 4; *(uint32_t *)(subj + 4) = 0;
    CHECK(extra_condition(ctx, NULL, NULL, 1002, sel, subj) == 1 && extra_condition(ctx, NULL, NULL, 1003, sel, subj) == 0,
          "1002/1003: main phase, either turn");
    *(uint32_t *)(subj + 4) = 1;
    CHECK(extra_condition(ctx, NULL, NULL, 1002, sel, subj) == 0, "1002: main phase on your turn only");
    *(uint32_t *)subj = 31; *(uint32_t *)(subj + 4) = 0;
    CHECK(extra_condition(ctx, NULL, NULL, 1004, sel, subj) == 1 && extra_condition(ctx, NULL, NULL, 1005, sel, subj) == 0,
          "1004/1005: this card's own history");
    {
        static uint8_t list[0x20], r9[0xC00];
        static uint8_t *items[1];
        items[0] = r9; HREC_TYPE(r9) = 9; HREC_SRC_LIVE(r9) = live; r9[0x100] = 1;
        *(int32_t *)(list + 0xC) = 1; *(uint8_t ***)(list + 0x18) = items;
        CHECK(extra_condition(ctx, NULL, list, 1040, sel, subj) == 1, "1040: placement record matches");
        r9[0x100] = 0;
        CHECK(extra_condition(ctx, NULL, list, 1040, sel, subj) == 0 && extra_condition(ctx, NULL, NULL, 1040, sel, subj) == 0,
              "1040: no match / no records");
        CHECK(extra_condition(ctx, NULL, NULL, 1041, sel, subj) == 1, "1041: negation");
    }
    *(uint32_t *)vc = 0x80000000u | 8812; t_vc_rec = vc;
    *(uint32_t *)subj = 203; *(uint32_t *)(subj + 4) = 0x10000000; *(uint32_t *)(sel + 4) = 0;
    CHECK(history_condition(ctx, sel, subj, 0, 0) == 1, "1000 + vanguard name: filter (1, vanguard id) added, flags masked");
    t_vc_rec = NULL;
    CHECK(history_condition(ctx, sel, subj, 0, 0) == 0, "1000 + vanguard name: no vanguard -> false");

    /* place 20: the chosen unit's circle */
    *(int32_t *)(h + 0x2590) = 1; slots[0] = slotlist; *(uint8_t ***)(h + 0x2588) = slots;
    *(int32_t *)(slotlist + 0xC) = 1; *(uint8_t **)(slotlist + 0x18) = slotrec; LIVE(slotrec) = live;
    {
        int16_t p = 20;
        CHECK(place_hook(0, &p, cs) == 5 && t_place_seen == 8 && t_cs_card == live, "place 20 -> place 8 on the chosen unit");
        *(int32_t *)(slotlist + 0xC) = 0; *(void **)(cs + 8) = NULL;
        CHECK(place_hook(0, &p, cs) == 5 && t_place_seen == 1, "place 20 with an empty slot -> open RC");
        p = 3;
        CHECK(place_hook(0, &p, cs) == 5 && t_place_seen == 3, "other places pass through");
    }
    /* cost counts */
    *(int32_t *)(self + 0x124) = 1; *(int32_t *)(self + 0x128 + 0xF4) = 1;
    *(int32_t *)(self + 0x220 + 0x68) = 60;
    CHECK(costsetup_hook(self, 0, NULL, 0, 0, out) == 9 && *(int32_t *)(out + 0xC) == 1 && *(int32_t *)(out + 8) == 3,
          "cost place 60: one or more, up to 3");
    *(int32_t *)(self + 0x220 + 0x68) = 61;
    costsetup_hook(self, 0, NULL, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == -1 && *(int32_t *)(out + 0xC) == 0 && out[0x29C] == 1, "cost place 61: any number");
    *(int32_t *)(self + 0x220 + 0x68) = 0; out[0x29C] = 0;
    costsetup_hook(self, 0, NULL, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 3 && *(int32_t *)(out + 0xC) == 0 && out[0x29C] == 0, "cost place 0: unchanged");
    /* numbers */
    t_zone_last = 0;
    CHECK(resolve_hook(ctx, 131, NULL, NULL) == 4 && t_zone_last == 0x2A, "number 131: Toys in your order zone");
    CHECK(resolve_hook(ctx, 132, NULL, NULL) == 20000, "number 132: 10000 per discarded card");
    CHECK(resolve_hook(ctx, 7, NULL, NULL) == 7, "other numbers pass through");
    /* zones */
    {
        uint8_t zsel[0x30] = {0};
        *(int16_t *)(zsel + 2) = 0xF0; t_zone_last = 0; t_zh_orig_calls = 0;
        zonehigh_hook(0, NULL, NULL, zsel, NULL);
        CHECK(t_zone_last == 0x14 && t_zh_orig_calls == 0, "zone 0xF0 = undercover gauge");
        *(int16_t *)zsel = 0xF1; *(int16_t *)(zsel + 2) = 2;
        *(uint32_t *)vc = 2; t_vc_rec = vc;
        zonehigh_hook(0, NULL, NULL, zsel, NULL);
        CHECK(t_zh_orig_calls == 0, "zone 0xF1: vanguard without a clan icon -> no zones");
        *(uint32_t *)vc = 1;
        zonehigh_hook(0, NULL, NULL, zsel, NULL);
        CHECK(t_zh_orig_calls == 1, "zone 0xF1: vanguard with a clan icon -> zones as usual");
    }
    g_test_game = NULL;
    hist_append_orig = ha0; hist_write = hw0; per_card_history = pc0; rec_match = rm0; fighter_of = fo0; vanguard_of = vo0;
    hist_query = hq0; place_orig = pl0; costsetup_orig = cs0; cq_init = ci0; cq_zone = cz0; cq_count = cc0; cq_name = cn0;
    card_name_of = nm0; resolve_orig = rs0; zonehigh_orig = zh0; clan_of = cl0;
    CHECK(hist_append_orig && place_orig && costsetup_orig && zonehigh_orig, "v2 history/place/cost/zone hooks installed");
}

/* D-Legion with stubs: a fake leader, mate and other card with status lists and links. */
static int t_eff_action_seen;
static void *t_eff_orig_dl(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)tg; (void)ad; t_eff_action_seen = *(int16_t *)(eff + 0x68); return (void *)0x55; }
static int32_t t_status_value(uint8_t *e) { (void)e; return 1234; }
static int32_t t_power(void *card) { (void)card; return 11000; }
static void *t_attacker_card;
static void *t_attacker(void *battle, uint8_t check) { (void)battle; (void)check; return t_attacker_card; }
static uint8_t t_is_rg(uint8_t *rec) { (void)rec; return 0; }
static uint16_t t_owner0(void *card) { (void)card; return 0; }
static uint64_t t_layout(uint8_t *f, uint16_t side, int16_t pos, int32_t index, float *out, uint8_t *flag)
{ (void)f; (void)side; (void)pos; (void)flag; out[0] = index == 1 ? -0.67f : 0.0f; return 0; }

/* v9 stubs: query zone check, fire_event, vanguard placed events */
static int t_zm_zone, t_zm_sub, t_fires9, t_placed_calls, t_placed_ride, t_mate_grade = 3, t_mate_kw;
static void *t_fire9_last, *t_placed_card;
static uint8_t t_zonematch(void *q, uint8_t *card, int32_t zone, int32_t sub)
{ (void)q; (void)card; t_zm_zone = zone; t_zm_sub = sub; return 1; }
static uint64_t t_fire9(uint16_t p, uint16_t ev, uint8_t *card) { (void)p; (void)ev; t_fires9++; t_fire9_last = LIVE(card); return 0; }
static void *t_rec_init9(uint8_t *dst, void *live) { memset(dst, 0, REC_SIZE); LIVE(dst) = live; return dst; }
static int32_t t_grade(void *card) { (void)card; return t_mate_grade; }
static int32_t t_grade_value(int16_t g) { return g; }
static uint8_t t_keyword(void *card, uint16_t kw) { (void)card; return kw == 0x14 && t_mate_kw; }
static void t_placed(uint16_t p, void *card, uint8_t *rec, uint8_t ride)
{ (void)p; (void)rec; t_placed_calls++; t_placed_card = card; t_placed_ride = ride; }

static int t_zone_calls, t_zone_owner, t_zone_zone;
static void *t_anim_mgr(void) { return (void *)0x77; }
static void t_zone_views(void *mgr, uint16_t owner, uint16_t zone)
{
    if (mgr == (void *)0x77) { t_zone_calls++; t_zone_owner = owner; t_zone_zone = zone; }
}

/* v9.3: cost parts with different cards, with fake acts / think / ability */
static int t_vf30_calls;
static uint8_t *t_think;
static void *t_think_of(void *act) { (void)act; return t_think; }
static uint8_t t_vf30(void *ab, void *req, int32_t step, void *opts)
{ (void)ab; (void)req; (void)step; t_vf30_calls += ((uint64_t *)opts)[2] == 1; return 1; }
static uint64_t t_costpay_orig(uint8_t *act) { (void)act; return 9; }

static uint8_t t_known(void *data, uint32_t id) { (void)data; return id != 0; }
static uint8_t *t_info(void *data, uint32_t id)
{
    static uint8_t row[0x40], info[0x18];
    (void)data;
    row[0x3F] = id == 8808 || id == 6710;          /* Daikaiser and Daiyusha have the icon */
    *(uint8_t **)(info + 0x10) = row;
    return info;
}

/* v10.3: D-Legion units lose their persona ride icon for the live-card callers */
static void self_test_persona(uint8_t *leader, uint8_t *mate, uint8_t *other)
{
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    uint32_t saved_l = *(uint32_t *)(leader + 0x18), saved_m = *(uint32_t *)(mate + 0x18), saved_o = *(uint32_t *)(other + 0x18);
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220);
    static uint8_t fake_data[8];
    card_known = t_known; card_info = t_info;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;
    *(uint32_t *)(leader + 0x18) = 8808; *(uint32_t *)(mate + 0x18) = 6710; *(uint32_t *)(other + 0x18) = 8808;
    CHECK(persona_icon_of((uint32_t *)(leader + 0x18), 1) == 0 && persona_icon_of((uint32_t *)(mate + 0x18), 1) == 0,
          "v10.3: in D-Legion, leader and mate have no persona ride icon (condition 327, persona ride, query filter)");
    CHECK(persona_icon_of((uint32_t *)(other + 0x18), 1) == 1, "v10.3: another Daikaiser keeps its icon");
    CHECK(persona_icon_of((uint32_t *)(leader + 0x18), 0) == 1, "v10.3: other callers (deck builder, text) see the printed icon");
    *(uint32_t *)(other + 0x18) = 0;
    CHECK(persona_icon_of((uint32_t *)(other + 0x18), 1) == 0, "v10.3: unknown card id: no icon");
    *(uint32_t *)(leader + 0x18) = saved_l; *(uint32_t *)(mate + 0x18) = saved_m; *(uint32_t *)(other + 0x18) = saved_o;
    *(uint8_t **)RVA(0x140bfd220) = data0;
    card_known = k0; card_info = i0;
    CHECK(persona_replaced && RVA(0x1402775c0)[0] == 0xFF, "v10.3: persona ride icon check replaced");
}

/* v10.6.9: the mate's abilities stay its own, the pair stands / rests together */
static uint8_t t_gate(uint8_t *rec) { return !(REC_FLAGS(rec) & ATTACHED_FLAG); }
static void self_test_v1069(uint8_t *leader, uint8_t *mate, uint8_t *other)
{
    static uint8_t act[0x200], recs[3 * STATUS_SIZE], rec[REC_SIZE];
    RecGateFn g0 = trig_gate_orig; FireRetFn f0 = fire_orig; RecInitFn r0 = rec_init;
    void *pend0 = g_dl_pending; int32_t turn0 = g_dl_pending_turn;
    uint32_t lf = FC_FLAGS(leader), mf = FC_FLAGS(mate), of = FC_FLAGS(other);
    /* the attach's status 142 records of the mate are dropped, everything else kept */
    g_dl_pending = mate; g_dl_pending_turn = turn_no();
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs);
    *(void **)recs = mate;                       *(int32_t *)(recs + 0x1C) = 141;
    *(void **)(recs + STATUS_SIZE) = mate;       *(int32_t *)(recs + STATUS_SIZE + 0x1C) = 142;
    *(void **)(recs + 2 * STATUS_SIZE) = other;  *(int32_t *)(recs + 2 * STATUS_SIZE + 0x1C) = 142;
    *(int32_t *)(act + 0x1B4) = 3; *(uint8_t **)(act + 0x1C0) = recs;
    CHECK(dl_drop_mate_grants(act) == 1 && *(int32_t *)(act + 0x1B4) == 2 && *(int32_t *)(recs + 0x1C) == 141 &&
          *(void **)(recs + STATUS_SIZE) == other && *(int32_t *)(recs + STATUS_SIZE + 0x1C) == 142,
          "v10.6.9: the mate's granted abilities (status 142) are not given to the leader; other records kept");
    CHECK(dl_drop_mate_grants(act) == 0 && *(int32_t *)(act + 0x1B4) == 2, "v10.6.9: grants: nothing more to drop");
    g_dl_pending = NULL;
    *(int32_t *)(act + 0x1B4) = 3; memcpy(recs + STATUS_SIZE, recs, STATUS_SIZE);
    *(void **)(recs + STATUS_SIZE) = mate; *(int32_t *)(recs + STATUS_SIZE + 0x1C) = 142;
    CHECK(dl_drop_mate_grants(act) == 0 && *(int32_t *)(act + 0x1B4) == 3, "v10.6.9: grants: no D-Legion pending, nothing dropped");
    g_dl_pending = pend0; g_dl_pending_turn = turn0;
    /* the mate's own AUTOs may trigger although it is attached */
    trig_gate_orig = t_gate;
    memset(rec, 0, sizeof rec);
    LIVE(rec) = mate; REC_FLAGS(rec) = ATTACHED_FLAG;
    CHECK(trig_gate_hook(rec) == 1 && REC_FLAGS(rec) == ATTACHED_FLAG, "v10.6.9: the D-Legion mate's AUTO abilities can trigger (record untouched)");
    LIVE(rec) = other; FC_FLAGS(other) = ATTACHED_FLAG;
    CHECK(trig_gate_hook(rec) == 0, "v10.6.9: other attached units still cannot");
    FC_FLAGS(other) = of;
    trig_gate_orig = g0;
    /* stand / rest together */
    FC_FLAGS(leader) |= 1; FC_FLAGS(mate) |= 1;
    card_rest_hook(leader);
    CHECK(!(FC_FLAGS(leader) & 1) && !(FC_FLAGS(mate) & 1), "v10.6.9: resting the leader rests the mate (CR 6.4.4)");
    card_stand_hook(mate);
    CHECK((FC_FLAGS(leader) & 1) && (FC_FLAGS(mate) & 1), "v10.6.9: standing the mate stands the leader (Daiyusha's STAND this unit)");
    FC_FLAGS(other) &= ~1u;
    card_stand_hook(other);
    CHECK((FC_FLAGS(other) & 1) && (FC_FLAGS(leader) & 1), "v10.6.9: other cards stand alone");
    FC_FLAGS(leader) = lf; FC_FLAGS(mate) = mf; FC_FLAGS(other) = of;
    /* attacker events: the call sites, and a dominated leader */
    CHECK(dl_attacker_fire(0x1400cdc6d) && dl_attacker_fire(0x1400d02d9) && !dl_attacker_fire(0x1400cdc6c) &&
          !dl_attacker_fire(0x1400cdc8f), "v10.6.9: 'this unit attacks' / end-of-battle call sites only");
    fire_orig = t_fire9; rec_init = t_rec_init9;
    {
        uint8_t lrec[REC_SIZE];
        memset(lrec, 0, sizeof lrec); LIVE(lrec) = leader;
        t_fires9 = 0; dl_fire_for_mate(0, 3, lrec);
        CHECK(t_fires9 == 1 && t_fire9_last == mate, "v10.6.9: 'when this unit attacks' fires for the mate too");
        FC_FLAGS(leader) |= FC_DOMINATED;
        t_fires9 = 0; dl_fire_for_mate(0, 3, lrec);
        CHECK(t_fires9 == 0, "v10.6.9: a dominated leader attacks alone (the mate's abilities stay with its owner)");
        FC_FLAGS(leader) = lf;
    }
    fire_orig = f0; rec_init = r0;
    CHECK(append_act_orig && trig_gate_orig && stand_replaced && rest_replaced && RVA(0x1401197f0)[0] == 0xFF &&
          RVA(0x140119780)[0] == 0xFF, "v10.6.9 hooks installed");
}

/* v10.6.36: the attack declaration's other "this unit attacks ..." events for the mate */
static int t_gate_ok;
static uint8_t t_gate36(void *card) { (void)card; return (uint8_t)t_gate_ok; }
static void self_test_v10636(uint8_t *leader, uint8_t *mate, uint8_t *other)
{
    FireRetFn f0 = fire_orig; RecInitFn r0 = rec_init; CardPredFn g0 = dl_gate[DLG_35];
    uint32_t lf = FC_FLAGS(leader);
    uint8_t lrec[REC_SIZE];
    CHECK(dl_site_mate(0x1400ce069, 149, leader) == mate, "v10.6.36: 149 'attacks while not boosted' goes to the mate (Daikaiser with Bravern)");
    CHECK(dl_site_mate(0x1400ce048, 118, leader) == mate && dl_site_mate(0x1400ce401, 370, leader) == mate &&
          dl_site_mate(0x1400ce2ed, 12, leader) == mate && dl_site_mate(0x1400ce1d2, 93, leader) == mate &&
          dl_site_mate(0x1400ce1f4, 165, leader) == mate && dl_site_mate(0x1400ce326, 65, leader) == mate,
          "v10.6.36: 118 / 370 / 12 / 93 / 165 / 65 go to the mate");
    CHECK(dl_site_mate(0x1400ce069, 118, leader) == NULL && dl_site_mate(0x1400ce06a, 149, leader) == NULL &&
          dl_site_mate(0x1400cdc6d, 3, leader) == NULL, "v10.6.36: only the listed call site + event pairs (3 stays v10.6.9's)");
    CHECK(dl_site_mate(0x1400ce069, 149, other) == NULL && dl_site_mate(0x1400ce069, 149, NULL) == NULL,
          "v10.6.36: no mate, nothing");
    FC_FLAGS(leader) |= FC_DOMINATED;
    CHECK(dl_site_mate(0x1400ce069, 149, leader) == NULL, "v10.6.36: a dominated leader attacks alone");
    FC_FLAGS(leader) = lf;
    dl_gate[DLG_35] = t_gate36;
    t_gate_ok = 0;
    CHECK(dl_site_mate(0x1400ce08f, 278, leader) == NULL, "v10.6.36: 278 needs the {i:35} state on the mate");
    t_gate_ok = 1;
    CHECK(dl_site_mate(0x1400ce08f, 278, leader) == mate, "v10.6.36: 278 with the state on the mate");
    dl_gate[DLG_35] = g0;
    fire_orig = t_fire9; rec_init = t_rec_init9;
    memset(lrec, 0, sizeof lrec); LIVE(lrec) = leader;
    t_fires9 = 0; dl_site_fire(0x1400ce2ed, 0, 12, lrec);
    CHECK(t_fires9 == 1 && t_fire9_last == mate, "v10.6.36: 12 'attacks a vanguard' fired again with the mate");
    t_fires9 = 0; LIVE(lrec) = other; dl_site_fire(0x1400ce2ed, 0, 12, lrec);
    CHECK(t_fires9 == 0, "v10.6.36: not for a unit without a mate");
    fire_orig = f0; rec_init = r0;
    CHECK(fire_src_orig && fire_list_orig && dl_gate[DLG_23] && dl_gate[DLG_29] && dl_gate[DLG_35] && dl_gate[DLG_40],
          "v10.6.36 hooks installed (fire event with source / with list)");
}

static void self_test_v93(uint8_t *leader, uint8_t *mate)
{
    static uint8_t act[0xE00], ab[0x1000], think[0x400], l0[0x20], l1[0x20];
    static void *vt[40], *c0[2], *c1[2], *lists[2];
    ActFn cp0 = costpay_orig; ZoneMatchFn zm0 = zonematch_orig; ThinkOfFn th0 = think_of;
    uint8_t *vt0 = g_table_ability_vtbl;
    /* a front trigger (zone 1 "units") still powers the mate: it is one of your front-row units */
    zonematch_orig = t_zonematch; t_zm_zone = 0;
    CHECK(zonematch_hook(act, mate, 1, -1) == 1 && t_zm_zone == 1, "v9.4: zone 1 (units, front trigger) checks the mate as the game does");
    zonematch_orig = zm0;
    /* cost parts: step 0 has 2 cost entries, the second marked 62 */
    memset(act, 0, sizeof act); memset(ab, 0, sizeof ab); memset(think, 0, sizeof think);
    vt[30] = (void *)t_vf30; *(void ***)ab = vt; g_table_ability_vtbl = (uint8_t *)vt;
    *(int32_t *)(ab + 0x124) = 1; *(int32_t *)(ab + 0x128 + 0xF4) = 2;
    *(int32_t *)(ab + 0x220 + 0x74 + 0x68) = COST_DISTINCT_PLACE;
    *(uint8_t **)(act + 0x210) = ab; *(int32_t *)(act + 0x110) = 1;
    think_of = t_think_of; t_think = think; costpay_orig = t_costpay_orig;
    *(int32_t *)(think + 0x128 + 0x10) = 0x12; *(int32_t *)(think + 0x128 + 0x28) = 2;
    lists[0] = l0; lists[1] = l1; *(void ***)(think + 0x128 + 0x20) = lists;
    c0[0] = leader; c0[1] = mate; c1[0] = mate; c1[1] = leader;
    *(int32_t *)(l0 + 0xC) = 2; *(void ***)(l0 + 0x18) = c0; *(int32_t *)(l1 + 0xC) = 2; *(void ***)(l1 + 0x18) = c1;
    think[0x274] = 1; t_vf30_calls = 0;
    CHECK(costpay_hook(act) == 9 && t_vf30_calls == 0 && !act[0x11C], "v9.3: cost: nothing while the player is choosing");
    think[0x274] = 0;
    CHECK(costpay_hook(act) == 9 && t_vf30_calls == 1 && act[0x11C] == 1 && *(int32_t *)(act + 0x114) == 1,
          "v9.3: cost: the same card in two parts -> requests rebuilt, choose again (state 1)");
    {                                           /* v10.6.40: the same answer every time -> paid as chosen after 3 */
        int k;
        for (k = 0; k < 4; k++) { act[0x11C] = 0; *(int32_t *)(act + 0x114) = 0; costpay_hook(act); }
        CHECK(t_vf30_calls == COST_DISTINCT_TRIES && !act[0x11C],
              "v10.6.40: cost: a repeated card is asked again at most 3 times, then paid as chosen (no endless loop)");
        g_cd_act = NULL; g_cd_tries = 0; t_vf30_calls = 1;
    }
    act[0x11C] = 0; *(int32_t *)(act + 0x114) = 0; c1[0] = (void *)0x1234; c1[1] = NULL;
    *(int32_t *)(l1 + 0xC) = 1;
    CHECK(costpay_hook(act) == 9 && t_vf30_calls == 1 && !act[0x11C], "v9.3: cost: different cards are paid as chosen");
    c1[0] = mate;
    *(int32_t *)(ab + 0x220 + 0x74 + 0x68) = 0;
    CHECK(costpay_hook(act) == 9 && t_vf30_calls == 1 && !act[0x11C], "v9.3: cost: unmarked abilities unchanged");
    *(int32_t *)(ab + 0x220 + 0x74 + 0x68) = COST_DISTINCT_PLACE; *(void ***)ab = NULL;
    CHECK(costpay_hook(act) == 9 && t_vf30_calls == 1, "v9.3: cost: only table abilities");
    think_of = th0; costpay_orig = cp0; g_table_ability_vtbl = vt0;
    CHECK(costpay_orig && RVA(0x140329430)[0] != 0xFF, "v9.3 cost hook installed, front trigger left alone");
}

/* v10.2: the Heartblaze Stride cost layout follows whether a Heartblaze can pay it */
static int t_hb_ok, t_hb_seen_count;
static int t_hb_payable(uint16_t player) { (void)player; return t_hb_ok; }
static uint8_t t_costs_payable(uint8_t *ab, uint8_t *cctx, int32_t step, void *opts)
{ (void)cctx; (void)opts; t_hb_seen_count = CE_COUNT(ab, step); return 7; }

static void self_test_heartblaze(void)
{
    static uint8_t ab[0x1000], orig[3 * CE_SIZE], cctx[0x10];
    static void *vt[40];
    CostsPayableFn cp0 = costs_payable_orig;
    int (*hp0)(uint16_t) = hb_payable_fn;
    uint8_t *vt0 = g_table_ability_vtbl;
    uint8_t *e0 = CE(ab, 0, 0), *e1 = CE(ab, 0, 1), *e2 = CE(ab, 0, 2);
    int i;
    memset(ab, 0, sizeof ab);
    *(void ***)ab = vt; g_table_ability_vtbl = (uint8_t *)vt;
    *(int32_t *)(ab + 0x124) = 1; CE_COUNT(ab, 0) = 3;
    for (i = 0; i < 3; i++) { *(uint32_t *)CE(ab, 0, i) = 312; *(int32_t *)(CE(ab, 0, i) + 0x0C) = i; }
    *(uint32_t *)(e0 + 0x6C) = 0x10012;                                               /* marker */
    *(int32_t *)(e1 + 0x38) = 18; *(uint32_t *)(e1 + 0x40) = 0x40001; *(uint32_t *)(e1 + 0x6C) = 0x3001B;  /* discard */
    *(int32_t *)(e2 + 0x38) = 18; *(int32_t *)(e2 + 0x3C) = 1; *(uint32_t *)(e2 + 0x40) = 0x3300F1;
    *(int32_t *)(e2 + 0x44) = 1; *(int32_t *)(e2 + 0x48) = 1; *(int32_t *)(e2 + 0x4C) = HB_CARD; *(uint32_t *)(e2 + 0x6C) = 0x10021;
    memcpy(orig, e0, sizeof orig);
    costs_payable_orig = t_costs_payable; hb_payable_fn = t_hb_payable;
    CHECK(hb_layout(ab, 0) == 1, "v10.2 Heartblaze: the patched Stride cost is recognised");
    t_hb_ok = 0;
    CHECK(costs_payable_hook(ab, cctx, 0, NULL) == 7 && t_hb_seen_count == 1 && hb_layout(ab, 0) == 2 &&
          *(uint32_t *)(e0 + 0x6C) == 0x3001B && *(int32_t *)(e0 + 0x38) == 0 && *(int32_t *)(e0 + 0x0C) == 0 &&
          *(uint32_t *)(e1 + 0x6C) == 0x10012 && *(int32_t *)(e1 + 0x0C) == 1 && hb_alt_entry(e2),
          "v10.2 Heartblaze: no Heartblaze to remove -> the plain discard only (no cost choice)");
    CHECK(costs_payable_hook(ab, cctx, 0, NULL) == 7 && hb_layout(ab, 0) == 2, "v10.2 Heartblaze: plain stays plain");
    t_hb_ok = 1;
    CHECK(costs_payable_hook(ab, cctx, 0, NULL) == 7 && t_hb_seen_count == 3 && memcmp(e0, orig, sizeof orig) == 0,
          "v10.2 Heartblaze: a Heartblaze in hand/drop -> the choice layout, byte for byte as installed");
    t_hb_ok = 0;
    CHECK(costs_payable_hook(ab, NULL, 0, NULL) == 7 && memcmp(e0, orig, sizeof orig) == 0, "v10.2 Heartblaze: no cost context, untouched");
    *(int32_t *)(e2 + 0x4C) = HB_CARD + 1;
    CHECK(costs_payable_hook(ab, cctx, 0, NULL) == 7 && hb_layout(ab, 0) == 0 && CE_COUNT(ab, 0) == 3,
          "v10.2 Heartblaze: other alternative costs untouched");
    *(int32_t *)(e2 + 0x4C) = HB_CARD; *(void ***)ab = NULL;
    CHECK(costs_payable_hook(ab, cctx, 0, NULL) == 7 && CE_COUNT(ab, 0) == 3, "v10.2 Heartblaze: only table abilities");
    costs_payable_orig = cp0; hb_payable_fn = hp0; g_table_ability_vtbl = vt0;
    CHECK(costs_payable_orig != NULL, "v10.2 Heartblaze: ability costs payable (0x1400ac100) hooked");
}

static void self_test_dlegion(void)
{
    static uint8_t g[0x4000], leader[0x100], mate[0x100], other[0x100], st[3 * STATUS_SIZE], eff[0x90];
    static uint8_t targets[0x20], ctx[REC_SIZE], rec[REC_SIZE], act[0xE00], fighter[0x500];
    static uint8_t *tl[1], *links[1], *vc[2];
    float out[9];
    EffFn e0 = eff_orig; StatusValueFn sv0 = status_value_orig; PowerFn p0 = card_power; RecTestFn rg0 = is_rearguard_orig;
    OwnerFn ow0 = card_owner; ActFn ua0 = unattach_orig; LayoutFn lo0 = layout_orig;
    VgPlacedFn vp0 = vanguard_placed_events; RecInitFn ri0 = rec_init;
    Regs regs;
    AttackerFn ba0 = battle_attacker;
    FireFn fe0 = fire_event;
    battle_attacker = t_attacker;
    fire_event = t_fire;                 /* v10.6.73: dl_mate_placed fires event 483 (legion.c) */
    eff_orig = t_eff_orig_dl; status_value_orig = t_status_value; card_power = t_power; is_rearguard_orig = t_is_rg;
    card_owner = t_owner0; unattach_orig = t_act_orig; layout_orig = t_layout;
    vanguard_placed_events = t_placed; rec_init = t_rec_init9; t_placed_calls = 0;
    g_test_game = g; TURN_NO(g) = 3;
    memset(g_dl_used, 0, sizeof g_dl_used); memset(g_dl_mate, 0, sizeof g_dl_mate);
    g_dl_act = g_dl_pending = g_cur_attach = NULL;

    /* 442: once per leader while on VC */
    LIVE(ctx) = leader; OWNER(ctx) = 0; FC_VERSION(leader) = 7;
    CHECK(dl_condition(ctx, 1007) == 1, "1007: leader has not used D-Legion");
    tl[0] = leader; *(int32_t *)(targets + 0xC) = 1; *(uint8_t ***)(targets + 0x18) = tl;
    *(int16_t *)(eff + 0x68) = 442;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL, "action 442 queues nothing");
    CHECK(dl_condition(ctx, 1007) == 0, "1007: used now");
    FC_VERSION(leader) = 8;
    CHECK(dl_condition(ctx, 1007) == 1, "1007: a new stay on VC can use it again");
    FC_VERSION(leader) = 7;
    /* 441: the game's attach with the chosen card */
    tl[0] = mate; *(int16_t *)(eff + 0x68) = 441; t_eff_action_seen = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == (void *)0x55 && t_eff_action_seen == 263 &&
          *(int16_t *)(eff + 0x68) == 441 && g_dl_pending == mate && g_dl_act == (void *)0x55,
          "action 441 runs the attach (263) and remembers the mate");
    CHECK(g_dl_show == 1, "action 441: the mate will be shown after its move");
    *(int32_t *)(targets + 0xC) = 0; g_dl_pending = NULL;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && g_dl_pending == NULL, "441 with nothing found: no attach");
    *(int32_t *)(targets + 0xC) = 1; eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL);
    /* the attach act lets the mate through its rear-guard filter, nothing else */
    LIVE(rec) = mate; g_cur_attach = g_dl_act;
    CHECK(is_rearguard_hook(rec) == 1, "is rear-guard: the mate passes inside its attach");
    LIVE(rec) = other;
    CHECK(is_rearguard_hook(rec) == 0, "is rear-guard: other cards unchanged");
    g_cur_attach = NULL; LIVE(rec) = mate;
    CHECK(is_rearguard_hook(rec) == 0, "is rear-guard: outside the attach unchanged");
    /* statuses appended for the mate get marked */
    memset(st, 0, sizeof st);
    *(void **)st = mate;                       *(int32_t *)(st + 0x1C) = 141; *(int32_t *)(st + 0x14) = 5;
    *(void **)(st + STATUS_SIZE) = mate;       *(int32_t *)(st + STATUS_SIZE + 0x1C) = 142; *(int32_t *)(st + STATUS_SIZE + 0x14) = 5;
    *(void **)(st + 2 * STATUS_SIZE) = other;  *(int32_t *)(st + 2 * STATUS_SIZE + 0x1C) = 141; *(int32_t *)(st + 2 * STATUS_SIZE + 0x14) = 5;
    FC_STATUS_N(leader) = 3; FC_STATUS(leader) = st;
    FC_VERSION(mate) = 2;
    CHECK(t_placed_calls == 0 && g_dl_place_due == 1, "mate placed: nothing fired before the mate is marked (attach state 2 only queues it)");
    CARD_ZONE(mate) = 1;
    dl_mark_statuses(leader);
    CHECK(t_placed_calls == 1 && t_placed_card == mate && t_placed_ride == 0 && g_dl_place_due == 0,
          "mate placed: marking the mate's 141 status runs the vanguard placed events once (as a stride, not a ride)");
    dl_mark_statuses(leader);
    CHECK(t_placed_calls == 1, "mate placed: only once per D-Legion");
    CARD_ZONE(mate) = 0;
    CHECK(*(int32_t *)(st + 0x14) == DL_END && *(int32_t *)(st + STATUS_SIZE + 0x14) == DL_END &&
          *(int32_t *)(st + 2 * STATUS_SIZE + 0x14) == 5, "mate's 141/142 statuses marked, others untouched");
    CHECK(g_dl_mate[0].mate == mate && g_dl_mate[0].mate_ver == 2, "mate recorded");
    /* conditions, numbers, power */
    FC_FLAGS(mate) = ATTACHED_FLAG; links[0] = leader; FC_LINKS_N(mate) = 1; FC_LINKS(mate) = links;
    CHECK(dl_condition(ctx, 1006) == 1, "1006: leader is in D-Legion");
    CHECK(dl_mate_power(ctx) == 11000, "number 133 = the mate's power");
    t_attacker_card = NULL;
    CHECK(status_value_hook(st) == 0 && status_value_hook(st + 2 * STATUS_SIZE) == 1234,
          "status 141: D-Legion mate adds nothing outside the leader's attack, other attached units as usual");
    t_attacker_card = leader;
    CHECK(status_value_hook(st) == 11000, "v10.6.11: while the leader attacks, the legion power adds the mate's power (a rule, no ability)");
    t_attacker_card = other;
    CHECK(status_value_hook(st) == 0, "v10.6.11: another unit attacking: nothing added");
    t_attacker_card = NULL;
    {
        uint32_t lf = FC_FLAGS(leader), mf = FC_FLAGS(mate);
        card_flag_hook(leader, FC_DOMINATED, 1);
        CHECK((FC_FLAGS(mate) & FC_DOMINATED) && (FC_FLAGS(leader) & FC_DOMINATED), "v10.6.11: dominating the leader dominates the mate (CR 7.39.1.4)");
        card_flag_hook(mate, FC_DOMINATED, 0);
        CHECK(!(FC_FLAGS(mate) & FC_DOMINATED) && !(FC_FLAGS(leader) & FC_DOMINATED), "v10.6.11: and it ends for both");
        card_flag_hook(leader, 0x4000, 1);
        CHECK((FC_FLAGS(leader) & 0x4000) && !(FC_FLAGS(mate) & 0x4000), "v10.6.11: other flags are not copied");
        FC_FLAGS(leader) = lf; FC_FLAGS(mate) = mf;
        CHECK(resolve_hook(ctx, 133, NULL, NULL) == 0, "v10.6.11: number 133 (old CONT row) adds 0");
    }
    CHECK(dl_is_mate(mate) == 1 && dl_is_mate(other) == 0, "dl_is_mate");
    /* the mate's view is refreshed once, when its attach act reaches state 2 */
    {
        ActFn au0 = attach_update_orig; AnimMgrFn am0 = anim_mgr; ZoneViewsFn zv0 = zone_views_refresh;
        void *saved_act = g_dl_act;
        attach_update_orig = t_act_orig; anim_mgr = t_anim_mgr; zone_views_refresh = t_zone_views;
        t_placed_calls = 0;
        memset(act, 0, sizeof act); g_dl_act = act; g_dl_show = 1; t_zone_calls = 0;
        *(int32_t *)(act + 0x110) = 1;
        attach_update_hook(act);
        CHECK(t_zone_calls == 0, "show mate: not while its move runs (attach state 1)");
        *(int32_t *)(act + 0x110) = 2;
        attach_update_hook(act);
        CHECK(t_zone_calls == 1 && t_zone_owner == 0 && t_zone_zone == 1 && g_dl_show == 0,
              "show mate: the VC views are refreshed at attach state 2");
        attach_update_hook(act);
        CHECK(t_zone_calls == 1 && t_placed_calls == 0, "show mate: only once, no placed events from the attach act");
        attach_update_orig = au0; anim_mgr = am0; zone_views_refresh = zv0; g_dl_act = saved_act;
    }
    /* end phase: the mate is not unattached */
    memset(&regs, 0, sizeof regs); *(void **)(rec + 0xD0) = mate; regs.rax = (uint64_t)rec;
    endphase_unattach_cb(&regs);
    CHECK(regs.resume == (uint64_t)RVA(0x1400da4b7), "end phase skips the mate");
    *(void **)(rec + 0xD0) = other; regs.resume = 0;
    endphase_unattach_cb(&regs);
    CHECK(regs.resume == 0, "end phase still unattaches other units");
    /* the layout centres a D-Legion pair */
    *(int32_t *)(fighter + 0x4A4) = 2; vc[0] = leader; vc[1] = mate; *(uint8_t ***)(fighter + 0x4B0) = vc;
    layout_hook(fighter, 0, 1, 0, out, NULL);
    CHECK(out[0] > 0.33f && out[0] < 0.34f, "layout: leader shifted right");
    layout_hook(fighter, 0, 1, 1, out, NULL);
    CHECK(out[0] < -0.33f && out[0] > -0.34f, "layout: mate at -0.335");
    layout_hook(fighter, 1, 1, 0, out, NULL);
    CHECK(out[0] < -0.33f, "layout: mirrored for the far side");
    vc[1] = other; FC_FLAGS(other) = ATTACHED_FLAG;
    layout_hook(fighter, 0, 1, 0, out, NULL);
    CHECK(out[0] == 0.0f, "layout: normal attach unchanged");
    FC_FLAGS(other) = 0;
    /* v9: the mate counts as a vanguard */
    CHECK(dl_active_mate(mate) == 1 && dl_active_mate(leader) == 0 && dl_active_mate(other) == 0,
          "v9: the attached mate is an active mate, leader and other cards are not");
    CHECK(dl_mate_of(leader) == mate && dl_mate_of(other) == NULL, "v9: leader -> its mate");
    CARD_ZONE(mate) = 1; FC_FLAGS(other) = ATTACHED_FLAG; CARD_ZONE(other) = 1;
    CHECK(card_on_vc(mate) == 1 && card_on_vc(other) == 0, "v9: filter 100 value 2: the mate is one of your vanguards, a plain attached unit is not");
    FC_FLAGS(other) = 0; CARD_ZONE(other) = 0; CARD_ZONE(mate) = 0;
    {
        uint8_t q[0x40];
        ZoneMatchFn zm0 = zonematch_orig;
        memset(q, 0, sizeof q);
        *(int32_t *)(q + 4) = 3;
        *(int32_t *)(q + 8) = 2;  *(int32_t *)(q + 0xC) = -1;
        *(int32_t *)(q + 0x10) = 3; *(int32_t *)(q + 0x14) = -1;
        *(int32_t *)(q + 0x18) = 2; *(int32_t *)(q + 0x1C) = 5;
        dl_mark_vc_zones(q);
        CHECK(*(int32_t *)(q + 0xC) == DL_ZONE_MARK && *(int32_t *)(q + 0x14) == -1 && *(int32_t *)(q + 0x1C) == 5,
              "v9: ability queries tag their VC zone entries only");
        zonematch_orig = t_zonematch;
        zonematch_hook(q, mate, 2, DL_ZONE_MARK);
        CHECK(t_zm_zone == 1 && t_zm_sub == -1, "v9: tagged VC zone: the mate is checked as a unit (attached units pass)");
        zonematch_hook(q, other, 2, DL_ZONE_MARK);
        CHECK(t_zm_zone == 2 && t_zm_sub == -1, "v9: tagged VC zone: other cards get the game's VC check");
        zonematch_hook(q, mate, 2, -1);
        CHECK(t_zm_zone == 2 && t_zm_sub == -1, "v9: untagged (battle, CPU) VC queries unchanged");
        zonematch_hook(q, mate, 6, 5);
        CHECK(t_zm_zone == 6 && t_zm_sub == 5, "v9: other zones unchanged");
        {
            CQCount cc0 = cq_count;
            cq_count = t_cq_count;
            *(int32_t *)(q + 0xC) = -1;
            CHECK(any_match_hook(q) == 1 && *(int32_t *)(q + 0xC) == DL_ZONE_MARK && *(int32_t *)(q + 0x1C) == 5,
                  "v9.2: hard-coded 'you have a ...' checks tag their VC zone and count as before");
            cq_count = cc0;
        }
        zonematch_orig = zm0;
    }
    {
        FireRetFn f0 = fire_orig; RecInitFn r0 = rec_init; CardGradeFn cg0 = card_grade; GradeValueFn gv0 = grade_value;
        HasKeywordFn hk0 = has_keyword;
        uint8_t lrec[REC_SIZE];
        fire_orig = t_fire9; rec_init = t_rec_init9; card_grade = t_grade; grade_value = t_grade_value; has_keyword = t_keyword;
        memset(lrec, 0, sizeof lrec); LIVE(lrec) = leader;
        t_fires9 = 0; fire_hook(0, 25, lrec);
        CHECK(t_fires9 == 2 && t_fire9_last == mate, "v9: 'your vanguard attacks' (25) fires again for the mate");
        t_fires9 = 0; fire_hook(0, 3, lrec);
        CHECK(t_fires9 == 1, "v9: 'this unit attacks' (3) only once");
        t_fires9 = 0; t_mate_grade = 2; fire_hook(0, 50, lrec);
        CHECK(t_fires9 == 1, "v9: 50 (grade 3 or greater vanguard attacks) not for a grade 2 mate");
        t_fires9 = 0; t_mate_grade = 3; fire_hook(0, 50, lrec);
        CHECK(t_fires9 == 2, "v9: 50 for a grade 3 mate");
        t_fires9 = 0; t_mate_kw = 0; fire_hook(0, 452, lrec);
        CHECK(t_fires9 == 1, "v9: 452 needs keyword 0x14 on the mate");
        t_fires9 = 0; fire_hook(0, 268, lrec);
        CHECK(t_fires9 == 1, "v10.6.196: 268 from another call site only once");
        CHECK(dl_site_mate(0x1400d175d, 24, leader) == mate && dl_site_mate(0x1400d175d, 307, leader) == NULL &&
              dl_attacker_fire(0x1400d1655) && !dl_attacker_fire(0x1400d16d7),
              "v10.6.196: 24 / 268 'this unit's attack hits' go to the mate, 307 / 40 do not");
        CHECK(dl_site_mate(0x1400d14d1, 14, leader) == mate && dl_site_mate(0x1400d1516, 209, leader) == mate &&
              dl_site_mate(0x1400d14d1, 209, leader) == NULL && DL_ATK_DECL(0x1400d1516) && DL_ATK_DECL(0x1400d14d1) &&
              !DL_ATK_DECL(0x1400d19dd), "v10.6.197: 14 / 209 'this unit's attack hits a vanguard' go to the mate");
        t_fires9 = 0; LIVE(lrec) = other; fire_hook(0, 150, lrec);
        CHECK(t_fires9 == 1, "v9: no mate, no second event");
        fire_orig = f0; rec_init = r0; card_grade = cg0; grade_value = gv0; has_keyword = hk0;
    }
    self_test_v93(leader, mate);
    self_test_persona(leader, mate, other);
    self_test_v1069(leader, mate, other);
    self_test_approxfix_mate(leader, mate, other);   /* v10.6.138 approxfix.c */
    self_test_heartblaze();
    /* v9.5: the unattach act's state 1 gives the mate the soul as destination (no call prompt) */
    {
        uint32_t dest[2] = {0, 0};
        uint8_t *recs = (uint8_t *)calloc(2, REC_SIZE);
        if (recs) {
            memset(act, 0, sizeof act);
            LIVE(recs) = mate; LIVE(recs + REC_SIZE) = other;
            ACT_COUNT(act) = 2; ACT_CARDS(act) = recs; *(uint32_t **)(act + 0x180) = dest;
            memset(&regs, 0, sizeof regs); regs.rbx = (uint64_t)act; regs.rsi = 0;
            unattach_dest_cb(&regs);
            regs.rsi = 1;
            unattach_dest_cb(&regs);
            CHECK(dest[0] == (10u << 16) && dest[1] == 0, "v9.5: unattach: the mate goes to soul without a call prompt, other units as before");
            regs.rsi = 5;
            unattach_dest_cb(&regs);
            CHECK(dest[1] == 0, "v9.5: unattach: index out of range ignored");
            free(recs);
        }
        CHECK(unattach_dest_hooked && RVA(0x1400e3144)[0] == 0xFF, "v9.5: unattach destination hooked");
    }
    /* 2026-11-21: Stride onto Legion: the mate is a heart (0x8000) -> not unattached, the pair record kept */
    {
        DlRecord keep = g_dl_mate[0];
        uint32_t f0 = FC_FLAGS(mate);
        memset(act, 0, sizeof act); *(void **)(act + 0x278) = mate; FC_STATUS_N(leader) = 0;
        FC_FLAGS(mate) |= 0x8000;
        CHECK(dl_is_mate(mate), "Legion stride: the test mate is a D-Legion mate");
        unattach_hook(act);
        CHECK(*(void **)(act + 0x278) == NULL && *(uint16_t *)(act + 0xD42) == 0 && g_dl_mate[0].mate == keep.mate,
              "Legion stride: a heart mate is not unattached (no move, pair record kept)");
        FC_FLAGS(mate) = f0; g_dl_mate[0] = keep;
    }
    /* leader leaves: the unattach sends the mate to soul */
    memset(act, 0, sizeof act); *(void **)(act + 0x278) = mate; FC_STATUS_N(leader) = 0;
    unattach_hook(act);
    CHECK(*(uint16_t *)(act + 0xD42) == 10 && g_dl_mate[0].mate == NULL, "unattach: mate to soul, record cleared");
    memset(act, 0, sizeof act); *(void **)(act + 0x278) = other;
    unattach_hook(act);
    CHECK(*(uint16_t *)(act + 0xD42) == 0, "unattach: other units unchanged");

    g_test_game = NULL; g_dl_act = g_dl_pending = g_cur_attach = NULL; g_dl_show = 0;
    memset(g_dl_used, 0, sizeof g_dl_used); memset(g_dl_mate, 0, sizeof g_dl_mate);
    eff_orig = e0; status_value_orig = sv0; card_power = p0; is_rearguard_orig = rg0; card_owner = ow0;
    unattach_orig = ua0; layout_orig = lo0; vanguard_placed_events = vp0; rec_init = ri0; g_dl_place_due = 0;
    fire_event = fe0;
    battle_attacker = ba0;
    CHECK(flagset_replaced && battle_attacker && RVA(0x1401198c0)[0] == 0xFF, "v10.6.11 hooks installed");
    CHECK(attach_update_orig && is_rearguard_orig && status_value_orig && endphase_hooked && unattach_orig && layout_orig &&
          zonematch_orig && fire_orig && any_match_replaced, "D-Legion hooks installed");
    CHECK(RVA(0x140115a40)[0] != 0xFF, "v9: the both-names site is left alone");
}

static void self_test_draw_fps(void)
{
    CHECK(draw_fps_choice(30, 120.0f) == 30 && draw_fps_choice(60, 120.0f) == 120 && draw_fps_choice(60, 60.0f) == 60 &&
          draw_fps_choice(0, 0.0f) == 60, "draw rate: option 60 -> configured 120, 30 stays 30, default 60");
    {
        uint8_t settings[0x10] = {0};
        Regs regs;
        float saved = g_cfg_draw_fps;
        memset(&regs, 0, sizeof regs);
        regs.r14 = (uint64_t)settings;
        settings[0xF] = 60;
        g_cfg_draw_fps = 144.0f;
        draw_fps_cb(&regs);
        CHECK(regs.rax == 144 && regs.resume == (uint64_t)RVA(0x140083b16), "draw rate: callback passes 144 and skips the 30/60 choice");
        settings[0xF] = 30;
        draw_fps_cb(&regs);
        CHECK(regs.rax == 30, "draw rate: option 30 stays 30");
        g_cfg_draw_fps = saved;
    }
    CHECK(fps_hooked && RVA(0x140083b02)[0] == 0xFF, "draw rate option hooked at 0x140083b02");
}

static uint32_t t_played_key = 0xFFFFFFFFu;
static int t_played_alt = -1;
static int32_t t_play(uint32_t key, int bank) { t_played_key = key + ((uint32_t)bank << 24); t_played_alt = 0; return 7; }
static int32_t t_play_alt(uint32_t key, int bank) { t_played_key = key + ((uint32_t)bank << 24); t_played_alt = 1; return 8; }

static void self_test_fan_chars(void)
{
    typedef float (*S240)(void *, int, int);
    typedef float (*S1)(int);
    typedef float *(*Pair)(float *, int);
    typedef float *(*AfPair)(void *, float *, int, int);
    typedef uint32_t (*Base)(int);
    float v[2];
    char paths[3][0x80];
    PlayFn p1 = play_voice, p2 = play_voice_alt;
    CHECK(fan_hooked, "fan characters: all hooks installed");
    if (!fan_hooked) return;
    __try {
        S240 f240 = (S240)RVA(0x14006b240);
        S1 f4d0 = (S1)RVA(0x14006b4d0), f6f0 = (S1)RVA(0x14006b6f0);
        Pair f360 = (Pair)RVA(0x14006b360), f580 = (Pair)RVA(0x14006b580);
        AfPair faf = (AfPair)RVA(0x14006af10);
        CHECK(f240(NULL, 47, 1) == 0.9f && f240(NULL, 47, 0) == 1.0f && f240(NULL, 29, 1) == 0.9f, "fan: scale 240 (47 -> 0.9, mode 0 -> 1.0)");
        CHECK(f4d0(47) == 0.8f && f4d0(48) == 0.9f && f4d0(29) == 0.9f && f4d0(6) == 0.8f && f4d0(55) == 0.0f, "fan: scale 4d0 (47 -> 0.8, 48 -> 0.9, Taizo 0.9, 55 still 0)");
        CHECK(f6f0(47) == 0.8f && f6f0(53) == 0.85f && f6f0(24) == 0.85f, "fan: scale 6f0 (47 -> 0.8, 53 -> 0.85, 24 -> 0.85)");
        f360(v, 47); CHECK(v[0] == -100.0f && v[1] == -50.0f, "fan: offset 360 for 47");
        f360(v, 29); CHECK(v[0] == -320.0f && v[1] == -150.0f, "fan: offset 360 for Taizo unchanged");
        f580(v, 47); CHECK(v[0] == -310.0f && v[1] == 10.0f, "fan: offset 580 for 47");
        f580(v, 29); CHECK(v[0] == -320.0f && v[1] == -80.0f, "fan: offset 580 for Taizo unchanged");
        faf(NULL, v, 47, 0); CHECK(v[0] == -232.0f && v[1] == -84.0f, "fan: portrait offset set A for 47");
        faf(NULL, v, 47, 1); CHECK(v[0] == 10.0f && v[1] == 26.0f, "fan: portrait offset set B for 47");
        faf(NULL, v, 29, 0); CHECK(v[0] == -215.0f && v[1] == -61.0f, "fan: portrait offset set A for Taizo unchanged");
        CHECK(((Base)RVA(0x14016c050))(47) == 0x10000000u && ((Base)RVA(0x14016c050))(29) == 0x1001524u &&
              ((Base)RVA(0x14016c050))(54) == 0x10000700u && ((Base)RVA(0x14016c050))(55) == 0, "fan: fight voice base 47 / 54 -> bank 16 keys, Taizo unchanged, 55 empty");
        CHECK(((uint32_t *)RVA(0x140bcd2d0))[47] == 0x100000c8u && ((uint32_t *)RVA(0x140bcd2d0))[54] == 0x100007c8u &&
              ((uint32_t *)RVA(0x140bcd2d0))[55] == 0x10001f0u &&
              ((uint32_t *)RVA(0x140bcd2d0))[29] == 0x1000470u, "fan: menu voice table slots 47 / 54 set, 55 and Taizo unchanged");
        play_voice = t_play; play_voice_alt = t_play_alt;
        CHECK(((FightVoiceFn)RVA(0x14016c4b0))(47, 5, 0) == 7 && t_played_key == 0x10000005u && t_played_alt == 0,
              "fan: fight line 5 of 47 plays key 0x10000005");
        CHECK(((FightVoiceFn)RVA(0x14016c4b0))(47, 146, 1) == 8 && t_played_key == 0x10000092u && t_played_alt == 1,
              "fan: fight line 146 (alt player) plays key 0x10000092");
        memset(paths, 0, sizeof paths);
        CHECK(((CharaPathsFn)RVA(0x14006c560))(47, 0, &paths[0][0]) == 1 && strcmp(paths[0], "ui/adv/chf/47/ch_047.gtx") == 0 &&
              strcmp(paths[1], "ui/adv/chf/47/ch_47.tpc") == 0 && strcmp(paths[2], "ui/adv/chf/47/ch_47_pk.cmp") == 0,
              "fan: portrait of 47 redirected to ui/adv/chf/47/");
        CHECK(*(uint32_t *)RVA(0x1401c84db) == 55 && ((uint32_t (*)(void *, int))RVA(0x1401c8460))(NULL, 7) == 55,
              "fan: deck Fighter list counts 55 characters");
        CHECK(((AccUnlockFn)RVA(0x1401c8ef0))(NULL, 7, 54) == 1, "fan: deck Fighter 54 unlocked");
        CHECK(((AccUnlockFn)RVA(0x1401c8ef0))(NULL, 7, 47) == 1, "fan: deck Fighter 47 unlocked");
        CHECK(((AccUnlockFn)RVA(0x1401c8ef0))(NULL, 9, 0) == 0, "fan: accessory check, unknown kind -> no (through the trampoline)");
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        CHECK(0, "fan characters: fault while calling the hooked functions");
    }
    play_voice = p1; play_voice_alt = p2;
    CHECK(fan_char(47) && fan_char(54) && !fan_char(46) && !fan_char(55) && FAN_COUNT == 8 && g_fan_n == 8, "fan: 47-54 registered");
    /* v10.6.21: the list file */
    {
        uint32_t *com_table = (uint32_t *)RVA(0x140bcd2d0);
        DWORD old;
        fan_merge("# test\r\n57 46\r\n100 1\r\n56 0\r\n57 3\r\n 49 46\n55");
        CHECK(g_fan_n == 9 && fan_char(57) && fan_char(57)->layout == 46 && fan_char(57)->fight_key == 0x10000a00u &&
              fan_char(57)->com_key == 0x10000ac8u && !fan_char(56) && !fan_char(55) && fan_char(49)->layout == 46 &&
              fan_char(48)->layout == 0, "fan list: 57 and 49 laid out like 46, bad lines skipped, 49 replaces the built-in entry");
        CHECK(fan_apply_tables() && *(uint32_t *)RVA(0x1401c84db) == 58 && com_table[57] == 0x10000ac8u &&
              com_table[49] == 0x100002c8u, "fan list: menu voice slot 57 set, deck Fighter list 58");
        __try {
            S240 f240 = (S240)RVA(0x14006b240);
            S1 f4d0 = (S1)RVA(0x14006b4d0), f6f0 = (S1)RVA(0x14006b6f0);
            Pair f360 = (Pair)RVA(0x14006b360), f580 = (Pair)RVA(0x14006b580);
            AfPair faf = (AfPair)RVA(0x14006af10);
            float w[2];
            CHECK(f240(NULL, 57, 1) == f240(NULL, 46, 1) && f4d0(57) == f4d0(46) && f6f0(57) == f6f0(46) && f4d0(57) != 0.0f,
                  "fan list: 57 gets Shiki's cut-in scales");
            f360(v, 57); f360(w, 46); CHECK(v[0] == w[0] && v[1] == w[1], "fan list: offset 360 of 57 = Shiki's");
            f580(v, 57); f580(w, 46); CHECK(v[0] == w[0] && v[1] == w[1], "fan list: offset 580 of 57 = Shiki's");
            faf(NULL, v, 57, 0); faf(NULL, w, 46, 0); CHECK(v[0] == w[0] && v[1] == w[1], "fan list: portrait offset A of 57 = Shiki's");
            faf(NULL, v, 57, 1); faf(NULL, w, 46, 1); CHECK(v[0] == w[0] && v[1] == w[1], "fan list: portrait offset B of 57 = Shiki's");
            f4d0(49); CHECK(f4d0(49) == f4d0(46), "fan list: 49 replaced (Shiki's scale)");
            CHECK(((Base)RVA(0x14016c050))(57) == 0x10000a00u, "fan list: fight voice base 57");
            play_voice = t_play; play_voice_alt = t_play_alt;
            CHECK(((FightVoiceFn)RVA(0x14016c4b0))(57, 5, 0) == 7 && t_played_key == 0x10000a05u, "fan list: fight line 5 of 57");
            memset(paths, 0, sizeof paths);
            CHECK(((CharaPathsFn)RVA(0x14006c560))(57, 0, &paths[0][0]) == 1 && strcmp(paths[0], "ui/adv/chf/57/ch_057.gtx") == 0,
                  "fan list: portrait of 57 redirected");
            CHECK(((AccUnlockFn)RVA(0x1401c8ef0))(NULL, 7, 57) == 1, "fan list: deck Fighter 57 unlocked");
            fan_merge("72 1\n");          /* v10.6.188: a fighter past 57 gets its own base, not character 1's */
            CHECK(fan_char(72) && ((Base)RVA(0x14016c050))(72) == fan_char(72)->fight_key && fan_char(72)->fight_key == 0x10001900u &&
                  ((Base)RVA(0x14016c050))(1) != 0x10001900u, "fan list: fight voice base 72 = its own key (ace / cut-in voices)");
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            CHECK(0, "fan list: fault while calling the hooked functions");
        }
        play_voice = p1; play_voice_alt = p2;
        fan_merge("55 46\n56 46\n57 46\n");
        __try {
            CHECK(((Base)RVA(0x14016c050))(55) == 0x10000800u && ((Base)RVA(0x14016c050))(56) == 0x10000900u &&
                  ((Base)RVA(0x14016c050))(57) == 0x10000a00u && ((Base)RVA(0x14016c050))(54) == 0x10000700u &&
                  ((Base)RVA(0x14016c050))(29) == 0x1001524u, "fan list: fight voice bases 55 / 56 / 57 (through rax), 54 and Taizo");
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            CHECK(0, "fan list: fault in the fight voice base getter");
        }
        if (VirtualProtect(&com_table[57], 4, PAGE_READWRITE, &old)) {
            com_table[57] = 0x10001f0u;
            VirtualProtect(&com_table[57], 4, old, &old);
        }
        /* v10.6.23: a line with the fighter's own values (DD1 art: Yu-yu / Tohya from Dear Days 1) */
        fan_merge("55 0.9 0.9 0.8 -340 -140 -240 50 -242 -50 11 26\r\n56 0.9 0.9 0.8 -340 -140 -230 50 -215 -61 14\n"
                  "57 0.9 0.9 9 -340 -140 -230 50 -215 -61 14 14\n");
        CHECK(fan_char(55) && fan_char(55)->layout == 0 && fan_char(55)->s4d0 == 0.9f && fan_char(55)->o580[0] == -240.0f &&
              fan_char(55)->oafb[1] == 26.0f && fan_char(55)->fight_key == 0x10000800u && !fan_char(56) && !fan_char(57) &&
              g_fan_n == 9, "fan list: 55 with its own values; 11 numbers and a scale of 9 refused");
        __try {
            S1 f4d0 = (S1)RVA(0x14006b4d0), f6f0 = (S1)RVA(0x14006b6f0);
            Pair f360 = (Pair)RVA(0x14006b360), f580 = (Pair)RVA(0x14006b580);
            AfPair faf = (AfPair)RVA(0x14006af10);
            CHECK(f4d0(55) == 0.9f && f6f0(55) == 0.8f, "fan list: 55's own scales");
            f360(v, 55); CHECK(v[0] == -340.0f && v[1] == -140.0f, "fan list: 55's own offset 360");
            f580(v, 55); CHECK(v[0] == -240.0f && v[1] == 50.0f, "fan list: 55's own offset 580");
            faf(NULL, v, 55, 0); CHECK(v[0] == -242.0f && v[1] == -50.0f, "fan list: 55's own portrait offset A");
            faf(NULL, v, 55, 1); CHECK(v[0] == 11.0f && v[1] == 26.0f, "fan list: 55's own portrait offset B");
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            CHECK(0, "fan list: fault with a fighter's own values");
        }
        fan_merge("");
        CHECK(fan_apply_tables() && *(uint32_t *)RVA(0x1401c84db) == 55 && !fan_char(57) && g_fan_n == 8 &&
              fan_char(49)->layout == 0, "fan list: back to the built-in 8");
    }
    {
        size_t i, j;
        int unique = 1;
        for (i = 0; i < FAN_COUNT; i++)
            for (j = i + 1; j < FAN_COUNT; j++)
                if (g_fan_chars[i].id == g_fan_chars[j].id || g_fan_chars[i].fight_key == g_fan_chars[j].fight_key) unique = 0;
        CHECK(unique, "fan: numbers and voice keys unique");
    }
}

/* Test hook mechanics against a copy of VGDD2.exe mapped with LoadLibraryEx(DONT_RESOLVE_DLL_REFERENCES)
 * (not running): install the hooks there and call each hooked function on a path that touches no game
 * state. Returns the number of failed checks (0 = all passed); details in the log. Not used by the game. */
__declspec(noinline) int EngineSelfTest(HMODULE game, const char *log_path)
{
    uint8_t card[0x40];
    if (log_path) fopen_s(&g_log, log_path, "w");
    g_fail = 0;
    g_base = (uint8_t *)game;
    elog("self test on mapped image %p", (void *)g_base);
    self_test_mid_hook();
    fw_no_thread = 1;                           /* v10.6.40: no freeze watchdog in the test harness */
    install();
    sk_chara_of = NULL;                         /* v10.6.160: tests never reach the game's fight_say (legion.c stubs both) */
    CHECK(cond_orig && circle_orig && resolve_orig, "v1 hooks installed");
    /* circles: code 0 = "any" -> 1 through the trampoline; codes 20/21 at the wrong position -> 0 */
    memset(card, 0, sizeof card);
    *(int16_t *)(card + 0x10) = 3;
    CHECK(((CircleFn)RVA(0x140312ca0))(card, 0, NULL, NULL) == 1, "circle 0 through the trampoline");
    CHECK(((CircleFn)RVA(0x140312ca0))(card, 20, NULL, NULL) == 0 &&
          ((CircleFn)RVA(0x140312ca0))(card, 21, NULL, NULL) == 0, "circles 20/21 on front-left -> no");
    /* numbers: a plain value comes back unchanged through the trampoline */
    CHECK(((ResolveFn)RVA(0x1403175e0))(card, 7, NULL, NULL) == 7, "number 7 through the trampoline");
    /* conditions: an unknown kind takes the dispatcher's default branch through the trampoline */
    {
        uint8_t sel[0x30] = {0}, subj[8] = {0};
        uint8_t r = ((CondFn)RVA(0x1402e3410))(card, NULL, NULL, NULL, 2000, sel, subj, 0, 0);
        elog("  unknown condition kind returned %u", r);
    }
    CHECK(RVA(0x1402e3410)[0] == 0xFF && RVA(0x140312ca0)[0] == 0xFF && RVA(0x1403175e0)[0] == 0xFF,
          "v1 sites patched");
    self_test_events();
    self_test_states();
    self_test_dzbt10();
    self_test_dzbt10_e1();
    self_test_dzbt10_e3();
    self_test_dzbt10_e4();
    self_test_dzbt10_e2();
    self_test_dzbt10_fixes();
    self_test_ordercut();     /* v10.6.138 */
    self_test_dzbt11_e1();   /* DZ-BT11 E1 */
    self_test_dzbt11_e5();   /* DZ-BT11 E5 */
    self_test_dzbt11_e3();   /* DZ-BT11 E3 */
    self_test_dzbt11_e4();   /* DZ-BT11 E4 */
    self_test_dzbt11_e2();   /* DZ-BT11 E2 */
    self_test_intro_skip();
    self_test_opp_look();
    self_test_printing_abilities();
    self_test_declare();     /* v10.6.43 */
    self_test_bt12_e1();     /* v10.6.44 */
    self_test_lbt02_e2();    /* DZ-LBT02 E2 */
    self_test_lbt02_e4();    /* DZ-LBT02 E4 */
    self_test_lbt02_e5();    /* DZ-LBT02 E5 */
    self_test_collab_lb();   /* COLLAB LB */
    self_test_collab_qq();   /* COLLAB QQ */
    self_test_retirebatch(); /* v10.6.60 */
    self_test_grantbind();   /* v10.6.76 */
    self_test_deck_names();  /* v10.6.63 */
    self_test_legion_drive(); /* v10.6.64 */
    self_test_lbt02_e1();    /* DZ-LBT02 E1 */
    self_test_lbt02_e3();    /* DZ-LBT02 E3 */
    self_test_collab_mk();   /* COLLAB MK */
    self_test_nameany();     /* v10.6.101: name parts "A|B|C" */
    self_test_dzbt12_e1();   /* DZ-BT12 E1 */
    self_test_dzbt12_e2();   /* DZ-BT12 E2 */
    self_test_dzbt12_e3();   /* DZ-BT12 E3 */
    self_test_dzbt12_e4();   /* DZ-BT12 E4 */
    self_test_grantchoice(); /* v10.6.164 */
    self_test_dzbt12_e5();   /* DZ-BT12 E5 */
    self_test_lookback();    /* v10.6.142 */
    self_test_lockpick();    /* v10.6.143 */
    self_test_lockleave();   /* v10.6.144 */
    self_test_pr04();        /* ours 2026-11-24 */
    self_test_history();
    self_test_dlegion();
    self_test_badges();
    self_test_shop();
    self_test_draw_fps();
    self_test_fps_option();  /* v10.6.45 */
    self_test_face_hq();     /* v10.6.78 */
    self_test_option_rows(); /* v10.6.78 */
    self_test_fight_music(); /* v10.6.78 */
    self_test_dd1_foil();    /* v10.6.78 */
    self_test_dd1_supply();  /* v10.6.83 */
    self_test_display();
    self_test_fan_chars();
    self_test_deck_filter();
    self_test_markers();
    self_test_replay();
    self_test_cpu_versions();   /* v10.6.79 */
    self_test_skins();          /* ours v10.6.151 */
    self_test_scenario();       /* donor v10.6.124 */
    self_test_effcolor();       /* donor v10.6.125 */
    self_test_legionname();     /* donor v10.6.120 */
    self_test_bigrooms();    /* v10.6.106 */
    self_test_spectate();
    self_test_room_sounds(); /* v10.6.75 */
    self_test_result_hide(); /* v10.6.79 */
    self_test_cpu_button();  /* v10.6.82 */
    self_test_main_row();    /* v10.6.100 */
    self_test_online_fps();  /* v10.6.48 */
    self_test_ranked();      /* v10.6.49 */
    self_test_log_screen();  /* v10.6.102 */
    self_test_save_slots();  /* v10.6.129 */
    self_test_clan_format(); /* v10.6.66 */
    self_test_sealed();      /* v10.6.71 */
    self_test_gunits();      /* v10.6.126, gunits.c */
    self_test_extreme();     /* v10.6.77 */
    self_test_vintage_rules(); /* ours v10.6.144 */
    self_test_roomset();     /* v10.6.97 */
    self_test_ai_bridge();   /* v10.6.84 */
    self_test_lua_heap();    /* v10.6.85 */
    self_test_selfplay();    /* v10.6.88 */
    self_test_fightlog();    /* v10.6.93 */
    self_test_study();       /* v10.6.130 */
    self_test_fastfwd();     /* v10.6.90 */
    self_test_perf();        /* v10.6.162 */
    self_test_egalt();       /* ours 2026-11-25 egalt.c */
    self_test_csleeve();     /* ours 2026-11-25 csleeve.c */
    self_test_netguard();
    self_test_mp_badge();
    self_test_world_badge();
    self_test_nav_pictures();  /* v10.6.46 */
#if !defined(DD2_DISABLE_FIGHTERS)
    selftest_nav_limit();      /* v10.6.58 */
    selftest_voice_groups();   /* v10.6.148 */
#endif
    self_test_eb09();          /* v10.6.64, eb09.c */
    self_test_legion();        /* v10.6.73, legion.c; v10.6.95 events 908 / condition 1066 */
    self_test_delete();        /* v10.6.95, delete.c */
    self_test_autoplay();      /* v10.6.113, autoplay.c */
    self_test_lord();          /* v10.6.76, lord.c */
    self_test_nounlock();      /* v10.6.78, nounlock.c */
    self_test_bt17();          /* v10.6.127, bt17.c */
    self_test_approxfix();     /* v10.6.137, approxfix.c */
    self_test_winaction();     /* v10.6.87, winaction.c */
    self_test_extraturn();     /* v10.6.149, extraturn.c */
    self_test_facedown();      /* v10.6.87, facedown.c */
    self_test_redirect();      /* v10.6.88, redirect.c */
    self_test_oppbind();       /* v10.6.91, oppbind.c */
    self_test_oncebattle();    /* v10.6.91, oncebattle.c */
    self_test_otherev();       /* v10.6.92, otherev.c */
    self_test_diffnames();     /* v10.6.93, diffnames.c */
    self_test_namesel();       /* v10.6.93, namesel.c */
    self_test_gbt01();         /* v10.6.152, gbt01.c */
    self_test_abilitypool();   /* v10.6.177, abilitypool.c */
    self_test_collabnat();     /* v10.6.165, collabnat.c */
    self_test_geb01();         /* v10.6.158, geb01.c */
    self_test_tleap();         /* v10.6.158, tleap.c */
    self_test_gpower();        /* v10.6.158, gpower.c */
    self_test_gc1_live();      /* v10.6.198, gc1_live.c */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    self_test_gc1();           /* v10.6.158, gc1.c */
#endif
    self_test_unlocktarget();  /* v10.6.94, unlocktarget.c */
    self_test_lobby_tag();     /* v10.6.62, lobbytag.c */
    self_test_room_list();     /* v10.6.49, roomlist.c */
    self_test_pack_filter();
    self_test_attack_demo();
    self_test_fight_reset();
    self_test_ride_once();   /* v10.6.56 */
    self_test_freeze_watch();
    self_test_name_part_not();  /* v10.6.134, name_parts_en.c */
    elog("self test: %d failed", g_fail);
    return g_fail;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        char path[MAX_PATH];
        DisableThreadLibraryCalls(inst);
        g_base = (uint8_t *)GetModuleHandleA(NULL);
        if (GetModuleFileNameA(inst, path, MAX_PATH)) {
            char *slash = strrchr(path, '\\');
            if (slash) {
                char prev[MAX_PATH];
                strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), "vgdd2_engine.log");
                strcpy_s(prev, MAX_PATH, path);         /* v10.6.40: the last run's log survives one restart */
                strcpy_s(prev + strlen(prev) - 4, MAX_PATH - (strlen(prev) - 4), ".prev.log");
                MoveFileExA(path, prev, MOVEFILE_REPLACE_EXISTING);
                g_log = _fsopen(path, "w", _SH_DENYNO);   /* readable while the game runs */
            }
        }
        elog("VGDD2 engine v" ENGINE_VERSION " loaded (game base %p)", (void *)g_base);
        install();
    }
    return TRUE;
}
