"""Hand encodings for G-CB07 Generation Stride (Mar 2015) in mod vintage_g_cb07 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CB07/040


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

# ---- c4-builder-z 2026-11-28: G-CB07 Super rows flagged only for a name part (C3 builder A's G-CB05 helper) ----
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


for _their, _ours, _what in ((785, 521, "Luxury Wave"), (779, 522, "Duo Memorial Days, Sheryl")):   # 510-520 = add-on PART_REMAP targets
    for _c, _e in _part_alias_rows("G-CB07", _their, _ours, _what).items():
        OWN.setdefault(_c, {}).update(_e)

# g-gaps 2026-11-29 (helper h-cb07, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_cb07_20261129.py;
# report bench_ggaps/rows/g_cb07_divas_festa_report.md). HIDDEN lists are row-indexed (None = keep). 002#2 / S01#2 replace the dead built rows (their event 16).
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = set()
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GG_UNPROVEN})
for _c, _h in getattr(_GG, "HIDDEN", {}).items():
    HIDDEN_OWN[_c] = list(_h)
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GG.ROWS[_b].items() if f"{_b}#{_i}" not in _GG_UNPROVEN})

# g-gaps-6 2026-11-30: 020 #0 Heal "when discarded for the cost of calling a G guardian" was imported on event 311 (start of the
# guard step; a hand card never hears it): G-BT13/015's proven row (Super 17057#0) on event 1963, as G-BT14/016 (forced test
# vgsim tests/test_g_gaps6_heal_1963_20261130.py)
OWN.setdefault("G-CB07/020", {})[0] = {"from": "super:17057#0",
    "set": {"triggers[0].event": 1963, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            **{f"steps[0].conditions[0].{f}": 0 for f in ("kind", "count", "count_compare", "subject", "subject_value")}},
    "_note": "G-BT13/015's row (Super 17057#0) on event 1963 (discarded for a G guardian's call cost), no name filter",
    "_close": "exact (event 1963, gc1.c G guardian package)"}

# g-gaps-7 2026-11-30: 040 #1 Sonia on the P2 alternative Stride cost (1972 + hidden row 2 named by query; forced test
# vgsim tests/test_g_gaps7_sonia_20261130.py). The choice label is in the card file (g_gaps7_rows.CHOICES).
import g_gaps7_rows as _G7   # noqa: E402
for _c, _e in _G7.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)
HIDDEN_OWN.update(_G7.HIDDEN)

# g-gaps-9 2026-12-01: 012 / S10 Elly #2 on gc1.c event 1967 (into the G zone face up), circle 23, 1957 = turn this card face down
import g_gaps9_rows as _G9   # noqa: E402
for _c, _e in _G9.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

# c4-builder-z 2026-11-28: three Super calls use select mode 1 (no circle chosen; check_refs refuses): mode 2 = choose a circle
# and call (176 of 177 retail calls), count kept in the high half
for _c, _i, _n in (("G-CB07/014", 1, 0x10002), ("G-CB07/016", 1, 0x10002), ("G-CB07/035", 0, 0x20002)):
    HAND[_c][_i] = {**HAND[_c][_i], "set": {**HAND[_c][_i].get("set", {}), "steps[1].selects[0].number": _n}}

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
