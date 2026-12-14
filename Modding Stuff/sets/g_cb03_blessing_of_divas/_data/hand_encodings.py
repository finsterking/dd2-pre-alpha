"""Hand encodings for G-CB03 Generation Stride (Mar 2015) in mod vintage_g_cb03 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CB03/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _cond(k, j, **v):
    return {f"steps[{k}].conditions[{j}].{n}": x for n, x in {"zone": 0, "grade": 0, "grade_compare": 0, "subject_value": 0,
                                                               "filters": 0, "filter": 0, "filter_value": 0, "count": 0,
                                                               "count_compare": 0, **v}.items()}


def _battle_phase(part, k=0):
    """'during the battle phase' (their cond 402 count 5: either player's) = vanguard with the part, then the OR group (count_compare
    high half 2 starts it, condition_list_eval): 152 your battle phase / 245 your opponent's battle phase"""
    return {f"steps[{k}].conditions_count": 3, **_cond(k, 0, kind=5, zone="0x20001", filters=1, filter=2, filter_value=part),
            **_cond(k, 1, kind=152, count_compare="0x20000"), **_cond(k, 2, kind=245)}


def _text(why):
    return {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True, "_note": "text only", "_close": "INEXACT: text only (" + why + ")"}


PRISM, DUO, VELVET_RAINDEAR = 101, 407, 19113      # name parts PR♥ISM / Duo; EB02/016 Velvet Voice, Raindear
OWN = {
    # 004 Raindear: their 811 (card in the trigger zone) -> the event card (the revealed grade 3, 0x2e0000) is Velvet Voice; OR group
    # with the soul check kept (their c0 count_compare 0x20000)
    "G-CB03/004": {0: {"from": "super:31286#0", "set": _cond(1, 1, kind=5, zone="0x2e0000", filters=1, filter=1, filter_value=VELVET_RAINDEAR),
                       "_note": "Super row 31286#0 (drive check reveals a grade 3, 1/turn, hand card to soul: up to one RG to hand; "
                                "Velvet Voice, Raindear in your soul OR is the revealed card -> drive +1 EOT)",
                       "_close": "exact (the trigger zone holds the revealed card while this resolves)"}},
    # 010 Vita: 'each turn's main phase' = their trigger 1 sub-event 18 (opponent's main phase) -> gc1.c event 919 (test engine)
    "G-CB03/010": {1: {"from": "super:31292#1", "set": {"triggers[1].event": 919, "triggers[1].grade": 0, "triggers[1].filters": 0,
                                                         "triggers[1].filter": 0, "triggers[1].filter_value": 0},
                       "_note": "Super row 31292#1: event 58 (your main phase) OR 919 (your opponent's, gc1.c test engine)",
                       "_close": "exact (event 919, G test engine)"}},
    "G-CB03/018": {0: {"from": "super:31300#0", "set": {"steps[0].conditions[0].filter": 8, "steps[0].conditions[0].filter_value": 26},
                       "_note": "Super row 31300#0 (event 124 your other RG returned to hand, SB1): their 0x2700041a (vanguard with "
                                "LB4) -> filter 8 keyword 26 (LB4 header keyword, retail EB03/007#0)", "_close": "exact"}},
    "G-CB03/023": {0: {"from": "super:31305#0", "set": _battle_phase(PRISM),
                       "_note": "Super row 31305#0 (returned to hand from RC): their 402 'battle phase' -> PR♥ISM vanguard AND (152 OR 245)",
                       "_close": "exact"}},
    "G-CB03/034B": {0: {"from": "super:31318#0", "set": _battle_phase(DUO),
                        "_note": "Super row 31318#0: their 402 'battle phase' -> Duo vanguard AND (152 OR 245); reveal 3 named -> CC1",
                        "_close": "exact"}},
    "G-CB03/034W": {0: {"from": "super:31319#0", "set": {**_battle_phase(DUO), "steps[1].selects[0].filter_value": 22667},
                        "_note": "Super row 31319#0 (W print): as 034B", "_close": "exact"}},
    "G-CB03/040": {1: {"from": "super:31326#1",
                       "set": {"triggers[0].event": 42, "triggers[0].grade": 0, "triggers[0].filters": 2, "triggers[0].filter": "0x10002",
                               "triggers[0].filter_value": PRISM, "triggers[0].filter2": 18, "triggers[0].filter2_value": 3},
                       "_note": "Super row 31326#1: event 42 (your vanguard is placed; it ignores the grade half) + filters PR♥ISM AND grade >= 3 (filter 18), may return "
                                "one of your other PR♥ISM RGs to hand",
                       "_close": "INEXACT: the CURRENT name is read (a G unit striding over a PR♥ISM heart also counts)"}},
    "G-CB03/024B": {0: SENTINEL, 1: _text("call five deck cards to GC, then a same-name pair from GC to the deck bottom: engine request")},
    "G-CB03/024W": {0: SENTINEL, 1: _text("call five deck cards to GC, then a same-name pair from GC to the deck bottom: engine request")},
    "G-CB03/039B": {0: FORERUNNER, 1: None},
    "G-CB03/039W": {0: FORERUNNER, 1: None},
}
# 039 Duo Cotton Sleeper, Ichika #1: BT02/048#0 (ACT RC, [put this unit into your soul]) + G-CB03/031B's reveal steps (Super
# 31314#0 steps 1 / 2: reveal up to three, kind 7 on the revealed 0x1e0000 == 3 AND condition 72 (different names among them) == 1)
_SEL = lambda k, **v: {f"steps[{k}].selects[0].{n}": x for n, x in {"filters": 0, "filter": 0, "filter_value": 0, "place": 0,
                                                                   "grade": 0, "grade_compare": 0, **v}.items()}
