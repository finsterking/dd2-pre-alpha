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
    "G-BT10/064": {1: {"from": "super:15726#1",
                       "_note": "Super row 15726#1 (their cond 802 count 16 -> gc1.c 1074 'from RC'); the engorged part is lost",
                       "_close": "INEXACT: fires on any retire from RC; 'engorged' needs a g-engine piece (the state at the "
                                 "moment the unit left RC, e.g. 1078 count kept on the card's last instance)"}},
})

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

HIDDEN = _super_hidden()
HIDDEN["G-BT10/066"] = [dict(ENGORGED_MARKER)]          # row 1: the marker 066 grants
# Keyword markers (G-BT06 lesson): cards printing a keyword whose row holds GB (or is text only) so filter 8 missed them;
# a no-effect kind-1 row carries the keyword (Rush 51: 040 / 091 / 096 #1 read it; Unite 59; Bloom 52)
for _kw, _name, _codes in ((51, "Rush", ("009", "090", "094", "100")), (59, "Unite", ("027",)), (52, "Bloom", ("043",))):
    for _c in _codes:
        HIDDEN.setdefault(f"G-BT10/{_c}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"})
STATS = {}
