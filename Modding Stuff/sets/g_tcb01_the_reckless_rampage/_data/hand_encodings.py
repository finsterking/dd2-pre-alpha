"""Hand encodings for G-TCB01 Generation Stride (Mar 2015) in mod vintage_g_tcb01 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-TCB01/040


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


# ---- 2026-11-17: the flagged Super rows (G-TCB01, Engorge / Charge) ---------------------------------------------------
TACHIKAZE = 10


def _sub22(key):
    """their sub-event 22 'when this unit is put into your deck from RC' = event 445 (this unit leaves the RC) + filter 907
    0x100 (its position now = the deck, ePosition 8)"""
    return {"from": f"super:{key}",
            "set": {"triggers[0].event": 445, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                    "triggers[0].filter": 907, "triggers[0].filter_value": "0x100", "triggers[0].filter2": 0,
                    "triggers[0].filter2_value": 0},
            "_note": f"Super row {key} (sub-event 22) on event 445 + filter 907 0x100 (now in the deck)",
            "_close": "exact"}


def _bound_call(key, step):
    """their 'call that card from the bind zone' (bind zone + filter 9 0x29000000 = the card this ability bound) = zone 0x4B0001"""
    return {f"steps[{step}].selects[0].zone": "0x4b0001", f"steps[{step}].selects[0].filters": 0,
            f"steps[{step}].selects[0].filter": 0, f"steps[{step}].selects[0].filter_value": 0}


def _engorge_n_steps(key):
    """030 Tyrannobrute: '+5000 for each unit retired by this unit's engorge this turn' = four steps, each +5000 when
    condition 1078 (the engorge count) >= 1 / 2 / 3 / 4"""
    st = {"steps": 5}
    for k in range(5):
        st.update({f"steps[{k}].conditions_count": 1, f"steps[{k}].conditions[0].kind": 1078,
                   f"steps[{k}].conditions[0].zone": 0, f"steps[{k}].conditions[0].grade": 0,
                   f"steps[{k}].conditions[0].subject_value": 0, f"steps[{k}].conditions[0].count": k + 1,
                   f"steps[{k}].conditions[0].count_compare": 1, f"steps[{k}].effects_count": 1,
                   f"steps[{k}].effects[0].action": 1, f"steps[{k}].effects[0].target": "0x210000",
                   f"steps[{k}].effects[0].amount": 5000, f"steps[{k}].effects[0].amount2": 0,
                   f"steps[{k}].effects[0].duration": 1, f"steps[{k}].effects[0].cond_kind": 0,
                   f"steps[{k}].effects[0].cond_zone": 0, f"steps[{k}].effects[0].cond_grade": 0,
                   f"steps[{k}].effects[0].replace_value": 0})
    return {"from": f"super:{key}", "steps": {"1": f"super:{key}:0", "2": f"super:{key}:0", "3": f"super:{key}:0", "4": f"super:{key}:0"},
            "set": st,
            "_note": f"Super row {key} (event 915 becomes engorged): +5000 per condition 1078 step (count >= 1 .. 5; five = "
                     "every rear-guard circle)",
            "_close": "exact (five steps cover the five rear-guards an engorge can retire)"}


OWN.update({
    "G-TCB01/023": {0: legion_act([32078, 22235], ["Shura Stealth Dragon, Daranicongo", "Shura Stealth Dragon, Murasamecongo"])},
    "G-TCB01/064": {0: {"from": "BT02/059#0", "set": {"steps[0].selects[0].filter_value": TACHIKAZE},
                        "_note": "BT02/059#0 (ACT RC [soul this]: one of your <<clan>> +3000 EOT) with clan 10 Tachikaze", "_close": "exact"}},
    "G-TCB01/071": {0: {"from": "TD05/010#0", "_note": "TD05/010#0 (the same text: [discard] attack hits in the battle it boosted: draw)",
                        "_close": "exact"}},
    # 018: "then, if this unit is charging, the called unit and this unit +5000" in the call's step (0x1F0000 = the units the
    # effect before called), each with an effect condition: this unit has the charging marker row (kind 7 + filter 8 keyword 202)
    "G-TCB01/018": {1: {"from": "super:26084#1",
                        "set": {**_bound_call("26084#1", 1), "steps": 2, "steps[1].effects_count": 3,
                                **{f"steps[1].effects[{k}].{f}": v for k, tgt in ((1, "0x1f0000"), (2, "0x210000")) for f, v in (
                                    ("index", k), ("action", 1), ("target", tgt), ("amount", 5000), ("duration", 1),
                                    ("cond_zone", "0x210000"), ("cond_filters", 1), ("cond_filter", 8), ("cond_filter_value", 202),
                                    ("cond_kind", "0x10007"), ("cond_count", 1))}},
                        "_note": "Super row 26084#1: the bound card called back = zone 0x4B0001; the charging +5000s as effect "
                                 "conditions (charging marker keyword 202) after the call",
                        "_close": "exact"}},
    "G-TCB01/042": {1: {"from": "super:26105#1", "set": _bound_call("26105#1", 1),
                        "_note": "Super row 26105#1 (sub 23 = 913 + 0x103): the bound card called back = zone 0x4B0001", "_close": "exact"}},
    "G-TCB01/025": {0: {"from": "super:26091#0", "set": {"steps[2].conditions[0].filters": 0, "steps[2].conditions[0].filter": 0,
                                                          "steps[2].conditions[0].filter_value": 0},
                        "_note": "Super row 26091#0: 'if a card was put' read as 'your opponent has a card in the drop zone'",
                        "_close": "INEXACT: the +2000 also comes when the opponent's bind zone was empty but their drop is not"}},
    "G-TCB01/028": {2: {"from": "super:26093#2", "set": {"steps[1].conditions[0].filters": 0, "steps[1].conditions[0].filter": 0,
                                                          "steps[1].conditions[0].filter_value": 0},
                        "_note": "Super row 26093#2: 'if a card was put' read as 'your opponent has a card in the drop zone'",
                        "_close": "INEXACT: the Counter Charge also comes when the opponent's bind zone was empty but their drop is not"}},
    "G-TCB01/040": {0: {"from": "super:26103#0",
                        "set": {"triggers[0].event": 120, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                                "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                        "_note": "Super row 26103#0 (sub 24) on event 120 (another of your units placed on RC) + filter 8 charge keyword",
                        "_close": "INEXACT: no same-column / by-your-card's-effect check"}},
    "G-TCB01/057": {1: {"from": "super:26119#1", "set": {"steps[0].effects[0].action": 281, "steps[0].effects[0].duration": "0x10000"},
                        "_note": "Super row 26119#1: their 914 -> retail action 281 (BT02/017#0: no grade 0 to GC in this unit's battle)",
                        "_close": "exact"}},
    "G-TCB01/030": {1: _engorge_n_steps("26095#1")},
    # the paragraphs that grant the hidden rows below, again from their Super rows (the importer cleared the grants)
    "G-TCB01/014": {1: {"from": "super:26080#1", "_note": "Super row 26080#1 with its grant of hidden row #2", "_close": "exact"}},
    "G-TCB01/036": {1: {"from": "super:26100#1", "_note": "Super row 26100#1 with its grant of hidden row #2", "_close": "exact"}},
    "G-TCB01/038": {1: {"from": "super:26102#1", "_note": "Super row 26102#1 with its grant of hidden row #3", "_close": "exact"}},
    "G-TCB01/070": {1: {"from": "super:26128#1", "_note": "Super row 26128#1 with its grant of hidden row #2", "_close": "exact"}},
})
# ---- 2026-11-21 gfix-sets-b: text-only / rough rows with existing pieces (gfix_engine_groups_20261121.md B1-B3) ----------
_C1080 = lambda s: at(f"steps[{s}].conditions[0]", kind=1080, zone=0, filters=0, filter=0, filter_value=0, count=1,
                      count_compare=1)        # gc1.c 1080: this ability put a card into the drop zone ("if a card was put")
OWN.update({
    # 001: opponent chooses four hand cards (chooser 1 flips to their hand), the rest bound face down (243) = their hand
    # cards NOT chosen (filter 913, a later step than the choice, as G-FC03/014); end of turn the bound cards to hand (row 2)
    "G-TCB01/001": {1: {"from": "super:26067#1", "set": {"steps[1].effects[0].target_filter": 913,
                                                          "steps[1].effects[0].target_filter_value": 0},
                        "_note": "Super row 26067#1: opponent keeps four hand cards, binds the rest face down (243 on 0x4000e + "
                                 "filter 913 not chosen); row 2 (end of turn: 0x4B000E to hand) scheduled by 65 on this card",
                        "_close": "exact (filter 913, G test engine; FC03/014 shape)"}},
    # 003: their 905 counter dropped; "one per face-up G zone card" = number 954 (all face-up G zone cards), mode 2 = call
    "G-TCB01/003": {1: {"from": "super:26069#1", "set": {"steps[0].effects_count": 0,
                                                          "steps[1].selects[0].number": (954 << 16) | 2},
                        "_note": "Super row 26069#1: deck search up to number 954 (face-up G zone cards), call to separate "
                                 "RCs, shuffle; their 905 dropped", "_close": "exact (number 954, G test engine)"}},
    "G-TCB01/025": {0: {"from": "super:26091#0", "set": _C1080(2),
                        "_note": "Super row 26091#0; 'if a card was put' = condition 1080 (this ability put a card into the drop)",
                        "_close": "exact (condition 1080, G test engine)"}},
    "G-TCB01/028": {2: {"from": "super:26093#2", "set": _C1080(1),
                        "_note": "Super row 26093#2; 'if a card was put' = condition 1080 (this ability put a card into the drop)",
                        "_close": "exact (condition 1080, G test engine)"}},
    # 040: same column = retail event 114 (your other unit placed in this unit's column, D-LBT01/086) + filter 8 charge
    "G-TCB01/040": {0: {"from": "super:26103#0",
                        "set": {"triggers[0].event": 114, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                                "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                        "_note": "Super row 26103#0 (sub 24) on retail event 114 (your other unit placed in this unit's column) "
                                 "+ filter 8 charge keyword",
                        "_close": "INEXACT: a normal call from hand also triggers it (no 'due to an effect' check)"}},
    # 053: their 909 = run hidden row 2 once (gfix-engine: REPEAT); row 2's two steps under row 1's header + hand condition
    "G-TCB01/053": {1: {"from": "super:26116#1", "steps": {"0": "super:26116#2:0", "1": "super:26116#2:1"},
                        "set": {"steps": 2, "steps[0].conditions_count": 1,
                                **at("steps[0].conditions[0]", kind=43, zone="0x40001", count=0, count_compare=4)},
                        "_note": "Super row 26116#1 (placed on RC, GB1, hand < opponent's: kind 43 as retail BT06/063) with "
                                 "row 2's body: draw, this unit to the deck (105), shuffle; one of your other units +3000 EOT",
                        "_close": "exact"}},
    # 060: their 912 in a CONT = gc1.c 918 (stat 1 power, x3000 per card of the cond selector): your units with the
    # engorged marker row (filter 8 keyword 201)
    "G-TCB01/060": {1: {"from": "super:26121#1",
                        "set": {**at("steps[0].effects[0]", action=918, amount=1, amount2=3000, cond_kind=0, cond_filters=1,
                                     cond_filter=8, cond_filter_value=201)},
                        "_note": "Super row 26121#1: 918 CONT +3000 per your unit with the engorged marker (keyword 201)",
                        "_close": "exact (918 CONT, G test engine)"}},
})
HIDDEN_OWN = {
    # 014 #2: their 382 = condition 1011 (it is your turn)
    "G-TCB01/014": [{"from": "super:26080#2", "set": {"steps[0].conditions[0].kind": 1011, "triggers[0].filter_value": 219, "steps[0].costs[0].filter_value": 219},   # part 219 = their 665 Ancient Dragon
                     "_note": "Super row 26080#2 with their 382 -> 1011 (it is your turn)", "_close": "exact"}],
    "G-TCB01/036": [_sub22("26100#2")],
    "G-TCB01/038": [_sub22("26102#3")],
    "G-TCB01/070": [_sub22("26128#2")],
}

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _c, _rows in HIDDEN_OWN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + [_with_remaps({"x": {0: r}})["x"][0] for r in _rows]
STATS = {}

# ---- 2026-11-26 g-engine (c3-builder-b's finding, BT10 probe): the engorged (201) / successful (203) STATE marker rows were built
# from D-BT05/039#1 = a kind-1 CONT, so the marker sat on the card ALL the time and filter 8 = 201 / 203 was always true (every
# Engorge card "engorged" before it attacked). Granted-only marker rows are kind 0 (the charging row D-LBT03/001#1 already is);
# action 88 grants them until end of turn.
_nmark = 0
for _c, _lst in HIDDEN.items():
    for _h in (_lst or []):
        if _h.get("from") == "D-BT05/039#1" and (_h.get("set") or {}).get("keyword") in (201, 203):
            _h.setdefault("set", {})["kind"] = 0
            _nmark += 1