ICHIKA = {"from": "BT02/048#0", "steps": {"1": "super:31314#0:1", "2": "super:31314#0:2"},
          "set": {"steps": 3, "steps[0].conditions_count": 0, "steps[0].selects_count": 1,
                  **_SEL(0, zone="0x30006", filters=1, filter=2, filter_value=DUO, number="0x10001", chooser=256),
                  "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 28,
                  "steps[0].effects[0].cond_kind": 5, "steps[0].effects[0].cond_zone": "0x20001", "steps[0].effects[0].cond_filters": 1,
                  "steps[0].effects[0].cond_filter": 2, "steps[0].effects[0].cond_filter_value": DUO,
                  **_SEL(1, zone="0x40001", number="0x30001", chooser=256),
                  "steps[2].selects_count": 1, **_SEL(2, zone="0x10001", number="0x30001", chooser=256),
                  "steps[2].effects[0].target": "0x1b0000", "steps[2].effects[0].amount": 4000},
          "_note": "BT02/048#0 (ACT RC, this unit to soul) + steps from Super 31314#0 (G-CB03/031B): up to one other Duo RG to hand "
                   "(gated on a Duo vanguard by the effect's own condition, not a step condition: a false step-0 condition cancels "
                   "the ability); reveal up to three hand cards; 3 revealed AND 1 name among them (condition 72) -> up to three "
                   "units +4000 EOT", "_close": "exact"}
OWN["G-CB03/039B"][1] = OWN["G-CB03/039W"][1] = ICHIKA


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
# tests/test_g_gaps_rough_cb03_20261129.py; report bench_ggaps/rows/g_cb03_blessing_of_divas_rough_report.md). They replace the built rows.
import g_gaps_rough_rows as _GR   # noqa: E402
for _c, _e in _GR.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if (_c, _i) != ("G-CB03/001", 4)})   # 001 #4 = hidden row 2 (below)
for _t, _b in getattr(_GR, "TWINS", {}).items():
    if _b in _GR.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GR.ROWS[_b].items() if (_b, _i) != ("G-CB03/001", 4)})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

