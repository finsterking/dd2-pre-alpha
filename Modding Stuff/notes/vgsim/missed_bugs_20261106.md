# Bugs the card hunt missed (user reports, 2026-11-06)

The vintage hunt on the user's 34 DD2 decks reported no card bugs. The user then named two cards from their own decks that
do not work in game. Both were missed because vgsim modelled what the cards MEAN, not what the game does with their rows.

## 1. BT15/007 + S07 Silver Thorn Dragon Empress, Venus Luquier #0: FIXED (not yet seen in game)

- User: "it soul charges but dose not let the player call from soul".
- Row (until vintage_bt15 0.1.9):
  - step 0 Soul-Charge 2;
  - step 1 select zone 0x80077, grade 6, compare 2, number 0x50022, place 4.
- Game (VGDD2.exe): zone low 0x77, the qualifier case at 0x1400b709a, never reads the select's grade (+0x20). Its X is the grade of the last history kind 0x11 card (the card returned to hand, as with Alden D-BT13/011). This card has none, so it sets q+0x5FC and nothing can be chosen. select_kind_setup 0x140311a50 case 0x22 takes X from the same place.
- Place 4 is Alden's "call each of them to RC in the same column". "Separate RC" is place 0, as retail Luquier BT07/004.
- vgsim read 0x77 as "sum <= the grade field", so the card worked in every simulated fight. The spec's `_close` had already marked it "GUESS to test", and nothing checked it.
- Fix:
  - engine 10.6.86 adds zone low 0xFD in dzbt11_e5.c: the author's 0xFA total-grade machinery with a fixed X = the select's grade;
  - the row is now zone 0x800FD, grade 6, compare 2, number 0x50022, place 0 (vintage_bt15 0.1.10, both prints);
  - self test: 0 failed.
- Check in game: up to five Pale Moon units come from the soul, the sum of their grades stays at 6 or less while picking, and each goes to a separate RC.

## 2. BT15/032 Taboo Star-vader, Rubidium #0: NOT IMPLEMENTED (known since the BT15 build)

- User: "Rubudium just does not proc at all" (screenshot, guard step against Omega Glendios).
- The row is a `_placeholder` copied from D-BT05/039#1. The BT15 note (bt15_20261105.md) listed it as text only: no retail card changes the attacked unit, so the game has no code for it.
- The hunt only watched rows that exist, so placeholders never showed up in the report. That was a reporting gap: they must be at the top.
- Same state:
  - BT15/000 "Omega" Glendios #0 (win at five locked cards);
  - BT15/031 Cold Death Dragon #0 (the opponent puts the top card of their deck face down on an RC, locked).
- The DZ-BT12 `_todo` abilities (standard) wait.
- Next: engine mechanics for the three. Rubidium is the largest: it changes the battle's attacked unit after guardians are placed. The attacked list is game+0x6b0+0x60 -> +0xbc8 (entries 0xb98, card at +0xd0, see the 0x60b check at 0x14011d3e5). The guardians' assignment and the hit / retire resolution also need it.

## 3. Engine 10.6.87 (2026-11-06, user: "Yes, start them"): two of the three placeholders done, not yet seen in game

