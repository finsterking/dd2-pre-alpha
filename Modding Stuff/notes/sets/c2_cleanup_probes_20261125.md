# C2 cleanup probes 2026-11-25 (c2-checker): the 3 "never completed" rows

Result: 3 x WORKS, their rows unchanged. G-BT05 was rebuilt as 0.1.11 for section 2 (the commander's extra BT05 jobs). Checked by the tools (vgsim only, `VGSIM_G_TEST=1`, test mods
vintage_g_bt05 + vintage_g_td08). Nothing installed.

These 3 rows were on the 2026-11-19/20 recheck list (`output/c2_checker/recheck_20261119_night.md`) after the hunt decks started
with 4 Heal triggers. In the same table they already completed in the rerun after the hunt player fix (players.py, 11-20). The
status board line for G-TD08 ("019 #0 never completes") is out of date.

- Probe: `output/c2_checker/scripts/c2_never_probe.py` (run: `tools> ..\output\c2_checker\scripts\c2c_run.ps1 <probe>` = light
  lane + G test env). Output: `output/c2_checker/c2_never_probe_20261125.txt`, 22 checks, 0 failed.
- Fight counts: `output/c2_checker/scripts/rowcounts.py` over the latest hunt files.
  - G-BT05 0.1.10: fights 2026-11-22 00:40 (build 11-21 23:46 = current), 7200 fights / 0 crashes.
  - G-TD08 0.1.0: rerun TODAY on the current build (`output/c2_checker/g_td08_..._vgsim_20261125_1741.log`, run
    `output/vgsim/g_td08_..._vgsim/runs/20261125_174127`): 600 fights / 0 crashes, coverage 27/27, negatives 3 / 0 failed,
    0 new findings. The 11-20 07:20 rebuild had "0 specs changed"; counts are the same as the 11-20 00:52 run.
  - Neither row is on either run's "never completed" list (G-BT05: 10 other rows, G-TD08: only 006 #0 Colombard).
- Old text: none of the 3 cards has an errata / old-text scan.

| row | audit verdict | probe verdict | what the probe checked | changed | version | fights / crashes (latest run) |
|---|---|---|---|---|---|---|
| G-BT05/067 #0 Brawler, Streetfight Dragon (ACT {RC}) | ok (#1 ok) | WORKS | Brawler VG (BT16/005) + Foot Brawler Teiroc + a non-Brawler grade 1 on RC: ACT offered; select offers Teiroc only (not the non-Brawler, not itself); cost = this unit to the top of the deck, then the deck IS shuffled (Streetfight ended 6th of 41); Teiroc gets granted #1; VG hit (event 40) -> Teiroc +3000 (9000 -> 12000). Non-Brawler VG: ACT not offered | nothing | rows unchanged; set now 0.1.11, probe rerun 22/22 OK | 0.1.11: 7200 / 0, offered 184, completed 158; granted #1 completed 14 |
| G-BT05/103 #0 Steam Battler, Ur-Watar (AUTO GB1) | ok (condition not met on the audit board) | WORKS | GB1, bound from RC: fires, cost = this card bind -> deck bottom, draw 2, return 1 (hand +1, deck size kept), deck shuffled. Answer "no" to the cost: nothing paid, nothing drawn. GB0: no fire. Bound from hand: condition 1074 stops it, nothing paid | nothing | rows unchanged; set now 0.1.11 | 0.1.11: 7200 / 0, triggered 25, completed 25 |
| G-TD08/019 #0 Graham the Ghostie (ACT {RC}) | ok | WORKS | cost = this unit to soul (soul +1); chosen VG +3000, chosen RG +3000 | nothing | 0.1.0 (unchanged) | 600 / 0 (today): offered 470, completed 457 |

Why the old runs said "never": the "not in its zone" counts (103538 / 14066) are the move list asking every copy in hand / drop,
not a failure; the hunt player just never chose these ACTs before the players.py fix. Ur-Watar needs a Gear Chronicle
rear-guard bound at GB1, which is a rare board (27 times in 7200 fights).

For A (verdict wording, no row change made):
- 067 #0: the printed text lets you pay the cost without a Brawler vanguard (the "if" is checked on resolution); our row
  gates the ACT on that condition, so it is not offered then. Same as the Super mod row; harmless (paying for nothing).
  Suggest the verdict "ok" becomes INEXACT with that reason. Not fixed: the shape would need the condition on the effects
  instead of the step; not worth a rebuild unless A wants exact.