OWN_HIDDEN = {"G-CB03/026": []}   # its row 2 is the body of #0's Super action 922 (#0 is text only until C3-g): left out
HIDDEN = {**_super_hidden(), **OWN_HIDDEN}
STATS = {}
# P1 (c2-engine 2026-11-19): 011 #1 = GB1 CONT RC, in harmony (filter 8 = 147 on this unit): +2000 per sentinel card (filter 8 =
# keyword 1, retail BT01/011#0) in your drop zone (0x60001) via action 918 (G test engine)
HAND.setdefault("G-CB03/011", {})[1] = {"from": "super:31293#1",
    "set": {"steps[0].effects[0].action": 918, "steps[0].effects[0].cond_kind": 0, "steps[0].effects[0].cond_filter": 8,
            "steps[0].effects[0].cond_filter_value": 1},
    "_note": "Super row 31293#1: CONT RC GB1, in harmony -> +2000 per sentinel card in your drop zone via action 918",
    "_close": "exact (918 CONT, G test engine)"}


# Counter Charge in the retail shape (tester-pack scan 2026-11-20, G-BT07 0.1.6 fix): the Super's CC = action 6 on target 1 with no
# select in its step, which flips nothing. Retail DZ-BT01/013 #1: select zone 0x70003 (face-down damage) number (1 << 16) | 1, then
# action 6 on 0x1b0000, alone in its step. A CC sharing a step moves to a new last step (retail DZ-BT04/041 #1 step 1) that copies
# the original step's condition; the effects left in the old step move to its front.
def _cc_fix(e, s, i, new=None, left=None, keep=None, cnd=None):
    e = dict(e)
    st = dict(e.get("set", {}))
    if new is None:      # CC alone in step s, effect slot i: add the select there
        st.update({f"steps[{s}].selects_count": 1, f"steps[{s}].selects[0].zone": "0x70003",
                   f"steps[{s}].selects[0].number": hex((1 << 16) | 1),
                   f"steps[{s}].effects[{i}].target": "0x1b0000", f"steps[{s}].effects[{i}].amount": 0})
        e["_note"] = e.get("_note", "") + f"; CC1 in the retail shape (select 0x70003 + action 6 on 0x1b, step {s})"
    else:
        st.update({"steps": new + 1, f"steps[{s}].effects_count": left, f"steps[{new}].conditions_count": 1 if cnd else 0})
        if keep:
            st.update(at(f"steps[{s}].effects[0]", **keep))
        st.update(at(f"steps[{new}].conditions[0]", **(cnd or cond(0))))   # no stale 104 left in the slot
        e["steps"] = {**e.get("steps", {}), str(new): "DZ-BT04/041#1:1"}
        e["_note"] = e.get("_note", "") + f"; CC1 moved to its own step {new} (retail DZ-BT04/041 #1 step 1)"
    e["set"] = st
    return e


_SC1 = dict(action=7, target=1, amount=1, duration=0)
# SP prints (S06 / S10) take their rows from 006 / 010: rescanned after the build
for _c in ("G-CB03/006", "G-CB03/S06"):    # hidden #3: CC1 / SC1, then up to one RG back to hand
    HIDDEN[_c][1] = _cc_fix(HIDDEN[_c][1], 0, 0, new=2, left=1, keep=_SC1)
HAND["G-CB03/010"][1] = _cc_fix(HAND["G-CB03/010"][1], 1, 0)
HAND["G-CB03/022"][1] = _cc_fix(HAND["G-CB03/022"][1], 0, 2, new=1, left=2,
                                cnd=cond(5, zone="0x20001", filters=1, filter=2, filter_value=478))
HAND["G-CB03/025"][2] = _cc_fix(HAND["G-CB03/025"][2], 0, 0)
for _c in ("G-CB03/034B", "G-CB03/034W"):  # CC1 after the SB1, and CC1 again with three revealed
    HAND[_c][0] = _cc_fix(_cc_fix(HAND[_c][0], 0, 0), 2, 0)

