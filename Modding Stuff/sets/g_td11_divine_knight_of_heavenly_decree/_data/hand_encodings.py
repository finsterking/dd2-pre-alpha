"""Hand encodings for G-TD11 Generation Stride (Mar 2015) in mod vintage_g_td11 (built for vgsim testing, not installed).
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


# 2026-11-25 c3-builder-b (G-TD11 0.1.1)
OWN.update({
    # Altmile = reprint of G-TD02/002 (same text): its installed, game-checked encodings (sets/g_td01_td03). The Super draft
    # 14987#1 had no "may pay" flag (the CB was forced on every Stride)
    "G-TD11/003": {
        0: gb(2, {"from": "EB01/004#2", "entries": {"steps[0].effects[1]": "EB01/004#2:steps[0].effects[0]"},
                  "set": {**at("steps[0].effects[0]", target_filters=0, target_filter=0, target_filter_value=0, amount=5000),
                          **at("steps[0].effects[1]", target="0x210000", target_filters=0, target_filter=0, target_filter_value=0,
                               amount=5000)},
                  "_note": "G-TD02/002 #0: EB01/004#2 (CONT VC during your turn: front row rear-guards 0x30007 +N) without its "
                           "clan filter, +5000, and the same on this unit (0x210000): all units in the front row",
                  "_close": "exact (G-TD02/002 #0's encoding)"}),
        1: fr("DZ-BT06/FFR17#1", flags="0x10000", cost=[CB(1)],
              sel=(HAND_CALL_SELECT, {"filters": 0, "filter": 0, "filter_value": 0, "filter2": 0, "filter2_value": 0,
                                      "place": 0, "number": "0x20002", "chooser": 256}),
              eff=[(CALL, {})], steps={"1": "BT09/092#0:0"},
              sets={"steps": 2, **at("steps[1].selects[0]", zone="0x10001", **NOF, number="0x20001", chooser=256),
                    "steps[1].effects[0].amount": 5000},
              clear=["steps[1].costs[0]"],
              note="G-TD02/002 #1: DZ-BT06/FFR17#1 (VC: your G unit strides during your turn, [CB1], may pay): up to two cards "
                   "from hand called, then BT09/092#0's step: up to two of your units +5000 EOT",
              close="exact (G-TD02/002 #1's encoding): 'call them to separate RC' = place 0 in call mode")},
    # Walgal: Super select zone 0x1002c -> retail 0x250000 "your units being attacked" (BT01/011#1), as G-SD02/012
    "G-TD11/012": {1: {"from": "super:14996#1", "set": {"steps[0].selects[0].zone": "0x250000"},
                       "_note": "Super row 14996#1 (placed on GC, discard 1 -> one of your units being attacked cannot be hit "
                                "until end of that battle), select zone 0x250000 as retail BT01/011#1",
                       "_close": "exact"}},
    # Devout Falx Dragon: Super 14988#0 used their event 65656. Ours: event 64 (another of your units placed on RC, every
    # placement) + trigger filter 18 = grade >= 2 (the trigger filter pair the exe tests on the placed card), on Tomahawk's
    # GB1 "+N until end of turn" draft (011 #0) with VC/RC circles
    "G-TD11/004": {0: {"from": "super:14995#0",
                       "set": {"circle_count": 2, "circle": "0x20001", "triggers[0].event": 64, "triggers[0].filters": 1,
                               "triggers[0].filter": 18, "triggers[0].filter_value": 2, "steps[0].effects[0].amount": 3000},
                       "_note": "event 64 + trigger filter 18 (grade >= 2), GB1 keyword 15, this unit +3000 until end of turn",
                       "_close": "exact (event 64 = your other unit placed on RC; filter 18 grade >= 2)"}},
    # Alectos #1: Super 14997#1 = their event 499 sub-event 8 + action 937 (brave active). Ours: event 38 (beginning of your
    # battle phase, retail DZ-BT02/015#1), RC, GB1, [CB1 & this unit to soul], draw 1
    "G-TD11/013": {1: {"from": "DZ-BT02/015#1", "clear": ["steps[0].conditions[0]", "steps[0].selects[0]"],
                       "set": {"keyword": 15, "flags": "0x10000", "steps[0].conditions_count": 0, "steps[0].selects_count": 0,
                               "steps[0].costs_count": 2, "steps[0].costs[0].cost": "0x10001",
                               "steps[0].costs[1].zone": "0x210000", "steps[0].costs[1].cost": "0x10004",
                               "steps[0].effects[0].target": 1, "steps[0].effects[0].action": 5, "steps[0].effects[0].amount": 1,
                               "steps[0].effects[0].duration": 0},
                       "_note": "event 38 RC GB1, may pay CB1 + this unit to soul, draw 1",
                       "_close": "INEXACT: 'the brave abilities of your cards are active until end of turn' is not done (needs a "
                                 "g-engine piece: a turn flag the brave hand-count condition ORs with); event 38 is only YOUR "
                                 "battle phase (text: each battle phase)"}},
})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
# Brave marker (G-BT06 lesson): 010's only row holds GB1 (keyword 15) in the keyword slot, so "a card with the brave ability"
# (filter 8 = 57: 007, 009) did not see it; a no-effect marker row carries keyword 57
# Selfes #2 / hidden #3: the Super scheduled row 3 onto 0x4b0000 and the delayed row returned 0x6b0000, which held nothing at
# the end of the turn (audit 0.1.0: 9 cards bound, "nothing -> hand"). G-BT06/049's shape (same text, hunt 231 completed):
# schedule 65 on 0x260001, the delayed row (scope 1) puts 0x4b0001 = this ability's bound cards into the hand
OWN_001 = {"from": "super:14985#2", "set": {"steps[0].effects[1].target": "0x260001", "steps[0].selects[0].chooser": 256},
           "_note": "Super row 14985#2 with G-BT06/049's schedule target 0x260001 (row 3 at the end of that turn) and its "
                    "hand select chooser 256",
           "_close": "exact (G-BT06/049 shape; probe c3b_td11_td12_probe.py)"}
HAND["G-TD11/001"][2] = _with_remaps({"x": {2: OWN_001}})["x"][2]
HIDDEN["G-TD11/001"][0] = {**HIDDEN["G-TD11/001"][0], "set": {"triggers[0].scope": 1, "steps[0].effects[0].target": "0x4b0001"},
                           "_note": "Super hidden row 14985#3 as G-BT06/049#1: end of that turn, 0x4b0001 (the bound cards) to hand",
                           "_close": "exact (G-BT06/049 shape)"}
HIDDEN.setdefault("G-TD11/010", []).append({"from": "D-BT05/039#1", "set": {"keyword": 57}, "_close": "exact",
                                            "_note": "Brave marker row: keyword 57 (filter 8 = 57 reads it)"})
STATS = {}
