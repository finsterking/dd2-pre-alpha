"""Hand encodings for G-CB06 Generation Stride (Mar 2015) in mod vintage_g_cb06 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CB06/040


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

# ---- G-CB06 hand rows (C3 builder A, 2026-11-27) -----------------------------------------------------------------------------
STAR_VADER, DELETOR = 217, 406      # our parts (the Super's 546 / 691; the importer remaps the filter values)
_T = lambda t, ev: {f"triggers[{t}].event": ev, f"triggers[{t}].grade": 0, f"triggers[{t}].filters": 0,   # noqa: E731
                    f"triggers[{t}].filter": 0, f"triggers[{t}].filter_value": 0}
# 027 / 029: map_833 'may be discarded as a grade 3 while paying the cost of a <Star-vader / Deletor> G unit for Stride' (their 833
# amount 3 amount2 1, replace filter = the G unit's name part): retail 206 at the absolute grade 3 with the vanguard condition; the
# G-unit name limit has no piece (retail 206 has none)
for _n, _k, _p, _w in (("027", "16995#0", STAR_VADER, "Star-vader"), ("029", "16997#0", DELETOR, "Deletor")):
    OWN.setdefault(f"G-CB06/{_n}", {})[0] = {"from": f"super:{_k}",
        "entries": {"steps[0].effects[0]": "DZ-SS02/009#0:steps[0].effects[0]"},
        # card-fixer 2026-12-06 (alpha B9): 206 has no name test; our 1973 (gc1.c status 624) = only a G unit with part _p
        "set": {"steps[0].conditions[0].zone": "0x20001", "steps[0].effects[0].amount": 3, "steps[0].effects[0].action": 1973,
                "steps[0].effects[0].replace": 2, "steps[0].effects[0].replace_value": _p},
        "_note": f"Super row {_k}: CONT hand, a {_w} vanguard (part {_p}): counts as grade 3 for the Stride cost of a {_w} G unit "
                 "(our 1973 amount 3)",
        "_close": "exact"}
# 009 #0: 'placed on RC or unlocked' (their event 499 sub-event 0) = two triggers: 2 (placed on RC) + 231 (this card unlocked during
# your turn; the end-phase unlock fires it too, as in the exe: vgsim fixed 2026-11-27 after g-engine's RE)
OWN.setdefault("G-CB06/009", {})[0] = {"from": "super:16977#0", "set": {"triggers[0].join": 2, **_T(0, 2), **_T(1, 231)},
    "_note": "Super row 16977#0: placed on RC (2) or unlocked during your turn (231), Messiah VG: +2000 EOT",
    "_close": "INEXACT: 231 = this card unlocked during your turn: an unlock in your opponent's turn does not trigger it"}
# 012 #0: event 231 (this card unlocked during your turn); their 1330 'by your vanguard's effect or during your end phase' cleared
OWN.setdefault("G-CB06/012", {})[0] = {"from": "super:16980#0", "set": {"steps[0].conditions_count": 0},
    "clear": ["steps[0].conditions[0]"],
    "_note": "Super row 16980#0: this card unlocked during your turn (231) [SB1]: draw, CC1",
    "_close": "INEXACT: any unlock during your turn counts, not only by your vanguard or in your end phase (their 1330)"}
# 035 #0: their 557 (phase == 6) on event 242 (your opponent's card unlocked) = your opponent's end phase: 1002 subject 6 / 2 (as
# G-CHB02/011's 'opponent's end phase')
# 0.1.2: the importer turned their 382 (condition 1) into 1011 'during your turn', which never holds with 'your opponent's end
# phase' (0 / 34 in 0.1.1 fights): neutral. Their 163 'if it is retired' (step 1, unknown to vgsim) = 59 (this ability's
# results hold a Retreat)
OWN.setdefault("G-CB06/035", {})[0] = {"from": "super:17003#0",
    "set": {**at("steps[0].conditions[0]", kind=1002, zone=0, subject=6, subject_value=2, count=0, count_compare=0),
            **at("steps[0].conditions[1]", kind=0, zone=0, count=0, count_compare=0),
            **at("steps[1].conditions[0]", kind=59, zone=0, count=0, count_compare=0)},
    "_note": "Super row 17003#0: your opponent's locked card unlocked (242) in their end phase (1002 6 / 2), Star-vader VG "
             "[SB1 & retire this]: retire that unit; if retired (59), draw", "_close": "exact"}
# 037 #0 (0.1.2): their 163 'if you do' after the optional draw (step 1, unknown to vgsim, never true): the row is 'may' already,
# so the discard + power follow the draw; condition neutral
OWN.setdefault("G-CB06/037", {})[0] = {"from": "super:17005#0",
    "set": at("steps[1].conditions[0]", kind=0, zone=0, count=0, count_compare=0),
    "_note": "Super row 17005#0: boosts a Star-vader, the opponent has 2+ locked cards: may draw; then discard one, +2000 EOB",
    "_close": "exact"}
# 026 #1: 'boosted a unit with "Glendios" OR "Я"' was one trigger with two filters (join 2): the exe ANDs trigger filters, so two
# trigger records (event 21 + filter 2 Glendios 428 / Я 273), as DZ-BT rows with two names
_t21 = lambda t, part: {f"triggers[{t}].event": 21, f"triggers[{t}].scope": 1, f"triggers[{t}].filters": 1,   # noqa: E731
                        f"triggers[{t}].filter": 2, f"triggers[{t}].filter_value": part, f"triggers[{t}].filter2": 0,
                        f"triggers[{t}].filter2_value": 0}
OWN.setdefault("G-CB06/026", {})[1] = {"from": "super:16994#1",
    "set": {"triggers[0].join": 2, **_t21(0, 428), **_t21(1, 273), "steps[0].costs[0].filter_value": 273},
    "_note": "Super row 16994#1: end of the battle this unit boosted a Glendios (428) or Я (273) unit [CB1 with an Я card]: the "
             "opponent chooses one of their rear-guards and locks it (242)", "_close": "exact"}
# no piece yet -> text rows (Lock / Unlock / Delete pieces; list for g-engine in the note)
_TEXT = {"G-CB06/002": (1, "the opponent puts two hand cards on RC as locked cards, then opponent-chosen lock / delete (their 911 / 991)"),
         "G-CB06/003": (1, "choose a locked card and a rear-guard per face-up G-zone card, lock or unlock each; 'if you unlocked' (their 992 / 890)"),
         "G-CB06/004": (1, "the opponent puts damage cards on RC as locked cards, refills the damage zone (their 1065 / 941)"),
         "G-CB06/005": (1, "the opponent locks one rear-guard per face-up G-zone card (their 1057)"),
         "G-CB06/007": (1, "'if a unit was not retired by this card this turn', retire THAT unlocked unit (their 382 / 0x54000000)"),
         "G-CB06/008": (1, "Deletor: reveal-and-call a Deletor, opponent binds two drop cards (their 1321 / 1323)"),
         "G-CB06/016": (2, "Deletor: 'when your opponent's vanguard is deleted' + vanish delete cost (their 499 sub-event / 1323)"),
         "G-CB06/019": (1, "Deletor: -1000 per Deletor VC / RC / face-up G card (their 1322)"),
         "G-CB06/020": (0, "Deletor: 'if the opponent's vanguard is deleted', both players call their top card, grade sum >= 3 (their 717 / 1316 / 1332)"),
         "G-CB06/023": (0, "the opponent puts a drop card on RC as a locked card (their 994)"),
         "G-CB06/024": (0, "cost: put a hand card on RC as a locked card (their cost 990)"),
         "G-CB06/026": (0, "CONT: your units that are not Link Joker get +10000 shield (their filter 9 0x3600000f)"),
         "G-CB06/038": (1, "Deletor: retired by your card's effect or cost while the opponent's vanguard is deleted (their 802 9 / 717 / 1319)"),
         "G-CB06/045": (0, "Deletor: retired by your card's effect or cost while the opponent's vanguard is deleted (their 802 9 / 717)")}
for _c, (_i, _why) in _TEXT.items():
    OWN.setdefault(_c, {})[_i] = {**TEXT_ROW, "_close": f"INEXACT: text only: {_why}"}
for _c, _r, _why in (("G-CB06/011", 2, "their 1333 row"), ("G-CB06/025", 1, "their 1307 row (Deletor)")):
    HIDDEN_OWN[_c] = [None] * _r + [{**TEXT_ROW, "_note": f"row {_r}: {_why} (text row)",
                                    "_close": f"INEXACT: granted row is a text row ({_why})"}]

# CB06-D Delete rows (g-engine-3 2026-11-28, retail numbers only, vgsim probes 8 / 8 in
# bench_genginee/vgsim/tests/test_cb06_delete_probes_20261128.py; applied by c3-builder-a-2 for 1.8.30-T): they replace the text
# rows above. 025 #1 is hidden row 1 (Deletor grant). Call selects are mode 2 (0x10002): a call target is (card, circle).
for _k, _e in json.loads((Path(__file__).resolve().parent / "cb06_delete_rows_20261128.json").read_text(encoding="utf-8")).items():
    _c, _i = _k.split("#")
    _e = {**_e, "_note": f"g-engine-3 Delete row ({_k}), " + _e.get("_note", "Super row " + _e["from"][6:])}
    if _c == "G-CB06/025":
        HIDDEN_OWN[_c] = [None] * int(_i) + [_e]
    else:
        OWN.setdefault(_c, {})[int(_i)] = _e

# g-gaps 2026-11-29 (helper h-cb07, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_cb06_20261129.py;
# report bench_ggaps/rows/g_cb06_rondeau_of_chaos_and_salvation_report.md). HIDDEN lists are row-indexed (None = keep). 002#1 / 004#1 (+S02) held: 137 on the opponent's cards unread in the exe.
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = set()   # g-gaps-7 2026-11-30: 002#1 / 004#1 (+S02) proven by exe reads (137/319 owner zone, 1803 counts the 902 put)
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GG_UNPROVEN})
for _c, _h in getattr(_GG, "HIDDEN", {}).items():
    HIDDEN_OWN[_c] = list(_h)
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GG.ROWS[_b].items() if f"{_b}#{_i}" not in _GG_UNPROVEN})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)
# the Delete rows ship exactly as probed: drop importer remap keys their spec does not set (038 #1: the remap of the Super's
# step 1 lands on the new call step 1, the spec moved that step to 2 / 3 and sets its fields there)
for _k, _e in json.loads((Path(__file__).resolve().parent / "cb06_delete_rows_20261128.json").read_text(encoding="utf-8")).items():
    _c, _i = _k.split("#")
    if _c != "G-CB06/025":
        HAND[_c][int(_i)]["set"] = dict(_e["set"])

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

# g-gaps-6 2026-11-30: "your opponent chooses one of his or her ..." rows from the Super kept their chooser 1 + zone low 0xE.
# chooser 1 already makes the query the opponent's, and low 0xE flips it back (retail D-BT06/045: chooser 1 + 0x11000e =
# YOUR Prison), so these chose from the ability owner's side (vgsim: Chaos Breaker Crisis locked its own rear-guard).
# Retail writes it as chooser 1 + low 0x18 (BT01/035, BT03/002, DZ-BT02/039 ...). SP copies follow via make_sp.
# Forced test vgsim tests/test_g_gaps6_chooser_20261130.py.
HAND["G-CB06/007"][0] = {**HAND["G-CB06/007"][0], "set": {**HAND["G-CB06/007"][0].get("set", {}), "steps[0].selects[0].zone": "0x30018"}}
HAND["G-CB06/026"][1] = {**HAND["G-CB06/026"][1], "set": {**HAND["G-CB06/026"][1].get("set", {}), "steps[0].selects[0].zone": "0x30018"}}
HAND["G-CB06/039"][1] = {**HAND["G-CB06/039"][1], "set": {**HAND["G-CB06/039"][1].get("set", {}), "steps[2].selects[0].zone": "0x30018"}}

# card-fixer 2026-12-02 (vgsim-lead, test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as user bug 4 (Pulsar).
for _c, _i, _paths in (
        ('G-CB06/013', 0, ['steps[0].effects[1].action']),
        ('G-CB06/017', 1, ['steps[0].effects[0].action']),
        ):
    if _c in HAND and _i in HAND[_c]:
        _e = HAND[_c][_i]
        HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}
    else:
        print(f"card-fixer action 18 -> 88: {_c} #{_i} is not hand-encoded here (make_sp / base carries it)")

# card-fixer 2026-12-03 (vgsim lead 2 grade-low guard): the exe reads a selector's grade / grade_compare only through some
# zone lows (zone_low_qualifiers 0x1400b5f50: 9, 0x11, 0x1B ...); with low 0 / 1 / 6 / 0xE the grade test is dropped.
# "a grade 3 or greater vanguard with Star-vader" took a grade 2 vanguard too (replay 20261201-094710 #36-#39): low 9 (retail DZ-LBT01/068#0 same condition)
HAND["G-CB06/023"][0] = {**HAND["G-CB06/023"][0], "set": {**HAND["G-CB06/023"][0].get("set", {}), "steps[0].conditions[0].zone": "0x20009"}}
