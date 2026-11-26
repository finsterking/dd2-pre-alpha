"""Hand encodings for BT11 / TD10 / TD11 abilities that neither the exact-text nor the same-shape pass could do.
apply_hand.py writes them into the specs (the printed texts stay); they win over every automatic encoding.

HAND[code][ability index] = {"from", "steps", "entries", "clear", "set", "_note", "_close"} (donor spec ability keys)
Break Ride = the original author's template (TD08/001, TD09/001, BT10/004/008): EB01/034#2 (event 5 "rode upon" +
trigger clan filter 16, choose your vanguard 0x20001 +5000/+1 crit) with the LB4 header keyword 26, active 1/4.
"""
SHADOW_PALADIN, LINK_JOKER = 5, 15
ANGEL_FEATHER, KAGERO, TACHIKAZE, AQUA_FORCE = 4, 8, 10, 22
REVENGER, STAR_VADER, ANCIENT_DRAGON = 218, 217, 219
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
NO_LB = {"keyword": 0, "active_kind": 0, "active_value": 0}
GENESIS, NARUKAMI = 7, 12
CELESTIAL, SEAL_DRAGON, ERADICATOR = 214, 215, 194
CRIT_EOB = "BT09/007#0:steps[0].effects[1]"          # +1 crit (set its duration 2 = until end of battle)
CB1, CB2, SB3 = "0x10001", "0x20001", "0x30002"


def cid(code):
    """Card id of a BT11 / TD10 / TD11 card (13200+N, 13500+N, 13600+N)."""
    s, n = code.split("/")
    return {"BT11": 13200, "TD10": 13500, "TD11": 13600}[s] + int(n)


def rested(clan=None, count=3, compare=1, zone="0x10004"):
    """Condition: the number of {REST} units (zone low 4 = rested, as DZ-BT05/091's '{REST} cards'; high 1 units,
    3 rear-guards) [of a clan] compared with count (1 = or more, 2 = or less). From EB03/007#1's kind 7 count."""
    s = {"zone": zone, "count": count, "count_compare": compare}
    if clan:
        s.update({"filters": 1, "filter": 16, "filter_value": clan})
    return s


