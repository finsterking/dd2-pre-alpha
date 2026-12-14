# Vintage CPUs: random skill targets -> player picks (2026-12-11, bench_fieldpick)

User: "make our cpus smarter and play more player like ... every npc ... vintage". Coach round on all 16 vintage own-AI decks
(293, 297, 720-733).

## What the board said (runs/train/board_coach_1211, 210 fights)

- The two biggest counters were checked fight by fight and DROPPED as no-blunders:
  - "RG attack below the target's power": the targets really are 21000-41000 on our turn (Gurguit / Grand Ezel gain power when
    attacked); in 12 probed fights no attacker had a beatable rear-guard to swing at instead = a free swing.
  - "main ended with empty circles": a grade 2/3 non-booster kept rather than put behind with no boost = normal play.
- The real non-human habit was in the Lua reports, not the board: `took_nothing` = the AI weighted every candidate 0, so the
  exe drew a RANDOM card (cost_skipping note). 725 had 115 per 10 fights. A survey (runs/train/board_coach_1211/survey.py,
  16 decks x 8 fights, names the skill) found field targets picked at random: Kouen's +3000 blaze unit, Bustered's stands,
  Bigbelly's +4000-and-retire, Tagwoot's soul refill (its +10000 shield depends on the pick), retire / bind targets.
  G-zone costs (which face-down G unit to flip) and damage-zone picks are random too but give the same result: left alone.

## The change (bench_fieldpick)

- `ai_patches/pick_rules.lua`: new pick kinds next to "self" / "best": stand, power, spare (power + retired at end), foe,
  drop (same-name cards in the drop), high. Steep 1000/100/10 weights; only when the AI weighted nothing (unchanged gate).
- `plan.json` vintage.picks: the 18-row table (`bench_fieldpick/vgsim/runs/pick_table.json`) for all 16 AIs
  (6293, 6297, 6720-6733; 6720 keeps its BT08/093 row). Build check: ai_training.patch_block loads for all 16.
- Left out: Gelgja / Tahro (725) = owned by the Fenrir flow (fenrir_engine rule E); Accelerated Command (720, text not found);
  Mikesaburo / Coiling Duckbill / Dizmel / Bubble Edge (unclear best pick or rare).
- bench `gk_check.py` line 194: list csv goes to the running package's runs/ (cdb.HERE), not main's (bench rule).

## Numbers

- Paired board, 16 decks x 20 same-seed fights (bench runs/train/base20 vs pick20): random picks 1405 -> 1169 per 320 fights
  (-0.74 / fight, z -7.3), wins 236 -> 237 (z +0.3), board blunders 2.28 -> 2.28. Per deck random picks: 724 152->87,
  728 167->80, 726 124->102, 730 52->36, 725 220->197, 733 63->55, 729 35->30, 731 51->46, 727 55->51.
- Lists 844 (bench runs/lists_summary.txt, wins of 844, paired per list): 724 626->621 (z -0.58), 728 741->745 (+0.67),
  726 804->804 (0.00), 730 795->794 (-0.58), 725 572->579 (+1.53). No loss anywhere = PASS (player-like rule ships).
- To ship: `lane.py bench push fieldpick` (pick_rules.lua, plan.json, gk_check.py line 194), then own_ai build +
  make_tristen_ai.py (mirror into tristen_ai) + add-on build; the user does the install.
