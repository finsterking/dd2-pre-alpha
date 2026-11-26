"""Hand encodings for G-EB01 Generation Stride (Mar 2015) in mod vintage_g_eb01 (built for vgsim testing, not installed).
Drafts from the DD2 Super mod's rows come from super_hand.json (import_super.py); entries here win over them. Same format as sets/bt17/_data/hand_encodings.py (its helpers are in encode_lib.py); apply_hand.py writes
these into the specs, the printed texts stay. G-TD02/001 and G-TD03/001 use their OLD printed text (make_specs.OLD_TEXT).

Facts used (show_rows.py, 2026-11-12): Stride = kind 8 row with cost 0x3001b (DZ-BT06/005#0, on the "(cannot be in your main
deck)" paragraph; the Stride paragraph itself has no row, as on retail DZ-BT06/005). Generation Break = header keyword 15 (GB1) /
16 (GB2) (D-SS03/006#0, D-SS03/001#0), counted by the game on face-up G units on VC + G zone. Event 186 your G unit strides
during your turn (DZ-BT06/FFR17#1), 14 this unit's attack hits a vanguard, 12 attacks a vanguard, 41 boosts a vanguard,
26 intercepts, 100 is attacked (EB01/034#1), 1 placed on VC, 2 placed on RC, 330 forerunner. Deck zone 0x5007f after action 174
= same name as the unit chosen before (BT08/028#1); 0x5001f / 0x1001f = same name as the card chosen in select 0 (BT09/010#1);
zone low 0x82 = other than this card + the same name as it (exe oracle zonelows; DZ-BT02/061#0 uses 0x30082).
Zone low 0xE2 (ours, engine 10.6.143 approxfix.c) = the same name as one of your units (VC, Legion mate, RC). CONT grant of a row to units = action 18, amount = row
(DZ-LBT01/001#0). Select grade compare 1 >=, 2 <=, 5 =; filter 3 = different name from card id V, 19 = grade <= V.
"""
import json
from pathlib import Path

from encode_lib import *  # noqa: F401,F403

GEAR_CHRONICLE, NEO_NECTAR = 19, 25
KNIGHT_OF_TWIN_SWORD = 31026            # G-TD02/006 (this mod)
BOOSTED = ("DZ-BT08/070#1:steps[0].conditions[0]", NOF)                 # this unit is boosted (its name filter cleared)
STRIDE_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the Stride rule's text; its row (kind 8, cost 0x3001b, DZ-BT06/005#0) is on paragraph #0, as on retail DZ-BT06/005",
               "_close": "exact: Stride works from the #0 row (engine gunits.c, user-confirmed 2026-10-30 on G-TD01/001)"}


def gb(n, enc):
    enc = merge(enc)
    enc.setdefault("set", {})["keyword"] = 14 + n
    enc["_note"] = enc.get("_note", "") + f"; Generation Break {n} = keyword {14 + n}"
    return enc


