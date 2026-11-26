# Vintage CPU AI: Kai, Reverse Kai, Ren, Misaki, Harvey (2026-11-10)

Five vintage CPU opponents got a trained AI, INSTALLED 2026-11-10 (`quick_install.py --changed shared own_cpu_ai`, game
closed, pins OK). Nothing else changed: of all AI overrides, only these five files are new (md5 compared before / after).
Nobody has seen them in the game yet.

| fighter | deck (recipe) | AI file | change |
|---|---|---|---|
| Toshiki Kai (49, KAI) | Vermillion "THE BLOOD" (691) | 6691 (own_cpu_ai) | never pay Dragon Monk, Ginkaku BT08/099 #0 or Dragonic Deathscythe BT06/019 #0; guard_enough5 |
| Reverse Kai (61) | Chaos Breaker Dragon (290) | 6290 (own_cpu_ai) | guard_enough5 |
| Ren Suzugamori (18) | Phantom Blaster Overlord (146) | 1810 (retail, override in mods/shared) | always pay Darkness Maiden, Macha BT04/002 #0 and Blaster Dark BT04/024 #1; boost_vanguard; guard_enough5 |
| Misaki Tokura (57) | Amaterasu (173) | 6173 (own_cpu_ai) | guard_enough5 |
| Harvey (62) | Dungaree "Unlimited" (293) | 6293 (own_cpu_ai) | guard_enough5 |

The rules are kept on top of what each file already had: guard_budget4 for every file, Ren's never-use Phantom Blaster
Dragon's ACT, and Kai's never-use Spark Kid Dragoon's ACT.

**guard_enough5** (new, `tools/vgsim/ai_patches/guard_enough5.lua`) stops guarding once the attack is already stopped
with one drive trigger to spare:
- For an attacking vanguard, the defender must beat the attacker + 5000. For a rear-guard, it must beat the attacker.
- The look-ahead coach found the CPU adding a perfect guard or another shield to attacks that could not hit, at 4-5
  damage with 2 cards in hand.
- The two-trigger version (`guard_enough.lua`, +10000) never changed a single fight, because the CPU already stops there.

## Win rates (vgsim, CPU AI as P1)

"Mirror" means the CPU plays its deck against vgsim's greedy player on the same deck. That is the opponent the
2026-11-07 training used. "Vs CPUs" means against the 23 vintage CPU decks, both sides on their own CPU AI, 10 fights
each. All comparisons are paired: the same shuffles with and without the change.

| fighter | mirror seed 3 before → after | mirror seed 5 before → after (z) | vs CPUs seed 5 before → after (z) |
|---|---|---|---|
| Kai 691 | 134 → 166 / 300 (44.7 → 55.3 %), rules only | 102 → 118 / 300 (34.0 → 39.3 %, z 2.00) | 148 → 157 / 230 (64.3 → 68.3 %, z 1.80) |
| Reverse Kai 290 | 214 → 228 / 300 (71.3 → 76.0 %) | 228 → 238 / 300 (76.0 → 79.3 %, z 2.50) | 147 → 151 / 220 (66.8 → 68.6 %, z 1.26) |
| Ren 146 | 204 → 223 / 300 (68.0 → 74.3 %), without guard_enough5 | 215 → 229 / 300 (71.7 → 76.3 %, z 1.72) | 146 → 167 / 220 (66.4 → 75.9 %, z 3.06) |
| Misaki 173 | 205 → 223 / 300 (68.3 → 74.3 %) | 194 → 218 / 300 (64.7 → 72.7 %, z 4.90) | 84 → 89 / 220 (38.2 → 40.5 %, z 1.51) |
| Harvey 293 | 181 → 196 / 300 (60.3 → 65.3 %) | 171 → 180 / 300 (57.0 → 60.0 %, z 2.50) | 102 → 110 / 220 (46.4 → 50.0 %, z 2.53) |

guard_enough5 alone at seed 3 (z): Ren 2.52, Misaki 3.84, Reverse Kai 3.30, Harvey 3.87, Kai 0.90. Kai keeps it
because his full set confirmed on seed 5.

## How it was trained

Script: `tools/vgsim/train_vintage5.py`. Runs are in `tools/vgsim/runs/train/v5_*`.
- `search`: the base run (300 mirror fights per deck), then rule candidates mined from it, at 30 or more offers each.
- `search2`: board patches and combinations.
- `confirm`: the kept set on seed 5, mirror and against the CPU decks.

Candidate patches are written so they merge into a `VGFIX_RULES` table the file already has. ability_rules' gates keep
the first table they saw, so a plain `VGFIX_RULES = {...}` added after them is silently ignored on 1810 / 6691.

Results of the rule search:
- **Lost clearly:** never Dungaree "Unlimited"'s cost (-31), never Chaos Breaker's AUTO (-38), Kaguya's ACT always
  (-40), never Chocolat #1 (-20).
- **No gain anywhere:** boost_g1, trigger_no_double_shield.
- **boost_vanguard:** helped Ren only.

The look-ahead coach ran on 173 / 290 / 293 (`runs/train/v5_coach_11`). Its other flags were small: "end main phase →
call", and power to the attacker on triggers.

## Checks

