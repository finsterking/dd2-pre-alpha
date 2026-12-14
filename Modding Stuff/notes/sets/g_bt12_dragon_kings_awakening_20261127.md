# G-BT12 Dragon King's Awakening = mod vintage_g_bt12 0.1.2 (C3 builder A, 2026-11-27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_bt12. Folder sets/g_bt12_dragon_kings_awakening. Checked by the tools only.
118 card files, 245 ability rows. Ids: mains from 24751, SP from 24870. Re:01 = G-BT02/004, Re:02 = G-CHB01/017. Reprints of
cards we build: 033 / 042 / 045 / 079 (reprints.py). Clans: Narukami, Nubatama, Oracle Think Tank, Shadow Paladin, Gear
Chronicle, Neo Nectar, Cray Elemental.

## How it is built
- Super rows + 185 hand encodings. Name parts: no new ones (Tsukuyomi 427 etc. reused). Name-part check 0 findings after
  one test not-list line: 098 "Mutual Love Maiden, Vallila" (JP 相愛の乙女 holds no ラブ).
- **Afterimage** (Nubatama 037 / 070 / 072 / 073 / 075 #0) = gc1.c test event 914 ("a card is put into your opponent's hand
  from their bind zone"), as imported. Fights: 175 / 67 / 38 / 39 / 172 completed.
- Dominate = event 302 (a dominated unit attacks): 016 #1 / 035 #0 / 036 #1 with "during your turn" (their 369 count 4 = 1011).
  Fights: 244 / 488 / 969 completed.
- Per-count CONT power = gc1.c 918 (026 #1 per hand card: forced board 9000 -> 18000; 087 #0 per face-up G-zone card).
- Bloom 095 / 099 / 103 = event 64 + filter 1 own id (as G-BT06), GB1 keyword 15.
- 088 #0 / 004 #2: their 914 = retail action 281 amount 0. 065 #0 / 067 #1: "retired by your card's effect or cost" has no piece
  (any retire from RC, INEXACT).
- 20 text rows + 5 hidden text rows where no piece exists (list below).
- **0.1.1: 051 #1** (ACT from hand, "ride Tsukuyomi as STAND"): the Super row had action 29 (call as REST) on its mode-0xc select
  (check_refs refused it: "calls a card without choosing a circle"). Now retail ride action 132 (as DZ-BT02/016 #1). Audit: rides
  Goddess of the Crescent Moon, Tsukuyomi. Fights: 12 completed.
- **0.1.2: 050 #0** (Haruzuki, discarded for the Stride cost, "a card with Tsukuyomi on your VC or in your soul"): their VC zone
  0x20001 is the vanguard only (the G unit after the Stride), so it never held (729 / 729 cancelled in the 0.1.1 fights).
  Now 0x360006 (any card on the VC circle, the heart too; exe query zone 14). Their OR join (count_compare high 2) kept.

## Audit (audit_lines.py, VGSIM_G_TEST=1): 245 rows = 208 ok / 37 INEXACT
001 #1, 003 #1, 004 #2, 005 #1, 009 #1, 010 #1, 011 #0, 014 #0, 017 #1, 018 #0, 020 #1, 021 #0, 022 #0, 023 #1, 043 #0, 044 #0,
046 #1, 048 #2, 065 #0, 066 #0, 067 #1, 074 #0, 080 #0, 082 #1, 094 #0, 095 #1, 099 #1, 103 #0, 104 #0 (+ SP / Re: copies).
Labels in sets/.../_data/audit_verdicts.json.

## Fights (run_set --only vgsim --no-legion -n 300)
- 0.1.0: 22 decks, 6600 fights, 0 crashes, 245 / 245, negatives 23 / 0 failed; check_refs FAIL on 051 #1 (above).
- 0.1.1: 22 decks, 6600 fights, 0 crashes, coverage 245 / 245, negatives 23 / 0 failed, row checks 0, never completed 11.
- **0.1.2: 22 decks, 6600 fights, 0 crashes, coverage 245 / 245, negatives 23 / 0 failed, row checks 0, name parts 0, never
  completed 11, check_refs OK.**
- 050 #0 still 729 / 729 cancelled in 0.1.2: the generated Oracle decks (gen v3_1-3) hold Haruzuki but NO Tsukuyomi card at all
  (deck content). Probe output/c3_builder_a/scripts/bt12_050_probe.py: the condition list is True with Tsukuyomi as the
  vanguard and, since 0.1.2, also as the heart under a G unit (0.1.1: False there).
- Unknown codes = "delayed row held by a card that moved since: not run": the targets had already left their circles. Harmless.
- Never completed (0.1.1 / 0.1.2): 031 #1 / 044 #1 (Limit Break / Chronofang VG gates), 050 #0 (no Tsukuyomi in its decks), 057, 068, 082, 102,
  103 (Bloom: a same-name unit called while this one is on RC), Re:02 #2, S02 #1 / #2 (SP prints not in the decks).
- Text gate FAIL: 26 unparked text rows (board post + g_parked_abilities.json needed).
- **Header keyword > 34 (not 45): 17 rows (64: 7, 65: 5, 61 Oracle: 4, 52 Bloom: 1).** vgsim keyword gate: OPEN (G test engine).

## For g-engine
- "retired from RC by your card's effect or cost" (065 / 067, their 802 count 9).
- Bloom from GC (095 / 099 / 103: event 64 = RC only).
- "cannot call G guardians" (004 #2, their 935).
- Text rows: per-count effects (001 / 003 / 005 / 010 / 017 / 020 / 023 / 080: their 905 / 912 / 938 / 808), "same name as any
  of your units" (011), reveal until two grade 1 (014), "attacked or chosen by an opponent's card effect" (018), bind face up and
  compare grade (022), "if none were put" (043, their 808 41), "bound face up not from your deck" (044), "put face up into the G
  zone -> face down" (046, their sub-event 18), "other units with that name" (048), alternative Stride cost (066), opponent
  discards when your hand is smaller (074, not in the Super pool), "if your opponent could not bind" (082), "your opponent
  shuffles by their own card" (104, their sub-event 17); hidden rows 009 / 010 / 018 / 021 / 045.

## 0.1.3 (2026-11-27, template re-import)
- import_super.py = the current template (old copy .bak). **017 #1 (number 963 + heart-card conditions) and 080 #0 (number 959)**
  come from g-engine's per-count data now (text rows + parks removed): forced board 017 makes the opponent retire two rear-guards,
  080 gives +3000 to as many units as the opponent's bind zone; fights 435 / 183 completed.
- The map_905_gzone bug (011 / 023 / S09, amount2 -6) never reached a build: those rows were my text rows (still parked).
- 014 / S10 stay parked: filter 913 IS is not provable there (their 'not chosen in step 2' is used by a step-3 select after step 2's
  own select; the template's chosen_step_filter refuses it), plus their 938 count store. Park reason updated.
- 051 #1 'a Godhawk, Ichibyoshi on your VC' keeps 0x20001 (the template's heart fix leaves the no-soul form): Ichibyoshi is grade 1,
  never a Stride heart, and the ability rides over it (needs the vanguard itself), as G-TCB02/054.
- **0.1.3: 22 decks, 6600 fights, 0 crashes, coverage 245 / 245, negatives 23 / 0 failed, row checks 0, name parts 0, check_refs OK,
  never completed 11, text gate 0 unparked (24 parked).** Audit 245 = 210 ok / 35 INEXACT.