# ---- 2026-11-21 gfix-sets-a ------------------------------------------------------------------------------------------------
# 035 Suifa #1: the grant (88 amount 2, until end of that battle) kept; hidden row 2 = Super 31320#2 with their sub-event 47
# "at the end of the battle" -> 129 / 318 (end of the battle your vanguard / rear-guard attacked = every battle of your turn),
# their 905 marker step dropped; "an open RC in the same column" = select mode 7 (your open RCs) + place 3 (this unit's column)
_e035 = dict(HAND["G-CB03/035"][1]); _e035.pop("clear", None)
_e035["_close"] = "exact if the granted row (until end of that battle) still hears that battle's end (checker to probe)"
_e035["_note"] += "; grant of row #2 kept (2026-11-21)"
HAND["G-CB03/035"][1] = _e035
HIDDEN["G-CB03/035"] = list(HIDDEN.get("G-CB03/035") or []) + [{"from": "super:31320#2",
    "set": {"triggers[0].join": 2, "triggers[0].event": 129, "triggers[0].grade": 0, "triggers[0].filters": 0,
            "triggers[0].filter": 0, "triggers[0].filter_value": 0, "triggers[1].join": 2, "triggers[1].scope": 2,
            "triggers[1].event": 318, "steps[0].effects_count": 0, "steps[1].selects[0].place": 3},
    "_note": "Super row 31320#2: end of the battle (129 / 318): move this unit to an open RC in its column (mode 7 + place 3), "
             "stand it, +4000 EOT", "_close": "exact"}]

# 012 Ayna #2 (ACT RC, CB1 + rest this unit): "all of your units in harmony (filter 8 = 147) in this unit's column or row", each
# once: step 0 = the OTHER units in its column (0x1000b), step 1 / 2 = its row (front 0x10007 / back 0x10008, this unit
# included) chosen by this unit's position (filter 907 mask 0x1A front / 0x64 back); their three 905 counts dropped
def _ayna_fx(k, zone):
    return {f"steps[{k}].selects_count": 0, f"steps[{k}].effects_count": 1, f"steps[{k}].effects[0].target": zone,
            f"steps[{k}].effects[0].target_filters": 1, f"steps[{k}].effects[0].target_filter": 8,
            f"steps[{k}].effects[0].target_filter_value": 147, f"steps[{k}].effects[0].target_filter2": 0,
            f"steps[{k}].effects[0].target_filter2_value": 0, f"steps[{k}].effects[0].action": 1,
            f"steps[{k}].effects[0].amount": 5000, f"steps[{k}].effects[0].amount2": 0, f"steps[{k}].effects[0].duration": 1}
HAND["G-CB03/012"][2] = {"from": "super:31294#2",
    "set": {"steps": 3, **_ayna_fx(0, "0x1000b"),
            "steps[1].conditions_count": 1, **_cond(1, 0, kind=5, zone="0x210000", filters=1, filter=907, filter_value=0x1A),
            **_ayna_fx(1, "0x10007"),
            "steps[2].conditions_count": 1, **_cond(2, 0, kind=5, zone="0x210000", filters=1, filter=907, filter_value=0x64),
            **_ayna_fx(2, "0x10008"),
            "steps[3].conditions_count": 0, "steps[3].selects_count": 0, "steps[3].effects_count": 0},
    "_note": "Super row 31294#2 rebuilt: harmony units (filter 8 = 147) in this unit's column (others, 0x1000b) + its row "
             "(0x10007 / 0x10008 by filter 907 position mask) +5000 EOT",
    "_close": "exact (filter 907, G test engine)"}

# 001 Lauris #2 (ACT VC GB2, CB1 + a G card face up): "up to the number of face-up G zone cards" = select number 954 (their 905
# marker dropped); grants row 4 = Super 31282#4 with "all of your units are in harmony" = none of your units (kind 6 on 0x10001)
# without a keyword-147 row (filter 916 = 147, gfix-engine 2026-11-21)
HAND["G-CB03/001"][2] = {"from": "super:31282#2",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (954 << 16) | 1},
    "_note": "Super row 31282#2: return up to 954 (face-up G zone cards) rear-guards to hand, grant row #4 EOT",
    "_close": "exact (number 954 + filter 916, G test engine)"}
