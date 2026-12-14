"""Hand encodings for G-TD14 Generation Stride (Mar 2015) in mod vintage_g_td14 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-TD14/040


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


for _c, _e in _part_alias_rows("G-TD14", 774, 506, "Chouchou").items():
    OWN.setdefault(_c, {}).update(_e)

# ---- G-TD14 hand rows (C3 builder A, 2026-11-27) -----------------------------------------------------------------------------
CHOUCHOU = 506
# 005 / 007 / 015: their sub-event 23 'your other rear-guard put into your deck' = 0x1030391 (gbt01.c 913 + 0x103, the importer's
# own EV2FA 23) + part Chouchou (their first pair) -> one trigger pair
for _n, _i, _k in (("005", 0, "16785#0"), ("007", 0, "16787#0"), ("015", 1, "16795#1")):
    _s = {"triggers[0].event": "0x1030391", "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
          "triggers[0].filter_value": CHOUCHOU, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}
    if _n == "007":
        _s["steps[1].selects[0].filter_value"] = CHOUCHOU
    OWN[f"G-TD14/{_n}"] = {**OWN.get(f"G-TD14/{_n}", {}), _i: {"from": f"super:{_k}", "set": _s,
        "_note": f"Super row {_k}: your other Chouchou rear-guard put into your deck (event 913 + 0x103 'other', part 506)",
        "_close": "exact (gbt01.c event 913 + 0x103)"}}
# 003 #1: their 369 count 5 = during your ride phase -> 1002 phase 3 of your turn
OWN["G-TD14/003"] = {**OWN.get("G-TD14/003", {}), 1: {"from": "super:16783#1",
    "set": at("steps[0].conditions[0]", kind=1002, zone=0, subject=3, subject_value=1, count=0, count_compare=0),
    "_note": "Super row 16783#1: CONT VC GB1, your ride phase (1002 subject 3 / 1), 1 or fewer rear-guards: Stride without the "
             "cost (action 312)", "_close": "exact"}}
# 011 #0: their 905 dropped; 'discard cards with a total grade of 3 or more' has no effect select -> one discard
OWN["G-TD14/011"] = {**OWN.get("G-TD14/011", {}), 0: {"from": "super:16791#0",
    "set": {"steps[1].selects[0].filter_value": 509, "steps[1].effects_count": 2, "steps[2].selects[0].number": "0x10001"},
    "clear": ["steps[1].effects[2]"],
    "_note": "Super row 16791#0: placed on RC from hand: look at seven, a Tirua (part 509) to hand, shuffle; if one went to hand "
             "(cond 19): discard", "_close": "INEXACT: discards one card, not 'one or more cards with a total grade of 3 or more'"}}
# 012 #0: the boosted vanguard has Chouchou = kind 5 on the boosted unit (0x2b0000) with part 506 (their Super-only 2nd pair dropped)
OWN["G-TD14/012"] = {**OWN.get("G-TD14/012", {}), 0: {"from": "super:16792#0",
    "set": {# card-fixer 2026-12-06 (alpha B1/B4): boosted-unit filter on triggers[0] (the exe never filters the 0x2B list); cond -> true
            **at("steps[0].conditions[0]", kind=0, zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0),
            "triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": CHOUCHOU,
            "steps[0].costs[1].filter_value": CHOUCHOU},
    "_note": "Super row 16792#0: GB1, end of the battle this unit boosted a vanguard (event 21) with Chouchou (kind 5 on 0x2b0000) "
             "[CB1 + another Chouchou rear-guard to the deck bottom]: draw, up to one from hand to RC", "_close": "exact"}}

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
