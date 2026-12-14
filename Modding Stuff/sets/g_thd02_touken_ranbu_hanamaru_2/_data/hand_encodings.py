"""Hand encodings for G-THD02 Generation Stride (Mar 2015) in mod vintage_g_thd02 (built for vgsim testing, not installed).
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
        # G guardians: no Stride. hanamaru-builder: the -Hanamaru- G guardians print a "(G Units cannot be in your main deck...)"
        # reminder first, so any paragraph is checked, not only #0
        if spec["stats"]["type"] == 22 and not any(a["text"].startswith(("[G Guardian]", "{i:60}")) for a in spec["abilities"]):
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-THD02/040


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

# ---- hanamaru-builder 2026-11-29: the rows the Super import flagged (block ABOVE `HAND = {}`) ----
_ATTACKED_VG = dict(kind=5, zone="0x25000e", filters=1, filter=907, filter_value=2, count=0, count_compare=0)   # as G-BT08/032
_YES = dict(kind=18, zone=0, count=0, count_compare=0, subject_value=0, filters=0, filter=0, filter_value=0)  # option 0 ("yes")


def _attack_or_boost_vs_vg(key):
    # "When this unit attacks or boosts, if the attack is attacking the vanguard and you have a grade 3 or greater vanguard with
    # "Hanamaru"": their filter 9 0x2000002 on the attacked unit (zone 0x25000e) -> kind 5 + filter 907 = 2 (G-BT08/032,
    # G-BT09/069); their Hanamaru vanguard condition (c1) kept, name part remapped by the importer
    return {0: {"from": f"super:{key}", "set": {**at("steps[0].conditions[0]", **_ATTACKED_VG)},
                "_note": f"Super row {key}: attacks (3) or boosts (7), the attacked unit is a vanguard (kind 5 on 0x25000e, filter "
                         "907 = 2) and a grade 3+ Hanamaru vanguard: +2000 until end of that battle", "_close": "exact"}}


def _stride_as_g3(key):
    # "If you have a face up card in your G zone, while paying the cost for Stride of a G unit with "Hanamaru" in its card name,
    # you may discard this card as a grade 3": their 833 amount 3 amount2 1 + replace filter (name part) -> retail 206 at the
    # absolute grade 3 (DZ-SS02/009 #0's effect, as G-CB06/027 / 029) with their face-up G card condition (kind 5 on 0x470002)
    return {0: {"from": f"super:{key}", "entries": {"steps[0].effects[0]": "DZ-SS02/009#0:steps[0].effects[0]"},
                # card-fixer 2026-12-06 (alpha B9): 206 has no name test (any Stride); our 1973 (gc1.c status 624) = only a
                # G unit with part 531 "Hanamaru" (replace 2 / replace_value)
                "set": {"steps[0].effects[0].amount": 3, "steps[0].effects[0].action": 1973, "steps[0].effects[0].replace": 2,
                        "steps[0].effects[0].replace_value": 531},
                "_note": f"Super row {key}: CONT hand, a face-up card in your G zone: counts as grade 3 for the Stride cost of a "
                         "Hanamaru G unit (our 1973 amount 3, part 531)",
                "_close": "exact"}}


OWN.update({
    # 001 #2: "look at three cards from the top of your deck, put a card into your hand, put a card on the top of your deck, and
    # put a card on the bottom of your deck": their step 3 picks "the card not chosen yet" (filter 9 0x29800002) for the bottom.
    # Ours: hand (step 1), then the bottom card (step 2, action 41): the last looked-at card stays on top, where it already is
    "G-THD02/001": {2: {"from": "super:16943#2",
                        "set": {"steps": 3, "steps[2].effects[0].action": 41},
                        "clear": ["steps[3].selects[0]", "steps[3].effects[0]"],
                        "_note": "Super row 16943#2 (1/turn, SB1 + a face-down G card face up): look at 3, one to hand, one to the "
                                 "deck bottom (41); the third stays on top", "_close": "exact"}},
    # 005 #0: "If you called three or more cards": their 808 subject 4 (called) count 3 -> kind 7 count >= 3 on zone 0x1f0000 (the
    # units this ability called, as G-TB02/005's target; our 45 only knows "one or more")
    "G-THD02/005": {0: {"from": "super:16947#0",
                        "set": {**at("steps[2].conditions[0]", kind=7, zone="0x1f0000", count=3, count_compare=1, subject_value=0,
                                     filters=0, filter=0, filter_value=0)},
                        "_note": "Super row 16947#0: Shinken Hissatsu ACT, CB2 + discard: look at 7, call up to 5 Toushirou / "
                                 "Gokotai / Nakigitsune to separate RCs; 3+ called (kind 7 on 0x1f0000) -> up to 5 Hanamaru units "
                                 "+3000 EOT", "_close": "exact"}},
    # 010 #0: "When your grade 4 vanguard with "Hanamaru" in its card name attacks": their event 0x50096 (150, grade == 4) ->
    # retail event 25 (your vanguard attacks, D-BT05/002 #1) + trigger filters Hanamaru (2) and grade >= 4 (18; 4 is the top grade)
    "G-THD02/010": {0: {"from": "super:16952#0",
                        "set": {"triggers[0].event": 25, "triggers[0].grade": 0, "triggers[0].scope": 1, "triggers[0].filters": 2,
                                "triggers[0].filter2": 18, "triggers[0].filter2_value": 4},
                        "_note": "Super row 16952#0 on event 25 (your vanguard attacks) + trigger filters Hanamaru and grade >= 4: "
                                 "Shinken Hissatsu, CB1: stand this unit, +4000 EOT", "_close": "exact"}},
    "G-THD02/011": _attack_or_boost_vs_vg("16953#0"),
    "G-THD02/018": _stride_as_g3("16960#0"),
    # 019 #2: "choose up to one of your rear-guards, and return all other rear-guards of all fighters to hand. If three or more
    # cards were returned, +10000": their 808 subject 28 (returned) count 3 has no reader; the count is taken BEFORE the return:
    # step 1 (3+ other rear-guards: kind 7 on their target query 0x30019 + filter 913 = not the chosen one, the importer's map of their 9 0x29800000) returns them
    # and gives +10000, step 2 (2 or fewer) only returns them
    "G-THD02/019": {2: {"from": "super:16961#2",
                        "set": {"steps": 3, "steps[0].effects_count": 0,
                                "steps[1].conditions_count": 1,
                                **at("steps[1].conditions[0]", kind=7, zone="0x30019", filters=1, filter=913,
                                     filter_value=0, count=3, count_compare=1, subject_value=0),
                                "steps[1].effects_count": 2,
                                **at("steps[1].effects[0]", target="0x30019", target_filters=1, target_filter=913,
                                     target_filter_value=0, action=28),
                                **at("steps[1].effects[1]", target="0x210000", action=1, amount=10000, duration=3),
                                "steps[2].conditions_count": 1,
                                **at("steps[2].conditions[0]", kind=7, zone="0x30019", filters=1, filter=913,
                                     filter_value=0, count=2, count_compare=2, subject_value=0),
                                "steps[2].effects_count": 1,
                                **at("steps[2].effects[0]", target="0x30019", target_filters=1, target_filter=913,
                                     target_filter_value=0, action=28)},
                        "clear": ["steps[0].effects[0]"],
                        "_note": "Super row 16961#2 (attacks a vanguard, CB1 + Kousetsu Samonji face up): keep up to one of your "
                                 "rear-guards, every other rear-guard to hand; 3+ of them -> +10000 (counted before the return)",
                        "_close": "exact"}},
})

# 004 #0: the G guardian's "(G Units cannot be in your main deck. Usable when ...)" reminder line = a text row (the G guardian row
# is #1, as G-TB02/001 #0)
OWN.setdefault("G-THD02/004", {})[0] = {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_note": "reminder text of a G guardian", "_close": "exact (reminder text)"}


HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
STATS = {}