- Built files vs the tested patches: 200 of 200 fights identical (`VGSIM_MOD_SOURCE=1`).
- Installed files after `vgsim build-db`: 100 of 100 identical.
- Plan backup: `output/backups/plan_before_vintage5_20261110.json`.
- **Undo:** restore that plan, run `ai_training.py build` and `own_ai.py build on`, then
  `quick_install.py --changed shared own_cpu_ai`.

## What vgsim cannot tell / in-game checks

- guard_enough5 accepts losing to a double trigger at 5 damage. vgsim says this wins more because the hand is kept,
  but in the game watch for a CPU that takes its 6th damage from a two-trigger drive.
- The tester add-on carries CPU AI files: it was NOT rebuilt (the user asks for that).

---

# Misaki: three decks (later 2026-11-10)

User: "Misaki needs 2 more decks and to replace her oot with a moon build ... a goddess of the full moon tsukuyomi deck a
Omniscience Regalia, Minerva vintage deck and a Cosmic Regalia, CEO Yggdrasil deck".

Misaki's vintage CPU row (character 57) now has three decks. The lists come from the 3DS games (decks/from_games). The web
search found only partial lists, from a 2014 "Double Deck Check" blog and a 2012 Tsukuyomi post.

| slot (column) | recipe | deck file | source |
|---|---|---|---|
| hard (8) | 296 Cosmic Regalia, CEO Yggdrasil | decks/top_misaki_yggdrasil.txt | 3DS G game, Genesis Legion deck: Yggdrasil + Norn and Nyx + Hemera pairs |
| normal (9) | 292 Omniscience Regalia, Minerva | decks/top_misaki_minerva.txt | Lock On Victory "Genesis 2": Angelica, then Minerva |
| easy (10) | 173 Goddess of the Full Moon, Tsukuyomi | decks/top_misaki_tsukuyomi.txt | Ride to Victory / Lock On Victory, Misaki's anime Tsukuyomi deck; it replaces her Amaterasu deck (top_misaki_anime.txt stays on disk) |

The difficulty slots were my choice. To change them, edit DECKS in add_cpu_misaki.py.

Recipe 173 keeps its number, so it keeps own AI 6173. 292 and 296 were free in both recipe tables. Their AI files are 6292 and
6296 (own_ai.py DECKS).

## Tool changes

- add_cpu_misaki.py now handles three decks and changes her row in place, so she keeps her place on the list.
- build_rp_fighters.py runs add_cpu_misaki.py and passes the three decks to make_ai_table.py, after all the others. The
  card table without them was rebuilt byte-identical to the installed one before this change. With them it has 200 added
  rows; earlier rows are unchanged.
- make_ai_table.py has the three deck keys added.

Checked after the build:
- Only Misaki's row changed, in the fighters table and in dd2_rp_fighters' copy of it.
- Only recipes 173, 292 and 296 changed in the recipe table.
- Backups: output/backups/before_misaki_decks_20261110.

INSTALLED: quick_install --changed shared fighters dd2_rp_fighters own_cpu_ai, then own_cpu_ai again with the AI.

## AI training (vgsim, `VGSIM_V5=misaki python -E -X utf8 -m vgsim.train_vintage5 search|search2|confirm`, runs runs/train/m3_*)

- The CPU performs Legion on the Yggdrasil deck (Yggdrasil / Nyx Legion ACT every time it is offered). It rides the
  Tsukuyomi chain.
- No hook errors and no "took nothing".
- Minerva decks herself out in about 20 of 300 fights against greedy: her witches soul-charge from the deck.

| deck | kept | mirror vs greedy seed 3 | mirror seed 5 (z) | vs the 25 vintage CPU decks, seed 5 (z) |
|---|---|---|---|---|
| 173 Tsukuyomi | guard_enough5 (already in 6173 from this morning; "before" = lua:99 = without it) | 161 → 173 / 300 (z 3.21) | 165 → 177 (z 2.83) | 49 → 55 / 240 (z 2.45) |
| 292 Minerva | never pay Witch of Grapes, Grappa BT14/068 #0 (soul charge) + guard_enough5 | 200 → 218 (z 3.53) | 199 → 208 (z 1.88) | 146 → 154 / 240 (z 2.14) |
| 296 Yggdrasil | never Pray Angel EB12/016 #1's ACT (SC3 + 5000 when Legion) + guard_enough5 | 140 → 177 (z 4.27) | 135 → 167 (z 3.67) | 53 → 89 / 240 (z 4.24) |

Tested and lost or no gain:
- Tsukuyomi: no Full Moon ACT (-15), boost_vanguard, boost_g1, the guard_enough +10000 version (-12), no Chocolat #1.
- Minerva: no Angelica / Minerva costs (about -25 each).
- Yggdrasil: no Nyx #2 (-21).

The coach on Tsukuyomi flags only small things: rides where it would hold the card, and using a trigger as a guardian
instead of Chocolat.

Against the other CPU decks, Tsukuyomi wins about 23 % and Yggdrasil 37 %. They are 2011 / 2014 cards against later boss
decks, as expected for her deck list.

- Built files vs tested: 120 / 120 identical.
- Plan backup: output/backups/plan_before_misaki3_20261110.json.
