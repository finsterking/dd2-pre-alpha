"""Hand encodings for GS-TD02 Generation Stride (Mar 2015) in mod kaleb_gstd02 (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}", "[X-Access]", "[G Order]")):   # G guardians / X-Access / G Orders: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), GS-TD02/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


OWN = {}


def _auto_legion():
    """every printed Legion ACT ({ACT}{{VC}}:{i:5N} "Mate" ...): legion_act with the mate found by name (a vintage card of the
    game / installed mods, else a G-era spec); the Super rows use their own actions 460 / 821 and condition 392"""
    import pickle
    import re as _re
    here = Path(__file__).resolve().parent
    by_name = {}
    for p in sorted(here.parents[1].glob("g_*/cards/*/*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        by_name.setdefault(s["name"], s["id"])
    import sys as _sys
    if str(here.parents[2] / "tools") not in _sys.path:          # the pickle holds vgsim classes
        _sys.path.insert(0, str(here.parents[2] / "tools"))
    db = pickle.load(open(here.parents[2] / "tools" / "vgsim" / "cache" / "carddb.pkl", "rb"))
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.reg == 2:
            by_name.setdefault(c.name, c.id)
    out = {}
    for p in (here.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        for i, a in enumerate(spec["abilities"]):
            m = _re.match(r'\{ACT\}\{\{VC\}\}:\{i:5\d\} ((?:"[^"]+"(?: or )?)+)', a.get("text", ""))
            names = _re.findall(r'"([^"]+)"', m.group(1)) if m else []
            if names and all(n in by_name for n in names) and len(names) <= 2:        # one mate, or "A" or "B"
                out.setdefault(spec["code"], {})[i] = legion_act([by_name[n] for n in names], names)
    return out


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


# 2026-11-21 gfix-sets-a: LB4 enablers work by card id in the engine (bt17.c g_bt17_lb_ids, shipped 10.6.150 / 10.6.158) and
# vgsim (LB4_ENABLERS_150 / _158); the row itself only carries the text
LB4_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0},
           "_note": "LB4 enabler by card id: engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS (the row is a text row)",
           "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}

# Kaleb's Customs step 1 (2026-12-10): engine-free rows only; every other paragraph keeps apply_preview's text-only row and is
# listed in notes/sets/kaleb_parked_abilities.json with the engine piece it waits for (plan: notes/sets/kaleb_customs_plan_20261210.md)
PERFECT_ANY = {"from": "BT02/019#1", "set": {**at("steps[0].costs[0]", **NOF), **at("steps[0].selects[0]", **NOF)},
               "_note": "BT02/019#1 (placed on GC, discard, one of your units being attacked cannot be hit) without its clan filters",
               "_close": "exact: any card discarded, any of your units being attacked"}
VC_DRAW = {"from": "BT03/026#1", "set": {"steps": 1}, "_note": "BT03/026#1 (placed on VC: draw a card) without its put-into-soul step",
           "_close": "exact"}
HEAL_TEXT = {"from": "BT06/060#0", "_note": "the heal limit text row (as G-BT01/063)"}
G_GUARDIAN = {"from": "super:31157#0", "set": {"triggers[0].event": 311, "steps[0].effects[0].action": 299},
              "clear": ["steps[0].conditions[0]"], "_note": "G guardian call row, as G-BT07/011 Holy Seraph Suriel #0"}
RESTRAINT = {"from": "BT01/029#0", "_note": "Restraint (BT01/029#0)"}
# step 3 (2026-12-10): Point Counters = engine kaleb_points.c (test engine only, VGDD2_ADDON_KALEB). Your point keeper = a
# GS-TD02/004 in your order zone; the engine keeps your count (0-5), +1 when your unit's attack hits (event 24), all gone at
# the end of your turn (event 70). Condition 2790 = your Point Counters <cmp> count; action 2790 = put one on one of your
# point keepers (none without a keeper, none past 5), 2791 = remove one; numbers 2795 / 2796 / 2797 = 1000 / 2000 / 3000 x
# your Point Counters (amounts, as markers.c's 134).
PC_PUT = {"target": 1, "action": 2790, "amount": 0, "amount2": 0, "duration": 0}   # target 1 = you (as draw / SC)
PC_AT_LEAST_1 = (2790, {"count": 1, "count_compare": 1})
ENGINE_RULE = lambda what: {"from": "D-BT05/039#1", "set": {"keyword": 0},   # noqa: E731
                            "_note": f"engine rule (kaleb_points.c): {what}; no effect of its own", "_close": "exact: engine rule"}
K004_0 = {"from": "DZ-BT01/087#0", "clear": ["steps[0].conditions[0]"],
          "entries": {"steps[0].selects[0]": "DZ-BT01/081#0:steps[0].selects[0]", "steps[0].effects[0]": "D-BT08/044#0:steps[0].effects[0]"},
          "set": {**at("triggers[0]", grade=1, filters=0, filter=0, filter_value=0), "steps[0].conditions_count": 0,
                  "steps[0].selects_count": 1, **at("steps[0].selects[0]", zone="0x230000", number="0x10001"),
                  **at("steps[0].effects[0]", target="0x1b0000", action=84)},
          "_note": "DZ-BT01/087#0 (rode upon by a grade 3: event 0x500ad + trigger grade) with grade 1 and no name filter; DZ-BT01/081#0's "
                   "this-card select + D-BT08/044#0's action 84 (into your order zone: units go there natively). The order zone "
                   "copy is the point keeper (kaleb_points.c looks for GS-TD02/004 there)",
          "_close": "exact"}
STAND_IF_PC = {"from": "D-BT04/001#2", "clear": ["steps[0].effects[1]"],
               "set": {"steps[0].effects_count": 1, "steps[0].costs[0].cost": CB1}, "_note": "D-BT04/001#2 (RC 1/Turn, your vanguard attacks: STAND this unit) "
               "with [CB1] instead of [SB1], without its +5000 per card; + condition 2790 (one or more Point Counters)",
               "_close": "exact (condition 2790)"}
STAND_IF_PC = gb(1, with_header(STAND_IF_PC, conds=(PC_AT_LEAST_1,)))
STAND_IF_PC["set"]["steps[0].conditions_count"] = 1
K011_0 = {"from": "D-BT03/030#0", "clear": ["steps[0].selects[0]"],
          "entries": {"steps[1].conditions[0]": "BT02/056#0:steps[0].conditions[0]", "steps[1].conditions[1]": COUNT,
                      "steps[1].effects[0]": DRAW},
          "set": {"steps[0].selects_count": 0, **at("steps[0].effects[0]", **PC_PUT), "steps": 2,
                  "steps[1].conditions_count": 2, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", zone="0x20009", kind=5, filters=0, filter=0, filter_value=0, grade=3, grade_compare=1),
                  **at("steps[1].conditions[1]", **cond(7, zone="0x40001", count=4, count_compare=2)),
                  **at("steps[1].effects[0]", target=1, action=5, amount=1)},
          "_note": "D-BT03/030#0 (end of the battle this unit boosted, [put this unit into your soul]) -> action 2790 (a Point Counter); "
                   "step 1: your vanguard grade 3+ (zone 0x20009: 0x20001 never reads the grade, exe check) and 4 or fewer cards in hand (kind 7 zone 0x40001 <= 4) -> draw 1",
          "_close": "exact (action 2790)"}
K001_1 = {"from": "EB02/008#0", "entries": {"steps[0].costs[1]": DISCARD, "steps[0].effects[1]": "EB02/008#0:steps[0].effects[0]",
                                             "steps[1].conditions[0]": "BT02/056#0:steps[0].conditions[0]",
                                             "steps[1].effects[0]": "EB02/008#0:steps[0].effects[0]"},
          "set": {"circle_count": 1, "circle": 1, "steps[0].costs_count": 2, "steps[0].effects_count": 2,
                  **at("steps[0].effects[0]", **PC_PUT),
                  **at("steps[0].effects[1]", target="0x210000", action=1, amount=2797, duration=2),
                  "steps": 2, "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", zone="0x20011", kind=5, filters=0, filter=0, filter_value=0, grade=3, grade_compare=1),
                  **at("steps[1].effects[0]", target="0x210000", action=3, amount=1, duration=2)},
          "_note": "EB02/008#0 (when this unit attacks, [CB1]) on VC only + [discard 1] (BT08/087#0's cost): action 2790, then +number "
                   "2797 (3000 x your Point Counters) until end of battle; step 1: your opponent's vanguard grade 3+ (zone 0x20011, "
                   "D-LBT03/015#1) -> critical +1 until end of battle",
          "_close": "exact (action 2790 + number 2797)"}
# step 3 rest (2026-12-10): name parts 535 "Death Army" / 566 "God Hand" (g_new_parts.py); action 2792 = CONT stat + amount2
# per Point Counter (kaleb_points.c, the 918 CONT path)
DEATH_ARMY, GOD_HAND = 535, 566   # 536 = the author's part (Aizawa Ema), 539 = PART_REMAP 521's target
DA_IN_COLUMN = dict(zone="0x1000a", kind=5, filters=1, filter=2, filter_value=DEATH_ARMY, grade=0, grade_compare=0)   # another of your
STAND_SELF = {"target": "0x210000", "action": 17, "amount": 0, "amount2": 0, "duration": 0}   # units in this unit's column
VG_COND_REF = "BT02/056#0:steps[0].conditions[0]"
K001_0 = gb(2, {"from": "DZ-BT06/002#2", "set": at("steps[0].effects[0]", action=2792, amount=1, amount2=2000),
                "_note": "DZ-BT06/002#2 (CONT VC, during your turn, your front row units: target 0x10007, duration 0x80000) with "
                         "action 2792 (power + 2000 per your Point Counter) instead of 244", "_close": "exact (action 2792)"})
K002_0 = {"from": "EB02/015#0",
          "entries": {"steps[3].conditions[0]": "D-PR/243#0:steps[2].conditions[0]", "steps[3].selects[0]": "D-PR/243#0:steps[2].selects[0]",
                      "steps[3].effects[0]": "D-PR/243#0:steps[2].effects[0]"},
          "set": {**at("triggers[0]", join=1, scope=1, event=1, filters=0, filter=0, filter_value=0),
                  "steps[0].effects[0].target_number": 7,
                  **at("steps[1].selects[0]", zone="0x1a0009", filters=1, filter=2, filter_value=GOD_HAND, filter2=0, filter2_value=0,
                       grade=3, grade_compare=1),
                  "steps": 4, "steps[3].conditions_count": 1, "steps[3].selects_count": 1, "steps[3].effects_count": 1},
          "_note": "EB02/015#0 (look at N, up to one revealed into the hand, shuffle) on event 1 scope 1 (placed on VC, as BT09/012#1): "
                   "the top 7, grade 3+ (zone 0x1a0009) with \"God Hand\" (part 566); + D-PR/243#0's step 2 (if you put a card into "
                   "your hand: condition 19, discard one)", "_close": "exact"}
# "if this unit is on VC": no 'this card' filter, and zone 0x20006 (VC other than this) counts the vanguard itself in vgsim
# and no retail row uses it -> your vanguard has this card's name (filter 1) / a different name (filter 3). shortcut: wrong
# only when another copy is your vanguard; upgrade if a 'this unit is on VC' condition is found
ON_VC = lambda cid: dict(zone="0x20001", kind=5, filters=1, filter=1, filter_value=cid, grade=0, grade_compare=0)      # noqa: E731
NOT_ON_VC = lambda cid: dict(zone="0x20001", kind=5, filters=1, filter=3, filter_value=cid, grade=0, grade_compare=0)  # noqa: E731
K005_0 = {"from": "EB02/008#0",
          "entries": {"steps[0].effects[1]": "D-BT02/082#0:steps[0].effects[0]",
                      "steps[1].conditions[0]": VG_COND_REF, "steps[1].effects[0]": "EB02/008#0:steps[0].effects[0]",
                      "steps[2].conditions[0]": VG_COND_REF, "steps[2].effects[0]": "EB02/008#0:steps[0].effects[0]"},
          "set": {"steps[0].effects_count": 2, **at("steps[0].effects[0]", **PC_PUT), "steps": 3,
                  "steps[1].conditions_count": 1, "steps[1].effects_count": 1, **at("steps[1].conditions[0]", **ON_VC(27925)),
                  **at("steps[1].effects[0]", target="0x210000", action=1, amount=2797, duration=2),
                  "steps[2].conditions_count": 1, "steps[2].effects_count": 1, **at("steps[2].conditions[0]", **NOT_ON_VC(27925)),
                  **at("steps[2].effects[0]", target="0x210000", action=1, amount=2795, duration=2)},
          "_note": "EB02/008#0 (VC/RC, when this unit attacks, [CB1]): action 2790, then D-BT02/082#0's effect (action 46 = player "
                   "status 22 GuardianCallLowerLimit on your opponent, target 0x26000e: calls from hand to GC two or more at the "
                   "same time, until end of that battle); step 1 'on VC' (your vanguard is named Battledore Fighter): number 2797 (3000 per point), "
                   "step 2 otherwise (filter 3, a different name): number 2795 (1000 per point), until end of that battle",
          "_close": "APPROX: 'this unit is on VC' = your vanguard has this card's name (another copy as vanguard would give "
                    "the RC one 3000 each); action 46 is the game's own"}
K006_0 = {"from": "BT01/029#1",
          "entries": {"steps[0].costs[0]": "DZ-BT03/028#0:steps[0].costs[0]", "steps[1].conditions[0]": VG_COND_REF,
                      "steps[1].effects[0]": "BT01/029#1:steps[0].effects[0]", "steps[2].conditions[0]": VG_COND_REF,
                      "steps[2].effects[0]": DRAW},
          "set": {"flags": 1, **at("steps[0].effects[0]", **PC_PUT), "steps": 3,
                  "steps[1].conditions_count": 1, "steps[1].effects_count": 1, **at("steps[1].conditions[0]", **DA_IN_COLUMN),
                  **at("steps[1].effects[0]", **STAND_SELF),
                  "steps[2].conditions_count": 1, "steps[2].effects_count": 1,
                  **at("steps[2].conditions[0]", **ON_VC(27926)),
                  **at("steps[2].effects[0]", target=1, action=5, amount=1)},
          "_note": "BT01/029#1 (ACT {VC}/{RC}) 1/Turn, [{REST} this unit] (DZ-BT03/028#0's cost): action 2790; step 1: another of your "
                   "units with \"Death Army\" in this unit's column (zone 0x1000a + part 535) -> STAND this unit; step 2: your "
                   "vanguard is named Death Army Point Capture -> draw",
          "_close": "APPROX: 'if this unit is on VC' = your vanguard has this card's name (another copy as vanguard would let "
                    "the RC one draw too)"}
K007_0 = gb(1, {"from": "BT09/024#0", "clear": ["steps[0].selects[0]"],
                "entries": {"steps[0].costs[0]": "EB01/019#0:steps[0].costs[0]", "steps[0].effects[0]": DRAW,
                            "steps[1].conditions[0]": COUNT, "steps[1].effects[0]": DRAW},
                "set": {**at("steps[0].conditions[0]", **cond(1077)), "steps[0].selects_count": 0,
                        **at("steps[0].effects[0]", target=1, action=5, amount=1), "steps": 2,
                        "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                        **at("steps[1].conditions[0]", **cond(2790, count=2, count_compare=2)), **at("steps[1].effects[0]", **PC_PUT)},
                "_note": "BT09/024#0 (RC, end of the battle this unit attacked a vanguard: event 123) with condition 1077 (gc1.c: the "
                         "attack in this battle did not hit), [retire this unit] (EB01/019#0's cost) -> draw; step 1: 2 or fewer Point "
                         "Counters (condition 2790 <= 2) -> action 2790", "_close": "exact (conditions 1077 / 2790)"})
K008_0 = {"from": "D-LBT01/086#0",
          "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[1]": "D-LBT01/086#0:steps[0].effects[0]"},
          "set": {"flags": 1, **at("triggers[0]", filters=1, filter=2, filter_value=DEATH_ARMY),
                  "steps[0].costs_count": 1, "steps[0].costs[0].cost": CB1, "steps[0].effects_count": 2,
                  **at("steps[0].effects[0]", **STAND_SELF),
                  **at("steps[0].effects[1]", target="0x210000", action=1, amount=2795, duration=1)},
          "_note": "D-LBT01/086#0 (RC, your other rear-guard placed in this unit's column: event 114) 1/Turn, trigger filter "
                   "\"Death Army\" (part 535), [CB1]: STAND this unit, + number 2795 (1000 per Point Counter) until end of turn",
          "_close": "APPROX: the CB1 is always paid (the text waives it when that rear-guard was placed in your main phase)"}
K009_1 = {"from": "BT01/029#1",
          "entries": {"steps[0].costs[0]": "D-SD05/015#0:steps[0].costs[0]", "steps[0].effects[1]": "BT01/029#1:steps[0].effects[0]"},
          "set": {"flags": 1, "steps[0].effects_count": 2, **at("steps[0].effects[1]", **PC_PUT)},
          "_note": "BT01/029#1 (ACT {VC}/{RC}: this unit loses Restraint until end of turn, action 271) 1/Turn with [{REST} one of your "
                   "units] (D-SD05/015#0's cost) + action 2790", "_close": "exact (action 2790)"}
K010_0 = gb(1, {"from": "D-BT06/091#0", "clear": ["steps[0].costs[0]"],
                "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[1]": "D-BT06/091#0:steps[0].effects[0]",
                            "steps[1].conditions[0]": VG_COND_REF, "steps[1].effects[0]": "BT01/029#1:steps[0].effects[0]"},
                "set": {"flags": "0x10000", "steps[0].costs_count": 0, "steps[0].conditions_count": 1,
                        **at("steps[0].conditions[0]", **cond(2790, count=1, count_compare=1)),
                        "steps[0].selects[0].place": 7, "steps[0].effects_count": 2,
                        **at("steps[0].effects[0]", target=1, action=2791, amount=0, amount2=0, duration=0),
                        **at("steps[0].effects[1]", target="0x1b0000", action=29),
                        "steps": 2, "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                        **at("steps[1].conditions[0]", **DA_IN_COLUMN), **at("steps[1].effects[0]", **STAND_SELF)},
                "_note": "D-BT06/091#0 (discarded from your hand during your turn: event 22; call this card as {REST}) to a back row "
                         "{RC} (select place 7, DZ-BT05/022#0); the [remove a Point Counter] cost = condition 2790 >= 1 + action 2791 "
                         "first; step 1: a \"Death Army\" unit in this unit's column -> STAND this unit",
                "_close": "APPROX: 'remove one of your Point Counters' is an effect after the 'use it?' prompt (flags 0x10000, "
                          "as 'you may'), not a cost (no cost type for it)"})
K017_1 = {"from": "D-BT07/090#0",
          "entries": {"steps[0].conditions[0]": COUNT, "steps[0].costs[0]": "DZ-BT06/FFR18#1:steps[0].costs[0]",
                      "steps[0].costs[1]": "DZ-BT06/FFR18#1:steps[0].costs[1]", "steps[1].conditions[0]": COUNT,
                      "steps[1].effects[0]": DRAW, "steps[2].effects[0]": DRAW,
                      "steps[2].effects[1]": "D-BT07/090#0:steps[0].effects[0]"},
          "set": {"circle_count": 1, "circle": 1, "flags": 1, "steps[0].conditions_count": 1, "steps[0].costs_count": 2,
                  **at("steps[0].conditions[0]", **cond(7, zone="0x30007", filters=1, filter=912, filter_value=1, count=1, count_compare=1)),
                  **at("steps[0].effects[0]", **PC_PUT), "steps": 3,
                  "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", **cond(7, zone="0x30007", filters=1, filter=912, filter_value=1, count=2, count_compare=1)),
                  **at("steps[1].effects[0]", **PC_PUT),
                  "steps[2].effects_count": 2,
                  **at("steps[2].effects[0]", target="0x200000", action=17, amount=0, amount2=0, duration=0),
                  **at("steps[2].effects[1]", target="0x200000", action=1, amount=2797, duration=2)},
          "_note": "D-BT07/090#0 (your rear-guard attacks: event 176; target 0x200000 = that unit) on VC, 1/Turn, [CB1 & turn a G "
                   "zone card face up] (DZ-BT06/FFR18#1): one Point Counter per {REST} front row rear-guard, counted BEFORE the "
                   "stand (steps 0 / 1: count >= 1 / >= 2 on zone 0x30007 + gc1.c filter 912 = {REST}); step 2: STAND it, number "
                   "2797 (3000 per Point Counter) until end of battle",
          "_close": "exact (action 2790 + number 2797). shortcut: step 0's '>= 1 rested front row RG' cancels the ability when "
                    "none is rested (a front row attacker is always rested; only a back row attacker could miss it)"}
K019_1 = {"from": "BT02/019#1", "clear": ["steps[0].costs[0]", "steps[0].selects[0]"],
          "entries": {"steps[1].conditions[0]": COUNT, "steps[1].costs[0]": CB_COST, "steps[1].effects[0]": DRAW},
          "set": {"steps[0].costs_count": 0, "steps[0].selects_count": 0, **at("steps[0].effects[0]", **PC_PUT), "steps": 2,
                  "steps[1].conditions_count": 1, "steps[1].costs_count": 1, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", **cond(7, zone="0x40001", count=4, count_compare=2)), "steps[1].costs[0].cost": CB1,
                  **at("steps[1].effects[0]", target=1, action=5, amount=1)},
          "_note": "BT02/019#1's trigger (placed on GC: event 6 scope 1) -> action 2790; step 1 (cost in the step, as DZ-BT01/055#2): "
                   "4 or fewer cards in hand -> [CB1], draw", "_close": "exact (action 2790)"}
STEP3_REST = {   # merged per ability after the OWN.update blocks below (a plain update would replace a card's other rows)
    "GS-TD02/001": {0: K001_0},
    "GS-TD02/002": {0: K002_0},
    "GS-TD02/005": {0: K005_0},
    "GS-TD02/006": {0: K006_0},
    "GS-TD02/007": {0: K007_0},
    "GS-TD02/008": {0: K008_0},
    "GS-TD02/009": {1: K009_1},
    "GS-TD02/010": {0: K010_0},
    "GS-TD02/017": {1: K017_1},
    "GS-TD02/019": {1: K019_1},
}
OWN.update({
    "GS-TD02/001": {1: K001_1},
    "GS-TD02/002": {1: STAND_IF_PC},
    "GS-TD02/003": {1: STAND_IF_PC},
    "GS-TD02/004": {0: K004_0, 1: ENGINE_RULE("up to five Point Counters"),
                    2: ENGINE_RULE("+1 Point Counter when your unit's attack hits (event 24)"),
                    3: ENGINE_RULE("all Point Counters removed at the end of your turn (event 70)")},
    "GS-TD02/011": {0: K011_0},
})
OWN.update({
    "GS-TD02/009": {0: RESTRAINT},
    "GS-TD02/012": {0: SENTINEL, 1: PERFECT_ANY, 2: VC_DRAW},
    "GS-TD02/013": {0: HEAL_TEXT},
    "GS-TD02/019": {0: G_GUARDIAN},
})
for _code, _rows in STEP3_REST.items():
    OWN.setdefault(_code, {}).update(_rows)

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)


# step 4 (2026-12-10): X-Access = engine kaleb_xaccess.c (test engine, VGDD2_ADDON_KALEB). The X-Access paragraph is a kind-8 row
# (the Stride step offers it like a Stride: one pick = Stride OR X-Access) with cost [discard 1]; the engine skips the Stride
# act (state 5) for 27918 / 27938, turns the card face up and fires event 2798 at it: hidden row #2 calls it to a front row RC
# (place 38, gc1.c: open or not) and schedules #3 (end of that turn: action 1946 = into the G zone face up). Leaving the field
# sends a G unit home face up (the exe's card_valid_in_zone). X-Access is NOT a Stride: no 186; event 2799 = "your G unit is
# placed on your circles during your Stride Step" (a Stride or an X-Access, fire_hook).
KX_EV_PLACED = 2799
XA_CID = 27938                                     # GS-TD02/018: the X-Access card of this set
X_ACCESS = {"from": "DZ-BT06/005#0", "entries": {"steps[0].costs[0]": DISCARD},
            "set": {"steps[0].costs_count": 1, "steps[0].costs[0].zone": "0x40001", "steps[0].costs[0].cost": "0x10003"},   # count 1:
            # the AUTHOR's DZ-BT06/005#0 starts with his Heartblaze marker (cost 0x10012) + 2 parts; only [discard 1] stays
            "_note": "DZ-BT06/005#0 (the Stride row, kind 8) with [discard 1] (BT08/087#0's cost): offered in the Stride step; "
                     "kaleb_xaccess.c turns the Stride into X-Access (hidden rows #2 / #3)",
            "_close": "exact (kaleb_xaccess.c)"}
XA_CALL = {"from": "DZ-BT02/057#0", "clear": ["steps[0].costs[0]"],
           "entries": {"steps[0].effects[1]": "D-BT04/019#0:steps[2].effects[0]"},
           "set": {"circle_count": 0, "circle": 0, **at("triggers[0]", join=1, scope=0, event=2798), "steps[0].costs_count": 0,
                   **at("steps[0].selects[0]", zone="0x470002", filters=1, filter=1, filter_value=XA_CID, place=38, chooser=256),
                   "steps[0].effects_count": 2,
                   **at("steps[0].effects[1]", target="0x230000", action=65, amount=3, cond_kind=0)},
           "_note": "X-Access: event 2798 (kaleb_xaccess.c, to this card in the G zone, already turned face up; no circle = heard "
                    "there): call it to a front row RC: the G zone call of G-BT10/008 #1 Yasuie Gouma (Super row, works in game: "
                    "face-up G zone 0x470002 + action 4) on this card's id, place 38 = any front row RC; then D-BT04/019#0's action "
                    "65 schedules row #3 at the end of that turn"}
XA_HOME = {"from": "D-BT04/019#1", "set": at("steps[0].effects[0]", target="0x210000", action=1946),
           "_note": "D-BT04/019#1 (end of that turn: event 35 scope 1) with gc1.c action 1946: this unit into your G zone face up"}
HIDDEN = _super_hidden()
HIDDEN.setdefault("GS-TD02/018", []).extend([XA_CALL, XA_HOME])   # rows #2 / #3 (2 paragraphs)
K001_2 = {"from": "BT03/026#1",
          "entries": {"steps[0].costs[0]": SB_COST, "steps[1].conditions[0]": VG_COND_REF, "steps[1].effects[0]": DRAW},
          "set": {"circle_count": 1, "circle": 1, "flags": 1, **at("triggers[0]", join=2, scope=1, event=1),
                  **at("triggers[1]", join=2, scope=0, event=KX_EV_PLACED), "steps": 2, "steps[0].costs_count": 1,
                  "steps[0].costs[0].cost": "0x10002",
                  "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", zone="0x20009", kind=5, filters=0, filter=0, filter_value=0, grade=4, grade_compare=1),
                  **at("steps[1].effects[0]", **PC_PUT)},
          "_note": "BT03/026#1 (placed on VC: draw) on VC, 1/Turn, [SB1], OR event 2799 (your G unit placed in your Stride Step); "
                   "step 1: your vanguard grade 4+ (zone 0x20009) -> action 2790", "_close": "exact (event 2799 + action 2790)"}
HAND.setdefault("GS-TD02/001", {})[2] = K001_2
HAND.setdefault("GS-TD02/018", {})[0] = X_ACCESS
# 2026-12-10 user report fixes (notes/sets/kaleb_customs_plan_20261210.md "User report"): 018 #1. G zone cost = Super row
# 4520#1's cost 1 (zone 0x470003, cost 0x1001c) without its name filter; "gets Triple Drive" = action 72 (D-BT02/016#0).
G_FLIP = (DISCARD, {"zone": "0x470003", "cost": "0x1001c", **NOF})   # entries take retail refs only
K018_1 = with_header({"from": "BT04/013#0",
                      "entries": {"steps[0].effects[0]": GRANT_SELF, "steps[1].selects[0]": "D-BT02/016#0:steps[0].selects[0]",
                                  "steps[1].effects[0]": "D-BT02/016#0:steps[0].effects[0]", "steps[1].effects[1]": CHOSEN_POWER},
                      "clear": ["steps[0].selects[0]"],
                      "set": {"steps": 2, "steps[0].costs_count": 2, "steps[0].selects_count": 0, "steps[0].effects_count": 1,
                              **at("steps[0].effects[0]", target="0x210000", action=88, amount=4, duration=1),
                              "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 1,
                              "steps[1].effects_count": 2,
                              **at("steps[1].effects[1]", target="0x1b0000", action=1, amount=5000, duration=1)},
                      "_note": "BT04/013#0 (event 2: placed on RC) [CB1 & turn a face down G zone card face up]: this unit gets hidden "
                               "row #4 (D-SS05/001#1: RC 1/Turn, end of the battle this unit attacked, STAND it) until end of turn "
                               "(action 88); step 1: one of your vanguards (D-BT02/016#0) gets Triple Drive (action 72) and +5000",
                      "_close": "APPROX: 'during your vanguard's first battle this turn' = until end of turn (wrong only for a "
                                "vanguard that battles twice in one turn)"},
                     cost=(CB(1), G_FLIP))
HAND["GS-TD02/018"][1] = K018_1
HIDDEN["GS-TD02/018"].append({"from": "D-SS05/001#1", "_note": "row #4: granted by #1 (D-SS05/001#1: AUTO RC 1/Turn, event 11 "
                                                                  "end of the battle this unit attacked, STAND this unit)"})
STATS = {}

# 2026-12-10 user report: 003 #0 with kaleb_clan.c filter 932 (the lowest power among its owner's rear-guards, ties pass)
K003_0 = {"from": "D-PR/186#0", "clear": ["steps[0].conditions[0]"],
          "entries": {"steps[1].conditions[0]": COUNT, "steps[1].effects[0]": "DZ-BT07/046#1:steps[0].effects[1]"},
          "set": {"steps[0].conditions_count": 0, **at("steps[0].selects[0]", filters=1, filter=932, filter_value=0),
                  "steps": 2, **at("steps[1]", conditions_count=1, costs_count=0, selects_count=0, effects_count=1),
                  **at("steps[1].conditions[0]", **cond(59)),
                  **at("steps[1].effects[0]", target="0x210000", action=65, amount=2, duration=1)},
          "_note": "D-PR/186#0 (RC, this unit's attack hits a vanguard: retire one of the opponent's rear-guards) without its soul "
                   "condition, select filter 932 (kaleb_clan.c: the lowest power); step 1: kind 59 (this ability retired a card) "
                   "-> action 65 schedules hidden row #2 (DZ-BT07/046#2: at the end of that turn, retire this unit)",
          "_close": "exact (filter 932, kaleb_clan.c)"}
HAND.setdefault("GS-TD02/003", {})[0] = K003_0
HIDDEN.setdefault("GS-TD02/003", []).append({"from": "DZ-BT07/046#2", "_note": "row #2: scheduled by #0 (end of that turn, retire this unit)"})

# ---- 2026-12-11 piece G: G Orders (engine kaleb_clan.c; plan notes/sets/kaleb_customs_plan_20261210.md). A G Order is a type-22
# card in the G zone (make_specs "G Order" -> 22; _g_units gives it no Stride row). Condition 2795 = released (both vanguards
# grade 3+) and you played no G Order this turn; action 2795 = you played one; a face-up G Order is not a G unit for Generation
# Break (gc1_gb_hook). 2026-12-12 Kaleb report: a played G Order goes to the drop (kaleb_clan.c action 2796: its G zone home
# cleared, then the game's action 20); shortcut: 'put into your deck -> G zone face up instead' is not built (no card does it).
GORDER_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the G Order rules: kaleb_clan.c condition 2795 (released + one a turn), action 2795, a face-up G Order is "
                        "not a G unit for GB; no effect of its own",
               "_close": "exact (kaleb_clan.c); the played G Order goes to the drop (action 2796); a G Order put into the deck is not sent to the G zone (no card does it)"}
GORDER_MARK = {"target": 1, "action": 2795, "amount": 0, "amount2": 0, "duration": 0}   # target 1 = you (as PC_PUT)
SENTINEL_KW = 1                                    # BT01/011#0 "{CONT}:Sentinel" = keyword 1 (filter 8 = has an ability with keyword V)
K020_1 = {"from": "BT01/008#1",
          "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT, "steps[0].costs[0]": DISCARD,
                      "steps[0].costs[1]": DISCARD, "steps[0].effects[0]": DRAW, "steps[0].effects[1]": DRAW,
                      "steps[0].effects[2]": "D-BT05/054#0:steps[0].effects[0]", "steps[1].effects[0]": DRAW},
          "set": {"circle_count": 1, "circle": 24, "flags": "0x10000", "steps": 2,
                  **at("steps[1]", conditions_count=0, costs_count=0, selects_count=0, effects_count=1),
                  **at("steps[1].effects[0]", target="0x230000", action=2796, amount=0, amount2=0, duration=0),   # 0x23 = this CARD (any zone; 0x21 = this unit on a circle / GC: nothing in the G zone)
                  **at("triggers[0]", join=1, scope=0, event=476, grade=0, filters=0, filter=0, filter_value=0),
                  **at("steps[0]", conditions_count=2, costs_count=2, selects_count=1, effects_count=3),
                  **at("steps[0].conditions[0]", **cond(2795)),
                  **at("steps[0].conditions[1]", **cond(5, zone="0x5f000e", filters=1, filter=8, filter_value=SENTINEL_KW)),
                  **at("steps[0].costs[1]", zone="0x470003", cost="0x1001c", filters=1, filter=1, filter_value=27940),
                  **at("steps[0].selects[0]", zone="0x10001", number="0x10001"),
                  **at("steps[0].effects[0]", **GORDER_MARK), **at("steps[0].effects[1]", **PC_PUT),
                  **at("steps[0].effects[2]", target="0x1b0000", action=109, amount=1, amount2=1000, duration=1)},
          "_note": "AUTO on circle 24 (face down in the G zone, gc1.c Gaoield; the G zone hears every event) on event 476 (the "
                   "beginning of your drive step, Daikaiser DZ-BT09/008 #2), may: condition 2795 (kaleb_clan.c: both vanguards "
                   "grade 3+, no G Order played by you this turn) + your opponent's GC (0x5f000e, Daikaiser's zone) has a card "
                   "with Sentinel (filter 8 = keyword 1, BT01/011#0); [discard 1 & turn this face down Counter Sweep face up "
                   "(super:4520#1's G zone cost on this card's name)]: action 2795, a Point Counter (2790), one of your units "
                   "(BT01/008#1's select on 0x10001) +1000 per your {REST} unit until end of turn (D-BT05/054#0's action 109); step 1: "
                   "this card into the drop zone (kaleb_clan.c action 2796)",
          "_close": "APPROX: 'when your opponent's Sentinel is placed on GC' = at the beginning of your drive step while your "
                    "opponent has a Sentinel on GC (no event for a Sentinel placed on GC exists)"}
HAND.setdefault("GS-TD02/020", {}).update({0: GORDER_TEXT, 1: K020_1})
