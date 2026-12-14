"""Hand encodings for G-CHB02 Generation Stride (Mar 2015) in mod vintage_g_chb02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CHB02/040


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

# ---- G-CHB02 hand rows (C3 builder A, 2026-11-26) ----------------------------------------------------------------------------
HON_PROF, BATTLE_SISTER, DAIKAISER = 467, 169, 186
SUPER_DRAFT = {c: {int(k): v for k, v in e.items() if k.isdigit()} for c, e in json.loads((Path(__file__).resolve().parent / 'super_hand.json').read_text(encoding='utf-8')).items() if isinstance(e, dict)}          # our parts (their 749 / 169 / 332)
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
HIDDEN_OWN = {}
_HAND_LE4 = dict(cond_zone="0x40001", cond_kind="0x20007", cond_count=4)      # entry condition: your hand <= 4
# 001 #2: their 938 'draw until your hand has five' = five draws, each only while the hand is 4 or less (entry condition)
OWN["G-CHB02/001"] = {2: {"from": "super:15369#2", "steps": {"1": "super:15369#2:0"},
    "set": {"steps": 2, **at("steps[0].effects[0]", target=1, action=5, amount=1, amount2=0, **_HAND_LE4),
            **at("steps[0].effects[1]", target=1, action=5, amount=1, **_HAND_LE4),
            "steps[0].effects_count": 3, **at("steps[0].effects[2]", index=2, target=1, action=5, amount=1, **_HAND_LE4),
            "steps[1].conditions_count": 0, "steps[1].costs_count": 0,
            **at("steps[1].effects[0]", target=1, action=5, amount=1, amount2=0, **_HAND_LE4),
            **at("steps[1].effects[1]", target=1, action=5, amount=1, **_HAND_LE4)},
    "clear": ["steps[1].conditions[0]", "steps[1].conditions[1]", "steps[1].costs[0]"],
    "_note": "Super row 15369#2 (GB2, placed on VC, hand <= 4, CB2): their 938 -> five draws, each with the entry condition "
             "hand <= 4 (stops at five cards)",
    "_close": "exact if the entry condition is read at each draw (vgsim does; the exe's entry wrapper 0x1402df430 is per effect)"}}
# 003 #2: their sub-event 12 'put into the G zone from VC' = gc1.c event 1955 (G test); the end-of-turn row #3 without their 938 /
# 905 per-unit counters: all your rear-guards retired, one draw, CC1 / SC1 once
OWN["G-CHB02/003"] = {2: {"from": "super:15373#2",
    "set": {"triggers[0].event": 1955, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0},
    "_note": "Super row 15373#2 on test event 1955 (this card into the G zone from VC): GB3 [CB1 SB1] schedule row #3",
    "_close": "exact (test engine event 1955)"}}
HIDDEN_OWN["G-CHB02/003"] = [None, None, None, {"from": "super:15373#3", "set": {"steps[0].effects_count": 0, "steps[2].effects[1].amount": 1},   # SC1: their row had amount 0 (their 905 counter supplied it)
    "clear": ["steps[0].effects[0]", "steps[0].effects[1]", "steps[0].effects[2]"],
    "_note": "row 3 (end of that turn): all your rear-guards chosen and retired, draw 1, CC1 + SC1",
    "_close": "INEXACT: one draw and one CC / SC, not one per retired unit (needs a per-retired count; gc1.c 952 counts them "
              "but the draw / CC amounts do not read numbers)"}]
# 008 #1: their 905 count = number 954 (face-up cards in your G zone) as the hand select's count (as G-BT08/004); the called units
# get row #2 through 0x1f0000 right after the call
OWN["G-CHB02/008"] = {1: {"from": "super:15379#1",
    "set": {**at("steps[0].conditions[0]", kind=5, zone=HEART_ZONE, filter_value=HON_PROF),
            "steps[0].costs[1].filter_value": 24258, "steps[0].effects_count": 0,
            "steps[1].selects[0].number": (954 << 16) | 2, "steps[1].effects[1].target": "0x1f0000"},
    "clear": ["steps[0].effects[0]"],
    "_note": "Super row 15379#1: VC attacks, heart Honorary Professor (467), [CB1 + this card's G-zone copy face up]: up to 954 "
             "(face-up G zone cards) from hand to RC, row #2 to them",
    "_close": "exact (number 954, G test engine, as G-BT08/004)"}}
# 011 #0: their cond 369 here = 'at the end of your opponent's turn' -> 1002 phase 6 (end) of the opponent's turn
OWN["G-CHB02/011"] = {0: {"from": "super:15382#0",
    "set": {**at("steps[0].conditions[0]", kind=1002, zone=0, subject=6, subject_value=2, count=0, count_compare=0)},
    "_note": "Super row 15382#0 (end of turn, event 45): GB2, opponent's end phase (1002 subject 6 / 2), 3+ Battle Sister units, "
             "hand <= 3, [CB1 Battle Sister]: draw", "_close": "exact"}}
# 014 #1: the 'one Metalborg heart: Legion from the deck' part (their 979) has no piece: steps 0-1 only
OWN["G-CHB02/014"] = {1: {"from": "super:15385#1", "set": {"steps": 2, "steps[0].costs[0].filter_value": 413,
                                                         },
    "_note": "Super row 15385#1 steps 0-1: [a Metalborg G-zone card face up] two hearts -> +20000 / +1 critical",
    "_close": "INEXACT: the one-heart branch (search a card that can Legion with that heart, put it on VC as a Legion heart, "
              "shuffle, draw; their 979) is left out"}}
# 018: hidden row 3 = 'if hit, it does not retire' (their 435): no piece
HIDDEN_OWN["G-CHB02/018"] = [None, None, None, {**TEXT_ROW, "_note": "row 3: if this unit is hit, it does not retire (text row)",
    "_close": "INEXACT: no row for 'if this unit is hit, it does not retire' (their 435)"}]
# 021 #2: their 0x2a000003 'successful' = filter 8 keyword 203 (the Success marker rows, importer STATES); our own id
OWN["G-CHB02/021"] = {2: {"from": "super:15392#2",
    "set": {"steps[0].costs[0].filter": 8, "steps[0].costs[0].filter_value": 203, "steps[0].selects[0].filter_value": 24271},
    "_note": "Super row 15392#2 (drop zone, GB1, end of your turn): [retire two successful rear-guards (filter 8 = 203)] search a "
             "Finecoat Maltese, reveal, hand, shuffle", "_close": "exact"}}
# 028: '#0 a vanguard with the oracle ability' = filter 8 61 (Oracle marker rows below); granted row 1 = retail action 281
# amount 0 (no grade 0 guardians from hand, as G-BT07/040)
OWN["G-CHB02/028"] = {0: {"from": "super:15399#0", "set": {"steps[1].conditions[0].filter": 8, "steps[1].conditions[0].filter_value": 61},
    "_note": "Super row 15399#0: GB1 Oracle, [retire this unit], a vanguard with oracle (filter 8 = 61): a rear-guard gets row "
             "#1 until end of turn", "_close": "exact"}}
HIDDEN_OWN["G-CHB02/028"] = [None, {"from": "super:15399#1", "set": {"steps[0].effects[0].action": 281, "steps[0].effects[0].amount": 0},
    "_note": "row 1: when this unit attacks, retail action 281 amount 0 on the opponent until end of that battle",
    "_close": "exact (as G-BT07/040)"}]
# 029 #2: rest up to five rear-guards; their 909 (+4000 to as many chosen rear-guards) has no piece: this unit +4000 only
OWN["G-CHB02/029"] = {2: {"from": "super:15492#2",
    "set": {**at("steps[0].effects[1]", target="0x210000", action=1, amount=4000, amount2=0, target_number=0, duration=1)},
    "_note": "Super row 15492#2: [a G-zone card face up] up to five of your rear-guards REST, this unit +4000 EOT",
    "_close": "INEXACT: the +4000 for one chosen rear-guard per rested unit is left out (their 909); this unit gets +4000 "
              "even if nothing was rested"}}
# 031 #2: their part 332 Daikaiser = ours 186
OWN["G-CHB02/031"] = {2: {"from": "super:15494#2", "set": {"steps[0].conditions[0].filter_value": DAIKAISER},
    "_note": "Super row 15494#2: CONT RC, a Daikaiser vanguard (part 186): +2000", "_close": "exact"}}
# 035: #0 'a vanguard with the burst ability' = filter 8 58 (Burst marker rows); its granted row 1 nullifies 'cannot be hit'
# (their 464): no piece
OWN["G-CHB02/035"] = {0: {"from": "super:15498#0", "set": {"steps[2].selects[0].filter": 8, "steps[2].selects[0].filter_value": 58},
    "_note": "Super row 15498#0: GB2 Burst ACT [this into soul]: VG power 20000+ draw; 35000+ a burst vanguard (filter 8 = 58) "
             "gets row #1", "_close": "exact (the granted row is INEXACT)"}}
HIDDEN_OWN["G-CHB02/035"] = [None, {**TEXT_ROW, "_note": "row 1: drive check reveals a grade 3 [SB1]: an opponent's sentinel "
    "loses its 'cannot be hit' effects (text row)",
    "_close": "INEXACT: no row nullifies a sentinel's 'cannot be hit' effects (their 464)"}]
# 036 #2: becomes successful = event 947 (Success); 'if you put four' = cond 51 == 4 (as G-CHB01/003)
OWN["G-CHB02/036"] = {2: {"from": "super:15499#2",
    "set": {"triggers[0].event": 947, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0,
            **at("steps[2].conditions[0]", kind=51, zone=0, subject_value=0, count=4, count_compare=5)},
    "_note": "Super row 15499#2 on event 947 (this unit becomes successful): up to four drop cards to the deck bottom; four "
             "(cond 51 == 4) -> a rear-guard +4000, row #3 scheduled", "_close": "exact (test engine event 947)"}}
# 037 #0: 'if this unit is hit, it does not retire' (their 435): no piece
OWN["G-CHB02/037"] = {0: {**TEXT_ROW, "set": {"keyword": 0},
    "_close": "INEXACT: text only: no row for 'if this unit is hit, it does not retire' (their 435)"}}
# 042 #1: Honorary Professor = 467; 'a different card name from that card' (their filter 9 0x29810000) is not kept
OWN["G-CHB02/042"] = {1: {"from": "super:15505#1",
    "set": {"steps[0].selects[0].filter_value": HON_PROF, "steps[1].selects[0].filter_value": HON_PROF,
            "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0},
    "_note": "Super row 15505#1: [REST this] reveal an Honorary Professor from hand; search an Honorary Professor, hand, shuffle, "
             "discard 1, retire this at end of turn",
    "_close": "INEXACT: the searched card need not have a different name from the revealed one"}}
# 045 #0: their cond 369 count 4 = your turn -> 1011
OWN["G-CHB02/045"] = {0: {"from": "super:15508#0", "set": {**at("steps[0].conditions[0]", kind=1011, zone=0, count=0, count_compare=0)},
    "_note": "Super row 15508#0: your other Battle Sister placed on VC / RC (event 119 + part 169), your turn (1011): +2000 EOT",
    "_close": "exact"}}
# 050 #0: their cond 370 'no card was put into your damage zone this turn' = retail 332 (as G-CB04/028)
OWN["G-CHB02/050"] = {0: {"from": "super:15513#0",
    "set": {**at("steps[0].conditions[1]", kind=332, zone=0, count=0, count_compare=0)},
    "_note": "Super row 15513#0: GB1, retired from GC (event 47), no damage this turn (332): [SB1] draw", "_close": "exact"}}
# 059 #0: 'a card with the [Legion] ability' (their 0x27008000) = filter 909 (the card has a Legion ACT; gc1_live.c, installed)
OWN["G-CHB02/059"] = {0: {"from": "super:15522#0", "set": {"steps[1].selects[0].filter": 909, "steps[1].selects[0].filter_value": 1},
    "_note": "Super row 15522#0: [SB1] look at four, a card with a Legion ACT (filter 909) to hand, the rest to the drop zone",
    "_close": "exact (filter 909, gc1_live.c 10.6.198)"}}
# 066 / 069: their grant of CONT row 1 (924 'can attack from the back row') = retail action 21 until end of turn (as G-CB04/025);
# row 1 becomes a text row, row 2 (end-of-turn retire) stays
OWN["G-CHB02/066"] = {0: {"from": "super:15529#0", "set": {"steps[1].conditions[0].filter_value": HON_PROF,
                                                          "steps[1].effects[0].action": 21, "steps[1].effects[0].amount": 0},
    "_note": "Super row 15529#0: GB1 [SB1], Honorary Professor VG: back-row attack until end of turn (retail 21), retire it at "
             "the end of the turn (row #2)", "_close": "exact (as G-CB04/025)"}}
OWN["G-CHB02/069"] = {0: {"from": "super:15532#0",
    "set": {**at("steps[0].effects[0]", action=21, amount=0, cond_zone="0x20001", cond_kind=5, cond_filters=1, cond_filter=2,
                 cond_filter_value=HON_PROF)},
    "_note": "Super row 15532#0: placed on RC, may: back-row attack until end of turn (retail 21) if your vanguard has Honorary "
             "Professor (entry condition), retire it at the end of the turn (row #2)",
    "_close": "INEXACT: the Honorary Professor vanguard is checked once when it is placed, not continuously"}}
for _c, _k in (("G-CHB02/066", "15529"), ("G-CHB02/069", "15532")):
    HIDDEN_OWN[_c] = [None, {**TEXT_ROW, "_note": "row 1: their 924 CONT, replaced by action 21 on #0 (text row)", "_close": "exact"},
                      {"from": f"super:{_k}#2", "_note": "row 2: at the end of that turn, retire this unit", "_close": "exact"}]
# 019 / 061 #1 (0.1.6): [Stride] a G unit by an effect = g-engine piece C, gunits.c action 1968 (GU_STRIDE_EFFECT: the first chosen
# face-down G zone card strides on VC, no cost). Their 950 (target 0x1b0000, one select on 0x470003) -> 968 amount 0, as the
# template's stride_effect_keys; the template still FLAGS these rows ("numbers our cards never use: action 950", AUTO_KNOWN lacks
# it: reported to g-engine), so by hand. 019: Super ids -> ours (Cath Palug G-FC02/023 = 22173, Brahmananda G-CHB02/008 = 24258;
# Chatnoir = game BT13/020 1858 as is), Honorary Professor 749 -> our 467; its step 1 'if you strode' (their 0x29000000) neutral
OWN["G-CHB02/019"] = {0: {"from": "super:15390#0",
    "set": {"steps[0].costs[0].filter_value": HON_PROF, "steps[0].selects[0].filter_value": 22173,
            "steps[0].selects[0].filter2_value": 24258, "steps[0].effects[0].action": 1968, "steps[0].effects[0].amount": 0,
            **at("steps[1].conditions[0]", kind=0, zone=0, filters=0, filter=0, filter_value=0)},
    "_note": "Super row 15390#0: placed on VC by riding from Chatnoir (4, filter 1 = 1858) [discard a grade 3 Honorary Professor]: "
             "up to one face-down Cath Palug / Brahmananda strides on VC (968); then you cannot Stride this turn (311)",
    "_close": "INEXACT: the 'cannot Stride this turn' part follows even when no G card was chosen ('if you Strode' not checked)"}}
OWN["G-CHB02/061"] = {0: dict(FORERUNNER, _close="exact"),
                      1: {"from": "super:15524#1", "set": {"steps[1].effects[0].action": 1968, "steps[1].effects[0].amount": 0},
    "_note": "Super row 15524#1: ACT RC [four Dimensional Robo rear-guards into the soul], grade 3 Dimensional Robo VG: up to one "
             "face-down Dimensional Robo strides on VC (968)", "_close": "exact (gunits.c action 1968, test build)"}}
# 040 #1 / 070 #0: 'a SUCCESSFUL unit is retired from RC' (their 802 count 13 / 14). A retired unit has lost its Success marker row,
# so no piece checks 'successful'. 0.1.5 (2026-11-27, commander's 802 check): the importer's 1074 reads THIS card's previous
# position (gc1.c), not the retired unit's: right for 040 #1 (this unit is the one retired from RC: fires, 6 in 0.1.4 fights), but
# for 070 #0 (another unit retired) it held only by chance (21 / 660), so 070's condition is cleared (any of your units retired)
# 0.1.6: the current template flags both (802 13 / 14 'successful' = no mapping), so the rows are written here from the 0.1.5
# drafts (Super rows + the importer's remaps of then)
_e = {"from": "super:15503#1", "set": {"steps[0].conditions[2].filter_value": 425, "steps[0].conditions[0].kind": 7,
                                       "steps[0].conditions[0].zone": "0x470002", "steps[0].conditions[1].kind": 1074,
                                       "steps[0].conditions[1].count": 0, "steps[0].conditions[1].count_compare": 0},
      "_note": "Super row 15503#1: this unit retired from RC (1074), GB1 (face-up G cards), Bigbelly VG (425): search ..."}
_e["_close"] = ("INEXACT: any retire of this unit from RC counts (1074: previous position RC); 'successful' (their 802 count 13) and "
                "'by the effect of a card' are not checked (the Success marker row leaves with the unit)")
OWN.setdefault("G-CHB02/040", {})[1] = _e
_e = {"from": "super:15533#0", "_note": "Super row 15533#0: [SB1] your unit retired from RC: draw (1/turn)"}
_e["set"] = {"steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0,
             "steps[0].conditions[0].count_compare": 0}
_e["_close"] = ("INEXACT: any of your units retired from RC counts; 'successful' (their 802 count 14) is not checked (the Success "
                "marker row leaves with the unit)")
OWN.setdefault("G-CHB02/070", {})[0] = _e
# 009 Bigbelly (0.1.1): the importer appended its Success marker as row 3, the Super's own hidden rows are 3 (833, flagged), 4 (CONT
# 'if this unit is successful, +4000', granted by #1 to your units) and 5 (end of turn: draw + retire, scheduled by #2), so #1's
# grant of row 4 pointed past the end (vgsim IndexError). Rows by hand: 3 = text row (833), 4 = Super row 4 with its 812 'this unit
# is successful' as the importer maps it (kind 7 on this unit, filter 8 = 203), 5 = Super row 5, 6 = the Success marker; #0 grants 6.
HIDDEN_OWN["G-CHB02/009"] = [None, None, None,
    {**TEXT_ROW, "_note": "row 3: grade +1 while paying for Stride (text row)",
     "_close": "INEXACT: no row for 'grade +1 while paying the Stride cost' (gc1.c has +2 / +3 statuses 592 / 593, retail 206 = "
               "counts as grade N)"},
    {"from": "super:15380#4", "set": at("steps[0].conditions[0]", kind=7, zone="0x210000", filters=1, filter=8, filter_value=203,
                                         count=1, count_compare=1),
     "_note": "row 4 (given by #1 to your units): CONT VC / RC, this unit successful (marker keyword 203) -> +4000", "_close": "exact"},
    {"from": "super:15380#5", "_note": "row 5 (scheduled by #2): at the end of that turn, draw a card and retire that unit",
     "_close": "exact"},
    {"from": "D-BT05/039#1", "set": {"keyword": 203}, "_note": "row 6: successful (Success) marker row: keyword 203", "_close": "exact"}]
OWN["G-CHB02/009"] = {**OWN.get("G-CHB02/009", {}), 0: {**SUPER_DRAFT["G-CHB02/009"][0],
    "set": {**SUPER_DRAFT["G-CHB02/009"][0].get("set", {}), "steps[0].effects[0].amount": 6},
    "_note": "Super row 15380#0 Success 25000 (event 946 + filter 26): this unit gets the Success marker row #6 until end of turn "
             "+ gc1.c 949", "_close": "exact (test engine event 946 / action 1949)"}}
# 014 #1: 'if you have two heart cards' = kind 7 on your heart zone (0x360006) == 2 (their 733 is not ours)
OWN["G-CHB02/014"][1]["set"].update(at("steps[1].conditions[0]", kind=7, zone=HEART_ZONE, count=2, count_compare=5))
# 051 #2: the importer zeroed their first trigger pair and kept 'the oracle ability' in the second (filter 0 = coverage gap):
# one pair, filter 8 = 61
OWN["G-CHB02/051"] = {**OWN.get("G-CHB02/051", {}), 2: {"from": "super:15514#2",
    "set": {"triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": 61, "triggers[0].filter2": 0,
            "triggers[0].filter2_value": 0},
    "_note": "Super row 15514#2: your unit with the oracle ability (trigger filter 8 = 61) placed on VC, hand <= 4, [CB1 & this "
             "into soul]: draw", "_close": "exact"}}
# Keyword markers (as G-BT06): 'with the oracle / burst ability' (filter 8 = 61 / 58) reads the header keyword; rows that print
# GB as well got GB in that slot, so every card printing the keyword gets a no-effect marker
for _kw, _name, _nums in ((61, "Oracle", ("001", "005", "012", "013", "022", "023", "024", "025", "026", "028", "043", "047", "051")),
                          (58, "Burst", ("002", "007", "016", "017", "029", "030", "032", "033", "034", "035", "054", "055", "056"))):
    for _n in _nums:
        HIDDEN_OWN.setdefault(f"G-CHB02/{_n}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)", "_marker": True})


def _merge_hidden(hidden):
    """HIDDEN_OWN into the Super hidden rows. Lists are indexed by ROW number (None = keep the Super row there); HIDDEN lists start
    after the printed abilities, so row r goes to index r - printed (a gap gets a text row); marker rows go after everything."""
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

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
_merge_hidden(HIDDEN)


def _source_rows():
    """reprints of cards we already build (reprints.py): the source card's printed rows and hidden rows, as they are there
    (C3 builder A 2026-11-26, as G-RC01). Replaces any Super draft of the same card."""
    import reprints as rp
    drop = ("text", "text_jp", "_hand", "_hidden")
    for num, (folder, src_code) in rp.SOURCE.items():
        code, src = f"{rp.SET}/{num}", rp.source_spec(num)
        printed = [a for a in src["abilities"] if not a.get("_hidden") and a.get("text")]
        rest = [a for a in src["abilities"] if a not in printed]
        HAND[code] = {}
        for i, a in enumerate(printed):
            e = {k: v for k, v in a.items() if k not in drop}
            if not e.get("_placeholder"):
                e.pop("_todo", None)
            e["_source"] = f"{src_code} #{i} ({folder})"
            HAND[code][i] = e
        if rest:
            HIDDEN[code] = [{**{k: v for k, v in a.items() if k not in drop}, "_source": f"{src_code} hidden ({folder})"} for a in rest]
        else:
            HIDDEN.pop(code, None)


_source_rows()
STATS = {}

# Success marker rows (keyword 203) as kind 0 (commander 2026-11-26): a no-effect marker only filter 8 reads; kind 1 (the base
# D-BT05/039#1) made them CONT rows with a header keyword above 34
for _rows in HIDDEN.values():
    for _h in _rows:
        if isinstance(_h, dict) and (_h.get("set") or {}).get("keyword") == 203:
            _h["set"] = {**_h["set"], "kind": 0}

# g-gaps-5 2026-11-30 (Tristen in game: Great Nature units not retired at end of turn; vgsim hunt: the delayed rows never ran):
# action 65 `amount` = the ROW to schedule; these pointed one row short (a text row / an empty slot) after the importer's
# row shuffle. 066 / 069: the "end of that turn, retire this unit" row is #2; 009 / S06: "draw, retire that unit" is #5.
for _c, _i, _k, _v in (("G-CHB02/066", 0, "steps[2].effects[0].amount", 2), ("G-CHB02/069", 0, "steps[0].effects[1].amount", 2),
                       ("G-CHB02/009", 2, "steps[1].effects[1].amount", 5), ("G-CHB02/S06", 2, "steps[1].effects[1].amount", 5)):
    HAND[_c][_i] = {**HAND[_c][_i], "set": {**HAND[_c][_i]["set"], _k: _v}}

# g-gaps-6 2026-11-30: "your opponent chooses one of his or her ..." rows from the Super kept their chooser 1 + zone low 0xE.
# chooser 1 already makes the query the opponent's, and low 0xE flips it back (retail D-BT06/045: chooser 1 + 0x11000e =
# YOUR Prison), so these chose from the ability owner's side (vgsim: Chaos Breaker Crisis locked its own rear-guard).
# Retail writes it as chooser 1 + low 0x18 (BT01/035, BT03/002, DZ-BT02/039 ...). SP copies follow via make_sp.
# Forced test vgsim tests/test_g_gaps6_chooser_20261130.py.
HIDDEN["G-CHB02/016"][0] = {**HIDDEN["G-CHB02/016"][0], "set": {**HIDDEN["G-CHB02/016"][0].get("set", {}), "steps[0].selects[0].zone": "0x5f0018"}}
