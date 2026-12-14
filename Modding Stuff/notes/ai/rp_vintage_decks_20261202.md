# RP fighters' vintage CPU decks: 12 decks + trained AI (2026-12-02)

User (2026-12-01 night): "give them their vintage decks and have you train their AI brains overnight so they think like a real
player ... find the best decks you can for them and train them". Fighters: Tristen 59, Matt 58, Hao 60 (RP, after every author
fighter). Credit: Tristen. Everything tested in vgsim only (VGSIM_POOL=author = the I: install), never the game.

Folder: `output/rp_vintage_decks_20261202/`
- `decks/<deck>.txt`: the lists (count code # name). `decklists_20261202.html` = picture page (faces from the installed game).
- `ai/`: files ready to port (deck rows + deck rule file per deck, see "Handover").
- `tools/`: poolcheck.py (pool check / name search), run_tests.py + train.ps1 (parallel gk_check runs in bench_rpdecks, heavy
  lane), rows.py (card table rows), picpage.py, light.ps1 / probe.ps1 (light lane).
- `logs/<deck>__<config>__<test>.log`, bench CSVs `bench_rpdecks/vgsim/runs/gk_lists_<deck>_<config>.csv` (paired per list).
Research notes (sources, alternates, full play guides): shared notes folder of this session,
`side-session-notes/local_d0f49b41-.../research_{tristen,matt,hao}.md`.

## Deck picks (all 50 + 16 G zone, every card in the pool: 0 stand-ins)

| Fighter | Deck asked | Pick | Source |
|---|---|---|---|
| Tristen | Gurguit | GoldenKnight (the user's own list, recipe 297, already trained) KEPT; tournament list t_gurguit_gold only as a comparison | user / BSF 2018 Berlin 3rd team |
| Tristen | Fenrir = Genesis | Mythic Beast, Fenrir (G-BT04/007) | Hank Hwang, BCS 2017 Autumn Texas, champion |
| Tristen | Battle Sisters | G era: Battle Sister, Florentine (G-BT12/012) + Ichikishima / Stollen | Taylor Tanba, BCS 2017 Autumn Honolulu, champion |
| Tristen | Big Belly | Amazing Professor, Bigbelly (G-EB02/007), Great Nature | USER'S PICK: official recipe BSF2018_GR_3 "Fat Koalas" (Athens 3rd team); the first pick (Chicago) had 3 off-clan Bravest Peak, X-gallop |
| Matt | Blademaster | Dragonic Blademaster "Kouen" (G-BT11/007), Dragon Knight build | yuyu-tei staff list 2017-11-29 |
| Matt | Dragonic Vanquisher "SPARKING" | G-BT12/008, Thunderstrike build (Vanquisher G-BT12/Re:01) | Cardfighters Club profile 2017-09-20 |
| Matt | Altmile, brave build | Higher Deity Knight, Altmile (G-BT14/006) + Knight of Heavenly Decree | yuyu-tei staff list 2018-03-01 (G zone from 2 sources) |
| Matt | Claret Sword | Supremacy Dragon, Claret Sword Dragon Revolt (G-BT12/014) | Cardfighters Club profile 2017-09-05 |
| Hao | Luard | Dragfall, Luard (G-BT14/008) + Dragabyss, Luard, Shadow Paladin | WGP2018 Fighters Climax Tokyo 3rd (official) |
| Hao | Blush Flames | ASKED THE USER. Shown: Gold Paladin "Bluish Flame" Prominence Core (BT16/004); other reading Kouen (紅焔) is Matt's | BCF2015 Nagoya EF 2nd main 50, G zone composed |
| Hao | Blau | Mond / Galaxy / Vollmond Blaukluger + Sonne (Nova Grappler) | yuyu-tei article 2017-02-09 |
| Hao | Nubatama, hand not Dominate | Stealth Dragon, Shiranui afterimage (G-TCB01), no Dominate card | Trigger Capital blog 2017-01-15 (16th G unit Zaramerakan ours) |

Off-clan check: the only non-clan G units are Cray Elementals (Sebreeze, Blizza, Ractome, Dizmel, Agleam) and Zeroth Dragons
(Ultima, Drachma), legal in any clan deck.

## AI (ours: AI 0099 + Tristen's rules wrapper, per-deck rows + rules; no FAN AI)

Per deck: `deck_<deck>_rows.lua` (card table rows = DeckCardTbl / ComPrioList / UniquePrioList for every card, super_decks.deck_fix)
+ `deck_<deck>.lua` (VGFIX_STRIDE_SCORE by board: GB, CB, soul, own / opponent rear-guards, opponent damage, opponent hand;
VGFIX_RIDE_FIRST = the boss; VGFIX_GGUARD_AT 4) + the shared rule stack S = stride + gguard + guard_enough5 + gk_ride +
gk_guard_pg + ride_grade + stand_rested. Opponent reads: RFight.GetDamageNum / GetRearguardNum (rival functions 0x140176540 /
0x140176250, author LUA_API.md), RPosCardList.GetSize(ePosition_Hand) (count only, fair).

## FINAL (2026-12-02 evening) - shipped stacks + before / after, handover in output/rp_vintage_decks_20261202/port/HANDOVER.md

Approved numbers (commander): recipes 723-733 / AI 6723-6733; re-checked right before handover against the author's tables
on 1.8.40-T (vintage max 722) and source/mods/our_cpu_decks/data/recipes.json (max 721): no clash.
Stack = deck_<deck>_rows + deck_<deck> + S (stride gguard guard_enough5 gk_ride gk_guard_pg ride_grade stand_rested) + extras:

| AI | deck | column | extras | field before -> after | lists before -> after |
|---|---|---|---|---|---|
| 6723 | Tristen Battle Sisters | 8 | pick_fix | 45 -> 78 % | 60 -> 89 % |
| 6724 | Tristen Big Belly | 9 | gk_pick2 pick_fix | 27 -> 72 % | 36 -> 78 % |
| 6725 | Tristen Fenrir | 10 | - (research Stride plan in the deck file) | 28 -> 70 % | 44 -> 64 % |
| 6726 | Matt SPARKING | 7 | gk_pick2 pick_fix | 29 -> 92 % | 45 -> 93 % |
| 6728 | Matt Kouen | 8 | gk_pick2 gk_fill pick_fix | 30 -> 72 % | 42 -> 91 % |
| 6727 | Matt Altmile | 9 | pick_fix | 50 -> 79 % | 67 -> 85 % |
| 6729 | Matt Claret | 10 | gk_pick2 gk_fill pick_fix retire_pick | 28 -> 72 % | 42 -> 84 % |
| 6730 | Hao Nubatama | 7 | gk_pick2 gk_fill pick_fix | 37 -> 89 % | 44 -> 91 % |
| 6731 | Hao Blau | 8 | gk_pick2 pick_fix | 42 -> 75 % | 62 -> 87 % |
| 6732 | Hao Bluish Flame | 9 | gk_fill pick_fix retire_pick | 52 -> 78 % | 56 -> 75 % |
| 6733 | Hao Luard (v2 list) | 10 | ability_rules pick_fix luard_engine retire_pick | 22 -> 68 % | 38 -> 67 % |
| 6297 | Tristen GoldenKnight (installed) | 7 | PROPOSED + stand_rested + pick_fix | 76 -> 73 % (noise) | 641 -> 664 of 862 (z 2.0; stand_rested alone 671, z 3.1) |

Trap (cost me a wrong number): Windows file names ignore case - config "GK" overwrote "gk"'s csv / logs; the 6297 baseline was
re-run as "gkbase" (round 8). Round 8 also re-ran every final stack with pick_fix's discard branch limited to AbilityTarget
(advisor: "call from hand" skills come through AbilityCall_Card): identical results on all 10 decks. Watch fights re-recorded
with the final stacks (watch/index.html, 24 fights incl. GoldenKnight with the fixes; older pages with other names in the
folder are from round 2).

Before = the same list on plain AI 0099 + card rows (no Stride hook: never strides). Column 7-10 = Very Hard .. Easy by the
list test. Tristen keeps GoldenKnight (297) in column 7 = his Gurguit deck (the tournament list t_gurguit_gold scored 78 %
lists with the base stack vs GoldenKnight 74-77 % with its own: not proposed, the user's own list stays).
Open for the vgsim lead: all-zero forced Cost picks (exe = random, vgsim = fizzle); Fenrir mechanics (research section 8).

## Results (vgsim; field = 120 fights vs the install's vintage CPU decks on their own AI; lists = 862 fights vs every vintage list, paired)

| Deck | field before -> after | lists before -> after | shipped stack |
|---|---|---|---|
| Matt Kouen | 30 % -> 64 % | 42 % -> 82 % | S (round 1) |
| Matt SPARKING | 29 % -> 87 % | 45 % -> 92 % | S (round 1) |
| Matt Altmile | 50 % -> 79 % | 67 % -> 85 % | S (round 1) |
| Matt Claret | 28 % -> 60 % | 42 % -> 69 % | S (round 1) |
| Tristen Fenrir | 28 % -> 61 % | 44 % -> 66 % | S (round 1) |
| Tristen Battle Sisters | 45 % -> 80 % | 60 % -> 89 % | S (round 1) |
| Tristen Big Belly (Fat Koalas) | 27 % -> 66 % | 36 % -> 71 % | S (round 1) |
| Hao Luard | 19 % -> 62 % | 33 % -> 56 % | S (round 1) |
| Hao Bluish Flame | 52 % -> 82 % | 56 % -> 73 % | S (round 1) |
| Hao Blau | 42 % -> 69 % | 62 % -> 79 % | S (round 1) |
| Hao Nubatama (Shiranui) | 37 % -> 80 % | 44 % -> 85 % | S (round 1) |
| Tristen Gurguit tournament list (comparison only) | 31 % -> 70 % | 45 % -> 78 % | S |
| Tristen GoldenKnight (reference, 297 as shipped) | 26 % -> 76 % | 37 % -> 74 % | its plan.json 6297 |

Pools: Matt and GoldenKnight round 1 ran on 1.8.39-T, Tristen / Hao on 1.8.40-T (DZ-BT13.2.4; card ids unchanged, checked
by code with tools/remap_ids.py). Matt S and GoldenKnight are re-run on 1.8.40-T in round 2 so every pairing is one pool.

Coach (16 fights each, look-ahead vs our AI): no dominant blunder on any deck (about 3 small findings per fight). Most
common across decks: "end main phase, better call" (empty circles with cards in hand), skill used where passing was
better, search pick order. Round 2 screens the proven extra rules (gk_pick2 = search / discard picks, boost_vanguard,
then gk_fill / call_front for the empty-circle habit) on the paired 862-list test.

### Round 2-3 (paired 862-list test; z >= 2 = a real gain)

- gk_pick2 (search / discard picks when the AI weights nothing): Kouen 705 -> 763 (z 4.3), SPARKING 791 -> 803 (2.3),
  Claret 597 -> 685 (7.5), Big Belly 613 -> 664 (5.3), Blau 677 -> 754 (6.2), Nubatama 732 -> 766 (3.8); Altmile / Sisters /
  Bluish +10..17 (z 1.4-1.7, not kept); Fenrir 566 -> 496 (z -4.2: its soul / search engine wants other picks); Luard noise.
- boost_vanguard: no gain anywhere (z -2.4 .. 1.1). call_front: never fires (identical results, as on Leon 720).
- gk_fill (fill empty circles before attacking) on top: Claret 685 -> 721 (z 4.1), Nubatama 766 -> 787 (3.0), Kouen 763 -> 777
  (1.99), Bluish 631 -> 650 (1.96); others 0.
- Matt S re-run on 1.8.40-T = the same totals to the fight (705 / 791 / 737 / 597): the pool change moved nothing.

### The user's in-game findings (2026-12-02, watching Tristen's GoldenKnight 297 / AI 6297 on 1.8.40-T)

1. "why did he call Coel to there, do the AIs only know how to rush and pray": the generic AI fills front circles first
   (Coel 5000 to a front RC, back row empty). New `column_call.lua`: a main-phase booster (Boost, grade 0/1) goes to an empty
   back circle (behind the vanguard first), an attacker to an empty front circle (one with a booster behind it first).
2. "used a search effect to look for its main grade 3 then discarded it": gk_pick2 scored a grade 3 as the first card to drop
   when the hand held two. New `pick_fix.lua` (after gk_pick2): forced hand discards drop the least useful card, never the
   boss (VGFIX_RIDE_FIRST) while anything else is there, the last grade 3 / heals / sentinels last; VGFIX_RITUAL decks
   (Claret, Luard) drop grade 1s first.
3. "when using a stand trigger they don't stand a unit, they give it to an already standing unit": AI 6297 never got
   `stand_rested` (made 2026-11-24 for Leon / Harvey, after 6297 was trained). All 11 new decks have it in S.
4. "when he uses his GB2 he always calls grade 3s to the GC": Gurguit's GB2 looks at the top 4 and calls one to GC; gk_pick2
   took Gurguit / the highest grade from any deck look. pick_fix: a pick from the deck during the opponent's turn = a
   guardian -> highest shield.
Smoke test (6 fights, debug copies): pick_fix ran 56 times, column_call 26 times, 0 errors. Round 4 tests both on every deck
+ GoldenKnight (with stand_rested).
Fights to watch: `output/rp_vintage_decks_20261202/watch/index.html` (tools/watch.py: 2 per deck vs the install's CPUs).

### Round 4-6 (paired 862-list test)

- pick_fix on top of each best stack: -11 .. +7 (all |z| < 1.6) = neutral on wins; SHIPPED anyway because it removes the
  mistakes the user saw (boss discarded, grade 3s called to GC). GoldenKnight 6297 + stand_rested + pick_fix: 664 -> 664
  lists, field 91 -> 88 (noise).
- column_call v1 (all boosters back, attackers front): LOSES (Blau 754 -> 721 z -3.3, Big Belly -22, Nubatama -18, Kouen -11).
  column_call2 (booster only behind the VC / a real front unit): still loses (Big Belly 669 -> 632 z -3.3, Blau 751 -> 722
  z -2.8, rest noise). The AI boosts every time it can (debug: 26 of 26), so the loss is fewer front attackers, not unused
  boosters. NOT shipped; reported to the user as a vgsim-vs-eye conflict (vgsim opponents are greedy / CPU AIs, which do
  not punish an unboosted board like a human).
- Fenrir (combo research, research_fenrir_combo.md): fenrir_engine.lua (soul-blast picker, call-back pick, VG-last attack
  order on Ishtar / Vanargandr / Pallas turns, ride preference) + ability gates. All on: 566 -> 524 (z -2.7). Ablation from
  524: without the soul-blast picker 499 (it helps +25), without call-back 534, without attack order 532, without ride
  preference 539 (those three lose), gates 0. Picker alone on the new Stride plan 544 (z -0.9 vs the plan alone). Shipped:
  the research Stride plan (deck file v2: Stride every turn, Ishtar first, Vanargandr at 6 soul, Skoll pays alone) = field
  61 % -> 70 %, lists 566 -> 554 (z -0.9, noise). Engine rules kept in the file, switched off (VGFIX_FEN_OFF) until vgsim's
  Fenrir mechanics are verified (sent to the commander for the vgsim lead).
- Luard (research_luard_play.md): our port was wrong - the official WGP2018 page links V-series prints our pool lacks; the
  4 Darkside Trumpeter (our BT04/050 = STAND trigger) are now 4 Grim Reaper BT04/048 (crit) = STAND-IN (decks/h_luard.txt v2,
  v1 kept as h_luard_v1.txt). Javelin 15645 (our print discards a Dragfall) never pays. New luard_engine.lua (Ritual X Stride
  cost pick from the drop, Dagda before the VC, all rear-guards first on Dragstrider / Ultima turns) + ability gates.
  v2 list: none 38 % lists / 22 % field, S 62 % / 60 %, L1 (+ ability_rules + pick_fix + luard_engine) 66 % / 62 % (z 2.8).
- Luard debug: 123 Cost asks with nothing weighted per 40 fights = RETIRE costs from its own rear-guards (Dagda / Dragabyss
  ACT kind 3, Dragstrider / ritual AUTO kind 2). In the exe an all-zero pick is random, in vgsim the ability fizzles
  (reported). New retire_pick.lua (deck prefs VGFIX_RETIRE_PREF / _KEEP): round 7 tests it on every deck.

"Before" = the same list on the plain AI 0099 + card rows (no Stride hook: never strides). Think time 1.7-2.0 ms per decision
with opponents (plain 1.5).

## PACKED 2026-12-03
Commander installed all 11 decks + the 6297 fix on I: in 1.8.41-T (03:27): CPU rows for 58/59/60/62 = 17 decks, 24 AI files; generated tristen_ai texts equal ours. RP CPU decks ship in Tristen's RP DLC only (Tristen-only G sets), the testers' DLC has none. Open: the user's answer on the human-looking rules (not in 1.8.41-T); vgsim gaps with vgsim lead 2.

## Round 9-10 (2026-12-03): column rules that look human AND win

User 2026-12-03, asked "ship the human-looking rules anyway?": "were going for the best player mind that also dose win why all
the testing and learning" = keep testing until the human move also wins; ship nothing that loses.

Diagnosis (tools/diag_columns.py: the first 300 list fights, shipped stack vs + column_call2, counts from the fight logs):
- Blau: v2 moved boosters the AI had put behind a rear-guard to behind the vanguard; the boosted vanguard then attacked FIRST
  (the AI attacks boosted columns first) and Aqua Force's battle-count skills (Bustered / Victor, 4th battle) missed.
- Big Belly: grade 1s the AI sent to the front ATTACK (pumped): v2 sent them back = 1866 -> 1639 front attacks (-12 %),
  VC hits -63; opponent shield on attacks that could not hit is tiny (21 -> 9 guards): NOT a vgsim over-reward.
- column_call3 (only a booster the AI put on a FRONT circle where it cannot reach the rival VC; to the back circle with the
  most 5000 shield steps, VC column on a tie): lists = fin8 on every deck (+1 .. -1), but it never fired for GoldenKnight:
  Gold Paladin calls come from skills = FightLuaUpdate_AbilityCall_Position.
- column_call4 = v3 on both hooks (+ ReturnPosList, ties). The user's Coel case = turn-1 Forerunner (G-SD02/014 22520, 5000)
  called to LF because the rival was still a 5000 grade 0. column_floor11.lua (VGFIX_COLUMN_FLOOR = 11000: measure against a
  grade 3 vanguard, rear-guards stay all game) -> Coel to BC in 8 of 10 fights; GK attacks -14 % in that smoke test.
- TRAP: field numbers before / after 1.8.41-T do not compare: the install now has 39 vintage CPU decks (our 723-733 + 722
  among them, was about 28). New baselines fin9 / gkfin9 (round 9b): Sisters 78, Big Belly 58, SPARKING 84, Altmile 77,
  Kouen 71, Claret 70, Nubatama 87, Blau 62, Bluish 72, Luard 68, GK 75 %. cc3 field = the same within noise.
- tools/pz.py DECK A B [...] = paired z of two list CSVs (sum d / sqrt sum d^2). TRAP: list names hold commas
  ("Blue Storm Dragon, Maelstrom"), so awk -F, miscounts the CSVs; use pz.py (csv module).

### Round 10-12 results + 1.8.42-T handover (2026-12-03)
- column_call4 + column_floor11 (cc5) vs fin8: Luard +34 z 2.4, Bluish +8, GK +4, Sisters -3, Blau -5, Nubatama -5, Altmile
  -8, Claret -8, Kouen -9, SPARKING -9 (z -1.3), Big Belly -31 z -3.2. column_call5 (first turn 6000 only, cc6): SPARKING 0,
  Kouen -3, Nubatama -3, Blau -7, Big Belly -7 z -2.1.
- Commander 12:45 (user memory feedback-ai-plays-like-a-player: ship player-like rules unless z < -2): column_call2 +
  column_call4 + column_floor11 (cc7): GK 664 -> 666 z 0.1, Sisters 764 -> 757 z -0.7, Bluish 650 -> 644 z -0.5, Luard
  578 -> 605 z 1.9; Fenrir picker (Fc) 554 -> 544 z -0.9. All shipped: port/HANDOVER_1842.md to the 13.3.1 session + commander.
- TRAP: after the 12-03 restart `python` = C:\devkitPro\msys2\usr\bin\python.exe (broken); train.ps1 / light.ps1 pin
  C:\Python314. Not done: a fresh watch.py pass for other non-human moves.

## Round 13-14 (2026-12-03 afternoon): the watch pass (replacement session of e238661c)
- tools/watch.py now: the 1.8.42 stacks + Leon r720-r722 (installed recipe, AI "lua"), opponents = the author's CPUs only (not
  297 / 720-733), a text log per fight (our hand / board / CB / soul at our draw, before we end the turn, at each enemy attack),
  and `--scan N [--seed S] [--extra a+b]` = no files, counts player mistakes per fight (scan() in watch.py) -> watch/_files/scan_*.md.
  The watch folder was re-organised by someone else at 14:47 (per-deck folders, hand-made index.html): watch.py writes into
  watch/<deck>/ (other seeds into watch/<deck>/older/) and never rewrites index.html (only with --index).
- run_tests.py: deck "r720" = installed recipe 720 (GK_RECIPE), cfg "name@deckA+deckB=patches" = that stack for those decks only
  (so one lane job holds every deck's own stack). CSV gk_lists_r720_<cfg>.csv.
- Baseline v42 (round 13, pre-1.8.42-install pool) = the old cc5 / cc7 numbers to the fight (pool unchanged then): SPARKING 795,
  Blau 746, Kouen 775, Nubatama 780, Claret 715, Altmile 729, Sisters 757, Big Belly 669, Fenrir 544, Bluish 644, Luard 605,
  GK 666; Leon 720 579, 721 621, 722 652 (of 862).
- Watch: 60 fights (4 per deck, seed 77) read by four reader agents + my scan of 300 fights (seed 501). Verified blunders:
  (1) Blau Stoic Hani "you may CB1: top card to your damage zone" paid AT 5 DAMAGE = instant loss (2 of 4 Blau fights);
  Reliable Strategic Commander (Leon) has the same text. (2) G assist removes the card it just fetched (Blau stuck at grade 1 for
  7 turns), or a heal / Tahro. (3) "choose up to N of your units" picks nothing (game: all-zero up-to list = nothing, exe
  0x1401395d0): Fenrir's Ishtar paid SB3 + a G zone card for nothing 13x / 20 fights, Doom Brace SB3, Flame of Victory, Seagull,
  Nibikatabira, Kegareshinmyo, Anger-boil's stand, Bigbelly's free call. NOT a blunder: Hardrod Dracokid x64 (forced "a
  thunderstrike unit", none there). (4) GoldenKnight 6297 has no ride_grade: rode G1 on G1 twice holding three G2s.
  (5) Leon 720 rode Storm Rider, Diamantes (skill works on RC only) over two Maelstroms in 3 of 4 fights. (6) Leon burns CB on
  Cyprus "+1000" (13x / 4 fights, once 4 in a row on a booster) and Tetra-drive "+2000". (7) guard_enough5 stops at a one-trigger
  margin also at 5 damage (died with Algos in hand). (8) Stride cost paid with the WHOLE hand (Kouen T7: 6 cards incl. 2 heals for
  a G2 + G1 payment) - the 11-25 bug again in vgsim; scan kind stride_overpay added, under investigation.
- Judgement calls NOT made into rules: low-damage guarding (one reader: guards too much, another: too little), Kouen riding Jaugo
  before Kouen (Jaugo's ride retire is a real line), Claret's Tigresse search with a Claret in hand (thins + draws).
- New rules (bench_rpdecks/vgsim/ai_patches): selfkill5, gassist_keep, upto_pick (card-id table), guard_last5 (redefines
  guard_enough5's function: margin 5000 x drives at lose-1 damage), ride_boss (+ deck_r720 = Maelstrom ids, Cyprus act_no),
  save_pg (no sentinel / G guardian on a non-lethal rear-guard attack). Round 14 (after the 1.8.42-T install on I:, which held
  I: from 14:39): v42b (baseline on the new pool) / w1 = v42 + selfkill5+gassist_keep+upto_pick+guard_last5 (GK + ride_grade,
  720 + deck_r720+ride_boss) / w2 = Leon pumps / w3 = w1 + save_pg.
- TRAP: the light-lane scan crashed while the 1.8.42-T install was half done (I: had 26 vintage recipes, cards missing); the
  heavy lane waits on I: correctly. Re-run baselines after any I: install (pool may change).

### Round 14-18 results (2026-12-03 evening, pool = DZ-BT13.3.1 + 1.8.42-T on I:, baseline "v42b")
- The pool change moved the baseline +0..+4 per deck (z <= 1.4): v42b re-run was needed. CSVs bench_rpdecks/vgsim/runs/gk_lists_<deck>_<cfg>.csv.
- Ablation (round 15, each rule alone): guard_last5 = THE loser (Leon 721 -39 z -5.3, Luard -16 z -2.5: all-in on the vanguard at
  5 damage, then the rear-guards kill) -> dropped. gassist_keep -9 on 721 and Luard (z -1.9 / -1.4), selfkill5 / upto_pick /
  stride_nozero 0 there. ishtar_flip: Fenrir +34 (z 3.9) on top. upto_pick's Tetra-boil entry (the GIVEN Wave-2nd stand is asked
  by its holder, not Anger-boil): Leon 722 +24 (z 3.5). save_pg: Altmile -12 (z -1.4), others +-.
- FINAL (round 16, "f1" = one stack per deck, vs v42b): GK +74 (z 5.1), Leon 722 +65 (5.2), Blau +45 (5.2), Fenrir +36, Bluish +35,
  Sisters +34, Altmile +34, Big Belly +28, Leon 720 +26 (3.0), Claret +23, Nubatama +22, SPARKING +14, Kouen +7, Luard +3,
  Leon 721 -9 (z -1.9, all gassist_keep). HANDOVER: output/rp_vintage_decks_20261202/port/HANDOVER_1843.md (to the Commander 22:4x,
  for 1.8.43-T; ai/extra_patches.json + make_handover.py regenerated plan_entries.json / tristen_ai; 1842b copies kept).
- User 2026-12-03 ~22:30 (watching Leon): "needs to learn to multi attack ... switch positions even if they don't hit and to ride
  better: he rode the 9k VG while he had Maelstrom in his hand". Ride = ride_boss (in f1). New aqua_order.lua (VGFIX_AQUA in the deck
  file: vanguard on battle N, every unit attacks, Aqua attackers target the vanguard): 721 (vc 2, restanders first) -1 z -0.1;
  720 with the Storm Rider opener unboosted = 606 -> 477 (z -8.6): the forced first-battle swap pulls the rested grade 1 booster to
  the front and parks the grade 3 behind it, every turn. Round 18 tests 720 without the opener (aq2).
- TRAP: a Lua patch file is read again for EVERY fight (train.make_player), so editing a patch while a heavy job runs changes the
  later fights of that job (round 14's r722 w3 was mixed; re-run in 15).
- TRAP: the deleted adopt-13 session left a hand-made heavy.lock (no pid) that blocked I: after the install; the Commander removed it.
- 2026-12-04 ~00:40: Commander ported HANDOVER_1843 (port_1_8_43b.py; 6721 WITH gassist_keep) into 1.8.43-T, installing on I:
  overnight; the 6721 addendum (deck_r720 + aqua_order) rides 1.8.44-T. Round 18 aq2 (720, no opener, Maelstrom always 4th) =
  -56 vs f1 (z -4.5). aq3 (order only from 4 damage, no Storm Rider opener) was stopped mid-run at the Commander's request (it read
  I: while 1.8.43-T packed). NEXT: after "installed", tools/round19.ps1 (f2 = installed 6720 = final stack, aq3b = + deck_r720 +
  aqua_order); ship for 1.8.44 only if z > -2 vs f2; then re-record watch pages for r720 / r721 (watch.py BEST: r721 still lacks
  deck_r721 + aqua_order; after the install r72x stacks in BEST must NOT re-add what the installed AI already has).
- ai/deck_r720.lua (port copy) = VGFIX_RIDE_FIRST only (inert Cyprus ban stripped); the bench copy also has VGFIX_RULES + VGFIX_AQUA.

## Round 19 (2026-12-04, pool 1.8.43-T) + crash, session closed on the user's order
Full table + verdicts: output/rp_vintage_decks_20261202/port/HANDOVER_1844.md. f2 matched f1 on all 15 decks.
ride_keep: no change anywhere (most likely never fires). gd_trim: z > -2 except Altmile (z -2.3), sum -14. guard_take: 720 z -2.3,
sum -66, ship only on 6722 (+14). Leon 720 attack order v3: -50 (z -4.1), dropped after three losing versions.
Round 20 NOT run (new shared stride.lua baseline; bench not pulled). 6722 lacks stride.lua.
Crash 08:58 Kouen 6728: retail Common_StandTrigger throws (function_trigger.lua:736, nil SetWeight); stand_rested calls cur() without
pcall, so the error loops (3402 re-asks). Fix: pcall cur in every wrapper + weight 1 fallback.
Trap: round logs are UTF-16 (grep "== summary" never matches; use iconv). Probe scripts outside train.ps1 load the plain pool (no G sets).
