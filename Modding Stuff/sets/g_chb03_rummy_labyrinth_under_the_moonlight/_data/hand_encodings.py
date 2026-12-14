"""Hand encodings for G-CHB03 Generation Stride (Mar 2015) in mod vintage_g_chb03 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CHB03/040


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
# (G-BT01's LB4 enabler line for its 059 / 088 removed)
HIDDEN_OWN = {}
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}}

# ---- G-CHB03 hand rows (C3 builder A, 2026-11-26) ----------------------------------------------------------------------------
GHOSTIE, SILVER_THORN, NIGHTROSE, PALE_MOON = 475, 252, 166, 18       # our parts (their 550 / 669 / 166) and clan
_E = lambda s, e, **v: at(f"steps[{s}].effects[{e}]", **v)            # noqa: E731
# 001 row 2 (given by #1): [SB2] +5000 and 'cannot be chosen by card effects' (their 934): no piece -> +5000 only
HIDDEN_OWN["G-CHB03/001"] = [None, None, {"from": "super:15790#2", "set": {"steps[0].effects_count": 1}, "clear": ["steps[0].effects[1]"],
    "_note": "row 2: ACT RC [SB2] +5000 EOT", "_close": "INEXACT: 'cannot be chosen by card effects' is left out (their 934)"}]
# 002 #1: their 905 counters dropped: up to five from the drop zone to separate RC (not 'as many as your rear-guards'); one
# opponent's retire if a hollow card (filter 8 = 30) was called (not one per); no opponent rear-guards -> draw
OWN["G-CHB03/002"] = {1: {"from": "super:15793#1",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": "0x50002", "steps[1].effects_count": 1,
            "steps[2].conditions_count": 1, **at("steps[2].conditions[0]", **cond(7, zone="0x6b0000", filters=1, filter=8,
                                                                                  filter_value=30, count=1, count_compare=1))},
    "clear": ["steps[0].effects[0]", "steps[1].effects[1]"],
    "_note": "Super row 15793#1 without their 905 counters: up to five drop cards to RC; a hollow one among the called "
             "(kind 7 on 0x6b0000, filter 8 30) -> the opponent retires one; no opponent rear-guard -> draw",
    "_close": "INEXACT: up to five are called (the text: as many as your rear-guards) and the opponent retires one when any "
              "hollow card was called (the text: one per hollow card)"}}
# 004 #0: their sub-event 5 'your rear-guard is put into your soul' = test event 916; magia = filter 8 28 (marker rows below)
OWN["G-CHB03/004"] = {0: {"from": "super:15797#0",
    "set": {"triggers[0].event": 916, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, "steps[0].selects[0].filter2": 8, "steps[0].selects[0].filter2_value": 28},
    "_note": "Super row 15797#0 on test event 916 (your rear-guard into your soul): GB2 1/turn [CB1] a grade 3 magia card "
             "(filter 22 = 3, filter 8 = 28) from the soul to hand", "_close": "exact (test engine event 916)"}}
# 006 #1: from the drop zone = trigger filter 908 0x800; their 369 count 4 = your turn (1011); their 905 step dropped
OWN["G-CHB03/006"] = {1: {"from": "super:15799#1",
    "set": {"triggers[0].filter": 908, "triggers[0].filter_value": 0x800, "steps[0].effects_count": 0,
            **at("steps[0].conditions[0]", kind=1011, zone=0, count=0, count_compare=0)},
    "clear": ["steps[0].effects[0]"],
    "_note": "Super row 15799#1: your unit placed on RC from the drop zone (event 120 + filter 908 0x800), your turn, GB2 1/turn "
             "[SB1]: a grade 1 from the drop zone to an RC in this unit's column (place 3)", "_close": "exact"}}
# 007 #1: 'put it on VC as a heart' (their 979) has no piece: the found card goes into the soul
OWN["G-CHB03/007"] = {1: {"from": "super:15892#1",
    "set": {"steps[0].costs[0].filter_value": 64, "steps[2].conditions_count": 0, "steps[2].selects_count": 0,
            "steps[2].effects_count": 1, **_E(2, 0, target="0x1b0000", action=22, cond_kind=0, target_filters=0,
                                               target_filter=0, target_filter_value=0)},
    "clear": ["steps[2].conditions[0]", "steps[2].selects[0]", "steps[2].effects[1]"],
    "_note": "Super row 15892#1: [a Workeroid G-zone card face up + a hand card into soul] look at ten, a grade 3 Workeroid "
             "revealed -> into your soul (action 22), shuffle",
    "_close": "INEXACT: the 'put it on VC as a heart (the other hearts to the drop zone)' choice is left out (their 979)"}}
# 008 row 3 (given by #1): their sub-event 13 'your unit placed on RC from the soul' = event 443 + part Silver Thorn
HIDDEN_OWN["G-CHB03/008"] = [None, None, None, {"from": "super:15893#3",
    "set": {"triggers[0].event": 443, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
            "triggers[0].filter_value": SILVER_THORN, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
    "_note": "row 3: your Silver Thorn unit placed on RC from the soul (event 443 + part 252): it +3000 EOT",
    "_close": "exact (event 443 = 'your other unit': the holder is the vanguard, so every RC unit is 'other')"}]
# 009 #1: the 'if the soul-charged card has magia, +3000' step (their 808 subject 7) has no piece: step 0 only
OWN["G-CHB03/009"] = {1: {"from": "super:15894#1", "set": {"steps": 1},
    "_note": "Super row 15894#1 step 0: attacks, Harri VG (part 165): SC1, +2000 EOB",
    "_close": "INEXACT: the extra +3000 when the soul-charged card has magia is left out (their 808 subject 7)"}}
# 012 #0: their zone low 0x48 ('grade less than that unit') and 921 ('loses this ability EOT') have no piece: any normal Ghostie
# from the drop zone, once per turn
OWN["G-CHB03/012"] = {0: {"from": "super:15897#0",
    "set": {"flags": "0x10001", "steps[1].selects[0].zone": "0x60001", "steps[1].selects[0].filter_value": GHOSTIE,
            "steps[1].selects[0].grade_compare": 0, "steps[2].effects_count": 0},
    "clear": ["steps[2].effects[0]"],
    "_note": "Super row 15897#0: your rear-guard retired: a normal Ghostie unit from the drop zone may be called, once per turn",
    "_close": "INEXACT: the called Ghostie need not have a lower grade than the retired unit (their zone low 0x48); 'loses this "
              "ability' = once per turn (flag 1)"},
    1: {"from": "super:15897#1",
    "set": {"steps[0].effects_count": 1, **_E(0, 0, target="0x190001", target_filters=0, target_filter=0, target_filter_value=0,
                                             target_number=1, action=8, amount=0, amount2=0),
            "steps[1].selects[0].filter2_value": GHOSTIE},
    "clear": ["steps[0].effects[1]"],
    "_note": "Super row 15897#1: [SB2 Ghost] placed on VC: reveal the top card; a grade 1 Ghostie among it to hand, the rest to "
             "the drop zone", "_close": "INEXACT: reveals one card, not 'until a grade 1 card is revealed' (their 938)"}}
# 013 #1: 'retired due to the effect of the hollow ability' = event 412 (this hollowed unit retired, as G-BT06/019); #2: +2000
# per hollowed unit (their 912) -> +2000 once if any of your rear-guards is hollowed (entry condition 321 on your RCs)
OWN["G-CHB03/013"] = {1: {"from": "super:15898#1",
    "set": {"triggers[0].event": 412, **at("steps[0].conditions[1]", kind=0, zone=0, count=0, count_compare=0)},
    "_note": "Super row 15898#1 on event 412: GB1 Nightrose VG, this card to the deck bottom -> CC1",
    "_close": "INEXACT (shortcut, as G-BT06/019): a hollowed unit retired by any other effect counts too"},
    2: {"from": "super:15898#2",
    "set": _E(0, 0, action=1, amount=2000, amount2=0, cond_zone="0x30001", cond_kind=321, cond_filters=0, cond_filter=0,
              cond_filter_value=0, duration=2),
    "_note": "Super row 15898#2: attacks, Nightrose VG: +2000 EOB if a rear-guard of yours is hollowed (entry condition 321)",
    "_close": "INEXACT: +2000 once, not +2000 for each hollowed unit"}}
# 014 #3: 'this hollowed unit is retired' = event 412; their 802 count 18 cleared; own id
OWN["G-CHB03/014"] = {3: {"from": "super:15899#3",
    "set": {"triggers[0].event": 412, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, **at("steps[0].conditions[0]", kind=0, zone=0, count=0, count_compare=0),
            "steps[0].costs[2].filter_value": 24414},
    "_note": "Super row 15899#3 on event 412 (this hollowed unit retired): GB2 Nightrose VG [SB1 + discard + another Seawall "
             "Banshee from drop to the deck bottom]: return this card to hand", "_close": "exact (event 412)"}}
# 020 #0 (0.1.5): the importer mapped their 802 'placed due to the effect of your Workeroid' to gc1.c 1074 ('this card's previous
# position was an RC'): never true after a placement from the soul (vgsim 19 / 19 cancelled). Condition 0 cleared: event 140
# (placed on RC from your soul) alone, the Workeroid source unchecked
OWN["G-CHB03/020"] = {0: {"from": "super:15905#0", "set": {"steps[0].conditions_count": 0}, "clear": ["steps[0].conditions[0]"],
    "_note": "Super row 15905#0: GB1, placed on RC from your soul (event 140): +3000 and the end-of-turn CC1 row EOT",
    "_close": "INEXACT: any placement from the soul counts, not only one by your Workeroid's effect"}}
# 029 #1 / 060 #2 (0.1.6): 'retired from RC due to the effect of the hollow ability' (their event 144 + 802 count 2): the importer's
# 1074 = any retire from RC. As 013 #1: event 412 (this hollowed unit retired), their 802 slot neutral (kind 0)
_NEU = lambda slot: at(slot, kind=0, zone=0, count=0, count_compare=0)   # noqa: E731
OWN.setdefault("G-CHB03/029", {})[1] = {"from": "super:15914#1",
    "set": {"triggers[0].event": 412, **_NEU("steps[0].conditions[0]")},
    "_note": "Super row 15914#1: GB1 [SB1 & this card to the deck bottom] this hollowed unit retired (412), Nightrose VG: ...",
    "_close": "INEXACT (shortcut, as 013 #1): a hollowed unit retired by any other effect counts too"}
OWN.setdefault("G-CHB03/060", {})[2] = {"from": "super:15944#2",
    "set": {"keyword": 15, "triggers[0].event": 412, **_NEU("steps[0].conditions[0]"), **_NEU("steps[0].conditions[1]")},
    "_note": "Super row 15944#2: GB1, this hollowed unit retired (412): may bind this card face up; if so draw",
    "_close": "INEXACT (shortcut, as 013 #1): a hollowed unit retired by any other effect counts too"}
# 017 #1 / 023 #1 / 031 #0: '+N for each card put into ...' (their 912 per count) -> +N once when the step before did something
OWN["G-CHB03/017"] = {1: {"from": "super:15902#1",
    "set": {**_E(1, 0, action=1, amount=5000, amount2=0, cond_zone=0, cond_grade=0, cond_kind=0, duration=2),
            "steps[1].conditions_count": 1,
            # 1080 (gc1.c: cards this ability put into the drop >= 1); 45 = 'this ability CALLED a card', never true here
            **at("steps[1].conditions[0]", **cond(1080, count=1, count_compare=1))},
    "_note": "Super row 15902#1: attacks a vanguard, may put the soul into the drop zone; if any went (1080): +5000 EOB",
    "_close": "INEXACT: +5000 once, not +5000 for each card put into the drop zone"}}
OWN["G-CHB03/023"] = {1: {"from": "super:15908#1",
    "set": {"steps": 4, **_E(3, 0, action=1, amount=5000, amount2=0, cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0,
                             cond_grade=0, cond_kind=0, duration=1)},
    "_note": "Super row 15908#1 steps 0-3: placed on VC, up to four from the deck top to the drop zone, +5000 EOT",
    "_close": "INEXACT: +5000 once (not per normal unit put), and the 'two or more trigger units -> call one from the drop "
              "zone' step is left out"}}
OWN["G-CHB03/031"] = {0: {"from": "super:15916#0",
    "set": {**_E(2, 1, action=1, amount=2000, amount2=0, cond_zone=0, cond_grade=0, cond_kind=0, duration=1),
            "steps[1].selects[0].filter_value": SILVER_THORN},
    "_note": "Super row 15916#0: placed on VC / RC: reveal three, Silver Thorn cards into the soul, the rest to the bottom, +2000",
    "_close": "INEXACT: +2000 once, not +2000 for each card put into the soul"}}
# 030 #3 / 046 #2 / 049 #1 / 053 #1: 'call this card to an open RC as hollowed' = call, retail Hollow's action 379 on the called
# card (0x1f0000), its end-of-turn retire row scheduled (65 on this card), as DZ-SS03/002#0
OWN["G-CHB03/030"] = {3: {"from": "super:15915#3",
    "set": {**_E(0, 0, target="0x1b0000", action=4, amount=0, amount2=0), **_E(0, 1, target="0x1f0000", action=379, duration=1),
            "steps[0].effects_count": 3, **_E(0, 2, index=2, target="0x230000", action=65, amount=4)},
    "_note": "Super row 15915#3: drop zone GB1 [SB1 + REST a grade 1+ rear-guard]: call this card, hollowed (379), row #4 "
             "(retire at end of turn) scheduled", "_close": "exact (retail Hollow pieces, DZ-SS03/002)"}}
OWN["G-CHB03/046"] = {2: {"from": "super:15930#2",
    "set": {"triggers[0].event": 1950, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, "steps[0].effects_count": 0,
            **_E(1, 0, target="0x1b0000", action=4), "steps[1].effects_count": 3,
            **_E(1, 1, index=1, target="0x1f0000", action=379, duration=1), **_E(1, 2, index=2, target="0x230000", action=65, amount=3)},
    "clear": ["steps[0].effects[0]"],
    "_note": "Super row 15930#2 on test event 1950 (this card put into the drop zone from the deck): [CB1] call this card, "
             "hollowed (379), row #3 scheduled", "_close": "exact (test engine event 1950, retail Hollow pieces)"}}
for _n, _k in (("049", "15933#1"), ("053", "15937#1")):
    OWN[f"G-CHB03/{_n}"] = {1: {"from": f"super:{_k}",
        "set": {"steps[0].effects_count": 0, **_E(1, 0, target="0x1b0000", action=4), "steps[1].effects_count": 3,
                **_E(1, 1, index=1, target="0x1f0000", action=379, duration=1),
                **_E(1, 2, index=2, target="0x1f0000", action=1, amount=4000, duration=1),
                "steps": 3, "steps[2].effects_count": 1, **_E(2, 0, target="0x230000", action=65, amount=2)},
        "clear": ["steps[0].effects[0]"],
        "_note": f"Super row {_k}: drop zone GB1 [CB1 + REST a grade 1 / 0 rear-guard]: call this card, hollowed (379), +4000 "
                 "EOT, row #2 (retire at end of turn) scheduled", "_close": "exact (retail Hollow pieces)"}}
# 035 #0 / 037 #0: their 905 step dropped (place 3 = same column); granted rows 3 'cannot be put into soul by card effects'
# (their 935): no piece -> text rows
for _n, _k in (("035", "15920"), ("037", "15922")):
    OWN[f"G-CHB03/{_n}"] = {0: {"from": f"super:{_k}#0", "set": {"steps[0].effects_count": 0}, "clear": ["steps[0].effects[0]"],
        "_note": f"Super row {_k}#0 without their 905 step: Magia, placed on RC from the soul [CB1]: a soul card to an RC in "
                 "this unit's column (place 3), back into the soul at end of turn", "_close": "exact"}}
    HIDDEN_OWN[f"G-CHB03/{_n}"] = [None, None, None, {**TEXT_ROW, "_note": "row 3: cannot be put into the soul by card effects",
        "_close": "INEXACT: no row for 'cannot be put into your soul by card effects' (their 935; gc1.c 961 covers the deck only)"}]
# 036 #1: event 443 + part Silver Thorn (their sub-event marker sat in the 2nd pair)
OWN["G-CHB03/036"] = {1: {"from": "super:15921#1",
    "set": {"triggers[0].event": 443, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
            "triggers[0].filter_value": SILVER_THORN, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
    "_note": "Super row 15921#1 (soul): your Silver Thorn unit placed on RC from the soul (event 443 + part 252), Luquier VG [CB1]: "
             "call this card", "_close": "exact"}}
# 040 #1: the second look (their 808 subject 22 'a Nightmare Doll was put into the soul') has no piece: steps 0-2 only
OWN["G-CHB03/040"] = {1: {"from": "super:15925#1", "set": {"steps": 3},
    "_note": "Super row 15925#1 steps 0-2: [CB1 & this into soul] look at three, one into the soul, two to the bottom",
    "_close": "INEXACT: the second look (when a Nightmare Doll went into the soul) is left out (their 808 subject 22)"}}
# 045 (not in the Super pool): ACT RC [this unit into soul], Pale Moon VG: up to one damage card face up
OWN["G-CHB03/045"] = {0: {"from": "BT09/092#0",
    "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": TURN_FACE_UP, "steps[0].effects[0]": FACE_UP},
    "set": {"steps[0].conditions[0].filter_value": PALE_MOON, "steps[0].effects[0].target": "0x1b0000"},
    "_note": "BT09/092#0 frame (ACT RC [this into soul]) + Pale Moon VG (BT04/010#0 cond) + up to one face-down damage card face up "
             "(BT02/048#0)", "_close": "exact"}}
# 048 #1 / 054 #1: 'the card(s) put into the drop zone' (their 0x29020014) has no piece: checked as Ghostie cards in the drop zone
for _n, _k, _slots in (("048", "15932#1", ("steps[1].conditions[0]",)), ("054", "15938#1", ("steps[1].conditions[0]", "steps[2].conditions[0]"))):
    _s = {}
    for _sl in _slots:
        _s.update({f"{_sl}.filters": 1, f"{_sl}.filter2": 0, f"{_sl}.filter2_value": 0, f"{_sl}.filter_value": GHOSTIE})
    OWN[f"G-CHB03/{_n}"] = {1: {"from": f"super:{_k}", "set": _s,
        "_note": f"Super row {_k}: top card(s) to the drop zone; Ghostie cards in the drop zone (part 475) gate the rest",
        "_close": "INEXACT: checks Ghostie cards anywhere in the drop zone, not only the card(s) this ability put there"}}
# ---- 0.1.1 fixes (C3 builder A, 2026-11-26) ---------------------------------------------------------------------------------
# A delayed row held by a card that moved in the same resolution, or by a G unit, is lost in game (vgsim hunt: "lost in game");
# as time_leap.py's grant: the called unit gets its own end-of-turn row (kind 0, event 70 on RC, acting on 'this unit') by action 88
GRANT_EOT = {"kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1, "circle": 2,
             "steps[0].effects[0].target": "0x210000"}
# 001 #1 (G unit): the importer cleared the ACT grant (their 363 of row 2: row 2 was flagged) and its row 3 (back into the soul at
# end of turn) never came in. #1 = call from soul, +10000 / +1 critical, row 2 (ACT) and row 3 (end of turn: into soul) given to
# the called unit
OWN["G-CHB03/001"] = {1: {"from": "super:15790#1",
    "set": {**_E(1, 0, target="0x6b0000", action=363, amount=2, duration=1), **_E(1, 2, target="0x6b0000", action=88, amount=3, duration=1)},
    "_note": "Super row 15790#1: Magia ACT GB3 1/turn [CB2 + a drop and a soul card to the deck]: a soul card to RC, +10000 / +1 "
             "critical, rows #2 (ACT, 363) and #3 (end of turn: into the soul, 88) given to it, shuffle",
    "_close": "exact (the end-of-turn row is the called unit's own: a row held by the G unit would be lost when it returns)"}}
HIDDEN_OWN["G-CHB03/001"].insert(3, {"from": "super:15790#3", "set": dict(GRANT_EOT),
    "_note": "row 3 (given to the called unit): at the end of the turn, put this unit into your soul (action 22)",
    "_close": "exact"})
# 007 #1: step 3's heart branch (their 979) too
OWN["G-CHB03/007"][1]["set"].update({"steps[3].effects_count": 1})
OWN["G-CHB03/007"][1]["clear"].append("steps[3].effects[1]")
# 008 #0 (Luquier calls itself from the soul): 'may +3000, then into the soul at end of turn' given to the called unit (new row 4)
OWN["G-CHB03/008"] = {0: {"from": "super:15893#0",
    "set": {"steps[0].costs[0].filter_value": SILVER_THORN, **_E(1, 1, target="0x6b0000", action=88, amount=4, duration=1)},
    "_note": "Super row 15893#0 (soul, LB4, beginning of your main phase) [SB1 another Silver Thorn]: call this card; may +3000 "
             "EOT and get row #4 (end of turn: into the soul)", "_close": "exact"}}
HIDDEN_OWN["G-CHB03/008"].append({"from": "super:15893#2", "set": dict(GRANT_EOT),
    "_note": "row 4 (given to the called unit): at the end of the turn, put this unit into your soul", "_close": "exact"})
# 030 / 046 / 049 / 053 'call this card as hollowed': its end-of-turn retire is given to the called card (new row) instead of the
# 65 on the card (which moved in the same resolution)
for _n, _i, _st, _ef, _key, _row in (("030", 3, 0, 2, "15915#4", 5), ("046", 2, 1, 2, "15930#3", 4),
                                     ("049", 1, 1, 2, "15933#2", 3), ("053", 1, 1, 2, "15937#2", 3)):
    _e = OWN[f"G-CHB03/{_n}"][_i]
    _e["set"].update(_E(_st, _ef, target="0x1f0000", action=88, amount=_row, duration=1))
    if _n in ("049", "053"):          # +4000 moves to step 2 (0x6b0000 = the unit this ability called; the ACT gets flag 1 so
        _e["set"].update({"flags": 1, **_E(2, 0, target="0x6b0000", action=1, amount=4000, duration=1)})   # check_refs' rule holds)
    _e["_note"] += f"; the end-of-turn retire = row #{_row}, given to the called card"
    _markers = [r for r in HIDDEN_OWN.get(f"G-CHB03/{_n}", []) if isinstance(r, dict) and r.get("_marker")]
    HIDDEN_OWN[f"G-CHB03/{_n}"] = [None] * _row + [{"from": f"super:{_key}", "set": dict(GRANT_EOT),
        "_note": f"row {_row} (given to the called card): at the end of the turn, retire this unit", "_close": "exact"}] + _markers
# 044 #0 (check_refs 0.1.1): the called soul card gets +4000 through 0x1f0000 right after the call (0x6b0000 in a repeatable ACT
# would power every unit it called this turn) and its own end-of-turn 'into the soul' row #2 (65 on this card: it moved)
OWN["G-CHB03/044"] = {0: {"from": "super:15929#0",
    "set": {**_E(0, 1, target="0x1f0000", action=1, amount=4000, duration=1), **_E(0, 2, target="0x1f0000", action=88, amount=2, duration=1)},
    "_note": "Super row 15929#0: Magia ACT RC GB1 [REST this]: a grade 1+ soul card to this unit's RC (place 8), +4000 EOT, row #2 "
             "(end of turn: into the soul) given to it", "_close": "exact"}}
HIDDEN_OWN["G-CHB03/044"] = [None, None, {"from": "super:15929#1", "set": dict(GRANT_EOT),
    "_note": "row 2 (given to the called unit): at the end of the turn, put this unit into your soul", "_close": "exact"}]
# Keyword markers (as G-BT06): 'with the magia / hollow ability' (filter 8 = 28 / 30) reads the header keyword
for _kw, _name in ((28, "Magia"), (30, "Hollow")):
    for _p in sorted((Path(__file__).resolve().parent.parent / "cards").glob("*/G-CHB03_[0-9]*.json")):
        _s = json.loads(_p.read_text(encoding="utf-8"))
        if any(a.get("text", "").lstrip().startswith(f"{_name}-") or a.get("text", "").startswith("{AUTO}:Hollow")
               or a.get("text", "").startswith("{AUTO} Hollow") for a in _s["abilities"] if _name == "Hollow" or True) and (
               _name == "Magia" and any(a.get("text", "").lstrip().startswith("Magia-") for a in _s["abilities"])
               or _name == "Hollow" and any("Hollow" in a.get("text", "")[:20] for a in _s["abilities"])):
            HIDDEN_OWN.setdefault(_s["code"], []).append({"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
                "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)", "_marker": True})

# g-gaps 2026-11-30 (helper h-rough-a, lead g-gaps-4): ROUGH rows made exact / closer, proven by forced tests (vgsim
# tests/test_g_gaps_rough_chb03_20261129.py; report bench_ggaps/rows/g_chb03_rummy_labyrinth_under_the_moonlight_rough_report.md). They replace the built rows. 002#1 kept as built (the new row is no closer). 031#0 fixes the built row's 41 on 0x1E taking soul cards too.
import g_gaps_rough_rows as _GR   # noqa: E402
_GR_SKIP = {"G-CHB03/002#1"}
for _c, _e in _GR.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GR_SKIP})
for _t, _b in getattr(_GR, "TWINS", {}).items():
    if _b in _GR.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GR.ROWS[_b].items() if f"{_b}#{_i}" not in _GR_SKIP})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()


def _merge_hidden(hidden):
    """HIDDEN_OWN into the Super hidden rows. Lists are indexed by ROW number (None = keep the Super row there); HIDDEN lists start
    after the printed abilities, so row r goes to index r - printed (a gap gets a text row); "_marker" rows go after everything."""
    printed = {}
    for sp in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        s_ = json.loads(sp.read_text(encoding="utf-8"))
        printed[s_["code"]] = sum(1 for a in s_["abilities"] if not a.get("_hidden"))
    for c, rows in HIDDEN_OWN.items():
        base = list(hidden.get(c, []))
        markers = [{k: v for k, v in x.items() if k != "_marker"} for x in rows if isinstance(x, dict) and x.get("_marker")]
        for r, row in enumerate(x for x in rows if not (isinstance(x, dict) and x.get("_marker"))):
            if row is None:
                continue
            j = r - printed[c]
            assert j >= 0, (c, r)
            while len(base) <= j:
                base.append(dict(TEXT_ROW, _note="placeholder row"))
            base[j] = row
        hidden[c] = base + markers


def _source_rows():
    """reprints of cards we already build (reprints.py): the source card's printed rows and hidden rows, as they are there"""
    import reprints as rp
    drop = ("text", "text_jp", "_hand", "_hidden")
    for num, (folder_, src_code) in rp.SOURCE.items():
        code_, src = f"{rp.SET}/{num}", rp.source_spec(num)
        printed_ = [a for a in src["abilities"] if not a.get("_hidden") and a.get("text")]
        rest = [a for a in src["abilities"] if a not in printed_]
        HAND[code_] = {}
        for i, a in enumerate(printed_):
            e = {k: v for k, v in a.items() if k not in drop}
            if not e.get("_placeholder"):
                e.pop("_todo", None)
            e["_source"] = f"{src_code} #{i} ({folder_})"
            HAND[code_][i] = e
        if rest:
            HIDDEN[code_] = [{**{k: v for k, v in a.items() if k not in drop}, "_source": f"{src_code} hidden ({folder_})"} for a in rest]
        else:
            HIDDEN.pop(code_, None)