- 067 #0: in fights 141 of the 158 uses paid the cost with no other Brawler rear-guard ("every effect found nothing"):
  that is the hunt AI using a cost-only ACT, not the row (probe A2: with no target the cost is paid and the deck is still shuffled).

## 2. G-BT05 0.1.11 (commander, 2026-11-25): data-only rows + 054#1 Oracle label

Source: `notes/sets/c2_inexact_by_piece_20261125.md` section A (BT05 rows) + "Lost label". Edits are in
`sets/g_bt05_moonlit_dragonfang/_data/hand_encodings.py` (the card files are regenerated from it by apply_hand: editing the
card json alone is undone by the build). Built `run_set.py g_bt05_moonlit_dragonfang 0.1.11 --only build` (output/test_mods,
nothing installed): `output/c2_checker/g_bt05_moonlit_dragonfang_build_20261125_1859.log`.
Probe: `output/c2_checker/scripts/c2_bt05_a_probe.py`, before = `c2_bt05_a_probe_before.txt` (8 failed: Oracle, Leslie,
Bicorn), after = `c2_bt05_a_probe_0111.txt` 24 checks / 0 failed. Audit records rerun (all 6 clans, 19:14) and the 5 verdicts
updated in `_data/audit_verdicts.json` (only these 5 were re-reviewed: the other verdicts are still the 11-17 review).

| row | was | verdict | change | probe (0.1.11) | fights (0.1.11, 7200 / 0 crashes) |
|---|---|---|---|---|---|
| 054 #1 Magical Calico (Oracle ACT) | no label; BROKEN: the 2 cards the opponent sent to the drop also went to hand | row fixed; label INEXACT (narrow: exe side of filter 913 on 0x1E unverified) | s2 hand effect on 0x1E gets target filter 913 value 0 (not chosen in s1 select 0) + target_filters 1 (the FC03/014 pattern) | 3 revealed -> 2 drop, 1 hand; opponent gets 2 picks, no stop; hand 4: not offered | offered 744, completed 92 |
| 086 #0 Nightmare Doll, Leslie | INEXACT: event 427 (only by your card's ability) | exact | event 916 (E16: your RG into soul, any cause) + filter 1 = Alice's name; 908 dropped | stands on a rule move AND an ability move of Alice from RC; not from hand, not for a non-Alice | triggered 24, completed 24 |
| 088 #1 Dreaming Bicorn | INEXACT: 427 + 0x103 + 908 | exact | event 916 + 0x103 (another card), no filters | GB1 other RG into soul: pays itself, VG + RG +3000; GB0 no; itself no | triggered 1253, completed 670 (583 = cost gone: Bicorn left RC first, e.g. two Bicorns) |
| 004 #1 / S02 #1 Globe Magus | INEXACT label, rows unchanged | relabel exact | none | fires once on its Stride, a call, a drive check, a damage check (#2); not RC->RC, not the opponent's call; non-Magus heart: no look | 004 #1 completed 6256; #2 never (G unit is off VC on your damage checks) |
| 090 #0 Prankster Girl | INEXACT (events 212 / 264) | kept INEXACT | none: events 958 / 959 exist but are OFF (crash 11-22, GC1_SOUL_EVENTS_ON) = commander's call | - | - |

Set run 0.1.11: 7200 fights / 0 crashes, coverage 218/218, negatives 28 / 0 failed, never completed 10 (0 new, the same
10 as 11-22), scenario 16 flagged (0 new, 4 gone). `output/c2_checker/g_bt05_moonlit_dragonfang_vgsim_20261125_1905.log`.
BT05 INEXACT labels now (tools/missing_effects.py = the gate's gap_kinds, `output/c2_checker/missing_effects_20261125.txt`):
040, 007 + S05 (P7), 029 (P6), 054 #1 (exe check below), 090 (above) = 6 (was 9 + 054 unlabelled).

For g-engine: 054 #1 is a new shape for the exe check (`vgsim_shapes` UNSEEN: action 10, target 0x1E, target filter 913).
vgsim runs it right; the exe side is the same 913 filter path as G-FC03/014 but on the revealed list. Label stays INEXACT
until g-engine confirms the exe applies an effect target filter on 0x1E. Checked: FC03/014 #1 and 019 #1 compile with their
filter count fields set (target_filters 1 / filters 1), so the count-field trap I hit on the first 054 build is not there.

2026-11-26: g-engine built G-BT05 0.1.12 (P7: only 007 + S05 changed). The next BT05 build of mine starts at **0.1.13**.
The engorged / successful marker kind-0 fix (found in G-BT10) is in g-engine's TCB01 / TCB02 / FC03; Fullfire Elk + Erasmo are on its list.
