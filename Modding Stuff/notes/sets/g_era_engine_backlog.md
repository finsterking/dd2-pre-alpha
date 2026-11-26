# G era: engine backlog (rows encoded INEXACT until the engine has the piece; started 2026-11-13)

Each entry: what the text needs, why no native row does it, the cards waiting for it, and what the row does now.
Mirror every piece in vgsim the same turn (engine_at_least(N)). Claim engine numbers in the shared claims file.

| # | needs | cards waiting | now | idea |
|---|---|---|---|---|
| E1 | event "when this unit's [Power] is increased due to an effect from one of your cards" (not boost / guard) | G-EB01/012 Grandsub, 024 Grandchopper, 028 Grandseed #1 | Super row on event 3 (this unit attacks), power check kept | no power-up history type exists (eFightTurnDataKind list); eff_hook sees action 1 at DISPATCH time, the act applies later, and trigger power / CONT never pass there: needs the status-append point (status_append hook, kind 1 Power, amount > 0, source owner = unit owner) |
| E2 | DONE 2026-11-13 (no engine work): "you have a heart card with X" = condition kind 5 on zone 0x360006 (exe query zone 14 = every card on the VC circle, the vanguard only at index 0, + low 6 'other than this card') + the pair; vgsim zone 0x36 now holds the heart | G-EB01/001, G-FC01 G units | exact | - |
| E3 | filter "a card with the [Legion] ability" | G-EB01/011 Barrengrader #0 | by name: Sin Buster OR Drion OR New Era Beast, Zeal (Scissorion, Great Daikaiser left out) | filter = the card has a row with action 441 (legion.c) |
| E4 | "choose one of your Legion Mate's ACT, it loses its cost until it is next played" | G-BT02/012 Dragonic Kaiser Crimson #1 | text only | a per-ability "next cost free" status read by the cost payment act (FightActAbilityCostPayment 0x14031eaf0) |
| E5 | CONT "this unit cannot be retired by YOUR card effects" | G-BT02/051 Undying Eradicator, Schub #0 | text only (status 298 would also stop the opponent's retires) | a status like 58 CannotOpponentRetreat with the owner test flipped |
| E6 | "when your opponent's rear-guard IN THE FRONT ROW is put into the drop zone" (main phase) | G-BT02/054 Assault Eradicator, Saikei #0 | event 27 (any opponent's rear-guard, main phase) | the event card's previous position (record +0x12) in FL / FR as a dispatcher test |
| E7 | CONT (VC, GB2) "while paying for Stride, if the G unit has X in its name, the cards in your hand get grade +3" | G-LD01/003 Blaster Dark "Diablo" #0 | text only | the gunits.c Stride cost check: hand cards count as grade 3 when the striding G unit has the name part |
| E8 | "your opponent puts deck-top cards face down on their RCs as locked cards; they cannot be unlocked" | G-FC01/006 Glendios #1 | text only | action: deck top -> RC face down + lock (facedown.c + lock), status no-unlock (nounlock.c 900 is per player) |
| E9 | DONE (gc1.c 1076; LIVE from ours 10.6.199 / add-on vt48, Tester Pack 1.8.14, 2026-11-19): condition "your damage zone has a face up card with the same card name as your heart card" | G-FC01/009 Mikhael #1 (the +5000) | condition dropped (+5000 always) | kind 5 on damage face-up (0x70002) with a "same name as the heart" low |
| E10 | "if the power increased this way is 20000 or more, critical +1" | G-FC01/013 Pearly Titan #1 | the +power (action 381) only | a condition on the sum action 381 added |
| E11 | "your opponent calls that many deck-top cards to open RCs" | G-FC01/042 Upheaval Pegasus #1 | the put-to-deck part only | an action: the opponent calls N deck-top cards (N = this ability's deck results) |
| E12 | event "at the beginning of the damage step of the battle this unit attacked" (granted rows) | G-BT03/030 Heroic Saga Dragon #0, 031 Imahd #0 | the grant left out (the rest of the row works) | fire from FightBtlDamageStep's first state to the attacker |
| E13 | DONE (gbt01.c event 913; LIVE from ours 10.6.199 / add-on vt48, Tester Pack 1.8.14, 2026-11-19): event "when your rear-guard is put into your deck due to an effect from one of your cards" | G-BT03/016 Yasuie #0 | text only | gbt01.c's history hook (record type 18) for your own cards (911 is the opponent's) |
| E14 | event "when this unit is put into the G zone from (VC)" (end-of-turn return) + action "turn a face-up G zone card face down" | G-SD01/001 Thunderbolt Shockwave Colossus #3 (Super 15297#2: their EV499 sub-event 12) | text only (2026-11-18) | fire from the end-of-turn G unit return (gunits.c) to that unit; face-down = clear the face-up flag gunits.c counts for GB |
| E15 | DONE 2026-11-18 (gc1.c condition 1079, test engine, self test ok; vgsim mirror): condition "this unit is NOT hollowed" (exe 321 negated; the Super uses its own 806 compare 5) | G-BT06/090 Headstart Zombie #1 | hollowed branch only (2026-11-18) | condition 1079 in gc1.c = !card_is_hollow (sub_1402f0510) on the query, vgsim mirror |
| E16 | DONE 2026-11-18 (otherev.c, test engine; vgsim mirror): event 916 = the game's 201 (put into soul from RC, any cause) re-fired to the card owner's cards, dispatched as 907 (your card + trigger filters); was: event "your rear-guard is put into your soul" (any cause; exe 427 = by your card's ability, 97 = by a vanguard's) | G-BT06/079 Artilleryman #0 / #1 | 427 + filter 908 0x7C | re-fire the game's soul-put as an otherev.c event to the owner's cards |
| E17 | DONE 2026-11-18 (gc1.c, test engine; vgsim G_REF_LOWS): zone low 0xE5 = case 98 without + 1 (last trigger record +0x2C) on the OPPONENT's side as 0x3C, compare = select grade_compare; was: zone low "the same grade as the ability's triggering card" (exe 0x62 = grade + 1; 0x3C = the card this ability put into SOUL, retail D-BT06/005) | G-BT06/079 Artilleryman #0 (their 0x3C on a card put into the DROP) | Super row as is: finds nothing in the exe | custom low via 0x1400b1de0 (dzbt11_e5.c pattern) + the trigger card list cur+0x1818 |
| E18 | DONE 2026-11-18 (gc1.c, test engine; vgsim G_REF_LOWS): zone low 0xE6 = case 41's store query (result type 0x1C, 0x14014c770) by grade, your side; was: zone low "the same grade as the revealed card" (their 0x48 has no exe meaning) | G-BT06/081 Signal Snake Tamer #0 | flagged, text only | custom low reading the reveal result list (REF_LOWS 0x29 'revealed', grade) |
| E19 | DONE 2026-11-18 (gc1.c, test engine; vgsim free_circles): select place 37 = place 0 + tag at cs+0x3C; placecrit rejects the resolving card's own RC; was: select place "an RC this unit is not on" | G-BT06/083 Nightstorm #1 | any RC | place hook: the game's place 0 minus the holder's circle (needs the per-circle check 0x140120060) |
| E20 | DONE 2026-11-18 (gc1.c, test engine; vgsim dyn_count): dynamic number 950 = face-up G zone cards passing the game's filter pair 8/28 (pair builder), / 2; select number (950 << 16) | 2; was: select count "one for every two face-up magia cards in your G zone" | G-BT06/016 Mephisto #1 | at most one card | numbers hook (0x1403175e0) dynamic value: face-up G zone cards with keyword 28 / 2 |
| E21 | DONE 2026-11-18 (no new engine piece): place 20 (place_hook v2, installed) + action 174 slot 0 on the chosen rear-guard; vgsim now mirrors places 20-29 (slot = action 174 amount); was: select place "your opponent's RC with a rear-guard" (their place 44) | G-FC02/028 Dehtail #0 | flagged, text only | map onto exe place 14 on the opponent's side if the chooser allows it |