_merge_hidden(HIDDEN)
_source_rows()
# Counter Charge in the retail shape (0.1.6, commander via builder B's scan; as G-BT07 0.1.6): the Super's CC = action 6 on target 1
# with no select flips nothing. Retail (DZ-BT01/013 #1, all 226 CC rows): select 0x70003 (face-down damage) number (N << 16) | 1,
# action 6 on 0x1b0000, ALONE in its step. 025 row 1 had CC + SC1 in one step: SC1 stays in slot 0, the CC moves to a new step 1
# (retail DZ-BT04/041 #1 step 1, condition slot neutral)
_CC_ALONE = {"15898#1": (1, 0), "15905#1": (0, 0), "15924#1": (0, 0)}      # super key -> (step, effect slot)
_CC_SPLIT = {"15910#1": (0, 1, dict(action=7, target=1, amount=1, duration=0))}   # key -> (step, new step, effect kept in slot 0)
_cc_done = set()
for _e in [e for encs in HAND.values() for e in encs.values()] + [e for rows in HIDDEN.values() for e in rows]:
    _k = str(_e.get("from", ""))[6:]
    if _k in _CC_ALONE:
        _s, _i = _CC_ALONE[_k]
        _e["set"] = {**(_e.get("set") or {}), f"steps[{_s}].selects_count": 1, f"steps[{_s}].selects[0].zone": "0x70003",
                     f"steps[{_s}].selects[0].number": "0x10001", f"steps[{_s}].effects[{_i}].target": "0x1b0000",
                     f"steps[{_s}].effects[{_i}].amount": 0}
        _e["_note"] = _e.get("_note", "") + f"; CC1 in the retail shape (select 0x70003 + action 6 on 0x1b, step {_s})"
    elif _k in _CC_SPLIT:
        _s, _n, _keep = _CC_SPLIT[_k]
        _set = {**(_e.get("set") or {}), "steps": _n + 1, f"steps[{_s}].effects_count": 1, f"steps[{_n}].conditions_count": 0}
        _set.update(at(f"steps[{_s}].effects[0]", **_keep))
        _set.update(at(f"steps[{_n}].conditions[0]", kind=0))
        _e["steps"] = {**(_e.get("steps") or {}), str(_n): "DZ-BT04/041#1:1"}
        _e["set"] = _set
        _e["_note"] = _e.get("_note", "") + f"; CC1 moved to its own step {_n} (retail DZ-BT04/041 #1 step 1)"
    else:
        continue
    _cc_done.add(_k)
assert _cc_done == set(_CC_ALONE) | set(_CC_SPLIT), (set(_CC_ALONE) | set(_CC_SPLIT)) - _cc_done
STATS = {}
