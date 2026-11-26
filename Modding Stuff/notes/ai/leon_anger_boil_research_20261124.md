# Leon's G deck: Blue Wave Dragon, Anger-boil Dragon (research 2026-11-24)

User 2026-11-24: "learn how Anger-boil Dragon is played so you can give leon his g deck; we want the ai to play as human
as possible" (videos, lists, articles). This note = how humans play the deck + a list from the installed pool + the
rules the AI needs. Not built, not tested: the Leon training session does that (trainer `tools/vgsim/gk_check.py`,
method `notes/ai/cpu_ai_training_method_20261124.md`).

## Sources

Read in full (auto-captions, so card names are garbled; meaning is clear):
- Combo guide "Aqua Force - Blue Wave - Plays and Combos - Pt 3 - Mid to Late Game" (youtube `ccKzWm-3slI`) - the best source for attack order.
- "Ash's Blue Wave, Anger-boil Aqua Force Deck Profile" (`Rl2kV1TEv-w`) - card-by-card reasons + an example turn.
- "Blue Wave Deck Profile - Top 4 ARG Aqua Force" (`ZwdEUHByuH0`) - a tournament list (Oklahoma City ARG, top 4).
- "Anger Boil Aqua Force - Deck Profile March 2016" (`LAOPgQ0Eqx0`) - a second list.
- Match "Neo Nectar (Ahsha) vs Aqua Force (Anger Boil)" (`CcbzXPHSZlY`, the user's example) - casual table game; shows
  ride Anger-boil -> stride Tetra-boil -> rear poke, vanguard second, restands; no list.
- Pojo card of the day (pojo.com, 2015-12-09) on Anger-boil / Tetra-boil; official card pages for the texts.

Captions saved but NOT read yet (`notes/ai/leon_anger_boil_transcripts/t_<id>.txt`): `bZE3FZm3cZQ` Tetra-boil post G-BT06
profile, `A2mSN236sAY` Blue Wave/Tetras profile, `7LCE5l-LUZw`, `YFozsaBTEDQ`, `Xj8ps-OS_dw`, `owIUvYUG-p4`,
`afCVg6BHbDk` Thavas/Anger-boil, `lT-yvKbW3BQ` + `-4kkEsa105g` (post G-BT09), `pMFtV7n3Oxs` (June 2015 stride deck),
matches `htSKY4qx4lc`, `TYZuSV0t0Gk`, `EyEr4wnUzlg`. Two match videos had no captions (`3ARSiYvbmpw`, `_NpwXdIkQjI`).
More exist: `yt-dlp "ytsearch12:<query>"` + the watch plugin with `--detail transcript --no-whisper`.

## How the deck works (Wave = "the Nth battle of this turn")

- **Anger-boil Dragon** (grade 3, the ride target). GB2, Wave 2nd only: when it attacks a vanguard, +5000 and stand one
  rear-guard, that unit +10000. Stride skill, ONLY when Tetra-boil strides on it: the vanguard +3000 and, when it attacks
  as the 2nd battle, stand up to two rear-guards, each +3000.
- **Tetra-boil Dragon** (G unit, the stride). GB2, CB1 + flip a "Blue Wave" G card: drive -1 (twin drive), and at the end
  of the 4th battle (a rear-guard's attack on a vanguard) the vanguard stands. So it attacks 2nd and 5th.
- **Foivos** (grade 2). Wave 3rd only, CB1: +2000 and stands at the end of that battle. Must be exactly the 3rd battle.
- **Tidal Assault / Magnum Assault** (grade 2): stand once per turn after attacking (Magnum: boosted, CB1, +2000).
- **Battle Siren, Stacia** (grade 1): GB1 attacks from the back row (+3000). **Dispatch Mission Seagull Soldier**
  (grade 1): on call SB1 -> another unit +3000; Wave 4+ after it boosts, returns to hand.
- **Tetra-drive Dragon**: second Blue Wave grade 3 (name for the stride skill, stride cost; its Limit Break is rarely used).
- G zone: 4 Tetra-boil; Lambros (4th battle or later: stand two rear-guards, +10000 each with 2 face-up G) as the
  finisher once both Tetra-boil turns are spent or Tetra-boil is not possible; Commander Thavas to reach GB2; a cheap
  first stride (Tidal Bore Dragon, or the Wave 3+ CB1 "retire a rear-guard" general).

## The turn a human plays (from the combo guide, minimal version = 6 attacks)

Board: Anger-boil vanguard under Tetra-boil; Foivos in front with Stacia behind it (one column); a restander
(Tidal Assault / Magnum) in the other front circle with a booster; Seagull Soldier behind the vanguard.
1. Battle 1: a rear-guard column attacks the vanguard (it does not need to hit; it only makes the vanguard's attack the 2nd).
2. Battle 2: the vanguard attacks (boosted by Seagull Soldier). Pay Tetra-boil's CB1; Anger-boil's stride skill stands
   the two rested rear-guards, +3000 each. Twin drive. Opponents usually perfect-guard THIS attack, so the drive
   triggers go to a rear-guard that still attacks, not to the vanguard.
3. Battle 3: Foivos attacks the vanguard, CB1: +2000, stands after the battle.
4. Battle 4: a rear-guard pokes the vanguard (Stacia from the back row, or the restood unit). At its end Tetra-boil stands.
5. Battle 5: the vanguard again (twin drive); all triggers to Foivos.
6. Battle 6: Foivos again.
With Seagull Soldier / Damia / Orthia in the column humans reach 7 or 8 attacks, every one at 16000+.
Without a stride (GB2 already on): rear poke first, Anger-boil 2nd (+5000, stand a rear-guard +10000), Foivos 3rd.

## What the AI must do to look human (rule candidates, in order of weight)

1. **Count battles.** The vanguard never attacks first: it attacks 2nd (Anger-boil / its stride skill are "2nd only").
   One rear-guard attack comes before it; Foivos is held for the 3rd battle; a rear-guard attack is the 4th.
2. **Stride Tetra-boil on Anger-boil** whenever GB2 is reachable and a Tetra-boil is face down; first stride of the
   game (no face-up G card) = a cheap G unit; Lambros when both Tetra-boil turns are used or the heart is not Blue Wave.
3. **Ride Anger-boil** over Tetra-drive; never re-ride a grade 3 except Tetra-drive -> Anger-boil.
4. **Board shape:** Foivos front, Stacia behind Foivos; restanders (Tidal Assault, Magnum Assault) in the other front
   circle; Seagull Soldier behind the vanguard; fill all five circles before the Tetra-boil turn.
5. **Drive triggers** go to the rear-guard that still has an attack (Foivos first), not to the vanguard, unless the
   vanguard will stand again and the opponent has no guard left.
6. **Counter Blast budget:** the big turn needs CB1 (Tetra-boil) + CB1 (Foivos) (+1 Magnum, +1 Orthia). Do not spend
   CB on small skills the turn before; Plato (perfect guard) and Supersonic Sailor turn damage face up.
7. **Main phase before attacking:** Seagull Soldier's SB1 +3000 goes to Foivos; soul-in skills (Brutal Trooper, Dagger
   Master Dracokid, Mallika) are used on the vanguard before the battle phase.
8. **Early game is a rush:** Tidal Assault attacks twice from grade 2; attack the vanguard, poke weak rear-guards
   only to raise the battle count.
9. **Hand is thin** (the profiles all say it): keep Plato for the opponent's vanguard, G guard at 4+ damage.

## Proposed list (every card checked in the installed pool, vintage ids)

Main 50 (the Top 4 ARG list, card for card):
- Grade 3 (8): 4 Blue Wave Dragon, Anger-boil Dragon G-CB02/003 (21103); 3 Blue Wave Dragon, Tetra-drive Dragon
  BT13/008 (14838); 1 Jockey of the Great Sea, Skyros G-CB02/005 (21105).
- Grade 2 (11): 4 Blue Wave Marine General, Foivos G-CB02/007 (21107); 4 Tidal Assault BT13/038 (14868);
  3 Magnum Assault G-TD04/007 (31067).
- Grade 1 (14): 4 Kelpie Rider, Nikki G-BT02/031 (20331, stride helper); 4 Ocean Keeper, Plato G-BT02/018 (20318,
  perfect guard); 3 Dispatch Mission Seagull Soldier G-CB02/031 (21131); 3 Battle Siren, Stacia G-BT02/077 (20377).
- Grade 0 (17): first vanguard Bubble Edge Dracokid BT13/040 (14870) [alternative: Blue Wave Dragon, Dagger Master
  Dracokid G-CB02/023 (21123)]; critical 6 = 4 Blue Wave Soldier, Brutal Trooper G-CB02/024 (21124) + 2 Supersonic
  Sailor BT09/062 (16661); draw 6 = 4 Battle Siren, Mallika BT13/098 (14928) + 2 Surge Breath Dracokid G-BT02/079
  (20379); heal 4 = Medical Officer of the Blue Storm Fleet G-CB02/038 (21138).

G zone, 16 (the 2016 lists had 8; filled the way GoldenKnight's is): 4 Blue Wave Marshal Dragon, Tetra-boil Dragon
G-CB02/002 (21102); 2 Marine General of Heavenly Silk, Lambros G-BT02/006 (20306); 2 Storm Dominator, Commander Thavas
G-BT09/Re:01 (22955); 1 Marine General of the Heavenly Scales, Tidal Bore Dragon G-TD04/001 (31061); 1 Marine General
of Heavenly Silk, Sokrates G-FC01/045 (20515); 1 Marine General of Heavenly Silk, Christos G-FC03/022 (22563);
1 Storm of Lament, Wailing Thavas G-BT09/002 (22822); G guardians 3 Guard Leader of Sky and Water, Flotia G-FC03/045
(22586) + 1 Blue Storm Deterrence Dragon, Ice Barrier Dragon G-BT09/021 (22841).

Not in the pool (used in some lists): Marine General of Heavenly Silk, Aristotle (the Wave 3+ "retire a rear-guard"
first stride), the "Price Shooter" grade 1, the generic Elemental G guardians (Metal Elemental, Scryew; Dark Elemental,
Dizmel), the Aqua Force G guardian the ARG list names. The list above avoids them.

## Open before building

- Do the Wave cards work in vgsim / the engine? (Anger-boil, Tetra-boil, Foivos, Stacia's back-row attack, Seagull
  Soldier's return, Tetra-boil's restand): run a few fights with `VGSIM_POOL=author VGSIM_G_TEST=1` and look for
  "NOT IMPLEMENTED"; check `vgsim/coverage.py`.
- Which recipe / AI number (Leon 69 has 720 and 721; the 8-deck CPU plan puts a G deck at Very Hard) and which pack.
- Counts are one tournament list; the March 2016 profile ran 4 Anger-boil + 3 Tetra, 4 Tidal Assault, 4 Foivos,
  4 Battle Siren, Adelaide and 5 draw / 7 critical / 4 heal: test both with the deck-variant run (`GK_DECK`).
- Rule 1 (battle counting) needs the Lua API's battle counter: `Fight.GetBattleNum()` exists (LUA_API.md).

## Checked 2026-11-24 (Leon training session, read-only)

- The list loads in vgsim with no problems (66 cards incl. the 16 G; draft file in that session's scratchpad, not a recipe).
- 6 mirror fights with the plain 0099 AI + stride + gguard: no errors, 10 Strides, 6 G guards, think 1.0 ms.
- Coverage: every ability code of the deck's cards is implemented; "inferred" (from one card's text) ones: Tetra-boil #1
  action 23, Stacia #0 (back-row attack, action 21), Skyros, Christos, Commander / Wailing Thavas, Ice Barrier, Flotia,
  Tetra-drive #2, Plato / Supersonic Sailor action 128.
- Battle counter for rule 1: `Fight.GetBattleNum()` is in vgsim's API (lua_ai.py, battles of the turn player).
- Still open: the recipe / AI number (8-deck plan: G = Very Hard slot) and the user's go.

## Built + trained 2026-11-24 (user "Yes, build it")

- Deck file `sets/fighters/leon_soryu/deck_leon_angerboil.txt` (the list above; first vanguard Bubble Edge Dracokid).
  Recipe 722 / AI 6722, Leon's CPU row column 7 (Very Hard) next to 720 / 721: `own_ai.DECKS`, `make_tristen_ai` names,
  `addon_fighters.ADDON_EXTRA` (main vintage add-on, Tristen's profile only: the G cards are only in his pack).
- Patches: `deck_leon_g_rows.lua` (card rows), `deck_leon_g.lua` (Stride choice: cheap first Stride at GB0, Tetra-boil on
  Anger-boil from GB1 + CB1, Lambros finisher, Christos last; Foivos never a Stride cost; ride Anger-boil; VGFIX_WAVE),
  `wave_order.lua` (attack order by battle number), `wave_trigger.lua` (drive triggers to a standing Foivos / front rear-guard).
- Screen (mirror /200, field /120): Stride + G guard only 101 / 50; + trained set 168 / 74; + wave_order 179 / 84;
  + boost_vanguard 175 / 74 (dropped); + gk_pick2 180 / 86; stand_rested never fires (no stand triggers in the list).
- List test 844 (paired, files `runs/gk_lists_lg_*.csv`): trained set 638 (76 %) -> + wave_order 694 (82 %), z 5.81;
  + gk_pick2 694 (z 0). Think 1.10 ms.
- Not built into a pack: both pack chains start from "Testers Install\Install - DZ-BT12.2.8 + Tester Pack 1.8.20", which went to the
  Recycle Bin at 10:15; user 2026-11-24 "No, leave it" (do not restore). Script ready: output/addon/build_1_8_25_T_and_testers.ps1
  (needs a base folder; ask the user which one).