def with_entry(prefix, values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def lb_attacker(clan):
    """VC/RC attacks, a <clan> vanguard or rear-guard with LB4 -> +3000 (BT08/040#2 clan vanguard check)."""
    return {"from": "BT08/040#2",
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[0].effects[0].amount": 3000},
            "_note": f"BT08/040#2 (VC/RC attacks, <<clan>> vanguard -> +2000) with clan {clan} and +3000",
            "_close": "APPROX: needs a vanguard of the clan; the 'with {LB:4}' and 'or rear-guard' parts are not checked"}


def lb_booster(clan):
    """[CB1] RC boosts a <clan> with LB4 -> boosted +3000 (TD06/012#0)."""
    return {"from": "TD06/012#0",
            "set": {"triggers[0].filter": 16, "triggers[0].filter_value": clan,
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 3000},
            "_note": f"TD06/012#0 ([SB1] boosts a unit named X -> boosted +5000) with trigger clan {clan}, [CB1], +3000",
            "_close": "APPROX: any boosted unit of the clan; the 'with {LB:4}' part is not checked"}


def lb_soul_draw(clan, grade3=False):
    """[put this unit into soul] an attack hits a VG in the battle this boosted a <clan> (with LB4) -> draw 1
    (BT08/091#0's event 30 trigger, BT02/048#0's soul cost, BT09/012#1's draw)."""
    s = {"triggers[0].filter_value": clan, "steps[0].effects[0].amount": 1}
    if grade3:
        s.update({"triggers[0].grade": 3, "triggers[0].grade_compare": 1})
    return {"from": "BT08/091#0",
            "entries": {"steps[0].costs[0]": "BT02/048#0:steps[0].costs[0]",
                        "steps[0].effects[0]": "BT09/012#1:steps[0].effects[0]"},
            "set": s,
            "_note": f"BT08/091#0 (event 30, boosted a <<clan>>, trigger clan {clan}) with the cost 'put this unit "
                     "into your soul' (BT02/048#0) and draw 1 (BT09/012#1)" + (", trigger grade 3 or greater" if grade3 else ""),
            "_close": ("exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): the exe trigger check reads the grade on event 30" if grade3 else
                       "APPROX: any boosted unit of the clan; the 'with {LB:4}' part is not checked")}


def rc_vs_vanguard(clan, amount=2000):
    """RC attacks a vanguard, <clan> vanguard -> +amount (BT04/010#0)."""
    return {"from": "BT04/010#0", "set": {"steps[0].conditions[0].filter_value": clan,
                                          "steps[0].effects[0].amount": amount},
            "_note": f"BT04/010#0 with clan {clan}"}


def paid_attack(clan, cost, amount, cost_filter=None):
    """[cost] VC/RC attacks, <clan> vanguard, you may pay -> +amount (PR/0005#0, [SB1] Kagero +3000).
    cost_filter = (filter, value): a filtered Counter Blast (cost filters; code-verified for BT10)."""
    s = {"steps[0].conditions[0].filter_value": clan, "steps[0].costs[0].cost": cost,
         "steps[0].effects[0].amount": amount}
    if cost_filter:
        s.update({"steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": cost_filter[0],
                  "steps[0].costs[0].filter_value": cost_filter[1]})
    return {"from": "PR/0005#0", "set": s,
            "_note": f"PR/0005#0 with clan {clan}, cost {cost}" + (f" filtered {cost_filter}" if cost_filter else "")
                     + f", +{amount}",
            **({"_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type, so a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)"}
               if cost_filter else {})}


def act_power(cost, amount, cost_filter=None):
    """{ACT}(VC) [cost] this unit +amount until end of turn (BT09/007#0 without LB4, retire cost and crit)."""
    s = {**NO_LB, "steps[0].costs[0].cost": cost, "steps[0].effects[0].amount": amount}
    if cost_filter:
        s.update({"steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": cost_filter[0],
                  "steps[0].costs[0].filter_value": cost_filter[1]})
    return {"from": "BT09/007#0", "clear": ["steps[0].costs[1]", "steps[0].effects[1]"], "set": s,
            "_note": f"BT09/007#0 ACT (VC) with only the cost {cost}" + (f" filtered {cost_filter}" if cost_filter else "")
                     + f" -> +{amount} until end of turn",
            **({"_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type, so a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)"}
               if cost_filter else {})}


def perfect_guard(clan):
    """[discard a <clan> from hand] placed on GC -> one of your <clan> being attacked cannot be hit (BT09/016#1)."""
    return {"from": "BT09/016#1", "set": {"steps[0].costs[0].filter_value": clan,
                                          "steps[0].selects[0].filter_value": clan},
            "_note": f"BT09/016#1 (Narukami perfect guard) with clan {clan} in the discard cost and the choice"}


def retire_ancient_for_power():
    """[retire another "Ancient Dragon" RG] VC/RC attacks a vanguard, <<Tachikaze>> vanguard -> +5000 (PR/0082#0)."""
    return {"from": "PR/0082#0",
            "entries": {"steps[0].conditions[0]": "BT04/010#0:steps[0].conditions[0]"},
            "set": {"triggers[0].event": 12, "steps[0].conditions[0].filter_value": TACHIKAZE,
                    "steps[0].costs[0].filter": 2, "steps[0].costs[0].filter_value": ANCIENT_DRAGON,
                    "steps[0].effects[0].amount": 5000},
            "_note": "PR/0082#0 (retire another <<Tachikaze>> RG, attacks -> +4000) on event 12 (attacks a vanguard), "
                     "cost filter = name part 219 \"Ancient Dragon\", + BT04/010#0's clan-vanguard condition (10), +5000"}


FACE_UP_DAMAGE = "0x70002"                          # damage zone, face up only (BT06/001#1; 0x70003 = face down)
ZERACHIEL_UP = {"zone": FACE_UP_DAMAGE, "filters": 1, "filter": 1, "filter_value": cid("BT11/002"), "kind": 5,
                "count": 0, "count_compare": 0}       # a face up "Solidify Celestial, Zerachiel" in your damage zone
OPP_RG_RETIRED_BY_YOU = 437                         # DZ-BT07/098#0: opponent's RG retired by your card effects (your turn)


def retire_opp_front(cost_zone, triggers_vc_only=False, vg_clan=True):
    """PR/0087#0 (placed on VC or RC, Narukami vanguard, [CB2] -> retire an opponent's front row RG) with the cost
    'put one of your rear-guards with "Eradicator" into your soul' (BT09/081#1 cost type 4, filter 2 = 194)."""
    s = {"steps[0].costs[0].zone": cost_zone, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
         "steps[0].costs[0].filter_value": ERADICATOR, "steps[0].costs[0].cost": "0x10004", "flags": "0x10000"}
    clear = []
    if triggers_vc_only:
        s.update({"triggers[0].join": 1, "triggers[1].event": 0, "triggers[1].join": 0})
    if not vg_clan:
        clear.append("steps[0].conditions[0]")
    return {"from": "PR/0087#0", "set": s, **({"clear": clear} if clear else {}),
            "_note": "PR/0087#0 with the cost 'put one of your rear-guards with \"Eradicator\" into your soul' "
                     f"(zone {cost_zone}, filter 2 = 194, cost type 4 as BT09/081#1)"
                     + ("; placed on VC only" if triggers_vc_only else "") + ("" if vg_clan else "; no vanguard check")}


HAND = {
    # ---- Angel Feather ----
    "BT11/002": {
        # CONT VC LB4: your turn, face up Zerachiel in the damage zone -> all your "Celestial" units +3000
        0: {"from": "DZ-BT01/013#0",
            "set": {**LB4, "steps": 1, **with_entry("steps[0].conditions[0]", ZERACHIEL_UP),
                    "steps[0].effects[0].target_filter_value": CELESTIAL, "steps[0].effects[0].amount": 3000},
            "_note": "DZ-BT01/013#0 (CONT VC your turn: all your units with a name part +5000) with LB4, only its "
                     "first step, condition = face up Zerachiel in the damage zone (0x70002, filter 1), part 214, +3000"},
        1: act_power(CB2, 5000, (2, CELESTIAL)),
    },
    "BT11/021": {1: rc_vs_vanguard(ANGEL_FEATHER)},
    # BT11/022 Reverse Aura Phoenix: beginning of main phase, [damage card to deck bottom] -> top card to damage, +3000
    "BT11/022": {0: {
        "from": "BT01/028#0",
        "entries": {"steps[0].costs[0]": "BT07/007#0:steps[0].costs[0]",
                    "steps[0].effects[0]": "BT07/048#0:steps[0].effects[0]",
                    "steps[0].effects[1]": "BT09/007#0:steps[0].effects[0]"},
        "set": {"steps": 1, "flags": "0x10000", "steps[0].costs[0].zone": "0x70001", "steps[0].costs[0].filters": 0,
                "steps[0].costs[0].filter": 0, "steps[0].costs[0].filter_value": 0,
                "steps[0].costs[0].cost": "0x1000b", "steps[0].effects[1].amount": 3000},
        "_note": "BT01/028#0 (VC, event 58 beginning of your main phase) with the cost 'a damage zone card to the bottom "
                 "of the deck' (BT07/007#0 cost type 0xB on zone 0x70001), top card -> damage (BT07/048#0 action 137), "
                 "+3000 until end of turn",
        "_close": "APPROX: always +3000; the 'if it is not an Angel Feather, {REST} this unit' check is not made"}},
    # BT11/025 Candle Celestial, Sariel: [CB1] placed on RC, AF vanguard -> deck AF to damage, face up damage -> drop
    "BT11/025": {0: {
        "from": "BT08/074#0",
        "entries": {"steps[1].selects[0]": "BT06/011#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT06/011#0:steps[0].effects[0]"},
        "set": {"steps": 2, "triggers[0].event": 2, "steps[0].conditions[0].filter_value": ANGEL_FEATHER,
                "steps[0].selects[0].filter": 16, "steps[0].selects[0].filter_value": ANGEL_FEATHER,
                "steps[0].selects[0].number": "0x10001", "steps[0].effects[0].action": 137,
                "steps[1].selects[0].zone": FACE_UP_DAMAGE, "steps[1].effects[0].action": 20},
        "_note": "BT08/074#0 ([CB1], vanguard clan, search deck -> call, shuffle) on event 2 (placed on RC) with clan "
                 "4, the searched card -> damage zone (action 137, as the top-card move); step 1: choose a face up "
                 "damage card (0x70002) -> drop zone (action 20, as PR/0092#4)",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): action 137 (0x1402fd2f0) - the action's handler takes the effect's target list (effect dispatcher 0x1402f5140: [rbp+0x11b0]); step 1's 'a card was chosen' condition passes the exe condition check"}},
    "BT11/026": {0: {
        "from": "EB03/029#0",
        "set": {"circle_count": 2, "circle": "0x20001", **with_entry("steps[0].conditions[0]", ZERACHIEL_UP),
                "steps[0].effects[0].amount": 3000, "steps[0].effects[0].duration": "0x80000"},
        "_note": "EB03/029#0 (CONT VC, a named card in soul -> +1000) on VC/RC, face up Zerachiel in the damage zone, "
                 "+3000 during your turn (duration 0x80000 as DZ-BT01/013#0)"}},
    "BT11/044": {0: lb_attacker(ANGEL_FEATHER)},
    "BT11/045": {0: paid_attack(ANGEL_FEATHER, CB1, 4000, (16, ANGEL_FEATHER))},
    # BT11/047 Order Celestial, Yeqon: [discard] placed on RC, face up Zerachiel -> draw
    "BT11/047": {0: {
        "from": "BT07/006#0", "clear": ["steps[0].conditions[1]"],
        "set": with_entry("steps[0].conditions[0]", ZERACHIEL_UP),
        "_note": "BT07/006#0 ([discard] placed on RC -> draw) with the face up Zerachiel condition only"}},
    "BT11/048": {0: lb_booster(ANGEL_FEATHER)},
    # BT11/049 First Aid Celestial, Peniel: ACT RC [soul] AF vanguard -> call a face up Celestial from damage,
    # top card of the deck -> damage face down
    "BT11/049": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[1].selects[0]": "BT06/001#1:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT06/001#1:steps[0].effects[0]",
                    "steps[1].effects[1]": "BT06/001#1:steps[0].effects[1]"},
        "set": {"steps[1].conditions[0].filter_value": ANGEL_FEATHER, "steps[1].selects[0].filter": 2,
                "steps[1].selects[0].filter_value": CELESTIAL},
        "_note": "BT02/048#0 (ACT RC [put this unit into soul], clan vanguard) with BT06/001#1's step: choose a face "
                 "up card (0x70002) with part 214, call it (action 4), top card -> damage face down (action 319)"}},
    "BT11/050": {1: lb_soul_draw(ANGEL_FEATHER)},
    # ---- Genesis ----
    "BT11/003": {
        # LB4 [SB3] drive check reveals a grade 1+ Genesis -> an additional drive check
        0: {"from": "PR/0003#0",
            "entries": {"steps[0].costs[0]": "BT02/057#0:steps[0].costs[0]"},
            "set": {**LB4, "flags": "0x10000", "triggers[0].event": "0x10d", "triggers[0].grade": 0,
                    "triggers[0].filters": 2, "triggers[0].filter_value": GENESIS, "triggers[0].filter2": 18,
                    "triggers[0].filter2_value": 1, "steps[0].costs[0].cost": SB3,
                    "steps[0].effects[0].action": 23, "steps[0].effects[0].amount": 1},
            "_note": "PR/0003#0 (drive check reveals a G3 <<clan>>) with clan 7 and grade >= 1 as a trigger filter "
                     "(18), LB4, [SB3], effect = this unit drive +1 until end of battle (action 23, D-LBT01/008#0)",
            "_close": "APPROX: drive +1 instead of 'that card to the drop zone + another drive check' (the revealed "
                      "card still goes to the hand)"},
        1: act_power(SB3, 5000),
    },
    **{code: {0: {"from": "D-BT08/027#1",
                  "set": {"steps[0].conditions[0].filter": 16, "steps[0].conditions[0].filter_value": GENESIS},
                  "_note": "D-BT08/027#1 (soul -> drop, [CB1], call this card to RC) with a <<Genesis>> vanguard"}}
       for code in ("BT11/028", "BT11/029")},
    "BT11/055": {0: paid_attack(GENESIS, CB2, 5000)},
    # BT11/057 Cinnamon: [soul] hit in the battle it boosted a grade 3+ Genesis -> Soul Charge 2
    "BT11/057": {1: {
        "from": "BT08/091#0",
        "entries": {"steps[0].costs[0]": "BT02/048#0:steps[0].costs[0]",
                    "steps[0].effects[0]": "BT05/076#0:steps[0].effects[0]"},
        "set": {"triggers[0].filters": 2, "triggers[0].filter_value": GENESIS, "triggers[0].filter2": 18,
                "triggers[0].filter2_value": 3},
        "_note": "BT08/091#0 (event 30) with trigger clan 7 + grade >= 3 (filter 18), cost 'put this unit into "
                 "soul' (BT02/048#0), effect Soul Charge 2 (BT05/076#0 action 7)"}},
    # ---- Kagero ----
    # BT11/004 Blockade Inferno: ACT VC LB4 [CB2-Seal Dragon] retire all opponent's grade 2 RGs, +10000
    "BT11/004": {0: {
        "from": "BT09/007#0",
        "entries": {"steps[0].selects[0]": "BT01/033#1:steps[0].selects[0]",
                    "steps[0].effects[1]": "BT01/033#1:steps[0].effects[0]"},
        "clear": ["steps[0].costs[1]"],
        "set": {"steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                "steps[0].costs[0].filter_value": SEAL_DRAGON,
                "steps[0].selects[0].zone": "0x3000e", "steps[0].selects[0].number": 1,
                "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 22,
                "steps[0].selects[0].filter_value": 2},
        "_note": "BT09/007#0 (ACT VC LB4, +10000 EOT) with only [CB2] filtered to part 215, its crit replaced by: "
                 "all (number 1) opponent's RGs (0x3000e) with grade = 2 (filter 22) -> retire (BT01/033#1)",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)"}},
    # BT11/060 Seal Dragon, Corduroy: [CB1-Seal Dragon] placed on VC/RC, Kagero VG -> retire an opponent's RG
    "BT11/060": {0: {
        "from": "PR/0087#0",
        "set": {"flags": "0x10000", "steps[0].conditions[0].filter_value": KAGERO,
                "steps[0].costs[0].cost": CB1, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                "steps[0].costs[0].filter_value": SEAL_DRAGON, "steps[0].selects[0].zone": "0x3000e"},
        "_note": "PR/0087#0 with clan 8, [CB1] filtered to part 215, any opponent's RG (0x3000e)",
        "_close": "APPROX: the opponent's 'look at four, call a grade 2 unit' is not done"}},
    "BT11/062": {0: paid_attack(KAGERO, CB1, 4000, (16, KAGERO))},
    "BT11/063": {0: lb_attacker(KAGERO)},
    # BT11/065 Seal Dragon, Kersey: [discard] placed on RC, Kagero VG, opponent has a grade 2 unit -> draw
    "BT11/065": {0: {
        "from": "BT07/006#0",
        "set": {"steps[0].conditions[0].filter_value": KAGERO,
                **with_entry("steps[0].conditions[1]", {"zone": "0x1000e", "filters": 1, "filter": 22,
                                                        "filter_value": 2, "kind": 7, "count": 1,
                                                        "count_compare": 1})},
        "_note": "BT07/006#0 ([discard] placed on RC, clan vanguard, 2nd condition) with clan 8 and the 2nd "
                 "condition = one or more opponent's units (0x1000e) with grade = 2 (kind 7 count)"}},
    "BT11/067": {0: lb_booster(KAGERO)},
    # BT11/068 Seal Dragon, Terrycloth: ACT RC [CB1-Seal Dragon & soul] Kagero VG -> retire an opponent's RG
    "BT11/068": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[1]": "PR/0087#0:steps[0].costs[0]",
                    "steps[1].selects[0]": "PR/0087#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "PR/0087#0:steps[0].effects[0]"},
        "set": {"steps[0].costs[1].cost": CB1, "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 2,
                "steps[0].costs[1].filter_value": SEAL_DRAGON, "steps[1].conditions[0].filter_value": KAGERO,
                "steps[1].selects[0].zone": "0x3000e"},
        "_note": "BT02/048#0 (ACT RC [put this unit into soul], clan vanguard) + [CB1] filtered to part 215, step 1 "
                 "= PR/0087#0's retire of an opponent's RG (0x3000e)",
        "_close": "APPROX: the opponent's 'look at four, call a grade 2 unit' is not done"}},
    "BT11/069": {1: lb_soul_draw(KAGERO)},
    # ---- Narukami ----
    # BT11/006 Eradicator, Sweep Command Dragon
    "BT11/006": {
        0: {"from": "PR/0087#0",
            "entries": {"steps[0].costs[1]": "BT02/057#0:steps[0].costs[0]",
                        "steps[0].effects[1]": "BT09/012#1:steps[0].effects[0]",
                        "steps[0].effects[2]": "BT09/007#0:steps[0].effects[0]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, "flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].join": 1,
                    "triggers[0].event": OPP_RG_RETIRED_BY_YOU, "triggers[1].event": 0, "triggers[1].join": 0,
                    "steps[0].costs[1].cost": "0x20002", "steps[0].effects[1].amount": 1,
                    "steps[0].effects[2].amount": 5000},
            "_note": "PR/0087#0 (retire an opponent's front row RG, [CB2]) on VC, LB4, event 437 (opponent's RG "
                     "retired by your card effects, DZ-BT07/098#0), + [SB2], draw 1, +5000 EOT",
            "_close": "APPROX: 'put into the drop zone due to your effect' = event 437 'retired by your card effects'"},
        1: retire_opp_front("0x30001", triggers_vc_only=True, vg_clan=False),
    },
    # BT11/016 Armor Break Dragon: ACT VC LB4 [CB3 & discard three] retire both front rows, +10000/+2 crit
    "BT11/016": {0: {
        "from": "BT09/007#0",
        "entries": {"steps[1].selects[0]": "BT01/033#1:steps[0].selects[0]",
                    "steps[1].selects[1]": "BT01/033#1:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT01/033#1:steps[0].effects[0]",
                    "steps[1].effects[1]": "BT01/033#1:steps[0].effects[0]"},
        "set": {"steps": 2, "steps[0].costs[0].cost": "0x30001",
                "steps[0].costs[1].zone": "0x40001", "steps[0].costs[1].filters": 0, "steps[0].costs[1].filter": 0,
                "steps[0].costs[1].filter_value": 0, "steps[0].costs[1].cost": "0x30003",
                "steps[0].effects[1].amount": 2,
                "steps[1].selects[0].zone": "0x30007", "steps[1].selects[0].number": 1,
                "steps[1].selects[1].zone": "0x3000f", "steps[1].selects[1].number": 1,
                "steps[1].effects[1].target": "0x1c0000"},
        "_note": "BT09/007#0 (ACT VC LB4 +10000/+1 crit EOT) with [CB3 & discard three] and +2 crit; step 1: all "
                 "(number 1) of your front row RGs (0x30007) and of the opponent's (0x3000f) -> retire"}},
    "BT11/017": {0: retire_opp_front("0x30006")},
    "BT11/038": {0: retire_opp_front("0x30006")},
    # BT11/039 Shuki: RC, opponent's RG retired by your effect, "Eradicator" vanguard -> +3000 EOT
    "BT11/039": {0: {
        "from": "BT02/005#0",
        "entries": {"steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
        "set": {"circle_count": 1, "circle": 2, "triggers[0].event": OPP_RG_RETIRED_BY_YOU,
                "steps[0].conditions[0].filter_value": ERADICATOR},
        "_note": "BT02/005#0 (opponent's RG put into drop -> +3000 EOT) on RC with event 437 and BT05/014#0's "
                 "vanguard-name-part condition (194)",
        "_close": "APPROX: 'put into the drop zone due to your effect' = event 437 'retired by your card effects'"}},
    # BT11/088 Dragon Dancer, Julia: placed on VC/RC, reveal the top card: a G1/G2 Narukami -> call it
    "BT11/088": {0: {
        "from": "EB03/015#0",
        "set": {"triggers[0].join": 2, "triggers[0].event": 1, "triggers[0].filters": 0, "triggers[0].filter": 0,
                "triggers[0].filter_value": 0, "triggers[1].event": 2, "triggers[1].join": 2,
                "steps[0].effects[0].target_number": 1,
                "steps[1].selects[0].filters": 2, "steps[1].selects[0].filter": 16,
                "steps[1].selects[0].filter_value": NARUKAMI, "steps[1].selects[0].filter2": 18,
                "steps[1].selects[0].filter2_value": 1, "steps[1].selects[0].grade": 2,
                "steps[1].selects[0].grade_compare": 2, "steps[1].selects[0].number": "0x10002", "steps[1].effects[0].action": 4},
        "_note": "EB03/015#0 (look at the top cards, choose one by filters, then shuffle) on events 1 + 2 (placed on "
                 "VC or RC), look at 1, choose a <<Narukami>> with grade >= 1 (filter 18) and <= 2 (grade compare "
                 "2) -> call it (action 4), shuffle",
        "_close": "APPROX: looks instead of revealing, and always shuffles"}},
    # BT11/090 First Thunder Dracokid: RC [soul] opponent's RG retired by you, G3+ Eradicator VG -> ride Sweep Command
    "BT11/090": {1: {
        "from": "EB03/015#0",
        "entries": {"steps[0].costs[0]": "BT02/048#0:steps[0].costs[0]",
                    "steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]",
                    "steps[1].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
        "set": {"flags": "0x10000", "circle_count": 1, "circle": 2, "triggers[0].event": OPP_RG_RETIRED_BY_YOU,
                "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                "steps[0].conditions[0].filter_value": ERADICATOR, "steps[0].conditions[0].grade": 3,
                "steps[0].conditions[0].grade_compare": 1,
                "steps[1].conditions[0].filter_value": ERADICATOR, "steps[1].conditions[0].grade": 3,
                "steps[1].conditions[0].grade_compare": 1,
                "steps[0].effects[0].target_number": 10,
                "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 1,
                "steps[1].selects[0].filter_value": cid("BT11/006"),
                "steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0,
                "steps[1].effects[0].action": 132},
        "_note": "EB03/015#0 (look at N, search a named card, shuffle) on RC, event 437, [put this unit into soul], "
                 "a grade 3+ vanguard with \"Eradicator\" (condition on both steps), look at 10, search Sweep Command "
                 "Dragon and ride it (action 132)",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): action 132 / 167 are one handler (0x1403001a0, stand / rest) - the action's handler takes the effect's target list (effect dispatcher 0x1402f5140: [rbp+0x11b0]); the condition's grade fields pass the exe condition check"}},
    # BT11/091 Flag of Raijin, Corposant: ACT RC [soul] up to one of your Narukami +3000 EOT
    "BT11/091": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[1].selects[0]": "BT08/061#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT08/061#0:steps[0].effects[0]"},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps[1].selects[0].filter_value": NARUKAMI},
        "_note": "BT02/048#0 (ACT RC [put this unit into soul]) with BT08/061#0's 'choose one of your <<clan>> "
                 "+3000 EOT' as step 1, clan 12, no vanguard check"}},
    # ---- Link Joker ----
    "TD11/005": {0: {
        "from": "BT08/061#0",
        "entries": {"steps[0].selects[0]": "D-SS04/001#1:steps[0].selects[0]",
                    "steps[0].effects[0]": "D-SS04/001#1:steps[0].effects[0]"},
        "set": {"circle": 1},
        "_note": "BT08/061#0 (attack hits a vanguard) on VC with D-SS04/001#1's 'choose an opponent's RG (0x3000e), "
                 "lock it (action 242)'"}},
    # ---- Aqua Force ----
    # BT11/008 Last Card, Revonn
    "BT11/008": {
        0: {"from": "D-TD01/005#0",
            "entries": {"steps[0].effects[1]": CRIT_EOB},
            "set": {**LB4, "circle": 1, **with_entry("steps[0].conditions[0]", rested(AQUA_FORCE, 3, 1)),
                    "steps[0].effects[0].amount": 3000, "steps[0].effects[1].duration": 2},
            "_note": "D-TD01/005#0 (RC attacks a vanguard, kind 7 count condition, [CB1] -> +10000) as VC, LB4: "
                     "3 or more {REST} <<Aqua Force>> units (zone 0x10004 + clan 22), +3000 and +1 crit end of battle",
            "_close": "APPROX: counts {REST} Aqua Force units anywhere (rested boosters too), not only the front row"},
        1: {"from": "BT02/057#0", "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 2000},
            "_note": "BT02/057#0 ([CB1] ACT +1000) on VC only, +2000"},
    },
    # BT11/018 Thundering Ripple, Genovious: LB4, [CB2 & discard a Genovious] end of battle it attacked a VG,
    # 3 {REST} Aqua Force in the front row -> stand all of your Aqua Force rear-guards
    "BT11/018": {0: {
        "from": "BT05/005#2",
        "entries": {"steps[0].conditions[0]": "D-TD01/005#0:steps[0].conditions[0]",
                    "steps[0].selects[0]": "BT06/008#1:steps[0].selects[0]"},
        "set": {**LB4, "triggers[0].event": 11, **with_entry("steps[0].conditions[0]", rested(AQUA_FORCE, 3, 1)),
                "steps[0].selects[0].number": 1, "steps[0].selects[0].chooser": 0,
                "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 16,
                "steps[0].selects[0].filter_value": AQUA_FORCE, "steps[0].effects[0].target": "0x1b0000"},
        "_note": "BT05/005#2 ([CB2 & discard a card with this card's name 0x40055], stand) on event 11 (end of the "
                 "battle this unit attacked, as Dauntless' grant), LB4, rested-count condition as Revonn; stand "
                 "(action 17) all (number 1 = mode 1 count 0) of your <<Aqua Force>> rear-guards",
        "_close": "APPROX: any attacked unit (not only a vanguard); {REST} Aqua Force counted anywhere"}},
    "BT11/040": {1: rc_vs_vanguard(AQUA_FORCE)},
    # BT11/041 Rising Ripple, Pavroth: hits a VG, Sotirio in soul -> stand one of your AF RGs, +3000 EOT
    "BT11/041": {1: {
        "from": "BT08/061#0",
        "entries": {"steps[0].conditions[0]": "EB03/029#0:steps[0].conditions[0]",
                    "steps[0].effects[1]": "BT06/008#1:steps[0].effects[0]"},
        "set": {"circle": 1, "steps[0].conditions[0].filter_value": cid("BT11/095"),
                "steps[0].selects[0].zone": "0x30001", "steps[0].selects[0].filter_value": AQUA_FORCE},
        "_note": "BT08/061#0 (hits a VG -> choose one of your <<clan>>, +3000 EOT) on VC, choice = your <<Aqua "
                 "Force>> rear-guards, + stand it (BT06/008#1 action 17); condition Sotirio in soul (EB03/029#0)"}},
    "BT11/042": {
        0: {"from": "EB03/015#0",
            "set": {"triggers[0].filter_value": cid("BT11/095"), "steps[1].selects[0].filter_value": cid("BT11/018"),
                    "steps[1].selects[0].filter2_value": cid("BT11/041")},
            "_note": "EB03/015#0 (Vortimer: ridden by X -> look at 7, search Y or Z) with Sotirio / Genovious / Pavroth"},
        1: {"from": "BT09/023#1",
            "set": {"triggers[0].filter_value": cid("BT11/095"), "triggers[0].filter2_value": AQUA_FORCE},
            "_note": "BT09/023#1 (ridden by a <<clan>> not named X -> may call this card) with Sotirio and clan 22"},
    },
    "BT11/092": {0: {"from": "BT08/061#0", "set": {"steps[0].selects[0].filter_value": AQUA_FORCE},
                     "_note": "BT08/061#0 with clan 22"}},
    "BT11/094": {0: lb_attacker(AQUA_FORCE)},
    # BT11/095 Silent Ripple, Sotirio: ridden by an AF not named Pavroth, Alecs in soul -> look at 7, ride Pavroth
    "BT11/095": {1: {
        "from": "EB03/015#0",
        "entries": {"steps[0].conditions[0]": "EB03/029#0:steps[0].conditions[0]",
                    "steps[1].conditions[0]": "EB03/029#0:steps[0].conditions[0]"},
        "set": {"triggers[0].filters": 2, "triggers[0].filter": "0x10003",
                "triggers[0].filter_value": cid("BT11/041"), "triggers[0].filter2": 16,
                "triggers[0].filter2_value": AQUA_FORCE,
                "steps[0].conditions[0].filter_value": cid("BT11/042"),
                "steps[1].conditions[0].filter_value": cid("BT11/042"),
                "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 1,
                "steps[1].selects[0].filter_value": cid("BT11/041"),
                "steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0,
                "steps[1].effects[0].action": 132},
        "_note": "EB03/015#0 (ridden -> look at 7, search) with BT09/023#1's trigger (an <<Aqua Force>> not named "
                 "Pavroth: filter 0x10003 + clan), Alecs-in-soul condition (EB03/029#0) on both steps, search "
                 "Pavroth and ride it (BT03/007#1 action 132), shuffle",
        "_close": "exe-checked 2026-11-07: the same look / select 0x1a0000 / action 132 steps as retail BT03/007#1 (a ride from the looked cards inside an AUTO)"}},
    # BT11/093 Twin Strike / 096 Mercenary Brave Shooter: RC attacks, AF vanguard, 2 or fewer {REST} RGs -> +3000
    **{code: {0: {
        "from": "BT04/010#0",
        "entries": {"steps[0].conditions[1]": "EB03/007#1:steps[0].conditions[0]"},
        "set": {"triggers[0].event": 3, "steps[0].conditions[0].filter_value": AQUA_FORCE,
                **with_entry("steps[0].conditions[1]", rested(None, 2, 2, "0x30004")),
                "steps[0].effects[0].amount": 3000},
        "_note": "BT04/010#0 (RC, clan vanguard) on event 3 (attacks) + EB03/007#1's count: your {REST} rear-guards "
                 "(0x30004) two or less, +3000"}} for code in ("BT11/093", "BT11/096")},
    "BT11/097": {0: lb_booster(AQUA_FORCE)},
    # BT11/098 Advance Party Brave Shooter: boosts, AF vanguard, 2 or fewer {REST} RGs -> boosted +3000
    "BT11/098": {1: {
        "from": "BT04/036#0",
        "entries": {"steps[0].conditions[1]": "BT04/010#0:steps[0].conditions[0]"},
        "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                **with_entry("steps[0].conditions[0]", rested(None, 2, 2, "0x30004")),
                "steps[0].conditions[1].filter_value": AQUA_FORCE, "steps[0].effects[0].amount": 3000},
        "_note": "BT04/036#0 (boosts, kind 7 count two or less -> boosted +4000) boosting any unit, count = your "
                 "{REST} rear-guards (0x30004), + <<Aqua Force>> vanguard (BT04/010#0), +3000"}},
    "BT11/099": {1: lb_soul_draw(AQUA_FORCE)},
    # BT11/102 Mass Production Sailor: 16 in a deck (stat deck_limit); +1000 per Sailor on VC/RC, itself included
    "BT11/102": {
        0: {"from": "D-BT03/094#1", "_note": "D-BT03/094#1 (the 16-copies text row, kind 1, no effect); the "
                                             "limit itself is the card stat deck_limit 16 (master +0x64)"},
        1: {"from": "BT04/080#0",
            "entries": {"steps[0].effects[1]": "BT04/080#0:steps[0].effects[0]"},
            "set": {"steps[0].effects[1].action": 1, "steps[0].effects[1].amount": 1000,
                    "steps[0].effects[1].amount2": 0},
            "_note": "BT04/080#0 (CONT RC your turn: +1000 per OTHER unit with this name, action 315) + a flat "
                     "+1000 (action 1, same duration) for itself",
            "_close": "exe-checked 2026-11-07: duration 0x80000 = your turn, not in the end phase (duration_active 0x1403186c0 case 8); action 315 counts the OTHER copies, the flat +1000 is this one"},
    },
    # ---- perfect guards (Sentinel + GC guard ability) ----
    "BT11/009": {1: perfect_guard(ANGEL_FEATHER)},
    "BT11/011": {1: perfect_guard(KAGERO)},
    "BT11/015": {1: perfect_guard(TACHIKAZE)},
    # ---- Tachikaze / Ancient Dragon ----
    # BT11/013 Ancient Dragon, Tyrannolegend
    "BT11/013": {
        0: {"from": "PR/0082#0",
            "entries": {"steps[0].effects[1]": "BT09/007#0:steps[0].effects[1]"},
            "set": {**LB4, "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    "steps[0].costs[0].zone": "0x30001", "steps[0].costs[0].cost": "0x30007",
                    "steps[0].costs[0].filter": 2, "steps[0].costs[0].filter_value": ANCIENT_DRAGON,
                    "steps[0].effects[0].amount": 10000, "steps[0].effects[1].duration": 2},
            "_note": "PR/0082#0 as VC only, LB4, event 12 (attacks a vanguard); cost retire three of your RGs "
                     "(0x30001, 0x30007) with name part 219; +10000 and BT09/007#0's +1 crit, until end of battle"},
        1: {"from": "BT09/007#0",
            "clear": ["steps[0].costs[1]", "steps[0].effects[1]"],
            "set": {**NO_LB, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                    "steps[0].costs[0].filter_value": ANCIENT_DRAGON, "steps[0].effects[0].amount": 5000},
            "_note": "BT09/007#0 ACT (VC) without LB4 / the retire cost / the crit: [CB2] filtered to name part 219 "
                     "(filtered Counter Blast: cost filters, code-verified for BT10) -> +5000 until end of turn",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): cost candidates come from the cost selector for every type, so a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)"},
    },
    # BT11/014 Ravenous Dragon, Battlerex: LB4, drive check reveals a G3 Tachikaze -> retire one of your RG, +10000
    "BT11/014": {0: {
        "from": "PR/0003#0",
        "entries": {"steps[0].selects[0]": "BT01/033#1:steps[0].selects[0]",
                    "steps[0].effects[1]": "BT01/033#1:steps[0].effects[0]"},
        "set": {**LB4, "triggers[0].filter_value": TACHIKAZE, "steps[0].effects[0].amount": 10000},
        "_note": "PR/0003#0 (drive check reveals a G3 <<Kagero>> -> +5000) with clan 10, LB4, +10000, and "
                 "BT01/033#1's 'choose one of your rear-guards (0x30001), and retire it'"}},
    # BT11/037 Ancient Dragon, Iguanogorg: [CB1] put into drop from RC, "Ancient Dragon" vanguard -> call it to RC
    "BT11/037": {0: {
        "from": "D-BT08/027#1",
        "set": {"triggers[0].event": 144, "triggers[0].scope": 0,
                "steps[0].conditions[0].filter_value": ANCIENT_DRAGON},
        "_note": "D-BT08/027#1 (soul -> drop, [CB1], call this card to RC) on BT02/034#0's event 144 (put into the "
                 "drop zone from RC), any turn, vanguard condition name part 219"}},
    "BT11/076": {0: retire_ancient_for_power()},          # Ancient Dragon, Dinocrowd
    "BT11/080": {0: retire_ancient_for_power()},          # Ancient Dragon, Gattlingaro
    # BT11/078 Savage Archer: attacks, Tachikaze vanguard (or rear-guard) with LB4 -> +3000
    "BT11/078": {0: {
        "from": "BT08/040#2",
        "set": {"steps[0].conditions[0].filter_value": TACHIKAZE, "steps[0].effects[0].amount": 3000},
        "_note": "BT08/040#2 (VC/RC attacks, <<Narukami>> vanguard -> +2000) with clan 10 and +3000",
        "_close": "APPROX: needs a <<Tachikaze>> vanguard; the 'with {LB:4}' and 'or rear-guard' parts are not checked"}},
    # BT11/081 Savage Illuminator: [CB1] boosts a Tachikaze with LB4 -> boosted +3000
    "BT11/081": {0: {
        "from": "TD06/012#0",
        "set": {"triggers[0].filter": 16, "triggers[0].filter_value": TACHIKAZE,
                "steps[0].costs[0].cost": "0x10001", "steps[0].effects[0].amount": 3000},
        "_note": "TD06/012#0 ([SB1] boosts a unit named X -> boosted +5000) with trigger filter clan 10, [CB1], +3000",
        "_close": "APPROX: any boosted <<Tachikaze>>; the 'with {LB:4}' part is not checked"}},
    # BT11/083 Savage Patriarch: [put this unit into soul] attack hits a VG in the battle it boosted a Tachikaze -> draw
    "BT11/083": {1: {
        "from": "BT08/066#0",
        "entries": {"steps[0].costs[0]": "BT02/048#0:steps[0].costs[0]",
                    "steps[0].effects[0]": "BT09/012#1:steps[0].effects[0]"},
        "clear": ["steps[0].selects[0]"],
        "set": {"triggers[0].filter_value": TACHIKAZE, "steps[0].effects[0].amount": 1},
        "_note": "BT08/066#0 (event 30: attack hits a VG in the battle this boosted a <<Neo Nectar>>) with clan 10; "
                 "cost = BT02/048#0 'put this unit into your soul'; effect = draw 1 (BT09/012#1 draw)",
        "_close": "APPROX: any boosted <<Tachikaze>>; the 'with {LB:4}' part is not checked"}},
    # TD10/001 Illusionary Revenger, Mordred Phantom: Break Ride, [CB1] VG +10000, call a G2- Shadow Paladin +5000
    "TD10/001": {0: {
        "from": "EB01/034#2",
        "steps": {"1": "TD05/001#1:0"},
        "entries": {"steps[0].costs[0]": "TD05/001#1:steps[0].costs[0]",
                    "steps[1].effects[2]": "D-SS04/001#1:steps[1].effects[0]"},
        "clear": ["steps[0].effects[1]", "steps[1].costs[0]"],
        "set": {**LB4, "triggers[0].filter_value": SHADOW_PALADIN,
                "steps[0].costs[0].cost": "0x10001", "steps[0].effects[0].amount": 10000,
                "steps[1].selects[0].filter_value": SHADOW_PALADIN, "steps[1].effects[2].target": "0x6b0000"},
        "_note": "Break Ride template (EB01/034#2, as TD09/001): rode upon by a <<Shadow Paladin>> (trigger filter 16 = 5), "
                 "LB4; step 0 = [CB1] (TD05/001#1 cost entry, 0x10001) + your vanguard +10000 EOT; step 1 = TD05/001#1's "
                 "search: grade 2 or less <<Shadow Paladin>> (filter 16 = 5, grade 2 compare 2) from deck to RC, shuffle, "
                 "+5000 EOT on it (D-SS04/001#1 step 1 effect)",
    }},
    # TD11/001 Star-vader, Infinite Zero Dragon: Break Ride, lock one front row + one back row opponent RG, VG +10000
    "TD11/001": {0: {
        "from": "EB01/034#2",
        "steps": {"0": "D-SS04/001#1:0", "1": "EB01/034#2:0"},
        "entries": {"steps[0].selects[1]": "D-SS04/001#1:steps[0].selects[0]",
                    "steps[0].effects[1]": "D-SS04/001#1:steps[0].effects[0]"},
        "clear": ["steps[0].costs[0]", "steps[0].costs[1]", "steps[1].effects[1]"],
        "set": {**LB4, "triggers[0].filter_value": LINK_JOKER,
                "steps[0].selects[0].zone": "0x3000f", "steps[0].selects[1].zone": "0x30010",
                "steps[0].effects[1].target": "0x1c0000",
                "steps[1].effects[0].amount": 10000},
        "_note": "Break Ride template (EB01/034#2, as TD09/001): rode upon by a <<Link Joker>> (trigger filter 16 = 15), "
                 "LB4; step 0 = D-SS04/001#1's lock step without its costs: one opponent's front row RG (0x3000f) and "
                 "one back row RG (0x30010, second select) -> lock (action 242) on 0x1b0000 and 0x1c0000; step 1 = your "
                 "vanguard +10000 EOT",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): built as two steps of retail D-SS04/001#1's lock step (front 0x3000f, back 0x30010); both selectors pass the exe selector check",
    }},
    # BT11/012 Ancient Dragon, Spinodriver: Break Ride, [retire two Tachikaze RGs] draw 2, VG +10000/+1 crit
    "BT11/012": {0: {
        "from": "EB01/034#2",
        "entries": {"steps[0].costs[0]": "BT09/007#0:steps[0].costs[1]",
                    "steps[0].effects[2]": "BT09/012#1:steps[0].effects[0]"},
        "set": {**LB4, "triggers[0].filter_value": TACHIKAZE, "steps[0].costs[0].filter_value": TACHIKAZE,
                "steps[0].effects[0].amount": 10000},
        "_note": "Break Ride template (EB01/034#2: VG +5000 -> +10000 and its own +1 crit) with clan 10; cost = BT09/007#0 "
                 "'retire two of your <clan> rear-guards' (0x20007, filter 16 -> 10); + draw 2 (BT09/012#1 effect)",
    }},
    # BT11/001 Prophecy Celestial, Ramiel: Break Ride, damage zone card -> hand, top of deck -> damage zone, VG +10000
    "BT11/001": {0: {
        "from": "EB01/034#2",
        "steps": {"1": "EB01/034#2:0"},
        "entries": {"steps[0].effects[1]": "BT07/048#0:steps[0].effects[0]"},
        "clear": ["steps[1].effects[1]"],
        "set": {**LB4, "triggers[0].filter_value": ANGEL_FEATHER,
                "steps[0].selects[0].zone": "0x70001",
                "steps[0].effects[0].action": 10, "steps[0].effects[0].amount": 0, "steps[0].effects[0].duration": 0,
                "steps[1].effects[0].amount": 10000},
        "_note": "Break Ride template with clan 4; step 0 = choose a card from your damage zone (0x70001) -> hand (action "
                 "10), then the top card of your deck -> damage zone (BT07/048#0 effect: 0x190001 x1, action 137); "
                 "step 1 = VG +10000 EOT",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): the selector passes the exe selector check; action 10 (0x1402f9e50) - the action's handler takes the effect's target list (effect dispatcher 0x1402f5140: [rbp+0x11b0])",
    }},
    # BT11/005 Dauntless Drive Dragon: Break Ride, VG +10000 and the granted end-of-battle stand (hidden row #3)
    "BT11/005": {0: {
        "from": "EB01/034#2",
        "entries": {"steps[0].effects[1]": "BT08/039#1:steps[0].effects[1]"},
        "set": {**LB4, "triggers[0].filter_value": KAGERO, "steps[0].effects[0].amount": 10000,
                "steps[0].effects[1].amount": 3},
        "_note": "as BT10/008: Break Ride template, crit entry replaced by the grant (action 88, until end of turn) of "
                 "hidden row #3",
    }},
    # BT11/007 Blue Flight Dragon, Trans-core Dragon: Break Ride, VG +10000 and the granted attack ability (row #3)
    "BT11/007": {0: {
        "from": "EB01/034#2",
        "entries": {"steps[0].effects[1]": "BT08/039#1:steps[0].effects[1]"},
        "set": {**LB4, "triggers[0].filter_value": AQUA_FORCE, "steps[0].effects[0].amount": 10000,
                "steps[0].effects[1].amount": 3},
        "_note": "as BT10/008: Break Ride template, grant of hidden row #3",
    }},
    # TD10/006 Blaster Dark Revenger: [CB2] placed on VC or RC, vanguard with "Revenger" -> retire a front row RG
    "TD10/006": {0: {
        "from": "PR/0087#0",
        "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": REVENGER},
        "_note": "PR/0087#0 (placed on VC or RC, [CB2], <<Narukami>> vanguard -> retire an opponent's front row RG "
                 "0x3000f) with the vanguard condition = name part 218 \"Revenger\" (filter 2) instead of clan 12",
    }},
    # TD10/007 Koilbau Revenger: attacks, fewer rear-guards than the opponent -> +3000
    "TD10/007": {0: {
        "from": "BT06/079#0",
        "set": {"steps[0].conditions[0].count_compare": 4},
        "_note": "BT06/079#0 (VC/RC attacks: kind 43 rear-guards vs the opponent's, compare 3 = more) with compare 4",
        "_close": "exe-checked 2026-11-07: kind 43 = (yours - count) <cmp> the opponent's count of the same query (0x1402e37dd); compare 4 = less (ecompare 0x1402c8220)",
    }},
    # TD10/012 Branbau Revenger: boosts a Shadow Paladin vanguard, fewer rear-guards -> boosted +4000
    "TD10/012": {0: {
        "from": "BT06/084#0",
        "set": {"triggers[0].filter_value": SHADOW_PALADIN, "steps[0].conditions[0].count_compare": 4},
        "_note": "BT06/084#0 (boosts a <<Gold Paladin>> vanguard, kind 43 compare 3 = more -> boosted 0x2b0001 +4000) "
                 "with clan 5 and compare 4",
        "_close": "exe-checked 2026-11-07: kind 43 compare 4 = less, as TD10/007",
    }},
}

