"""Hand encodings for G-BT11 Generation Stride (Mar 2015) in mod vintage_g_bt11 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT11/040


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
# (G-BT01's LB4 enablers G-BT01/059 / 088 removed: template leftover, G-BT11's 059 / 088 are other cards; c3-builder-b 2026-11-27)

# ---- G-BT11 hand rows (C3 builder B, 2026-11-27) -----------------------------------------------------------------------------
# Their cond 369 count 4 = "during your turn" -> 1011 (G-BT12 _YT); event 302 = "a unit dominated by you attacks" (retail
# D-SS09/002#1; exe 0x1402d65f9 needs card +0x320 bit 12 = dominated); 300 = your G unit Strides (D-SS09/001#1). Result
# conditions (vgsim RESULT_CONDS): 33 = this ability did not call, 80 = put into soul, 132 = stood, 28 = put into the deck.
# The importer's partial remaps (GB header, name parts, 918, heart zone, Darkness 1000) come in through _with_remaps.
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
_YT = lambda slot: at(slot, kind=1011, zone=0, count=0, count_compare=0)   # noqa: E731
_NOC = lambda slot: at(slot, kind=0, zone=0, subject=0, subject_value=0, count=0, count_compare=0, grade=0, filters=0, filter=0, filter_value=0)   # noqa: E731
_NO_TFILT = {"triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0}
_E = lambda s, e, **v: at(f"steps[{s}].effects[{e}]", **v)            # noqa: E731
OWN["G-BT11/001"] = {2: {"from": "super:16160#2", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16160#2: CONT G zone, face up, your turn: your Blaster Blade rear-guards get row #3 (Resist, action 18)",
    "_close": "exact"}}
OWN["G-BT11/010"] = {1: {"from": "super:16171#1", "set": _E(0, 1, action=281, amount=0, amount2=0),
    "_note": "Super row 16171#1: VC / RC GB2 Darkness, attacks, soul >= 10: +5000 EOB; their 914 = retail 281 amount 0 (the "
             "opponent cannot call grade 0 from hand to GC, as G-BT12/088) until end of that battle", "_close": "exact"}}
OWN["G-BT11/019"] = {1: {"from": "super:16180#1", "set": {"triggers[0].event": 63, **_NO_TFILT},
    "_note": "Super row 16180#1 (their 499 sub-event 26) on event 63 (your other unit attacks): RC GB1, Shiranui vanguard: +2000 EOT",
    "_close": "INEXACT: event 63 hears your own units only (a dominated opponent's unit attacking during your turn is not heard)"}}
OWN["G-BT11/020"] = {2: {"from": "super:16181#2", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16181#2: drop zone, a dominated unit's attack hits a vanguard (308 + 140) during your turn [another Utsuroi "
             "from the drop to the deck bottom]: this card to hand", "_close": "exact"}}
OWN["G-BT11/023"] = {1: {"from": "super:16184#1",
    "set": {"steps[1].conditions_count": 0, "steps[2].conditions_count": 0},
    "clear": ["steps[1].conditions[0]", "steps[2].conditions[0]"],
    "_note": "Super row 16184#1: VC, your G unit Strides (300), optional (flags 0x10000 = 'you may draw. If you do'): draw, bind a "
             "hand card face up, a vanguard +1000 per bind card (918); their 808 sub 5 'if you do' is the optional flag",
    "_close": "exact"}}
OWN["G-BT11/024"] = {0: {"from": "super:16185#0", "set": {**_YT("steps[0].conditions[1]"), **_E(0, 1, action=18)},
    "_note": "Super row 16185#0: CONT RC GB1, your turn, Chronojet vanguard: +2000 and row #1 (CONT grant = action 18, their 88)",
    "_close": "exact"}}
OWN["G-BT11/027"] = {1: {"from": "super:16188#1",
    "set": {**_E(0, 0, action=174, target="0x1b0000", amount=0, amount2=0), "steps[1].selects[0].zone": "0x6007f",
            **at("steps[2].conditions[0]", kind=80, zone=0, subject_value=0, count=0, count_compare=0)},
    "_note": "Super row 16188#1: placed on GC: choose your rear-guard, remember it (174), up to three drop cards with its name "
             "(zone low 0x7F, as BT08/028#1) into the soul; if any went (80 PutSoul): SHIELD +10000 EOB", "_close": "exact"}}
OWN["G-BT11/032"] = {2: {"from": "super:16193#2",
    "set": at("steps[2].conditions[0]", kind=33, zone=0, subject_value=0, count=0, count_compare=0),
    "_note": "Super row 16193#2: ACT VC 1/turn, Seal Dragon heart (733 -> 5 on 0x360006): retire the opponent's grade 2 rear-guards; "
             "they may call a grade 2 from hand; if this ability called nothing (33): draw", "_close": "exact"}}
OWN["G-BT11/035"] = {2: {"from": "super:16196#2",
    "set": {"triggers[0].event": 425, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 22,
            "triggers[0].filter_value": 2, "steps[0].conditions_count": 0},
    "clear": ["steps[0].conditions[0]"],
    "_note": "Super row 16196#2 (their event 482 grade 2 + 802 sub 10) on event 425 (opponent's unit placed on RC by a card's effect "
             "during your turn) + trigger filter grade 2: drop zone [another sentinel to the deck bottom]: this card to hand",
    "_close": "INEXACT: event 425 = by any card's effect and during your turn only (text: by your card's effect, any turn)"}}
OWN["G-BT11/038"] = {1: {"from": "super:16199#1", "set": {"steps[0].effects_count": 1}, "clear": ["steps[0].effects[1]"],
    "_note": "Super row 16199#1: ACT VC 1/turn [CB1 + flip a G card]: SC3, a rear-guard +5000 EOT, a darkness card soul-charged "
             "(0x35 + filter 8 = 55): up to one grade 3 from the soul to hand",
    "_close": "INEXACT: one rear-guard +5000, not one per different grade among the soul-charged cards (their 905 count)"}}
OWN["G-BT11/043"] = {0: {"from": "super:16318#0",
    "set": {"triggers[0].event": 1958, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 1,
            "triggers[0].filter_value": 25543, **_YT("steps[0].conditions[0]"), **_NOC("steps[0].conditions[1]")},
    "_note": "Super row 16318#0 (their 499 sub-event 4 + 802 sub 20) on test event 1958 (your card put into your soul, any cause) "
             "+ trigger filter 1 = this card's id, during your turn [CB1]: draw",
    "_close": "INEXACT: any cause counts (text: for the effect or cost of your card); filter 1 is by name (another copy too)"}}
OWN["G-BT11/044"] = {2: {"from": "super:16319#2",
    "set": {"steps": 5, **_E(2, 0, target="0x1b0000", target_filters=0, target_filter=0, target_filter_value=0,
                              target_filter2=0, target_filter2_value=0, action=105, amount=0),
            **_E(2, 1, target="0x1c0000", action=105, amount=0), **_E(2, 2, index=2, target=1, action=12, amount=0),
            "steps[2].effects_count": 3,
            "steps[3].conditions_count": 1, **at("steps[3].conditions[0]", kind=28, zone=0, count=0, count_compare=0),
            "steps[3].effects_count": 1, **_E(3, 0, target=1, action=7, amount=1),
            "steps[4].conditions_count": 1, **at("steps[4].conditions[0]", index=0, kind=28, zone=0, count=0, count_compare=0),
            "steps[4].costs_count": 0, "steps[4].selects_count": 1,
            **at("steps[4].selects[0]", index=0, zone="0x70003", number="0x10001"),
            "steps[4].effects_count": 1, **_E(4, 0, index=0, action=6, target="0x1b0000", amount=0)},
    "clear": ["steps[3].conditions[1]", "steps[3].effects[1]"],
    "_note": "Super row 16319#2: ACT soul 1/turn [CB1], soul >= 15: three other Amon normal units + three Amon trigger units from "
             "the soul; if six: both back into the deck (105 on selects 0 / 1), shuffle; then SC1 and CC1 if they went (28 "
             "ReturnDeck); CC in the retail shape (select 0x70003 + action 6 on 0x1b, alone in its step)", "_close": "exact"}}
OWN["G-BT11/052"] = {1: {"from": "super:16327#1", "set": {"triggers[0].event": 346, **_NO_TFILT},
    "_note": "Super row 16327#1 (their 499 sub-event 28) on event 346 (your rear-guard rests): RC 1/turn GB1: look at the top card, "
             "top or bottom; bottom -> +2000 EOT",
    "_close": "INEXACT: event 346 = any rest of your rear-guard outside an attack (this unit, a cost rest, the opponent's card), "
              "not only your other rear-guard rested by your card's effect"}}
OWN["G-BT11/053"] = {1: {"from": "super:16328#1", "set": {"triggers[0].event": 1961, **_NO_TFILT},
    "_note": "Super row 16328#1 (their 499 sub-event 29) on test event 1961 (this unit rests while an ability of its owner resolves): "
             "RC GB1 [CB1]: stand this unit, it gets Boost EOT",
    "_close": "INEXACT: test event 1961 also hears a rest by this unit's own ability or paid as a cost (text: your other card's effect)"}}
OWN["G-BT11/055"] = {1: {"from": "super:16330#1", "set": {"triggers[0].event": 346, **_NO_TFILT},
    "_note": "Super row 16330#1 (their 499 sub-event 28) on event 346 (your rear-guard rests): RC 1/turn GB1: +4000 EOT",
    "_close": "INEXACT: event 346 = any rest of your rear-guard outside an attack (this unit, a cost rest, the opponent's card), "
              "not only your other rear-guard rested by your card's effect"}}
OWN["G-BT11/058"] = {1: {"from": "super:16333#1",
    "set": at("steps[1].conditions[0]", kind=132, zone=0, subject_value=0, count=0, count_compare=0),
    "_note": "Super row 16333#1: ACT RC GB1 [this unit into soul]: up to one rear-guard stands; if one stood (132 Stand): draw",
    "_close": "exact"}}
OWN["G-BT11/062"] = {0: {"from": "super:16337#0", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16337#0: from your soul into the drop (192) during your turn, Witch vanguard: SC1, a Witch unit +2000",
    "_close": "exact"}}
OWN["G-BT11/063"] = {1: {"from": "super:16338#1", "set": _YT("steps[0].conditions[1]"),
    "_note": "Super row 16338#1: CONT VC / RC GB1, your turn: +3000 per opponent's grade 2 unit (918 on cond zone 0x1000e)",
    "_close": "exact (test engine action 918)"}}
OWN["G-BT11/071"] = {2: {"from": "super:16346#2",
    "set": {"triggers[0].event": 1951, **_NO_TFILT, **_E(0, 0, action=6), "steps[0].effects_count": 1,
            "steps[1].effects_count": 2, **_E(1, 1, index=1, target=1, action=5, amount=1)},
    "clear": ["steps[0].effects[1]"],
    "_note": "Super row 16346#2 (their 499 sub 0 'becomes blazing') on test event 1951 (as G-BT07/072): RC GB1 [retire this]: CC1 "
             "(retail shape, alone in its step), then draw and a unit +3000 EOT", "_close": "exact (test engine event 1951)"}}
OWN["G-BT11/078"] = {0: {"from": "super:16353#0", "set": _YT("steps[0].conditions[1]"),
    "_note": "Super row 16353#0: RC GB1, a dominated unit's attack hits (308) during your turn [retire this]: the opponent discards",
    "_close": "exact"}}
OWN["G-BT11/080"] = {0: {"from": "super:16355#0", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16355#0: RC, a dominated unit attacks (302) during your turn: this unit gets row #1 EOT (88)",
    "_close": "exact"}}
OWN["G-BT11/085"] = {0: {"from": "super:16360#0",
    "set": {**at("steps[1].conditions[0]", kind=5, zone="0x350000", grade=0, subject_value=0, count=0, count_compare=0),
            "steps[2].conditions_count": 1, **at("steps[2].conditions[0]", kind=18, zone=0, filters=0, filter=0, filter_value=0,
                                                 grade=0, subject_value=0, count=0, count_compare=0)},
    "clear": ["steps[2].conditions[1]"],
    "_note": "Super row 16360#0: placed on RC: SC1; an Amon card soul-charged (5 on 0x35 = this ability's SoulCharge results): "
             "may get -4000, if so SC1 and +5000 per five soul (45) EOT", "_close": "exact"}}
OWN["G-BT11/087"] = {0: {"from": "super:16362#0",
    "set": at("steps[1].conditions[0]", kind=5, zone="0x350000", grade=0, subject_value=0, count=0, count_compare=0),
    "_note": "Super row 16362#0: placed on RC: SC1; an Amon card soul-charged (5 on 0x35): may get -2000 EOT, if so +5000 per five "
             "soul (45) EOT", "_close": "exact"}}
OWN["G-BT11/089"] = {2: {"from": "super:16364#2",
    "set": {**_E(0, 0, target_filters=1, target_filter2=0, target_filter2_value=0),
            **_E(0, 1, target="0x210000", action=22, amount=0), "steps[0].effects_count": 3,
            **_E(0, 2, index=2, target=1, action=5, amount=2)},
    "_note": "Super row 16364#2: RC, your G unit Strides (186): your grade 1+ rear-guards and this unit into the soul, draw two",
    "_close": "exact"}}
OWN["G-BT11/091"] = {0: {"from": "BT05/075#0", "set": {"steps[0].selects[0].filter_value": 17},
    "_note": "not in the Super pool: retail BT05/075#0 (ACT RC [this into soul] up to one <<clan>> +3000 EOT), clan 17 Dark Irregulars",
    "_close": "exact"}}
OWN["G-BT11/099"] = {2: {"from": "super:16372#2",
    "set": {"steps": 4, "steps[1].selects_count": 0,
            **_E(1, 0, target="0x190001", target_number=1, action=9, amount=0),
            "steps[2].conditions_count": 0, "steps[2].selects_count": 1,
            **at("steps[2].selects[0]", index=0, zone="0x1a0000", number="0x10001"),
            "steps[2].effects_count": 1, **_E(2, 0, index=0, action=49, target="0x1b0000", amount=0),
            "steps[3].conditions_count": 1,
            **at("steps[3].conditions[0]", index=0, kind=5, zone="0x1b0000", filters=1, filter=7, filter_value=127, count=0,
                 count_compare=0),
            "steps[3].effects_count": 1, **_E(3, 0, index=0, action=5, target=1, amount=1)},
    "clear": ["steps[1].selects[0]", "steps[2].conditions[0]"],
    "_note": "Super row 16372#2: ACT RC GB1 [SB1 + retire this], Gear Colossus vanguard: look at the top card (9), choose it from "
             "the looked-at cards (0x1A), bind it face up (49); if it (0x1b) is a Zodiac Time Beast: draw. Their select on the "
             "deck top (0x190001) picks nothing in vgsim (zone_cards has no 0x19 select)", "_close": "exact"}}
# 096 #0 / 098 #0: their "bind the top card" = a select on the deck top (0x190001, grade 1 = how many), which picks nothing in
# vgsim -> the 099 shape: look at the top card (9), choose it from the looked-at cards (0x1A), bind (49); their step 1 moves to
# step 2 and its "that card" check (913 IS) reads select 0 of the bind step (0x1b + race 34 Zodiac Time Beast)
for _c, _k in (("096", "16369#0"), ("098", "16371#0")):
    OWN[f"G-BT11/{_c}"] = {0: {"from": f"super:{_k}", "steps": {"2": f"super:{_k}:1"},
        "set": {"steps": 3, "steps[0].selects_count": 0, **_E(0, 0, target="0x190001", target_number=1, action=9, amount=0),
                "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 1,
                **at("steps[1].conditions[0]", filter=0, filter_value=0),
                **at("steps[1].selects[0]", index=0, zone="0x1a0000", number="0x10001"),
                "steps[1].effects_count": 1, **_E(1, 0, index=0, action=49, target="0x1b0000", amount=0, duration=0),
                **at("steps[2].conditions[0]", zone="0x1b0000", filters=1, filter=7, filter_value=127, filter2=0, filter2_value=0)},
        "clear": ["steps[0].selects[0]"],
        "_note": f"Super row {_k}: bind the top card face up as look (9) + choose from the looked-at cards (0x1A) + bind (49); "
                 "if it (0x1b) is a Zodiac Time Beast, their step 1 (now step 2)", "_close": "exact"}}
# no piece yet -> text rows with labels (parked in notes/sets/g_parked_abilities.json with the piece)
_TEXT = {"G-BT11/002": (1, "the opponent cannot call to GC cards with the bound cards' grades (their 914 by bound grades); a "
                            "grade 3 bound -> drive +1 (their 808 sub 49)"),
         "G-BT11/005": (1, "an alternative Stride cost: SB3 cards with the revelation ability (their 936)"),
         "G-BT11/018": (1, "dominate an opponent's back-row grade 1 rear-guard and move it to your GC as your guardian (their 982)"),
         "G-BT11/029": (1, "+ the original power of the rested rear-guard (their 983); trigger 'your other rear-guard rested by your "
                           "card's effect' (their sub-event 28)"),
         "G-BT11/033": (1, "SHIELD +10000 per opponent's open RC (their 912 count 8194)"),
         "G-BT11/034": (1, "+2000 per opponent's open RC (their 912 count 8193); Blademaster name part (their 773)"),
         "G-BT11/037": (0, "your Shiranui vanguard gets the opponent's vanguards' names, clans, races and nations (their 985)"),
         "G-BT11/040": (1, "soul-charge as many times as cards in your soul (their 938 count)"),
         "G-BT11/064": (2, "+2000 per opponent's open back-row RC (their 912 count 8193)"),
         "G-BT11/083": (0, "trigger: any player's unit stands by a card's effect during your turn (their sub-event 27), then units "
                           "in that column"),
         "G-BT11/104": (0, "your units chosen by the opponent's effects must include this unit (their 988)")}
for _c, (_i, _why) in _TEXT.items():
    OWN.setdefault(_c, {})[_i] = {**TEXT_ROW, "_close": f"INEXACT: text only: {_why}"}

# g-gaps 2026-11-30 (helper h-bt1x, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_bt11_20261129.py;
# report bench_ggaps/rows/g_bt11_demonic_advent_report.md). 083#0 held: near with a real gap (any player's unit / any card).
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = set()   # g-gaps-7 2026-11-30: 083#0 ships (no card in the pool stands an opponent's unit: 181 + 1011 covers every reachable stand)
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GG_UNPROVEN})
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GG.ROWS[_b].items() if f"{_b}#{_i}" not in _GG_UNPROVEN})

# g-gaps-5 2026-11-30: P2 alternative Stride cost rows (gc1.c 1972 / 623; module = bench_ggaps/rows/p2_rows.py, forced
# tests vgsim tests/test_g_gaps_p2_rows_20261130.py); the choice labels are in the card files (p2_rows.py --apply)
import g_gaps_p2_rows as _P2   # noqa: E402
for _c, _e in _P2.own("G-BT11/").items():
    OWN.setdefault(_c, {}).update(_e)

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
STATS = {}

# Super-shape CC (action 6 on target 1, no select) flips nothing -> the retail shape: select 0x70003 number (N << 16) | 1 and
# action 6 on 0x1b0000, alone in its step (C3 lesson; c3-builder-b 2026-11-27 row scan c3b_row_scan.py)
def _cc_step(s, n=1):
    return {f"steps[{s}].conditions_count": 0, f"steps[{s}].costs_count": 0, f"steps[{s}].selects_count": 1,
            f"steps[{s}].effects_count": 1, **at(f"steps[{s}].selects[0]", index=0, zone="0x70003", number=hex((n << 16) | 1)),
            **at(f"steps[{s}].effects[0]", index=0, action=6, target="0x1b0000", amount=0, duration=0)}


_CC_NOTE = "; CC in the retail shape (select 0x70003 + action 6 on 0x1b, alone in its step)"
# 048 #1 step 2 holds only the CC (bind zone >= 7): select added in place
HAND["G-BT11/048"][1] = {**HAND["G-BT11/048"][1], "set": {**HAND["G-BT11/048"][1].get("set", {}),
    "steps[2].selects_count": 1, **at("steps[2].selects[0]", index=0, zone="0x70003", number="0x10001"),
    **at("steps[2].effects[0]", target="0x1b0000", amount=0)}, "_note": HAND["G-BT11/048"][1]["_note"] + _CC_NOTE}
# 049 #0: CC1 + SC1 + this unit +3000 -> step 0 = SC1 + 3000, step 1 = the CC
HAND["G-BT11/049"][0] = {**HAND["G-BT11/049"][0], "set": {**HAND["G-BT11/049"][0].get("set", {}), "steps": 2,
    **at("steps[0].effects[0]", action=7, target=1, amount=1, duration=0),
    **at("steps[0].effects[1]", action=1, target="0x210000", amount=3000, duration=1), "steps[0].effects_count": 2,
    **_cc_step(1)}, "clear": ["steps[0].effects[2]"], "_note": HAND["G-BT11/049"][0]["_note"] + _CC_NOTE}
# 028 hidden #3 (granted, SB cost): CC1 + SC1 -> step 0 = SC1, step 1 = the CC
HIDDEN["G-BT11/028"][0] = {**HIDDEN["G-BT11/028"][0], "set": {**HIDDEN["G-BT11/028"][0].get("set", {}), "steps": 2,
    **at("steps[0].effects[0]", action=7, target=1, amount=1, duration=0), "steps[0].effects_count": 1, **_cc_step(1)},
    "clear": ["steps[0].effects[1]"], "_note": HIDDEN["G-BT11/028"][0]["_note"] + _CC_NOTE}
# Keyword markers (G-BT06 / G-BT10 lesson; c3b_kw_markers.py 2026-11-27): cards printing a keyword whose rows hold GB or are text
# only, so filter 8 ("with the X ability": 038 / 043 darkness, the brave / dominate readers) missed them: a no-effect row
for _kw, _name, _codes in ((55, "Darkness", ("009", "010", "022", "041", "042", "093")), (21, "Dominate", ("018",)),
                           (57, "Brave", ("050",))):
    for _c in _codes:
        HIDDEN.setdefault(f"G-BT11/{_c}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"})

# 2026-12-01 card-fixer, user bug 10 (Ziegenburg: the picked card was not discarded): cost 1 was "discard 0" + the Super's reduce
# dword 0x01000000 ("as many as your opponent's rear-guards"), which the exe never reads (cost_req_amount 0x1402dd960 reads only
# the amount word +0x6E, through resolve_number). Amount = gc1.c number 971 (your opponent's rear-guards; card-fixer engine piece,
# Tristen add-on from 1.8.39-T). S04 follows through make_sp.
_e = HAND["G-BT11/006"][3]
HAND["G-BT11/006"][3] = {**_e, "set": {**_e.get("set", {}), "steps[0].costs[1].cost": "0x3cb0003", "steps[0].costs[1].reduce": 0},
                         "_note": _e.get("_note", "") + "; discard amount = number 971 (opponent's rear-guards, user bug 10)",
                         "_close": "exact (test engine: gc1.c number 971)"}

# 2026-12-02 card-fixer (vgsim-lead's name-part guard: Mbudi checks part 418/496 "Dragonic Blademaster", the text says "Blademaster"):
# every card name in the installed game (I: DZ-BT13.2.3 + 1.8.38-T, retail + author + ours) that holds ブレードマスター holds
# ドラゴニック・ブレードマスター (9 cards), so the check is exact for the pool. A new "Blademaster" part would need the part registry +
# the ModLoader engine header (frozen) for no change in result. Re-check if a card named "...Blademaster" without "Dragonic" arrives.
for _c in ("G-BT11/034", "G-BT11/S30"):
    HAND[_c][1]["_close"] = ("exact for the pool: 'Blademaster' read as part 418/496 'Dragonic Blademaster'; all 9 names with "
                             "ブレードマスター in the game hold ドラゴニック・ブレードマスター (scan 2026-12-02)")

# card-fixer 2026-12-02 (vgsim-lead, test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as user bug 4 (Pulsar).
for _c, _i, _paths in (
        ('G-BT11/024', 0, ['steps[0].effects[1].action']),
        ):
    if _c in HAND and _i in HAND[_c]:
        _e = HAND[_c][_i]
        HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}
    else:
        print(f"card-fixer action 18 -> 88: {_c} #{_i} is not hand-encoded here (make_sp / base carries it)")

# card-fixer 2026-12-03 (user: Chrono Dran Z looked at five, chose the grade 1, it did not go to hand): Super rows put "one card
# from among them into your hand" with action 26, which the exe reads as "deal damage to the chosen VANGUARD" (vgsim interp
# a == 26; retail uses 26 only on a vanguard), so nothing happened to the looked card. Retail = action 10 (D-BT05/008#0, D-BT08/072#0)
for _c, _i in (("G-BT11/014", 0),):
    HAND[_c][_i] = {**HAND[_c][_i], "set": {**HAND[_c][_i].get("set", {}), "steps[1].effects[0].action": 10}}

# card-fixer 2026-12-03 (vgsim lead 2; user replay 20261203-085259 #87-#90 on 1.8.41-T: Kotonoha did not fire when Leyding went to
# the soul): the installed engine has no events 1958 / 1959 (bench_genginee gc1.c gfix E4 is built only with GC1_SOUL_EVENTS_ON,
# never in a vt), so these rows never triggered. They move to the game's own FightActPutSoul events (fire_event_source: the
# trigger filters test the SOURCE card, vgsim Engine._put_soul_events).
# 403 = THIS card is put into your soul by your card's effect or cost during your turn (retail DZ-BT05/115#0): the card's own text.
# Filter 1 (this card's id) goes: on 403 it would test the source card. S26 is made from 043 by make_sp.
HAND["G-BT11/043"][0] = {**HAND["G-BT11/043"][0], "set": {**HAND["G-BT11/043"][0]["set"], "triggers[0].event": 403,
    "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
    "_close": "exact (retail 403: this card put into your soul by your card's effect or cost during your turn, DZ-BT05/115)"}
