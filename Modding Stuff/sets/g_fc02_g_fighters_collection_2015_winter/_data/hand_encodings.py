"""Hand encodings for G-FC02 Generation Stride (Mar 2015) in mod vintage_g_fc02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-FC02/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


BRENDA_SLOT = 7    # approxfix turn slot for G-FC02/041 Brenda (909 + condition 1091)
OWN = {
    # 009 MiMi #1 (round 2, gfix-sets-b-2): Super row 25933#1 (placed on VC, Witch heart, you may discard a Witch): the opponent
    # may discard two (select their hand up to two, chooser 257, action 27); "if he does not discard two" = gfix-engine-2's
    # condition 1086 (this ability's Discard results, BOTH players; the cost's Witch discard is one of them, pay 0x140321950)
    # < 3 -> one damage to the opponent's vanguard (26). Their 905 count and 964 trigger-nullify dropped (no piece yet)
    "G-FC02/009": {1: {"from": "super:25933#1", "clear": ["steps[0].effects[0]"],
                       "set": {"steps[0].effects_count": 0, "steps[2].effects_count": 2,
                               "steps[1].selects[0].zone": "0x40018",   # the chooser's (opponent's) hand, retail BT01/035#1; their 0x40001 = OUR hand
                               **at("steps[2].conditions[1]", kind=1086, zone=0, filters=0, filter=0, filter_value=0, count=3,
                                    count_compare=4),
                               # gfix-engine-2: bt17.c action 907 = the opponent's NEXT trigger check this turn has no effect,
                               # right before the damage (26) = exactly "during that damage check"
                               **at("steps[2].effects[0]", target=1, action=907, amount=0, amount2=0, duration=0),
                               **at("steps[2].effects[1]", target="0x1b0000", action=26, amount=1, amount2=0, duration=0)},
                       "_note": "Super row 25933#1: opponent may discard two; fewer than two (1086 Discard results < 3, the cost's "
                                "discard included) -> 1 damage to their vanguard; their 905 / 964 dropped",
                       "_close": "exact (G test engine 1086 + bt17.c 907; the cost discard counting in 1086 is INFERRED from vgsim)"}},
    # 041 Brenda (round 2, gfix-sets-b-2; gc1.c condition 1091, G test engine): #1 "placed on RC from soul: all of this unit's ACTs
    # are lost until end of turn" = action 909 marks approxfix turn slot 7 on this unit (0x210000); her only ACT #0 gets condition
    # 1091 slot 7 (the slot was NOT marked by THIS card this turn). Slot 7: no other spec uses it (0/1/3/4/5 taken, 3 = multi
    # battle; 16+ = Buddyfight name slots; inside the old 0-7 range)
    "G-FC02/041": {0: {"from": "super:25965#0",
                       "set": {"steps[0].conditions_count": 1,
                               **at("steps[0].conditions[0]", kind=1091, zone=0, filters=0, filter=0, filter_value=0, count=BRENDA_SLOT,
                                    count_compare=0)},
                       "_note": "Super row 25965#0 (ACT RC: this unit to soul, a Workeroid from soul called + the granted AUTO) + "
                                "condition 1091 slot 7: not usable after #1 marked this card this turn",
                       "_close": "exact (G test engine condition 1091)"},
                   1: {"from": "super:25965#1",
                       "set": {**at("steps[0].effects[0]", target="0x210000", action=909, amount=BRENDA_SLOT, amount2=0, duration=0)},
                       "_note": "Super row 25965#1 (event 140: placed on RC from soul): their 921 -> action 909 marks turn slot 7 "
                                "on this unit (approxfix.c); #0 checks it with condition 1091",
                       "_close": "exact (G test engine: 909 + 1091)"}},
    # 012 #1 (gfix-checker-2: their 733 left as an ENTRY condition = Super-only): "if you have two or more heart cards" = entry
    # condition kind 7 on the heart zone 0x360006 (cards on your VC other than this unit) >= 2
    "G-FC02/012": {1: {"from": "super:25936#1",
                       "set": {**at("steps[0].effects[1]", cond_zone="0x360006", cond_kind="0x10007", cond_count=2, cond_filters=0,
                                    cond_filter=0, cond_filter_value=0)},
                       "_note": "Super row 25936#1; the crit +1 entry condition (their 733) -> kind 7 on 0x360006 >= 2 heart cards",
                       "_close": "exact"}},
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


# ---- 2026-11-17: the flagged Super rows ---------------------------------------------------------------------------------
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

_tl_main, _tl_delayed = time_leap("25966#0", 2)     # 042 Reform-calling Gear Eagle: choose up to one other rear-guard (0x30006)
OWN.update({
    "G-FC02/042": {0: _tl_main},
    # 036 Dragotwist: "an opponent's rear-guard with power <= this unit's" = select this unit first (select 0), then gbt01.c
    # filter 903 (current power <= the first card chosen in select 0, installed engine 10.6.152) on the opponent's rear-guard
    "G-FC02/036": {0: {"from": "super:25960#0",
                       "set": {"steps[0].effects_count": 0, "steps[0].selects_count": 1,
                               **at("steps[0].selects[0]", zone="0x210000", number="0x10001", chooser=256),
                               "steps[1].selects[0].filter": 903, "steps[1].selects[0].filter_value": 0},
                       "_note": "Super row 25960#0: their 443 (note this unit's power) -> select 0 = this unit; filter 27 -> 903",
                       "_close": "exact"}},
    # 014 Hellrex Maxima: "if you bound a card" = kind 5 on zone 0x4B0001 (target_collect: the cards this ability bound)
    "G-FC02/014": {1: {"from": "super:25938#1",
                       "set": {"steps[1].conditions[0].zone": "0x4b0001", "steps[1].conditions[0].filters": 0,
                               "steps[1].conditions[0].filter": 0, "steps[1].conditions[0].filter_value": 0},
                       "_note": "Super row 25938#1: their 0x29000000 (a card this ability bound) -> zone high 0x4B",
                       "_close": "exact"}},
    # 017 Good End Dragger: "search up to two grade 3, call one to an open RC, ride the rest as REST" = two one-card searches
    # (call, then ride as REST): the same cards can end up in the same places
    # 2026-11-21 gfix-sets-b: ONE search of up to two grade 3 (remembered, 174), choose one of them to call (zone 0x3F mode 2),
    # ride the other (0x3F + filter 913 value 0: step 2's select is list 0, gfix-checker-2) as REST (167), shuffle
    "G-FC02/017": {1: {"from": "super:25941#1",
                       "set": {"steps[1].effects_count": 1, **at("steps[1].effects[0]", target="0x1b0000", action=174, amount=0),
                               **at("steps[2].selects[0]", zone="0x3f0000", filters=0, filter=0, filter_value=0, place=1,
                                    number="0x10002", chooser=0),
                               **at("steps[3].selects[0]", zone="0x3f0000", filters=1, filter=913, filter_value=0,
                                    number="0x1000c", chooser=0)},
                       "_note": "Super row 25941#1: up to two grade 3 deck cards remembered (174), one of them called (0x3F, mode 2), "
                                "the other ridden as REST (0x3F + filter 913 value 0, 167), shuffle",
                       "_close": "ok (inferred: ride 167 from the remembered deck card; filter 913 list 0 = the call step's select, gfix-checker-2)"}},
    # 007 Chronoscommand Revolution: their step 1 / 2 ("keep up to two of yours"): their 0x29800001 = gc1.c filter 913 value 0
    # (gfix-checker-2: each step's own select writes chosen LIST 0, so step 1's choice is list 0, not 1) in step 2 (a later step than the choice, as G-FC03/014); 2026-11-21 gfix-sets-b
    "G-FC02/007": {1: {"from": "super:25931#1",
                       "set": {"steps[2].selects[0].filter": 913, "steps[2].selects[0].filter_value": 0},
                       "_note": "Super row 25931#1: the opponent's rear-guards to the deck bottom; with 'Chronoscommand Dragon' "
                                "face up you choose up to two RGs and the others (filter 913 value 0) go to the deck bottom, "
                                "else all of yours",
                       "_close": "exact (filter 913, G test engine)"}},
    # 006 / 024: the paragraphs again from their Super rows (the importer cleared their grant of the flagged hidden row)
    "G-FC02/006": {1: {"from": "super:25930#1", "_note": "Super row 25930#1 with its grant of hidden row #2", "_close": "exact"}},
    "G-FC02/024": {1: {"from": "super:25948#1", "_note": "Super row 25948#1 with its grant of hidden row #2", "_close": "exact"}},
    # 028 Dehtail (E21, 2026-11-18): their place 44 "that RC" = the RC of the opponent's rear-guard chosen in step 0 = the
    # engine's place 20 (place_hook v2, installed: the RC of the first card action 174 put in slot 0 = the game's place 8 for
    # that unit) + action 174 amount 0 on the chosen card in step 0 (as DZ-BT10/024 Kandalanu)
    "G-FC02/028": {0: {"from": "super:25952#0",
                       "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": 410,
                               "steps[0].conditions[0].kind": 7, "steps[0].effects_count": 2,
                               **at("steps[0].effects[1]", action=174, amount=0, target="0x1b0000"),
                               "steps[1].selects[0].place": 20},
                       "_note": "Super row 25952#0: remember the chosen opponent's rear-guard (action 174 slot 0), call the "
                                "grade 0 revealed card to its RC (place 20) instead of their place 44",
                       "_close": "exact (place 20 + action 174)"}},
})
HIDDEN_OWN = {
    "G-FC02/042": [_tl_delayed],
    # 006 #2: "drive check reveals a grade 3: retire up to one of the opponent's guardians, its 'cannot be hit' nullified" =
    # action 440 (Daikaiser: the targets' 'cannot be hit' effects nullified) + retire (15); their 464 / 465 dropped
    "G-FC02/006": [{"from": "super:25930#2",
                    "set": {"steps[0].effects_count": 2, **at("steps[0].effects[0]", target="0x1b0000", action=440, amount=0),
                            **at("steps[0].effects[1]", target="0x1b0000", action=15, amount=0)},
                    "clear": ["steps[0].effects[2]"],
                    "_note": "Super row 25930#2: their 465 / 464 -> 440 (cannot-be-hit nullified) + retire",
                    "_close": "exact"}],
    # 024 #2: "look at five, up to one card with the same name as a card on your VC or RC, call, shuffle" = zone low 0xE2
    # (approxfix.c, installed 10.6.143: the same name as one of your units) on the looked cards; their 905 dropped
    "G-FC02/024": [{"from": "super:25948#2",
                    "set": {"steps[0].effects_count": 1, "steps[1].selects[0].zone": "0x1a00e2"},
                    "clear": ["steps[0].effects[1]"],
                    "_note": "Super row 25948#2 with the look select on zone low 0xE2 (same name as one of your units)",
                    "_close": "exact"}],
}

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _c, _rows in HIDDEN_OWN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + [_with_remaps({"x": {0: r}})["x"][0] for r in _rows]
# ---- 2026-11-21 gfix-sets-b: 002 Holy Flame #1, their 909 (REPEAT row 2 per face-up Holy Flame) unrolled -------------------
# step 0 = their cost + heart condition (909 dropped); steps 1-2 / 3-4 = row 2 (look at three; up to one called +2000, the
# rest to the drop) gated by "k or more face-up Holy Flame in your G zone" (kind 7 on 0x470002 + filter 1 id 22152)
def _hf_gate(step, k, looked=False):
    g = at(f"steps[{step}].conditions[0]", kind=7, zone="0x470002", filters=1, filter=1, filter_value=22152, count=k,
           count_compare=1)
    if looked:      # AND the looked cards exist (D-BT10/024#0 shape)
        g.update({f"steps[{step}].conditions_count": 2,
                  **at(f"steps[{step}].conditions[1]", kind=7, zone="0x1a0000", filters=0, filter=0, filter_value=0, count=1,
                       count_compare=1)})
    else:
        g[f"steps[{step}].conditions_count"] = 1
    return g


HAND["G-FC02/002"][1] = _with_remaps({"x": {1: {
    "from": "super:25926#1",
    "steps": {"1": "super:25926#2:0", "2": "super:25926#2:1", "3": "super:25926#2:0", "4": "super:25926#2:1"},
    "set": {"steps": 5, "steps[0].effects_count": 0, **_hf_gate(1, 1), **_hf_gate(2, 1, True), **_hf_gate(3, 2),
            **_hf_gate(4, 2, True), "steps[2].effects[1].target": "0x1f0000", "steps[4].effects[1].target": "0x1f0000"},
    "_note": "Super row 25926#1 + row 2 twice (their 909 repeat unrolled): look at three, up to one called, the called unit "
             "(0x1F0000) +2000 EOT, the rest to the drop; once per face-up Holy Flame (kind 7 gates, 1+ / 2+)",
    "_close": "INEXACT: at most two repetitions (5-step limit); a third / fourth face-up Holy Flame adds nothing"}}})["x"][1]
# 003 #1 Crossorigin (gfix-sets-b 2026-11-21, gfix-engine-2 B7 number 955 = the OPPONENT's cards this resolution retired):
# up to number 951 (face-up Crossorigin) opponent's RGs retired (their 905 dropped); the opponent reveals four, chooses that
# many (955) grade 2 cards among them (chooser 1) and calls them to separate open RCs, shuffles; 2+ opponent's grade 2 RGs ->
# this unit crit +1 EOT
HAND.setdefault("G-FC02/003", {})[1] = _with_remaps({"x": {1: {"from": "super:25927#1",
    "set": {"steps[0].selects[0].number": (951 << 16) | 1, "steps[0].effects_count": 1,
            "steps[2].selects[0].number": (955 << 16) | 2},
    "_note": "Super row 25927#1: retire up to 951 opponent's RGs; opponent reveals 4, calls 955 grade 2 of them (chooser 1) to "
             "separate RCs, shuffles their deck (12 on 14); 2+ grade 2 opponent RGs -> crit +1",
    "_close": "exact (numbers 951 / 955, G test engine)"}}})["x"][1]
STATS = {}
