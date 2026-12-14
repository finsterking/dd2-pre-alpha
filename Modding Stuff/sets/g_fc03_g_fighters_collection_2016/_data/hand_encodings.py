"""Hand encodings for G-FC03 Generation Stride (Mar 2015) in mod vintage_g_fc03 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-FC03/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _eff(k, j, **v):
    return {f"steps[{k}].effects[{j}].{n}": x for n, x in {"cond_kind": 0, "cond_zone": 0, "cond_grade": 0, "cond_count": 0,
                                                            "replace_value": 0, "amount2": 0, **v}.items()}


def _cond(k, j, **v):
    return {f"steps[{k}].conditions[{j}].{n}": x for n, x in {"zone": 0, "grade": 0, "grade_compare": 0, "subject_value": 0,
                                                               "filters": 0, "filter": 0, "filter_value": 0, **v}.items()}


def _engorge_steps():
    """015 #2 Gradogigant: +5000 per unit this unit's engorge retired this turn (five steps, condition 1078 >= 1 .. 5: VC
    engorge can retire all five rear-guards) + draw in the >= 3 step (G-TCB01 _engorge_n_steps, one more step)"""
    st = {"steps": 5}
    for k in range(5):
        st.update({f"steps[{k}].conditions_count": 1, f"steps[{k}].selects_count": 0, f"steps[{k}].costs_count": 0,
                   **_cond(k, 0, kind=1078, count=k + 1, count_compare=1),
                   f"steps[{k}].effects_count": 2 if k == 2 else 1,
                   **_eff(k, 0, target="0x210000", action=1, amount=5000, duration=1)})
    st.update(_eff(2, 1, target=1, action=5, amount=1, duration=0))
    return st


def _thunder_bind_steps():
    """017 granted row 2: 'for every two cards in your opponent's bind zone, your opponent chooses one of his or her rear-guards,
    retires it, and binds it face up' = five steps; each bind adds a card to that bind zone, so step k (k = 0..4) needs
    >= 3k + 2 cards (2 per earlier pick + the 1 card each earlier step bound). No 'earlier step did it' condition (c2-checker
    0.1.0: cond 45 dropped): once the opponent has no rear-guard left, the later steps have nothing to choose anyway"""
    st = {"steps": 5}
    for k in range(5):
        conds = {**_cond(k, 0, kind=7, zone="0x9000e", count=3 * k + 2, count_compare=1)}
        st.update({f"steps[{k}].conditions_count": 1, **conds, f"steps[{k}].selects_count": 1,
                   **{f"steps[{k}].selects[0].{n}": x for n, x in {"zone": "0x30018", "number": "0x10001", "chooser": 1,
                                                                   "filters": 0, "filter": 0, "filter_value": 0, "place": 0,
                                                                   "grade": 0, "grade_compare": 0}.items()},
                   f"steps[{k}].effects_count": 2,
                   **_eff(k, 0, target="0x1b0000", action=15, amount=0, duration=0),
                   **_eff(k, 1, target="0x1b0000", action=49, amount=0, duration=0)})
        if k:
            st[f"steps[{k}].costs_count"] = 0
    return st


OWN = {
    # 012 Tyr: the granted drive-check row kept (row 2 below)
    "G-FC03/012": {1: {"from": "super:31110#1", "_note": "Super row 31110#1 (SB3, look at the deck top, top or bottom, grant row 2 "
                                                         "until end of turn, action 88)", "_close": "exact"}},
    # 016 Onibibu Radar: grant row 2 (can attack a vanguard from the back row) kept
    "G-FC03/016": {1: {"from": "super:12733#1", "_note": "Super row 12733#1 (placed on VC: up to one hand card to RC; one of your "
                                                         "rear-guards +2000 and row 2 until end of turn, action 18)", "_close": "exact"}},
    "G-FC03/017": {1: {"from": "super:31114#1", "_note": "Super row 31114#1 (Thunderstrike 3 = kind 7 on 0x9000e >= 3: attacks a "
                                                         "vanguard, +10000 and row 2 until end of that battle)", "_close": "exact"}},
    "G-FC03/015": {2: {"from": "super:31113#2", "steps": {str(k): "super:31113#2:0" for k in range(1, 5)}, "set": _engorge_steps(),
                       "_note": "Super row 31113#2 on event 915 (becomes engorged): five +5000 steps on condition 1078 (units this "
                                "unit's engorge retired this turn) >= 1 .. 5, draw 1 in the >= 3 step",
                       "_close": "exact (G-TCB01 engorge pieces: event 915, condition 1078; G test engine)"}},
    # 024 Hrimthurs: their filter 9 0x29000000 (= the unit chosen in this ability) -> select 0 (0x1b0000); power check on it
    "G-FC03/024": {1: {"from": "super:31121#1",
                       "set": {**_eff(1, 0, target="0x1b0000", action=1, amount=4000, duration=1, cond_kind=18),
                               **_eff(1, 1, target="0x1b0000", action=65, amount=2, duration=0, cond_kind=18),
                               "steps[1].effects[0].target_filters": 0, "steps[1].effects[0].target_filter": 0,
                               "steps[1].effects[0].target_filter_value": 0, "steps[1].effects[1].target_filters": 0,
                               "steps[1].effects[1].target_filter": 0, "steps[1].effects[1].target_filter_value": 0,
                               **_cond(2, 0, kind=5, zone="0x1b0000", filters=1, filter=26, filter_value=20000),
                               "steps[2].conditions[0].filter2": 0, "steps[2].conditions[0].filter2_value": 0},
                       "_note": "Super row 31121#1 (end of the battle it attacked a vanguard, may SB1: one of your RGs +4000 EOT; "
                                "you may: +4000 more + schedule row 2 (retire at end of turn) on it; that unit's power >= 20000 "
                                "(kind 5 on select 0, filter 26) -> draw). Their 0x29000000 'chosen card' -> 0x1b0000",
                       "_close": "exact"}},
    # 044 Nasha: their low 0x48 ('same grade as the revealed card') -> zone low 0xE6 (gc1.c E18) compare 5
    "G-FC03/044": {1: {"from": "super:31138#1", "set": {"steps[1].conditions[1].zone": "0x100e6",
                                                         "steps[1].conditions[1].grade_compare": 5},
                       "_note": "Super row 31138#1 (placed on GC: reveal up to one hand card; you have a unit with the same grade "
                                "(zone 0x100e6: units, low 0xE6 = grade == the revealed card's, gc1.c E18) -> shield +5000 EOB)",
                       "_close": "exact (E18: zone low 0xE6, G test engine; first use in a condition)"}},
    # 034 Hougen Wing: grant on the called unit right after the call (check_refs: 0x1f0000 must follow the call), shuffle last
    "G-FC03/034": {1: {"from": "super:31129#1",
                       "set": {**_eff(1, 1, target="0x1f0000", action=88, amount=2, duration=2),
                               **_eff(1, 2, target=1, action=12, amount=0, duration=0)},
                       "_note": "Super row 31129#1 (placed on GC: one of your grade >= 1 RGs; deck card with its name (0x5001f) "
                                "called to GC (136), row 2 on it until end of that battle, shuffle: their grant/shuffle order swapped)",
                       "_close": "exact"}},
    # 047 Kundalini: their 0x29000000 'the chosen rear-guard' -> select 0 (0x1b0000)
    "G-FC03/047": {1: {"from": "super:31141#1",
                       "set": {"steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].target_filters": 0,
                               "steps[1].effects[0].target_filter": 0, "steps[1].effects[0].target_filter_value": 0},
                       "_note": "Super row 31141#1 (placed on GC: one of your RGs; you may give it row 2 (retire + CC1 at the end "
                                "of each turn) EOT, then this unit shield +5000 EOB)", "_close": "exact"}},
}
OWN_HIDDEN = {
    "G-FC03/012": [{"from": "super:31110#2", "set": {"triggers[0].event": "0x1010d", "triggers[0].grade": 1,
                                                      "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                    "_note": "granted row 2 (VC): this unit's drive check reveals grade >= 1 (event 0x1010d = 269 with compare 1 "
                             "grade 1, retail BT07/013#0 shape) -> you may SC3", "_close": "exact"}],
    "G-FC03/016": [{"from": "D-BT12/005#3", "set": {"circle": 2, "steps[0].effects_count": 1,
                                                     **_eff(0, 0, target="0x210000", action=158, amount=0, duration=0)},
                    "_note": "granted row 2 (RC CONT): action 158 = status 78 AttackVanguardFromBCGradeGE, grade >= 0 = any "
                             "vanguard (retail D-LBT02/018#0 uses amount 3)", "_close": "exact"}],
    "G-FC03/017": [{"from": "super:31114#2", "steps": {str(k): "super:31114#2:1" for k in range(1, 5)}, "set": _thunder_bind_steps(),
                    "_note": "granted row 2 (VC, end of that battle, may CB1): their 905 counter -> five steps on the opponent's "
                             "bind zone count (kind 7 0x9000e >= 2, 5, 8, 11, 14), each: they choose one RG, retire it, bind it",
                    "_close": "exact"}],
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


# ---- 0.1.1 (2026-11-19): c2-engine pieces (G test engine gc1.c, notes/sets/g_era_engine_backlog.md) + c2-checker fixes ------
N951 = lambda mode: (951 << 16) | mode       # select number: count = face-up G zone cards named as THIS card (count_named, 141)
NO_905 = {"steps[0].effects_count": 0}      # their 905 counter on step 0 (our 905 = delete.c): dropped
# 2026-11-23 (user: Flotia's GC +5000 never came on the 1st / 2nd battle): the Super row checks condition 53 = YOUR attacks this
# turn, 0 for the defender on GC; condition 11 = the battle number (game+0x6b0+0xd78, either side), same counts (>= 1, <= 2).
OWN["G-FC03/045"] = {1: {"from": "super:31139#1", "_note": "Super row 31139#1 with conditions 53 (your attacks) -> 11 (the battle "
                        "number): the defender's G guardian, 1st or 2nd battle of the turn",
                        "set": {"steps[0].conditions[0].kind": 11, "steps[0].conditions[1].kind": 11}}}

OWN.update({
    "G-FC03/001": {1: {"from": "super:31099#1", "set": {**NO_905, "steps[1].selects[0].number": N951(2)},
                       "_note": "Super row 31099#1 (Brave, 1/turn, CB1 + SB1 + a G zone card face up: deck grade 2 cards (filter 22) "
                                "up to number 951, call to separate RCs, shuffle, row 2 EOT); their 905 dropped",
                       "_close": "exact (number 951, G test engine)"}},
    # 003: "if two or more units were STAND" = two or more chosen (kind 7 on select 0, 0x1b0000) AND five rear-guards
    "G-FC03/003": {1: {"from": "super:31101#1", "set": {**NO_905, "steps[1].selects[0].number": N951(1),
                                                         **_cond(2, 0, kind=7, zone="0x6f0000", count=2, count_compare=1)},
                       "_note": "Super row 31101#1 (attacks, may CB1 + G card face up: stand exactly 951 of your RGs; 2+ chosen AND "
                                "5 RGs -> row 2 until end of that battle); their 905 + 808 'stood' dropped",
                       "_close": "ok (inferred: zone 0x6F = units this card's abilities stood this turn, history 0x30 StandTarget)"}},
    "G-FC03/005": {1: {"from": "super:31103#1", "steps": {"1": "super:31103#1:2"},
                       "set": {"steps": 2, "steps[1].selects[0].number": N951(1),
                               "steps[0].effects[2].target": "0x210000"},   # schedule on "this unit" (0x21): a G unit loses a row held on 0x23 (glint L1, G-BT02/033)
                       "_note": "Super row 31103#1 (Magia, GB2, SB1 + G card face up: up to two soul cards called +4000, to soul at "
                                "end of turn; then 951 of your units get row 3 EOT); their 905 step dropped",
                       "_close": "exact (number 951, G test engine); end-of-turn row held on 'this unit' (0x21), inferred from retail G units"}},
    "G-FC03/010": {1: {"from": "super:31108#1",
                       "set": {"steps[0].effects_count": 1, "steps[1].selects[0].number": (952 << 16) | 1,
                               **_cond(2, 0, kind=1082, count=6, count_compare=1), **_cond(3, 0, kind=1082, count=6, count_compare=1)},
                       "_note": "Super row 31108#1 (CB3 + SB3 + G card face up: retire any number of yours; opponent retires the "
                                "same number (952 = your cards this resolution retired); total retired >= 6 (1082) -> draw 2, CC1, "
                                "SC1, +20000)", "_close": "exact (952 / 1082, G test engine)"}},
    # 014: the bind of 'all but the two chosen' goes in a LATER step than the choice (filter 913 reads the frozen select 0)
    "G-FC03/014": {1: {"from": "super:31112#1", "steps": {"1": "super:31112#1:0", "2": "super:31112#1:1", "3": "super:31112#1:2"},
                       "set": {"steps": 4, "steps[0].effects_count": 0,
                               "steps[1].selects_count": 0, "steps[1].effects[0].target_filter": 913,
                               "steps[1].effects[0].target_filter_value": 0,
                               **_cond(2, 0, kind=7, zone="0x4b0001", count=3, count_compare=1)},
                       "_note": "Super row 31112#1: opponent chooses two RGs; next step binds their RGs NOT chosen (0xe0018 + filter 913, "
                                "G test engine); 3+ bound this ability (kind 7 on 0x4b0001) -> they put two bind cards into the drop; "
                                "row 2 scheduled (end of turn: the bound cards to hand)", "_close": "exact (filter 913, G test engine)"}},
    # 020 Frederick: action 1947 (+1000 x soul, summed per card per turn) + condition 1083 on that sum; their 809 gate kept as
    # 1083 < 10000 on step 0 (a false step-0 condition cancels the ability = 'cannot be used for the rest of that turn')
    "G-FC03/020": {1: {"from": "super:31117#1",
                       "set": {**_cond(0, 0, kind=1083, count=10000, count_compare=4),
                               **_eff(0, 0, target="0x210000", action=1947, amount=1000, duration=1),
                               **_cond(1, 0, kind=1083, count=10000, count_compare=1)},
                       "_note": "Super row 31117#1 (ACT VC, hand card to soul: +1000 per soul card EOT via action 1947; sum >= 10000 "
                                "(1083) -> front row RGs +5000 EOT; usable only while the sum < 10000)",
                       "_close": "exact (947 / 1083, G test engine)"}},
    # 024 (c2-checker: 295 crashes, the end-of-turn retire hit the VC): retail Rue BT02/039 shape = schedule on THIS card (65 on
    # 0x210000), the delayed row retires 0x860000 (the unit the scheduling ability chose)
    "G-FC03/024": {1: {**OWN["G-FC03/024"][1], "set": {**OWN["G-FC03/024"][1]["set"],
                                                         **_eff(1, 1, target="0x210000", action=65, amount=2, duration=0, cond_kind=18)}}},
})
# c2-checker 0.1.1: two imported Super rows read the wrong result list
OWN["G-FC03/041"] = {1: {"from": "super:31136#1", "set": {"steps[2].conditions[0].zone": "0x1b0000"},
                         "_note": "Super row 31136#1 (placed on GC: look at three, one into soul; it is grade >= 1 -> shield +5000, the "
                                  "rest to the deck bottom): their 0x1f0000 (cards this ability CALLED) -> 0x1b0000 (step 1's choice)",
                         "_close": "exact"}}
OWN["G-FC03/042"] = {1: {"from": "super:31370#1", "set": {"steps[1].conditions[0].kind": 61},
                         "_note": "Super row 31370#1 (placed on GC: up to two drop cards to the deck bottom; two put -> shield "
                                  "+5000): their 227 (PutSoul results) -> 61 (ReturnDeck results, type 0x24) == 2",
                         "_close": "exact"}}
OWN["G-FC03/019"] = {1: {"from": "super:31116#1",
                         "set": {"steps[0].effects[0].amount": 2, "steps[1].selects[0].filter": 913, "steps[1].selects[0].filter_value": 0,
                                 "steps[0].effects_count": 2, "steps[0].effects[1].index": 1, "steps[0].effects[1].action": 1949,
                                 "steps[0].effects[1].amount": 2, "steps[0].effects[1].target": "0x1b0000"},   # 949: becomes charging events 948 / 949
                         "_note": "Super row 31116#1 (ACT VC 1/turn CB1): any number of your RGs with the charge ability (filter 8 = 63) "
                                  "get the charging marker row 2 (importer STATES row 2) EOT; next step up to five of your RGs NOT "
                                  "chosen in select 0 (filter 913, G test engine) +2000 EOT",
                         "_close": "exact (filter 913 + charging marker, G test engine)"}}
# E22 (c2-engine-2 2026-11-19, G test engine gunits.c): a SECOND kind-8 row = the Sebreeze Stride; the engine / vgsim hard-code
# its board (VG grade 3, opponent VG grade 2, no face-up G zone card, condition 1081), so no step-0 conditions here
OWN["G-FC03/049"] = {1: {"from": "DZ-BT06/005#0",
                         "set": {"steps[0].costs_count": 2},
                         "entries": {"steps[0].costs[0]": "BT01/010#0:steps[0].costs[0]",                            # CB2
                                     "steps[0].costs[1]": "BT01/043#0:steps[0].costs[1]"},                           # discard 1
                         "_note": "Sebreeze: second Stride row (kind 8, E22) after #0, cost CB2 & discard 1 card from hand; "
                                  "board checks hard-coded in the G test engine",
                         "_close": "INEXACT (E22: offered in the Stride step, not as a main-phase G zone ACT)"}}
OWN_HIDDEN["G-FC03/019"] = [{"from": "D-LBT03/001#1", "clear": ["steps[0].effects[0]"],   # = import_super.STATE_ROWS[2]
                              "set": {"keyword": 202, "triggers[0].join": 3, "triggers[0].event": 299, "triggers[1].join": 2,
                                      "triggers[1].event": 21, "triggers[2].join": 2, "triggers[2].event": 417},
                              "_note": "charging (state 2) marker row: keyword 202, end of its battle -> deck bottom (D-LBT03/001#1)",
                              "_close": "exact (importer STATES marker)"}]
OWN_HIDDEN["G-FC03/024"] = [{"from": "super:31121#2", "set": {"triggers[0].scope": 1, "steps[0].effects[0].target": "0x860000"},
                             "_note": "granted row 2 (scheduled, end of turn): retire 0x860000 = the unit the scheduling ability chose "
                                      "(retail BT02/039#1)", "_close": "exact"}]
# g-gaps 2026-11-30 (helper h-rough-b, lead g-gaps-4): ROUGH rows made exact / closer, proven by forced tests (vgsim
# tests/test_g_gaps_rough_fc03_20261129.py; report bench_ggaps/rows/g_fc03_g_fighters_collection_2016_rough_report.md). They replace the built rows.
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

HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
# 008 #1 Verano (gfix-sets-b 2026-11-21; gfix-engine ANS: the 922 split is OK, INEXACT): their 922 = row 2's cost (SB1 + a G
# card face up + a hand card to the deck; then a drop card to the deck) + row 3: up to two hand cards called (their 905
# dropped); choose number 951 of your RGs (face-up Verano); same name as each (0xF7, a later step) from the deck, called to
# separate RCs, Boost (19) on each called one (0x1F, right after the call), shuffle
_v008 = {"from": "super:31106#1",
    "steps": {"0": "super:31106#2:0", "1": "super:31106#2:1", "2": "super:31106#3:0", "3": "super:31106#3:1"},
    "set": {"steps": 4, "steps[2].effects_count": 1,
            "steps[3].selects_count": 2,
            "steps[3].selects[0].number": N951(1),
            "steps[3].selects[1].zone": "0x500f7", "steps[3].selects[1].number": N951(2), "steps[3].selects[1].chooser": 256,
            "steps[3].effects_count": 3,
            **_eff(3, 0, target="0x1c0000", action=4, amount=0, duration=0),
            **_eff(3, 1, target="0x1f0000", action=19, amount=0, duration=1),
            **_eff(3, 2, target=1, action=12, amount=0, duration=0)},
    "_note": "Super row 31106#1 with their 922 split: costs (steps 0-1), up to two hand cards called (step 2); ONE step like "
             "D-LBT01/045 (gfix-engine-5 2026-11-22, chosen lists purge moved cards before every select): select 0 = 951 RGs "
             "(face-up Verano), select 1 = the same names from the deck (0xF7), list 1 called, Boost until end of turn (0x1F, "
             "right after the call), shuffle (step 3)",
    "_close": "INEXACT: the drop-to-deck cost is a later step (gfix-engine: split OK); no one-per-name cap on 0xF7 (B13)"}
HAND.setdefault("G-FC03/008", {})[1] = _with_remaps({"x": {1: _v008}})["x"][1]
# 006 #1 Warp Drive (round 2, gfix-sets-b-2; existing pieces instead of E-R): CB1 + SB1, a face-down G card face up (you may;
# their 905 count dropped); if you have a face-up Warp Drive in the G zone, up to ONE rear-guard is time leaped (time_leap.py:
# bind 49 + 914, then D-PR/676's grade +1 deck call + shuffle + schedule row #2); then the opponent's RG to the deck bottom
# (41) with grade <= the number this card's time leap remembered (zone low 0x1A3, gfix-engine-2)
import sys as _sys_tl
_sys_tl.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402
WARP_DRIVE = 22547
_w006, _w006_delayed = time_leap("31104#1", 2, step=1, effect=0, grant=True)   # Warp Drive is a G unit: a row it holds is lost when it returns to the G zone (time_leap.py grant)
_w006["set"].update({
    "steps": 5, "steps[0].effects_count": 1,
    **at("steps[0].effects[1]", target=0, target_filters=0, target_filter=0, target_filter_value=0, action=0, amount=0,
         amount2=0, duration=0),
    "steps[1].conditions_count": 1,
    **at("steps[1].conditions[0]", kind=7, zone="0x470002", filters=1, filter=1, filter_value=WARP_DRIVE, count=1,
         count_compare=1)})
_w006["set"].update({
    "steps": 4, "steps[3].conditions_count": 0, "steps[3].costs_count": 0, "steps[3].selects_count": 1,
    **at("steps[3].selects[0]", zone="0x301a3", filters=0, filter=0, filter_value=0, grade=0, grade_compare=2,
         number="0x10001", chooser=0),
    "steps[3].effects_count": 1,
    **at("steps[3].effects[0]", target="0x1b0000", action=41, amount=0, amount2=0, duration=0)})
_w006["_note"] += ("; round 2: one time leap when a Warp Drive is face up in the G zone (kind 7 on 0x470002), then the "
                   "opponent's RG with grade <= the number this card's time leap remembered (gfix-engine-2 zone low 0x1A3) "
                   "to the deck bottom")
_w006["_close"] = ("INEXACT: at most ONE rear-guard is time leaped (each leap = bind + a grade +1 deck-call step; 5 steps); "
                   "'time leaped with this effect' = any face-up time-leaped card in your bind zone (tleap.c filter 905)")
HAND.setdefault("G-FC03/006", {})[1] = _with_remaps({"x": {1: _w006}})["x"][1]
HIDDEN["G-FC03/006"] = HIDDEN.get("G-FC03/006", []) + [_w006_delayed]
# 007 #1 Maread (round 2, gfix-sets-b-2; gfix-engine-2 13:40 NATIVE answer + condition 1090): the Super row's costs (CB1 + a
# face-down G card face up + discard 1; their 905 counts dropped); up to N normal units from the drop (N = face-up Maread in the
# G zone, number 951) with the sum of their grades <= 4 = select mode 34 on zone 0x600E3 grade 4 (compare 2), called (4); this unit
# critical +1 per unit this ability called (normal units' original critical = 1): steps 2-4 = condition 1090 (this ability's
# Call results, G test engine) >= 1 / 2 / 3
MAREAD = 22548
_m007 = {"from": "super:31105#1", "clear": ["steps[0].effects[0]", "steps[0].effects[1]"],
         "set": {"steps": 5, "steps[0].effects_count": 0,
                 "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 1,
                 **at("steps[1].selects[0]", zone="0x600e3", filters=1, filter=4, filter_value=1, grade=4, grade_compare=2,   # low 0xE3 = fixed-total sum limit (dzbt11_e5.c; the game reads mode 34's grade only on 0x77 / 0xFA / 0xE3, gfix-engine-3)
                      number=N951(34), chooser=256),
                 "steps[1].effects_count": 1,
                 **_eff(1, 0, target="0x1b0000", action=4, amount=0, duration=0)},
         "_note": "Super row 31105#1 costs; up to 951 normal units from the drop with grade sum <= 4 (select mode 34 grade 4), "
                  "called; this unit critical +1 per called unit (condition 1090 >= 1 / 2 / 3), until end of turn",
         "_close": "INEXACT: critical +1 per called unit assumes original critical 1 (normal units), at most +3 (5 steps)"}
for _k in (2, 3, 4):
    _m007["set"].update({
        f"steps[{_k}].conditions_count": 1,
        **at(f"steps[{_k}].conditions[0]", kind=1090, zone=0, filters=0, filter=0, filter_value=0, count=_k - 1,
             count_compare=1),
        f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1,
        **_eff(_k, 0, target="0x210000", action=3, amount=1, duration=1)})
HAND.setdefault("G-FC03/007", {})[1] = _with_remaps({"x": {1: _m007}})["x"][1]
STATS = {}
# 018 X-phoenix #1 (c2-checker spot-check: cancelled 1464 / 1464): condition kind 10 = highest power in its ZONE; the Super row
# left zone 0 (nothing -> 0), so "this unit's power >= 35000" never held: zone 0x210000 (this unit)
_e018 = dict(HAND["G-FC03/018"][1]); _e018["set"] = {**_e018.get("set", {}), "steps[0].conditions[0].zone": "0x210000"}
_e018["_note"] = _e018.get("_note", "") + "; kind 10 on zone 0x210000 (this unit), was zone 0"; _e018["_close"] = "exact"
HAND["G-FC03/018"][1] = _e018

# ---- 2026-11-25 g-engine (C2 cleanup, notes/sets/c2_inexact_by_piece_20261125.md; commander: FC03 has no other owner) ------
# 008 Verano #1 (g-engine P2): the step-1 cost (a drop card to the deck) is checked in step 0 (your drop holds 1+ card)
HAND["G-FC03/008"][1]["set"].update({"steps[0].conditions_count": 1,
                                     **_cond(0, 0, kind=7, zone="0x60001", count=1, count_compare=1)})
HAND["G-FC03/008"][1]["_close"] = ("INEXACT: no one-per-name cap on the 0xF7 call (a 'call with different names' select has no "
                                   "retail mode without a grade-sum limit); the 4-part cost is exact (step-1 drop cost checked "
                                   "by a step-0 condition, g-engine P2)")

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

# ---- 2026-11-26 g-engine (commander; c3-builder-b's BT10 Engorge probe): 015 #1's "retire one or more" select (number -65535)
# came without chooser 256, so EVERY other rear-guard was retired; the Super's G-TCB01 Engorge rows have it.
HAND["G-FC03/015"][1].setdefault("set", {})["steps[1].selects[0].chooser"] = 256
HAND["G-FC03/015"][1]["_note"] = HAND["G-FC03/015"][1].get("_note", "") + "; chooser 256 on the any-number retire (was missing)"

# ---- 2026-12-11 spec-move: rows that 2026-12-07/08 sessions (the gc-grant review stage_gc_grant.py; these replace the old live grants built above) wrote into the SPECS only, so a FULL run_set
# (apply_preview / apply_same_shape / apply_hand) undid them (G-BT06, G-CHB01, G-EB02 on 2026-12-11). Copied as they are from
# the specs that 1.8.54-T shipped (fix_card.py --parity: same), so a full rebuild gives the same rows. Fix these rows HERE.
HAND.setdefault("G-FC03/034", {})[1] = {'from': 'super:31129#1',
 'set': {'steps[1].effects[1].cond_kind': 0,
         'steps[1].effects[1].cond_zone': 0,
         'steps[1].effects[1].cond_grade': 0,
         'steps[1].effects[1].cond_count': 0,
         'steps[1].effects[1].replace_value': 0,
         'steps[1].effects[1].amount2': 0,
         'steps[1].effects[1].target': 0,
         'steps[1].effects[1].action': 0,
         'steps[1].effects[1].amount': 0,
         'steps[1].effects[1].duration': 0,
         'steps[1].effects[2].cond_kind': 0,
         'steps[1].effects[2].cond_zone': 0,
         'steps[1].effects[2].cond_grade': 0,
         'steps[1].effects[2].cond_count': 0,
         'steps[1].effects[2].replace_value': 0,
         'steps[1].effects[2].amount2': 0,
         'steps[1].effects[2].target': 1,
         'steps[1].effects[2].action': 12,
         'steps[1].effects[2].amount': 0,
         'steps[1].effects[2].duration': 0},
 '_note': 'Super row 31129#1 (placed on GC: one of your grade >= 1 RGs; deck card with its name (0x5001f) called to GC (136), '
          'row 2 on it until end of that battle, shuffle: their grant/shuffle order swapped) | 2026-12-07 night gc-grant '
          "review: steps[1].effects[1] (88 = the called guardian's 'retired from GC -> deck bottom') emptied (action 0): a G "
          "guardian's / guardian's action-88 grant to another unit dies once the guardian leaves the GC (replay 165938 "
          'Kundalini G-FC03/047; vgsim Engine.grant_alive) and guardians leave at the retire stage; retail never grants from '
          'the GC to another unit (all GC grants target the guardian itself, DZ-BT06/048)',
 '_close': "INEXACT: the called guardian's 'retired from GC -> deck bottom' is not built (a GC -> other unit grant cannot fire "
           'in game; parked); the rest exact'}
HAND.setdefault("G-FC03/047", {})[1] = {'from': 'D-BT05/039#1',
 'set': {'keyword': 0},
 '_fallback': True,
 '_note': "text only (2026-12-07 night gc-grant review): it was super:31141#1; its effect gives the rear-guard's end-of-turn "
          "retire + CC1 (and so its +5000 reward) with action 88 from the GC: a G guardian's / guardian's action-88 grant to "
          'another unit dies once the guardian leaves the GC (replay 165938 Kundalini G-FC03/047; vgsim Engine.grant_alive) '
          'and guardians leave at the retire stage; retail never grants from the GC to another unit (all GC grants target the '
          'guardian itself, DZ-BT06/048)',
 '_close': 'INEXACT: text only (a GC -> other unit grant cannot fire in game; parked)'}
