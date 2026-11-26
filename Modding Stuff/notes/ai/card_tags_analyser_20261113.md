# Our own card analyser: card_tags.py (2026-11-13)

User: build our own card analyser instead of extracting the DD2 Super mod's, so one CPU AI plays any deck well.
Module: `tools/vgsim/card_tags.py`. vgsim only: nothing installed in the game.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.card_tags CODE ...            tags of cards
    python -E -X utf8 -m vgsim.card_tags check               self-check
    python -E -X utf8 -m vgsim.card_tags measure N GAMES SEED P2   paired fights, old values vs new

## What it computes

**Tags per card**, read only from vgsim's own decoding:
- concepts: `describe.row_concepts`, action numbers already checked against the printed text;
- where an ability works: header circles (`engine.CIRCLE_CODES`), or, when a row has no circles, its event
  (`interp.EVENTS` 1 / 4 = VC, 2 / 19 = RC, 6 = GC).

| tag | rule | cards (of 9,996) |
|---|---|---|
| vc_score / rc_score | sum of concept weights (stand 4, critical 3, drive / retire / lock / call / draw 2, others 1) of the abilities working on VC / RC | all |
| finisher | grade 3+ unit with a VC ability that stands, adds critical or drive, retires or locks, and vc_score >= 3 | 727 |
| restand | action 17 in a non-trigger's ability: vc / rc / any by where it works | 535 |
| lock / unlock | action 242 / 247 | 58 / 18 |
| sentinel / perfect_guard | keyword 1 / grade 1 unit with shield 0 | 175 / - |
| persona, persona_ride | persona icon / action 208 | 1,423 |
| positional | header circles only front (4, 15, 16) or only back (5, 10) | 275 |
| trigger_order | blitz order, or an order with shield | 110 |
| self_retire_order | order with a retire effect and a retire cost | - |
| g_unit, booster, trigger, order, clan, name_key | from the master row | - |

Not computable from rows, so left out:
- Music: vgsim has no action, keyword or order category for it.
- The Super AI's "named units" groups: name filters are per card. `clan` and `name_key` are given as keys instead.

**AI values per deck** (`values(cards)`, same shape as `make_ai_table.rows_for`). I read in the disassembled common
files (`tools/re/luadis.py`) which way the AI uses each value:

| value | read by | direction | new rule |
|---|---|---|---|
| Ride | RidePhase_Special, VintageRideCardSelect | higher = ride | per grade, ranked by VC worth |
| NCall | SortPrioCardList (main phase call; also which copy the vintage mulligan keeps) | 0 = "Prio Zero", **never called** | G3: 20-25 by RC worth, a VC-only finisher 1 (old: 0 = never called); G2 / G1 ranked by RC worth + booster; normal and set orders 12 |
| guardPrio | GuardianCall_Special_CreateGuardianData sort | higher = guards first | least valuable copy of a grade guards first; heal triggers one lower |
| HandCost | Common_PayCostSelect | highest paid first (vintage keeps the next ride by itself) | least valuable copy discarded first; heal 1, other triggers 3 |
| PayCostRideDeck | Common_RideDeckCost | highest first | = HandCost (old: 0 everywhere = the first card) |
| prio | sorts, G assist removal | higher = more valuable | per grade, ranked by worth |
| CBCost, SBCost, Heal, RemovePrison, Skl*_prio, Commonflag | | | unchanged (1 / 1 / 1 / 0 / 1 / 0, as retail) |

The retail vintage tables (`fight_ai_var_1810`, `_0110`, `_1110`, read 2026-11-13) do call G3s (NCall 1-33), and keep
a main VC-only finisher at 0-1. The old grade-only rows never called a G3.

## Hooked up

- `super_decks.deck_fix(dk, old=False)` now uses these values.
- Player spec `lua+old` (`train.make_player`) gives the old grade-only rows, for comparisons.
- The deck_fix Lua shape is unchanged: the AI's default row stays last, and it is re-applied after TableSetInit.