# hidden rows granted by the Break Rides above (appended after the printed abilities: index 3 on these cards)
# Our fixes on top of the original author's rows (donor_1_13_rows.json wins over HAND; these win over both). Each one
# was found by the vgsim exe check and changes one detail of their row.
AFTER_DONOR = {
    # BT11/025 Candle Celestial, Sariel: the author's step-1 "if you put a card into your damage zone" was kind 159
    # (DZ-BT08/071#0), which is true as soon as the CB cost is paid (every paid cost part writes result 0x1a,
    # execute_cost_part 0x1403228b7): pay CB1, choose nothing, and a face up damage card still went to the drop zone.
    # Kind 5 on zone 0x1b0000 = "the card chosen in step 0" (retail D-SS11/054#1 does that across steps).
    "BT11/025": {0: {"from": "BT08/074#0",
                     "entries": {"steps[1].conditions[0]": "D-SS11/054#1:steps[1].conditions[0]",
                                 "steps[1].selects[0]": "BT06/011#0:steps[0].selects[0]",
                                 "steps[1].effects[0]": "BT06/011#0:steps[0].effects[0]"},
                     "set": {"steps": 2, "triggers[0].event": 2, "steps[0].conditions[0].filter_value": 4,
                             "steps[0].selects[0].filter": 16, "steps[0].selects[0].filter_value": 4,
                             "steps[0].selects[0].number": "0x10001", "steps[0].effects[0].action": 137,
                             "steps[1].conditions[0].filters": 0, "steps[1].conditions[0].filter": 0,
                             "steps[1].conditions[0].filter_value": 0,
                             "steps[1].selects[0].zone": "0x70002", "steps[1].effects[0].action": 31},
                     "_note": "the author's row (donor 1.13) with step 1 gated on the card chosen in step 0 (kind 5 zone "
                              "0x1b0000) instead of kind 159"}},
}

