"""Hand encodings for G-CB05 Generation Stride (Mar 2015) in mod vintage_g_cb05 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CB05/040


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


_CACHE = {}


def _sup_codes():
    import pickle
    import sys as _sys
    if "sup" in _CACHE:
        return _CACHE["sup"]
    _sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
    sup = pickle.load(open(Path(__file__).resolve().parents[3] / "tools" / "vgsim" / "cache" / "carddb_super.pkl", "rb"))
    _CACHE["sup"] = {c.id: c.code.upper() for c in sup["cards"].values()}
    return _CACHE["sup"]


def _our_ids():
    if "ours" in _CACHE:
        return _CACHE["ours"]
    out = _CACHE["ours"] = {}
    for sp in sorted(Path(__file__).resolve().parents[2].glob("g_*/cards/*/*.json")):
        s_ = json.loads(sp.read_text(encoding="utf-8"))
        out.setdefault(s_["code"].upper(), s_["id"])
    return out


def _part_alias_rows(set_code, their, ours, note):
    """C3 builder A 2026-11-27: Super rows flagged ONLY because their name part `their` has no Japanese twin of ours (the Super
    table's 'jp' for it is the Latin word, so import_super cannot match it): the raw Super row with every name-part filter value
    `their` set to `ours`. Rows with any other flag stay for hand work. A Super card id left in such a row is printed (the
    importer's silent id remaps do not run on flagged rows)."""
    import re as _re
    import sys as _sys
    here = Path(__file__).resolve().parent
    _sys.path.insert(0, str(here.parents[2] / "tools" / "donor_modtool"))
    import abilities as _ab
    rows = json.loads((here / "super_rows.json").read_text(encoding="utf-8"))
    out = {}
    for line in (here / "super_import_report.md").read_text(encoding="utf-8").splitlines():
        m = _re.match(rf"- ({_re.escape(set_code)}/\S+) #(\d+) [^:]*: (\d+#\d+): (.*)$", line)
        if not m or m.group(3) not in rows:
            continue
        reasons = [r.strip() for r in m.group(4).split(";") if r.strip()]
        if not reasons or not all(r.startswith(f"name part {their} ") for r in reasons):
            continue
        f = _ab.decode(bytes.fromhex(rows[m.group(3)]))
        sets = {}
        for k, v in f.items():
            if k.endswith("_value") and v == their and (f.get(k[:-len("_value")], 0) & 0xFFFF) in (2, 15):
                sets[k] = ours
            if k.endswith("_value") and isinstance(v, int) and 14000 <= v < 40000 and (f.get(k[:-len("_value")], 0) & 0xFFFF) in (1, 3):
                ours_id = _our_ids().get(_sup_codes().get(v, ""))      # a Super card id -> ours by card code (as import_super)
                if ours_id is None:
                    print(f"  part alias {m.group(1)} #{m.group(2)}: card id {v} at {k} has no card of ours - check by hand")
                else:
                    sets[k] = ours_id
        out.setdefault(m.group(1), {})[int(m.group(2))] = {"from": f"super:{m.group(3)}", "set": sets, "_close": "exact",
            "_note": f"Super row {m.group(3)} with their name part {their} -> ours {ours} ({note})"}
    return out


for _c, _e in _part_alias_rows("G-CB05", 774, 506, "Chouchou").items():
    OWN.setdefault(_c, {}).update(_e)

# ---- G-CB05 hand rows (C3 builder A, 2026-11-27) -----------------------------------------------------------------------------
CHOUCHOU, RAINDEAR, PRISM = 506, 478, 101
_E = lambda s, e, **v: at(f"steps[{s}].effects[{e}]", **v)            # noqa: E731
_YOUR_TURN = lambda slot: at(slot, kind=1011, zone=0, count=0, count_compare=0)   # their 369 count 4 = during your turn  # noqa: E731
# 012 #1: in harmony = filter 8 147 (as G-CB03); 'if this unit is on VC' (their 0x2000002) = condition 254 (the card is a vanguard)
OWN["G-CB05/012"] = {1: {"from": "super:16558#1",
    "set": at("steps[1].conditions[1]", kind=254, filters=0, filter=0, filter_value=0),
    "_note": "Super row 16558#1: CONT VC / RC GB2, in harmony (filter 8 = 147): +5000; and on VC (254): +1 critical",
    "_close": "exact (Harmony pieces as G-CB03; g-engine's Harmony recheck pending)"}}
# 018 #2 (drop zone): their sub-event 21 'your rear-guard put into your deck' = gbt01.c event 913; your turn = 1011; own id
OWN.setdefault("G-CB05/018", {}).update({2: {"from": "super:16565#2",
    "set": {"triggers[0].event": 913, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, **_YOUR_TURN("steps[0].conditions[0]"), "steps[0].costs[1].filter_value": 24568},
    "_note": "Super row 16565#2 on event 913 (your rear-guard into your deck), your turn [CB1 + another Tino to the deck bottom]: "
             "this card to hand", "_close": "exact (gbt01.c event 913)"}})
# 026 #1: sub-event 23 'your other rear-guard put into your deck' = 913 + 0x103; your turn
OWN.setdefault("G-CB05/026", {}).update({1: {"from": "super:16574#1",
    "set": {"triggers[0].event": "0x1030391", "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, **_YOUR_TURN("steps[0].conditions[0]")},
    "_note": "Super row 16574#1: GB1 1/turn, your other rear-guard into your deck (913 + 0x103), your turn: a unit +4000 EOT",
    "_close": "exact (gbt01.c event 913 + 0x103)"}})
# 038 #0: your other rear-guard returned to hand (event 124), your turn
OWN["G-CB05/038"] = {0: {"from": "super:16588#0", "set": _YOUR_TURN("steps[0].conditions[0]"),
    "_note": "Super row 16588#0: your other rear-guard returned to hand (event 124), your turn: +2000 EOT", "_close": "exact"}}
# 031 #0: their 905 step dropped; 'call it to RC in the same column as this unit' = place 3; Chouchou = 506
OWN["G-CB05/031"] = {0: {"from": "super:16580#0",
    "set": {"steps[0].conditions[0].filter_value": CHOUCHOU, "steps[0].effects_count": 0,
            "steps[1].selects[0].filter_value": CHOUCHOU, "steps[1].selects[0].place": 3},
    "clear": ["steps[0].effects[0]"],
    "_note": "Super row 16580#0: GB1 placed on RC, Chouchou VG [SB1]: up to one Chouchou from hand to an RC in this unit's column "
             "(place 3)", "_close": "exact"}}
# 047 #0: 'another unit placed on RC due to the effect of your card' = event 220; their 802 count 10 cleared
OWN["G-CB05/047"] = {0: {"from": "super:16597#0", "set": at("steps[0].conditions[0]", kind=0, zone=0, count=0, count_compare=0),
    "_note": "Super row 16597#0 on event 220 (your other unit placed on RC by a card's ability): +2000 EOT",
    "_close": "exact (retail event 220: 'a card's ability' = any card; an opponent's card placing your unit counts too, rare)"}}
# 040 #1: their 905 dropped; 'an open RC in the same column' = place 3
OWN["G-CB05/040"] = {1: {"from": "super:16590#1",
    "set": {"steps[0].effects_count": 1, "steps[1].selects[0].place": 3}, "clear": ["steps[0].effects[1]"],
    "_note": "Super row 16590#1: GB1 placed on RC [CB1]: up to one other rear-guard to hand, up to one hand card to an RC in this "
             "unit's column (place 3)", "_close": "INEXACT: place 3 offers the same column's RCs, the open one is not enforced"}}
# 032 #0 / 043 #0: their 808 subject 28 'if you returned it'. NOT condition 45 (= this ability CALLED a card) and not 159 (a
# paid cost counts as 'chosen'): 032 = 'you have a PR♥ISM rear-guard' (kind 5, filter 2) as an entry condition, then the
# 'choose one' always returns it, so the draw follows; 043 = the return as the cost (type 26 zone 0x210000 = this card, as
# EB02/016 Raindear's return cost), the +3000 after it
OWN["G-CB05/032"] = {0: {"from": "super:16581#0",
    "entries": {"steps[0].conditions[1]": "DZ-BT07/045#1:steps[0].conditions[2]"},
    "set": {"steps[0].selects[0].filter_value": PRISM, "steps[0].conditions_count": 2,
            **at("steps[0].conditions[1]", kind=5, zone="0x30001", count=1, count_compare=0, filters=1, filter=2,
                 filter_value=PRISM),
            "steps[1].conditions_count": 0},
    "clear": ["steps[1].conditions[0]"],
    "_note": "Super row 16581#0: GB1, returned to hand from RC (288) during your battle phase (152), you have a PR♥ISM rear-guard "
             "[CB1]: that PR♥ISM rear-guard to hand; draw", "_close": "exact"}}
OWN["G-CB05/043"] = {0: {"from": "super:16593#0",
    "entries": {"steps[0].costs[0]": "EB02/016#0:steps[0].costs[0]"},
    "set": {"flags": "0x10000", "steps[0].conditions[0].filter_value": RAINDEAR, "steps[0].costs_count": 1,
            **at("steps[0].costs[0]", cost="0x1001a", zone="0x210000", filters=0, filter=0, filter_value=0),
            "steps[0].selects_count": 0, "steps[0].effects_count": 0, "steps[1].conditions_count": 0},
    "clear": ["steps[0].selects[0]", "steps[0].effects[0]", "steps[1].conditions[0]"],
    "_note": "Super row 16593#0: RC, drive check reveals a grade 3, Raindear VG (478): may [return this unit to hand] (cost 26 "
             "on this card); then up to two units +3000 EOT", "_close": "exact"}}
# 016 #0 (0.1.2): 'a "Super Idol, Riviere" on your VC or in your soul': their VC zone 0x20001 is the vanguard only, so a Riviere
# that became the heart under a G unit did not count; 0x360006 = any card on the VC circle, heart too (as G-BT12/050 #0)
OWN["G-CB05/016"] = {0: {"from": "super:16563#0", "set": {"steps[0].conditions[0].zone": "0x360006"},
    "_note": "Super row 16563#0: attacks a vanguard, Super Idol, Riviere on the VC circle (heart too, 0x360006) OR in the soul: "
             "+2000 EOB and the hit row (CC1 / SC1)", "_close": "exact"}}
# 034 B / W (not in the Super pool): returned to hand from RC [CB1]: SC1 + draw = G-RC01/045 Karen's row (pr06 MB/048: event 288)
# with CB1 only and SC1 before the draw
_karen = None
for _sp in (Path(__file__).resolve().parents[2] / "pr06_vintage_promos" / "cards").glob("*/*.json"):
    _s = json.loads(_sp.read_text(encoding="utf-8"))
    if _s.get("code") == "MB/048":
        _karen = _s["abilities"][0]
for _c in ("G-CB05/034B", "G-CB05/034W"):
    OWN[_c] = {0: {"from": _karen["from"], "entries": {"steps[0].effects[0]": SC, "steps[0].effects[1]": DRAW},
        "set": {**{k: v for k, v in (_karen.get("set") or {}).items()}, "steps[0].costs_count": 1, "steps[0].effects_count": 2,
                **_E(0, 0, target=1, amount=1), **_E(0, 1, target=1, amount=1)},
        "clear": ["steps[0].costs[1]"],
        "_note": f"{_karen['from']} (MB/048 Karen: returned to hand from RC, event 288) with [CB1] only: SC1, draw",
        "_close": "exact"}}
# no piece yet -> text rows with labels (g-engine list in the note)
_TEXT = {"G-CB05/001": (1, "return any number of any players' cards (any circle but VC) to hand, +5000 per card, draw at 5+ (their 912 / 905 / 808 counts)"),
         "G-CB05/003": (1, "return a rear-guard, search a card into the soul, then as many rear-guards as Coral soul cards (their 905 count)"),
         "G-CB05/005": (1, "put up to two rear-guards per face-up G-zone card to the deck bottom, draw as many (their 905 counts)"),
         "G-CB05/013B": (0, "reveal two or more same-name Duo cards, ride a grade 3 Duo from the deck as REST (no row; not in the Super pool)"),
         "G-CB05/013W": (0, "reveal two or more same-name Duo cards, ride a grade 3 Duo from the deck as REST (no row; not in the Super pool)"),
         "G-CB05/015": (1, "look at as many cards as your units with the harmony ability (their 938 count)"),
         "G-CB05/020B": (1, "reveal two hand cards, the opponent chooses one, search the same name (no row; not in the Super pool)"),
         "G-CB05/020W": (1, "reveal two hand cards, the opponent chooses one, search the same name (no row; not in the Super pool)"),
         "G-CB05/028B": (0, "ACT from hand: return a Duo rear-guard, search the same name (no row; not in the Super pool)"),
         "G-CB05/028W": (0, "ACT from hand: return a Duo rear-guard, search the same name (no row; not in the Super pool)")}
for _c, (_i, _why) in _TEXT.items():
    OWN.setdefault(_c, {})[_i] = {**TEXT_ROW, "_close": f"INEXACT: text only: {_why}"}
# 0.1.4 (template re-import, 2026-11-27): 004 #1 / 008 #1 now come from the template (g-engine data extensions: numbers 963 / 959),
# so they are no longer text rows here.
# 007 #1: their 950 'Stride the chosen G card' = piece C (gunits.c 968); the template maps it (and the heart condition 0x360006,
# filter 913 IS on step 2) but still flags the row (AUTO_KNOWN lacks 950: reported), so the Super row is taken here with those
# remaps (_with_remaps). Their 921 'loses all of its AUTO' (step 2 effect 1) has no piece: dropped
OWN.setdefault("G-CB05/007", {})[1] = {"from": "super:16553#1", "set": {"steps[2].effects_count": 1}, "clear": ["steps[2].effects[1]"],
    "_note": "Super row 16553#1: LB4, end of the battle it attacked, Duo heart [CB1 + three same-name hand cards]: this G unit to the "
             "G zone face up (207), a face-down Reit strides as STAND (968), it gets drive -1 (913 IS on the strided card)",
    "_close": "INEXACT: 'and loses all of its AUTO' is left out (their 921: no piece)"}
# 049 #0: 913 IS cannot hold the searched card (it moves deck -> hand, and the game purges moved cards from list 0, the template's
# own rule), and their ride select used action 29 (call) on mode 0xc: step 1 = a Mermaid Idol, Riviere (19121) from hand ridden as
# STAND (retail 132, as G-BT12/051); the list-0 condition dropped
OWN.setdefault("G-CB05/049", {})[0] = {"from": "super:16599#0",
    "set": {"steps[1].conditions_count": 0, "steps[1].selects[0].filter": 1, "steps[1].selects[0].filter_value": 19121,
            "steps[1].effects[0].action": 132},
    "clear": ["steps[1].conditions[0]", "steps[1].conditions[1]"],
    "_note": "Super row 16599#0: ACT VC [a Bermuda Triangle Cadet, Riviere RC into the soul]: search a Mermaid / Super Idol, "
             "Riviere to hand, shuffle; then up to one Mermaid Idol, Riviere from hand rides as STAND (132)",
    "_close": "INEXACT: any Mermaid Idol, Riviere in hand may be ridden (not only the one just searched; also after a Super Idol search)"}
# 050 #0: their step 2 'if you chose a Coral' (0x29000000) comes after step 1's CC select overwrote list 0. Step 1 already checks the
# chosen unit for Coral (list 0 still holds step 0's pick there): the 'hand card into the soul' moves into step 1 as its second
# select (0x1c0000; retail BT03/026 #1 step 1: a hand card into the soul), step 2 dropped
OWN.setdefault("G-CB05/050", {})[0] = {"from": "super:16714#0",
    "entries": {"steps[1].selects[1]": "BT03/026#1:steps[1].selects[0]", "steps[1].effects[2]": "BT03/026#1:steps[1].effects[0]"},
    "set": {"steps": 2, "steps[1].selects_count": 2, "steps[1].effects_count": 3, "steps[1].effects[2].target": "0x1c0000"},
    "_note": "Super row 16714#0: returned to hand from RC [a hand card not named Lauroca into the soul]: a unit +3000 EOT; if that "
             "unit has Coral (list 0 at step 1): CC1, draw, a hand card into the soul (second select)",
    "_close": "INEXACT: the card put into the soul is chosen before the draw (one step)"}
# hidden rows the Super flagged: 002 row 2 (their 924 'attack from the back row' granted) and 009 row 4 (their 0x2b000002)
HIDDEN_OWN["G-CB05/002"] = [None, None, {**TEXT_ROW, "_note": "row 2: their 924 CONT (text row)",
    "_close": "INEXACT: the granted 'can attack from the back row' row (their 924) is a text row"}]
HIDDEN_OWN["G-CB05/009"] = [None, None, None, None, {**TEXT_ROW, "_note": "row 4: their 0x2b000002 row (text row)",
    "_close": "INEXACT: the granted row (their filter 9 0x2b000002) is a text row"}]

# g-gaps 2026-11-30 (helper h-misc, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_cb05_20261129.py;
# report bench_ggaps/rows/g_cb05_prismatic_divas_report.md). 013B / 013W / S49B / S49W (Priani) held: zone low 0x1f on the hand unproven in the exe.
import g_gaps_rows as _GH   # noqa: E402
_GH_SKIP = set()   # g-gaps-7 2026-11-30: Priani 013B (+013W / S49B / S49W) proven (exe build_card_query 0x1400b9740 runs zone low 0x1f on any zone high)
_GH_ONLY = ''
for _c, _e in _GH.ROWS.items():
    if _GH_ONLY and not _c.startswith(_GH_ONLY):
        continue
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GH_SKIP})
for _t, _b in getattr(_GH, "TWINS", {}).items():
    if _b in _GH.ROWS and (not _GH_ONLY or _b.startswith(_GH_ONLY)):
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GH.ROWS[_b].items() if f"{_b}#{_i}" not in _GH_SKIP})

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

# card-fixer 2026-12-02 (vgsim-lead, test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as user bug 4 (Pulsar).
for _c, _i, _paths in (
        ('G-CB05/S44', 1, ['steps[0].effects[0].action', 'steps[0].effects[1].action']),
        ):
    if _c in HAND and _i in HAND[_c]:
        _e = HAND[_c][_i]
        HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}
    else:
        print(f"card-fixer action 18 -> 88: {_c} #{_i} is not hand-encoded here (make_sp / base carries it)")