- **Omega Glendios #0** "you win the game" is real now:
  - AUTO VC LB5, event 58 (beginning of your main phase);
  - condition: kind 7 on zone 0x10065 (your opponent's locked cards) count >= 5;
  - action 561 (winaction.c) gives the opponent the game's lost flag (fighter +0x99E0, what set_lost 0x140136720 writes) plus the end reason, and the fight ends the way a surrender does.
- **Cold Death Dragon #0**:
  - step 0: action 174 remembers the opponent's top card (0x19000E);
  - step 1: D-SS09/001's chooser-1 select lets the OPPONENT pick the RC, then action 562 (facedown.c: that placement fires no placement events = put, not called) and action 4 put it there;
  - step 2: action 242 locks "the units this ability called" (0x1F0000).
- **Zone lows 0x64 / 0x65 / 0x66** = your / your opponent's / any player's locked cards. The Яe-birth BT15/005 + S05 counted any player's (0x10066) but says "you have", so it is now 0x10064.
- Built: vintage_bt15 0.1.11, engine 10.6.87, self test 0 failed. Installed with the loader (pins OK).
- **Rubidium is still a placeholder.** Battle object so far (game+0x6B0+0x60):
  - attacked records list +0xBC8 (count +0xBD4, data +0xBE0, 0xB98 each);
  - hit flag per attacked entry +0xBF0 (count +0xBFC, data +0xC08, getter 0x14014d840; the hit events 0x1400d1350 read it);
  - pointer lists +0xC24/+0xC30;
  - +0xCD4/+0xCE0 and +0xCFC/+0xD08 = 0xBD8-byte entries {u16 key, record +8, record list +0xBA0 (count +0xBAC, data +0xBB8)}, refreshed by 0x14014e670 / 0x14014e720 with keys 1 and 6 after guardians are put (FightActPutGuardian state 3, 0x140334b10).
  - Next: which list holds the guardians per attacked unit, and where the hit check fills +0xBF0.

## 4. Engine 10.6.88: Rubidium (2026-11-06, user: "Keep going"), not yet seen in game

- **How the battle decides a hit:**
  - the damage step's hit check 0x1400d1eb0 walks the battle's attacked records (game+0x6B0+0x60, +0xBC8);
  - for each record whose card is still on a circle, it calls 0x140168ef0(attacker, defender): not "cannot be hit", and either "always hits" or power(attacker) >= power(defender);
  - it then sets the entry's hit flag (+0xC08 via 0x14014e640, its only caller).
- **How guardians count:** power 0x1401173e0 = base + additionals of kind 1 Power, 3 Boost, 4 Guard, 141 (eAdditionalKind_* names in the exe: 1 Power, 2 Critical, 3 Boost, 4 Guard, 5 Shield ...). So a guardian's shield is a Guard additional ON the guarded unit, granted by the guardian.
- **Action 563** (redirect.c):
  - refills the defender's attacked record (its vanguard's, else the first) from the chosen unit (record_fill 0x140119920, as the attack's own 0x14014dc80 builds the list);
  - copies every Guard additional of the defender's other attacked units into the chosen unit's list (granter, value and duration kept);
  - sets the originals to kind 0, as the cannot-be-hit nullify does.
- **Rubidium BT15/032 #0:**
  - Perfect Guard BT01/011#1 frame (event 6 placed on GC) + D-BT01/051's [Retire this unit] cost;
  - condition: VC named Omega Glendios (kind 5 on 0x20001, filter 1 = card 17600);
  - choose your RC with Я (filter 2 = part 273); action 563.
- **Build:** vintage_bt15 0.1.12, engine 10.6.88, self test 0 failed.
- **Check in game:**
  - the attack battles the chosen rear-guard: a hit retires it, and no damage check;
  - the remaining guardians' shields count for it;
  - the attack arrow still points at the vanguard (not redrawn);
  - nothing crashes at the end of the battle (the guardians retire, their moved additionals expire).

## 5. BT15/014 + S10 Dragonic Burnout #0: FIXED in vintage_bt15 0.1.13 (not yet seen in game)

- **User report:** "puts the overlord back. But does not then ask to pay a cost of Soul Blast 1. So I cant retire anything".
- **Cause:** step 1 ("If you put a card on the bottom of your deck this way, you may pay the cost [SB1] ... retire") used condition kind 45, copied from D-LBT04/007#1. Kind 45 is the game's "if you CALLED a card":
  - 65 of 83 retail uses follow a call (action 4);
  - DZ-BT03/037 #1 uses it after an action 41 step, but for its call two steps before.
  - Burnout calls nothing, so step 1 never ran.
- **Fix:** kind 28 + flags 0x10000, exactly as retail DZ-LBT01/023 #0 ("you may put it on the bottom of the deck. If you put a card, [EB3], and draw a card").
- **Same mistake elsewhere:** checked every mod row for kind 45 without an earlier call; there are none.

## What changed in the hunt

vgsim must mirror the game and our engine exactly (user: "the simulator needs to match the game and mod code perfeclty it needs to mirror eveything about it"). The vgsim session is doing a mirror audit:
- every code a vintage mod row uses gets its source: an exe address, an engine hook, or UNVERIFIED;
- every UNVERIFIED code is checked in the exe;
- mod-only shapes and spec `_close` GUESS notes are listed as suspects;
- placeholders and text-only abilities are listed at the top of the report.
See feedback memory "hunts model the game, not the text".
