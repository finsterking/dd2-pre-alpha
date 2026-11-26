# Trigger filters are ANDed: "A or B" on a trigger never fired (2026-11-12 tester report)
Report (via the user, 3 screenshots): "Prominence Core's AUTO skill does not work at all. I've called both him and his mate through
his own and rears abilities, nothing procced it" + "this guy's [Spear-line Liberator, Marius BT16/071] act skill won't let me proc
it even with me having the 5 different rears and a CB open".

## Prominence Core BT16/004 #1 (+ S05, L05): a real bug, ours
- Row (vintage_bt16 up to 0.1.19): ONE trigger record on event 256 with filter 0x20001 = name of 17804 (Prominence Core), join 2,
  filter 1 = name of 17766 (Oath Liberator, Aglovale): meant "named Prominence Core OR Aglovale".
- Exe: trigger_filter_apply 0x1400b2510 loops the record's pairs, passes `movzx edx, word [pair+4]` (the type's LOW word) to
  record_filter_pairs 0x1400b1e20 and fails the record on the first false: every pair ANDed, the join never read. All 20 call sites
  are the trigger dispatcher's cases (incl. subject_your_other_unit 0x1402d7b10 = event 256, subject_your_unit = event 269). So
  the row asked for a card named BOTH: never fired.
- Retail never puts join 2 on a trigger filter (124 trigger filters with high half 1 = AND; 0 with 2). Retail "A or B" =
  TWO trigger records on one event, one filter each, join 2 on both: DZ-BT08/038 Argo Siren, Cephis (Tear Dragon OR Mermaid).
- Same fault: BT16/007 Wild Rush Dragon #1 and BT16/054 Zaharias #1 (event 269, drive check reveals a VC name), FC02 promo PR/0138
  Machining Tarantula mk II #1 (0x5010d grade 3). Fixed with NAMES2_TRIGGERS (bt16 hand_encodings) / NAMES_TRIGGERS (fc02
  lc_encodings): vintage_bt16 0.1.20, vintage_fc02 0.3.21 (faces re-patched), INSTALLED 2026-11-12 (user: "Install now"); vgsim cache rebuilt, oracle trigfilters 0 findings, suite OK with no skips. Built rows = Cephis' shape.
- NAMES2 / NAMES stay right for selects, costs and conditions (the query builder honours the join; retail uses both).

## Why vgsim missed it (fixed the same day)
1. engine.py `_trigger_check` ran trigger filters through `interp.filters_ok`, the SELECTOR chain (high half 2 = OR): now
   `_trig_filters_ok` = all pairs by low word (trigger_filter_apply).
2. It only tried the FIRST trigger record of an event, and `_evmap` listed an ability once per record: Cephis triggered twice off a
   Tear Dragon and never off a Mermaid. Now each ability once per event, every record tried, the first that passes wins.
3. New exe-oracle rule: `vgsim oracle trigfilters` (run_set step vgsim_exe_trigfilters) flags a trigger filter whose high half is not
   0 / 1 ("use two trigger records"). It found exactly the six rows on the installed state, 0 after the rebuild.
Tests: test_bt16.TriggerFilterJoin (Cephis both names once each, other card none, the old OR shape never fires, Prominence Core
called from the deck as itself or Aglovale gets +3000 / +1). Suite 573 OK with the rebuilt mods and on the installed state.

## Marius BT16/071: works as printed (not changed)
His ACT is {VC} only; the tester's screenshot shows him on the front-left RC (vanguard another card). vgsim: on VC with five
differently named rear-guards the ACT is offered and gives +10000; with four, or on RC, it is not offered. Ask the tester.

## Left open
- vgsim never fires event 458 ("your card stands", Cephis): the test fires it by hand.
- The author's D-PR/1451 / 1452 Zalgaugen use join 2 on a per-effect cond_filter, which no retail row does; that path was not read.
- describe flags PR/0138 "stand" (text "cannot STAND"): a wording quirk, there before.
