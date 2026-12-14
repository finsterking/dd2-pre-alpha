"""Hand encodings for G-BT10 Generation Stride (Mar 2015) in mod vintage_g_bt10 (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}")):   # G guardians: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT01/040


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

# 2026-11-26 c3-builder-b: 001 Draganger, Ogma #1 Ritual 5 (keyword 22, active 1/5 = the Super row's own header, standard
# D-PR/1038). Their 909 "per retired, the opponent drops a card" -> G-FC03/010's step 1 (super:31108#1:1: chooser 1, number
# 952 = your cards this resolution retired) on zone 0x7D0018 (0x7D = RC + hand, low 0x18 = the opponent's, they choose) with
# action 20 (put into drop: a rear-guard is retired, a hand card is put into the drop); their 808 "3+" -> 1082 (ALL cards this
# resolution retired, both sides = "rear-guards put into the drop zone by both fighters"; hand cards are not counted)
OWN["G-BT10/001"] = {1: {"from": "super:15569#1", "steps": {"1": "super:31108#1:1", "2": "super:15569#1:1"},
                         "set": {"steps": 3, "steps[0].effects_count": 1,
                                 "steps[1].selects[0].zone": "0x7d0018", "steps[1].selects[0].number": (952 << 16) | 1,
                                 "steps[1].effects[0].action": 20,
                                 "steps[2].conditions[0].kind": 1082, "steps[2].conditions[0].subject_value": 0},
                         "_note": "Super row 15569#1 (ACT VC 1/turn, Ritual 5 = keyword 22 1/5, CB1 + SB1 + G card face up: retire "
                                  "up to five grade 1 RGs; the opponent puts that many cards from hand / RC into the drop (952, "
                                  "zone 0x7D0018, action 20); 3+ rear-guards retired in total (1082) -> draw 1)",
                         "_close": "exact (keyword 22 1/5; 952 / 1082 G test engine, FC03/010 shape; zone 0x7D0018 RC + hand "
                                   "probed in vgsim, not yet in game)"}}
# 007 Gaia Dynast #2 "when your rear-guard is retired by this unit": their 802 was imported as 1074 (THIS card's previous
# position = RC: never true for a VC unit, cancelled 3784 / 3784 in 0.1.4). The row is VC only, so "by this unit" = "by your
# vanguard's ability" = the exe's own condition 55 (event records flags 0xd) on event 415 (your rear-guard is retired)
OWN["G-BT10/007"] = {2: {"from": "super:15577#2",
                         "set": {"steps[0].conditions[1].kind": 55, "steps[0].conditions[1].count": 0,
                                 "steps[0].conditions[1].count_compare": 0},
                         "_note": "Super row 15577#2 (VC GB3, your rear-guard retired (415) by your vanguard's ability (cond 55), "
                                  "may CB1: call that card (event card 0x2E) to RC, it and this unit +3000 EOT)",
                         "_close": "exact (cond 55 = by your vanguard's ability; the row works on VC only = this unit)"}}
# 054 / 076 "when this unit is placed on RC due to the effect of a card": their 802 was imported as 1074 (previous position
# RC: never true on a placement, cancelled 269 / 177 in 0.1.4) -> the exe's condition 125 (the event was caused by your card's
# ability: a call from hand has no source). 011 #1 "retired from RC for the effect or cost of your card": event 144 + 1074 kept,
# + 125 in slot 2 (an opponent's retire has their source)
_BY_CARD = {"kind": 125, "count": 0, "count_compare": 0}
OWN["G-BT10/054"] = {0: {"from": "super:15716#0", "set": {f"steps[0].conditions[1].{k}": v for k, v in _BY_CARD.items()},
                         "_note": "Super row 15716#0 (GB1, placed on RC (event 2) by a card's effect (cond 125): may +2000 and "
                                  "Boost EOT)", "_close": "exact (cond 125 = caused by your card's ability)"}}
OWN["G-BT10/076"] = {0: {"from": "super:15738#0",   # their row has no GB check (054's twin has it): GB1 as 054 in slot 0
                         "set": {"steps[0].conditions_count": 2, "steps[0].conditions[0].kind": 7,
                                 "steps[0].conditions[0].zone": "0x470002", "steps[0].conditions[0].count": 1,
                                 "steps[0].conditions[0].count_compare": 1, "steps[0].conditions[1].index": 1,
                                 **{f"steps[0].conditions[1].{k}": v for k, v in _BY_CARD.items()}},
                         "_note": "Super row 15738#0 (GB1, placed on RC (event 2) by a card's effect (cond 125): may +2000 and "
                                  "Boost EOT)", "_close": "exact (cond 125 = caused by your card's ability)"}}
OWN["G-BT10/011"] = {1: {"from": "super:15581#1",   # their 802 count 9 (slot 0) = "for the effect or cost of your card" -> 125
                         "set": {**{f"steps[0].conditions[0].{k}": v for k, v in _BY_CARD.items()}},
                         "_note": "Super row 15581#1 (retired from RC (144) by your card's effect or cost (125), a "
                                  "vanguard with Luard (part 124): draw 1)", "_close": "exact (cond 125: an effect or a cost of your card)"}}
# 024 Hallborn: their 2nd trigger is their own event 499 (sub-event "retired from GC"): no native event for "your unit is
# retired from GC" (333 = the opponent's, 47 / 482 = this unit), so the row keeps its 415 half (your grade 2 rear-guard with
# Brave retired: filter 22 = 2, filter 8 = 57 Brave marker) and the 499 trigger is emptied (bt15 / bt16 shape)
OWN["G-BT10/024"] = {0: {"from": "super:15594#0",
                         "set": {"triggers[0].join": 1, "triggers[0].filter2": 8, "triggers[0].filter2_value": 57,
                                 **{f"triggers[1].{k}": 0 for k in ("join", "event", "grade", "filters", "filter",
                                                                    "filter_value", "filter2", "filter2_value")},
                                 "steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002"},
                         "_note": "Super row 15594#0 (RC GB1, SB1 + retire this: your grade 2 rear-guard with Brave retired "
                                  "(415) -> return it to hand)",
                         "_close": "INEXACT: 'or GC' is missing (their event 499 sub-event; no native 'your unit retired from "
                                   "GC' event, g-engine)"}}
# text-only pass (0.1.7): 027 #1 Unite "put into your G zone from VC" = test event 1955 (as G-CHB02/003 #2) + Unite cond
# 1000 subject 50 >= 2 (as 012 #0); 056 retired from GC = event 47 + GB1 + "no card into your damage zone this turn" =
# 1088 == 0 (their 370 zone 0x5f0001 cmp 5); 068 #1 = event 367 (retired from RC by a card's effect during your turn) + 125
OWN["G-BT10/027"] = {1: {"from": "super:15597#1",
                         "set": {"triggers[0].event": 1955, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                 "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                                 "steps[0].conditions[0].kind": 1000, "steps[0].conditions[0].zone": 0,
                                 "steps[0].conditions[0].subject": 50, "steps[0].conditions[0].count": 2,
                                 "steps[0].conditions[0].count_compare": 1},
                         "_note": "Super row 15597#1 (Unite: into the G zone from VC (955), 2+ calls this turn: CC1 + SC1)",
                         "_close": "exact (test engine event 1955; Unite = history 50 >= 2 as 012 #0)"}}
OWN["G-BT10/056"] = {0: {"from": "super:15718#0",
                         "set": {"steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002",
                                 "steps[0].conditions[1].kind": 1088, "steps[0].conditions[1].zone": 0,
                                 "steps[0].conditions[1].count": 0, "steps[0].conditions[1].count_compare": 5},
                         "_note": "Super row 15718#0 (GB1, put into the drop from GC (47), no card into your damage zone this "
                                  "turn (1088 == 0), may SB1: draw)", "_close": "exact (test engine condition 1088)"}}
OWN["G-BT10/068"] = {1: {"from": "super:15730#1", "clear": ["steps[0].conditions[1]"],
                         "set": {"triggers[0].event": 367, "steps[0].conditions_count": 1,
                                 "steps[0].conditions[0].kind": 125, "steps[0].conditions[0].count": 0,
                                 "steps[0].conditions[0].count_compare": 0},
                         "_note": "Super row 15730#1 (retired from RC by your card's effect during your turn (367 + 125), CB1: "
                                  "look at 3, an Ancient Dragon called to an open RC, the rest to the deck bottom)",
                         "_close": "INEXACT: retired for a COST is missed (367 = by an effect) and the source's 'Ancient "
                                   "Dragon' name is not checked (no condition with filters on any source; 1026 = vanguard only)"}}
# 042 #1 Bloom (VC, a G unit): the importer's filter 1 = 25142 ("same name as card 25142") compares the G unit's PRINTED
# name only; on RC a unit can only share its heart's name (never triggered in 0.1.4 fights; 0.1.8 probe: heart copy called,
# nothing). The row is VC only, so "same card name as this unit" = gc1.c filter 910 (a name of the unit on your VC)
OWN["G-BT10/042"] = {1: {"from": "super:15704#1",
                         "set": {"triggers[0].event": 64, "triggers[0].grade": 0, "triggers[0].filters": 1,
                                 "triggers[0].filter": 910, "triggers[0].filter_value": 0,
                                 "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                         "_note": "Super row 15704#1 (Bloom, VC: your other unit sharing this unit's name (filter 910 = a name "
                                  "of your vanguard, heart included) placed on RC (64): it and this unit +8000 EOT)",
                         "_close": "exact (test engine filter 910 as a trigger filter; probe c3b_bt10_017_probe.py)"}}
# 802 re-audit (commander / g-engine 2026-11-26): the Super's 802 is a family (5 = previous position RC = 1074, 9 = for the
# effect or cost of your card, 10 = by your card's effect (+ subject pair on the source), 15 = by this unit, 16 = engorged).
# 032 #0 count 9 -> 125; 074 #0 step 0 count 9 -> 125, step 1 count 10 + source filter 8 = 62 ("retired due to the effect of
# engorge") -> 1026 (by your vanguard's ability + filter pairs on the source): exact for a vanguard's Engorge only
OWN["G-BT10/032"] = {0: {"from": "super:15694#0",
                         "set": {"steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002",
                                 **{f"steps[0].conditions[1].{k}": v for k, v in _BY_CARD.items()},
                                 "steps[0].conditions[1].zone": 0},
                         "_note": "Super row 15694#0 (RC 1/turn GB1: your rear-guard retired (415) by your card's effect or "
                                  "cost (125): may bind it face up)", "_close": "exact (802 count 9 = cond 125)"}}
OWN["G-BT10/074"] = {0: {"from": "super:15736#0",
                         "set": {**{f"steps[0].conditions[0].{k}": v for k, v in _BY_CARD.items()},
                                 "steps[1].conditions[0].kind": 1026, "steps[1].conditions[0].zone": 0,
                                 "steps[1].conditions[0].subject": 0, "steps[1].conditions[0].subject_value": 0,
                                 "steps[1].conditions[0].filters": 1, "steps[1].conditions[0].filter": 8,
                                 "steps[1].conditions[0].filter_value": 62, "steps[1].conditions[0].count": 0,
                                 "steps[1].conditions[0].count_compare": 0},
                         "_note": "Super row 15736#0 (GB1, retired from RC (144) by your card's effect or cost (125), may CB1: "
                                  "to hand; by Engorge (1026: your vanguard's ability, source with an Engorge row) -> CC1)",
                         "_close": "INEXACT: the CC1 half checks a VANGUARD's Engorge only (1026); a rear-guard's Engorge "
                                   "(Desperado / Savage Head on RC) gives no CC (no condition with filters on any source)"}}
# 043 #0 Nicola Bloom on RC / GC (0.1.10): their 499 sub-event 16 -> two triggers (join 2 each, as 024's Super row): 64 (another
# of your units placed on RC) and 910 (otherev.c: a unit placed on GC from your hand, fired to all your cards), each with
# filter 1 = 25143 (same name as this card); the select's filter 9 (Super-only) -> zone 0x130001 (your RC + GC)
OWN["G-BT10/043"] = {0: {"from": "super:15705#0",
                         "set": {"triggers[0].join": 2, "triggers[0].event": 64, "triggers[0].grade": 0,
                                 "triggers[0].filters": 1, "triggers[0].filter": 1, "triggers[0].filter_value": 25143,
                                 "triggers[1].join": 2, "triggers[1].event": 910, "triggers[1].filters": 1,
                                 "triggers[1].filter": 1, "triggers[1].filter_value": 25143,
                                 "steps[0].selects[0].zone": "0x130001", "steps[0].selects[0].filters": 1,
                                 "steps[0].selects[0].filter2": 0, "steps[0].selects[0].filter2_value": 0},
                         "_note": "Super row 15705#0 (Bloom RC/GC GB1: another Nicola placed on RC (64) or on GC from hand "
                                  "(910): up to two Nicola on your RC / GC +4000 / +5000 shield EOT)",
                         "_close": "INEXACT: GC = placed from HAND only (910; intercepts and GC calls from the deck miss) and "
                                   "Nicola itself guarding from hand also triggers it (no 'other than this' trigger filter)"}}
# 049 #0 Fergus (0.1.11 re-import, template map_905_results): number 959 = what step 1's condition 0 finds = EVERY revealed card
# (no grade test), i.e. "up to 3 to hand"; the text takes ONE card of the lowest grade -> exactly one (0x10001), INEXACT
OWN["G-BT10/049"] = {0: {"from": "super:15711#0", "clear": ["steps[0].effects[1]"],   # their 905 helper (as the importer)
                         "set": {"steps[1].selects[0].number": "0x10001"},
                         "_note": "Super row 15711#0 (placed on RC, discard a grade 1 or less: reveal 3, one to hand, the rest "
                                  "to the drop)",
                         "_close": "INEXACT: 'one of the cards with the LOWEST grade' is not checked (any revealed card; their "
                                   "905 amount2 -9 = lowest grade, no piece; the template's 959 took every revealed card)"}}
# 013 #2 Unite on GC: Unite = condition 1000 subject 50 (EntryRearguard history >= 2) as 012 #0, which works for RC calls;
# placed on GC happens on the opponent's turn, where a guard from hand writes no 50 record (vgsim _do_guard; exe unknown)
OWN["G-BT10/013"] = {2: {"from": "super:15583#2",
                         "_note": "Super row 15583#2 (Unite, placed on GC, may put a RG on the deck bottom: +15000 shield)",
                         "_close": "INEXACT: Unite counts EntryRearguard (history 50) only and a guard writes none (exe: "
                                   "FightActCallGuardian / PutGuardian / Intercept write no record, g-engine 2026-11-26; vgsim "
                                   "matches), so it cannot be true on GC: waits for a GC-call count piece"}}
# 2026-11-26 c3-builder-b (G-BT10 0.1.1): Engorge cluster (engorged = hidden marker row keyword 201, importer STATES)
ENGORGED_MARKER = {"from": "D-BT05/039#1", "set": {"keyword": 201, "kind": 0}, "_note": "engorged (state 1) marker row: keyword 201",
                   "_close": "exact"}
OWN.update({
    # Gigant Flame #1: the Super's two conditions (no other vanguard with "Gaia" = part 472, none of your other units engorged)
    # with their state filter 9 0x2a000001 -> filter 8 = 201 (the engorged marker); action 79 = cannot attack vanguards
    # (retail D-BT07/052#0)
    "G-BT10/016": {1: {"from": "super:15586#1", "set": {"steps[0].conditions[1].filter": 8, "steps[0].conditions[1].filter_value": 201},
                       "_note": "Super row 15586#1: kind 6 no other Gaia vanguard (part 472) + kind 6 none of your other units "
                                "with the engorged marker (filter 8 = 201) -> action 79 (cannot attack vanguards, D-BT07/052#0)",
                       "_close": "exact (action 79 retail; engorged = marker keyword 201)"},
                   # #2: their 912 CONT = gc1.c 918 (as G-TCB01/060): +5000 per your OTHER unit (0x10006) with the marker
                   2: {"from": "super:15586#2", "set": {"steps[0].effects[0].cond_filter": 8, "steps[0].effects[0].cond_filter_value": 201,
                                                        "steps[0].effects[0].amount2": 5000},
                       "_note": "Super row 15586#2: RC GB1, 918 CONT +5000 per your other unit (0x10006) with the engorged marker",
                       "_close": "exact (918 CONT, G test engine; as G-TCB01/060)"}},
    # Fullfire Elk: event 144 + condition 1074 (from RC, as 064 #1); choose your unit with the engorge ability (filter 8 = 62);
    # if it has no engorged marker (kind 6 filter 8 = 201 on 0x1b0000) grant the marker (88 -> hidden row 1) + action 919
    # on it (its event 915 "becomes engorged" fires: Gaia Dynast 007 #3)
    "G-BT10/066": {0: {"from": "super:15728#0", "clear": ["steps[1].selects[0]"],
                       "set": {"steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 1074,
                               "steps[1].conditions[0].filter": 8, "steps[1].conditions[0].filter_value": 201,
                               "steps[1].selects_count": 0,
                               "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].target_filters": 0,
                               "steps[1].effects[0].target_filter": 0, "steps[1].effects[0].target_filter_value": 0,
                               "steps[1].effects[0].cond_kind": 0, "steps[1].effects[0].amount": 1,
                               "steps[1].effects[1].target": "0x1b0000"},
                       "_note": "Super row 15728#0: retired from RC (144 + 1074), choose your unit with engorge (filter 8 = 62), "
                                "not engorged -> marker row 1 (88, until end of turn) + 919 on it",
                       "_close": "INEXACT: 'you may' is not asked (always engorges); exe 919 on a CHOSEN unit is unverified "
                                 "(gc1.c reads the effect's targets; only 0x210000 is proven, G-TCB01)"}},
    # Rusher Erasmo #1: "when this unit is engorged and retired from RC": the marker row is gone once the card leaves RC, and
    # no condition reads "was engorged when it left"; the row fires on every retire from RC
    "G-BT10/064": {1: {"from": "super:15726#1", "set": {"steps[0].conditions_count": 0},   # their 802 count 16 = "engorged" (no
                       # piece); 0.1.10 template flags it, the old 1074 'from RC' was redundant with event 144 (retired from RC)
                       "_note": "Super row 15726#1 (retired from RC, event 144; their cond 802 count 16 'was engorged' dropped)",
                       "_close": "INEXACT: fires on any retire from RC; 'engorged' needs a g-engine piece (the state at the "
                                 "moment the unit left RC, e.g. 1078 count kept on the card's last instance)"}},
})

# g-gaps 2026-11-30 (helper h-bt1x, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_bt10_20261129.py;
# report bench_ggaps/rows/g_bt10_raging_clash_of_the_blade_fangs_report.md). 002#1 held: its 1094 0x0204 counts the cost's discard, exe record unread.
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = set()   # g-gaps-7 2026-11-30: 002#1 proven (exe: discard cost -> FightActDiscard 0x14031f150 writes type 2, 0x14033175a)
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GG_UNPROVEN})
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GG.ROWS[_b].items() if f"{_b}#{_i}" not in _GG_UNPROVEN})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

# Engorge rows: the Super's BT10 rows lack the retire select's chooser 256 (its G-TCB01 rows have it), so "retire one or
# more" retired EVERY other rear-guard (probe c3b_bt10_engorge_probe.py, 0.1.2: 3 of 3 retired when 2 were picked)
for _c, _i in (("G-BT10/007", 1), ("G-BT10/015", 0), ("G-BT10/016", 0), ("G-BT10/061", 0), ("G-BT10/064", 0)):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), "steps[1].selects[0].chooser": 256},
                    "_close": "exact (Engorge as G-TCB01: chooser 256 = choose one or more; probe c3b_bt10_engorge_probe.py)"}

# Counter Charge (0.1.8 probe: 027 "Counter Charge 0"): the Super's CC = action 6 on target 1, no select -> flips nothing
# (G-BT07 0.1.6 finding). Retail shape (DZ-BT01/013 #1, all 226 retail CC rows): select 0x70003 (face-down damage) number
# (N << 16) | 1 + action 6 on 0x1b0000, ALONE in its step. Shared steps: the CC moves to a new last step, the other effect
# into slot 0 (G-BT07 _CC_SPLIT). key -> (CC step, N, kept slot-0 effect or None = CC was the last effect)
_CC_ALONE = {"15592#1": (0, 1), "15695#1": (1, 1), "15712#1": (0, 1), "15736#0": (1, 1), "15756#0": (0, 2)}
_SHIELD5K = dict(index=0, action=2, target="0x210000", amount=5000, duration=2)
_SC1_0 = dict(index=0, action=7, target=1, amount=1, duration=0)
_CC_SPLIT = {"15591#1": (0, 2, _SHIELD5K), "15780#1": (0, 2, _SHIELD5K), "15597#1": (0, 1, _SC1_0),
             "15706#0": (0, 1, _SC1_0), "15577#3": (0, 1, None), "15773#3": (0, 1, None)}
_SUPER_STEPS = {"15591#1": 1, "15780#1": 1, "15597#1": 1, "15706#0": 2, "15577#3": 1, "15773#3": 1}
for _encs in HAND.values():
    for _i, _e in list(_encs.items()):
        _k = str(_e.get("from", ""))[6:]
        _set = dict(_e.get("set", {}))
        if _k in _CC_ALONE:
            _s, _n = _CC_ALONE[_k]
            _set.update({**at(f"steps[{_s}].selects[0]", index=0, zone="0x70003", number=hex((_n << 16) | 1)),
                         f"steps[{_s}].selects_count": 1,
                         **at(f"steps[{_s}].effects[0]", target="0x1b0000", amount=0)})
        elif _k in _CC_SPLIT:
            _s, _n, _keep = _CC_SPLIT[_k]
            _new = _SUPER_STEPS[_k]
            _set.update({"steps": _new + 1, f"steps[{_s}].effects_count": 1,
                         f"steps[{_new}].conditions_count": 0, f"steps[{_new}].costs_count": 0,
                         f"steps[{_new}].selects_count": 1, f"steps[{_new}].effects_count": 1,
                         **at(f"steps[{_new}].selects[0]", index=0, zone="0x70003", number=hex((_n << 16) | 1)),
                         **at(f"steps[{_new}].effects[0]", index=0, action=6, target="0x1b0000", amount=0)})
            if _keep:
                _set.update(at(f"steps[{_s}].effects[0]", **_keep))
        else:
            continue
        _encs[_i] = {**_e, "set": _set,
                     "_note": _e.get("_note", "") + "; CC in the retail shape (select 0x70003 + action 6 on 0x1b, alone in its step)"}

HIDDEN = _super_hidden()
HIDDEN["G-BT10/077"] = [_GG.HIDDEN["G-BT10/077"][2]]   # g-gaps: the helper's row 2 (row-indexed) = first hidden row after #0 / #1
HIDDEN["G-BT10/066"] = [dict(ENGORGED_MARKER)]          # row 1: the marker 066 grants
# Keyword markers (G-BT06 lesson): cards printing a keyword whose row holds GB (or is text only) so filter 8 missed them;
# a no-effect kind-1 row carries the keyword (Rush 51: 040 / 091 / 096 #1 read it; Unite 59; Bloom 52)
# 046 (0.1.8 probe): Brave on its GB1 CONT row (header 15) -> 024 Hallborn's filter 8 = 57 never saw the set's grade 2 Brave
for _kw, _name, _codes in ((51, "Rush", ("009", "090", "094", "100")), (59, "Unite", ("027",)), (52, "Bloom", ("043",)),
                           (57, "Brave", ("046",))):
    for _c in _codes:
        HIDDEN.setdefault(f"G-BT10/{_c}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"})
# 2026-12-09 (vgsim delayed-self-move): 082 Hitodama Handler #1 puts itself into soul as cost and calls Hyakki Vogue "Reverse";
# Super's action 65 held #2 on this card (0x230000), which already left RC. Grant #2 onto the called unit (0x6b0000) with
# event 70 scope 2 on RC acting on "this unit" (0x210000).
HAND["G-BT10/082"][1] = {**HAND["G-BT10/082"][1],
                         "set": {**HAND["G-BT10/082"][1].get("set", {}),
                                 "steps[1].effects[0].action": 88, "steps[1].effects[0].target": "0x6b0000",
                                 "steps[1].effects[0].duration": 1},
                         "_note": HAND["G-BT10/082"][1].get("_note", "") + "; grant #2 to called unit (88 on 0x6b0000)",
                         "_close": "exact (action 88 grants EOT deck-bottom to called unit; self moved as cost)"}
HIDDEN["G-BT10/082"][0] = {**HIDDEN["G-BT10/082"][0],
                           "set": {**HIDDEN["G-BT10/082"][0].get("set", {}),
                                   "kind": 0, "circle_count": 1, "circle": 2,
                                   "triggers[0].event": 70, "triggers[0].scope": 2,
                                   "steps[0].effects[0].target": "0x210000"},
                           "_note": HIDDEN["G-BT10/082"][0].get("_note", "") + "; granted EOT row on RC acting on self (0x210000)",
                           "_close": "exact"}
# Restore direct-card fixes (Teruka Resist stage_teruka_resist.py + stage_gc_grant.py) so apply_hand preserves them:
HAND["G-BT10/014"][1] = {**HAND["G-BT10/014"][1],
                         "set": {**HAND["G-BT10/014"][1].get("set", {}),
                                 **{f"steps[0].effects[1].{k}": 0 for k in ("action", "target", "amount", "duration", "cond_kind", "cond_count")}},
                         "_note": HAND["G-BT10/014"][1].get("_note", "") + " | 2026-12-07 night gc-grant review: steps[0].effects[1] (88) emptied",
                         "_close": "INEXACT: the two rear-guards' 'retired -> hand' is not built (a GC -> other unit grant cannot fire in game; parked); the rest exact"}
HAND["G-BT10/036"][2] = {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                         "_note": "text only (2026-12-07 night gc-grant review): it was super:15698#2; its effect gives the other guardians' 'retired from GC -> deck bottom' (CONT grant) with action 88 from the GC",
                         "_close": "INEXACT: text only (a GC -> other unit grant cannot fire in game; parked)"}
HIDDEN["G-BT10/083"][0] = {**HIDDEN["G-BT10/083"][0],
                           "set": {**HIDDEN["G-BT10/083"][0].get("set", {}), "steps[0].effects[0].action": 14},
                           "_note": "Super mod hidden row G-BT10/083#3 (granted by #1, action 18): '{CONT}{RC}: Resist' = action 14 on this unit (status 8 CannotChoice)",
                           "_close": "exact (checked by the tools: vgsim row_reach + test_c2_keywords Resist; not seen in game)"}
STATS = {}

# 2026-12-11 user bug (1.8.54-T): Yasuie Gouma (G-BT10/008 #1) calls face-up "Yasuie" G units to RC, and they stayed there: the exe's
# end phase (FightEndPhase 0x1400dac20 state 3) unstrides only the VC G unit. Every Yasuie G unit (Gouma 008/S06, Tenma TCB02/004,
# S01 + BT10/S16, Genma BT13/010/S06) gets this hidden row LAST (no row index moves): retail D-BT13/067#1 (RC, end of your turn,
# this unit) with action 207 = gc1.c gc1_unstride_207_effect, a G unit off the VC -> its G zone face up (no 1946 GB tally).
# vgsim test_yasuie_gouma_home_20261211.
GUNIT_HOME = {"from": "D-BT13/067#1", "set": {"steps[0].effects[0].action": 207},
              "_note": "2026-12-11: retail D-BT13/067#1 (RC, end of your turn, this unit) with 207: a G unit on RC goes to the G zone "
                       "face up (gc1.c 207 off VC); the reminder text of Yasuie Gouma G-BT10/008 #1",
              "_close": "exact (checked by the tools: vgsim test_yasuie_gouma_home_20261211; not seen in game)"}
for _c in ('G-BT10/008', 'G-BT10/S06', 'G-BT10/S16'):
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [dict(GUNIT_HOME)]