HIDDEN["G-CB03/001"] = list(HIDDEN.get("G-CB03/001") or [])[:1] + [{"from": "super:31282#4",
    "set": {"steps[0].conditions[0].zone": "0x30001", "steps[0].conditions[0].filter": 916,
            "steps[0].conditions[0].filter_value": 147},
    "_note": "Super row 31282#4: attacks a vanguard, all your units in harmony (kind 6 + filter 916 = 147): up to three units "
             "+5000, this unit +1 critical", "_close": "INEXACT: only your rear-guards are checked (zone 0x30001, gfix-engine 07:12: the vanguard has no live harmony row)"}]
for _c in ("G-CB03/001", "G-CB03/S01"):   # g-gaps h-rough-b: Lauris #4 (hidden row 2) exact: your VC + RC (0x10001)
    if len(HIDDEN.get(_c) or []) >= 2:
        HIDDEN[_c][1] = _GR.ROWS["G-CB03/001"][4]

# ---- 2026-11-21 gfix-sets-a ROUND 2 (coordinator: no card stays text only) ----------------------------------------------
def _sel(p, zone, number, chooser=0, **f):
    return at(p, **{"zone": zone, "number": number, "chooser": chooser, "filters": 0, "filter": 0, "filter_value": 0,
                    "filter2": 0, "filter2_value": 0, "grade": 0, "grade_compare": 0, "place": 0, **f})
def _fx(p, target, action, **v):
    return at(p, **{"target": target, "action": action, "amount": 0, "amount2": 0, "duration": 0, "target_number": 0,
                    "target_filters": 0, "target_filter": 0, "target_filter_value": 0, "cond_zone": 0, "cond_kind": 0,
                    "cond_count": 0, "cond_filters": 0, "cond_filter": 0, "cond_filter_value": 0, **v})
# 024B / 024W Ilya #1 (no Super row: our own duo prints): retail BT01/070#0 (placed on GC, CB1, vanguard condition) on event 283
# (placed on GC from hand, Super 14478#1's event), Duo vanguard (part 407), you may pay: reveal the top five and call them all to
# GC (action 8 + 136 on 0x1e0000, the Estelle / Elsie shape checked in fights); step 1 up to one GC card to the deck bottom (41);
# step 2 up to one more GC card with the same name as the card this ability put into the deck (exe zone low 0x86) to the bottom,
# and if one was put, draw 1 (= "if you put two cards")
_ILYA = {"from": "BT01/070#0",
    "set": {"flags": "0x10000", "triggers[0].event": 283, "triggers[0].scope": 1, "steps": 3,
            "steps[0].conditions_count": 1, **_cond(0, 0, kind=5, zone="0x20001", filters=1, filter=2, filter_value=DUO),
            "steps[0].selects_count": 0, "steps[0].effects_count": 2,
            **_fx("steps[0].effects[0]", "0x190001", 8, target_number=5), **_fx("steps[0].effects[1]", "0x1e0000", 136),
            "steps[1].selects_count": 1, **_sel("steps[1].selects[0]", "0x5f0001", "0x10001", 256),
            "steps[1].effects_count": 1, **_fx("steps[1].effects[0]", "0x1b0000", 41),
            "steps[2].selects_count": 1, **_sel("steps[2].selects[0]", "0x5f0086", "0x10001", 256),
            "steps[2].effects_count": 2, **_fx("steps[2].effects[0]", "0x1b0000", 41),
            **_fx("steps[2].effects[1]", 1, 5, amount=1, cond_zone="0x1b0000", cond_kind=5)},
    "_note": "BT01/070#0 on event 283 + Duo vanguard: deck top five to GC (8 + 136), up to two same-name GC cards to the deck "
             "bottom (second one by low 0x86 = same name as the card put into the deck), two put -> draw 1",
    "_close": "exact (deck-to-GC call as G-BT08/030 Elsie; low 0x86 exe)"}
