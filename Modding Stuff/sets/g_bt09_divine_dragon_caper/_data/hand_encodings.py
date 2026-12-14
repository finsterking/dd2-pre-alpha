"""Hand encodings for G-BT09 Generation Stride (Mar 2015) in mod vintage_g_bt09 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT09/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _cond(k, j, **v):
    return {f"steps[{k}].conditions[{j}].{n}": x for n, x in {"zone": 0, "grade": 0, "grade_compare": 0, "subject_value": 0,
                                                               "filters": 0, "filter": 0, "filter_value": 0, "count": 0,
                                                               "count_compare": 0, **v}.items()}


def _text(why):
    return {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True, "_note": "text only", "_close": "INEXACT: text only (" + why + ")"}


OWN = {
    # 040 Stratos Falcon: 'placed on RC during each battle phase' (their 402) = 152 OR 245 (count_compare 0x20000 starts the OR group)
    "G-BT09/040": {0: {"from": "super:14779#0", "set": {"steps[0].conditions_count": 2, **_cond(0, 0, kind=152, count_compare="0x20000"),
                                                         **_cond(0, 1, kind=245)},
                       "_note": "Super row 14779#0 (placed on RC, GB1, may CB1: +4000 EOT; exchange with another Zodiac Time Beast "
                                "RG, action 182); battle phase of either player = (152 OR 245)", "_close": "exact"}},
    # 043 Nikitas: their event 65 'attacks a grade 3 or greater vanguard' = event 12 (attacks a vanguard) + kind 5 on the
    # opponent's vanguard (0x20011) grade >= 3; Wave-1st or 2nd = cond 53 <= 2
    "G-BT09/043": {0: {"from": "super:14782#0", "set": {"triggers[0].event": 12, "steps[0].conditions_count": 2,
                                                         **_cond(0, 1, kind=5, zone="0x20011", grade=3, grade_compare=1)},
                       "_note": "Super row 14782#0 on event 12 + the opponent's vanguard grade >= 3 (zone 0x20011) + Wave (cond 53 "
                                "<= 2): +2000 until end of that battle", "_close": "exact"}},
    "G-BT09/003": {1: {"from": "super:14742#1", "_note": "Super row 14742#1 (ACT VC GB3 = keyword 31, CB1: your front row units "
                                                         "0x10007 +2000 EOT)", "_close": "exact"},
                   2: _text("Rescue: heal up to N damage (N = face-up Altiel in the G zone), then deal damage: engine request (P2)")},
    "G-BT09/093": {0: {"from": "super:14829#0", "_note": "Super row 14829#0 on event 25 (your vanguard attacks) + Blue Wave AND "
                                                         "grade >= 3 (filter 18): SB1, your vanguard + another RG + this unit +2000 EOT",
                       "_close": "exact"}},
    # 024 Bahariya (the empty DingDongDB paragraph #1 is dropped at build, hidden rows sit at 1 / 2): #0 grants row 1 to your
    # vanguard; row 1 (VC CONT) gives row 2 to the cards in your hand (action 18 on 0x40001); row 2 = their 833 'grade +2 while
    # paying for Stride' -> retail DZ-SS02/009#0 (hand CONT, action 206 amount 3 = counted as grade 3)
    "G-BT09/024": {0: {"from": "super:14763#0",
                       "_note": "Super row 14763#0 (damage zone, ride phase start, SB1 Celestial + this card to drop: deck top to "
                                "damage face up, grant row 1 to one of your vanguards EOT)",
                       "_close": "INEXACT: hand cards count as grade 3 while paying for Stride (row 3), not grade +2 (same for grade 1)"}},
    "G-BT09/104": {0: _text("old text: rear-guards cannot attack the vanguard in the 5th+ battle unless CB1 is paid: engine request"),
                   1: _text("old text: placed on RC, turn a face-up damage card face down: engine request")},
}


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


# g-gaps 2026-11-30 (helper h-rough-b, lead g-gaps-4): ROUGH rows made exact / closer, proven by forced tests (vgsim
# tests/test_g_gaps_rough_bt09_20261129.py; report bench_ggaps/rows/g_bt09_divine_dragon_caper_rough_report.md). They replace the built rows.
import g_gaps_rough_rows as _GR   # noqa: E402
for _c, _e in _GR.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)
for _t, _b in getattr(_GR, "TWINS", {}).items():
    if _b in _GR.ROWS:
        OWN.setdefault(_t, {}).update(_GR.ROWS[_b])

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

OWN_HIDDEN = {"G-BT09/024": [{"from": "super:14763#1",
                                "_note": "granted row 1 (VC CONT): row 2 to the cards in your hand (action 18 on 0x40001)"},
                               {**STRIDE_GRADE, "_close": "INEXACT: counted as grade 3 (action 206), not grade +2"}]}
HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
STATS = {}


# ---- 2026-11-19 self-encode pass (builder A) -------------------------------------------------------------------------
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

# 019 Pulsar Tamer, Lugal-ure #1: Time Leap this unit (time_leap.py, tleap.c 914 / 905 = live from ours 10.6.199) on 'your
# drive check reveals a grade 3 Zodiac Time Beast' = event 303 (0x12f, your vanguard's drive check: an RC unit never drive
# checks; their 0x10d = this unit's) compare 5 grade 3 + race filter 7 = 34; GB1 = keyword 15 (their cond 699 dropped)
_tl_main, _tl_delayed = time_leap("14758#1", 2, pick="0x210000")
_tl_main.setdefault("set", {}).update({"triggers[0].event": "0x5012f", "keyword": 15, "steps[0].conditions_count": 0})
_tl_main["_note"] = _tl_main.get("_note", "") + "; event 0x5012f (your vanguard's drive check reveals grade 3), GB1 keyword 15"
_tl_main["_close"] = "exact (Time Leap: tleap.c 914 / 905)"
OWN_HIDDEN["G-BT09/019"] = [_tl_delayed]
# 015 Bulwark Dragon #2 (retired from GC): 'for every four cards in your opponent's bind zone, choose up to one REST rear-guard
# in their front row, retire it' = two steps (a front row holds two rear-guards), bind count >= 4 / >= 8 (a retire adds
# nothing to the bind zone); their 905 counter dropped; REST = filter 912 value 1 (importer remap)
_BW = {"steps": 2, "steps[0].effects_count": 1, "steps[0].selects_count": 1, "steps[0].selects[0].filter": 912,
       "steps[0].selects[0].filter_value": 1, "steps[1].selects[0].filter": 912, "steps[1].selects[0].filter_value": 1}
for _k, _n in ((0, 4), (1, 8)):
    _BW.update({f"steps[{_k}].conditions_count": 1, **_cond(_k, 0, kind=7, zone="0x9000e", count=_n, count_compare=1)})
_HAND_LATE = {
    "G-BT09/019": {1: _tl_main},
    "G-BT09/015": {2: {"from": "super:14754#2", "steps": {"0": "super:14754#2:1"}, "set": _BW,
                       "_note": "Super row 14754#2 (event 47 retired from GC): two steps on the opponent's bind count >= 4 / >= 8, "
                                "each: up to one of their REST front-row rear-guards (0x3000f + filter 912 1) -> retire",
                       "_close": "exact"}},
}
for _code, _encs in _HAND_LATE.items():
    HAND.setdefault(_code, {}).update(_encs)
HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
# P1 (c2-engine 2026-11-19): action 918 in a CONT; 087 = GB1 (keyword 15; their cond 699 dropped), during your turn +1000 per
# other Zodiac Time Beast unit (0x10006 + race filter 7 = 34)
HAND.setdefault("G-BT09/087", {})[0] = {"from": "super:14823#0",
    "set": {"keyword": 15, "steps[0].conditions_count": 0, "steps[0].effects[0].action": 918, "steps[0].effects[0].cond_kind": 0},
    "_note": "Super row 14823#0: CONT RC GB1, during your turn +1000 per other Zodiac Time Beast unit via action 918 (G test engine)",
    "_close": "exact (918 CONT, G test engine)"}
# number 951 (face-up G zone cards named as this card) + action 918 AUTO (per grade 1 card in your drop zone), c2-engine 2026-11-19
HAND["G-BT09/005"].update(_with_remaps({"G-BT09/005": {1: {"from": "super:14744#1",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (951 << 16) | 2},
    "_note": "Super row 14744#1 (Ritual 3, placed on VC, may SB1 + G card face up: up to 951 grade 1 deck cards called, shuffle, the "
             "called units +1000 per grade 1 card in your drop zone via action 918); their 905 dropped",
    "_close": "exact (951 / 918, G test engine)"}}})["G-BT09/005"])
# 008 Rising Supernova #1 (self-encoded 2026-11-19): 951 of your RGs get the charging marker (row 2 = importer STATES row 2,
# keyword 202) EOT; "if four or more of your rear-guards are charging" = kind 7 on your RGs with filter 8 = 202 >= 4
HAND["G-BT09/008"].update(_with_remaps({"G-BT09/008": {1: {"from": "super:14747#1",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (951 << 16) | 1, "steps[1].effects[0].amount": 2,
            "steps[1].effects_count": 2, "steps[1].effects[1].index": 1, "steps[1].effects[1].action": 1949,
            "steps[1].effects[1].amount": 2, "steps[1].effects[1].target": "0x1b0000",
            "steps[2].conditions[0].filter": 8, "steps[2].conditions[0].filter_value": 202},
    "_note": "Super row 14747#1 (attacks a vanguard, may turn a G card face up: up to 951 of your RGs become charging (row 2); "
             "4+ charging RGs (filter 8 = 202) -> all your units +10000 EOT); their 905 dropped",
    "_close": "exact (number 951, G test engine; charging = importer STATES marker)"}}})["G-BT09/008"])
OWN_HIDDEN["G-BT09/008"] = [{"from": "D-LBT03/001#1", "clear": ["steps[0].effects[0]"],   # = import_super.STATE_ROWS[2]
                              "set": {"keyword": 202, "triggers[0].join": 3, "triggers[0].event": 299, "triggers[1].join": 2,
                                      "triggers[1].event": 21, "triggers[2].join": 2, "triggers[2].event": 417},
                              "_note": "charging (state 2) marker row: keyword 202, end of its battle -> deck bottom (D-LBT03/001#1)",
                              "_close": "exact (importer STATES marker)"}]
HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
# 081 Fullspeed Specter #1 (2026-11-19): event 948 (becomes charging, gc1.c) + its granted CONT kept: row 3 (after the charging
# marker row 2) = action 158 amount 0 (status 78: can attack a vanguard from the back row; retail D-LBT02/018#0 uses amount 3)
_e081 = dict(HAND["G-BT09/081"][1]); _e081.pop("clear", None)
_e081["set"] = {**_e081["set"], "steps[0].effects[1].amount": 3}
_e081["_close"] = "exact (event 948, G test engine)"
HAND["G-BT09/081"][1] = _e081
OWN_HIDDEN["G-BT09/081"] = list(_super_hidden().get("G-BT09/081") or []) + [
    {"from": "D-BT12/005#3", "set": {"circle": 2, "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x210000",
                                     "steps[0].effects[0].action": 158, "steps[0].effects[0].amount": 0},
     "_note": "granted row 3 (RC CONT): action 158 = status 78, can attack a vanguard (grade >= 0) from the back row", "_close": "exact"}]
HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
# Rescue drops (c2-engine 2026-11-19, builder B's G-BT07 pattern): event 944 = your card damage zone -> drop; step 0 gated on the
# event card having been put there by a Rescue row (kind 5 on 0x2e0000 + filter 914); call THAT card to place 3 (an RC in this
# unit's column, as their G-BT08/080 row); their 905 / 802 dropped
_RESCUE_SET = {"triggers[0].event": 944, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
               "triggers[0].filter_value": 0, "steps[0].conditions_count": 1, **_cond(0, 0, kind=5, zone="0x2e0000", filters=1,
               filter=914, filter_value=0), "steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0,
               "steps[1].selects[0].filter_value": 0, "steps[1].selects[0].place": 3}
HAND["G-BT09/045"][0] = {"from": "super:14784#0", "set": {**_RESCUE_SET, "steps[0].effects_count": 0},
    "_note": "Super row 14784#0 on test event 944 + filter 914 (put into the drop by your Rescue): VC/RC 1/turn GB1, may CB1 + SB1, "
             "call that card to an RC in this unit's column (place 3), it +2000 EOT", "_close": "exact (test engine 944 / 914)"}
HAND["G-BT09/047"][0] = {"from": "super:14786#0", "set": {**_RESCUE_SET, "steps[0].effects_count": 0},
    "_note": "Super row 14786#0 on test event 944 + filter 914: RC GB1, may CB1, call that card to an RC in this unit's column",
    "_close": "exact (test engine 944 / 914)"}
# 032 Deathscythe #1: their 0x200002fe sub 8 = your unit placed on VC (event 42) with "Descendant" (part 486) in its ORIGINAL name;
# filter 33 (original name contains part) is not mirrored in vgsim, so filter 2 (current name)
HAND["G-BT09/032"][1] = {"from": "super:14771#1",
    "set": {"triggers[0].event": 42, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
            "triggers[0].filter_value": 486, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
    "_note": "Super row 14771#1 on event 42 (your vanguard is placed) + filter 2 Descendant: soul this unit, retire one of the "
             "opponent's front row RGs", "_close": "INEXACT: the CURRENT name is read (filter 33 'original name' not used: vgsim lacks it)"}
# Wave on the OPPONENT's turn (c2-checker 0.1.0): condition 53 reads YOUR AttackNum (0 on their turn) -> retail 177 = your
# opponent's AttackNum this turn, same counts / compares. 021 #1 Ice Barrier (placed on GC, "1st or 4th+": c0 + c1), 098 #0
# Cressida (event 446, "4th+"); every other Wave row of the set fires on your own attacks and keeps 53
for _c, _p, _ks in (("G-BT09/021", 1, (0, 1)), ("G-BT09/098", 0, (0,))):
    _e = dict(HAND[_c][_p]); _e["set"] = {**_e.get("set", {}), **{f"steps[0].conditions[{k}].kind": 177 for k in _ks}}
    _e["_note"] = _e.get("_note", "") + "; Wave on the opponent's turn = condition 177 (their AttackNum)"
    _e["_close"] = "exact"
    HAND[_c][_p] = _e
# c2-checker spot-check (2026-11-19), fixes:
# - 012 #1 "if you have a vanguard with the rescue ability" (filter 8 = 56) never held: the Rescue rows of 003 / 025 are
#   text-only (keyword 0) and 012's own row carries GB 15: Rescue marker rows (keyword 56, G-BT06 marker pattern)
for _c in ("G-BT09/003", "G-BT09/012", "G-BT09/025"):
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [{"from": "D-BT05/039#1", "set": {"keyword": 56}, "_close": "exact",
                                                 "_note": "Rescue marker row: keyword 56 (filter 8 = 56 reads it)"}]
# - 058 #0 "your OTHER unit is retired from RC": condition 1074 reads THIS card's previous position (always false for a unit
#   still on its RC): dropped; event 415 = your rear-guard is retired, any cause
_e = dict(HAND["G-BT09/058"][0]); _e["set"] = {**_e.get("set", {}), "steps[0].conditions[0].kind": 0}
_e["_close"] = "INEXACT: any of your rear-guards retired counts (not only another unit, by your card's effect or cost)"
HAND["G-BT09/058"][0] = _e
# - 069 #1: "attacked a vanguard" = kind 5 on 0x25000e + filter 907 never holds in vgsim (the opponent's attacked-unit zone):
#   dropped; event 129 (end of the battle your vanguard attacked) + 1077 (did not hit) kept
# (2026-11-19 later: c2-engine confirmed from the exe that kind 5 on 0x25000e is valid and vgsim now reads it: the row stays as built)
HAND["G-BT09/069"][1] = {**HAND["G-BT09/069"][1], "_close": "exact (kind 5 on 0x25000e + filter 907 = 2: the attacked unit was a vanguard)"}
# 032 #1: filter 33 (original name contains part) is in vgsim now (c2-engine 2026-11-19)
_e = dict(HAND["G-BT09/032"][1]); _e["set"] = {**_e["set"], "triggers[0].filter": 33}
_e["_close"] = "exact"; _e["_note"] = _e["_note"].replace("filter 2 Descendant", "filter 33 Descendant (original name)")
HAND["G-BT09/032"][1] = _e
# Rescue (c2-engine 2026-11-19: filter 914 / event 944 need a REAL keyword-56 row that moves the damage card; DingDongDB's U+2010
# dash in "Rescue 2‐{ACT}" kept these text-only until the importer regex took it). Builder B's shape: heal = action 31 on the
# chosen damage cards, then action 26 deals the damage with a damage check (retail DZ-BT04/002 #1). No select on the vanguard
# (target 0x20001 = your vanguard), so select 0 (the healed cards) stays readable in the later steps.
def _deal(k, n_needed):
    return {f"steps[{k}].conditions_count": 1, **_cond(k, 0, kind=7, zone="0x1b0000", count=n_needed, count_compare=1),
            f"steps[{k}].selects_count": 0, f"steps[{k}].costs_count": 0, f"steps[{k}].effects_count": 1,
            f"steps[{k}].effects[0].target": "0x20001", f"steps[{k}].effects[0].action": 26, f"steps[{k}].effects[0].amount": 1,
            f"steps[{k}].effects[0].duration": 0}
# 003 Altiel #2 (Rescue, placed on VC, may CB1 + SB1 + a G card face up): heal up to 951 damage cards (face-up Altiel), then one
# damage per card healed = four 1-damage steps gated on "select 0 holds >= k cards"
_s = {"steps": 5, "keyword": 56, "steps[0].selects_count": 1, "steps[0].selects[0].zone": "0x70001",
      "steps[0].selects[0].number": (951 << 16) | 1, "steps[0].selects[0].chooser": 256, "steps[0].selects[0].filters": 0,
      "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 31,
      "steps[0].effects[0].amount": 0, "steps[0].effects[0].target_filters": 0}
for _k in range(1, 5):
    _s.update(_deal(_k, _k))
HAND["G-BT09/003"][2] = {"from": "super:14742#2", "set": _s,
    "_note": "Super row 14742#2 rebuilt: heal up to 951 (face-up Altiel) damage cards (action 31), then 1 damage per healed card "
             "(action 26, four steps gated on the healed count), header keyword 56 (Rescue)",
    "_close": "exact (number 951 + Rescue keyword 56, G test engine)"}
# 025 Hageete #0 (Rescue 2 ACT RC 1/turn GB1, CB1 + rest this unit): five damage -> heal two, deal two
HAND["G-BT09/025"][0] = _with_remaps({"G-BT09/025": {0: {"from": "super:14764#0", "steps": {"2": "super:14764#0:1"},
    "set": {"steps": 3, "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x70001", "steps[1].selects[0].number": "0x20001",
            "steps[1].selects[0].chooser": 0, "steps[1].selects[0].filters": 0, "steps[1].effects_count": 1,
            "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 31, "steps[1].effects[0].amount": 0,
            "steps[1].effects[0].amount2": 0, **_deal(2, 2), "steps[2].effects[0].amount": 2,
            "steps[2].conditions_count": 0},
    "_note": "Super row 14764#0 rebuilt (their 909 wrapper dropped): 5 damage (kind 7 == 5) -> heal two (action 31), deal two "
             "(action 26), header keyword 56 (Rescue)", "_close": "exact (Rescue keyword 56)"}}})["G-BT09/025"][0]

# ---- 2026-11-21 gfix-sets-a ------------------------------------------------------------------------------------------------
# "When this unit attacks a vanguard, choose N of your opponent's RC, it battles the vanguard and those units" = RETAIL action
# 254 (status 128 AllBattleVCAndSelectRCUnit, D-BT11/002 / DZ-BT06/001; the Super's own G-FC01/005 uses it too)
# 033 Trainee Monk #1: their grant of CONT row 2 (924) -> 254 amount 1 on the chosen Vanquisher vanguard until end of turn
HAND["G-BT09/033"][1] = _with_remaps({"G-BT09/033": {1: {"from": "super:14772#1",
    "set": {"steps[0].effects[0].action": 254, "steps[0].effects[0].amount": 1},
    "_note": "Super row 14772#1 (ACT RC GB1, this unit into soul, one of your Vanquisher vanguards): their CONT grant -> retail "
             "action 254 amount 1 (attacking the vanguard also battles one chosen opponent's RC) until end of turn",
    "_close": "exact (retail action 254, status 128)"}}})["G-BT09/033"][1]
# 001 VMAX #2 (CONT VC): one RC per face-up Vanquisher (part 423) in your G zone = 254 amount k on step "count == k" (k 1..3,
# step 4 = 4 or more); their 924 replace 697 dropped
_v = {"steps": 4, "keyword": 0}
for _k in range(4):
    _v.update({f"steps[{_k}].conditions_count": 1, f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0,
               **_cond(_k, 0, kind=7, zone="0x470002", filters=1, filter=2, filter_value=423, count=_k + 1,
                       count_compare=5 if _k < 3 else 1),
               f"steps[{_k}].effects_count": 1, f"steps[{_k}].effects[0].target": "0x210000",
               f"steps[{_k}].effects[0].action": 254, f"steps[{_k}].effects[0].amount": _k + 1,
               f"steps[{_k}].effects[0].amount2": 0, f"steps[{_k}].effects[0].replace": 0,
               f"steps[{_k}].effects[0].replace_value": 0, f"steps[{_k}].effects[0].duration": 0})
HAND["G-BT09/001"][2] = {"from": "super:14738#2", "set": _v,
    "_note": "Super row 14738#2 rebuilt: CONT VC, retail action 254 amount = face-up Vanquisher cards in your G zone (kind 7 on "
             "0x470002 + part 423, one step per count 1 / 2 / 3 / 4+)",
    "_close": "INEXACT: counts up to four RCs; status 128 given by a CONT (checker to probe: retail 254 rows are ACT grants)"}

# 028 Detonate Heat #0: the grant (88 amount 1) kept; hidden row 1 = Super 14767#1 (end of turn, CB1 + retire this unit: search
# up to one Abyss Dragon (race 2) with LB4) with their Super-only filter 9 0x2700041a -> filter 8 keyword 26 (LB4 header,
# retail EB03/007#0, as G-CB03's LB4 search)
HAND["G-BT09/028"][0] = _with_remaps({"G-BT09/028": {0: {"from": "super:14767#0",
    "_note": "Super row 14767#0 (attacks a vanguard, Raging vanguard: +2000 EOB, row #1 until end of turn)",
    "_close": "exact"}}})["G-BT09/028"][0]
HIDDEN["G-BT09/028"] = [{"from": "super:14767#1",
    "set": {"steps[0].selects[0].filter2": 8, "steps[0].selects[0].filter2_value": 26},
    "_note": "Super row 14767#1: end of your turn, may CB1 + retire this unit: search up to one Abyss Dragon with LB4 (filter 8 = 26), "
             "reveal, to hand, shuffle", "_close": "exact"}]

# 034 Ascetic Dracokid #2 (GB1, [retire this unit]): their sub-event 7 "any player's rear-guard other than this unit is retired
# from RC by card effects" -> 396 + 0x103 (your OTHER rear-guard retired by an effect) OR test event 1953 (your opponent's
# rear-guard put into the drop by a card's effect); "during your turn" = condition 1011
HAND["G-BT09/034"][2] = {"from": "super:14773#2",
    "set": {"triggers[0].join": 2, "triggers[0].event": "0x103018c", "triggers[0].scope": 0, "triggers[0].grade": 0,
            "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            "triggers[1].join": 2, "triggers[1].scope": 0, "triggers[1].event": 1953,
            "steps[0].conditions_count": 1, **_cond(0, 0, kind=1011)},
    "_note": "Super row 14773#2 on events 396 + 0x103 / 953, condition 1011 (your turn): the opponent retires one of their "
             "rear-guards, bind it face up",
    "_close": "exact (test engine event 1953; shortcut: an opponent's rear-guard put into the drop by a non-retire effect counts)"}

# 080 Airforce Eliza #1 (GB1, CB1; end of the battle this unit boosted a rear-guard, event 160): "charging" = the STATES marker
# (filter 8 = 202, kind 7) on the boosted unit (0x2b0000, step 0) and on this unit (step 2) for their cond 806 / filter 9
HAND["G-BT09/080"][1] = _with_remaps({"G-BT09/080": {1: {"from": "super:14817#1",
    "set": {**_cond(0, 0, kind=0),   # card-fixer 2026-12-06 (alpha B1/B4): boosted-unit filter on triggers[0] (the exe never filters the 0x2B list); cond -> true
            "triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": 202,
            **_cond(2, 0, kind=7, zone="0x210000", filters=1, filter=8, filter_value=202, count=1, count_compare=1),
            "steps[2].conditions[0].subject_value": 0},
    "_note": "Super row 14817#1: end of the battle this unit boosted a charging unit (marker 202): bind it, call it to an open RC, "
             "+2000 if this unit is charging, this unit to the deck bottom",
    "_close": "exact (charging = importer STATES marker)"}}})["G-BT09/080"][1]

# ---- 2026-11-21 gfix-sets-a, gfix-engine pieces (G test engine + vgsim): event 1954 (this card into the damage zone), action 1955
# (VC CONT: Stride-cost discards count grade +2), action 1957 (turn face down), event 1960 (opponent puts a card on GC during the
# battle this unit attacked), trigger/target filter 917 (same column as the event card)
_TRIG0 = {"triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
          "triggers[0].filter_value": 0, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}
# 046 Machariel #0: heard in the damage zone (circle 19, as 024) on 954; you may put this card into the drop (select up to one
# of 0x230002, action 20); "if you do" = kind 7 on 0x1b0000 (their 808); reveal 4, one other than Machariel (filter 3 = 22866)
# into the damage zone face up (137), rest to the bottom
HAND["G-BT09/046"][0] = _with_remaps({"G-BT09/046": {0: {"from": "super:14785#0",
    "set": {"circle_count": 1, "circle": 19, "triggers[0].event": 1954, **_TRIG0,
            **_cond(1, 0, kind=7, zone="0x1b0000", count=1, count_compare=1),
            "steps[2].selects[0].filter_value": 22866},
    "_note": "Super row 14785#0 on test event 1954 (this card into the damage zone), damage zone circle 19",
    "_close": "exact (test engine event 1954)"}}})["G-BT09/046"][0]
# 024 Bahariya: granted row 1 = VC CONT action 1955 on your player card (0x260001) instead of giving the 206 hand row (row 2 gone)
_e024 = dict(HAND["G-BT09/024"][0]); _e024["_close"] = "exact (test engine action 1955)"
HAND["G-BT09/024"][0] = _e024
HIDDEN["G-BT09/024"] = [{"from": "super:14763#1",
    "set": {"steps[0].effects[0].target": "0x260001", "steps[0].effects[0].action": 1955, "steps[0].effects[0].amount": 0},
    "_note": "granted row 1 (VC CONT): Stride-cost discards count grade +2 (test engine action 1955 -> status 592, not bound)",
    "_close": "exact (test engine action 1955)"}]
# 104 Honoly #1 (old text): placed on RC (event 2): choose a face-up damage card (0x70002), turn it face down (957)
HAND["G-BT09/104"][1] = {"from": "DZ-BT01/013#1",
    "set": {"kind": 2, "circle_count": 1, "circle": 2, "triggers[0].event": 2, "steps": 1, "steps[0].conditions_count": 0,
            "steps[0].selects_count": 1, "steps[0].selects[0].zone": "0x70002", "steps[0].selects[0].number": "0x10001",
            "steps[0].selects[0].chooser": 0, "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x1b0000",
            "steps[0].effects[0].action": 1957, "steps[0].effects[0].amount": 0},
    "_note": "placed on RC: choose a face-up card in your damage zone, turn it face down (test engine action 1957)",
    "_close": "exact (test engine action 1957)"}
# 079 Mayhem Tiger #1 (GB1, SB1): event 1960; "if this unit is charging" = kind 7 + filter 8 = 202 (their 806)
HAND["G-BT09/079"][1] = {"from": "super:14816#1",
    "set": {"triggers[0].event": 1960, **_TRIG0,
            **_cond(0, 0, kind=7, zone="0x210000", filters=1, filter=8, filter_value=202, count=1, count_compare=1)},
    "_note": "Super row 14816#1 on test event 1960 (opponent puts a card on GC during this unit's battle), charging marker 202: "
             "retire one of the opponent's grade 2 or less guardians", "_close": "exact (test engine event 1960)"}
# 083 Mecha Coach #1 ([this unit into soul]): end of the battle your OTHER rear-guard attacked (318 + 0x103) with the attacker
# charging (trigger filter 8 = 202); bind your rear-guards in the attacker's column (filter 917), call them as REST
HAND["G-BT09/083"][1] = {"from": "super:14820#1",
    "set": {"triggers[0].event": "0x103013e", **_TRIG0, "triggers[0].filters": 1, "triggers[0].filter": 8,
            "triggers[0].filter_value": 202,
            "steps[0].effects[0].target_filter": 917, "steps[0].effects[0].target_filter_value": 1},
    "_note": "Super row 14820#1 on 318 + 0x103 + trigger filter 8 = 202 (charging attacker); bind your RGs in its column "
             "(filter 917), call them to separate open RCs as REST",
    "_close": "exact (test engine filter 917)"}

# 2026-11-21 gfix-sets-a: named waits / conditional claims (labels only, the rows are unchanged)
HAND['G-BT09/020'][2] = {**HAND['G-BT09/020'][2], "_close": 'WAITING on E8 (place a deck card on your VC as a heart; gfix-engine next)'}

# 001 VMAX #2 reshaped (gfix-engine 07:45: status 128 from a CONT is unverified; retail 254 = effect duration 1): a hidden-free
# AUTO on "this unit is placed on VC" (event 1) giving itself 254 amount k until end of turn, one step per face-up Vanquisher
# count (== 1 / 2 / 3, >= 4)
_v2 = {**_v, "kind": 2, "triggers[0].join": 1, "triggers[0].scope": 0, "triggers[0].event": 1,
       "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0}
for _k in range(4):
    _v2[f"steps[{_k}].effects[0].duration"] = 1
HAND["G-BT09/001"][2] = {"from": "super:14738#2", "set": _v2,
    "_note": "Super row 14738#2 rebuilt as an AUTO (placed on VC, event 1): retail action 254 (duration 1) amount = face-up "
             "Vanquisher cards in your G zone (kind 7 on 0x470002 + part 423, one step per count 1 / 2 / 3 / 4+)",
    "_close": "INEXACT: the count is read when this unit is placed on VC (not at each attack), and caps at four RCs"}
HAND["G-BT09/011"][1] = {**HAND["G-BT09/011"][1], "_close": "PARKED: the granted ACT needs 918 counting face-up damage cards named as units chosen in an EARLIER step; 0xF7 reads only the effect's own select (gfix-engine 07:45); the grant stays cleared"}

# ---- 2026-11-21 gfix-sets-a ROUND 2 (coordinator: no card stays text only) ----------------------------------------------
def _sel(p, zone, number, chooser=0, **f):
    return at(p, **{"zone": zone, "number": number, "chooser": chooser, "filters": 0, "filter": 0, "filter_value": 0,
                    "filter2": 0, "filter2_value": 0, "grade": 0, "grade_compare": 0, **f})
def _fx(p, target, action, **v):
    return at(p, **{"target": target, "action": action, "amount": 0, "amount2": 0, "duration": 0, "target_number": 0,
                    "target_filters": 0, "target_filter": 0, "target_filter_value": 0, "cond_zone": 0, "cond_kind": 0,
                    "cond_count": 0, "cond_filters": 0, "cond_filter": 0, "cond_filter_value": 0, **v})
# 002 Thavas #1 (VC GB3, attacks): "for each battle a rear-guard attacked this turn" = gfix round 2 number 957 (your rear-guards'
# attacks this turn, event 176): the opponent chooses 957 of their rear-guards (chooser 1), retired; their 905 dropped
HAND["G-BT09/002"][1] = {"from": "super:14740#1",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (957 << 16) | 1},
    "_note": "Super row 14740#1: the opponent retires 957 (your rear-guard attacks this turn) of their rear-guards",
    "_close": "exact (number 957, gc1.c gfix round 2)"}
# 002 Thavas #2 (VC GB2, Wave 3rd+ = kind 53 count 3, CB1, attacks): +5000 per rear-guard attack this turn (918 has no count
# multiplier: one step per count, gfix round 2 condition 1089 'k or more', k 1..4) + the opponent cannot call grade 1+ from hand to
# GC until end of that battle (retail 74 on 0x26000e, DZ-BT06/FFR17#0; their 914)
_s002 = {"steps": 5, "steps[0].effects_count": 1,
         **_fx("steps[0].effects[0]", "0x26000e", 74, amount=1, duration=2)}
for _k in range(1, 5):
    _s002.update({f"steps[{_k}].conditions_count": 1, **_cond(_k, 0, kind=1089, count=_k, count_compare=1),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1,
                  **_fx(f"steps[{_k}].effects[0]", "0x210000", 1, amount=5000, duration=2)})
HAND["G-BT09/002"][2] = _with_remaps({"G-BT09/002": {2: {"from": "super:14740#2", "set": _s002,
    "_note": "Super row 14740#2: GB2 + Wave 3rd (53) + CB1: opponent cannot call grade 1+ to GC (74) and +5000 per rear-guard "
             "attack this turn (condition 1089, one step per count)",
    "_close": "INEXACT: the +5000 stops at four rear-guard attacks (a fifth adds nothing)"}}})["G-BT09/002"][2]
# 009 Split Pegasus #2: their zone low 0xF0 (grade = the returned unit's - 1) = gfix round 2 low 0xE9 (YOUR cards, grade <cmp>
# the last card this ability chose - 1), compare 5 (equal)
HAND["G-BT09/009"][2] = _with_remaps({"G-BT09/009": {2: {"from": "super:14748#2",
    "set": {"steps[2].selects[0].zone": "0x500e9", "steps[2].selects[0].grade_compare": 5},
    "_note": "Super row 14748#2: return a grade 1+ rear-guard to the deck, call up to two Zodiac Time Beast one grade lower (0xE9)",
    "_close": "exact (zone low 0xE9, gc1.c gfix round 2)"}}})["G-BT09/009"][2]
# 065 Bisham #0 (Thunderstrike 2): reveal as many deck-top cards as the opponent's bind holds (their 938): one step per count
# (== 2 / == 3 / >= 4 on 0x9000e) reveals that many (action 8), then up to two thunderstrike cards (filter 8 = 64) among the revealed
# (0x1e0000) called, shuffle, end of turn bind them face up (65 -> row #1 = retail BT07/003#1 shape with 49 on 0x860000)
_s065 = {"steps": 5, "steps[0].effects_count": 0}
for _k, (_n, _c) in enumerate(((2, 5), (3, 5), (4, 1)), 1):
    _s065.update({f"steps[{_k}].conditions_count": 1, **_cond(_k, 0, kind=7, zone="0x9000e", count=_n, count_compare=_c),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1,
                  **_fx(f"steps[{_k}].effects[0]", "0x190001", 8, target_number=_n)})
_s065.update({"steps[4].conditions_count": 0, "steps[4].costs_count": 0, "steps[4].selects_count": 1,
              **_sel("steps[4].selects[0]", "0x1e0000", "0x20002", 256, filters=1, filter=8, filter_value=64),
              "steps[4].effects_count": 3, **_fx("steps[4].effects[0]", "0x1b0000", 4), **_fx("steps[4].effects[1]", 1, 12),
              **_fx("steps[4].effects[2]", "0x210000", 65, amount=1)})
HAND["G-BT09/065"][0] = _with_remaps({"G-BT09/065": {0: {"from": "super:14802#0", "set": _s065,
    "_note": "Super row 14802#0 unrolled (their 938): reveal N = the opponent's bind (2 / 3 / 4+), call up to two thunderstrike "
             "among them, shuffle, bind them face up at end of turn (row #1)",
    "_close": "INEXACT: reveals at most four (a bind of five or more still reveals four)"}}})["G-BT09/065"][0]
HIDDEN["G-BT09/065"] = [{"from": "BT07/003#1", "set": {"steps[0].effects[0].action": 49},
    "_note": "retail BT07/003#1 with bind (49): end of turn, bind face up the units the scheduling ability chose (0x860000)",
    "_close": "exact"}]
# 029 Abyssal Owl #0 (rough until E-S, sum-of-grades select): look at 7, up to one Luard card revealed to hand, shuffle; then
# discard one grade 3+ card from hand (their 905 sum-of-grades >= 3 select dropped)
HAND["G-BT09/029"][0] = {"from": "super:14768#0",
    "set": {"steps[1].effects_count": 2, **_sel("steps[2].selects[0]", "0x40009", "0x10001", 0, grade=3, grade_compare=1)},
    "_note": "Super row 14768#0: look 7, Luard to hand, then (a card was put into hand, kind 19) discard one grade 3+ hand card",
    "_close": "INEXACT until E-S: discards one grade 3+ card (two or more cards whose grades sum to 3 are not offered; with no "
              "grade 3 in hand nothing is discarded)"}

# ---- 2026-11-21 gfix-sets-a ROUND 2b: gfix-engine-2's lows moved above 0xFF (the author reserves 0xE9-0xEC)
# 009 Split Pegasus #2: your cards, grade == the chosen card's - 1 = low 0x1A0 (was 0xE9)
HAND["G-BT09/009"][2]["set"]["steps[2].selects[0].zone"] = "0x501a0"
HAND["G-BT09/009"][2]["_close"] = "exact (zone low 0x1A0, gc1.c gfix round 2)"
# 029 Abyssal Owl #0: the discard = the NATIVE Stride cost type 27 (cards whose grades total N or more) amount 3, as a later-step
# cost after the search step (gfix-engine-2 A4)
HAND["G-BT09/029"][0]["set"].update({"steps[2].costs_count": 1,
    **at("steps[2].costs[0]", zone="0x40001", filters=0, filter=0, filter_value=0, cost="0x3001b"),
    "steps[2].selects_count": 0, "steps[2].effects_count": 0})
HAND["G-BT09/029"][0].update({"_note": "Super row 14768#0: look 7, Luard to hand; then (a card was put into hand, kind 19) discard "
                                       "hand cards with grades totalling 3+ (native cost type 27 amount 3, the Stride cost)",
                              "_close": "INEXACT: the discard is a later-step cost (if it cannot be paid the step is skipped)"})

# ---- 2026-11-21 gfix-sets-a ROUND 2c
# 104 Honoly #0 (rough; gfix-engine-2 14:35): CONT RC: while 4+ battles happened this turn (condition 1092, both players' attacks,
# gc1.c), all rear-guards (both players, 0x30015) cannot attack the vanguard (79, D-LBT03/033#0)
HAND["G-BT09/104"][0] = {"from": "D-LBT03/033#0",
    "set": {"steps[0].conditions_count": 1, **_cond(0, 0, kind=1092, count=4, count_compare=1),
            "steps[0].effects_count": 1, **_fx("steps[0].effects[0]", "0x30015", 79)},
    "_note": "D-LBT03/033#0 (CONT RC, 79 cannot attack the vanguard) on all rear-guards while 1092 >= 4 (5th+ battle)",
    "_close": "INEXACT: the CB1 payment is not offered (a 5th+ rear-guard attack on the vanguard is simply not allowed)"}

# ---- 2026-11-21 gfix-sets-a ROUND 2d: 004 Rapt #1 (rough, gfix-engine-2 14:35 recipe): LB4, end of the battle this unit attacked
# (event 11), a "Raging" heart (Super condition, remapped): the four costs split over two steps (max 3 per step): step 0 CB1 + SB1 +
# discard two grade 3 Abyss Dragon (race 2) cards; step 1 retire two of your rear-guards + a face-down Rapt (22824) face up, then
# this unit STANDS (17) with drive -1 EOT (23) -- instead of a new Stride of the face-down copy
HAND["G-BT09/004"][1] = _with_remaps({"G-BT09/004": {1: {"from": "super:14743#2",
    "set": {"flags": "0x10000", "steps": 2, "steps[0].costs_count": 3,
            **at("steps[0].costs[0]", zone=0, filters=0, filter=0, filter_value=0, cost="0x10001"),
            **at("steps[0].costs[1]", zone=0, filters=0, filter=0, filter_value=0, cost="0x10002"),
            **at("steps[0].costs[2]", zone="0x40009", filters=1, filter=7, filter_value=2, grade=3, grade_compare=5, cost="0x20003"),
            "steps[0].effects_count": 0,
            "steps[1].conditions_count": 0, "steps[1].costs_count": 2,
            **at("steps[1].costs[0]", zone="0x30001", filters=0, filter=0, filter_value=0, cost="0x20007"),
            **at("steps[1].costs[1]", zone="0x470003", filters=1, filter=1, filter_value=22824, cost="0x1001c"),
            "steps[1].selects_count": 0, "steps[1].effects_count": 2,
            **_fx("steps[1].effects[0]", "0x210000", 17), **_fx("steps[1].effects[1]", "0x210000", 23, amount=-1, duration=1)},
    "_note": "Super row 14743#2 (their 922 multi-zone cost) split over two steps; the Stride of a face-down Rapt = this unit stands, "
             "drive -1 EOT, a face-down Rapt turned face up as the cost",
    "_close": "INEXACT: the same G unit stays on VC (no new Stride: its this-turn gains / once-per-turn uses carry over); the step-1 "
              "costs are later-step costs"}}})["G-BT09/004"][1]

# ---- 2026-11-21 gfix-sets-a ROUND 2e (gfix-checker-3 thavas_probe): a select count number that resolves to 0 is read as "all":
# 002 Thavas #1 step 1 gated on 1+ rear-guard attacks this turn (condition 1089)
HAND["G-BT09/002"][1]["set"].update({"steps[1].conditions_count": 1, **_cond(1, 0, kind=1089, count=1, count_compare=1)})

# ---- 2026-11-22 gfix-sets-a (gfix-engine-5 pieces 963 / 964, vt62 + engine_g_test; gfix_engine5_pieces_20261122.md) -----------
# 020 Artiom #2: Super row 14759#2 (ACT VC 1/turn, SB1 Blue Wave: look at 7, up to one grade 3 Blue Wave) with their 979 ->
# 963 (place select 0's card on your VC as a heart) + shuffle; step 2 = 964 (if one was placed, your other hearts to the drop)
HAND["G-BT09/020"][2] = _with_remaps({"G-BT09/020": {2: {"from": "super:14759#2",
    "set": {"steps": 3, "steps[1].effects_count": 2,
            "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 1963, "steps[1].effects[0].amount": 0,
            "steps[1].effects[0].amount2": 0,
            "steps[1].effects[1].target": 1, "steps[1].effects[1].action": 12, "steps[1].effects[1].amount": 0,
            "steps[1].effects[1].amount2": 0,
            "steps[2].conditions_count": 0, "steps[2].costs_count": 0, "steps[2].selects_count": 0, "steps[2].effects_count": 1,
            "steps[2].effects[0].target": 0, "steps[2].effects[0].action": 1964, "steps[2].effects[0].amount": 0,
            "steps[2].effects[0].amount2": 0},
    "_note": "Super row 14759#2: look 7, up to one grade 3 Blue Wave placed on your VC as a heart (963), shuffle, then the other "
             "hearts to the drop if one was placed (964)",
    "_close": "exact (963 / 964, gfix-engine-5; shortcut: between steps 1 and 2 the placed card is an attached card)"}}})["G-BT09/020"][2]
HAND["G-BT09/020"][2].pop("_fallback", None)

# ---- 2026-11-25 g-engine (C2 cleanup, notes/sets/c2_inexact_by_piece_20261125.md) ------------------------------------------
# 058 Weitgore #0: event 415 (your rear-guard is retired) with high half 0x103 = the event card is another card than this one
HAND["G-BT09/058"][0]["set"]["triggers[0].event"] = 0x103019F
HAND["G-BT09/058"][0]["_close"] = ("INEXACT: 'other' kept (415 + 0x103); a retire by a rule (call over) or by the opponent's card "
                                   "also counts (no 'your card's effect or cost' event for your own rear-guards)")
# g-engine P1 (G test engine): 002 Thavas #2 = ONE power step, 918 with no cond zone = +5000 x number 957 (your rear-guard attacks
# this turn) in cond_count
HAND["G-BT09/002"][2]["set"].update({
    "steps": 2, **_fx("steps[1].effects[0]", "0x210000", 918, amount=1, amount2=5000, duration=2),
    "steps[1].effects[0].cond_zone": 0, "steps[1].effects[0].cond_kind": 0, "steps[1].effects[0].cond_count": 957})
HAND["G-BT09/002"][2].update({"_note": "Super row 14740#2: GB2 + Wave 3rd (53) + CB1: opponent cannot call grade 1+ to GC (74); if 1+ "
                                       "rear-guard attacks (1089): +5000 x 957 (918 number mode, g-engine P1)",
                              "_close": "exact (918 x number 957, G test engine)"})
# g-engine P1: 065 Bisham #0 = ONE reveal of 959 cards (step 1's condition 0 = the opponent's bind zone 0x9000e, 2+), then the
# old step 4 (call up to two thunderstrike, shuffle, end-of-turn bind row) as step 2
_g065 = HAND["G-BT09/065"][0]["set"]
_g065.update({"steps": 3, "steps[1].conditions[0].count": 2, "steps[1].conditions[0].count_compare": 1,
              "steps[1].effects[0].target_number": 959,
              **{k.replace("steps[4]", "steps[2]"): v for k, v in list(_g065.items()) if k.startswith("steps[4]")},
              "steps[2].conditions_count": 0})
HAND["G-BT09/065"][0].update({"_note": "Super row 14802#0: reveal N = the opponent's bind (number 959 = step 1's condition 0 count), "
                                       "call up to two thunderstrike among them, shuffle, bind them face up at end of turn (row #1)",
                              "_close": "exact (number 959 as target_number, G test engine)"})
# g-engine P2 (2026-11-25): 004 Rapt #1: the step-1 costs (retire two rear-guards, a face-down Rapt face up) are checked in step 0
_r004 = HAND["G-BT09/004"][1]["set"]
_r004.update({"steps[0].conditions_count": 3,
              **_cond(0, 1, kind=7, zone="0x30001", count=2, count_compare=1),
              **_cond(0, 2, kind=7, zone="0x470003", filters=1, filter=1, filter_value=22824, count=1, count_compare=1)})
HAND["G-BT09/004"][1]["_close"] = ("INEXACT: the same G unit stays on VC (no new Stride: its this-turn gains / once-per-turn uses "
                                   "carry over); the 4-part cost is exact (step-1 costs checked by step-0 conditions, g-engine P2)")

# ---- 2026-11-26 g-engine (802 re-audit, c3-builder-a's bug): their cond 802 sub 9 = "for the effect or cost of your card"; the
# importer made it 1074 (from RC) only, so event 144 (retired from RC) fired for an opponent's card or a battle too. The exe ORs a
# row's trigger entries (join 2): event 199 (this unit retired by your card's effect) + 34 (for the cost of your card's ability);
# 1074 keeps "from RC".
# card-fixer 2026-12-04 (vgsim lead 2, RP watch pass: Vicreau paid twice): exe retreat_events 0x1403389e0 fires 199 for ANY retire
# by your card's ability, cost retires too (0x140338d7e), and ALSO 34 for a cost (0x140338ee0): 199 + 34 triggered twice from one
# cost retire. 199 alone = "for the effect or cost of your card"; the second trigger record is emptied.
_SUB9 = {"triggers[0].event": 199, "triggers[0].join": 1, "triggers[1].event": 0, "triggers[1].join": 0, "triggers[1].index": 0,
         "triggers[1].scope": 0, "triggers[1].filters": 0, "triggers[1].filter": 0, "triggers[1].filter_value": 0}
for _c, _i in (("G-BT09/029", 1), ("G-BT09/S14", 1), ("G-BT09/060", 0)):
    HAND[_c][_i].setdefault("set", {}).update(_SUB9)
    HAND[_c][_i]["_note"] = HAND[_c][_i].get("_note", "") + "; event 199 for 'by the effect or cost of your card' (exe: costs too)"
    HAND[_c][_i]["_close"] = "exact: event 199 (any retire by your card's ability, cost included) + condition 1074 (from RC)"
# 064's GRANTED row (given on RC until end of turn) keeps event 144 + 1074: 199 / 34 fire after the unit left RC, when the granted
# row is gone (only 144 / 412 fire before the move; BT09 0.1.15 fights: 10 completions -> 0)
_h064 = next(h for h in HIDDEN["G-BT09/064"] if h.get("from") == "super:14801#1")
_h064["_close"] = ("INEXACT: a retire by your opponent's card or in a battle counts too (the 'by your card' events 199 / 34 come "
                   "after the unit left RC, when this granted row is gone)")

# 2026-12-01 card-fixer, user bug 6 (SPARKING "if the G unit has the thunderstrike ability" never true): filter 8 value 64 needs a
# row of the unit with header keyword 64, but this G unit's Thunderstrike row carried keyword 31 (GB3) only (the shared GB rule
# moved its GB into the header). A hidden kind-0 marker would not count (filter 8 reads printed + granted rows only). So the
# Thunderstrike row itself gets keyword 64 (no gate: 64 is opened as keyword 0) and its GB3 becomes the step condition again:
# face-up G zone cards (0x470002) >= 2, the G unit on VC being the third (this row only works from VC).
for _c, _i in (('G-BT09/001', 1),):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), "keyword": 64, "steps[0].conditions[0].zone": "0x470002",
                                   "steps[0].conditions[0].kind": 7, "steps[0].conditions[0].count": 2,
                                   "steps[0].conditions[0].count_compare": 1},
                   "_note": _e.get("_note", "") + "; Thunderstrike row: header keyword 64, GB3 as face-up G zone >= 2 (user bug 6)",
                   "_close": "exact (GB3 = the G unit on VC + 2 face-up G zone cards)"}
# card-fixer 2026-12-03 (vgsim lead 2 filter-pair guard): 003 #2 heal target pair 1 (filter 1 = its own id, Super leftover) past
# target_filters = 0; the game ignores it -> cleared (no change in game)
HAND["G-BT09/003"][2]["set"].update({"steps[0].effects[0].target_filter": 0, "steps[0].effects[0].target_filter_value": 0})