HIDDEN = {
    # "put the top card into your damage zone, and at the end of that turn, choose a card from your damage zone,
    # return it to your deck, and shuffle": BT09/046#0's effect 65 schedules the card's OWN ability #1 (BT09/046#1,
    # kind 0, event 35 end of turn). Copying only #0 left the delayed ability without a row: the game crashed at the
    # start of the next turn (2026-10-29 17:26, Pineapple Law, dump VGDD2.exe.4868.dmp, fault 0x140313ab9).
    **{code: [{"from": "BT09/046#1", "_note": "hidden kind-0 row #1 that BT09/046#0's effect 65 (amount 1) schedules: "
                                             "end of that turn -> a damage zone card back to the deck, shuffle"}]
       for code in ("BT11/056", "BT11/061", "BT11/066")},
    # BT11/005 Dauntless Drive Dragon and BT11/007 Trans-core Dragon: their granted rows (#3) are the author's
    # (DZ-BT11.0.2, again in DZ-BT11.1.2: sets/bt11/_data/donor_11_1_2.json), so ours are gone (2026-11-03)
}

# extra card stats (spec "stats"), applied by apply_hand.py
STATS = {
    "BT11/102": {"deck_limit": 16},      # Mass Production Sailor: up to sixteen in a deck (master +0x64)
}