Done (engine 10.6.158 geb01.c, built output/engines/engine_10_6_158, NOT installed): action 913 (power - the original power of
select 0's first card: G-EB01/004 Omega), G-EB01/025 Dailion as LB4 enabler (bt17.c list).

2026-11-18 later (with E16-E21, test engine): condition 1080 "this ability put a card into the drop zone" (store type 4 =
PutDrop, any flag; G-BT06/079 "if you do"); select place 38 "any front row RC" (G-BT06/018 / S10 Hoop Master, was place 2 =
open front only). vgsim fixes found on the way: (1) a "you may" select (mode 0x20) yes = option 0 - every Hollow row (retail
DZ-SS03/002-008 too: action 379 with entry condition 18 == 0) was skipped, so no unit was ever hollowed in vgsim; (2) action 20
off the field writes result type 4; (3) G-BT06/090 Headstart Zombie: a false STEP-0 condition cancels the ability, so its
"if hollowed" test moved onto step 0's entries (cond_kind 321) and the "if not" step 1 (1079) is reached.

2026-11-19 (engine-requests session, test engine): action 945 (gc1.c) = status 590 on a player card, "all of that player's trigger
effects are nullified" while it holds (CONT on 0x26000e; read in eb09_nullify_card = trigger check slot + action 226 fallback;
G-LD02/001 L'Express granted row 3). A CONT row never reaches eff_hook (cont_apply -> status_build -> status_of_effect), so
one-shot actions like bt17.c 907 do nothing from a CONT. G-LD02/001 row 2 needs no piece: retail action 281 = status 0x96
"grade == amount cannot be called from hand to GC" (0x140132c08; vgsim now reads its amount).

2026-11-19 (engine-requests, G-BT06 leftovers): event 917 BUILT in the G test engine (otherev.c: the game's 34 re-fired to the owner's
cards as "your OTHER rear-guard retired for the cost of your card's ability"; 122 not re-fired) + vgsim mirror, G-BT06/058 #0. 019 #3
Negrolazy = retail event 412 (this hollowed unit is retired, 0x140338cfb), no piece. 021 #0 Thuria = action 915 (no piece, INEXACT
timing). 104 Twitterun scoped, NOT built: ride-phase history, RC -> G zone face up act, GB count hook, G-zone AUTO walk (see team plan).
2026-11-19 later: G-BT06/104 Twitterun BUILT (user approved) in the G test engine gc1.c: condition 1081, action 946 (Unstride act
redirected state 0 -> 2 = RemoveCard + AppendCard to the G zone face up), GB count hook 0x140169670 (946 cards count as G units),
circle 23 (face up in G zone), event 941 (82 re-fired to the other player). vgsim mirror + tests. Not seen in game. vgsim 412 now
hears rows given on RC (G-BT06/019 #3; the exe fires 412 before 144).

2026-11-19 (c2-engine, G-FC03 requests from c2-sets-a): BUILT in the G test engine gc1.c (DD2_G_TEST; self test 0 failed, 12
new checks; vgsim mirror + tests/test_g_fc03_requests_20261119.py; checked by the tools, not seen in game):
- number 951 = face-up G zone cards with the same name as THIS ability's card (count_named zone 0x10 face up, as 141, id from
  EFFECT_SRC). G-FC03/001-008 #1: select number (951 << 16) | mode.
