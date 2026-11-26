# vgsim card checks, 2026-11-07: every vintage card

**Update (2026-11-07, later): all approximations fixed, engine 10.6.91 installed.** Every vintage ability now passes:
scenario 1378 abilities, 0 flagged (your decks: 471, 0 flagged); negative 333 checks, 0 failed. Installed: engine
10.6.91 (core 249ce6db, fighters 27284952; self test fighters 0 failed, core only the known fan-characters check),
vintage_bt13 0.1.14, vintage_bt14 0.1.15, vintage_bt15 0.1.16. None seen in the game yet. See "Fixed" at the end.

Card data: installed mods as of 2026-11-07 08:39 (vintage_bt15 0.1.15, engine 10.6.89). vgsim's card cache rebuilt
first (9224 cards).

## What ran

| Check | What it does | Result |
|---|---|---|
| **Scenario (does it work?)** | Every ability of every vintage mod card is forced on a board set up to meet its conditions, and the outcome is compared with the printed text. | 1378 abilities: 987 resolved, 371 continuous checked. **4 flagged, all documented approximations** (below). 18 could not be set up (below). |
| **Negative (does it stay quiet?)** | One printed requirement is broken and the ability must NOT happen: one damage short of its Limit Break; a vanguard of another clan for "if you have a <<clan>> vanguard"; the unit placed from the wrong zone ("from your deck"); a unit the trigger does not name. Each placement check first makes sure the right placement does trigger it. | 331 checks on 312 abilities: **0 failed**. Validated on Alfred BT15/003: the installed row passes; his old event-64 row fails "placed from the hand instead of the deck: triggered", as the user saw in game. |
| **Shape check (text against row)** | "If you did" conditions need an earlier step that does it; "placed on {RC} from your X" needs a from-X event; printed {LB:N} needs the Limit Break gate; printed {1/Turn} needs the 1/Turn flag; printed {{VC}} / {{RC}} must match the row's circle. | **No vintage hits.** Standard, for later: DZ-BT09/EX01 #1 (printed 1/Turn, no flag), DZ-BT11/118 #0 (condition 284 with no producing step), DZ-BT12/073 #0 (condition 58 always true). |
| Your 34 decks | the scenario on the 471 abilities of the mod cards in them | 2 flagged: BT13/050 #0 and BT14/004 #1 (approximations). |

## The flagged abilities: approximations already written down in their specs

| Card | What the row does instead of the text |
|---|---|
| BT13/050 #0 Stealth Dragon, Kokujyo | The game has no "a card is put into the bind zone" event: +2000 per bound card while they are there on your turn (max +8000), also for cards bound earlier. |
| BT14/004 + S04 #1 Sunlight Goddess, Yatagarasu | Every Genesis guardian goes to the soul (the card: one per battle). |
| BT15/016 #0 Star-vader, Freezeray Dragon | No "a card was locked" event: +3000 while any card is locked on your turn, not +3000 per lock. |

EB07/005 #0 Battle Sister, Cocotte works in vgsim (its spec still marks the "[CB1 of a Battle Sister card]" cost
filter as a GUESS to check once in game).

