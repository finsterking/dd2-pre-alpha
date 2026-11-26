"""Hand encodings for PR Generation Stride (Mar 2015) in mod vintage_pr (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith("[G Guardian]"):   # G guardians: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), PR/040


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
# (template line for G-BT01's LB4 enablers removed: no PR card is one)
# 2026-11-21 PR/0326 Brillian Blister (deck "がんばれ虫のぐんだん"): the Super row (event 283 placed on GC from hand, choose the
# opponent's vanguard 0x2000e) with their action 906 -> retail 146 "cannot {STAND}" (BT02/076#0) for duration 1 (end of turn)
OWN["PR/0326"] = {0: {"from": "super:26041#0", "set": {"steps[0].effects[0].action": 146, "steps[0].effects[0].amount": 0},
                      "_note": "Super 26041#0 (event 283, opponent's VG) with retail action 146 cannot stand (BT02/076#0), duration 1",
                      "_close": "INEXACT: action 146 is the retail 'cannot stand during the next stand phase' status; whether the exe "
                                "also blocks a stand by effects in this turn with duration 1 is not proven"}}

# 2026-11-21 (user: "there better not be any cards that are text only") - the three text-only rows + Bellog's grant, built
# from engine pieces other sets already use:
# PR/0080EN #0 Pentagonal Magus: Super 2672#0's frame (VC, LB4, attacks a VG) with EB07/004's declaration (engine declare.c:
# 1050 + select an Oracle Think Tank card of the deck + action 520, 1051 reveal the top) and their +5000/+1 step on 1052 (right)
OTT = 3
OWN["PR/0080EN"] = {0: {
    "from": "super:2672#0",
    "steps": {"1": "BT04/039#0:0", "2": "BT06/004#0:1", "3": "super:2672#0:1"},
    "clear": ["steps[0].effects[0]", "steps[0].effects[1]"],
    "set": {"steps": 4, "steps[0].effects_count": 0,
            **at("steps[1]", conditions_count=1), **at("steps[1].conditions[0]", kind=1050, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[2]", conditions_count=1), **at("steps[2].conditions[0]", kind=1051, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[1].selects[0]", filters=1, filter=16, filter_value=OTT, number="0x10001", chooser=0),
            "steps[1].effects_count": 1, **at("steps[1].effects[0]", action=520, target="0x1b0000", amount=0),
            **at("steps[3].conditions[0]", kind=1052, zone=0, **NOF, count=0, count_compare=0)},
    "_note": "Super 2672#0 frame (VC LB4, event 12) + EB07/004's declaration (declare.c 1050 / 520, 1051 reveal, 1052 right): "
             "this unit +5000/+1 until end of that battle",
    "_close": "exact in play: the declaration picks an Oracle Think Tank card of your deck (EB07/FC02's declare.c form; a "
              "name not in the deck can never be revealed)"}}
# PR/0209 #0 Adora: Super 4251#0 with G-FC02/028 Dehtail's fix (remember the chosen opponent's rear-guard with action 174
# slot 0, call the revealed grade 0 to its RC = place 20 instead of their place 44), may pay the cost
OWN["PR/0209"] = {0: {
    "from": "super:4251#0",
    "set": {**MAY, "steps[0].effects_count": 2, **at("steps[0].effects[1]", action=174, amount=0, target="0x1b0000"),
            "steps[1].selects[0].place": 20},
    "_note": "Super 4251#0 (hits a VG, CB1 Witch): the opponent reveals 5, chooses a grade 0, calls it to the chosen RC "
             "(Dehtail G-FC02/028: action 174 + place 20), shuffles",
    "_close": "exact (place 20 + action 174, as G-FC02/028)"}}
# PR/0327 #0 Flower Pistol: GB1, event 64 (another of your units placed on RC); select the event card (query 0x2E, all) and
# gc1.c action 915 (G-BT04/042 Flower Screen: this unit also regarded as select 0's card) until end of turn
OWN["PR/0327"] = {0: {
    "from": "super:26042#0",
    "set": {"triggers[0].event": 64, "steps[0].selects_count": 1,
            **at("steps[0].selects[0]", zone="0x2e0000", number="0x10001", chooser=0, **NOF),
            **at("steps[0].effects[0]", action=915, amount=0, target="0x210000", duration=1)},
    "_note": "Super 26042#0 (GB1) on event 64 (your other unit placed on RC): select the event card (0x2E), gc1.c 915 "
             "(as G-BT04/042) on this unit until end of turn",
    "_close": "ok (inferred: a select on query 0x2E takes the event card, as vgsim's zone_cards)"}}
# PR/0316 Bellog: the grant restored (action 88 amount 1 on your chosen vanguard until end of that battle) + hidden row 1 =
# event 417 (end of the battle this unit was attacked) + gc1.c condition 1077 (that attack did not hit): choose one of your
# opponent's REST rear-guards (filter 912 value 1, as G-BT09) and retire it
OWN["PR/0316"] = {0: {"from": "super:26032#0",
                      "_note": "Super 26032#0 (GB1, placed on GC: choose your vanguard, it gets hidden row 1 until end of that "
                               "battle)", "_close": "exact"}}
HIDDEN_OWN = {"PR/0316": [{
    "from": "super:26032#1",
    "set": {"triggers[0].event": 417, "triggers[0].scope": 0, "triggers[0].grade": 0, **at("triggers[0]", **NOF),
            "steps[0].conditions_count": 1,
            **at("steps[0].conditions[0]", kind=1077, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[0].selects[0]", filters=1, filter=912, filter_value=1)},
    "_note": "granted VC row: event 417 (end of the battle this unit was attacked) + 1077 (not hit): retire one of the "
             "opponent's REST rear-guards (filter 912 1)",
    "_close": "exact (event 417, gc1.c 1077, filter 912)"}]}

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _code, _rows in HIDDEN_OWN.items():
    HIDDEN.setdefault(_code, []).extend(_rows)
STATS = {}