- number 952 = YOUR cards this resolution retired (store kind 8 records, card owner = ability owner; retire costs count).
  condition 1082 = ALL cards this resolution retired <cmp> count. G-FC03/010 Distress Dragon #1. shortcut: every retire of
  the resolution counts.
- action 947 = targets [Power] + amount x your soul (dispatched as action 1 from a copy, as 944), the amount added to the
  source card instance's sum this turn; condition 1083 = that sum <cmp> count. G-FC03/020 Frederick #1.
- E22 NOT built (scoped): G-FC03/049 Air Element, Sebreeze #1 = ACT on a FACE-DOWN G zone card (CB2 + discard 1, GB0 / grade 3
  VG / opponent's VG grade 2 / 1081) that Strides that card. Needs (a) an activation path for G zone face-down rows (the exe
  offers no ACT there; G guardians needed gunits.c's own G GUARD button + circle 22) and (b) a Stride act with a given card and
  the row's cost instead of the hand-grade cost. Fight UI + fight state: needs an in-game test; ask the user before building.

2026-11-19 (c2-engine, LIVE fix, user bug report "when u stride in legion u need to pick the heart and at the end of the turn it
returns to legion"; CR 1.48.1 10.27.4 / 10.27.5): engine 10.6.200 (mods/shared/native/donor_bt10_111, built
output/engines/engine_10_6_200) + add-on vt49 (make_addon_engine.py, built output/addon/engine_vt49) + G test engine. NOT installed.
- Exe: FightActStride state 4 (0x1400f5020) makes a heart list with only the old vanguard (act+0x278): face up, stand, flag
  0x8000, card_link to the G unit (act+0x1A0), then the heart pointer (card+0xE4, setter 0x140119680) that power (0x1401163a0)
  and card_extra_names read. 2+ hearts -> think request 0x17, which the think switch 0x1401483e0 has NO case for. Unstride
  (0x1400f5bb0) unlinks every card linked to the G unit, clears 0x8000 and the pointer.