## Self-check (`card_tags check`)

- Known cards: Dark Shield, Mac Lir = sentinel + perfect guard; Phantom Blaster Overlord / Dragon = finisher.
- Every tag above is found on some card.
- Over all 71,019 rows of the Super deck pool:
  - values are in range;
  - no sentinel or perfect guard is called or discarded;
  - no normal G1-G3 unit has NCall 0.
- Result: 0 problems.

## Measured (paired: same pool deck, opponent and deal; arm A `lua+old`, arm B `lua`)

| run | opponent | paired deals | old wins | new wins | lost->won | won->lost | z |
|---|---|---|---|---|---|---|---|
| seed 41, 300 vintage pool decks x 4 | a random vintage CPU deck with its own AI | 1,200 | 554 (46.2 %) | 616 (51.3 %) | 139 | 77 | **4.22** |
| seed 53, 300 other decks x 4 | greedy | 1,200 | 555 (46.2 %) | 651 (54.2 %) | 167 | 71 | **6.22** |

- No missing rows in either arm. Lua errors: 2 per arm in both, so not from this change.
- Runs: `tools/vgsim/runs/train/card_tags_lua_41_300x4`, `card_tags_greedy_53_300x4`.

## Which change carries the gain (2026-11-13, user: "measure which change gives the gain")

- Each variant is the old values with ONE part taken from card_tags (`--p1 lua+mix=PART`, parts in `super_decks.MIX`).
- They ran on the same decks, opponents and deals as the runs above (the run folders resume), so every variant is
  paired with the same old-value games.

| part | what changes | vs CPU decks (seed 41) | z | vs greedy (seed 53) | z |
|---|---|---|---|---|---|
| g3call | NCall of grade 3s only (0 -> 1 / 20-25) | 46.2 -> **51.6 %** (96 up, 31 down) | **5.77** | 46.2 -> **54.9 %** (131 up, 27 down) | **8.27** |
| call | NCall of every card (G3 + G1 / G2 ranking + orders) | 46.2 -> 50.7 % | 4.19 | 46.2 -> 53.9 % | 6.90 |
| ride | Ride column | 46.2 -> 46.1 % | -0.10 | 46.2 -> 47.4 % | 1.25 |
| guard | guardPrio | 46.2 -> 46.3 % | 0.58 | 46.2 -> 45.7 % | -1.70 |
| hand | HandCost + PayCostRideDeck | 46.2 -> 46.2 % | 0.00 | 46.2 -> 46.3 % | 0.38 |
| prio | DeckCardTbl prio | 46.2 -> 46.0 % | -0.63 | 46.2 -> 45.9 % | -1.07 |
| all (`lua`) | everything | 46.2 -> 51.3 % | 4.22 | 46.2 -> 54.2 % | 6.22 |

**The whole gain is calling grade 3s.** Everything else is noise; guard and prio lean slightly negative, but not
significantly. Head to head on the same deals, the full values vs G3 call only: 616 vs 619 wins (z -0.24) and 651 vs
659 (z -0.60), so the other parts add nothing.

Ranking G1 / G2 calls by worth does not help either: "call" is a little below "g3call", within noise.

Guard / hand / prio changed only 10-20 of 1,200 games. With the 0099 AI those tables rarely decide a game; its guard
and cost logic mostly decides on its own.

## The same fix for OUR CPU decks (2026-11-13, user: "test it first")

- `make_ai_table.rows_for` made every grade 3 row with NCall 0. That covers all 12 of our added CPU decks, in their own
  6NNN files and in the shared 0099 table: every G3 in them had NCall 0 (checked in the installed files), so none was
  ever called.
