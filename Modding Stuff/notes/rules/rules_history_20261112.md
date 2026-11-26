# Vanguard rule changes, 2012 → 2025 (for an "old rules" toggle)

User 2026-11-12: "look up and read all the rule books and make a list of every change that was made" (for an Options
toggle: old rules for vintage vs the QoL changes).

Sources: 10 official English Comprehensive Rules, in `references/rules_history/` (PDF + text):

| Version | Date | Era |
|---|---|---|
| 1.10 | Dec 2012 | original |
| 1.29 | Nov 21 2014 | Legion (Legion Mate) |
| 1.36 | Apr 3 2015 | G (Stride) starts |
| 1.44.1 | Jul 1 2016 | G |
| 1.47.1 | Dec 7 2017 | G |
| 1.48.1 | Apr 2 2018 | **last G-era rulebook = the "old rules"** |
| 2.01 | Jun 1 2018 | V series starts (rules also apply to Premium) |
| 2.12 | Dec 14 2018 | V |
| 2.3 | Mar 11 2020 | V |
| 4.45 | Sep 12 2025 | D (the rules the mod's Standard side follows, also `upstream/.../rules/`) |

Missing: 1.0-1.09 (2011), the 3.x books (2020-2021, Japanese only online) and 4.46+ (404 on the site). So "between
2.3 and 4.45" below means a change happened somewhere in 2020-2025, not in a known version.

Tools: `rules_grep.py "<regex>" [versions]` shows one topic in every version (repeats print "(same as before)");
`rules_diff.py A.txt B.txt` = full rule-by-rule diff. The `diff_*_to_*.md` files are the **exhaustive** lists (every
reworded rule, every new keyword); they are noisy (two-column PDF text), this note is the reviewed summary.
The 2.x books end with an official changelog (2.01-2.3), copied into the table where it adds something.

## Gameplay rule changes (each read in the rulebook text)

| # | Rule | Old | New | When |
|---|---|---|---|---|
| 1 | Sentinel limit | no limit | at most 4 cards with Sentinel in a deck | 1.10 → 1.29 (2013-14) |
| 2 | Guard step | call any number of guardians and intercepts at once, in one action | one action at a time (call a guardian / intercept / pass), repeat until pass | 1.10 → 1.29 |
| 3 | Intercept | any front rear-guard with Intercept | only a front rear-guard that is **not being attacked** this battle | 1.10 → 1.29 |
| 4 | "Cannot be used for the rest of that turn" | — | applies even if the ability's requirement was not met | 1.29 |
| 5 | G zone, Stride step, G Assist step | — | added. G Assist: no next-grade card in hand → reveal hand, look at top 5, take a next-grade card, **remove 2 from hand AND 2 from the G zone** | 1.36 (Apr 2015) |
| 6 | [1/Turn] icon | (text "cannot be used for the rest of that turn") | icon: used up **whether or not the requirement is met** | 1.36 |
| 7 | Drive | Twin Drive = 2 checks | "drive" stat (number of checks) | 1.36 |
| 8 | No vanguard | — | no vanguard and no soul = lose | 1.44.1 |
| 9 | Rear-guard drive | — | a rear-guard that gains drive checks | 1.47.1 |
| 10 | Stand trigger | stand **one of your rear-guards** | choose **any unit**, stand it if it is a rear-guard (vanguard allowed as a target) | 1.47.1 → 1.48.1 (Apr 2018) |
| 11 | **Mulligan** | chosen cards are **shuffled into the deck**, then draw | chosen cards go to the **bottom**, draw, then shuffle (can't redraw them) | **2.01 (May/Jun 2018)** |
| 12 | **Guard grade limit** | a guardian from hand is a normal call: **grade ≤ your vanguard's** | **no grade limit** when calling to the guardian circle | **2.01** |
| 13 | **G Assist cost** | remove 2 from hand + 2 from G zone | remove **2 from hand only** | **2.01** |
| 14 | **Stride condition** | both vanguards grade 3+ | both grade 3+, **or your vanguard was grade 3+ at the start of your turn** | **2.01** |
| 15 | **[1/Turn] use** | used up even if nothing happened; standing-by AUTOs **must** be played | used up only if the game state changed; a standing-by **[1/Turn] AUTO may be dropped** without playing it | **2.01** |
| 16 | Trigger power | +5000 fixed | power printed on the icon (+10000 on V cards); Front trigger added | 2.01 |
| 17 | Imaginary Gift | — | Force / Accel / Protect (V cards) | 2.01-2.1 |
| 18 | G guardian / intercept | one card per action | "one or more" per action | 2.3 (Mar 2020) |
| 19 | Boost | rest, then add power | rest when it boosts (wording / timing) | 2.3 |
| 20 | No vanguard | no soul = lose | no **rideable** card in soul = lose | 2.3 |
| 21 | **Trigger clan check** | trigger works only if **same clan** as one of your units | any card with an icon triggers (no clan check) | between 2.3 and 4.45 (D series, 2021) |
| 22 | Ride deck | — | ride from the ride deck costs a discard; Persona Ride; over trigger (max 1); order limit; Regalis Piece (max 1) | D series |
| 23 | Stand trigger | — | the stood unit **cannot drive check** from the next battle on | between 2.3 and 4.45 |
| 24 | **Who goes first** | random | a **random player chooses** who goes first | between 2.3 and 4.45 (JP Fighter's Rules: 2024-01-19) |
| 25 | Legion | old Legion (Seek Mate, both rest, sum of power) | D-Legion added beside it (both vanguards etc.; see vgdd2-rules-reference memory) | D series |

Also from the JP Fighter's Rules page of 2018-05-01 (cmd-sg blog summary): items 11, 12, 13, 14, 15 are that one
update, in force for Premium and G regulation from **May 1 2018**; CR 2.01 is where they appear in the book.

## Never changed (2012 → 2025)

50-card deck, exactly 16 triggers, at most 4 heals, at most 4 per name; first player draws on turn 1 but cannot
attack; a tie hits; heal only if your damage ≥ opponent's; lose at 6 damage or with an empty deck; critical trigger
power and critical can go to different units; Forerunner = same clan; Lord.

## Toggle candidates (old vs new for vintage)

Pre-May-2018 ("old") vs current: **11 mulligan, 12 guard grade limit, 13 G Assist cost, 14 stride condition,
15 [1/Turn] forced / used up, 10 stand-trigger target**. Pre-G (2012-14) extra: no G Assist step at all (5), no
Sentinel limit (1, a deck rule). Not toggle material: D-only rules (21-24) never applied to vintage cards except 21.

## The toggle (decided 2026-11-12)

Options row "Vintage Rules: Old / New", Vintage fights only (Standard never changes). Room Fights use the HOST's
setting for both players (shown in the room info); CPU / story fights use your own Options setting.

**New mode** = the current official rules (CR 4.45) applied to Vintage cards:

1. Mulligan: chosen cards to the bottom, draw back to 5, then shuffle.
2. Going first: the janken winner chooses to go first or second.
3. Guarding: any grade from hand to GC (card statuses that limit guards still apply).
4. Triggers: work with no clan check.
5. G Assist: reveal hand, look at the top 5, take a next-grade card, remove 2 cards from hand.
6. Stride: both vanguards grade 3+, or yours was grade 3+ at the start of your turn.
7. [1/Turn]: used up only if the game state changed; a standing-by [1/Turn] AUTO may be skipped.
8. Stand trigger: any unit may be chosen (only a rear-guard stands); a rear-guard that drives and is stood by it
   cannot drive check from the next battle on (D rule, rare in Vintage).

**Old mode** (the default) = Vintage exactly as the game plays it now: no code, nothing changes (user 2026-11-12:
"old rules would be how vintage is now, new rules would be updated vintage to new rules").

So **New mode only has to change what the game still plays the old way**: 2 (janken winner goes first without
choosing, exe 0x14014851D), 3 (guard grade <= vanguard, exe 0x14012b41a) and 4 (same-clan triggers, exe 0x140132681).
1, 5, 6, 8 are already new in the game; 7 is left out (see Built).

Both modes: 50 cards / 16 triggers / 4 heals / 4 sentinels / 4 per name; first player draws, cannot attack turn 1;
ties hit; heal only if your damage >= opponent's; lose at 6 damage or empty deck; Forerunner same clan; trigger
power = the printed icon (+5000 on Vintage cards); no ride deck / persona ride / over triggers (Standard-only).

## Built: engine 10.6.144 (2026-11-12, NOT installed, not seen in game)

`output/engines/engine_10_6_144` (core 06240d9e, fighters 7e70c62f; self test fighters 0 failed, core only the known
"fan characters"). Source `mods/shared/native/donor_bt10_111`: new `vintrules.c`; `optrows.c` row 26 (FIGHT tab,
order 9, g_options +0x16, shows OLD / NEW); `replay.c` (setup detour calls vr_fight_setup_end, header mark);
`exfmt.c` ex_server_cb also writes `dd2fan_vrules`. All edits marked "ours v10.6.144" (watch them on the next donor
merge: optrows.c / replay.c / exfmt.c are the author's files).

NEW changes exactly three exe branches (a Vintage fight takes the Standard one): guard grade 0x14012B41A, trigger clan
0x140132681, janken choice 0x14014851D. Which setting a fight uses: online fights and live watches = the host's lobby
key (Free / Rank Fight never get one = OLD for both), replays = the recording's mark, else the player's own row.
Left out: [1/Turn] (vgsim and the exe spend it on use and let an AUTO be declined; only "used up when nothing
happened" differs: too rare to hook). vgsim: `Game.vintage_new` (tests TestVintageOldRules).

Safety choices (review 2026-11-12):
- A CPU janken winner keeps the Vintage answer (goes first) even under NEW: the Vintage CPU scripts' answer to
  FightLuaUpdate_WentSelect is unknown (compiled game Lua) and an unanswered request would stall. Humans choose.
- The lobby key is read only in rooms (lobby has room_regulation); Free / Rank Fight = OLD for both.
- **Every player in a NEW room needs engine 10.6.144+**: an older engine ignores the key and plays OLD = desync. The
  tester add-on must get this engine before testers use NEW rooms.
- Old replays: options[0x3F] was 0 in all 115 recordings checked, so they play OLD.

To install (game closed): `python -E -X utf8 tools/mod_pipeline/install_engines.py output/engines/engine_10_6_144
"vintage rules toggle"` then `quick_install.py` (the loader must be refreshed right after, see memory).

## What the exe does (checked 2026-11-12, vgre disassembly, no game launch)

The author's address map (`upstream/.../re/names.txt`, "EXTREME format" block) lists **every** reader of the fight
regulation g+0x6A4 (1 Standard, 2 Vintage). Only those places play differently in Vintage; everything else is one
rule for both formats.

| Rule | Exe | Old or new | Where |
|---|---|---|---|
| 11 Mulligan | chosen cards -> FightActReturnDeck, draw back up to 5, THEN FightActShuffle (only if any were returned) | **new** (2018) | first_hand_update 0x1400df000 states 7-11 (bottom placement inferred: drawing before the shuffle would redraw them otherwise) |
| 24 Who goes first | janken (FightActPhaseJanken); Standard: the winner is asked first / second; **Vintage: answered 0 without asking** (0x14014851D) | **old in Vintage** | 0x1400dff00 state 3, 0x1400dfd80, 0x14014851D |
| 12 Guard grade | Vintage: hand guardians **grade <= vanguard**; Standard: any grade + Blitz orders | **old in Vintage** | guard_candidates_reg 0x14012b41a |
| 13 G Assist | one pick from hand + one FightActRemoval; no G-zone pick | **new** (2 from hand) | FightGAssistStep 0x1400d96c0 (Vintage + empty ride deck only, 0x1400d974e) |
| 14 Stride | a turn-history check (0x14014f760, g+0x6b0) first, else both vanguards grade >= 3 | **new** (start-of-turn grade 3) | 0x140166c10; Vintage Stride itself is our gunits.c |
| 21 Trigger clan | Vintage: a unit of the trigger's clan must be on the field; Standard: always | **old in Vintage** | trigger_effect_clan_gate 0x140132681 |
| Forerunner | Vintage only, same clan | as printed | ride_forerunner_gate 0x14033b0ad |
| 10 Stand trigger | FightActAbilityStandTrigger 0x1400c2550 state 3 gives the stood unit status 0x8C (can_drive_check refuses it) | **new** (D rule) | both formats |
| 15 [1/Turn] | spent when it triggers / is played (vgsim mirrors it), a standing AUTO can be declined | mostly new | both formats |

vgsim (2026-11-12): now mirrors 12 and 21 (`engine.py` _guard_moves / _reveal tail, tests
`test_rules.TestVintageOldRules`; two older tests had setups that broke them, fixed). Already matched: 11, 13, 14,
stand trigger on any unit. Hunt / training numbers from before today ran without the Vintage guard grade limit
and the trigger clan check.
