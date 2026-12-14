"""Hand encodings for G-EB02 Generation Stride (Mar 2015) in mod vintage_g_eb02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-EB02/040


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

# --- G-EB02 hand rows (c4-builder-x, 2026-11-28) ---------------------------------------------------------------------------
# Zeroth Dragon 001 #0 = Ultimate Stride, G-BT13/001's recipe (kind 8, discard 1 with the vanguard's name 0x4002E, gate 3+
# face-up G zone cards: gunits.c GU_ULTIMATE / vgsim _ult_withheld)
OWN.setdefault("G-EB02/001", {})[0] = {"from": "DZ-BT06/005#0",
    "set": {"steps[0].costs[0].zone": "0x4002E", "steps[0].costs[0].cost": "0x10003", "steps[0].conditions_count": 1,
            **at("steps[0].conditions[0]", kind=7, zone="0x470002", count=3, count_compare=1)},
    "_note": "Ultimate Stride: kind 8, cost discard 1 with the vanguard's name (0x4002E), gate 3+ face-up G zone cards (GU_ULTIMATE)",
    "_close": "INEXACT: gate and cost exact; 'when it returns to the G zone, remove your G zone' has no row (event 1955 + G zone removal)"}
# 001 #1 / 004 #1: the Super rows call a card with no circle choice (check_refs: select mode 0x1 / 0xf): text rows, PARKED
for _c in ("G-EB02/001", "G-EB02/004"):
    OWN.setdefault(_c, {})[1] = dict(TEXT_ROW, _note="PARKED: Super row calls without choosing a circle (select mode 0x1 / 0xf)")

# 014 / 018 / 022 #0 (errata'd Heal triggers, printed text): event 1963 (discarded for a G guardian's call cost), any G guardian,
# G-BT13/015's recipe
for _n, _k in (("014", "17183"), ("018", "17187"), ("022", "17191"),):
    OWN.setdefault(f"G-EB02/{_n}", {})[0] = {"from": f"super:{_k}#0",
        "set": {"triggers[0].event": 1963, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                **{f"steps[0].conditions[0].{f}": 0 for f in ("kind", "count", "count_compare", "subject", "subject_value")}},
        "_note": f"Super row {_k}#0 on event 1963 (discarded for a G guardian's call cost), no name filter",
        "_close": "exact (event 1963, gc1.c G guardian package)"}

# vgsim crash parks (c4-builder-x 2026-11-28 23:30): the end-of-turn retire / granted rows retire the VANGUARD too
# ('no vanguard' crash in fights): text rows, PARKED until the retire is limited to rear-guards
OWN.setdefault("G-EB02/003", {})[1] = dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/003 #1 + hidden rows)")
HIDDEN_OWN["G-EB02/003"] = [None] * 2 + [dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/003 #1 + hidden rows)")] * 2
OWN.setdefault("G-EB02/061", {})[1] = dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/061 #1 + hidden rows)")
HIDDEN_OWN["G-EB02/061"] = [None] * 3 + [dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/061 #1 + hidden rows)")] * 1

# vgsim crash parks (c4-builder-x 2026-11-28 23:30): the end-of-turn retire / granted rows retire the VANGUARD too
# ('no vanguard' crash in fights): text rows, PARKED until the retire is limited to rear-guards
OWN.setdefault("G-EB02/008", {})[0] = dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/008 #0 + hidden rows)")
HIDDEN_OWN["G-EB02/008"] = [None] * 2 + [dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/008 #0 + hidden rows)")] * 2
OWN.setdefault("G-EB02/008", {})[1] = dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/008 #1 + hidden rows)")
HIDDEN_OWN["G-EB02/008"] = [None] * 2 + [dict(TEXT_ROW, _note="PARKED: Super row retires the vanguard too (vgsim 'no vanguard' crash, G-EB02/008 #1 + hidden rows)")] * 2

# g-gaps 2026-11-29 (tools/mod_pipeline/zeroth_rows.py, forced tests vgsim test_g_gaps_zeroth*_20261129): the Zeroth Dragons'
# hidden "when it returns to the G zone, remove your G zone" marker row (event 1955 on circle 23 + action 164 on 0x470001)
import sys as _sys_z
_sys_z.path.append(str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
import zeroth_rows as _Z   # noqa: E402
_ZMARK = {**_Z.REMOVE_GZONE, "_marker": True}
_zoa = _Z.zoa(1)
OWN.setdefault("G-EB02/001", {})[1] = {**_zoa[0], "_close": "exact (call with a circle choice, CONT 14 + 203 99999, AUTO 901; forced test Zoa)"}
HIDDEN_OWN["G-EB02/001"] = [None, None, _zoa[1], _zoa[2], _ZMARK]
OWN["G-EB02/001"][0]["_close"] = "exact: gate and cost here; 'remove your G zone' = the hidden REMOVE_GZONE row"

# g-gaps 2026-11-29 (helper h-eb): hand rows proven by forced tests (vgsim tests/test_g_gaps_eb02_20261129.py; report in
# bench_ggaps/rows/g_eb02_the_awakening_zoo_report.md). They replace the PARKED text placeholders; HIDDEN lists are row-indexed (None = keep).
import g_gaps_rows as _GG   # noqa: E402
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)
for _c, _h in getattr(_GG, "HIDDEN", {}).items():
    HIDDEN_OWN[_c] = list(_h)
for _t, _b in getattr(_GG, "TWINS", {}).items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update(_GG.ROWS[_b])

# g-gaps-5 2026-11-30: P2 alternative Stride cost rows (gc1.c 1972 / 623; module = bench_ggaps/rows/p2_rows.py, forced
# tests vgsim tests/test_g_gaps_p2_rows_20261130.py); the choice labels are in the card files (p2_rows.py --apply)
import g_gaps_p2_rows as _P2   # noqa: E402
for _c, _e in _P2.own("G-EB02/").items():
    OWN.setdefault(_c, {}).update(_e)
HIDDEN_OWN.update(_P2.hidden("G-EB02/"))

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


# 2026-12-01 card-fixer, user bug 7 (heal G guardians): cost 1 "choose ANOTHER card with Heal from your drop zone" was zone
# 0x60001 (no qualifier: the card itself is a candidate; the player picked this card for both parts, replay 20261201-094710).
# Low 6 = "other than this card" (zone_low 0x1400b5fcd, q+0x61d), as the G-BT13 / G-BT14 / G-CB07 heal guardians already have.
for _c in ('G-EB02/014', 'G-EB02/018', 'G-EB02/022'):
    _e = HAND[_c][0]
    HAND[_c][0] = {**_e, "set": {**_e.get("set", {}), "steps[0].costs[1].zone": "0x60006"},
                   "_note": _e.get("_note", "") + "; cost 1 zone 0x60006 = another Heal card (user bug 7)"}

# card-fixer 2026-12-02 (vgsim-lead, test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as user bug 4 (Pulsar).
for _c, _i, _paths in (
        ('G-EB02/058', 1, ['steps[0].effects[1].action']),
        ):
    if _c in HAND and _i in HAND[_c]:
        _e = HAND[_c][_i]
        HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}
    else:
        print(f"card-fixer action 18 -> 88: {_c} #{_i} is not hand-encoded here (make_sp / base carries it)")

# ---- 2026-12-11 spec-move: rows that 2026-12-07/08 sessions (the Ultimate Stride cost fix, the F4 rules pieces 1983 / 1984, the P2 1972 rows; S02 / S11 are make_sp copies of 006 / 020) wrote into the SPECS only, so a FULL run_set
# (apply_preview / apply_same_shape / apply_hand) undid them (G-BT06, G-CHB01, G-EB02 on 2026-12-11). Copied as they are from
# the specs that 1.8.54-T shipped (fix_card.py --parity: same), so a full rebuild gives the same rows. Fix these rows HERE.
HAND.setdefault("G-EB02/001", {})[0] = {'from': 'DZ-BT06/005#0',
 'clear': ['steps[0].costs[1]', 'steps[0].costs[2]'],
 'set': {'steps[0].costs[0].zone': '0x4002E',
         'steps[0].costs[0].cost': '0x10003',
         'steps[0].conditions_count': 1,
         'steps[0].conditions[0].kind': 7,
         'steps[0].conditions[0].zone': '0x470002',
         'steps[0].conditions[0].count': 3,
         'steps[0].conditions[0].count_compare': 1},
 '_note': "Ultimate Stride: kind 8, cost discard 1 with the vanguard's name (0x4002E), gate 3+ face-up G zone cards "
          "(GU_ULTIMATE) | 2026-12-08 (user: Ultimate Stride never offered on I:): the author's DZ-BT06/005#0 has the "
          'Heartblaze cost layout (marker 0x10012, discard 18/0, remove Heartblaze 0x3300F1 18/1); setting costs[0] left parts '
          "1-2 = an unpayable cost, so clear them (the loader archive's copy has 1 cost, which is why vgsim / test builds "
          'never saw it)',
 '_close': "exact: gate and cost here; 'remove your G zone' = the hidden REMOVE_GZONE row"}
HAND.setdefault("G-EB02/006", {})[0] = {'from': 'super:17175#0',
 'set': {'triggers[1].join': 2,
         'steps[0].selects[0].zone': 0,
         'steps[0].selects[0].number': 65539,
         'steps[0].effects[0].target': '0x26000e',
         'steps[0].effects[0].action': 1983,
         'steps[0].effects[0].amount': 137,
         'steps[0].effects[0].duration': 4},
 '_note': 'F4 rules 2026-12-07 (piece): Super row 17175#0 = VC AUTO 1/turn, optional (flags 0x10001), events 1 (placed on VC) '
          '/ 186 (your G unit strides; both trigger records join 2 as the 246 retail two-event rows), cost CB1. Select number '
          'mode 3 = choose a column (retail BT17/002 #1, request kind 0x13: the clicked circle at the store +0xC10 / +0xC12), '
          "then gx_rules.c 1983 on the opponent (amount 137, duration 4 = until end of the opponent's next turn) = status 628; "
          "the may-call-to-circle test 0x140114d70 refuses that player's RCs in the noted column (normal and ability calls; "
          'superior calls choose their circle through the same test)',
 '_close': 'INEXACT: the ban lasts the rest of this turn too (duration 4), harmless (the opponent rarely calls on your turn). '
           'Checked by the tools, not seen in game'}
HAND.setdefault("G-EB02/020", {})[1] = {'from': 'super:17189#1',
 'set': {'keyword': 15,
         'steps[0].conditions[0].kind': 0,
         'steps[0].conditions[0].zone': 0,
         'steps[0].conditions[0].count': 0,
         'steps[0].conditions[0].count_compare': 0,
         'steps[0].effects[0].action': 1972,
         'steps[0].effects[0].amount': 2,
         'steps[0].effects[0].amount2': 0,
         'steps[0].effects[0].replace': 2,
         'steps[0].effects[0].replace_value': 167},
 '_note': 'Super row 17189#1: GB1 -> keyword 15; their 936 -> gc1.c P2 1972: hidden row #2 (CB1 & two Musketeer normal units '
          'from the drop to the deck bottom) offered for the Stride of a G unit with Musketeer (part 167)',
 '_close': "exact (gc1.c P2 1972 / 623; checked by the tools, not seen in game); 'original card name' read as card name"}
HAND.setdefault("G-EB02/044", {})[0] = {'from': 'super:17213#0',
 'set': {'steps[0].conditions[0].kind': 0,
         'steps[0].conditions[0].count': 0,
         'steps[0].conditions[0].count_compare': 0,
         'steps[0].effects[0].action': 1984,
         'steps[0].conditions[0].zone': 0},
 '_note': 'F4 rules 2026-12-07 (piece): Super row 17213#0 = CONT on VC / RC, keyword 15 (GB1), their 1313 -> gx_rules.c 1984 '
          "on this unit = status 629; the stand phase's stand list (mid hook 0x14012c5a1) keeps only the first of the "
          "opponent's cards in this unit's column (the game's column test)",
 '_close': "INEXACT: no choice: the first card of the game's stand list stands (the owner should choose). Checked by the "
           'tools, not seen in game'}