- Fix gunits.c: mid hook 0x1400f51cf (17 PI bytes, after the one-heart setter): a D-Legion leader's attached mate is made a heart
  the exe's way and the pointer = the chosen heart (rule: higher original power, tie = leader; shortcut: no prompt, the exe
  has none). dl_active_mate: a card with flag 0x8000 is no vanguard (mainline + engine_g_test + add-on hunk). The end-of-turn
  return needs no code: the mate keeps its D-Legion mark + link to the leader; 483 / 908 only come from dl_mate_placed.
- vgsim: engine.stride / heart_of / _stride_end (mate -> heart, heart_pick, back to pl.legion with no events);
  tests/test_stride_legion_20261119.py. Self tests: G test 0 failed; 10.6.200 fighters 0, core 1 (the known fan-characters
  line); vt49 0 failed. Not seen in game. Open: a real heart prompt (new fight UI or a native select row) = user's call.
- 2026-11-19 later (c2-engine, G-FC03 R5): filter 913 BUILT (gc1.c, G test engine, self test 0 failed; vgsim filter_ok mirror +
  test): the card is NOT one of the cards in chosen list `value` (0-2) of this resolution (Super filter 9 0x29800000). A step's
  select queries are built before that step's choices are written, so the 913 select goes in a LATER step. G-FC03/014 #1, 019 #1.
- 2026-11-19 (c2-engine, G-BT07 Rescue for c2-sets-b; gc1.c G test engine, self test 0 failed; vgsim mirror + tests/
  test_g_bt07_rescue_20261119.py; checked by the tools): Rescue's damage = retail action 26 (DZ-BT04/002 #1 deals damage outside
  the battle; no piece). NEW: mid hook 0x140333c91 (FightActPutDrop per-card event loop) -> event 944 "your card is put into
  your drop zone from your damage zone" (any cause; dispatched as 907) and event 945 "this card ..." (live card match); filter 914
  "put into the drop by a keyword-56 (Rescue) row this turn" (act flag 0x80 + resolving FightTableAbility row keyword at
  +0x48+0x18); number 953 = cards in your bind zone (query zone 0xA). Query zone map read from query_zone_physical 0x14011ef60:
  case = query zone - 1 (5 hand, 7 drop, 9 soul, 0xA bind, 0x10 G zone).
- 2026-11-19 (c2-engine, Success for c2-sets-b G-TCB02; gc1.c G test, self test 0 failed; vgsim mirror + tests/
  test_g_tcb02_success_20261119.py): event 946 "your rear-guard's power becomes N or greater" (status-append hook reads the
  act card's power before / after; dispatch = your card + the trigger's filters, N = its filter 26 value else its grade, needs
  before < N; shortcut: CONT power changes unseen), action 949 "becomes successful" -> event 947 once per turn per instance.