HAND["G-CB03/024B"][1] = dict(_ILYA)
HAND["G-CB03/024W"][1] = dict(_ILYA)
# 003 Coral #1 (rough: their 905 = 'up to the number of Coral cards in your soul' has no select count): CB1 + a G card face up,
# SC1; steps 1 / 2 (1+ / 2+ Coral cards in the soul, part 134): up to one rear-guard back to hand, +5000 when one was returned
# (per-effect cond on 0x1b0000); steps 3 / 4 (2+ face-up Coral 22603 in the G zone): draw 1, then call up to two hand cards
_s003 = {"steps": 5, "steps[0].effects_count": 1}
for _k in (1, 2):
    _s003.update({f"steps[{_k}].conditions_count": 1,
                  **_cond(_k, 0, kind=7, zone="0x80001", filters=1, filter=2, filter_value=134, count=_k, count_compare=1),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 1,
                  **_sel(f"steps[{_k}].selects[0]", "0x30001", "0x10001", 256), f"steps[{_k}].effects_count": 2,
                  **_fx(f"steps[{_k}].effects[0]", "0x1b0000", 28),
                  **_fx(f"steps[{_k}].effects[1]", "0x210000", 1, amount=5000, duration=1, cond_zone="0x1b0000", cond_kind=5)})
for _k, _e in ((3, _fx("steps[3].effects[0]", 1, 5, amount=1)), (4, _fx("steps[4].effects[0]", "0x1b0000", 4))):
    _s003.update({f"steps[{_k}].conditions_count": 1,
                  **_cond(_k, 0, kind=7, zone="0x470002", filters=1, filter=1, filter_value=22603, count=2, count_compare=1),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1, **_e})
_s003.update({"steps[4].selects_count": 1, **_sel("steps[4].selects[0]", "0x40001", "0x20002", 256)})
HAND["G-CB03/003"][1] = _with_remaps({"G-CB03/003": {1: {"from": "super:31285#1", "set": _s003,
    "_note": "Super row 31285#1 (attacks, CB1 + a G card face up): SC1, up to one RG to hand +5000 per Coral soul card count "
             "1+ / 2+, 2+ face-up Coral -> draw, call up to two from hand",
    "_close": "INEXACT: returns at most two rear-guards (a third Coral card in the soul adds nothing)"}}})["G-CB03/003"][1]

# ---- 2026-11-21 gfix-sets-a ROUND 2c
# 008 Liddy #2 (VC, attacked, CB1 + SB1): the RC choice = a two-option choice (0x10004 + spec "choices"): option 0 return one of
# your rear-guards to hand (28), option 1 call up to one hand card (gfix-engine-2 14:35: the same outcomes as choosing an occupied
# / empty RC)
# card-fixer 2026-12-06 (commander; text check vgsim test_text_call_shape): "choose one of your RC. If there is a unit, return it to
# hand, and if not, call up to one hand card to THAT RC". Step 0: choose one of your RCs (mode 0x15, place 0 = open or not; its
# circle is kept for place 39) + action 174 stores the unit on it (zone 0x4A = the cards on the chosen RCs); step 1 (no unit
# there: kind 7 on 0x4A == 0): call up to one hand card with place 39 (gc1.c GC1_P7: only that open RC); step 2 (a unit was
# stored: kind 7 on 0x3F >= 1): return it to hand. The call step runs before the return, so a returned RC gets no call.
HAND["G-CB03/008"][2] = HAND["G-CB03/S08"][2] = {"from": "super:31290#2",
    "entries": {"steps[0].effects[0]": "D-BT08/023#1:steps[0].effects[0]",
                "steps[1].conditions[0]": "D-BT08/023#1:steps[1].conditions[0]",
                "steps[2].conditions[0]": "D-BT08/023#1:steps[1].conditions[0]"},
    "set": {"steps": 3, "steps[0].conditions_count": 0, "steps[0].selects_count": 1,
            **_sel("steps[0].selects[0]", "0x1", "0x10015", 0), "steps[0].effects_count": 1,
            **_fx("steps[0].effects[0]", "0x4a0000", 174),
            "steps[1].conditions_count": 1, **_cond(1, 0, kind=7, zone="0x4a0000", count=0, count_compare=5),
            "steps[1].selects_count": 1, **_sel("steps[1].selects[0]", "0x40001", "0x10002", 256, place=39),
            "steps[1].effects_count": 1, **_fx("steps[1].effects[0]", "0x1b0000", 4),
            "steps[2].conditions_count": 1, **_cond(2, 0, kind=7, zone="0x3f0000", count=1, count_compare=1),
            "steps[2].selects_count": 0, "steps[2].effects_count": 1, **_fx("steps[2].effects[0]", "0x3f0000", 28)},
    "_note": "Super row 31290#2 (their 926): choose one of your RCs (mode 0x15) + 174 stores its unit; empty -> call up to one hand "
             "card to that RC (place 39, GC1_P7); a unit -> return it to hand (28 on 0x3F)",
    "_close": "exact (G test engine piece GC1_P7, in the add-on engine by addon_gpieces.C3_FLAGS)"}

