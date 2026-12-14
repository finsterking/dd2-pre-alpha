"""Hand encodings for G-BT12 Generation Stride (Mar 2015) in mod vintage_g_bt12 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT12/040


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

# ---- G-BT12 hand rows (C3 builder A, 2026-11-27) -----------------------------------------------------------------------------
_E = lambda s, e, **v: at(f"steps[{s}].effects[{e}]", **v)            # noqa: E731
_YT = lambda slot: at(slot, kind=1011, zone=0, count=0, count_compare=0)   # their 369 count 4 = during your turn  # noqa: E731
_NOC = lambda slot: at(slot, kind=0, zone=0, subject=0, subject_value=0, count=0, count_compare=0)   # noqa: E731
# 'during your turn' (their 369 count 4) rows; 302 = a dominated unit attacks (known event); per-count CONT power = gc1.c 918 as the
# importer maps their 912 (stat 1, per 1, the cond block's zone counted)
OWN["G-BT12/018"] = {1: {"from": "super:16820#1", "set": _YT("steps[0].conditions[1]"),
    "_note": "Super row 16820#1: CONT RC Thunderstrike 5 (bind >= 5), your turn: +9000 and the ACT row #2 (363)",
    "_close": "exact (the granted ACT row #2 is INEXACT)"}}
OWN["G-BT12/026"] = {1: {"from": "super:16828#1",
    "set": {**_YT("steps[0].conditions[2]"), **_E(0, 0, action=918, amount=1, cond_kind=0)},
    "_note": "Super row 16828#1: CONT RC GB2 Oracle, your turn: +1000 per hand card (gc1.c 918 on cond zone 0x40001)",
    "_close": "exact (test engine action 918)"}}
OWN["G-BT12/087"] = {0: {"from": "super:16888#0",
    "set": {**_YT("steps[0].conditions[0]"), **_E(0, 0, action=918, amount=1, cond_kind=0)},
    "_note": "Super row 16888#0: CONT VC / RC, your turn: +1000 per face-up G-zone card (918 on cond zone 0x470002)",
    "_close": "exact (test engine action 918)"}}
OWN["G-BT12/070"] = {1: {"from": "super:16872#1", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16872#1: CONT RC GB1, your turn, opponent's bind zone >= 2: +5000", "_close": "exact"}}
OWN["G-BT12/035"] = {0: {"from": "super:16837#0",
    "set": {**_YT("steps[0].conditions[0]"), "flags": "0x10001", "steps[0].effects_count": 1}, "clear": ["steps[0].effects[1]"],
    "_note": "Super row 16837#0: a dominated unit attacks (302), your turn [discard 1]: draw; 'loses this ability' = once per turn",
    "_close": "exact"}}
OWN["G-BT12/036"] = {1: {"from": "super:16838#1", "set": _YT("steps[0].conditions[0]"),
    "_note": "Super row 16838#1: GB1 1/turn, a dominated unit attacks (302), your turn: a face-down bind card may go to the soul; "
             "if so +5000", "_close": "exact"}}
OWN["G-BT12/016"] = {1: {"from": "super:16818#1",
    "set": {**_YT("steps[0].conditions[0]"), "steps[0].selects[0].zone": "0x90003", "steps[0].selects[0].filters": 0,
            "steps[0].selects[0].filter": 0, "steps[0].selects[0].filter_value": 0},
    "_note": "Super row 16818#1: GB1 1/turn [CB1] a dominated unit attacks (302), your turn: a face-down bind card (0x90003) may go "
             "to hand; if so +10000", "_close": "exact"}}
# 065 #0 / 067 #1: 'retired from RC for the effect or cost of your card' (their 802 count 9) has no piece: any retire from RC
OWN["G-BT12/065"] = {0: {"from": "super:16867#0",
    "set": {"keyword": 15, **_NOC("steps[0].conditions[0]"), **_YT("steps[0].conditions[0]"), **_NOC("steps[0].conditions[1]")},
    "_note": "Super row 16867#0: GB1, this unit from RC to the drop zone (144) during your turn: two units +3000",
    "_close": "INEXACT: any retire from RC counts, not only one by your card's effect or cost"}}
OWN["G-BT12/067"] = {1: {"from": "super:16869#1", "set": _NOC("steps[0].conditions[1]"),
    "_note": "Super row 16869#1: GB1 Ritual 3 [this card into soul] this unit from RC to the drop zone (144): look at the top card, "
             "call it or ...", "_close": "INEXACT: any retire from RC counts, not only one by your ritual card's effect or cost"}}
# Bloom (095 / 099 / 103): their sub-event 16 'your other unit with this card's name placed on RC or GC' = event 64 + filter 1 own id
# (as G-BT06's Bloom); GB1 = keyword 15
for _n, _i, _k, _id in (("095", 1, "16896#1", 24845), ("099", 1, "16900#1", 24849), ("103", 0, "16904#0", 24853)):
    OWN.setdefault(f"G-BT12/{_n}", {})[_i] = {"from": f"super:{_k}",
        "set": {"keyword": 15, "triggers[0].event": 64, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 1,
                "triggers[0].filter_value": _id, **_NOC("steps[0].conditions[0]")},
        "_note": f"Super row {_k}: Bloom GB1, your other unit with this card's name placed on RC (event 64 + filter 1 own id)",
        "_close": "INEXACT: a same-name unit placed on GC does not trigger it (event 64 = RC)"}
# 051 #1: 'ride it as STAND' from the deck: the Super row has action 29 (call as REST) on its mode-0xc select (check_refs: a call
# without a circle); retail ride = action 132 on mode 0xc (DZ-BT02/016 #1). Ichibyoshi / Tsukuyomi ids = the game's BT03 cards
OWN["G-BT12/051"] = {1: {"from": "super:16853#1", "set": {"steps[0].effects[0].action": 132},
    "_note": "Super row 16853#1: ACT hand [discard this] Ichibyoshi (BT03/038) VG: up to one Tsukuyomi (BT03/071) from the deck, "
             "ride it as STAND (132), shuffle", "_close": "exact"}}
# 050 #0: 'a card with Tsukuyomi on your VC or in your soul' when discarded for a Stride: their VC zone 0x20001 is the vanguard only
# (the G unit after the Stride), so it never held (vgsim 729 / 729 cancelled); 0x360006 = any card on the VC circle, the heart too
# (exe query zone 14, as 'if you have a heart card with X'). Their OR join (count_compare high 2 on condition 0) kept
OWN["G-BT12/050"] = {0: {"from": "super:16852#0",
    "set": {"steps[0].conditions[0].filter_value": 427, "steps[0].conditions[1].filter_value": 427,
            "steps[0].conditions[0].zone": "0x360006"},
    "_note": "Super row 16852#0: discarded for the Stride cost (187), a Tsukuyomi card on the VC circle (heart included, 0x360006) "
             "OR in the soul: draw, a Noble unit +5000 and the hit row EOT", "_close": "exact"}}
# 088 #0: their 914 = retail action 281 amount 0 (opponent cannot call grade 0 from hand to GC, as G-BT07/040); Xuxin = our id
OWN["G-BT12/088"] = {0: {"from": "super:16889#0",
    "set": {"steps[1].conditions[0].filter_value": 24842, **_E(1, 0, action=281, amount=0)},
    "_note": "Super row 16889#0: [CB1] attacks: +4000 EOB; boosted by Steam Gunner, Xuxin: retail 281 amount 0 on the opponent EOB",
    "_close": "exact"}}
# 004 #2: their 914 = retail 281 amount 0; their 935 'cannot call G guardians' has no piece; GB3 as a condition (keyword slot = Oracle)
OWN["G-BT12/004"] = {**OWN.get("G-BT12/004", {}), 2: {"from": "super:16806#2",
    "set": {**at("steps[0].conditions[0]", kind=7, zone="0x470002", count=3, count_compare=1),
            **_E(0, 0, action=281, amount=0, amount2=0, duration=1), "steps[0].effects_count": 1},
    "clear": ["steps[0].effects[1]"],
    "_note": "Super row 16806#2: ACT VC 1/turn GB3 (3 face-up G-zone cards) Oracle: the opponent cannot call grade 0 from hand to GC "
             "this turn (281)", "_close": "INEXACT: 'cannot call G guardians' is left out (their 935)"}}
# no piece yet -> text rows with labels (g-engine list in the note). 0.1.3 (template re-import 2026-11-27): 017 #1 / 080 #0
# come from the template now (g-engine's per-count data: numbers 963 / 959), no longer text rows
_TEXT = {"G-BT12/001": (1, "discard any number, +3000 per card discarded, 2+ -> more (their 912 / 808 counts)"),
         "G-BT12/003": (1, "look at as many cards as your Battle Sister rear-guards (their 938 count)"),
         "G-BT12/005": (1, "two triggers (a sentinel / G guardian placed on the opponent's GC, or the attack hits) and a per-count search"),
         "G-BT12/010": (1, "gets the card names of all soul cards, searches face-up G cards + 1 (their 905 / 909)"),
         "G-BT12/011": (0, "call a card with the same name as any of your units from the top seven (no row for 'same name as any')"),
         "G-BT12/014": (0, "reveal until two grade 1 cards (their earlier-step card)"),
         "G-BT12/018": (0, "when attacked or chosen by an opponent's card effect (their sub-event marker)"),
         "G-BT12/020": (1, "any number of the opponent's rear-guards with a grade sum <= your bind zone count (their 905)"),
         "G-BT12/022": (0, "bind the top card face up; if Zodiac Time Beast, a rear-guard with grade <= it (their 905)"),
         "G-BT12/023": (1, "reveal as many cards as your Maiden of cards (their 905 / 938 counts)"),
         "G-BT12/043": (0, "the opponent's ... (their 808 subject 41 'none put')"),
         "G-BT12/044": (0, "when this card is bound face up not from your deck (their 0x28000003)"),
         "G-BT12/046": (1, "when this unit is put face up into your G zone, turn it face down (their sub-event 18)"),
         "G-BT12/048": (2, "'if you have other units with the same name as that unit' (their 0x2000080)"),
         "G-BT12/066": (0, "an alternative Stride cost paid with this unit (their 936)"),
         "G-BT12/074": (0, "not in the Super pool: opponent discards when your hand is smaller (no row)"),
         "G-BT12/082": (1, "'if your opponent could not bind' (their 808 subject 49)"),
         "G-BT12/104": (0, "when your opponent shuffles their deck by their own card's effect (their sub-event 17)")}
for _c, (_i, _why) in _TEXT.items():
    OWN.setdefault(_c, {})[_i] = {**TEXT_ROW, "_close": f"INEXACT: text only: {_why}"}
for _c, _r, _why in (("G-BT12/009", 3, "their 905 / 808 41 row"), ("G-BT12/010", 2, "their 902 row"),
                     ("G-BT12/018", 2, "their 924 row (the ACT 'battle that RC too')"), ("G-BT12/021", 1, "their 938 row"),
                     ("G-BT12/045", 2, "their 905 row")):
    HIDDEN_OWN.setdefault(_c, [])
    _rows = [None] * _r + [{**TEXT_ROW, "_note": f"row {_r}: {_why} (text row)", "_close": f"INEXACT: granted row is a text row ({_why})"}]
    HIDDEN_OWN[_c] = _rows

# g-gaps 2026-11-30 (helper h-bt1x, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_bt12_20261129.py;
# report bench_ggaps/rows/g_bt12_dragon_kings_awakening_report.md). 
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = set()
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GG_UNPROVEN})
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GG.ROWS[_b].items() if f"{_b}#{_i}" not in _GG_UNPROVEN})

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
STATS = {}

# 2026-12-01 card-fixer, user bug 6 (SPARKING "if the G unit has the thunderstrike ability" never true): filter 8 value 64 needs a
# row of the unit with header keyword 64, but this G unit's Thunderstrike row carried keyword 31 (GB3) only (the shared GB rule
# moved its GB into the header). A hidden kind-0 marker would not count (filter 8 reads printed + granted rows only). So the
# Thunderstrike row itself gets keyword 64 (no gate: 64 is opened as keyword 0) and its GB3 becomes the step condition again:
# face-up G zone cards (0x470002) >= 2, the G unit on VC being the third (this row only works from VC).
for _c, _i in (('G-BT12/006', 2), ('G-BT12/S04', 2)):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), "keyword": 64, "steps[0].conditions[0].zone": "0x470002",
                                   "steps[0].conditions[0].kind": 7, "steps[0].conditions[0].count": 2,
                                   "steps[0].conditions[0].count_compare": 1},
                   "_note": _e.get("_note", "") + "; Thunderstrike row: header keyword 64, GB3 as face-up G zone >= 2 (user bug 6)",
                   "_close": "exact (GB3 = the G unit on VC + 2 face-up G zone cards)"}

# 2026-12-01 card-fixer, user bug 4 (Pulsar, Spearhead Unicorn: the granted AUTO was an empty text row): #0's grant (Super e1 =
# action 88 amount 1 on this unit, while the CONT holds) back, and hidden row 1 = the Super's granted AUTO (super:16823#1: event
# 12 when this unit attacks a vanguard, CB1, look at N, call up to one <<Zodiac Time Beast>> (race 34, filter 7) with another name
# (0x1a005d) to RC, the rest to the bottom). Its "N = your <<Zodiac Time Beast>> units" was the Super's 938 count stash: rewritten
# in the proven G-CB05/015 Eleanor shape = step 1 condition kind 7 >= 1 on your units with race 34 + look at gc1.c number 959
# (958 + step: the step's condition 0 selector count, g-engine P1).
_e = HAND["G-BT12/021"][0]
HAND["G-BT12/021"][0] = {k: v for k, v in _e.items() if k != "clear"}
HAND["G-BT12/021"][0]["_note"] = _e.get("_note", "") + "; e1 = action 88 grant of row 1 (user bug 4)"
HAND["G-BT12/021"][0]["_close"] = "exact (granted AUTO = row 1)"
HIDDEN["G-BT12/021"] = [{
    "from": "super:16823#1",
    "clear": ["steps[0].effects[0]"],
    "set": {"steps[0].effects_count": 0,
            "steps[1].conditions_count": 1, "steps[1].conditions[0].zone": "0x10001", "steps[1].conditions[0].filters": 1,
            "steps[1].conditions[0].filter": 7, "steps[1].conditions[0].filter_value": 127, "steps[1].conditions[0].kind": 7,
            "steps[1].conditions[0].count": 1, "steps[1].conditions[0].count_compare": 1,
            "steps[1].effects[0].target_number": 959},
    "_note": "granted AUTO (Super 16823#1): CB1, look at as many as your Zodiac Time Beast units (959 = step 1 condition 0 "
             "count, Eleanor shape), call up to one other-named ZTB, rest to the bottom (user bug 4)",
    "_close": "exact (test engine: number 959)"}]
# card-fixer 2026-12-04 (commander: confirmed G bugs): "at the end of the battle that ... attacked, if the attack did not hit" =
# gc1.c condition 1077 (this battle's attack did not hit, ~46 G rows: g_bt09 069, g_tcb02); the import's 250 = "your vanguard's
# attack has not hit THIS TURN" (a rear-guard Sigma never stood after an earlier vanguard hit). Events 123 / 129 kept (end of battle)
for _c in ("G-BT12/007", "G-BT12/077"):
    HAND[_c][1] = {**HAND[_c][1], "set": {**HAND[_c][1].get("set", {}), "steps[0].conditions[0].kind": 1077}}