- 2026-11-19 (c2-engine, LIVE, user "You pick it"): action 948 (gunits.c, 10.6.200 / vt49) + hidden row on every Legion leader
  added at build time (tools/mod_pipeline/g_grants.py legion_heart_row, called by donor_build.build_specs). CPU keeps the rule
  pick (thinker vtable FighterThinkAI 0x140763a88 via act_think's lookup). Output-only rebuild: tools/mod_pipeline/
  rebuild_legion_heart.py -> output/legion_heart_948/. vgsim: interp 948 + HeartPick948 tests.
- 2026-11-19 (c2-engine, B10 for c2-sets-b G-TD09/014): zone low 0xE7 = 0xE5 on YOUR side (grade <cmp> the last trigger record's grade, no +1; gc1.c, vgsim G_REF_LOWS).
- 2026-11-19 (c2-engine, CONT power P1 / B11): action 918 now also works in a CONT (gc1.c, G test; self test 0 failed): status_of_effect 918 -> the stat action's status kind (amount & 0xFF: 1 power / 2 shield / 3 critical), amount via the per-x hook (dzbt11_e4.c x4_perx_hook -> gc1_per_zone_perx) = (cards the effect's own condition selector finds / per) x amount2, per = amount bits 8-15 (also read by the AUTO 918). vgsim engine._apply_cont_body + interp.per_zone_count; tests/test_g_cont_per_zone_20261119.py. Keep cond_kind 0 on the counting block (vgsim does not gate CONT entry conditions).
- 2026-11-19 (c2-engine, A P2): number 954 = every face-up card in your G zone (query zone 0x10 + q+0x602; gc1.c, vgsim dyn_count).
- 2026-11-19 (c2-engine, A P3 sub 2 / 3): action 949 amount 2 = becomes charging -> event 948 (this unit) + event 949 (your OTHER rear-guard; your card, not this one, + trigger filters), once per turn per instance and state (gc1.c, vgsim).
- 2026-11-19 FIX (c2-engine): events 944 / 945 tested PREV_POS 8 (= the DECK); the damage zone is ePosition 12. Fixed; event 950 = this card put into the drop from your deck (G-BT08/089, Super sub 11). vgsim fires 950 on deck -> drop.
- 2026-11-19 (c2-engine) vgsim: delayed rows (actions 25 / 65) run on each held target ("this unit" = the status holder;
  exe: ability_is_original 0x140118e30 reads ability+0x18 as the holding FightCard and walks ITS status list +0x74/+0x80 for
  0xF/0x23), a moved target's copy dropped; zone 0x25 honours low 0xE (query zone 30 + query player); filter 33; action 330
  (status 180, INFERRED: BC attacks a vanguard); event 45 named; Legion-stride vgsim changes gated on g_test / engine >= 200.
- E22 Sebreeze (user approved 2026-11-19) PLAN, not built: a second kind-8 Stride row on G-FC03/049 (cost CB2 & discard 1, step-0
  conditions grade 3 VG / 0 face-up G / 1081, header keyword marker) + gunits.c: 0x140166c10's fighter-wide "both vanguards
  grade 3+" test (cmp [vg+0x2c],3 at 0x140166d41 / 0x140166d4b) also passes when the opponent's vanguard is grade 2 and a marked
  card can activate; the Stride step's card list hides unmarked cards then. Everything after is native (cost payment, FightActStride,
  hearts, 186/300, net, replay). INEXACT timing: Stride step, not a main-phase ACT. vgsim _stride_moves mirror.
- 2026-11-19 FIX (c2-engine): filter 914 no longer needs the PutDrop act's 'by an ability' flag: FightActHeal (action 31, the Rescue heal) makes its PutDrop child with flags 0 (0x1403323d3 xor r9d -> 0x1400c65d0 +0x198); the resolving row's keyword 56 decides (a heal trigger resolves as its own keyword-0 row). Action 26 on a zone target (0x20001) = retail D-BT11/002 shape (0x2000E).
- 2026-11-19 FIX (c2-engine): filter 914's note is keyed on the card object + turn (not its version): G-BT07/048 / 051 call the card to RC first and then ask (the call resets the version). gc1.c + vgsim (engine.rescued (uid, turn)).
- 2026-11-19 E22 Sebreeze BUILT (c2-engine-2; G test engine gunits.c under DD2_G_TEST, self test 0 failed (10 new checks), both
  hooks installed; vgsim mirror engine.sebreeze_board / _stride_moves / _do_stride + tests/test_sebreeze_e22_20261119.py; checked
  by the tools, NOT seen in game). NO new number: the marker is a SECOND kind-8 row on the card (no card in the db had two).
  Exe: 0x140115710(card, kind, n) = n-th row of that kind; callers 0x140166d91 (can-Stride loop), 0x1400dde3e (Stride step
  state 4: the row whose cost FightActAbilityCostPayment pays) and 0x1401289b3 (think list filter, drops cards whose row cannot
  activate) all ask n = 0. Hooks: 0x140166c10 (wrapped whole: game says no + board -> yes when a face-down card's 2nd row
  can activate, vtable +0x98 with a rec_init record) and 0x140115710 (return address 0x1400dde43 / 0x1401289b8 + Sebreeze
  mode -> row n = 1); the Stride list (state 3) shows only cards whose 2nd row can activate. Board hard-coded: your VG grade
  == 3, opponent's VG grade == 2, no face-up G zone card, 1081 (g_gc1_ride_vc_turn), vintage fight; Sebreeze mode = board AND
  the game's own check says no. shortcut: INEXACT timing (Stride step, not main-phase ACT); the row's own conditions are not read.
  Row (builder A): G-FC03/049 #1 = kind 8 like #0, placed AFTER #0, cost CB2 & discard 1.