# ---- 2026-11-21 gfix-sets-a ROUND 2f: 026 Sunshine Clear #0 (gfix-engine-3 17:05: cost type 20 with a hand filter, retail
# D-LBT01/035#0): returned to hand from RC (288), PR♥ISM vanguard (Super condition); costs CB1 + a hand "Sunshine Clear" (22626)
# returned to the deck (0x10014); search a grade 1+ card with "Rosa" (479) or "Clear" (480) (filter 0x20002 = OR, then filter 18 =
# grade >= 1), call it, shuffle; step 1 you may return the called unit (0x6b0000, up to one) to hand
HAND["G-CB03/026"][0] = {"from": "super:31309#0",
    "set": {"steps": 2, "steps[0].costs_count": 2,
            **at("steps[0].costs[0]", zone=0, filters=0, filter=0, filter_value=0, cost="0x10001"),
            **at("steps[0].costs[1]", zone="0x40001", filters=1, filter=1, filter_value=22626, cost="0x10014"),
            "steps[0].selects_count": 1,
            **_sel("steps[0].selects[0]", "0x50001", "0x10002", 256, filters=3, filter="0x20002", filter_value=479,
                   filter2=2, filter2_value=480),
            "steps[0].selects[0].filter3": 18, "steps[0].selects[0].filter3_value": 1,
            "steps[0].effects_count": 2, **_fx("steps[0].effects[0]", "0x1b0000", 4), **_fx("steps[0].effects[1]", 1, 12),
            "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 1,
            **_sel("steps[1].selects[0]", "0x6b0000", "0x10001", 256), "steps[1].effects_count": 1,
            **_fx("steps[1].effects[0]", "0x1b0000", 10)},
    "_note": "Super row 31309#0 frame (their 922): CB1 + a hand Sunshine Clear to the deck, search a grade 1+ Rosa / Clear card, "
             "call, shuffle, may return it to hand",
    "_close": "INEXACT until a 'Vert' name part (502+) exists: 'Vert' cards are not found by the search"}

# ---- 2026-11-21 gfix-sets-a ROUND 2g: "Vert" is the GAME's name part 135 (the author's dz_lbt02 registry: 135 Vert / ヴェール;
# coordinator) -> Sunshine Clear searches Vert (135) OR Rosa (479) OR Clear (480); three name pairs leave no slot for the grade
# pair (a zone-low grade criterion would AND only with the first name), so the grade 1+ check is dropped
HAND["G-CB03/026"][0]["set"].update({"steps[0].selects[0].filter": "0x20002", "steps[0].selects[0].filter_value": 135,
    "steps[0].selects[0].filter2": "0x20002", "steps[0].selects[0].filter2_value": 479,
    "steps[0].selects[0].filter3": 2, "steps[0].selects[0].filter3_value": 480})
HAND["G-CB03/026"][0]["_close"] = "INEXACT: the search also offers grade 0 Vert / Rosa / Clear cards (the grade 1+ limit has no filter slot left)"