**Checked in the game's code (2026-11-07): BT12/004 + S04 Dungaree "Unlimited" #0 works.** Its cost "bind the top
card of your deck" (cost type 9 on zone 0x19) is used by no retail card, so it was read from VGDD2.exe:
- the cost's choices come from the cost's own zone (cost_req_candidates 0x1402dcd80 adds a zone only for damage,
  soul and energy costs), so the top card of the deck, exactly as for the retail "top cards into the drop zone" cost
  (BT02/003#0, same entry shape: "grade" = how many cards); cost_req_flags 0x1402dea80 treats types 9 and 12 alike;
- the payment: cost type 9 -> pay kind 9 (0x1402ddfb0) -> 0x14031f9a0, which builds a FightActBind, the act that 13
  retail effects use to bind cards straight from the deck top (BT08/008 #2, D-LBT01/002 ...).
vgsim now pays it the same way, and the ability works as printed (CB2 + bind, retire, +2000 per bound card).

**Confirmed bug, low priority: BT14/003 + S03 Grand Ezel Scissors #0.** "Unlock all of your locked cards" selects
zone 0x10066, which in the game is any player's locked cards (exe 0x1400b7d71). In vgsim with one of the opponent's
rear-guards locked, it unlocked both yours and the opponent's. It only matters when the opponent has a locked card
during your turn (one you locked this turn). Fix: zone 0x10064 (your locked cards, exe 0x1400b7d49), as The Яe-birth
BT15/005 got in 0.1.11; it lives in sets/bt14/_data/hand_encodings.py (BT14/003, line ~241).

## vgsim fixes found on the way (the game supports these, vgsim did not)

- Cost type 12 "put into the drop zone" from the soul, bind zone, order zone, this card (retail BT07/039#1,
  DZ-BT07/136#1, BT08/048#0); only the deck top was handled. EB07/015 LuLu #1 now draws.
- Action 288 "+power for each card of its clan in your soul" in an ACT (retail BT07/005#0); vgsim only had it in a
  CONT. BT12/007 Amon now gets the power.
- Action 71 "cannot intercept" in a CONT (retail BT02/006#0). BT11/010 now applies it.
- Cost type 9 (bind) from the deck top: INFERRED (mod-only shape, above).
- The scenario tester queued an ability twice when the game's trigger check passed (abilities paid their cost twice).

## Not checked yet (the tester cannot set the board up for these)

BT10/023 #0, BT10/067 #1, BT10/101 #1, BT11/001 #0, BT11/S12 #0, BT12/067 #1, BT13/029 #0 (own power 13000+ at the
attack step), BT13/061 #0 (vanguard drive check reveals a grade 3), BT14/004 + S04 #0 (SB9), BT14/031 #0 (battle
opponent's power), BT14/049 #1, BT15/037 #0 (battle number), EB07/002 + S02 #1 (hand size), EB09/001 + S01 #2 (only
during a battle), EB09/020 #1 (no booster), TD08/012 #0, TD12/002 #0 (own power 14000+). They still play in the hunts.

## Rerun

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim build-db          # after every install
    python -E -X utf8 -c "import pathlib; from vgsim import scenario as S; S.run_all(None, False, pathlib.Path('vgsim/runs/scenario_vintage.json')); S.run_negatives(None, False, pathlib.Path('vgsim/runs/scenario_negative_vintage.json'))"

`scenario.run_all(only, mine, out)` (positive) and `scenario.run_negatives(only, mine, out)` (negative); mine=False
= every vintage mod card. About 30 s each. The shape check is `bugreport.row_checks()` (in the bug report).

## Fixed (2026-11-07, user: "these need to be fixed as well ... since we're doing engine work")

| Card | Now | How |
|---|---|---|
| BT13/050 #0 Stealth Dragon, Kokujyo (Dragon Empire / Nubatama, G2) | +2000 for each of the opponent's cards put into the bind zone during your turn, as printed | new engine event 900 (oppbind.c: fired from the original author's bind hook for every bound card, to the turn player when the card is the opponent's; any card, any cause, costs included); row BT02/015#0 frame on event 900 (vintage_bt13 0.1.14) |
| BT13/035 #1 Earnest Star-vader, Selenium (Star Gate / Link Joker, G0) | AUTO: when your opponent's rear-guard is locked by your card's effect, you may return this unit to hand | the author's existing event 590 (bt12_e1.c), "may" flag (was an ACT approximation) |
| BT15/016 #0 Star-vader, Freezeray Dragon (Star Gate / Link Joker, G3) | +3000 for each lock, as printed | event 590, AUTO on VC with LB4 (vintage_bt15 0.1.16) |
| BT14/004 + S04 #1 Sunlight Goddess, Yatagarasu (United Sanctuary / Genesis, G3) | one Genesis guardian per battle goes to the soul | new engine condition 1063 / action 904 (oncebattle.c: "slot N of this player used in this battle", keyed by turn and the game's battle number hist+0xD78); the row given to the guardians checks 1063 and marks 904 before it moves the card (vintage_bt14 0.1.15) |
| BT14/003 + S03 #0 Salvation Lion, Grand Ezel Scissors (United Sanctuary / Gold Paladin, G3) | unlocks only your own locked cards | zone 0x10064 (vintage_bt14 0.1.14) |
| BT12/004 + S04 #0 Demon Conquering Dragon, Dungaree "Unlimited" (Dragon Empire / Narukami, G3) | no change needed | the bind cost works by the game's code (above) |
| EB07/005 #0 Battle Sister, Cocotte (United Sanctuary / Oracle Think Tank, G2) | no change needed | a filtered Counter Blast takes the same code path as a filtered Soul Blast (code-verified with BT10 on 2026-10-26); no retail card uses one, so check once in game |

Pipeline fix on the way: tools/mod_pipeline/add_deck.py gave a re-added trial deck "max id + 1", which went past 299 once
TD14 took 299, so BT13's quick_fix stopped after build_mods (the BT13 pack / TD13 deck steps did not run; BT14 / BT15
installs in between saw that state). A re-added deck now keeps its own recipe id (TD13 stays 297); BT13 was rebuilt
and installed complete.

vgsim mirrors all of it (engine 10.6.91+): event 900 on every bind of the opponent's card during your turn, condition
1063 / action 904, and a card that leaves GC is checked with the rows a CONT gave it there (the game checks a card that
just left the field as it was there; event 47). Tests: test_engine_10_6_91_kokujyo_opponent_card_bound,
test_engine_590_freezeray_and_stealth_dragon, test_engine_10_6_91_yatagarasu_one_guardian_per_battle,
test_grand_ezel_unlocks_only_your_cards.

**Check in the game:** Kokujyo +2000 per opponent's card bound in your turn; Freezeray +3000 per lock; Selenium
BT13/035 offers to return to hand when you lock an opponent's rear-guard; Yatagarasu: guard with two Genesis cards,
only one goes to the soul; Grand Ezel leaves the opponent's locked cards locked.
