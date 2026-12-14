"""Hand encodings for GS-TD01 Generation Stride (Mar 2015) in mod kaleb_gstd01 (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}", "[X-Access]", "[G Order]")):   # G guardians / X-Access / G Orders: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), GS-TD01/040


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

# Kaleb's Customs step 1 (2026-12-10): engine-free rows only; every other paragraph keeps apply_preview's text-only row and is
# listed in notes/sets/kaleb_parked_abilities.json with the engine piece it waits for (plan: notes/sets/kaleb_customs_plan_20261210.md)
PERFECT_ANY = {"from": "BT02/019#1", "set": {**at("steps[0].costs[0]", **NOF), **at("steps[0].selects[0]", **NOF)},
               "_note": "BT02/019#1 (placed on GC, discard, one of your units being attacked cannot be hit) without its clan filters",
               "_close": "exact: any card discarded, any of your units being attacked"}
VC_DRAW = {"from": "BT03/026#1", "set": {"steps": 1}, "_note": "BT03/026#1 (placed on VC: draw a card) without its put-into-soul step",
           "_close": "exact"}
HEAL_TEXT = {"from": "BT06/060#0", "_note": "the heal limit text row (as G-BT01/063)"}
G_GUARDIAN = {"from": "super:31157#0", "set": {"triggers[0].event": 311, "steps[0].effects[0].action": 299},
              "clear": ["steps[0].conditions[0]"], "_note": "G guardian call row, as G-BT07/011 Holy Seraph Suriel #0"}
RESTRAINT = {"from": "BT01/029#0", "_note": "Restraint (BT01/029#0)"}
# Kaleb's Customs step 2a (2026-12-10): <<Tetsugai>> = clan 28 on every GS-TD01 card, in every zone (engine kaleb_clan.c hooks
# card_clan_list; vgsim engine.py extra_clans), so the clan filter 16 / 28 is all these rows need.
TETSUGAI = 28
TETSUGAI_F = (16, TETSUGAI)
TETSUGAI_VG = {**at("steps[0].conditions[0]", zone="0x20001", kind=5, filters=1, filter=16, filter_value=TETSUGAI, grade=0,
                    grade_compare=0)}                         # "if you have a <<Tetsugai>> vanguard" (BT02/056#0's condition)
K002_1 = gb(1, with_header(look_call(4, "0x10002", TETSUGAI_F, rest="shuffle", what="<<Tetsugai>>"), event=118, circle=2,
                           flags="0x10000", cost=(CB(1),)))
K002_1["set"]["triggers[0].scope"] = 0                        # as DZ-BT06/079#0 (event 118: this unit attacks while boosted)
K002_1["_note"] = "EB03/014#1's look / call / shuffle on event 118 (attacks while boosted, DZ-BT06/079#0), CB1, GB1: " + K002_1["_note"]
K002_1["_close"] = "exact"
K003_0 = with_header(look_call(4, "0x10002", TETSUGAI_F, rest="shuffle", what="grade 2 or less <<Tetsugai>> as REST"),
                     event=1, circle=1)
K003_0["set"].update({**at("steps[1].selects[0]", zone="0x1a0009", grade=2, grade_compare=2),   # grade filter: zone low 9
                      "steps[1].effects[0].action": 29, "triggers[0].scope": 1})              # 29 = call as REST (D-BT05/081#0)
K003_0["_note"] = "placed on VC (event 1, as BT03/026#1): " + K003_0["_note"] + "; call as REST = action 29 (D-BT05/081#0)"
K003_0["_close"] = "exact"
K003_1 = {"from": "DZ-BT01/091#1", "set": {**TETSUGAI_VG, "steps[0].effects[0].amount": 2000},
          "_note": "DZ-BT01/091#1 (attacks or boosts: you may +N, then at the end of that battle this into the soul) with a "
                   "<<Tetsugai>> vanguard condition", "_close": "exact"}
K011_0 = {"from": "DZ-BT04/012#1", "set": {"circle_count": 1, "circle": 2, **TETSUGAI_VG}, "clear": ["steps[0].effects[1]"],
          "_note": "DZ-BT04/012#1 (CONT: gets \"Intercept\", action 70) on any RC, with a <<Tetsugai>> vanguard condition, without "
                   "its intercept-from-the-back-row effect", "_close": "exact"}
# step 2b (2026-12-10): "with a different clan than this unit" = filter 931 (kaleb_clan.c: the PRINTED clan is not V) with V =
# this card's own printed clan (005 Kagero 8, 010 Nova Grappler 13), so no source card is needed
NOT_CLAN = 931
VG_COND = "BT02/056#0:steps[0].conditions[0]"                  # your vanguard (0x20001) kind 5 + one filter
SELF_PLUS = "BT02/056#0:steps[0].effects[0]"                   # this unit (0x210000) stat + amount + duration
K005_1 = {"from": "D-BT06/044#0",
          "entries": {"steps[0].conditions[0]": COUNT, "steps[1].conditions[0]": VG_COND, "steps[1].effects[0]": SELF_PLUS},
          "set": {**at("triggers[0]", join=2, scope=0, event=1), **at("triggers[1]", join=2, scope=0, event=2),   # placed on VC
                                                                    # OR on RC: two OR-joined triggers, as BT01/007#0 / BT08/012#0
                  "steps[0].conditions_count": 1, **at("steps[0].conditions[0]", **cond(1011)),   # during your turn
                  **at("steps[0].selects[0]", zone="0x30012"),              # opponent's rear-guards in this unit's column (D-BT02/061#0)
                  "steps": 2, "steps[1].conditions_count": 1, "steps[1].effects_count": 1,
                  **at("steps[1].conditions[0]", zone="0x20001", kind=5, filters=1, filter=NOT_CLAN, filter_value=8),
                  **at("steps[1].effects[0]", target="0x210000", action=1, amount=5000, duration=1)},
          "_note": "D-BT06/044#0 (placed, CB1, retire an opponent's rear-guard) on events 1 / 2 (VC or RC) + condition 1011 (your turn), "
                   "select 0x30012 (any rear-guard in this unit's column); step 1: your vanguard's printed clan is not Kagero "
                   "(filter 931) -> this unit +5000 until end of turn",
          "_close": "exact (filter 931, kaleb_clan.c)"}
K010_0 = {"from": "D-LBT03/015#1",
          "clear": ["steps[0].conditions[0]", "steps[0].costs[1]", "steps[1].selects[0]"],
          "set": {"circle_count": 1, "circle": 5, "keyword": 0, "active_kind": 0, "active_subject": 0, "active_value": 0,
                  "steps": 1, "steps[0].conditions_count": 0, "steps[0].costs_count": 1, "steps[0].effects_count": 2,
                  **at("steps[0].effects[1]", target="0x210000", action=918, amount=1, amount2=1000, duration=1, cond_kind=0,
                       cond_zone="0x10006", cond_filters=1, cond_filter=NOT_CLAN, cond_filter_value=13)},
          "entries": {"steps[0].effects[1]": SELF_PLUS},
          "_note": "D-LBT03/015#1 (event 129: end of the battle your vanguard attacked, CB1, STAND this unit) on a back row RC "
                   "(circle 5), without its Michu gate / extra cost / exchange step; + action 918: +1000 until end of turn per "
                   "other unit of yours (0x10006) whose printed clan is not Nova Grappler (filter 931)",
          "_close": "exact (918 + filter 931)"}
DUAL_TEXT = {"from": "D-BT05/039#1", "_note": "the dual-clan reminder (no effect of its own): the clans come from kaleb_clan.c",
             "_close": "exact: reminder text"}
OWN.update({
    "GS-TD01/002": {1: K002_1},
    "GS-TD01/003": {0: K003_0, 1: K003_1},
    "GS-TD01/011": {0: K011_0},
    "GS-TD01/005": {1: K005_1},
    "GS-TD01/010": {0: K010_0},
})
OWN.update({
    "GS-TD01/004": {0: DUAL_TEXT, 1: FORERUNNER},
    "GS-TD01/012": {0: SENTINEL, 1: PERFECT_ANY, 2: VC_DRAW},
    "GS-TD01/013": {0: HEAL_TEXT},
    "GS-TD01/019": {0: G_GUARDIAN},
})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)


# step 4 (2026-12-10): X-Access = engine kaleb_xaccess.c (test engine, VGDD2_ADDON_KALEB). The X-Access paragraph is a kind-8 row
# (the Stride step offers it like a Stride: one pick = Stride OR X-Access) with cost [discard 1]; the engine skips the Stride
# act (state 5) for 27918 / 27938, turns the card face up and fires event 2798 at it: hidden row #2 calls it to a front row RC
# (place 38, gc1.c: open or not) and schedules #3 (end of that turn: action 1946 = into the G zone face up). Leaving the field
# sends a G unit home face up (the exe's card_valid_in_zone). X-Access is NOT a Stride: no 186; event 2799 = "your G unit is
# placed on your circles during your Stride Step" (a Stride or an X-Access, fire_hook).
KX_EV_PLACED = 2799
XA_CID = 27918                                     # GS-TD01/018: the X-Access card of this set
X_ACCESS = {"from": "DZ-BT06/005#0", "entries": {"steps[0].costs[0]": DISCARD},
            "set": {"steps[0].costs_count": 1, "steps[0].costs[0].zone": "0x40001", "steps[0].costs[0].cost": "0x10003"},   # count 1:
            # the AUTHOR's DZ-BT06/005#0 starts with his Heartblaze marker (cost 0x10012) + 2 parts; only [discard 1] stays
            "_note": "DZ-BT06/005#0 (the Stride row, kind 8) with [discard 1] (BT08/087#0's cost): offered in the Stride step; "
                     "kaleb_xaccess.c turns the Stride into X-Access (hidden rows #2 / #3)",
            "_close": "exact (kaleb_xaccess.c)"}
XA_CALL = {"from": "DZ-BT02/057#0", "clear": ["steps[0].costs[0]"],
           "entries": {"steps[0].effects[1]": "D-BT04/019#0:steps[2].effects[0]"},
           "set": {"circle_count": 0, "circle": 0, **at("triggers[0]", join=1, scope=0, event=2798), "steps[0].costs_count": 0,
                   **at("steps[0].selects[0]", zone="0x470002", filters=1, filter=1, filter_value=XA_CID, place=38, chooser=256),
                   "steps[0].effects_count": 2,
                   **at("steps[0].effects[1]", target="0x230000", action=65, amount=3, cond_kind=0)},
           "_note": "X-Access: event 2798 (kaleb_xaccess.c, to this card in the G zone, already turned face up; no circle = heard "
                    "there): call it to a front row RC: the G zone call of G-BT10/008 #1 Yasuie Gouma (Super row, works in game: "
                    "face-up G zone 0x470002 + action 4) on this card's id, place 38 = any front row RC; then D-BT04/019#0's action "
                    "65 schedules row #3 at the end of that turn"}
XA_HOME = {"from": "D-BT04/019#1", "set": at("steps[0].effects[0]", target="0x210000", action=1946),
           "_note": "D-BT04/019#1 (end of that turn: event 35 scope 1) with gc1.c action 1946: this unit into your G zone face up"}
HIDDEN = _super_hidden()
HIDDEN.setdefault("GS-TD01/018", []).extend([XA_CALL, XA_HOME])   # rows #2 / #3 (2 paragraphs)
K001_1 = with_header(look_call(3, "0x10002", None, rest="shuffle", what="card"), circle=1, flags=1, cost=(SB(2),))
# 2026-12-12 Kaleb report ("only works when the G unit is placed, not when you ride him"): look_call's base EB03/014#1 keeps
# its trigger filter (card name 19201 Spectral Duke Dragon) on triggers[0]; the ride trigger needs it zeroed
K001_1["set"].update({**at("triggers[0]", join=2, scope=1, event=1, filters=0, filter=0, filter_value=0),
                      **at("triggers[1]", join=2, scope=0, event=KX_EV_PLACED)})
K001_1["_note"] += ("; [SB2], 1/Turn on VC; triggers: placed on VC (event 1 scope 1, the base's name filter cleared) OR 2799 "
                    "(your G unit placed in your Stride Step)")
K001_1["_close"] = "exact (event 2799, kaleb_xaccess.c)"
HAND.setdefault("GS-TD01/001", {})[1] = K001_1
HAND.setdefault("GS-TD01/018", {})[0] = X_ACCESS
# 2026-12-10 user report fixes (notes/sets/kaleb_customs_plan_20261210.md "User report"): 018 #1. The G zone cost "[turn a face
# down card in your G zone face up]" = Super row 4520#1's cost 1 (zone 0x470003, cost 0x1001c) without its name filter;
# "gets Triple Drive" = action 72 (D-BT02/016#0, duration 1 = until end of turn).
G_FLIP = (DISCARD, {"zone": "0x470003", "cost": "0x1001c", **NOF})   # = super:4520#1 cost 1 without its name filter (entries take retail refs only)
VG_TRIPLE = {"steps[3].selects[0]": "D-BT02/016#0:steps[0].selects[0]", "steps[3].effects[0]": "D-BT02/016#0:steps[0].effects[0]",
             "steps[3].effects[1]": CHOSEN_POWER}
VG_TRIPLE_SET = {"steps[3].conditions_count": 0, "steps[3].costs_count": 0, "steps[3].selects_count": 1, "steps[3].effects_count": 2,
                 **at("steps[3].effects[1]", target="0x1b0000", action=1, amount=5000, duration=1)}
TRIPLE_CLOSE = ("APPROX: 'during your vanguard's first battle this turn' = until end of turn (wrong only for a vanguard that "
                "battles twice in one turn)")
K018_1 = with_header({"from": "BT09/092#0",
                      "entries": {"steps[0].effects[0]": LOOK, "steps[1].selects[0]": LOOKED_CALL_SELECT, "steps[1].effects[0]": CALL,
                                  "steps[1].effects[1]": CHOSEN_POWER, "steps[2].selects[0]": "EB03/014#1:steps[2].selects[0]",
                                  "steps[2].effects[0]": "EB03/014#1:steps[2].effects[0]", **VG_TRIPLE},
                      "clear": ["steps[0].selects[0]"],
                      "set": {"steps": 4, "steps[0].costs_count": 2, "steps[0].selects_count": 0, "steps[0].effects_count": 1,
                              "steps[0].effects[0].target_number": 4,
                              "steps[1].selects_count": 1, "steps[1].effects_count": 2,
                              **at("steps[1].selects[0]", **NOF, number="0x10002", place=1, chooser=256),
                              **at("steps[1].effects[1]", target="0x1f0000", action=1, amount=5000, duration=1),
                              "steps[2].selects_count": 1, "steps[2].effects_count": 1, **VG_TRIPLE_SET},
                      "_note": "ACT (RC) 1/Turn [CB1 & turn a face down G zone card face up]: look at the top 4 (EB03/014#1), up to one "
                               "called to RC + that unit +5000 until end of turn (0x1f0000 = the card just called), the rest to the "
                               "bottom; step 3: one of your vanguards (D-BT02/016#0) gets Triple Drive (action 72) and +5000",
                      "_close": TRIPLE_CLOSE},
                     kind=3, circle=2, flags=1, cost=(CB(1), G_FLIP))
HAND["GS-TD01/018"][1] = K018_1
# 2026-12-12 Kaleb report ("Ryuma did not get his skill"; he thought the CONT wording was why, but the row was an AUTO already):
# 427 is fired through fire_event_source, and on those events the TRIGGER filters test the SOURCE (Ryuma himself during his
# own ACT: printed clan Dark Irregulars, so 931 never passed). The card put into the soul is tested by a step-0 condition on
# zone 0x2e (the event card), as D-PR/628#1 tests its bound card; the condition is BT02/015#0's own kind-5 entry, retargeted.
K017_2 = {"from": "BT02/015#0", "entries": {"steps[0].effects[0]": GRANT_SELF},
          "set": {"circle_count": 1, "circle": 1,
                  **at("triggers[0]", event=427, scope=2, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0),
                  "steps[0].conditions_count": 1,
                  **at("steps[0].conditions[0]", zone="0x2e0000", kind=5, filters=2, filter=CLAN_AND, filter_value=TETSUGAI,
                       filter2=NOT_CLAN, filter2_value=17),
                  **at("steps[0].effects[0]", target="0x210000", action=88, amount=3, duration=1)},
          "_note": "BT02/015#0 on event 427 scope 2 (a card is put into your soul by an effect, any phase: DZ-BT06/008#2; 281 is main "
                   "phase only) on VC, no trigger filter (427's would test the source); step-0 condition kind 5 on the event card "
                   "(zone 0x2e0000): <<Tetsugai>> (16 = 28) AND printed clan not Dark Irregulars (931 = 17): this unit gets hidden "
                   "row #3 (D-BT04/010#0: CONT VC, your front row units +2000 during your turn) until end of turn (action 88)",
          "_close": "exact (event 427 + an event-card condition 16 / 931; 'during your turn' of the granted CONT = the grant's own turn)"}
HAND.setdefault("GS-TD01/017", {})[2] = K017_2
# kaleb_clan.c (2026-12-10 user report): number 2794 = 2000 x the different printed clans among your <<Tetsugai>> units;
# action 2793 clears the soul log, event 427 logs each card put into your soul, condition 2793 = `count`+ logged cards
# whose clans are not all the same
K001_0 = gb(2, with_header(look_call(4, "0x10002", None, rest="shuffle", what="card"), event=3, circle=1, flags="0x10000",
                           cost=(CB(1),)))
ent(K001_0, "steps[1].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=2794, duration=1)
K001_0["set"]["steps[1].effects_count"] = 2
K001_0["_note"] = ("EB03/014#1's look / call / shuffle on event 3 (this unit attacks, EB02/008#0) on VC, [CB1], GB2; the called "
                   "unit (0x1f0000) + number 2794 (kaleb_clan.c: 2000 x the different printed clans among your <<Tetsugai>> "
                   "units) until end of turn: " + K001_0["_note"])
K001_0["_close"] = "exact (number 2794, kaleb_clan.c)"
SOUL_RESET = {"target": 1, "action": 2793, "amount": 0, "amount2": 0, "duration": 0}   # target 1 = you (as PC_PUT)
K017_1 = with_header({"from": "BT09/092#0",
                      "entries": {"steps[0].effects[0]": DRAW, "steps[0].effects[1]": "DZ-BT06/055#0:steps[0].effects[0]",
                                  "steps[1].selects[0]": "DZ-BT06/055#0:steps[1].selects[0]",
                                  "steps[1].effects[0]": "DZ-BT06/055#0:steps[1].effects[0]",
                                  "steps[1].effects[1]": "DZ-BT06/055#0:steps[1].effects[1]",
                                  "steps[2].conditions[0]": COUNT, "steps[2].effects[0]": DRAW},
                      "clear": ["steps[0].selects[0]"],
                      "set": {"steps": 3, "steps[0].costs_count": 2, "steps[0].selects_count": 0, "steps[0].effects_count": 2,
                              **at("steps[0].effects[0]", **SOUL_RESET),
                              "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 1,
                              "steps[1].effects_count": 2, "steps[1].selects[0].number": "0x20001",
                              "steps[2].conditions_count": 1, "steps[2].costs_count": 0, "steps[2].selects_count": 0,
                              "steps[2].effects_count": 1, **at("steps[2].conditions[0]", **cond(2793, count=2, count_compare=1)),
                              **at("steps[2].effects[0]", target=1, action=5, amount=1)},
                      "_note": "ACT (VC) 1/Turn [CB1 & turn a face down G zone card face up]: action 2793 (clear the soul log), "
                               "DZ-BT06/055#0 (look at the top 5, up to two into the soul, shuffle); step 2: condition 2793 "
                               "(2 cards put into your soul with different clans) -> draw",
                      "_close": "exact (action / condition 2793, kaleb_clan.c)"},
                     circle=1, flags=1, cost=(CB(1), G_FLIP))
HAND["GS-TD01/001"][0] = K001_0
HAND["GS-TD01/017"][1] = K017_1
HIDDEN.setdefault("GS-TD01/017", []).append({"from": "D-BT04/010#0", "set": {"kind": 0}, "_note": "row #3: granted by #2 (CONT VC: all of your front "
                                                                                  "row units +2000 during your turn)"})
HIDDEN.setdefault("GS-TD01/003", []).append(   # row #2: K003_1's action 25 amount 2 schedules it (end of that battle)
    {"from": "DZ-BT04/081#2", "_note": "DZ-BT04/081#2: at the end of that battle, put this unit into your soul (action 22; DZ-BT01/091#2 would BIND it, action 49)"})
STATS = {}

# 2026-12-10 user report, the rest (donors: H:/.../scratchpad/donor_rows.md, research 2026-12-10). "Sora" = name part 567
# (g_new_parts.py; free in the author's specs, every mod.json of ours and PART_REMAP).
SORA = 567
_c = lambda k, **v: at(f"steps[{k}]", conditions_count=v.pop("c", 0), costs_count=v.pop("co", 0), selects_count=v.pop("s", 0),   # noqa: E731
                       effects_count=v.pop("e", 0))
K002_0 = {"from": "D-BT02/104#1",
          "entries": {"steps[1].conditions[0]": "D-BT02/104#1:steps[0].conditions[0]",
                      "steps[1].effects[0]": "D-BT02/104#1:steps[0].effects[0]"},
          "set": {"circle_count": 2, "circle": "0x20001", "steps[0].conditions[0].filter_value": SORA, "steps": 2, **_c(1, c=1, e=1),
                  **at("steps[1].conditions[0]", filter_value=SORA, kind=6), "steps[1].effects[0].amount": -1000},
          "_note": "D-BT02/104#1 (CONT, during your turn, a vanguard with the part: +2000) on VC/RC with \"Sora\" (567); step 1 = the "
                   "same with kind 6 (none has it) -> -1000 (DZ-BT07/045#1's two-step pattern), both during your turn",
          "_close": "exact"}
K004_2 = {"from": "D-BT01/072#0",
          "entries": {"steps[1].conditions[0]": "D-BT12/061#0:steps[1].conditions[0]",
                      "steps[1].selects[0]": "D-BT11/042#1:steps[1].selects[0]", "steps[1].effects[0]": "D-BT11/042#1:steps[1].effects[0]"},
          "set": {**at("steps[0].effects[0]", action=180, amount=1, amount2=1000, duration=1), "steps": 2, **_c(1, c=1, s=1, e=1),
                  **at("steps[1].conditions[0]", kind=124, count=4000, count_compare=1),
                  **at("steps[1].selects[0]", zone="0x60001", filters=1, filter=16, filter_value=TETSUGAI, grade=0, grade_compare=0,
                       number="0x10001"),
                  **at("steps[1].effects[0]", target="0x1b0000", action=22)},
          "_note": "D-BT01/072#0 (ACT RC, [put this unit into your soul], one of your units +N EOT) with action 180 (+1000 per unit "
                   "of yours, D-LBT03/047#0) on the chosen unit; step 1: kind 124 (it got +4000 or more, D-BT12/061#0) -> a "
                   "<<Tetsugai>> from your drop into the soul (D-BT11/042#1)", "_close": "exact (composed from retail parts)"}
K005_0 = gb(1, {"from": "BT08/096#0",
                "entries": {**{f"steps[{k}].conditions[0]": "BT08/096#0:steps[0].conditions[0]" for k in range(1, 5)},
                            **{f"steps[{k}].effects[0]": "BT08/096#0:steps[0].effects[0]" for k in range(1, 5)}},
                "set": {"steps": 5, **{x: v for k in range(5) for x, v in {**_c(k, c=1, e=1),
                                                                            **at(f"steps[{k}].conditions[0]", count=k + 1, count_compare=1),
                                                                            **at(f"steps[{k}].effects[0]", amount=2000, duration=1)}.items()}},
                "_note": "BT08/096#0 (VC, attacks, kind 43: more rear-guards than your opponent) stacked: step k = you have k+1 or "
                         "more rear-guards more than your opponent (kind 43 count k+1, D-BT12/084#0) -> +2000 until end of turn",
                "_close": "exact (5 steps = the largest possible lead)"})
K006_0 = {"from": "EB02/008#0",
          "entries": {"steps[0].effects[0]": SC,
                      **{f"steps[{k}].conditions[0]": "D-BT05/082#0:steps[0].conditions[0]" for k in range(1, 5)},
                      **{f"steps[{k}].effects[{e}]": POWER_EOB for k in range(1, 5) for e in (0, 1)},
                      "steps[3].effects[2]": CRIT_EOB},
          "set": {"flags": "0x10000", "steps": 5, **at("steps[0].effects[0]", target=1, action=7, amount=1),
                  **{x: v for k in range(1, 5) for x, v in {
                      **_c(k, c=1, e=3 if k == 3 else 2),
                      **at(f"steps[{k}].conditions[0]", zone="0x80001", filter_value=SORA, grade=0, grade_compare=0, count=k,
                           count_compare=1),
                      **at(f"steps[{k}].effects[0]", target="0x210000", action=1, amount=2000, duration=2),
                      **at(f"steps[{k}].effects[1]", target="0x210000", action=1, amount=1000, duration=2, cond_kind=254,
                           cond_zone="0x210000")}.items()},
                  **at("steps[3].effects[2]", target="0x210000", action=3, amount=1, duration=2, cond_kind=254, cond_zone="0x210000")},
          "_note": "EB02/008#0 (VC/RC, attacks, [CB1]) + SC1; steps 1-4: kind 72 (k or more DIFFERENT names among your soul's "
                   "\"Sora\" cards, D-BT05/082#0) -> +2000 until end of battle, +1000 more on VC (per-entry kind 254 = this unit "
                   "is a vanguard); step 3 (three or more) also +1 critical on VC", "_close": "exact for up to 4 Sora names (TD01 has 4)"}
K007_0 = {"from": "D-BT03/065#0", "set": {"circle_count": 2, "circle": "0x20001", "steps[0].conditions[0].count": 1,
                                          "steps[0].effects[0].amount": 3000},
          "_note": "D-BT03/065#0 (CONT, your turn, opponent has N or less rear-guards) on VC/RC, 1 or less -> +3000", "_close": "exact"}
K007_1 = {"from": "DZ-BT08/020#0", "clear": ["steps[0].conditions[0]"],
          "set": {"flags": "0x10000", "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, scope=1, event=1),
                  "steps[0].conditions_count": 0, "steps[0].costs[0].cost": "0x10001",
                  **at("steps[0].selects[0]", zone="0x30018", chooser=257)},
          "_note": "DZ-BT08/020#0 (retire one; kind 69 = nothing retired -> draw) on event 1 scope 1 (placed on VC), [CB1], the "
                   "opponent may choose one of their rear-guards (zone 0x30018, chooser 257 = opponent, up to)",
          "_close": "exact (chooser 257 on rear-guards is composed: retail uses it on the hand)"}
K008_0 = {"from": "D-BT02/104#1", "entries": {"steps[0].conditions[0]": "D-BT05/015#0:steps[0].conditions[0]"},
          "set": {"circle_count": 2, "circle": "0x20001", "steps[0].conditions[0].filter_value": SORA},
          "_note": "D-BT02/104#1 (CONT, during your turn: +2000) on VC/RC with D-BT05/015#0's condition (a rear-guard with the "
                   "part) on \"Sora\" (567)", "_close": "exact"}
K008_1 = gb(1, {"from": "D-BT08/028#0", "clear": ["steps[0].selects[0]", "steps[0].effects[0]"],
                "entries": {"steps[0].conditions[0]": COUNT, "steps[0].costs[0]": "D-BT10/074#1:steps[0].costs[0]",
                            "steps[1].conditions[0]": "D-LBT04/021#0:steps[1].conditions[0]",
                            "steps[1].selects[0]": "D-LBT04/021#0:steps[1].selects[0]",
                            "steps[1].effects[0]": "D-LBT04/021#0:steps[1].effects[0]"},
                "set": {"flags": "0x10000", "triggers[0].event": 123, **at("steps[0].conditions[0]", **cond(1077)),
                        "steps[0].selects_count": 0, "steps[0].effects_count": 0, "steps": 2, **_c(1, c=1, s=1, e=1),
                        "steps[1].conditions[0].count_compare": 1},
                "_note": "D-BT08/028#0 on event 123 (end of the battle this unit attacked a vanguard, D-BT10/074#1) with gc1.c "
                         "condition 1077 (that attack did not hit), [retire this unit] (D-BT10/074#1); step 1: 3+ face down "
                         "damage -> CC1 (D-LBT04/021#0)", "_close": "exact (condition 1077, gc1.c)"})
K009_0 = gb(1, {"from": "DZ-BT08/079#0", "set": {"flags": "0x10000", "steps[0].selects[0].zone": "0x10001",
                                                 "steps[0].effects[0].amount": 3000},
                "_note": "DZ-BT08/079#0 (RC, end of the battle this unit attacked, [put this unit into your soul], one of your "
                         "units +N EOT) with one of your units (0x10001) and +3000", "_close": "exact"})
K011_1 = {"from": "DZ-SS02/006#1", "clear": ["steps[0].conditions[0]"],
          "entries": {"steps[1].conditions[0]": "D-BT05/041#0:steps[1].conditions[0]", "steps[1].effects[0]": "BT02/056#0:steps[0].effects[0]"},
          "set": {"steps[0].conditions_count": 0, "steps": 2, **_c(1, c=1, e=1),
                  **at("steps[1].conditions[0]", zone="0x350000", kind=5, filters=2, filter="0x20004", filter_value=2, filter2=2,
                       filter2_value=SORA)},
          "_note": "DZ-SS02/006#1 (put on GC: you may SC1) without its crest condition; step 1: the soul-charged card (zone "
                   "0x350000, D-BT05/041#0) is a trigger unit OR has \"Sora\" (OR join 0x20004) -> shield +5000 until end of battle",
          "_close": "exact (composed from retail parts)"}
K019_1 = {"from": "DZ-BT02/048#0", "clear": ["steps[0].effects[1]"], "entries": {"steps[0].costs[0]": SB_COST},
          "set": {"circle_count": 0, "circle": 0, **at("triggers[0]", join=1, scope=1, event=6), "steps": 1,
                  "steps[0].costs[0].cost": "0x10002", "steps[0].effects_count": 1},
          "_note": "DZ-BT02/048#0's step 0 (your opponent chooses one of their rear-guards and retires it) on event 6 scope 1 "
                   "(placed on GC, as the G-BT07 G guardians), [SB1]", "_close": "exact"}
OWN_FIX = {"GS-TD01/002": {0: K002_0}, "GS-TD01/004": {2: K004_2}, "GS-TD01/005": {0: K005_0}, "GS-TD01/006": {0: K006_0},
           "GS-TD01/007": {0: K007_0, 1: K007_1}, "GS-TD01/008": {0: K008_0, 1: K008_1}, "GS-TD01/009": {0: K009_0},
           "GS-TD01/011": {1: K011_1}, "GS-TD01/019": {1: K019_1}}
for _code, _encs in OWN_FIX.items():
    HAND.setdefault(_code, {}).update(_encs)

# ---- 2026-12-11 piece G: G Orders (engine kaleb_clan.c; plan notes/sets/kaleb_customs_plan_20261210.md). A G Order is a type-22
# card in the G zone (make_specs "G Order" -> 22; _g_units gives it no Stride row). Condition 2795 = released (both vanguards
# grade 3+) and you played no G Order this turn; action 2795 = you played one; a face-up G Order is not a G unit for Generation
# Break (gc1_gb_hook). 2026-12-12 Kaleb report: a played G Order goes to the drop (kaleb_clan.c action 2796: its G zone home
# cleared, then the game's action 20); shortcut: 'put into your deck -> G zone face up instead' is not built (no card does it).
GORDER_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the G Order rules: kaleb_clan.c condition 2795 (released + one a turn), action 2795, a face-up G Order is "
                        "not a G unit for GB; no effect of its own",
               "_close": "exact (kaleb_clan.c); the played G Order goes to the drop (action 2796); a G Order put into the deck is not sent to the G zone (no card does it)"}
GORDER_MARK = {"target": 1, "action": 2795, "amount": 0, "amount2": 0, "duration": 0}   # target 1 = you (as PC_PUT)
GORDER_FLIP = lambda cid: {"zone": "0x470003", "cost": "0x1001c", "filters": 1, "filter": 1, "filter_value": cid}   # noqa: E731
#   = G_FLIP ("turn a face down card in your G zone face up", super:4520#1's cost) on this card's name
K020_1 = {"from": "BT06/059#0", "entries": {"steps[0].conditions[0]": COUNT},
          "set": {"circle_count": 1, "circle": 24, **at("steps[0].conditions[0]", **cond(2795)),
                  **at("steps[0].effects[0]", target="0x20001", action=363, amount=2)},
          "_note": "BT06/059#0 (CONT: gives hidden ACT row N, action 363) on circle 24 (face down in the G zone, gc1.c Gaoield) "
                   "while condition 2795 holds (kaleb_clan.c: both vanguards grade 3+, no G Order played by you this turn), to "
                   "your vanguard (0x20001, BT03/078#0's target): row #2",
          "_close": "exact (kaleb_clan.c); not seen in game: a G zone card giving the vanguard an ACT (our G-BT06/103 / "
                    "G-BT04/035 give other units ACTs with 363)"}
K020_2 = {"from": "BT09/092#0",
          "entries": {"steps[0].costs[0]": "DZ-BT02/122#0:steps[0].costs[0]", "steps[0].costs[1]": DISCARD,
                      "steps[0].costs[2]": DISCARD, "steps[0].effects[0]": DRAW, "steps[0].effects[1]": DRAW,
                      "steps[1].conditions[0]": COUNT, "steps[1].selects[0]": "BT01/008#1:steps[0].selects[0]",
                      "steps[1].effects[0]": "BT01/008#1:steps[0].effects[0]",
                      "steps[2].selects[0]": "BT01/008#1:steps[0].selects[0]", "steps[2].effects[0]": DRAW},
          "clear": ["steps[0].selects[0]"],
          "set": {"kind": 0, "circle_count": 1, "circle": 1, "flags": 0, "steps": 3, **_c(0, co=3, e=2),
                  **_c(2, s=1, e=1), **at("steps[2].selects[0]", zone="0x470002", filters=1, filter=1, filter_value=27920,
                                          filter2=0, filter2_value=0, grade=0, grade_compare=0, place=0, number="0x10001",
                                          chooser=256),
                  **at("steps[2].effects[0]", target="0x1b0000", action=2796, amount=0, amount2=0, duration=0),
                  **at("steps[0].costs[2]", **GORDER_FLIP(27920)),
                  **at("steps[0].effects[0]", **GORDER_MARK), **at("steps[0].effects[1]", target=1, action=5, amount=1),
                  **_c(1, c=1, s=1, e=1), **at("steps[1].conditions[0]", **cond(2794, count=3, count_compare=1))},
          "_note": "row #2, given to your vanguard by #1 (kind 0): ACT VC [REST a rear-guard (DZ-BT02/122#0) & discard 1 & turn a "
                   "face down Evocation Of Memories in your G zone face up]: action 2795 (you played a G Order), draw 1; step 1: "
                   "condition 2794 (kaleb_clan.c: 3+ of your units with different clans) -> STAND one of your rear-guards "
                   "(BT01/008#1); step 2: choose the face-up Evocation Of Memories in your G zone (0x470002, filter 1 = 27920, "
                   "the select shape of our X-Access call) -> action 2796 (kaleb_clan.c: into the drop zone)",
          "_close": "exact (kaleb_clan.c conditions 2794 / 2795, actions 2795 / 2796); the G zone select may show a choose "
                    "prompt for the one card (#2 sits on the vanguard, so 'this card' is not the G Order)"}
HAND.setdefault("GS-TD01/020", {}).update({0: GORDER_TEXT, 1: K020_1})
HIDDEN.setdefault("GS-TD01/020", []).append(K020_2)   # row #2 (2 paragraphs)
