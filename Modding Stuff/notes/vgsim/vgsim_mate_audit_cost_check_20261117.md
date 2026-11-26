# vgsim: Legion mate audit + cost legality check (2026-11-17)

Why: The End as The X's Legion mate never got its "when this unit's attack hits" (fixed in engine 10.6.196), and vgsim
missed it. vgsim copies the engine (same gaps), the set audits read one card's rows at a time, coverage counts an ability
once anywhere, and force.py queues an AUTO with the card as subject anyway. The End's cost also took any hand card.

## New tools (Modding Stuff/tools/vgsim)
- `python -E -X utf8 -m vgsim.mate_audit` -> `vgsim_reports/mate_audit.md`, `runs/mate_audit.json`. Every mate of every
  action 441 row (all 132 rows name the mate by card id: 80 mates), one leader each: Legion on a board, the legion attacks a
  vanguard and a rear-guard. Per mate {VC} ability: AUTO fired / refused (reason) / FINDING (a "this unit ..." event never
  fired with the mate) / DOUBLE (heard as a holder AND re-fired) / n/a (RC- or soul-only event); ACT = FINDING (menu gap);
  CONT = applies. Baseline = the rules (a mate is a vanguard), not vgsim.
- `python -E -X utf8 -m vgsim.cost_check` -> `vgsim_reports/cost_check.md`, `runs/cost_check.json`. Every cost entry with a
  zone low or filters: cost_cands vs zone_cards(zone) + filters + grade on a board with copies of the card in every zone.
  LOOSE = pays with a card the zone does not allow (FINDING); STRICT = leaves out an allowed card (check by hand).

## exe facts used (vgre)
- event_core_walk 0x1403135c0 walks every record of each circle (VC[1] = the mate) for every event; the v10.6.9 gate lets
  an active mate through -> the mate hears every "your ..." event as a holder.
- cont_collect 0x140326f10 takes every card of the fighter; cont_zone_check -> circle_check -> record_in_zone passes for
  the mate (VC zone list) -> mate CONTs apply.
- status_value_hook adds card_power(mate) = the mate's LIVE power while the leader attacks.
- dl_mate_placed runs vanguard_placed_events 0x140315b80(mate, leader, ride 0) at Legion.
- Damage step 0x1400d1350: "this unit's attack hits a vanguard" 14 (fire_event, return 0x1400d14d1), 209
  (fire_event_source, 0x1400d1516), 29 ({i:23} gate, 0x1400d1694) are NOT re-fired for the mate (24 / 268 are, 10.6.196).

## vgsim fixes (same day)
- engine.py: `MATE_REFIRE` + `fire()` -> `_fire()`: the attacker's events again with the mate (the engine's v9 / 10.6.9 /
  10.6.36 / 10.6.196 lists; 50 grade 3+, 452 keyword 0x14; the {i:N} state gates are not mirrored). The mate is an AUTO
  holder (fire) and a CONT holder (_cont_pass); legion power = the mate's live power; `legion()` fires the vanguard placed
  events for the mate (1 / 119 / 230 + _vc_placed_events) before 483; _zone_ok counts zone "legion" as VC.
- interp.py: target 0x21 reaches the mate; action 17 / Game.stand on a mate stand the leader; cost_cands: discard (3),
  reveal (5) and Soul Blast (2 / 22 / 24) honour the cost's zone low (0x55 named as this card, 0x5D not named, 0x2E ...).
- Test: tests/test_legion_mate_hit.py. Suite 701: 1 failure, test_buddyfight trigger power (card data, unrelated).

## Findings (open)
- Mate audit (80 mates: FINDING 4, ok 17, n/a 26, untested 1):
  - ACT from the mate spot never playable (main phase menu = the leader's ACTs): DZ-BT09/008 Daikaiser #0 (as the mate of
    EX02), BT01/001 Alfred #2 (mate of PR/0144), BT03/002 Amon #1 (mate of PR/0164); plus G-BT02/012 Kaiser E4 (text only).
  - EB02/002 Top Idol, Riviere #1 (mate of PR/0143): event 14 "this unit's attack hits a vanguard" not re-fired for the
    mate (engine sites above; 209 and 29 the same, no mate uses them today).
- Cost check (LOOSE 2, STRICT 4, ok 771, skipped 510 = zones the check cannot model): LOOSE BT09/005 + S05 Metatron type 15
  zone 0x30001 (offers the card itself instead of its copy: check by hand); STRICT D-BT04/051 (type 16 0x40001),
  D-LBT04/079 #1 (type 41 0x30009), D-PR/092 (type 23 0x30001), D-SS01/036 (type 8 0x40009).
- Not decided: whether a mate's "when placed on VC" abilities should trigger at Legion (the engine fires the placed
  events for it, vgsim now too).

## Engine 10.6.197 (INSTALLED 2026-11-17, user "yes")
- dl_atk_sites + {0x1400d14d1, 14}, {0x1400d1516, 209}, {0x1400d1694, 29, DLG_23}; DL_ATK_DECL also covers the damage step
  0x1400d1350-0x1400d19dd (fire_hook / fire_src_hook). Same in engine_g_test and the add-on (vt42, built, package not
  rebuilt). Self test core 1 failed (fan characters, as before), fighters 0, add-on 0.
- vgsim MATE_REFIRE 14 / 209 / 29 from 197 (vgsim never fires 29). Mate audit at 197: FINDING 3 (the mate ACTs only),
  ok 18 (Riviere now fires). Suite 701: the same 1 Buddyfight failure.