- Fix in `rows_for`: G3 call = prio - 10 (20-23).
- **INSTALLED 2026-11-13** (user OK; game closed):
  - `make_ai_table.py` with the `build_rp_fighters.py` deck list: 30 G3 rows changed, NCall 0 -> 20-22. Nothing else
    changed (checked row by row against the old table).
  - `own_ai.py build`: 12 var files changed (all the 0099-based decks); the logic files are byte-identical.
  - `quick_install.py --changed shared own_cpu_ai`: pins OK.
  - The installed overrides now read G3 NCall 20-22 for every deck. Chrono 247 keeps the retail 0098 table, untouched.
  - Backup: `output/backups/before_g3_call_20261113`.
  - Not seen in the game yet.
- Tested in vgsim with `ai_patches/g3_call.lua`. It applies the same value (G3 rows with NCall 0 get prio - 10, again
  after TableSetInit) on top of the installed files, so the trained blocks stay as they are.
- Paired run `runs/train/g3call_ours_61`: each deck plays 100 deals vs greedy and 10 deals each vs 10 random CPU
  decks of its format, the same deals with and without the fix. No Lua errors in either arm.

| deck | deals | now | with fix | lost->won | won->lost | z |
|---|---|---|---|---|---|---|
| 170 Taiji (Revengers) | 200 | 74.0 % | 80.0 % | 24 | 12 | 2.00 |
| 173 Misaki (Tsukuyomi) | 200 | 62.0 % | 67.5 % | 18 | 7 | 2.20 |
| 290 Reverse Kai (Chaos Breaker) | 200 | 72.5 % | 70.5 % | 10 | 14 | -0.82 |
| 291 Kai (Vermillion) | 200 | 57.0 % | 59.0 % | 19 | 15 | 0.69 |
| 292 Misaki (Minerva) | 200 | 72.0 % | 74.0 % | 12 | 8 | 0.89 |
| 293 Harvey (Dungaree) | 200 | 62.5 % | **76.0 %** | 33 | 6 | **4.32** |
| 296 Misaki (Yggdrasil) | 200 | 59.0 % | 65.5 % | 19 | 6 | 2.60 |
| s247 Chrono | 200 | 65.5 % | 65.0 % | 4 | 5 | -0.33 |
| s248 Matt | 200 | 60.5 % | 59.5 % | 28 | 30 | -0.26 |
| s249 Harvey (Alestiel) | 200 | 38.5 % | 42.5 % | 22 | 14 | 1.33 |
| s294 Tristen | 200 | 56.5 % | 56.0 % | 0 | 1 | -1.00 |
| s295 Hao | 200 | 72.5 % | 72.5 % | 2 | 2 | 0.00 |
| **vintage, vs greedy** | 700 | 64.6 % | 69.6 % | 63 | 28 | **3.67** |
| **vintage, vs CPU decks** | 700 | 66.6 % | 71.1 % | 72 | 40 | **3.02** |
| standard, vs greedy | 500 | 56.8 % | 55.6 % | 29 | 35 | -0.75 |
| standard, vs CPU decks | 500 | 60.6 % | 62.6 % | 27 | 17 | 1.51 |
| all | 2,400 | 62.7 % | 65.7 % | 191 | 120 | 4.03 |

What this shows:
- **Vintage gains clearly**, Harvey most of all.
- Standard is level. Few standard games change at all: Tristen and Hao flip 1-4 of 200, so their trained rules
  decide those games, not the table.
- Reverse Kai is slightly down, but not significantly.

To install (needs the user's OK; game closed):
- `make_ai_table.py` with the deck list in `build_rp_fighters.py`;
- then `own_ai.py build`;
- then `quick_install.py`.

## Limits

- Only the Super pool decks (AI 0099 + deck_fix) were measured. Our own CPU decks keep their hand-made or trained
  tables and never go through deck_fix, so this does not change them.
- Using these values for them, or for the installed fallback AI 0099 (`make_ai_table.rows_for` builds the game's
  `fight_ai_var_0099.bla`), is install-path work: it needs the user's OK first.
- Not measured separately: which change carries the gain. The likely main one is that G3s can now be called.
- Not measured: Standard pool decks.
- The tags do nothing on their own: AI 0099 has no rules that read them. They are there for future Lua rules (e.g. a
  port of the Super AI's agPlan / agReach).