def vc_attack_vg(amount):
    return {"from": ATTACK_VG, "set": {"steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 (VC: attacks a vanguard, +N until end of that battle), +{amount}"}


def rc_gb1_attack(amount=3000):
    return gb(1, {"from": ATTACK_VG, "set": {"circle": 2, "steps[0].effects[0].amount": amount},
                  "_note": f"BT04/018#1 on RC: attacks a vanguard, +{amount} until end of that battle"})


INTERCEPT = {"from": "BT02/056#0", "clear": ["steps[0].conditions[0]"],
             "_note": "BT02/056#0 (intercepts: shield +5000 until end of that battle) without its clan-vanguard condition"}
ATTACKED = {"from": "EB01/034#1", "clear": ["steps[0].conditions[0]"], "set": {"circle_count": 2, "circle": "0x20001"},
            "_note": "EB01/034#1 (event 100 this unit is attacked, +5000 until end of that battle) on VC and RC, no boost condition"}
BOOST4 = gb(1, {"from": "BT05/056#0", "clear": ["steps[0].conditions[0]"],
                "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                "_note": "BT05/056#0 (RC: boosts a vanguard, event 41: the boosted unit +4000 until end of that battle) without "
                         "its clan filter and hand condition"})
SENTINEL = {"from": "BT01/011#0", "_note": "Sentinel (BT01/011#0)"}
FORERUNNER = {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0, event 330)"}
OPP_G2 = {"steps[0].selects[0].zone": "0x30011", "steps[0].selects[0].grade": 2, "steps[0].selects[0].grade_compare": 2}   # low 0x11 = opponent's + grade (0x0e never reads the grade, exe check)


def same_name_call(event, circle, cost=(), conds=(), sel_zone="0x30001", plus=None, what=""):
    """Choose one of your rear-guards, search the deck for up to one card with the same name, call it to RC, shuffle
    (BT08/028#1's two steps: select + action 174, then deck zone 0x5007f + call + shuffle); plus = that unit +N EOT."""
    enc = {"from": "BT08/028#1", "clear": [] if conds else ["steps[0].conditions[0]"],
           "set": {"kind": 2, **at("steps[0].selects[0]", zone=sel_zone, **NOF)},
           "_note": f"BT08/028#1 (choose a rear-guard, same-name deck search, call, shuffle) on event {event}: {what}"}
    if plus:
        # 0x1f0000 = the card the effect just before called (check_refs), so the power goes between the call and the shuffle
        ent(enc, "steps[1].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=plus, duration=1)
        ent(enc, "steps[1].effects[2]", SHUFFLE, target=1)
        enc["_note"] += f", the called unit +{plus} until end of turn"
    if cost:
        enc["set"].update(MAY)
    return with_header(enc, event=event, circle=circle, cost=cost, conds=conds)


def deck_grade_call(event, circle, grade, cost=(), conds=(), filt=None, what=""):
    return deck_call_on(event, list(cost), filt, what, circle=circle, number="0x10002", place=0, grade=grade, conds=conds)



def _super():
    """import_super.py's drafts: {code: {paragraph: encoding}}"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return {code: {int(i): e for i, e in encs.items()} for code, encs in data.items() if not code.startswith("_")}


def _super_hidden():
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return data.get("_hidden", {})


def _g_units():
    """every G unit's paragraph #0 gets the kind-8 Stride row DZ-BT06/005#0 (engine gunits.c). When #0 is the "(This card
    cannot be in your main deck)" line (trial-deck layout, G-TD01..03), the Stride paragraph #1 gets STRIDE_TEXT."""
    out = {}
    for p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        if spec["stats"]["type"] == 22:
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-EB01/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


GALACTIC_BEAST_ZEAL = 16401                    # BT08/002 (retail; filter 1 matches every printing by name)
ACT_MINUS_SOUL_POWER = 913                     # engine 10.6.158 geb01.c: the targets get -(original power of the cards this ability put into soul)
# "when this unit's [Power] is increased due to an effect from one of your cards" (012 / 024 / 028 #1): the Super rows' event 499 +
# filter 9 0x78000210 is their own; our engine has no such event yet (backlog: notes/sets/g_era_engine_backlog.md E1).
POWER_UP = {"triggers[0].event": 912, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0}


def power_up(key, note):
    """'When this unit's [Power] is increased due to an effect from one of your cards' = engine event 912 (gpower.c, test build
    only, 2026-11-14; vgsim Game.add_mod)"""
    return {"from": f"super:{key}", "set": dict(POWER_UP),
            "_note": f"Super row {key} ({note}) on event 912 (this unit's power increased by your card's effect, gpower.c)"}


OWN = {
    # "If you have a heart card with "Dimensional Robo"": their condition 733 (heart) -> kind 5 (your vanguard has the name part);
    # the strided G unit has the heart's name (rule 6.5.1.3) but also its OWN name, which holds "Dimensional Robo" itself
    "G-EB01/001": {1: {"from": "super:5158#1", "set": {**at("steps[0].conditions[0]", kind=5, zone=HEART_ZONE),
                                                       **at("steps[1].conditions[0]", kind=5, zone=HEART_ZONE)},
                       "_note": "Super row 5158#1 (ACT VC 1/turn [CB2 + same-name G face up]: grade 3 and grade 2 Dimensional Robo "
                                "from the deck to separate RCs, shuffle; then 2+ face-up G -> +1 critical): their heart condition "
                                "733 -> kind 5 on zone 0x360006 (cards on your VC other than this unit = the heart) + the part"}},
    "G-EB01/004": {1: {"from": "super:5161#1", "set": {"steps[0].effects[0].action": 174, "steps[0].effects[0].amount": 0,
                                                       "steps[0].effects[2].action": ACT_MINUS_SOUL_POWER, "steps[0].effects[2].amount": 0},
                       "_note": "Super row 5161#1 (placed on VC [CB2 & SB1], may pay: a rear-guard into soul, the opponent's front "
                                "row -its original power EOT): their action 983 (note the card) -> 174, the front-row effect -> "
                                "action 913 (engine 10.6.158 geb01.c: minus the original power of the cards this ability put into soul)"}},
    # scan #75: only the RC AUTO (the errata's damage-check draw is not on the card)
    "G-EB01/008": {0: {"from": "super:5165#0", "set": {"steps[0].conditions[0].filter_value": 421},
                       "_note": "Super row 5165#0 (RC, your vanguard attacks [this unit into soul], a grade 3+ Gallop vanguard: draw, "
                                "a vanguard +5000 EOB): Gallop part 700 -> ours 421"}},
    "G-EB01/010": {0: legion_act([GALACTIC_BEAST_ZEAL], ["Galactic Beast, Zeal"]),
                   1: {"from": "super:5167#1", "set": {"steps[0].conditions[0].kind": C_THIS_LEGION, "steps[1].conditions[0].kind": C_THIS_LEGION},
                       "_note": "Super row 5167#1 (VC, a card put into your damage zone [CB1], if Legion: an opponent's unit -1000 per "
                                "card on your VC / RC EOT, as tiers): their condition 393 -> 1006 (this unit is Legion)"}},
    # 011 #0: their "has Legion" filter 9 0x30000000 -> gc1.c filter 909 by the importer (test build, 2026-11-14); was by name
    "G-EB01/012": {0: power_up("5169#0", "RC 1/turn GB1: power 13000+ -> a vanguard +4000 and a granted hit row EOT")},
    "G-EB01/014": {1: STRIDE_GRADE},
    "G-EB01/024": {0: power_up("5181#0", "RC 1/turn [CB1], may pay: power 11000+ -> up to two other units +4000 EOT")},
    "G-EB01/025": {0: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_note": "text only: the LB4 enabler is read by card id (engine bt17.c g_bt17_lb_ids, "
                                                       "vgsim LB4_ENABLERS_150), as G-BT01/059 Lollipop; id 31265 added in 10.6.158",
                       "_close": "text"}},
    # "+5000 shield for each card on your VC": the Super row's tiers use their effect condition 884 (cards on VC >= N); ours =
    # the game's count condition kind 7 (compare >=) on the same zone 0x20001
    "G-EB01/027": {0: {"from": "super:5184#0", "set": {**MAY, "steps[0].effects[1].cond_kind": "0x10007", "steps[0].effects[2].cond_kind": "0x10007"},
                       "_note": "Super row 5184#0 (placed on GC [CB1 & SB1], may pay: shield +5000 per card on your VC, as tiers 1 / 2 "
                                "/ 3): their effect condition 884 -> kind 7 count >= N on 0x20001; 'you may pay' flag added (theirs had none)"}},
    "G-EB01/028": {1: power_up("5185#1", "RC 1/turn GB1: power 9000+ -> a vanguard gets a draw-on-hit row EOT")},
}

def _with_remaps(own):
    """OWN entries starting from a flagged Super row get the importer's remaps (name parts, card ids) under their own sets"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    flagged = {**data.get("_flagged", {})}
    for encs in data.values():
        if isinstance(encs, dict):
            for e in encs.values():
                if isinstance(e, dict) and str(e.get("from", "")).startswith("super:"):
                    flagged.setdefault(e["from"][6:], e.get("set", {}))
    out = {}
    for code, encs in own.items():
        out[code] = {}
        for i, e in encs.items():
            key = str(e.get("from", ""))[6:] if str(e.get("from", "")).startswith("super:") else None
            if key in flagged:
                s = {**flagged[key], **e.get("set", {})}
                clear = list(e.get("clear", [])) + list(s.pop("__clear__", []))   # the importer's DELETE rule
                out[code][i] = {**e, "set": s, **({"clear": clear} if clear else {})}
            else:
                out[code][i] = e
    return out


HAND = {}
for src in (_super(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
STATS = {}