- 2026-11-19 B12 BUILT (c2-engine-2, G test engine gc1.c DD2_G_TEST, self test 0 failed, vgsim G_REF_LOWS mirror +
  tests/test_b12_opp_leap_20261119.py; checked by the tools): CLAIMED zone lows 0xEE / 0xEF = the opponent's cards, grade <cmp>
  (grade of the LAST result-type-0x1A record = what this ability chose) - 1 / - 2; q+0 = other_player (as 0xE5); < 0 -> nothing.
  G-BT07/010 #1 (-2), G-CB04/035 #0 (-1). INFERRED: zone high 5 (deck) honours the player switch (proven only for RC lows).
- 2026-11-19 B13 ANSWERED, no engine piece: live zone low 0xF7 (namesel.c 10.6.95, any chosen card's name) in a step after the
  choosing select. vgsim had no 0xF7: interp.chosen_name now returns every chosen name (engine >= 95) + test_b13_each_name_20261119.
  shortcut: no per-name cap; number not tied to the chosen count. G-BT07/039 #0, G-TCB02/005 #0.
- 2026-11-19 (c2-engine-2) fixes after review: B12 0xEE/0xEF keyed on the ABILITY owner (OWNER(EFFECT_SRC)), not the query
  player: a chooser-1 select (257 = the opponent chooses up to N) builds its query for the chooser, which flipped twice and read
  the wrong player's 0x1A records; vgsim keyed on f.owner. E22 state 4 backstop: in Sebreeze mode state 4 always gets row n = 1
  (NULL -> the exe's state 7, no Stride), so a card with only a normal Stride row can never Stride onto a grade-2 board even if
  the think list was not the hidden one. Plain (non-G) engine NOT rebuilt to re-verify byte identity (the #else keeps the old code).
  0xF7 has no built row yet: B13 is its first use (self-tested only).
- 2026-11-19 E22 CONFIRMED by c2-checker-2 in vgsim with FC03 0.1.4: Sebreeze board offers ('stride', u, 1), pays CB2 + discard 1 (not the grade sum); both grade 3 = normal row; fights 22590#1 completed 10 / started 11 (probe output/c2_checker/scripts/sebreeze_probe.py). Not seen in game.
- 2026-11-19 B15 BUILT (c2-engine-2; G test engine tleap.c DD2_G_TEST + forward decl / dispatch in vgdd2_engine.c; self test 0
  failed, 4 new checks; vgsim filter_ok 915 + action 914 notes g.tleap_src; tests/test_b15_tleap_placed_20261119.py): CLAIMED trigger
  filter 915 = placed by the ability that ran 914 (current_source() == 914's source card, same turn); value 0 = and previous
  position 8 (deck), 1 = any. G-CB04/006 #0, 011 #0, 012 #2 (value 0), 023 #0 (value 1). shortcut: the source card's other abilities
  that turn count too. INFERRED: trigger filters are read at event match time while the time-leap row resolves.
- 2026-11-20 B15 end to end in vgsim CONFIRMED by c2-checker-2 (output/c2_checker/scripts/tleap_probe.py): Unbounded Colossus' time leap calls Mesh-kia; 011 #0 / 006 #0 / 023 #0 trigger at match time, a plain deck call triggers none. Exe side still INFERRED.
- 2026-11-20 item 8 BUILT (c2-engine-2; G test engine gc1.c DD2_G_TEST + vgdd2_engine.c range 1071-1084; self test 0 failed, 4
  new checks; vgsim RES_PUT_DAMAGE from actions 137 / 319 + condition 1084; tests/test_item8_put_damage_20261120.py): CLAIMED
  condition 1084 (this ability put <cmp> count cards into the damage zone) + store kind 950. FightActPutDamageZone 0x140333250
  writes history 0x61 / 0x5F but no resolution-store record; mid hook 0x14033332c (per card: rbx record, r12 act) ->
  store_write 0x1400c7740(act, 950, rec, 0). G-BT07/050. shortcut: costs / damage checks in the same resolution count too.
- 2026-11-20 G-BT08/036 BUILT (c2-engine-2; gc1.c DD2_G_TEST, self test 0 failed; vgsim interp a == 950 + test_bt08_036_retire_power_20261120):
  CLAIMED action 950 = [Power] + amount x ALL cards this resolution retired (store kind 8, gc1_retired_side(2)), dispatched as action
  1 from a copy (as 947). With number 952 for the opponent's "same number". (Number 950 / event 950 / store kind 950 are other namespaces.)
- 2026-11-20 G-BT07 lower items (c2-engine-2; gc1.c DD2_G_TEST + vgdd2_engine.c: eff_hook action 18 note, disp 951-953 = 1,
  install_gc1_lower after install_oppbind; self test 0 failed, 6 new checks; vgsim interp a in (18, ...) + engine.move bind / 177;
  tests/test_g_bt07_lower_20261120.py). CLAIMED events 951 (your vanguard becomes blazing: action 18 granting a kw-54 row, first
  time per player per turn; card_ability_at 0x1401156b0 + obj+0x60 keyword), 952 (any card put into the bind zone: DZ-BT11 E1 bind
  listener, fired to both players), 953 (your opponent's rear-guard retired by a card's effect: 177 re-fired to the other player).
  Doskin 069 = retail 74 + grade filter + 918 (no piece). NOT built (scoped, need cost hooks): Chronofang 010 #0 (206 on hand cards
  from a VC CONT = INFERRED + bind-instead-of-drop), Hyakko 104 (vanguard ACT cost becomes [?]).
- 2026-11-20 build_g_test.ps1 now stops when dinput8.dll was not rebuilt (a compile error once let the self test run the OLD dll).
- 2026-11-20 COST PIECES BUILT (c2-engine-2, user approved "yes uhsve go ahead"; G test engine gc1.c DD2_G_TEST + vgdd2_engine.c
  eff_hook / status_of_effect / install; self test 0 failed, 25 new checks; vgsim interp stride_grade / pay_entry 27 / resist_lost /
  hyakko_free + engine _apply_cont_body / _playable; tests/test_cost_pieces_20261120.py). CLAIMED:
  action 951 / status 591 Chronofang G-BT07/010 #0 (VC CONT GB2, target your player card 0x260001): Stride-cost discards count
  grade +3 (wrap of the Stride weight sub_140317000, only with pay kind 0x1A; index capped at 4) and are bound face up (executor
  table 0x14080b540 row 0x1A: FightActDiscard 0x14031f150 -> FightActBind kind 9 0x14031f9a0). shortcut: "may" always taken;
  a cost-3 discard (Sebreeze E22) is not bound.
  action 952 Pichan G-BT08/104 #0: notes (owner, circle, turn); mid hook 0x140117dac (sub_140117d60, the only status-8 reader)
  skips the status 8 (Resist) test for units in that column this turn (0xE5 still tested). shortcut: any status 8 ignored.
  action 953 Hyakko G-BT07/104 #0: arms the player this turn; cost_request_build 0x1402dbad0 wrapped: empty request for the
  armed player's vanguard ability with CB (1/14) 4+ and SB (2/22) 6+; used up when that ability's effect resolves (eff_hook).
  INFERRED: an empty request pays nothing; Stride availability reaches the weight via cost_card_choosable. Not seen in game.

## Gear Groovy GB2 copy-AUTO (user-approved 2026-11-20, build LATER)
G-CB04/003 #1 Chronodragon Gear Groovy is text only (INEXACT; Super action 931 has no equivalent in our engine).
The user's words: "wait till after eveything is done then have it built". Build it after the 1.8.16-T install, the DZ-BT12.1.7 adoption and the user's card testing.
Steps for the piece:
1. Check for a heart card with "Chronojet" in its name.
2. Choose 2 face-up <Gear Dragon> cards in the G zone.
3. Choose 1 AUTO ability from each.
4. This unit gains them until end of turn.
G test engine first, then vgsim, then the live add-on.