# ---- 2026-11-21 gfix-sets-a ROUND 2h (gfix-engine-3 board 19:00): the select's own grade field (+0x20 / +0x24) is a separate
# criterion ANDed with the whole pair chain on a deck zone -> grade 1, compare 1 (or greater): Sunshine Clear exact
HAND["G-CB03/026"][0]["set"].update({"steps[0].selects[0].grade": 1, "steps[0].selects[0].grade_compare": 1})
HAND["G-CB03/026"][0]["_close"] = "exact (name OR chain 135 / 479 / 480 + the select's grade field >= 1, gfix-engine-3)"
HAND["G-CB03/026"][0]["_close"] = ("INEXACT until confirmed: the select's grade >= 1 field (gfix-engine-3) is reported unread on zone 0x50001 by "
                                   "vgsim_exe_selects; grade 0 Vert / Rosa / Clear cards may be offered")

# ---- 2026-11-21 gfix-sets-a ROUND 2i (gfix-engine-4 board 23:05, vt61 / engine_g_test) -------------------------------------
# 026 Sunshine Clear #0 EXACT: build_card_query 0x1400b9740 reads [sel+4] pairs with no cap, so a 4th pair is the grade /
# grade_compare slot: filters 4, (0x20002,135) (0x20002,479) (2,480), then grade = 18 (filter type grade >=), grade_compare = 1;
# strict left fold -> (Vert | Rosa | Clear) AND grade >= 1. The grade pair stays LAST.
HAND["G-CB03/026"][0]["set"].update({"steps[0].selects[0].filters": 4, "steps[0].selects[0].grade": 18,
                                     "steps[0].selects[0].grade_compare": 1})
HAND["G-CB03/026"][0]["_close"] = "exact (4 query pairs: name OR chain 135 / 479 / 480, 4th pair = grade slot type 18 >= 1; gfix-engine-4 23:05)"
# 004 / S04 Raindear #1 ROUGH (exact PARKED by gfix-engine-4: no close-step event carries the revealed card, and only a ride puts
# an RC unit onto VC): base retail DZ-BT01/001#1 (AUTO end of battle, cost, stand + drive) -> RC, your end of battle (event 66),
# CB2, this unit is STAND (zone low 5 = card_is_stand), ride this unit as STAND (132), drive -1 until end of turn (23)
_RAIN = {"from": "DZ-BT01/001#1",
    "set": {"circle_count": 1, "circle": 2, "keyword": 0, "triggers[0].event": 66, "triggers[0].scope": 1, "triggers[0].grade": 0,
            "steps[0].conditions_count": 1, **_cond(0, 0, kind=5, zone="0x210005"),
            "steps[0].costs_count": 1, **at("steps[0].costs[0]", cost="0x20001"),
            "steps[0].effects_count": 2, **_fx("steps[0].effects[0]", "0x210000", 132),
            **_fx("steps[0].effects[1]", "0x210000", 23, amount=-1, duration=1)},
    "_note": "rough Raindear #1: end of your battle, CB2, this unit STAND -> ride it from RC as STAND (132), drive -1 EOT",
    "_close": "INEXACT (exact parked, gfix-engine-4 23:05): fires after any of your battles (the revealed Raindear is not checked) "
              "and it is a ride (ride events fire, the old vanguard goes to the soul), not a move"}
HAND["G-CB03/004"][1] = dict(_RAIN)

# card-fixer 2026-12-02 (vgsim-lead, test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as user bug 4 (Pulsar).
for _c, _i, _paths in (
        ('G-CB03/001', 1, ['steps[0].effects[0].action', 'steps[0].effects[1].action']),
        ('G-CB03/S01', 1, ['steps[0].effects[0].action', 'steps[0].effects[1].action']),
        ):
    if _c in HAND and _i in HAND[_c]:
        _e = HAND[_c][_i]
        HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}
    else:
        print(f"card-fixer action 18 -> 88: {_c} #{_i} is not hand-encoded here (make_sp / base carries it)")
